"""Vintage-constrained, reference-month forecast backtest."""
import csv, argparse, math
from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parent
MATERIALS=('cement_lime_plaster','mild_steel_long','clay_building','glass','wood_panels','paints_coatings','concrete_articles')
SERIES=(*MATERIALS,'all_commodities')
WEIGHTS={'balanced':(25,30,15,5,10,5,10),'structural':(30,45,10,3,4,3,5),'finishing':(15,15,15,15,20,10,10)}
MODELS=('persistence','momentum_3m','momentum_12m','seasonal_repeat','headline_3m')
HORIZONS=(1,3,6)
def shift(month,k):
    y,m=map(int,month.split('-'));a=12*y+m-1+k;return f'{a//12:04d}-{a%12+1:02d}'
def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def key(r):return r['month'],r['series']
def rate(a,b):return 100*(F(b)/F(a)-1)
def select(rows):
    chosen={}
    for r in rows:
        k=key(r);order=(not int(r['provisional']),int(r['bulletin_id']))
        if k not in chosen or order>(not int(chosen[k]['provisional']),int(chosen[k]['bulletin_id'])):chosen[k]=r
    return chosen
def weight(values,profile):return sum(F(w,100)*v for w,v in zip(WEIGHTS[profile],values))
def pct(v):return f'{float(v):.10f}'
def forecast(v,t,h,p):
    get=lambda m,s:F(v[m,s]['index'])
    t3=shift(t,-3);t12=shift(t,-12);se=shift(t,h-12)
    recent=[F(h,3)*rate(get(t3,s),get(t,s)) for s in MATERIALS]
    annual=[F(h,12)*rate(get(t12,s),get(t,s)) for s in MATERIALS]
    seasonal=[rate(get(t12,s),get(se,s)) for s in MATERIALS]
    return dict(zip(MODELS,[F(0),weight(recent,p),weight(annual,p),weight(seasonal,p),F(h,3)*rate(get(t3,'all_commodities'),get(t,'all_commodities'))]))
def gen(data,out):
    raw=read(data/'observations_all_vintages.csv')
    final={key(r):r for r in read(data.parent/'results/selected_vintages.csv')}
    grouped=defaultdict(list)
    for r in raw:grouped[int(r['bulletin_id'])].append(r)
    seen=[];predictions=[];excluded=[];provenance=[];stats=defaultdict(list)
    for bid,rows in sorted(grouped.items()):
        t=max(r['month'] for r in rows)
        if t<'2022-04' or t>'2026-03':continue
        seen.extend(rows);v=select(seen)
        for h in HORIZONS:
            target=shift(t,h);months=sorted({t,shift(t,-3),shift(t,-12),shift(t,h-12)})
            inputs=[(m,s) for m in months for s in SERIES]
            missing=[f'{m}:{s}' for m,s in inputs if (m,s) not in v]
            badtarget=[s for s in MATERIALS if (target,s) not in final or int(final[target,s]['provisional'])]
            if missing or badtarget:
                excluded.append([bid,t,h,target,';'.join(missing),';'.join(badtarget)])
                continue
            for m,s in inputs:
                r=v[m,s];assert int(r['bulletin_id'])<=bid
                provenance.append([bid,t,h,m,s,r['bulletin_id'],r['index'],r['provisional']])
            for p in WEIGHTS:
                actual=weight([rate(v[t,s]['index'],final[target,s]['index']) for s in MATERIALS],p)
                fs=forecast(v,t,h,p);baseline=abs(actual)
                for model,f in fs.items():
                    err=f-actual
                    row=[bid,t,h,target,p,model,str(f),str(actual),str(err),pct(f),pct(actual),pct(err)]
                    predictions.append(row)
                    for name in (p,'pooled'):
                        stats[h,name,model].append((err,baseline))
    out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open('w',newline='') as f:w=csv.writer(f);w.writerow(header);w.writerows(rows)
    write('predictions.csv',['origin_bulletin','origin_month','horizon','target_month','profile','model','forecast_exact','actual_exact','error_exact','forecast_pp','actual_pp','error_pp'],predictions)
    write('excluded_origins.csv',['origin_bulletin','origin_month','horizon','target_month','missing_inputs','nonfinal_or_missing_targets'],excluded)
    write('input_vintages.csv',['origin_bulletin','origin_month','horizon','input_month','series','input_bulletin','index','provisional'],provenance)
    summ=[]
    for (h,p,m),vs in sorted(stats.items()):
        n=len(vs);mae=sum(abs(e) for e,b in vs)/n;mse=sum(e*e for e,b in vs)/n
        summ.append([h,p,m,n,pct(mae),f'{math.sqrt(float(mse)):.10f}',pct(sum(e for e,b in vs)/n),
                     sum(abs(e)<b for e,b in vs),sum(abs(e)==b for e,b in vs),sum(abs(e)>b for e,b in vs)])
    write('summary.csv',['horizon','profile','model','n','mae_pp','rmse_pp','bias_pp','wins_vs_persistence','ties','losses'],summ)
    print(f'{len(predictions)} predictions; {len(provenance)} vintage-qualified input references; {len(excluded)} excluded origin-horizon pairs')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=ROOT.parent/'data');p.add_argument('--out',type=Path,required=True);a=p.parse_args();gen(a.data,a.out)
