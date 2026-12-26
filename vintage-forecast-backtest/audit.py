"""Independent oracle: direct per-row queries over raw vintage records."""
import csv, math, argparse
from fractions import Fraction as F
from collections import defaultdict
from pathlib import Path
R=Path(__file__).resolve().parent
COMP=('cement_lime_plaster','mild_steel_long','clay_building','glass','wood_panels','paints_coatings','concrete_articles')
W={'balanced':(25,30,15,5,10,5,10),'structural':(30,45,10,3,4,3,5),'finishing':(15,15,15,15,20,10,10)}
MODEL={'persistence','momentum_3m','momentum_12m','seasonal_repeat','headline_3m'}
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def ordinal(x):
    y,m=x.split('-');return 12*int(y)+int(m)-1
def mon(i):return '%04d-%02d'%(i//12,i%12+1)
def audit(data,out):
    raw=read(data/'observations_all_vintages.csv');target=read(data.parent/'results/selected_vintages.csv')
    sources=defaultdict(list);final={(ordinal(r['month']),r['series']):r for r in target if r['provisional']=='0'}
    for r in raw:sources[ordinal(r['month']),r['series']].append(r)
    def lookup(i,s,b):
        elig=[r for r in sources[i,s] if int(r['bulletin_id'])<=b]
        if not elig:return None
        finals=[r for r in elig if r['provisional']=='0']
        return max(finals or elig,key=lambda r:int(r['bulletin_id']))
    provenance=read(out/'input_vintages.csv')
    actual_refs=set()
    for row in provenance:
        b=int(row['origin_bulletin']);r=lookup(ordinal(row['input_month']),row['series'],b)
        assert r is not None and int(r['bulletin_id'])<=b
        assert (r['bulletin_id'],r['index'],r['provisional'])==(row['input_bulletin'],row['index'],row['provisional'])
        actual_refs.add((b,int(row['horizon']),ordinal(row['input_month']),row['series']))
    assert len(actual_refs)==len(provenance)
    latest={}
    for row in raw:
        b=int(row['bulletin_id']);latest[b]=max(latest.get(b,0),ordinal(row['month']))
    expect=set();excluded=set();expected_refs=set()
    for b,t in latest.items():
        if not ordinal('2022-04')<=t<=ordinal('2026-03'):continue
        for h in (1,3,6):
            refs={(k,s) for k in {t,t-3,t-12,t+h-12} for s in (*COMP,'all_commodities')}
            valid=all(lookup(k,s,b) is not None for k,s in refs) and all((t+h,s) in final for s in COMP)
            if valid:
                expected_refs.update((b,h,k,s) for k,s in refs)
                expect.update((b,h,p,m) for p in W for m in MODEL)
            else:excluded.add((b,h))
    assert actual_refs==expected_refs
    assert excluded=={(int(r['origin_bulletin']),int(r['horizon'])) for r in read(out/'excluded_origins.csv')}
    measured=set();groups=defaultdict(list)
    for r in read(out/'predictions.csv'):
        b,h,p,m=int(r['origin_bulletin']),int(r['horizon']),r['profile'],r['model']
        t=ordinal(r['origin_month']);u=ordinal(r['target_month'])
        assert t==latest[b] and u-t==h
        key=b,h,p,m;assert key not in measured;measured.add(key)
        def value(k,s):return F(lookup(k,s,b)['index'])
        def relative(lo,hi,s):return value(hi,s)/value(lo,s)-1
        realized=sum(w*(F(final[u,s]['index'])/value(t,s)-1) for s,w in zip(COMP,W[p]))
        if m=='persistence':f=F(0)
        elif m=='headline_3m':f=F(100*h,3)*relative(t-3,t,'all_commodities')
        else:
            lo,hi,scale={'momentum_3m':(t-3,t,F(h,3)),'momentum_12m':(t-12,t,F(h,12)),'seasonal_repeat':(t-12,t+h-12,F(1))}[m]
            f=scale*sum(w*relative(lo,hi,s) for s,w in zip(COMP,W[p]))
        err=f-realized
        assert f==F(r['forecast_exact']) and realized==F(r['actual_exact']) and err==F(r['error_exact'])
        for k in (p,'pooled'):groups[h,k,m].append((err,abs(realized)))
    assert measured==expect
    summary=read(out/'summary.csv');assert len(summary)==len(groups)
    for r in summary:
        es=groups[int(r['horizon']),r['profile'],r['model']];n=len(es);assert n==int(r['n'])
        want=[sum(abs(e) for e,b in es)/n,math.sqrt(float(sum(e*e for e,b in es)/n)),sum(e for e,b in es)/n]
        for got,expected in zip([r['mae_pp'],r['rmse_pp'],r['bias_pp']],want):assert math.isclose(float(got),float(expected),abs_tol=1e-9)
        assert [int(r[x]) for x in ('wins_vs_persistence','ties','losses')]==[sum(abs(e)<b for e,b in es),sum(abs(e)==b for e,b in es),sum(abs(e)>b for e,b in es)]
    print(f'Independent audit: {len(measured)} exact forecasts/targets/errors, {len(actual_refs)} vintage references, {len(excluded)} exclusions, {len(summary)} metric rows match.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=R.parent/'data');p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();audit(a.data,a.out)
