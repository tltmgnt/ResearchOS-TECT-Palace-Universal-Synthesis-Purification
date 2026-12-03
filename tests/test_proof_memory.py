from contextlib import closing
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import evidence_topology as topo
import palace
import proof_memory as memory
import remetheon_bridge as bridge

class MemoryTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.bundle=self.root/"demo"
        palace.demo(self.bundle)
        self.snapshots=topo.bundle_snapshots(self.bundle)
        self.path=self.root/"memory.sqlite"
        self.db=memory.connect(self.path)
        self.addCleanup(self.db.close)

    def fixture(self):
        # Fabricated software fixture for registry behavior, NOT kernel evidence.
        report={"mapping":[{"excluded_vertices":["x"]}],"omitted_components":[],
                "formal_status":"NOT_RUN","kernel_checked_selected_cases":False}
        return {"report.json":palace.encode(report),
                "upstream-report.json":palace.encode({"kernel_checked":False})}

    def test_content_identity_restart_and_fresh_replay(self):
        with patch.object(bridge,"build",side_effect=lambda *a:self.fixture()) as build:
            rid=memory.admit(self.db,self.snapshots,"unused")
            self.assertEqual(memory.admit(self.db,self.snapshots,"unused"),rid)
            with closing(memory.connect(self.path)) as db:
                self.assertEqual(memory.candidates(db,self.snapshots),[rid])
                self.assertEqual(memory.candidates(db,self.snapshots,"lean"),[])
                self.assertIn("memory-manifest.json",memory.replay(db,rid,self.snapshots,"unused"))
            self.assertEqual(build.call_count,3)

    def test_tamper_rejected_before_replay(self):
        with patch.object(bridge,"build",return_value=self.fixture()) as build:
            rid=memory.admit(self.db,self.snapshots,"unused")
            with self.db:
                self.db.execute("UPDATE artifacts SET data=? WHERE name='report.json'",(b"{}",))
            with self.assertRaisesRegex(ValueError,"artifact mismatch"):
                memory.replay(self.db,rid,self.snapshots,"unused")
            self.assertEqual(build.call_count,1)

    def test_quarantine_blocks_lookup_and_replay(self):
        with patch.object(bridge,"build",return_value=self.fixture()):
            rid=memory.admit(self.db,self.snapshots,"unused")
            memory.quarantine(self.db,rid,"Synthetic review blocker")
            self.assertEqual(memory.candidates(self.db,self.snapshots),[])
            with self.assertRaisesRegex(ValueError,"quarantined"):
                memory.replay(self.db,rid,self.snapshots,"unused")

    def test_changed_subject_rejected(self):
        with patch.object(bridge,"build",return_value=self.fixture()):
            rid=memory.admit(self.db,self.snapshots,"unused")
            different=[{**self.snapshots[0],"bundle_digest":"0"*64}]
            with self.assertRaisesRegex(ValueError,"subject or replay"):
                memory.replay(self.db,rid,different,"unused")

    def test_fresh_replay_difference(self):
        with patch.object(bridge,"build",return_value=self.fixture()):
            rid=memory.admit(self.db,self.snapshots,"unused")
        changed=self.fixture()
        changed["extra.json"]=b"{}"
        with patch.object(bridge,"build",return_value=changed):
            with self.assertRaisesRegex(ValueError,"fresh replay differs"):
                memory.replay(self.db,rid,self.snapshots,"unused")

    def test_obligation_boundaries(self):
        report=memory.obligations(self.fixture())
        states={r["id"]:r["status"] for r in report["obligations"]}
        self.assertEqual(states["kernel"],"not_established")
        self.assertEqual(states["coverage"],"partial_or_missing")
        self.assertEqual(states["science"],"not_established")
        self.assertEqual(report["scientific_status"],"UNASSURED")

    @unittest.skipUnless(os.environ.get("PALACE_REMETHEON"),"pinned checkout unavailable")
    def test_actual_upstream_preflight_memory(self):
        checkout=os.environ["PALACE_REMETHEON"]
        rid=memory.admit(self.db,self.snapshots,checkout)
        result=memory.replay(self.db,rid,self.snapshots,checkout)
        report=palace.decode(result["obligations.json"])
        self.assertEqual(report["formal_status"],"NOT_RUN")
        self.assertEqual(len(report["obligations"]),8)
        self.assertEqual(memory.candidates(self.db,self.snapshots),[rid])

if __name__=="__main__":
    unittest.main()
