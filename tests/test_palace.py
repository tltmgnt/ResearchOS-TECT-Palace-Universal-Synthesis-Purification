import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import palace
import federation

class PalaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / "demo"
        palace.demo(self.output)
        self.record = json.loads((self.output / "record.json").read_bytes())
        self.evidence = {p.stem: p.read_bytes() for p in (self.output / "evidence").glob("*.bin")}

    def test_demo_verify_and_status(self):
        self.assertTrue(palace.verify(self.output))
        report = json.loads((self.output / "report.json").read_bytes())
        self.assertEqual(report["scientific_status"], "UNASSURED")
        self.assertEqual(report["authorization"], "NONE")
        self.assertEqual(len(report["claims"]), 3)
        self.assertEqual(report["claims"][0]["gates"][0]["state"], "contradicted")
        self.assertEqual(report["claims"][1]["gates"][0]["state"], "not_established")

    def test_intake_replay_is_identical(self):
        target = self.root / "intake"
        palace.intake(self.output / "record.json", self.output / "evidence", target)
        self.assertTrue(palace.verify(target))
        self.assertEqual((target / "manifest.json").read_bytes(), (self.output / "manifest.json").read_bytes())

    def test_tamper_rejected(self):
        (self.output / "evidence" / "e1.bin").write_bytes(b"modified")
        with self.assertRaises(ValueError):
            palace.verify(self.output)

    def test_report_tamper_rejected(self):
        (self.output / "report.json").write_text("{}")
        with self.assertRaises(ValueError):
            palace.verify(self.output)

    def test_unexpected_file_rejected(self):
        (self.output / "extra").write_text("unexpected")
        with self.assertRaises(ValueError):
            palace.verify(self.output)

    def test_existing_output_rejected(self):
        with self.assertRaises(FileExistsError):
            palace.demo(self.output)

    def test_bad_schema_and_duplicate_keys(self):
        self.record["schema_version"] = True
        with self.assertRaises(ValueError):
            palace.validate(self.record, self.evidence)
        with self.assertRaises(ValueError):
            palace.decode(b'{"x":1,"x":2}')

    def test_invalid_path_and_dangling_claim(self):
        self.record["evidence"][0]["id"] = "../escape"
        with self.assertRaises(ValueError):
            palace.validate(self.record, self.evidence)
        self.record["evidence"][0]["id"] = "e1"
        self.record["evidence"][0]["claim_id"] = "absent"
        with self.assertRaises(ValueError):
            palace.validate(self.record, self.evidence)

    def test_declared_support_never_promotes(self):
        self.record["evidence"][1]["verdict"] = "supports"
        report = palace.validate(self.record, self.evidence)
        gate = report["claims"][0]["gates"][0]
        self.assertEqual(gate["state"], "declared_support")
        self.assertEqual(gate["declared_source_groups"], ["demo"])
        self.assertEqual(gate["independent_verification"], "not_evaluated")
        self.assertEqual(report["scientific_status"], "UNASSURED")

    def test_html_escaping(self):
        self.record["claims"][0]["statement"] = "<script>alert(1)</script>"
        rendered = palace.render(palace.validate(self.record, self.evidence))
        self.assertNotIn(b"<script>", rendered)
        self.assertIn(b"&lt;script&gt;", rendered)

    def test_cli_nonzero_on_tamper(self):
        (self.output / "manifest.json").write_text("{}")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(palace.main(["verify", str(self.output)]), 2)

    def test_federation_missing_repos_blocks(self):
        result = federation.run(self.root / "missing", self.root / "envs", self.root / "federation")
        self.assertEqual(result["software_status"], "blocked")
        self.assertEqual(result["scientific_status"], "UNASSURED")
        self.assertEqual(result["authorization"], "NONE")
        self.assertEqual(len(result["components"]), 8)
        self.assertTrue(all(r["status"] == "blocked" for r in result["components"].values()))
        self.assertTrue(federation.verify(self.root / "federation"))

if __name__ == "__main__":
    unittest.main()
