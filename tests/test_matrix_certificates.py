"""Developer regression tests, not independent scientific evaluation."""
from copy import deepcopy
import unittest

import matrix_certificates as cert


def apply(a, x):
    return tuple(bool(sum(u and v for u,v in zip(row,x)) % 2) for row in a)


def vectors(m):
    return [tuple(bool(i & (1<<j)) for j in range(m)) for i in range(1<<m)]


class MatrixCertificateTests(unittest.TestCase):
    def test_all_small_rectangles(self):
        for n,m in ((0,0),(0,3),(3,0),(1,3),(3,1),(2,3),(3,2),(3,3)):
            xs=vectors(m)
            for mask in range(1<<(n*m)):
                a=[[bool(mask & (1<<(i*m+j))) for j in range(m)] for i in range(n)]
                c=cert.build(a,m)
                self.assertEqual(c,cert.build(a,m))
                im={apply(a,x) for x in xs}
                ker={x for x in xs if not any(apply(a,x))}
                self.assertEqual(len(im),1<<c["rank"])
                self.assertEqual(len(ker),1<<c["nullity"])
                self.assertEqual(im,{apply(c["basis"],v) for v in vectors(c["rank"])})
                self.assertEqual(ker,{apply(c["kernel"],v) for v in vectors(c["nullity"])})
                for x in xs:
                    self.assertEqual(apply(c["decode"],apply(c["encode"],x)),x)

    def test_tampering_rejected(self):
        a=[[True,False,True],[False,True,True]]
        c=cert.build(a,3)
        for key in ("basis","coordinates","left_inverse","section","kernel",
                    "kernel_read","decode","encode","boundary_blocks"):
            d=deepcopy(c)
            d[key][0][0]=not d[key][0][0]
            with self.subTest(key=key),self.assertRaises(ValueError):
                cert.check(a,3,d)
        for key,val in (("rank",True),("selected",[0,0]),("free",[0]),("nullity",2)):
            d=deepcopy(c);d[key]=val
            with self.subTest(key=key),self.assertRaises(ValueError):
                cert.check(a,3,d)

    def test_large_non_enumerated_case(self):
        n,m=64,96
        a=[[((i+1)*(j+3)%17)<8 for j in range(m)] for i in range(n)]
        c=cert.build(a,m)
        self.assertEqual(c["rank"]+c["nullity"],m)
        self.assertEqual(cert.check(a,m,c)["rank"],c["rank"])
        self.assertFalse(cert.check(a,m,c)["python_formally_refined"])

    def test_shape_rejection(self):
        for a,m in (([[1]],1),([[True],[]],1),([],129),([],True)):
            with self.subTest(a=a,m=m),self.assertRaises(ValueError):
                cert.build(a,m)


if __name__=="__main__":
    unittest.main()
