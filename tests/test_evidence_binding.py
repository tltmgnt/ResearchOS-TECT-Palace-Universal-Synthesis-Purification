from pathlib import Path
import tempfile
import unittest

import external_evaluation as evaluation
import palace


class EvidenceBindingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.raw = b"Fictional software test log"
        (self.root / "case1.bin").write_bytes(self.raw)
        self.record = {"schema_version": 1, "study_id": "fictional-study",
                       "implementation_commit": "a"*40, "reviewer_label": "fictional-reviewer",
                       "observations": [{"case": "case1", "expected_integrity_valid": False,
                       "accepted": {"accept_all": True, "manifest_only": False, "full_replay": False},
                       "evidence_sha256": palace.digest(self.raw)}]}

    def test_matching_bytes_no_promotion(self):
        report = evaluation.evaluate_with_evidence(self.record, self.root)
        self.assertEqual(report["evidence_content"], "byte_digests_matched_not_interpreted")
        self.assertEqual(report["independence"], "not_authenticated")
        self.assertEqual(report["scientific_status"], "UNASSURED")
        self.assertEqual(report["authorization"], "NONE")

    def test_changed_bytes(self):
        (self.root / "case1.bin").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            evaluation.evaluate_with_evidence(self.record, self.root)

    def test_missing_file(self):
        (self.root / "case1.bin").unlink()
        with self.assertRaisesRegex(ValueError, "file set mismatch"):
            evaluation.evaluate_with_evidence(self.record, self.root)

    def test_extra_file(self):
        (self.root / "extra.bin").write_bytes(b"extra")
        with self.assertRaisesRegex(ValueError, "file set mismatch"):
            evaluation.evaluate_with_evidence(self.record, self.root)

    def test_symlink(self):
        path = self.root / "case1.bin"
        path.unlink()
        try:
            path.symlink_to("missing")
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        with self.assertRaises(ValueError):
            evaluation.evaluate_with_evidence(self.record, self.root)


if __name__ == "__main__":
    unittest.main()
