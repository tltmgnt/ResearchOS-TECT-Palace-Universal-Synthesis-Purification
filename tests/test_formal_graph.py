import os
from pathlib import Path
import tempfile
import unittest

import evidence_topology as topology
import formal_graph as formal
import graph_witnesses as witnesses
import palace


class GraphContractTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        palace.demo(self.root/"demo")
        self.snapshots=topology.bundle_snapshots(self.root/"demo")

    def test_leaf_order(self):
        edges=[[0,1],[0,2],[1,2],[2,3]]
        cert=witnesses.make_certificate(4,edges)
        order=formal.leaf_order(4,edges,cert["forest"])
        left=set(cert["forest"])
        for v,i in order:
            self.assertEqual([j for j in left if v in edges[j]],[i])
            left.remove(i)
        self.assertFalse(left)

    def test_deterministic_full_projection_source(self):
        code,names,binding=formal.source_for(self.snapshots)
        self.assertEqual((code,names,binding),formal.source_for(self.snapshots))
        self.assertEqual(len(names),10)
        self.assertEqual(binding["cases"]["full_graph"]["edges"],18)
        self.assertEqual(binding["cases"]["evidence_projection"]["edges"],15)
        self.assertIn(b"(e17 : Bool)",code)
        self.assertIn(b"theorem full_graph_expansion",code)

    def test_scope_rejects_acyclic_graph(self):
        edges=[[0,1]]
        case={"vertices":["a","b"],"edges":edges,
              "certificate":witnesses.make_certificate(2,edges)}
        with self.assertRaisesRegex(ValueError,"one-cycle"):
            formal.emit_case("full_graph",case)

    def test_axiom_parser_fail_closed(self):
        name="Palace.Test"
        line="'"+name+"' does not depend on any axioms"
        self.assertEqual(formal.parse_axioms(line,[name]),{name:[]})
        for output in ("",line+"\n"+line,"'Palace.Test' depends on axioms: [sorryAx]"):
            with self.assertRaises(ValueError):
                formal.parse_axioms(output,[name])

    def test_schedule_contract_inventory(self):
        code,names,_=formal.source_for(self.snapshots)
        for name in ("parityZero","scheduleZero","forestZeroFromSchedule","reconstructFromSchedule"):
            self.assertIn("Palace.GraphContract."+name,names)
            self.assertIn(("theorem "+name).encode(),code)
        self.assertIn(b"inductive Schedule",code)

    def test_no_kernel_no_certificate(self):
        with self.assertRaisesRegex(ValueError,"actual Lean"):
            formal.build(self.snapshots,None)

    @unittest.skipUnless(os.environ.get("PALACE_LEAN"),"actual Lean required")
    def test_actual_full_projection_kernel_and_replay(self):
        lean=os.environ["PALACE_LEAN"]
        files=formal.build(self.snapshots,lean)
        out=self.root/"formal"
        palace.write_bundle(files,out)
        report=formal.verify(self.snapshots,lean,out)
        self.assertEqual(len(report["theorem_names"]),10)
        self.assertTrue(report["forest_zero_derived_from_elimination_schedule"])
        self.assertFalse(report["all_spanning_forests_admit_schedule_formally_proved"])
        self.assertEqual(set(report["theorem_names"]),set(report["transitive_axioms"]))
        self.assertTrue(all(x==[] for x in report["transitive_axioms"].values()))
        self.assertFalse(report["general_graph_theorem_unconditional"])
        self.assertFalse(report["h0_kernel_certified"])
        self.assertEqual(report["scientific_status"],"UNASSURED")


if __name__=="__main__":
    unittest.main()
