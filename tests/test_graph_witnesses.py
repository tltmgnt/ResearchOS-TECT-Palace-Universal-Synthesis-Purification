import copy
from itertools import combinations
from pathlib import Path
import tempfile
import unittest

import evidence_topology as topology
import graph_witnesses as witness
import palace


def exhaustive_oracle(n, edges):
    # Enumerate every edge subset and count even-incidence chains.
    # The number of cycles in a finite F2 vector space is 2**dimension.
    count=0
    for mask in range(1<<len(edges)):
        boundary=0
        for i,(a,b) in enumerate(edges):
            if mask & (1<<i):
                boundary ^= (1<<a)|(1<<b)
        if boundary==0:
            count+=1
    h1=count.bit_length()-1
    if count!=1<<h1:
        raise AssertionError("cycle count is not a power of two")
    return n-len(edges)+h1,h1


class WitnessTests(unittest.TestCase):
    def test_exhaustive_five_vertex_graphs(self):
        # All 1024 labeled simple graphs on five vertices, not random samples.
        possible=list(combinations(range(5),2))
        for mask in range(1<<len(possible)):
            edges=[list(e) for i,e in enumerate(possible) if mask & (1<<i)]
            cert=witness.make_certificate(5,edges)
            metrics=witness.check_certificate(5,edges,cert)
            self.assertEqual((metrics["beta0"],metrics["beta1"]),exhaustive_oracle(5,edges),mask)

    def test_empty_and_isolated(self):
        for n in (0,1,9):
            metrics=witness.check_certificate(n,[],witness.make_certificate(n,[]))
            self.assertEqual((metrics["beta0"],metrics["beta1"]),(n,0))

    def test_larger_cycle_and_disconnected_path(self):
        edges=sorted([[i,i+1] for i in range(63)]+[[0,63]]+[[i,i+1] for i in range(64,95)])
        metrics=witness.check_certificate(100,edges,witness.make_certificate(100,edges))
        self.assertEqual((metrics["beta0"],metrics["beta1"]),(6,1))
        self.assertEqual(metrics["covered_edges"],95)

    def test_nonspanning_or_cyclic_forest_rejected(self):
        edges=[[0,1],[0,2],[1,2]]
        with self.assertRaisesRegex(ValueError,"does not span"):
            witness.check_certificate(3,edges,{"forest":[0],"cycles":[]})
        with self.assertRaisesRegex(ValueError,"forest contains"):
            witness.check_certificate(3,edges,{"forest":[0,1,2],"cycles":[]})

    def test_missing_or_false_cycle_rejected(self):
        edges=[[0,1],[0,2],[1,2]]
        cert=witness.make_certificate(3,edges)
        bad=copy.deepcopy(cert);bad["cycles"]=[]
        with self.assertRaisesRegex(ValueError,"missing cycle"):
            witness.check_certificate(3,edges,bad)
        bad=copy.deepcopy(cert);bad["cycles"][0]["edges"]=[2]
        with self.assertRaisesRegex(ValueError,"nonzero cycle"):
            witness.check_certificate(3,edges,bad)

    def test_invalid_graph_inputs(self):
        for edges in ([[0,0]],[[1,0]],[[0,2]],[[0,1],[0,1]],[[False,1]]):
            with self.subTest(edges=edges),self.assertRaises(ValueError):
                witness.make_certificate(2,edges)

    def test_real_synthetic_bundle_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);palace.demo(root/"demo")
            snapshots=topology.bundle_snapshots(root/"demo")
            files=witness.build(snapshots)
            palace.write_bundle(files,root/"witness")
            report=witness.verify(snapshots,root/"witness")
            for name,expected in (("full_graph",(18,18,1,1)),("evidence_projection",(17,15,3,1))):
                m=report["cases"][name]["metrics"]
                self.assertEqual((m["vertices"],m["edges"],m["beta0"],m["beta1"]),expected)
                self.assertFalse(m["kernel_checked"])
            self.assertFalse(report["full_graph_kernel_certified"])
            (root/"witness"/"graph-witnesses.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError,"replay mismatch"):
                witness.verify(snapshots,root/"witness")


if __name__=="__main__":
    unittest.main()
