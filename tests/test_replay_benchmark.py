from pathlib import Path
import tempfile
import unittest

import palace
import replay_benchmark as b


class ReplayBenchmarkTests(unittest.TestCase):
    def test_fixed_matched_fixture_count_and_labels(self):
        report=b.run()
        self.assertEqual(len(report["cases"]),9)
        self.assertEqual(sum(row["expected_integrity_valid"] for row in report["cases"]),2)
        self.assertTrue(all(set(row["accepted"])==set(b.METHODS) for row in report["cases"]))
        self.assertTrue(report["full_replay_matches_labels"])

    def test_baseline_counts(self):
        metrics=b.run()["metrics"]
        for method, rejected, accepted in (("accept_all",0,7),("manifest_only",5,2),("full_replay",7,0)):
            self.assertEqual(metrics[method]["accepted_valid"],2)
            self.assertEqual(metrics[method]["rejected_valid"],0)
            self.assertEqual(metrics[method]["rejected_invalid"],rejected)
            self.assertEqual(metrics[method]["accepted_invalid"],accepted)

    def test_replacement_limitation_explicit(self):
        report=b.run()
        row=next(row for row in report["cases"] if row["case"]=="consistent_replacement")
        self.assertTrue(row["expected_integrity_valid"])
        self.assertTrue(all(row["accepted"].values()))
        self.assertTrue(any("authenticity" in s for s in report["limitations"]))
        self.assertEqual(report["scientific_status"],"UNASSURED")
        self.assertEqual(report["authorization"],"NONE")

    def test_repeatability(self):
        self.assertEqual(b.build(),b.build())

    def test_exact_report_replay_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"benchmark"
            report,files=b.build()
            palace.write_bundle(files,root)
            self.assertEqual(b.verify(root),report)
            (root/"report.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"replay mismatch"):
                b.verify(root)

    def test_zero_denominators(self):
        m=b.score([],"full_replay")
        self.assertIsNone(m["invalid_detection_rate"])
        self.assertIsNone(m["valid_acceptance_rate"])

if __name__=="__main__":
    unittest.main()
