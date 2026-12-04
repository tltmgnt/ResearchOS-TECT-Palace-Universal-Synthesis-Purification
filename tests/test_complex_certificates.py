"""Developer tests of bounded finite complexes; no physical validation."""
from copy import deepcopy
import unittest

import complex_certificates as cc


class ComplexCertificateTests(unittest.TestCase):
    def test_fixed_complexes(self):
        expected={"circle":([1,1],0),"disk":([1,0,0],1),
                  "double_face":([1,0,1],2),"empty":([0],0)}
        for name,dims,maps in cc.fixtures():
            c=cc.build(dims,maps)
            self.assertEqual(c,cc.build(dims,maps))
            result=cc.check(dims,maps,c)
            self.assertEqual((result["betti"],result["euler"]),expected[name])

    def test_all_two_by_two_pairs(self):
        matrices=[[[bool(mask & (1<<(2*i+j))) for j in range(2)]
                   for i in range(2)] for mask in range(16)]
        count=0
        for a in matrices:
            for d in matrices:
                valid=all(sum(a[i][t] and d[t][j] for t in range(2))%2==0
                          for i in range(2) for j in range(2))
                if not valid:
                    with self.assertRaisesRegex(ValueError,"nonzero consecutive"):
                        cc.build([2,2,2],[a,d])
                    continue
                count+=1
                c=cc.build([2,2,2],[a,d])
                result=cc.check([2,2,2],[a,d],c)
                self.assertEqual(result["euler"],2)
                self.assertEqual(sum((-1)**i*b for i,b in enumerate(result["betti"])),2)
        self.assertEqual(count,58)

    def test_tampering(self):
        _,dims,maps=cc.fixtures()[2]
        c=cc.build(dims,maps)
        for key in ("betti","ranks","euler_chain","euler_homology","degrees"):
            bad=deepcopy(c)
            if key=="degrees":
                bad[key].pop()
            elif type(bad[key]) is list:
                bad[key][0]+=1
            else:
                bad[key]+=1
            with self.subTest(key=key),self.assertRaises(ValueError):
                cc.check(dims,maps,bad)

    def test_degree_endpoints_and_bounds(self):
        for dims,maps in (([2],[]),([0,2,0],[[],[[],[]]]),([0,0,0],[[],[]])):
            c=cc.build(dims,maps)
            self.assertEqual(c["betti"],dims)
            self.assertEqual(c["ranks"],[0]*(len(dims)+1))
        for dims,maps in (([],[]),([True],[]),([129],[]),([128,128,1],[[],[]]),
                          ([1,1],[]),([1,1],[[[1]]])):
            with self.subTest(dims=dims,maps=maps),self.assertRaises(ValueError):
                cc.build(dims,maps)


if __name__=="__main__":
    unittest.main()
