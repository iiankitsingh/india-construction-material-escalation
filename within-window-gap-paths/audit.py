"""Independent selected-vintage and telescoping exact-rational prefix oracle."""
import argparse,csv,hashlib,json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))

def audit(root,out):
    fingerprints={'data/observations_all_vintages.csv':'caf883fd7ff7d593b19de75f6da50dc8784f63efb0eba93d229a330b43babd94','results/indices.csv':'90ae8e95c13e2920ebc4eb8096ecfa43758480706bb3a675cb8b9ce74f821b4c','results/windows.csv':'6d453452e356ed4bfcdda9de6c4d287da867e98890b4782cd790ae29f8a1898d','results/selected_vintages.csv':'8397cb8caefe88a3b4a7363e5e18a33271c8aba3a40bf863eeaa1262fa5e3209'}
    for p,d in fingerprints.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==d
    names=('cement_lime_plaster','mild_steel_long','clay_building','glass','wood_panels','paints_coatings','concrete_articles','all_commodities','fuel_power')
    months=[f'{2022+(3+i)//12}-{(3+i)%12+1:02}' for i in range(48)]
    grouped=defaultdict(dict)
    for row in read(root/'data/observations_all_vintages.csv'):
        m,s=row['month'],row['series']
        if m not in months or s not in names:continue
        value=Fraction(row['index']);flag=int(row['provisional']);bulletin=int(row['bulletin_id']);assert value>0 and flag in (0,1)
        cell=grouped[m,s]
        if bulletin in cell:assert cell[bulletin]==(flag,value)
        cell[bulletin]=(flag,value)
    assert set(grouped)=={(m,s) for m in months for s in names}
    chosen={}
    for key,versions in grouped.items():
        final=[(i,v) for i,v in versions.items() if v[0]==0];pool=final or list(versions.items());bulletin,(flag,value)=max(pool,key=lambda x:x[0]);chosen[key]=(bulletin,flag,value)
    selected=read(root/'results/selected_vintages.csv');assert len(selected)==432
    seen=set()
    for r in selected:
        k=(r['month'],r['series']);assert k not in seen;seen.add(k);assert chosen[k]==(int(r['bulletin_id']),int(r['provisional']),Fraction(r['index']))
    assert seen==set(chosen) and sum(v[1] for v in chosen.values())==9
    indices=read(root/'results/indices.csv');assert [r['month'] for r in indices]==months
    for r in indices:
        for k in names:assert Fraction(r[k])==chosen[r['month'],k][2]
    weights={'balanced':tuple(map(Fraction,('.25','.30','.15','.05','.10','.05','.10'))),'structural':tuple(map(Fraction,('.30','.45','.10','.03','.04','.03','.05'))),'finishing':tuple(map(Fraction,('.15','.15','.15','.15','.20','.10','.10')))}
    archive=read(root/'results/windows.csv');a={(r['profile'],int(r['horizon_months']),r['start'],r['end']):r for r in archive};assert len(a)==len(archive)==324
    result=read(out/'summary.csv');summary={(r['profile'],int(r['horizon_months'])):r for r in result};assert len(summary)==len(result)==9
    npoints=nwindows=nfields=0
    def nearest90(vals):return sorted(vals)[-((-9*len(vals))//10)-1]
    def med(vals):
        v=sorted(vals);n=len(v);return (v[(n-1)//2]+v[n//2])/2
    for profile,w in weights.items():
        assert sum(w)==1
        for h in (6,12,18):
            cohorts=[]
            for i in range(48-h):
                chained=[Fraction(1)]*8;prefix=[]
                for j in range(i+1,i+h+1):
                    for z,k in enumerate(names[:8]):chained[z]*=chosen[months[j],k][2]/chosen[months[j-1],k][2]
                    relative=sum(x*y for x,y in zip(w,chained[:7]));headline=chained[7]
                    prefix.append(100*(relative-headline));npoints+=1
                old=a.pop((profile,h,months[i],months[i+h]));assert abs(Fraction(old['basket_pct'])-100*(relative-1))<=Fraction(1,10**24);assert abs(Fraction(old['wpi_pct'])-100*(headline-1))<=Fraction(1,10**24);assert abs(Fraction(old['gap_pp'])-prefix[-1])<=Fraction(1,10**24);nfields+=3
                cohorts.append(prefix);nwindows+=1
            r=summary[profile,h];n=len(cohorts);assert int(r['window_count'])==n and int(r['prefix_points'])==n*h
            last=[p[-1] for p in cohorts];ab=[abs(v) for v in last];peak=[max(abs(x) for x in p) for p in cohorts];diff=[m-x for m,x in zip(peak,ab)];assert all(v>=0 for v in diff)
            direction=[{(v>0)-(v<0) for v in p if v} for p in cohorts]
            counts={'terminal_is_peak_including_ties':diff.count(0),'strict_intermediate_peak_gt_terminal':sum(v>0 for v in diff),'both_sign_paths':direction.count({-1,1}),'positive_only_paths':direction.count({1}),'negative_only_paths':direction.count({-1}),'all_zero_paths':direction.count(set()),'opposite_sign_interim_vs_nonzero_terminal':sum(any(x*p[-1]<0 for x in p[:-1]) for p in cohorts),'positive_terminal':sum(v>0 for v in last),'negative_terminal':sum(v<0 for v in last),'zero_terminal':last.count(0),'zero_terminal_nonzero_interim':sum(p[-1]==0 and any(p[:-1]) for p in cohorts),'excess_gt_1pp':sum(v>1 for v in diff),'excess_gt_2pp':sum(v>2 for v in diff)}
            for field,value in counts.items():assert int(r[field])==value,(profile,h,field)
            assert sum(counts[k] for k in ('both_sign_paths','positive_only_paths','negative_only_paths','all_zero_paths'))==n
            assert counts['terminal_is_peak_including_ties']+counts['strict_intermediate_peak_gt_terminal']==n
            stats={'median_excess_pp_exact':med(diff),'p90_excess_pp_exact':nearest90(diff),'max_excess_pp_exact':max(diff),'mean_abs_terminal_pp_exact':sum(ab)/n,'mean_peak_abs_pp_exact':sum(peak)/n,'median_abs_terminal_pp_exact':med(ab),'p90_abs_terminal_pp_exact':nearest90(ab),'median_peak_abs_pp_exact':med(peak),'p90_peak_abs_pp_exact':nearest90(peak),'fraction_excess_gt_1pp_exact':Fraction(counts['excess_gt_1pp'],n),'fraction_excess_gt_2pp_exact':Fraction(counts['excess_gt_2pp'],n)}
            for field,value in stats.items():assert Fraction(r[field])==value,(profile,h,field)
    assert not a and (nwindows,npoints,nfields)==(324,3672,972)
    coverage=json.loads((out/'coverage.json').read_text());assert coverage=={'snapshot_sha256':fingerprints,'months':48,'selected_cells':432,'profiles':3,'window_endpoints':324,'archived_endpoint_fields_checked':972,'prefix_points':3672,'aggregate_cohorts':9}
    print('PASS: 432 original selected vintage cells (9 provisional), 3,672 telescoping prefix computations, 324 archived endpoints / 972 original fields, nine exact aggregate cohorts; no source or individual paths emitted')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,default=ROOT);p.add_argument('--out',type=Path,required=True);a=p.parse_args();audit(a.source,a.out)
