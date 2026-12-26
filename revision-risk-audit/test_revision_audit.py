import unittest
from fractions import Fraction as F
from revision_audit import compare,pct,gap,MATERIALS,WEIGHTS
class Controls(unittest.TestCase):
    def test_later_final_not_later_provisional(self):
        self.assertEqual(compare({1:(F(90),1),2:(F(99),0),3:(F(100),1)}),(1,(F(90),1),2,(F(99),0)))
    def test_missing_final(self):
        self.assertEqual(compare({1:(F(90),1)}),(1,(F(90),1),None,None))
    def test_latest_final(self):
        self.assertEqual(compare({1:(F(90),1),2:(F(99),0),3:(F(100),0)})[2],3)
    def test_relative(self):
        self.assertEqual(pct(F(100),F(101)),1)
    def test_identical_movement(self):
        for w in WEIGHTS.values():
            a={s:F(100) for s in MATERIALS+("all_commodities",)}
            b={s:F(120) for s in a}
            self.assertEqual(gap(w,a,b),0)
    def test_material_only(self):
        a={s:F(100) for s in MATERIALS+("all_commodities",)}
        b=a.copy();b["cement_lime_plaster"]=F(104)
        self.assertEqual(gap(WEIGHTS["balanced"],a,b),1)
if __name__=="__main__":unittest.main()
