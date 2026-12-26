import unittest
from fractions import Fraction as F
from pathlib import Path
from study import avg,cov,load,returns,COHORTS,HEAD,FIELDS
SOURCE=Path(__file__).resolve().parent.parent/"material-comovement-source"
if not SOURCE.exists():SOURCE=Path(__file__).resolve().parent.parent
class Tests(unittest.TestCase):
    def test_cov_exact(self):
        self.assertEqual(cov([F(1),F(2),F(3)],[F(2),F(4),F(6)]),F(2))
    def test_opposed_changes(self):
        a=[F(1),F(2),F(3)];b=[F(3),F(2),F(1)];w=F(1,2)
        self.assertEqual(cov(a,b),-1)
        x=[w*(i+j) for i,j in zip(a,b)]
        self.assertEqual(cov(x,x),0)
    def test_gap_variance_identity(self):
        a=list(map(F,[0,3,-1,2]));b=list(map(F,[4,1,-2,3]));g=[x-y for x,y in zip(a,b)]
        self.assertEqual(cov(g,g),cov(a,a)+cov(b,b)-2*cov(a,b))
    def test_source_coverage(self):
        v,p=load(SOURCE);self.assertEqual(len(v),432);self.assertEqual(p,9)
    def test_fixed_cohort_lengths(self):
        v,_=load(SOURCE)
        self.assertEqual([len(returns(v,a,b,h)[HEAD]) for _,a,b,h in COHORTS],[47,36,23,23])
    def test_cov_requires_pairing(self):
        with self.assertRaises(AssertionError):cov([F(1),F(2)],[F(3)])
if __name__=="__main__":unittest.main()
