import unittest
from fractions import Fraction as F
from sensitivity import optimize,bounds,classify,PROFILES,RADII
from audit_vertices import vertices

class BoundsTests(unittest.TestCase):
    def test_zero_radius(self):
        base=(2500,7500);c=(F(4),F(-2))
        self.assertEqual(optimize(c,base,0),(F(-1,2),base))
    def test_exact_known(self):
        base=(5000,5000);c=(F(-4),F(6))
        self.assertEqual(optimize(c,base,1000),(F(0),(6000,4000)))
        self.assertEqual(optimize(c,base,1000,True),(F(2),(4000,6000)))
    def test_ties(self):
        for maximum in (False,True):
            v,w=optimize((F(9),)*3,(1000,3000,6000),1000,maximum)
            self.assertEqual(v,9);self.assertEqual(sum(w),10000)
    def test_clipped(self):
        self.assertEqual(bounds((0,10000),1000),((0,9000),(1000,10000)))
    def test_sign(self):
        self.assertEqual([classify(1,2),classify(-2,-1),classify(-2,0),classify(0,1)],
                         ['positive','negative','contains_zero','contains_zero'])
    def test_vertices(self):
        coeff=(F(-7,3),F(1,2),F(11,7),F(0),F(2),F(-1,4),F(6))
        for base in PROFILES.values():
            for radius in RADII:
                scores=[sum(F(w,10000)*c for w,c in zip(v,coeff)) for v in vertices(base,radius)]
                self.assertEqual(optimize(coeff,base,radius)[0],min(scores))
                self.assertEqual(optimize(coeff,base,radius,True)[0],max(scores))
    def test_invalid(self):
        with self.assertRaises(ValueError):bounds((1,2),100)
if __name__=='__main__':unittest.main()
