"""Synthetic finite homology map regressions."""
from copy import deepcopy
import unittest

import homology_maps as hm
import matrix_certificates as mc


def apply(a,x):
    return tuple(bool(sum(u and v for u,v in zip(row,x))%2) for row in a)


def vectors(m):
    return [tuple(bool(i & (1<<j)) for j in range(m)) for i in range(1<<m)]


class HomologyMapTests(unittest.TestCase):
    def test_three_stage_persistence(self):
        stages,links=hm.fixture()
        c=hm.persistence(stages,links)
        self.assertEqual(c["betti"],[[1,1,0],[1,0,0],[1,0,1]])
        self.assertEqual(c["rank_table"],[
            {"start":0,"end":0,"ranks":[1,1,0]},
            {"start":0,"end":1,"ranks":[1,0,0]},
            {"start":0,"end":2,"ranks":[1,0,0]},
            {"start":1,"end":1,"ranks":[1,0,0]},
            {"start":1,"end":2,"ranks":[1,0,0]},
            {"start":2,"end":2,"ranks":[1,0,1]}])
        self.assertTrue(hm.verify_persistence(stages,links,c)["certificate_checked"])

    def test_cycle_action_on_all_small_vectors(self):
        stages,links=hm.fixture()
        for i,f in enumerate(links):
            c=hm.build(stages[i],stages[i+1],f)
            for k,m in enumerate(stages[i][0]):
                a=stages[i][1][k-1] if k else []
                at=stages[i+1][1][k-1] if k else []
                qs=c["source"]["degrees"][k]["quotient_coordinates"]
                qt=c["target"]["degrees"][k]["quotient_coordinates"]
                for x in vectors(m):
                    if not any(apply(a,x)):
                        y=apply(f[k],x)
                        self.assertFalse(any(apply(at,y)))
                        self.assertEqual(apply(qt,y),apply(c["induced"][k],apply(qs,x)))

    def test_all_degree_zero_maps(self):
        source=([2],[]);target=([2],[])
        for mask in range(16):
            f=[[bool(mask & (1<<(2*i+j))) for j in range(2)] for i in range(2)]
            c=hm.build(source,target,[f])
            self.assertEqual(c["ranks"][0],mc.build(f,2)["rank"])
            qs=c["source"]["degrees"][0]["quotient_coordinates"]
            qt=c["target"]["degrees"][0]["quotient_coordinates"]
            for x in vectors(2):
                self.assertEqual(apply(c["induced"][0],apply(qs,x)),apply(qt,apply(f,x)))

    def test_noncommuting_map_and_tampering(self):
        stages,links=hm.fixture()
        bad=deepcopy(links[0]);bad[0][0][0]=False
        with self.assertRaisesRegex(ValueError,"does not commute"):
            hm.build(stages[0],stages[1],bad)
        c=hm.persistence(stages,links)
        bad=deepcopy(c);bad["rank_table"][1]["ranks"][1]=1
        with self.assertRaisesRegex(ValueError,"replay mismatch"):
            hm.verify_persistence(stages,links,bad)
        step=deepcopy(c["steps"][0]);step["induced"][0][0][0]=False
        with self.assertRaisesRegex(ValueError,"induced map mismatch"):
            hm.check(stages[0],stages[1],links[0],step)

    def test_degenerate_and_bounds(self):
        c=hm.persistence([([0],[])],[])
        self.assertEqual(c["rank_table"],[{"start":0,"end":0,"ranks":[0]}])
        with self.assertRaisesRegex(ValueError,"invalid sequence"):
            hm.persistence([([0],[])]*9,[[[]]]*8)
        with self.assertRaisesRegex(ValueError,"matching degree"):
            hm.build(([0],[]),([0,0],[[]]),[[]])


if __name__=="__main__":
    unittest.main()
