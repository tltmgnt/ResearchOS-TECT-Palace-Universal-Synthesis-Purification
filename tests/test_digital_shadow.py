import copy
from pathlib import Path
import tempfile
import unittest

import digital_shadow
import palace


FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "digital_shadow" / "synthetic.json"


class DigitalShadowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(FIXTURE.read_bytes())
        self.scenario = palace.decode(self.source.read_bytes())
        self.output = self.root / "output"

    def report(self):
        return digital_shadow.analyze(palace.encode(self.scenario))

    def review(self):
        f = self.report()["findings"][0]
        return {"id": "review-1", "finding_id": f["id"],
                "expected_finding_sha256": f["finding_sha256"], "reviewer_label": "fictional-reviewer",
                "disposition": "question", "note": "Review declared discrepancy."}

    def test_snapshot_findings(self):
        report = self.report()
        self.assertEqual(report["counts"], {"snapshots": 2, "findings": 6,
                         "awaiting_review": 6, "open_findings": 6, "review_declarations": 0})
        self.assertEqual({f["kind"] for f in report["findings"]},
                         {"added", "removed", "changed", "calibration_window"})
        self.assertEqual((report["scientific_status"], report["authorization"],
                          report["release_disposition"]), ("UNASSURED", "NONE", "HOLD"))

    def test_review_cannot_close(self):
        self.scenario["reviews"].append(self.review())
        report = self.report()
        self.assertEqual(report["counts"]["awaiting_review"], 5)
        self.assertEqual(report["counts"]["open_findings"], 6)
        self.assertTrue(all(f["resolution"] == "OPEN" for f in report["findings"]))
        self.assertEqual(report["reviews"][0]["disposition"], "question")

    def test_stale_and_approval_rejected(self):
        review = self.review()
        self.scenario["reviews"] = [dict(review, disposition="approve")]
        with self.assertRaises(ValueError):
            self.report()
        self.scenario["reviews"] = [dict(review, expected_finding_sha256="0" * 64)]
        with self.assertRaises(ValueError):
            self.report()
        self.scenario["reviews"] = [review]
        self.scenario["snapshots"][0]["data"]["measurements"][0]["value"] = "15"
        with self.assertRaises(ValueError):
            self.report()

    def test_invalid_snapshots(self):
        mutations = [
            lambda s: s.update(basis="declared_observation"),
            lambda s: s["snapshots"][1].update(id="s1"),
            lambda s: s["snapshots"][1].update(captured_at="2025-02-02T00:00:00Z"),
            lambda s: s["snapshots"][1]["data"].update(record_id="different"),
            lambda s: s["snapshots"][0]["data"]["measurements"][0].update(measured_at="2025-03-01T00:00:00Z"),
            lambda s: s["snapshots"][0]["data"].update(basis="declared_observation"),
        ]
        original = copy.deepcopy(self.scenario)
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                self.scenario = copy.deepcopy(original)
                mutate(self.scenario)
                with self.assertRaises(ValueError):
                    self.report()

    def test_replay_and_nested_palace(self):
        original = self.source.read_bytes()
        self.assertTrue(digital_shadow.run(self.source, self.output))
        self.assertEqual(original, self.source.read_bytes())
        self.assertTrue(digital_shadow.verify(self.source, self.output))
        for sid in ("s1", "s2"):
            self.assertTrue(palace.verify(self.output / "snapshots" / sid / "palace"))
        other = self.root / "other"
        digital_shadow.run(self.source, other)
        manifest = (self.output / "manifest.json").read_bytes()
        self.assertEqual(manifest, (other / "manifest.json").read_bytes())
        self.assertTrue(digital_shadow.verify(self.source, other, palace.digest(manifest)))

    def test_tamper_and_inventory(self):
        digital_shadow.run(self.source, self.output)
        target = self.output / "report.json"
        original = target.read_bytes()
        target.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            digital_shadow.verify(self.source, self.output)
        target.write_bytes(original)
        extra = self.output / "extra"
        extra.mkdir()
        with self.assertRaises(ValueError):
            digital_shadow.verify(self.source, self.output)
        extra.rmdir()
        with self.assertRaises(ValueError):
            digital_shadow.verify(self.source, self.output, "0" * 64)
        self.source.write_bytes(self.source.read_bytes() + b"\n")
        with self.assertRaises(ValueError):
            digital_shadow.verify(self.source, self.output)

    def test_html_escaped_review(self):
        self.scenario["reviews"] = [dict(self.review(), note="<script>alert(1)</script>")]
        page = digital_shadow.render(self.report())
        self.assertNotIn(b"<script>", page)
        self.assertIn(b"&lt;script&gt;", page)

    def test_cli_and_no_overwrite(self):
        self.assertEqual(digital_shadow.main(["run", str(self.source), str(self.output)]), 0)
        self.assertEqual(digital_shadow.main(["verify", str(self.source), str(self.output)]), 0)
        with self.assertRaises(FileExistsError):
            digital_shadow.run(self.source, self.output)


if __name__ == "__main__":
    unittest.main()
