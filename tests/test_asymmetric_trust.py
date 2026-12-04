import copy
from pathlib import Path
import tempfile
import unittest

import asymmetric_trust as trust
import palace

ROOT = Path(__file__).resolve().parents[1]


class AsymmetricTrustTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / "fixtures/digital_shadow/synthetic.json").read_bytes()
        cls.seed_raw = (ROOT / "fixtures/asymmetric_trust/public_test_seeds.json").read_bytes()
        cls.seeds = {a["id"]: a["public_test_seed_hex"] for a in palace.decode(cls.seed_raw)["actors"]}
        cls.fixture = trust.demo(cls.source, cls.seed_raw)

    def setUp(self):
        self.inputs = dict(self.fixture)

    def validate(self):
        return trust.validate(self.source, self.inputs["trust.json"], self.inputs["revocations.json"],
                              self.inputs["ledger.json"], self.inputs["checkpoint.json"],
                              self.inputs["anchor.json"])[0]

    def signed(self, kind, doc, actor):
        body = {k: v for k, v in doc.items() if k != "signature"}
        return {**body, "signature": trust.sign(kind, body, self.seeds[actor])}

    def anchor(self):
        doc = palace.decode(self.inputs["anchor.json"])
        for name, key in (("trust.json", "trust_sha256"), ("revocations.json", "revocations_sha256"),
                          ("checkpoint.json", "checkpoint_sha256")):
            doc[key] = palace.digest(self.inputs[name])
        self.inputs["anchor.json"] = palace.encode(doc)

    def checkpoint(self, actor="demo-witness"):
        cp = palace.decode(self.inputs["checkpoint.json"])
        ledger = palace.decode(self.inputs["ledger.json"])
        cp.update(ledger_sha256=palace.digest(self.inputs["ledger.json"]),
                  revocations_sha256=palace.digest(self.inputs["revocations.json"]),
                  event_count=len(ledger["events"]), head_sha256=trust.digest(ledger["events"][-1]),
                  witness_id=actor)
        self.inputs["checkpoint.json"] = palace.encode(self.signed("checkpoint", cp, actor))
        self.anchor()

    def test_valid_asymmetric_rehearsal(self):
        r = self.validate()
        self.assertEqual(r["algorithm"], "Ed25519")
        self.assertEqual(r["event_count"], 5)
        self.assertEqual(r["checkpoint_witness"], "demo-witness")
        self.assertEqual(r["revocation_authority"], "demo-authority")
        self.assertEqual(r["revoked_actor_ids"], ["demo-retired"])
        self.assertEqual(r["current_custodian"], "demo-b")
        self.assertEqual(r["counts"]["open_findings"], 6)
        self.assertEqual(r["counts"]["review_declarations"], 1)
        self.assertEqual((r["scientific_status"], r["authorization"], r["release_disposition"]),
                         ("UNASSURED", "NONE", "HOLD"))

    def test_event_tampering_even_with_signed_checkpoint(self):
        ledger = palace.decode(self.inputs["ledger.json"])
        ledger["events"][-1]["payload"]["note"] = "altered"
        self.inputs["ledger.json"] = palace.encode(ledger)
        self.checkpoint()
        with self.assertRaises(ValueError):
            self.validate()

    def test_wrong_witness_role_even_with_valid_signature(self):
        self.checkpoint("demo-authority")
        with self.assertRaisesRegex(ValueError, "unauthorized role"):
            self.validate()

    def test_checkpoint_signature_rejected(self):
        cp = palace.decode(self.inputs["checkpoint.json"])
        cp["signature"] = "0" * 128
        self.inputs["checkpoint.json"] = palace.encode(cp)
        self.anchor()
        with self.assertRaises(ValueError):
            self.validate()

    def test_revocation_signature_rejected(self):
        rev = palace.decode(self.inputs["revocations.json"])
        rev["entries"] = []
        self.inputs["revocations.json"] = palace.encode(rev)
        self.checkpoint()
        with self.assertRaises(ValueError):
            self.validate()

    def test_revoked_signer_rejected_even_for_historical_event(self):
        rev = palace.decode(self.inputs["revocations.json"])
        rev["entries"].append({"actor_id": "demo-reviewer", "effective_at": "2025-02-05T01:00:00Z",
                               "reason": "Fictional revocation after event"})
        self.inputs["revocations.json"] = palace.encode(self.signed("revocations", rev, "demo-authority"))
        self.checkpoint()
        with self.assertRaisesRegex(ValueError, "credential revoked"):
            self.validate()

    def test_expired_revocation_snapshot(self):
        anchor = palace.decode(self.inputs["anchor.json"])
        anchor["evaluation_at"] = "2025-02-10T00:00:00Z"
        self.inputs["anchor.json"] = palace.encode(anchor)
        with self.assertRaisesRegex(ValueError, "revocation snapshot not current"):
            self.validate()

    def test_retained_anchor_rejects_rewritten_ledger(self):
        old = self.inputs["anchor.json"]
        ledger = palace.decode(self.inputs["ledger.json"])
        event = ledger["events"][-1]
        event["payload"]["note"] = "rewritten and resigned"
        ledger["events"][-1] = self.signed("event", event, "demo-reviewer")
        self.inputs["ledger.json"] = palace.encode(ledger)
        self.checkpoint()
        self.validate()
        self.inputs["anchor.json"] = old
        with self.assertRaisesRegex(ValueError, "anchor mismatch"):
            self.validate()

    def test_truncation_rejected_by_retained_anchor(self):
        old = self.inputs["anchor.json"]
        ledger = palace.decode(self.inputs["ledger.json"])
        ledger["events"].pop()
        self.inputs["ledger.json"] = palace.encode(ledger)
        self.checkpoint()
        self.inputs["anchor.json"] = old
        with self.assertRaisesRegex(ValueError, "anchor mismatch"):
            self.validate()

    def test_signed_approval_still_prohibited(self):
        ledger = palace.decode(self.inputs["ledger.json"])
        event = ledger["events"][-1]
        event["payload"]["disposition"] = "approve"
        ledger["events"][-1] = self.signed("event", event, "demo-reviewer")
        self.inputs["ledger.json"] = palace.encode(ledger)
        self.checkpoint()
        with self.assertRaisesRegex(ValueError, "approval prohibited"):
            self.validate()

    def test_duplicate_key_across_roles_rejected(self):
        doc = palace.decode(self.inputs["trust.json"])
        doc["actors"][1]["public_key_hex"] = doc["actors"][0]["public_key_hex"]
        with self.assertRaisesRegex(ValueError, "duplicate public key"):
            trust.read_trust(palace.encode(doc))

    def test_domain_separation(self):
        body = {"test": "same body"}
        seed = self.seeds["demo-reviewer"]
        signed = self.signed("event", body, "demo-reviewer")
        key = trust.public_key(seed)
        trust.check_signature("event", signed, key)
        with self.assertRaises(ValueError):
            trust.check_signature("checkpoint", signed, key)

    def test_replay_and_inventory(self):
        args = [self.source] + [self.inputs[name] for name in
                ("trust.json", "revocations.json", "ledger.json", "checkpoint.json", "anchor.json")]
        expected = trust.build(*args)
        self.assertEqual(expected, trust.build(*args))
        self.assertNotIn("public_test_seeds.json", expected)
        self.assertNotIn(b"public_test_seed_hex", expected["trust.json"])
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out"
            palace.write_bundle(expected, output)
            self.assertTrue(trust.verify(*args, output))
            (output / "report.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                trust.verify(*args, output)

    def test_demo_deterministic(self):
        self.assertEqual(self.fixture, trust.demo(self.source, self.seed_raw))


if __name__ == "__main__":
    unittest.main()
