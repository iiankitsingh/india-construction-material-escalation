import unittest
from fractions import Fraction as F
from study import classify,summarize,p90,price_changes,MATERIALS,WEIGHTS

class Controls(unittest.TestCase):
    def test_peak_ties(self):
        x=classify([F(2),F(-2),F(2)]);self.assertEqual(x['excess'],0);self.assertTrue(x['opposite_interim']);self.assertTrue(x['positive'] and x['negative'])
    def test_strict_peak_and_zero_terminal(self):
        x=classify([F(-3),F(0)]);self.assertEqual(x['excess'],3);self.assertFalse(x['opposite_interim']);self.assertTrue(x['zero_with_nonzero_interim'])
    def test_zero_paths(self):
        x=classify([F(0),F(0)]);self.assertFalse(x['positive'] or x['negative']);self.assertEqual(x['peak'],0)
    def test_sign_zeros(self):
        x=classify([F(0),F(1),F(0),F(2)]);self.assertTrue(x['positive']);self.assertFalse(x['negative'] or x['opposite_interim'])
    def test_identical_relative_oracle(self):
        start={k:F(100+i) for i,k in enumerate((*MATERIALS,'all_commodities'))};end={k:v*F(11,10) for k,v in start.items()}
        for w in WEIGHTS.values():self.assertEqual(price_changes(start,end,w),(F(10),F(10),F(0)))
    def test_quantile_nearest_rank(self):
        self.assertEqual(p90(list(map(F,range(10)))),8);self.assertEqual(p90([F(3)]),3)
    def test_threshold_strict_and_counts(self):
        s=summarize([[F(2),F(1)],[F(3),F(1)],[F(4),F(1)],[F(0),F(0)]]);self.assertEqual(s[:4],[4,8,1,3]);self.assertEqual(s[-2:],[str(F(1,2)),str(F(1,4))])

if __name__=='__main__':unittest.main()
