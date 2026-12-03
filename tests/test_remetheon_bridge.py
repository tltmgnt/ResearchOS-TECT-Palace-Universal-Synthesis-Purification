import json
import os
from pathlib import Path
import tempfile
import unittest

import evidence_topology as topo
import palace
import remetheon_bridge as bridge

class ProjectionTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.bundle=self.root/"demo"
        palace.demo(self.bundle)
        self.snapshots=topo.bundle_snapshots(self.bundle)

    def test_full_rank(self):
        graph,_=topo.analyze(self.snapshots)
        vertices,pairs=bridge.projection(graph)
        self.assertEqual(bridge.rank_check(vertices,pairs),
                         {"vertices":17,"edges":15,"incidence_rank":14,"h0":3,"h1":1})

    def test_bounded_projection_keeps_exclusions(self):
        manifest,report=bridge.prepare(self.snapshots,{"cases":[]})
        self.assertEqual(len(manifest["cases"]),3)
        self.assertEqual(sorted(c["expected_h1"] for c in manifest["cases"]),[0,0,1])
        self.assertEqual(sum(len(m["excluded_vertices"]) for m in report["mapping"]),5)
        self.assertEqual(report["omitted_components"],[])
        self.assertFalse(report["full_graph_kernel_certified"])
        self.assertEqual(report["scientific_status"],"UNASSURED")

    def test_disconnected_rank(self):
        self.assertEqual(bridge.rank_check(["a","b","c"],[("a","b")])["h0"],2)
        self.assertEqual(bridge.rank_check(["a","b","c"],[("a","b"),("a","c"),("b","c")])["h1"],1)

    def test_no_supported_cases_never_certifies(self):
        report,code=bridge.invoke({},{"cases":[]})
        self.assertEqual(report["formal_status"],"NO_SUPPORTED_CASES")
        self.assertFalse(report["kernel_checked"])
        self.assertIsNone(code)

    def test_rank_budget(self):
        with self.assertRaisesRegex(ValueError,"resource bound"):
            bridge.rank_check(list(range(2049)),[])

    @unittest.skipUnless(os.environ.get("PALACE_REMETHEON"),"pinned REMETHEON checkout unavailable")
    def test_actual_pinned_preflight_and_replay(self):
        checkout=os.environ["PALACE_REMETHEON"]
        files=bridge.build(self.snapshots,checkout)
        upstream=json.loads(files["upstream-report.json"])
        self.assertEqual(upstream["formal_status"],"NOT_RUN")
        self.assertEqual(upstream["total_graphs"],3)
        self.assertFalse(upstream["kernel_checked"])
        self.assertEqual(upstream["formal_theorem_count"],0)
        out=self.root/"bridge"
        palace.write_bundle(files,out)
        self.assertTrue(bridge.verify(self.snapshots,checkout,out))
        (out/"upstream-report.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"replay mismatch"):
            bridge.verify(self.snapshots,checkout,out)

if __name__=="__main__":
    unittest.main()
