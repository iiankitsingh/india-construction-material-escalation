"""Exact sensitivity bounds for hypothetical construction-material baskets."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parent
MATERIALS = ('cement_lime_plaster','mild_steel_long','clay_building','glass',
             'wood_panels','paints_coatings','concrete_articles')
PROFILES = {'balanced':(2500,3000,1500,500,1000,500,1000),
            'structural':(3000,4500,1000,300,400,300,500),
            'finishing':(1500,1500,1500,1500,2000,1000,1000)}
RADII = (250,500,1000)
TOTAL=10000

def bounds(base,radius):
    if sum(base)!=TOTAL or min(base)<0 or radius<0:
        raise ValueError('Invalid base shares or radius')
    return tuple(max(0,w-radius) for w in base),tuple(min(TOTAL,w+radius) for w in base)

def optimize(coeff,base,radius,maximum=False):
    low, high = bounds(base,radius)
    w=list(low)
    remaining=TOTAL-sum(w)
    for i in sorted(range(len(w)),key=lambda i:coeff[i],reverse=maximum):
        extra=min(remaining,high[i]-w[i])
        w[i]+=extra;remaining-=extra
    if remaining:
        raise ValueError('Infeasible bounds')
    return sum(F(x,TOTAL)*c for x,c in zip(w,coeff)),tuple(w)

def classify(lo,hi):
    return 'positive' if lo>0 else 'negative' if hi<0 else 'contains_zero'

def read_indices(path):
    with path.open(newline='') as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=48 or rows[0]['month']!='2022-04' or rows[-1]['month']!='2026-03':
        raise ValueError('Expected original 48-month panel')
    return rows

def coeffs(a,b):
    headline=100*(F(b['all_commodities'])/F(a['all_commodities'])-1)
    return tuple(100*(F(b[m])/F(a[m])-1)-headline for m in MATERIALS)

def format_pct(x):return f'{float(x):.10f}'
def share(w):return ';'.join(map(str,w))

def generate(indices,out):
    rows=read_indices(indices)
    out.mkdir(parents=True,exist_ok=True)
    result=[];groups=defaultdict(list)
    for a,b in zip(rows[:-12],rows[12:]):
        c=coeffs(a,b)
        for profile,base in PROFILES.items():
            nominal=sum(F(w,TOTAL)*v for w,v in zip(base,c))
            last=(nominal,nominal)
            for radius in RADII:
                lo,lw=optimize(c,base,radius)
                hi,hw=optimize(c,base,radius,True)
                assert lo<=last[0]<=nominal<=last[1]<=hi
                last=(lo,hi)
                sign=classify(lo,hi)
                result.append([profile,radius,a['month'],b['month'],format_pct(nominal),format_pct(lo),
                               format_pct(hi),str(nominal),str(lo),str(hi),sign,share(lw),share(hw)])
                groups[profile,radius].append((lo,hi,sign))
    with (out/'bounds.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['profile','radius_bp','start','end','nominal_gap_pp','min_gap_pp','max_gap_pp',
                                    'nominal_exact','min_exact','max_exact','sign','min_weights_bp','max_weights_bp']);w.writerows(result)
    with (out/'summary.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['profile','radius_bp','windows','definitely_positive','definitely_negative',
                                    'contains_zero','min_gap_pp','max_gap_pp','mean_interval_width_pp'])
        for (p,r),vs in sorted(groups.items()):
            n=len(vs)
            w.writerow([p,r,n,*[sum(v[2]==s for v in vs) for s in ('positive','negative','contains_zero')],
                        format_pct(min(v[0] for v in vs)),format_pct(max(v[1] for v in vs)),
                        format_pct(sum(v[1]-v[0] for v in vs)/n)])
    print(f'{len(result)} exact window/profile/radius bounds; {len(groups)} summaries')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--indices',type=Path,default=ROOT.parent/'results/indices.csv')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();generate(args.indices,args.out)
