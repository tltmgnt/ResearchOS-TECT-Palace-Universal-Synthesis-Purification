import base64
import json
import os
from pathlib import Path
import tempfile
import unittest

import palace
import tect_bridge as bridge


@unittest.skipUnless(os.environ.get("PALACE_CANONICAL_CORE"), "canonical checkout not configured")
class CanonicalBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.core = bridge.load_core(os.environ["PALACE_CANONICAL_CORE"])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bundle = self.root / "demo"
        palace.demo(self.bundle)

    def test_actual_canonical_controller_and_no_promotion(self):
        files = bridge.build(self.bundle, self.core)
        envelope = json.loads(files["report.json"])
        report = envelope["canonical_report"]
        self.assertEqual(envelope["scientific_status"], "UNASSURED")
        self.assertEqual(envelope["authorization"], "NONE")
        self.assertFalse(report["execution_authorized"])
        self.assertEqual(len(report["state"]["claims"]), 3)
        states = {c["state"] for c in report["state"]["claims"].values()}
        self.assertEqual(states, {"UNVERIFIED", "CONTESTED"})
        self.assertTrue(all(e["result"] == "UNCERTAIN"
                            for e in report["state"]["evidence"].values()))
        for e in report["state"]["evidence"].values():
            meta = json.loads(base64.b64decode(e["content_base64"]))
            self.assertIn(meta["original_declaration"]["verdict"], {"supports", "contradicts"})
            self.assertEqual(e["independence"], 0)
        self.assertTrue(all(report["assurance_blockers"].values()))

    def test_exact_replay_and_tamper(self):
        out = self.root / "bridge"
        palace.write_bundle(bridge.build(self.bundle, self.core), out)
        self.assertTrue(bridge.verify(self.bundle, out, self.core))
        (out / "ledger.json").write_text("[]")
        with self.assertRaisesRegex(ValueError, "replay mismatch"):
            bridge.verify(self.bundle, out, self.core)

    def test_source_tamper_is_rejected(self):
        (self.bundle / "report.json").write_text("{}")
        with self.assertRaises(ValueError):
            bridge.build(self.bundle, self.core)

    def test_declared_observation_is_rejected(self):
        record = json.loads((self.bundle / "record.json").read_bytes())
        record["basis"] = "declared_observation"
        evidence = {p.stem: p.read_bytes() for p in (self.bundle / "evidence").glob("*.bin")}
        other = self.root / "observation"
        palace.write_bundle(palace.build(palace.encode(record), evidence), other)
        with self.assertRaisesRegex(ValueError, "synthetic records only"):
            bridge.build(other, self.core)


if __name__ == "__main__":
    unittest.main()
