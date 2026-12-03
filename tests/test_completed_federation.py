import tempfile
from pathlib import Path
import unittest

import federation
import palace


class CompletedFederationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "federation"
        self.root.mkdir()
        pins = federation.load_pins()
        rows = {}
        for key, (name, fixtures, steps) in federation.SPECS.items():
            directory = self.root / key
            directory.mkdir()
            records = []
            for i, args in enumerate(steps):
                log = "step-%d.log" % i
                (directory / log).write_text("Fabricated regression-test log")
                records.append({"args": args, "returncode": 0, "log": log})
            if key == "biology_records":
                (directory / "report.json").write_text("{}")
            else:
                (directory / "bundle").mkdir()
                (directory / "bundle" / "fixture.txt").write_text("Fabricated test artifact")
            rows[key] = {"repository": name, "status": "software_checks_passed",
                         "scientific_status": "UNASSURED", "expected_commit": pins[name],
                         "commit": pins[name], "fixtures": fixtures, "steps": records}
        self.report = {"schema_version": 1, "basis": "synthetic examples only",
                       "scientific_status": "UNASSURED", "authorization": "NONE",
                       "software_status": "passed", "components": rows,
                       "external_gates": {k: [{"requirement": x, "status": "not_evaluated"}
                           for x in v] for k, v in federation.EXTERNAL_GATES.items()}}
        self.write()

    def write(self):
        (self.root / "report.json").write_bytes(palace.encode(self.report))
        (self.root / "manifest.json").write_bytes(palace.encode(federation.inventory(self.root)))

    def test_completed_metadata_not_authenticity(self):
        result = federation.verify_completed(self.root)
        self.assertEqual(result["components_checked"], 8)
        self.assertEqual(result["steps_checked"], 16)
        self.assertEqual(result["execution_authenticity"], "not_established")
        self.assertEqual(result["scientific_status"], "UNASSURED")

    def test_missing_component_with_updated_manifest(self):
        self.report["components"].pop("interfaces")
        self.write()
        self.assertTrue(federation.verify(self.root))
        with self.assertRaisesRegex(ValueError, "component coverage"):
            federation.verify_completed(self.root)

    def test_wrong_commit_with_updated_manifest(self):
        self.report["components"]["interfaces"]["commit"] = "0"*40
        self.write()
        with self.assertRaisesRegex(ValueError, "component metadata"):
            federation.verify_completed(self.root)

    def test_failed_step(self):
        self.report["components"]["interfaces"]["steps"][0]["returncode"] = 1
        self.write()
        with self.assertRaisesRegex(ValueError, "step metadata"):
            federation.verify_completed(self.root)

    def test_missing_log(self):
        (self.root / "interfaces" / "step-0.log").unlink()
        self.write()
        with self.assertRaisesRegex(ValueError, "missing step log"):
            federation.verify_completed(self.root)

    def test_missing_artifact(self):
        (self.root / "biology_records" / "report.json").unlink()
        self.write()
        with self.assertRaisesRegex(ValueError, "missing upstream artifacts"):
            federation.verify_completed(self.root)

    def test_scientific_promotion_rejected(self):
        self.report["scientific_status"] = "ASSURED"
        self.write()
        with self.assertRaisesRegex(ValueError, "not a completed synthetic"):
            federation.verify_completed(self.root)

    def test_external_gate_promotion_rejected(self):
        self.report["external_gates"]["crystal"][0]["status"] = "passed"
        self.write()
        with self.assertRaisesRegex(ValueError, "external gate mismatch"):
            federation.verify_completed(self.root)


if __name__ == "__main__":
    unittest.main()
