import copy
import tempfile
import unittest

import dependency_audit as audit
import external_evaluation as evaluation
import replay_benchmark


class HardeningTests(unittest.TestCase):
    def record(self):
        return {"schema_version":1,"study_id":"example-study","implementation_commit":"a"*40,
                "reviewer_label":"example-reviewer","observations":[
                    {"case":"example","expected_integrity_valid":False,
                     "accepted":{"accept_all":True,"manifest_only":False,"full_replay":False},
                     "evidence_sha256":"b"*64}]}

    def test_metadata_lock(self):
        self.assertEqual(len(audit.load_lock()),8)

    def test_missing_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            report=audit.inspect(tmp)
            self.assertEqual(report["software_status"],"blocked")
            self.assertEqual(report["resolved_dependency_lock"],"not_established")
            self.assertEqual(len(report["components"]),8)

    def test_dynamic_metadata(self):
        raw=b'[project]\nname="example"\ndynamic=["version","dependencies"]\n[build-system]\nrequires=["setuptools"]\n'
        data=audit.describe(raw)
        self.assertIsNone(data["runtime_requirements"])
        self.assertIsNone(data["version"])
        self.assertEqual(data["build_requirements"],["setuptools"])

    def test_external_score_and_limits(self):
        result=evaluation.evaluate(self.record())
        self.assertEqual(result["independence"],"not_authenticated")
        self.assertEqual(result["evidence_content"],"not_inspected")
        self.assertEqual(result["metrics"]["full_replay"]["invalid_detection_rate"],1)
        self.assertIsNone(result["metrics"]["full_replay"]["valid_acceptance_rate"])
        self.assertEqual(result["scientific_status"],"UNASSURED")

    def test_duplicate_rejected(self):
        record=self.record()
        record["observations"].append(copy.deepcopy(record["observations"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate"):
            evaluation.evaluate(record)

    def test_unmatched_methods_rejected(self):
        record=self.record()
        del record["observations"][0]["accepted"]["manifest_only"]
        with self.assertRaisesRegex(ValueError,"unmatched"):
            evaluation.evaluate(record)

    def test_nonboolean_rejected(self):
        record=self.record()
        record["observations"][0]["accepted"]["accept_all"]=1
        with self.assertRaisesRegex(ValueError,"outcome"):
            evaluation.evaluate(record)


if __name__=="__main__":
    unittest.main()
