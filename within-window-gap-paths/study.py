"""Exact retrospective prefix-gap summaries on original national-index windows."""
import argparse,csv,hashlib,json
from fractions import Fraction as F
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
FILES={'data/observations_all_vintages.csv':'caf883fd7ff7d593b19de75f6da50dc8784f63efb0eba93d229a330b43babd94','results/indices.csv':'90ae8e95c13e2920ebc4eb8096ecfa43758480706bb3a675cb8b9ce74f821b4c','results/windows.csv':'6d453452e356ed4bfcdda9de6c4d287da867e98890b4782cd790ae29f8a1898d','results/selected_vintages.csv':'8397cb8caefe88a3b4a7363e5e18a33271c8aba3a40bf863eeaa1262fa5e3209'}
MATERIALS=('cement_lime_plaster','mild_steel_long','clay_building','glass','wood_panels','paints_coatings','concrete_articles')
SERIES=(*MATERIALS,'all_commodities','fuel_power')
WEIGHTS={'balanced':(25,30,15,5,10,5,10),'structural':(30,45,10,3,4,3,5),'finishing':(15,15,15,15,20,10,10)}
HORIZONS=(6,12,18)
MONTHS=[f'{y}-{m:02}' for y in range(2022,2027) for m in range(1,13) if '2022-04'<=f'{y}-{m:02}'<='2026-03']

def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))

def verify(root):
    for p,expected in FILES.items():
        if hashlib.sha256((root/p).read_bytes()).hexdigest()!=expected:raise ValueError(f'Changed original snapshot: {p}')

def price_changes(start,end,w):
    if sum(w)!=100:raise ValueError('Expected original fixed shares')
    basket=sum(F(i,100)*100*(end[k]/start[k]-1) for k,i in zip(MATERIALS,w))
    headline=100*(end['all_commodities']/start['all_commodities']-1)
    return basket,headline,basket-headline

def classify(path):
    if not path:raise ValueError('Empty positive-prefix path')
    terminal=path[-1];abs_t=abs(terminal);peak=max(map(abs,path));excess=peak-abs_t
    signs=(any(v>0 for v in path),any(v<0 for v in path))
    opposite=(terminal>0 and any(v<0 for v in path[:-1])) or (terminal<0 and any(v>0 for v in path[:-1]))
    return {'terminal':terminal,'abs_terminal':abs_t,'peak':peak,'excess':excess,'positive':signs[0],'negative':signs[1],'opposite_interim':opposite,'zero_with_nonzero_interim':terminal==0 and any(v!=0 for v in path[:-1])}

def p90(values):
    v=sorted(values);return v[(9*len(v)+9)//10-1]

def mean(values):return sum(values,F(0))/len(values)

def summarize(paths):
    c=[classify(path) for path in paths];n=len(c);terminal=[r['terminal'] for r in c];abs_t=[r['abs_terminal'] for r in c];peaks=[r['peak'] for r in c];excess=[r['excess'] for r in c]
    counts=[sum(v==0 for v in excess),sum(v>0 for v in excess),sum(r['positive'] and r['negative'] for r in c),sum(r['positive'] and not r['negative'] for r in c),sum(r['negative'] and not r['positive'] for r in c),sum(not r['positive'] and not r['negative'] for r in c),sum(r['opposite_interim'] for r in c),sum(v>0 for v in terminal),sum(v<0 for v in terminal),sum(v==0 for v in terminal),sum(r['zero_with_nonzero_interim'] for r in c),sum(v>1 for v in excess),sum(v>2 for v in excess)]
    numbers=[median(excess),p90(excess),max(excess),mean(abs_t),mean(peaks),median(abs_t),p90(abs_t),median(peaks),p90(peaks)]
    return [n,sum(map(len,paths)),*counts,*map(str,numbers),str(F(counts[-2],n)),str(F(counts[-1],n))]

def build(root,out):
    verify(root);rows=read(root/'results/indices.csv');assert [r['month'] for r in rows]==MONTHS
    data={r['month']:{s:F(r[s]) for s in SERIES} for r in rows};assert all(v>0 for a in data.values() for v in a.values())
    archive=read(root/'results/windows.csv');endpoints={(r['profile'],int(r['horizon_months']),r['start'],r['end']):r for r in archive};assert len(endpoints)==len(archive)==324
    summaries=[];prefix_count=0
    for name,w in WEIGHTS.items():
        for h in HORIZONS:
            paths=[]
            for i,s in enumerate(MONTHS[:-h]):
                prefixes=[price_changes(data[s],data[MONTHS[i+j]],w) for j in range(1,h+1)]
                k=(name,h,s,MONTHS[i+h]);arch=endpoints.pop(k)
                for field,v in zip(('basket_pct','wpi_pct','gap_pp'),prefixes[-1]):
                    if abs(v-F(arch[field]))>F(1,10**24):raise ValueError('Archived endpoint mismatch')
                paths.append([x[2] for x in prefixes]);prefix_count+=len(prefixes)
            summaries.append([name,h,*summarize(paths)])
    assert not endpoints and prefix_count==3672
    out.mkdir(parents=True,exist_ok=True)
    header=['profile','horizon_months','window_count','prefix_points','terminal_is_peak_including_ties','strict_intermediate_peak_gt_terminal','both_sign_paths','positive_only_paths','negative_only_paths','all_zero_paths','opposite_sign_interim_vs_nonzero_terminal','positive_terminal','negative_terminal','zero_terminal','zero_terminal_nonzero_interim','excess_gt_1pp','excess_gt_2pp','median_excess_pp_exact','p90_excess_pp_exact','max_excess_pp_exact','mean_abs_terminal_pp_exact','mean_peak_abs_pp_exact','median_abs_terminal_pp_exact','p90_abs_terminal_pp_exact','median_peak_abs_pp_exact','p90_peak_abs_pp_exact','fraction_excess_gt_1pp_exact','fraction_excess_gt_2pp_exact']
    with (out/'summary.csv').open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(summaries)
    (out/'coverage.json').write_text(json.dumps({'snapshot_sha256':FILES,'months':48,'selected_cells':432,'profiles':3,'window_endpoints':324,'archived_endpoint_fields_checked':972,'prefix_points':3672,'aggregate_cohorts':9},sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--out',type=Path,required=True);a=p.parse_args();build(a.source,a.out)
