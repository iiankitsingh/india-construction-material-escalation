import unittest
from decimal import Decimal as D
from pathlib import Path
import csv,tempfile
import study
class TestStudy(unittest.TestCase):
 def test_no_change(self):
  self.assertEqual(study.basket_change(study.WEIGHTS["balanced"],[D(100)]*7,[D(100)]*7),0)
 def test_equal_change(self):
  for w in study.WEIGHTS.values():self.assertEqual(study.basket_change(w,[D(100)]*7,[D(110)]*7),10)
 def test_rescale(self):
  self.assertEqual(study.price_relative(D(100),D(120)),study.price_relative(D(200),D(240)))
 def test_months(self):
  self.assertEqual(len(study.MONTHS),48);self.assertEqual(study.MONTHS[-1],"2026-03")
 def test_source(self):
  with (Path(__file__).parent/"data/observations_all_vintages.csv").open() as f:r=list(csv.DictReader(f))
  d=study.select(r);self.assertEqual(len(d),432);self.assertEqual(sum(int(v["provisional"]) for v in d.values()),9)
 def test_output_lengths(self):
  with tempfile.TemporaryDirectory() as z:
   dst=Path(z);study.generate(Path(__file__).parent,dst)
   with (dst/"windows.csv").open() as f:self.assertEqual(len(list(csv.DictReader(f))),324)
if __name__=="__main__":unittest.main()
