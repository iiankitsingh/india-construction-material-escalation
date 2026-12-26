"""Observed-vintage sensitivity, exact rational arithmetic."""
import argparse,csv
from pathlib import Path
from collections import defaultdict
from fractions import Fraction as F
from statistics import median

MATERIALS=("cement_lime_plaster","mild_steel_long","clay_building","glass","wood_panels","paints_coatings","concrete_articles")
SERIES=MATERIALS+("all_commodities","fuel_power")
MONTHS=tuple(f"{y}-{m:02d}" for y in range(2022,2027) for m in range(1,13) if "2022-04"<=f"{y}-{m:02d}"<="2026-03")
WEIGHTS={"balanced":[25,30,15,5,10,5,10],"structural":[30,45,10,3,4,3,5],"finishing":[15,15,15,15,20,10,10]}
def load(path):
    cells=defaultdict(dict)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            k=(r["month"],r["series"])
            if k[0] not in MONTHS or k[1] not in SERIES:continue
            bid=int(r["bulletin_id"]); row=(F(r["index"]),int(r["provisional"]))
            if row[0]<=0 or row[1] not in (0,1):raise ValueError("bad row")
            if bid in cells[k] and cells[k][bid]!=row:raise ValueError("conflicting duplicate")
            cells[k][bid]=row
    return cells
def compare(vintages):
    if not vintages:return None
    first=min(vintages); final=[b for b,(_,p) in vintages.items() if not p]
    if not final:return (first,vintages[first],None,None)
    last=max(final)
    return first,vintages[first],last,vintages[last]
def pct(a,b):return 100*(b/a-1)
def gap(w,a,b):
    assert sum(w)==100
    return sum(F(wi,100)*pct(a[s],b[s]) for wi,s in zip(w,MATERIALS))-pct(a["all_commodities"],b["all_commodities"])
def write(path,cols,rows):
    with path.open("w",newline="") as f:
        wr=csv.writer(f,lineterminator="\n");wr.writerow(cols);wr.writerows(rows)
def run(source,out):
    raw=load(source); out.mkdir(parents=True,exist_ok=True)
    if set(raw)!={(m,s) for m in MONTHS for s in SERIES}:raise ValueError("incomplete panel")
    pairs={k:compare(raw[k]) for k in raw}
    write(out/"endpoint_vintages.csv",["month","series","first_bulletin","first_index","first_provisional","latest_final_bulletin","latest_final_index"],[(m,s,fi,fv,fp,li if li is not None else "",lv[0] if lv is not None else "") for (m,s),(fi,(fv,fp),li,lv) in sorted(pairs.items())])
    cells=[]; coverage=[]
    for s in SERIES:
        nfirst=nfinal=0; rr=[]
        for m in MONTHS:
            fi,(fv,fp),li,lv=pairs[m,s]
            nfirst+=fp
            if li is not None:nfinal+=1
            if fp and li is not None and li>fi:
                v=pct(fv,lv[0]);rr.append(v);cells.append((m,s,fi,fv,li,lv[0],v))
        coverage.append((s,len(MONTHS),nfirst,nfinal,len(rr),len(MONTHS)-len(rr),sum(rr)/len(rr) if rr else "",median(abs(x) for x in rr) if rr else "",max(map(abs,rr)) if rr else "",sum(abs(x)>F(1,2) for x in rr),sum(abs(x)>1 for x in rr)))
    write(out/"cell_revisions.csv",["month","series","first_bulletin","first_index","latest_final_bulletin","final_index","revision_pct"],cells)
    write(out/"cell_summary.csv",["series","months","first_provisional","has_final","eligible_pairs","excluded","mean_signed_pct","median_absolute_pct","max_absolute_pct","abs_gt_half","abs_gt_one"],coverage)
    windows=[]; summary=[]; cov=[]; needed=MATERIALS+("all_commodities",)
    for h in (6,12):
        eligible=[]; missing=0; no_prov=0
        for a,b in zip(MONTHS[:-h],MONTHS[h:]):
            keys=[(m,s) for m in (a,b) for s in needed]
            if any(pairs[k][2] is None for k in keys):missing+=1;continue
            if not any(pairs[k][1][1] and pairs[k][2]>pairs[k][0] for k in keys):no_prov+=1;continue
            ends=[{s:pairs[m,s][j][0] for s in needed} for j in (1,3) for m in (a,b)]
            eligible.append((a,b,*ends))
        cov.append((h,len(MONTHS)-h,len(eligible),missing,no_prov))
        for name,w in WEIGHTS.items():
            group=[]
            for a,b,fa,fb,la,lb in eligible:
                before=gap(w,fa,fb);after=gap(w,la,lb);rev=after-before
                flip=int(before*after<0);zero=int(before==0 or after==0)
                group.append((name,h,a,b,before,after,rev,flip,zero))
            windows+=group
            if group:
                largest=max(group,key=lambda x:abs(x[6]))
                summary.append((name,h,len(group),median(abs(g[6]) for g in group),max(abs(g[6]) for g in group),sum(g[7] for g in group),sum(g[8] for g in group),sum(abs(g[6])>F(1,2) for g in group),sum(abs(g[6])>1 for g in group),largest[2],largest[3]))
    write(out/"window_revisions.csv",["basket","horizon","start","end","first_gap_pp","final_gap_pp","revision_pp","strict_sign_flip","zero_endpoint_gap"],windows)
    write(out/"window_summary.csv",["basket","horizon","n","median_absolute_pp","max_absolute_pp","strict_sign_flips","zero_gap","abs_gt_half_pp","abs_gt_one_pp","max_start","max_end"],summary)
    write(out/"window_coverage.csv",["horizon","possible","eligible","missing_final","no_later_finalized_provisional"],cov)
    print(f"{len(cells)} observed cell revisions, {len(windows)} basket windows")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",required=True,type=Path);p.add_argument("--out",required=True,type=Path);a=p.parse_args();run(a.source,a.out)
