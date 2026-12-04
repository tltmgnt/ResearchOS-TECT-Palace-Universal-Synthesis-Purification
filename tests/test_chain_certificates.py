"""Synthetic finite algebra regressions, not independent evaluation."""
from copy import deepcopy
import unittest

import chain_certificates as cc
import matrix_certificates as mc


def apply(a,x):
    return tuple(bool(sum(u and v for u,v in zip(row,x))%2) for row in a)


def vectors(m):
    return [tuple(bool(i & (1<<j)) for j in range(m)) for i in range(1<<m)]


def xor(x,y):
    return tuple(a!=b for a,b in zip(x,y))


class ChainCertificateTests(unittest.TestCase):
    def test_triangle_filling_and_empty_pair(self):
        for name,a,m,d,p in cc.fixtures():
            c=cc.build(a,m,d,p)
            self.assertEqual(c,cc.build(a,m,d,p))
            self.assertEqual(cc.check(a,m,d,p,c)["betti"],int(name=="unfilled_triangle"))

    def test_all_two_by_two_chain_pairs(self):
        mats=[[[bool(mask & (1<<(2*i+j))) for j in range(2)] for i in range(2)]
              for mask in range(16)]
        xs=vectors(2)
        count=0
        for a in mats:
            for d in mats:
                if any(any(row) for row in mc._multiply(a,d,2)):
                    with self.assertRaisesRegex(ValueError,"boundary composition"):
                        cc.build(a,2,d,2)
                    continue
                count+=1
                c=cc.build(a,2,d,2)
                cycles=[x for x in xs if not any(apply(a,x))]
                boundaries={apply(d,x) for x in xs}
                q=c["quotient_coordinates"]
                j=c["representatives"]
                h=c["betti"]
                self.assertEqual({apply(q,x) for x in cycles},set(vectors(h)))
                for x in cycles:
                    for y in cycles:
                        self.assertEqual(apply(q,x)==apply(q,y),xor(x,y) in boundaries)
                for v in vectors(h):
                    self.assertFalse(any(apply(a,apply(j,v))))
                    self.assertEqual(apply(q,apply(j,v)),v)
        self.assertEqual(count,58)

    def test_chain_and_trace_corruption(self):
        _,a,m,d,p=cc.fixtures()[0]
        c=cc.build(a,m,d,p)
        for key in ("representatives","quotient_coordinates","noncycle_lift","complement_inverse"):
            bad=deepcopy(c)
            bad[key][0][0]=not bad[key][0][0]
            with self.subTest(key=key),self.assertRaises(ValueError):
                cc.check(a,m,d,p,bad)
        for key in ("reduced","transform","inverse"):
            bad=deepcopy(c["row_trace"])
            bad[key][0][0]=not bad[key][0][0]
            with self.subTest(key=key),self.assertRaises(ValueError):
                cc.check_row_trace(a,m,bad)
        bad=deepcopy(c["row_trace"])
        bad["operations"].append(["xor",0,0])
        with self.assertRaisesRegex(ValueError,"invalid row operation"):
            cc.check_row_trace(a,m,bad)

    def test_rectangular_degenerate_dimensions(self):
        for a,m,d,p in (([],3,[[False],[False],[False]],1),
                          ([[],[]],0,[],4),
                          ([[True,False,False]],3,[[False],[True],[False]],1)):
            c=cc.build(a,m,d,p)
            self.assertEqual(c["betti"],m-c["cycle_split"]["rank"]-c["boundary_split"]["rank"])
        with self.assertRaisesRegex(ValueError,"chain dimension mismatch"):
            cc.build([[True]],1,[],0)


if __name__=="__main__":
    unittest.main()
