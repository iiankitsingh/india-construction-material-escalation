"""Independent exhaustive vertex oracle (no imports from sensitivity.py)."""
import argparse,csv,itertools,math
from pathlib import Path
from fractions import Fraction

ROOT=Path(__file__).resolve().parent
BASE={'balanced':[2500,3000,1500,500,1000,500,1000],
      'structural':[3000,4500,1000,300,400,300,500],
      'finishing':[1500,1500,1500,1500,2000,1000,1000]}
FIELDS=('cement_lime_plaster','mild_steel_long','clay_building','glass','wood_panels','paints_coatings','concrete_articles')
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def vertices(base,r):
    lower=[max(0,x-r) for x in base];upper=[min(10000,x+r) for x in base]
    for free in range(len(base)):
        others=[i for i in range(len(base)) if i!=free]
        for bits in itertools.product((0,1),repeat=len(others)):
            w=[0]*len(base)
            for i,bit in zip(others,bits):w[i]=(lower,upper)[bit][i]
            w[free]=10000-sum(w)
            if lower[free]<=w[free]<=upper[free]:yield tuple(w)

def audit(indices,out):
    rows={r['month']:r for r in read(indices)}
    nominal={(r['profile'],r['start'],r['end']):float(r['gap_pp'])
             for r in read(ROOT.parent/'results/windows.csv') if r['horizon_months']=='12'}
    records=read(out/'bounds.csv')
    assert len(records)==324
    seen=set();evaluations=0;groups={}
    for r in records:
        p,rad,a,b=r['profile'],int(r['radius_bp']),r['start'],r['end']
        key=(p,rad,a,b);assert key not in seen;seen.add(key)
        aa,bb=rows[a],rows[b]
        h=Fraction(bb['all_commodities'])/Fraction(aa['all_commodities'])
        coeff=[(Fraction(bb[m])/Fraction(aa[m])-h) for m in FIELDS]
        den=math.lcm(*(f.denominator for f in coeff))
        numer=[int(f*den) for f in coeff]
        scores=[sum(v*n for v,n in zip(w,numer)) for w in vertices(BASE[p],rad)]
        evaluations+=len(scores)
        mn=Fraction(min(scores),den*100);mx=Fraction(max(scores),den*100)
        assert mn==Fraction(r['min_exact']) and mx==Fraction(r['max_exact'])
        center=Fraction(sum(v*n for v,n in zip(BASE[p],numer)),den*100)
        assert center==Fraction(r['nominal_exact'])
        assert math.isclose(float(center),nominal[p,a,b],abs_tol=1e-9)
        for field,ext in [('min_weights_bp',mn),('max_weights_bp',mx)]:
            w=list(map(int,r[field].split(';')))
            assert sum(w)==10000 and all(0<=x<=10000 and abs(x-y)<=rad for x,y in zip(w,BASE[p]))
            assert Fraction(sum(v*n for v,n in zip(w,numer)),den*100)==ext
        assert mn<=center<=mx
        sign='positive' if mn>0 else 'negative' if mx<0 else 'contains_zero'
        assert r['sign']==sign
        groups.setdefault((p,rad),[]).append((mn,mx,sign))
    for r in read(out/'summary.csv'):
        g=groups[r['profile'],int(r['radius_bp'])]
        assert len(g)==int(r['windows'])==36
        for col,sign in [('definitely_positive','positive'),('definitely_negative','negative'),('contains_zero','contains_zero')]:
            assert int(r[col])==sum(x[2]==sign for x in g)
        for col,expected in [('min_gap_pp',min(x[0] for x in g)),('max_gap_pp',max(x[1] for x in g)),('mean_interval_width_pp',sum(x[1]-x[0] for x in g)/36)]:
            assert math.isclose(float(r[col]),float(expected),abs_tol=1e-9)
    print(f'Independent vertex oracle: {evaluations} feasible vertex evaluations; 324 exact min/max pairs, 324 original-weight checks and 9 summaries agree.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--indices',type=Path,default=ROOT.parent/'results/indices.csv');p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();audit(a.indices,a.out)
