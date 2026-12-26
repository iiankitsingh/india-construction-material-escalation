import unittest
from fractions import Fraction as F
from backtest import shift,select,rate,weight,forecast,MATERIALS,SERIES,WEIGHTS
class ForecastTests(unittest.TestCase):
    def test_shift(self):
        self.assertEqual(shift('2024-01',-12),'2023-01')
        self.assertEqual(shift('2024-12',1),'2025-01')
    def test_rate(self):
        self.assertEqual(rate('80','100'),25)
    def test_weight(self):
        for p in WEIGHTS:self.assertEqual(weight([F(17)]*7,p),17)
    def test_final_priority(self):
        base={'series':'glass','month':'2025-01','index':'100'}
        a=dict(base,bulletin_id='5',provisional='0');b=dict(base,bulletin_id='6',provisional='1')
        self.assertEqual(select([b,a])['2025-01','glass'],a)
    def test_newest_available(self):
        base={'series':'glass','month':'2025-01','index':'100','provisional':'1'}
        a=dict(base,bulletin_id='5');b=dict(base,bulletin_id='6')
        self.assertEqual(select([b,a])['2025-01','glass'],b)
    def test_constant(self):
        v={(m,s):{'index':'100'} for m in ['2024-06','2024-03','2023-06','2023-09'] for s in SERIES}
        self.assertEqual(set(forecast(v,'2024-06',3,'balanced').values()),{0})
    def test_exact_trend_controls(self):
        v={(m,s):{'index':val} for m,val in [('2024-06','110'),('2024-03','100'),('2023-06','100'),('2023-09','120')] for s in SERIES}
        self.assertEqual(forecast(v,'2024-06',3,'balanced'),dict(persistence=0,momentum_3m=10,momentum_12m=F(5,2),seasonal_repeat=20,headline_3m=10))
if __name__=='__main__':unittest.main()
