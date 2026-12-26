"""Exact decimal material price-relative scenario calculations."""
import csv,json
from pathlib import Path
from decimal import Decimal as D
from statistics import median
import argparse

FIELDS=("cement_lime_plaster","mild_steel_long","clay_building","glass","wood_panels","paints_coatings","concrete_articles")
SERIES=FIELDS+("all_commodities","fuel_power")
WEIGHTS={
 "balanced":("0.25","0.30","0.15","0.05","0.10","0.05","0.10"),
 "structural":("0.30","0.45","0.10","0.03","0.04","0.03","0.05"),
 "finishing":("0.15","0.15","0.15","0.15","0.20","0.10","0.10"),
}
HORIZONS=(6,12,18)
MONTHS=[f"{y}-{m:02}" for y in range(2022,2027) for m in range(1,13) if "2022-04"<=f"{y}-{m:02}"<="2026-03"]
def select(rows):
    chosen={};within={}
    for r in rows:
        k=(r["month"],r["series"])
        if k[0] not in MONTHS or k[1] not in SERIES:continue
        v=D(r["index"]);assert v>0
        vintage=(k,r["bulletin_id"])
        if vintage in within:assert within[vintage]==v,("conflicting duplicate",vintage)
        within[vintage]=v
        rank=(not int(r["provisional"]),int(r["bulletin_id"]))
        if k not in chosen or rank>chosen[k][0]:chosen[k]=(rank,r)
    assert set(chosen)=={(m,s) for m in MONTHS for s in SERIES}
    return {k:r for k,(_,r) in chosen.items()}
def price_relative(a,b):
    return D(100)*(b/a-D(1))
def basket_change(weights,start,end):
    w=[D(x) for x in weights];assert sum(w)==1
    assert len(start)==len(end)==len(w)
    return sum(x*price_relative(a,b) for x,a,b in zip(w,start,end))
def generate(root,out):
    with (root/"data/observations_all_vintages.csv").open(newline="") as f:
        rows=list(csv.DictReader(f))
    chosen=select(rows);out.mkdir(exist_ok=True,parents=True)
    data={m:{s:D(chosen[m,s]["index"]) for s in SERIES} for m in MONTHS}
    def write(name,header,rows):
        with (out/name).open("w",newline="") as f:w=csv.writer(f,lineterminator="\n");w.writerow(header);w.writerows(rows)
    write("selected_vintages.csv",list(rows[0].keys()),[list(chosen[k].values()) for k in sorted(chosen)])
    write("indices.csv",["month",*SERIES],[[m,*[data[m][s] for s in SERIES]] for m in MONTHS])
    windows=[];stats=[]
    for profile,w in WEIGHTS.items():
        for h in HORIZONS:
            group=[]
            for i,start in enumerate(MONTHS[:-h]):
                end=MONTHS[i+h];a=data[start];b=data[end]
                headline=price_relative(a["all_commodities"],b["all_commodities"])
                basket=basket_change(w,[a[f] for f in FIELDS],[b[f] for f in FIELDS])
                gap=basket-headline
                group.append([profile,h,start,end,basket,headline,gap,gap*D(100000)]) # rupees per crore
            windows.extend(group);gaps=[x[6] for x in group];abssorted=sorted(abs(x) for x in gaps);n=len(group)
            stats.append([profile,h,n,sum(gaps)/n,median(gaps),min(gaps),max(gaps),sum(x>0 for x in gaps),sum(x>D(2) for x in gaps),sum(x>D(5) for x in gaps),abssorted[(9*n+9)//10-1]])
    write("windows.csv",["profile","horizon_months","start","end","basket_pct","wpi_pct","gap_pp","gap_rupees_per_crore"],windows)
    write("window_summary.csv",["profile","horizon_months","n","mean_gap_pp","median_gap_pp","min_gap_pp","max_gap_pp","above_headline","gap_gt2pp","gap_gt5pp","p90_absolute_gap_pp"],stats)
    mat=[]
    for s in SERIES:
        twelve=[(price_relative(data[a][s],data[b][s]),a,b) for a,b in zip(MONTHS[:-12],MONTHS[12:])]
        hi=max(twelve);lo=min(twelve)
        mat.append([s,data[MONTHS[0]][s],data[MONTHS[-1]][s],price_relative(data[MONTHS[0]][s],data[MONTHS[-1]][s]),min(data[m][s] for m in MONTHS),max(data[m][s] for m in MONTHS),*hi,*lo])
    write("materials.csv",["series","first_index","last_index","period_pct","min_index","max_index","max_yoy_pct","max_yoy_start","max_yoy_end","min_yoy_pct","min_yoy_start","min_yoy_end"],mat)
    print(f"Selected {len(chosen)} observations, {sum(int(r['provisional']) for r in chosen.values())} provisional. {len(windows)} windows; {len(stats)} scenario/horizon summaries.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=Path(__file__).parent);p.add_argument("--out",type=Path,required=True);a=p.parse_args();generate(a.source,a.out)
