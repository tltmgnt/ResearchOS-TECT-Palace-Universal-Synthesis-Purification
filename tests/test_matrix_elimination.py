import copy
import itertools
import random
import unittest
import matrix_elimination as e

class MatrixEliminationTests(unittest.TestCase):
    def check_case(self,m,rows):
        c=e.eliminate(m,rows)
        self.assertTrue(e.verify(m,rows,c))
        original=e.pack(m,rows)
        truth={v for v in range(1<<m) if all((v&r).bit_count()%2==0 for r in original)}
        span={0}
        for v in e.pack(m,c["kernel_basis"]):
            self.assertTrue(all((r&v).bit_count()%2==0 for r in original))
            translated={x^v for x in span}
            self.assertFalse(span&translated)
            span|=translated
        self.assertEqual(span,truth)
        self.assertEqual(c["rank"]+c["nullity"],m)
        self.assertEqual(len(truth),1<<c["nullity"])

    def test_exhaustive_small_matrices(self):
        for m in range(4):
            rows=[e.unpack(m,v) for v in range(1<<m)]
            for n in range(4):
                for a in itertools.product(rows,repeat=n):
                    self.check_case(m,list(a))

    def test_ragged_and_large(self):
        self.check_case(3,[[True],[],[False,True,False,True]])
        rng=random.Random(22)
        rows=[[bool(rng.getrandbits(1)) for _ in range(128)] for _ in range(128)]
        c=e.eliminate(128,rows)
        self.assertTrue(e.verify(128,rows,c))

    def test_reject_tamper(self):
        rows=[[True,True],[False,True]]
        c=e.eliminate(2,rows)
        for key,value in (("rank",True),("pivots",[1,0]),("operations",[]),("kernel_basis",[[True,True]])):
            bad=copy.deepcopy(c);bad[key]=value
            self.assertFalse(e.verify(2,rows,bad))
        for m,a in ((True,[]),(129,[]),(2,[[1]]),(2,[[False]*129])):
            with self.assertRaises(ValueError):e.eliminate(m,a)
