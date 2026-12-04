import copy
from pathlib import Path
import tempfile
import unittest

import evidence_custody as custody
import palace

ROOT = Path(__file__).resolve().parents[1]


class EvidenceCustodyTests(unittest.TestCase):
    def setUp(self):
        self.source = (ROOT / "fixtures/digital_shadow/synthetic.json").read_bytes()
        self.keys = (ROOT / "fixtures/evidence_custody/public_test_credentials.json").read_bytes()
        self.ledger, self.checkpoint = custody.demo_ledger(self.source, self.keys)
        self.doc = palace.decode(self.ledger)
        self.actors = custody.registry(self.keys)

    def check(self, ledger=None, checkpoint=None):
        return custody.validate(self.source, self.keys, ledger or self.ledger, checkpoint or self.checkpoint)[0]

    def resign(self, doc):
        previous = custody.ZERO
        for i, event in enumerate(doc["events"], 1):
            event["seq"], event["previous_sha256"] = i, previous
            if event["action"] == "accept_transfer" and i > 1:
                event["payload"]["offer_sha256"] = previous
            body = {k: v for k, v in event.items() if k != "mac"}
            event["mac"] = custody.signature(body, self.actors[event["actor_id"]])
            previous = custody.event_digest(event)
        cp = palace.decode(self.checkpoint)
        cp.update(event_count=len(doc["events"]), head_sha256=previous)
        return palace.encode(doc), palace.encode(cp)

    def test_valid_custody_and_review(self):
        r = self.check()
        self.assertEqual(r["event_count"], 5)
        self.assertEqual(r["current_custodian"], "demo-custodian-b")
        self.assertEqual(r["authenticated_test_review_count"], 1)
        self.assertEqual(r["counts"]["open_findings"], 6)
        self.assertEqual(r["counts"]["awaiting_review"], 5)
        self.assertEqual((r["scientific_status"], r["release_disposition"], r["authorization"]),
                         ("UNASSURED", "HOLD", "NONE"))

    def test_tampered_mac_and_payload(self):
        for field, value in (("mac", "0" * 64), ("actor_id", "demo-custodian-b")):
            with self.subTest(field=field):
                doc = copy.deepcopy(self.doc)
                doc["events"][0][field] = value
                with self.assertRaises(ValueError):
                    self.check(palace.encode(doc))

    def test_truncation_and_reordering(self):
        doc = copy.deepcopy(self.doc)
        doc["events"].pop()
        with self.assertRaises(ValueError):
            self.check(palace.encode(doc))
        doc = copy.deepcopy(self.doc)
        doc["events"][0], doc["events"][1] = doc["events"][1], doc["events"][0]
        with self.assertRaises(ValueError):
            self.check(palace.encode(doc))

    def test_rewritten_valid_mac_chain_rejected_by_retained_checkpoint(self):
        self.doc["events"][-1]["payload"]["note"] = "Changed fictional note"
        ledger, new_checkpoint = self.resign(self.doc)
        self.check(ledger, new_checkpoint)
        with self.assertRaises(ValueError):
            self.check(ledger, self.checkpoint)

    def test_role_and_approval_rejection_even_with_valid_mac(self):
        for actor, disposition in (("demo-custodian-b", "question"), ("demo-reviewer", "approve")):
            with self.subTest(actor=actor, disposition=disposition):
                doc = copy.deepcopy(self.doc)
                doc["events"][-1]["actor_id"] = actor
                doc["events"][-1]["payload"]["disposition"] = disposition
                ledger, cp = self.resign(doc)
                with self.assertRaises(ValueError):
                    self.check(ledger, cp)

    def test_wrong_recipient_and_incomplete_transfer(self):
        doc = copy.deepcopy(self.doc)
        doc["events"][3]["actor_id"] = "demo-custodian-a"
        ledger, cp = self.resign(doc)
        with self.assertRaises(ValueError):
            self.check(ledger, cp)
        doc = copy.deepcopy(self.doc)
        doc["events"] = doc["events"][:3]
        ledger, cp = self.resign(doc)
        with self.assertRaises(ValueError):
            self.check(ledger, cp)

    def test_stale_finding_and_snapshot_binding(self):
        for index, key in ((0, "snapshot_sha256"), (4, "finding_sha256")):
            doc = copy.deepcopy(self.doc)
            doc["events"][index]["payload"][key] = "0" * 64
            ledger, cp = self.resign(doc)
            with self.assertRaises(ValueError):
                self.check(ledger, cp)

    def test_context_binding(self):
        with self.assertRaises(ValueError):
            custody.validate(self.source + b"\n", self.keys, self.ledger, self.checkpoint)
        with self.assertRaises(ValueError):
            custody.validate(self.source, self.keys + b"\n", self.ledger, self.checkpoint)

    def test_replay_and_output_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out"
            files = custody.build(self.source, self.keys, self.ledger, self.checkpoint)
            palace.write_bundle(files, output)
            self.assertTrue(custody.verify(self.source, self.keys, self.ledger, self.checkpoint, output))
            self.assertEqual(files, custody.build(self.source, self.keys, self.ledger, self.checkpoint))
            self.assertNotIn("credentials.json", files)
            (output / "report.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                custody.verify(self.source, self.keys, self.ledger, self.checkpoint, output)

    def test_unsigned_source_review_rejected(self):
        source = palace.decode(self.source)
        import digital_shadow
        f = digital_shadow.analyze(self.source)["findings"][0]
        source["reviews"] = [{"id": "unsigned", "finding_id": f["id"],
                              "expected_finding_sha256": f["finding_sha256"], "reviewer_label": "fake",
                              "disposition": "question", "note": "Unsigned review"}]
        with self.assertRaises(ValueError):
            custody.validate(palace.encode(source), self.keys, self.ledger, self.checkpoint)


if __name__ == "__main__":
    unittest.main()
