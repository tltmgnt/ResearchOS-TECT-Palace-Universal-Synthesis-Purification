"""Synthetic barcode rank roundtrip tests, not interval basis certification."""
from copy import deepcopy
import unittest

import homology_maps as hm
import persistence_intervals as pi


def rows_for(n,d,intervals):
    rows=[]
    for i in range(n):
        for j in range(i,n):
            ranks=[sum(v["multiplicity"] for v in intervals if v["degree"]==k
                and v["birth"]<=i and j<=v["last"]) for k in range(d)]
            rows.append({"start":i,"end":j,"ranks":ranks})
    return [r["ranks"][:] for r in rows if r["start"]==r["end"]],rows


class PersistenceIntervalTests(unittest.TestCase):
    def test_fixture_and_replay(self):
        stages,links=hm.fixture()
        cert=pi.build(stages,links)
        self.assertEqual(cert["intervals"],[
            {"degree":0,"birth":0,"last":2,"multiplicity":1},
            {"degree":1,"birth":0,"last":0,"multiplicity":1},
            {"degree":2,"birth":2,"last":2,"multiplicity":1}])
        result=pi.verify(stages,links,cert)
        self.assertTrue(result["rank_roundtrip_checked"])
        self.assertFalse(result["interval_basis_isomorphism_checked"])
        bad=deepcopy(cert)
        bad["intervals"][0]["last"]=1
        with self.assertRaisesRegex(ValueError,"rank reconstruction"):
            pi.verify(stages,links,bad)

    def test_all_three_stage_interval_supports(self):
        pairs=[(i,j) for i in range(3) for j in range(i,3)]
        for mask in range(1<<len(pairs)):
            intervals=[{"degree":0,"birth":i,"last":j,"multiplicity":1}
                       for k,(i,j) in enumerate(pairs) if mask & (1<<k)]
            b,r=rows_for(3,1,intervals)
            self.assertEqual(pi.reconstruct(b,r),intervals)
            self.assertTrue(pi.check(b,r,intervals)["rank_roundtrip_checked"])

    def test_multidegree_multiplicity_and_endpoints(self):
        intervals=[{"degree":0,"birth":0,"last":7,"multiplicity":3},
                   {"degree":0,"birth":2,"last":4,"multiplicity":2},
                   {"degree":2,"birth":7,"last":7,"multiplicity":1}]
        b,r=rows_for(8,3,intervals)
        self.assertEqual(pi.reconstruct(b,r),intervals)
        b,r=rows_for(1,2,[])
        self.assertEqual(pi.reconstruct(b,r),[])

    def test_impossible_rank_table(self):
        b=[[1],[1],[1]]
        r=[{"start":i,"end":j,"ranks":[int((i,j)!=(0,2))]}
           for i in range(3) for j in range(i,3)]
        with self.assertRaisesRegex(ValueError,"negative interval multiplicity"):
            pi.reconstruct(b,r)

    def test_rank_and_interval_validation(self):
        intervals=[{"degree":0,"birth":0,"last":1,"multiplicity":2}]
        b,r=rows_for(2,1,intervals)
        for bad in (r[::-1],r[:-1], [dict(r[0],ranks=[True])]+r[1:],
                    [dict(r[0],ranks=[1])]+r[1:]):
            with self.assertRaises(ValueError):
                pi.reconstruct(b,bad)
        for bad in (intervals+intervals,[],[dict(intervals[0],last=2)],
                    [dict(intervals[0],multiplicity=True)],[dict(intervals[0],multiplicity=1)]):
            with self.assertRaises(ValueError):
                pi.check(b,r,bad)


if __name__=="__main__":
    unittest.main()
