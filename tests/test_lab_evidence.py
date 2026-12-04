import contextlib
import copy
import io
from pathlib import Path
import tempfile
import unittest

import lab_evidence
import palace


FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "lab_evidence" / "synthetic.json"


class LabEvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(FIXTURE.read_bytes())
        self.data = palace.decode(self.source.read_bytes())
        self.output = self.root / "output"

    def test_replay_and_palace_adapter(self):
        original = self.source.read_bytes()
        lab_evidence.run(self.source, self.output)
        self.assertEqual(original, self.source.read_bytes())
        self.assertTrue(lab_evidence.verify(self.source, self.output))
        self.assertTrue(palace.verify(self.output / "palace"))
        report = palace.decode((self.output / "report.json").read_bytes())
        self.assertEqual(report["source_sha256"], palace.digest(original))
        self.assertEqual(report["software_status"], "review_blocked")
        self.assertEqual(report["measurements"][2]["calibration_window"], "outside_declared_window")
        self.assertEqual((report["scientific_status"], report["authorization"], report["release_disposition"]),
                         ("UNASSURED", "NONE", "HOLD"))
        record = palace.decode((self.output / "palace" / "record.json").read_bytes())
        self.assertEqual(len(record["claims"]), 3)
        self.assertTrue(all(e["verdict"] == "inconclusive" for e in record["evidence"]))

    def test_determinism_and_external_digest(self):
        lab_evidence.run(self.source, self.output)
        other = self.root / "other"
        lab_evidence.run(self.source, other)
        digest = palace.digest((self.output / "manifest.json").read_bytes())
        self.assertEqual((other / "manifest.json").read_bytes(), (self.output / "manifest.json").read_bytes())
        self.assertTrue(lab_evidence.verify(self.source, other, digest))
        with self.assertRaises(ValueError):
            lab_evidence.verify(self.source, other, "0" * 64)

    def test_valid_window_boundaries(self):
        self.data["measurements"][2]["measured_at"] = "2025-01-01T00:00:00Z"
        report = lab_evidence.validate(palace.encode(self.data))
        self.assertEqual(report["software_status"], "structurally_valid")
        self.assertEqual(report["scientific_status"], "UNASSURED")

    def test_invalid_inputs(self):
        mutations = [
            ("basis", lambda d: d.update(basis="declared_observation")),
            ("version", lambda d: d.update(schema_version=True)),
            ("duplicate", lambda d: d["measurements"].append(copy.deepcopy(d["measurements"][0]))),
            ("instrument", lambda d: d["measurements"][0].update(instrument_id="missing")),
            ("calibration", lambda d: d["measurements"][0].update(calibration_id="cal-b")),
            ("unit", lambda d: d["measurements"][0].update(unit="kg")),
            ("negative uncertainty", lambda d: d["measurements"][0].update(standard_uncertainty="-1")),
            ("nan", lambda d: d["measurements"][0].update(value="NaN")),
            ("boolean", lambda d: d["measurements"][0].update(value=True)),
            ("invalid date", lambda d: d["measurements"][0].update(measured_at="2025-02-30T00:00:00Z")),
            ("interval", lambda d: d["calibrations"][0].update(valid_until="2024-01-01T00:00:00Z")),
            ("extra fields", lambda d: d["measurements"][0].update(approval=True)),
        ]
        for name, mutate in mutations:
            with self.subTest(name=name):
                data = copy.deepcopy(self.data)
                mutate(data)
                with self.assertRaises(ValueError):
                    lab_evidence.validate(palace.encode(data))

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):
            lab_evidence.validate(b'{"basis":"synthetic","basis":"synthetic"}')

    def test_tamper_and_extra_inventory(self):
        lab_evidence.run(self.source, self.output)
        report = self.output / "report.json"
        original = report.read_bytes()
        report.write_bytes(b"{}")
        with self.assertRaises(ValueError):
            lab_evidence.verify(self.source, self.output)
        report.write_bytes(original)
        extra = self.output / "extra"
        extra.mkdir()
        with self.assertRaises(ValueError):
            lab_evidence.verify(self.source, self.output)
        extra.rmdir()
        self.source.write_bytes(self.source.read_bytes() + b"\n")
        with self.assertRaises(ValueError):
            lab_evidence.verify(self.source, self.output)

    def test_existing_output_and_cli(self):
        self.assertEqual(lab_evidence.main(["run", str(self.source), str(self.output)]), 0)
        with self.assertRaises(FileExistsError):
            lab_evidence.run(self.source, self.output)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(lab_evidence.main(["verify", str(self.source), str(self.root / "absent")]), 2)

    def test_symlink_rejected(self):
        lab_evidence.run(self.source, self.output)
        link = self.output / "link"
        try:
            link.symlink_to(self.source)
        except OSError:
            self.skipTest("symlink not available")
        with self.assertRaises(ValueError):
            lab_evidence.verify(self.source, self.output)


if __name__ == "__main__":
    unittest.main()
