"""Independent reconstruction using decimal arithmetic and direct raw-row filtering."""
import csv,sys
from pathlib import Path
from decimal import Decimal as D, localcontext
from fractions import Fraction
from collections import defaultdict

def rows(p):
    with p.open(newline="") as f:return list(csv.DictReader(f))
def dec(x):
    x=Fraction(x);return D(x.numerator)/D(x.denominator)
def audit(source,results):
    with localcontext() as c:
        c.prec=90
        data=rows(source)
        months=[f"{y}-{m:02d}" for y in range(2022,2027) for m in range(1,13) if "2022-04"<=f"{y}-{m:02d}"<="2026-03"]
        material=["cement_lime_plaster","mild_steel_long","clay_building","glass","wood_panels","paints_coatings","concrete_articles"]
        profiles=dict(balanced=[".25",".30",".15",".05",".10",".05",".10"],structural=[".30",".45",".10",".03",".04",".03",".05"],finishing=[".15",".15",".15",".15",".20",".10",".10"])
        obs={};n=0
        for m in months:
            for s in material+["all_commodities","fuel_power"]:
                group=[r for r in data if r["month"]==m and r["series"]==s]
                early=min(group,key=lambda r:int(r["bulletin_id"]))
                end=max((r for r in group if r["provisional"]=="0"),key=lambda r:int(r["bulletin_id"]),default=None)
                obs[m,s]=(early,end)
                n+=1
        endpoint=rows(results/"endpoint_vintages.csv")
        assert len(endpoint)==n==432 and len({(r["month"],r["series"]) for r in endpoint})==n
        for r in endpoint:
            e,l=obs[r["month"],r["series"]]
            assert r["first_bulletin"]==e["bulletin_id"] and dec(r["first_index"])==D(e["index"]) and r["first_provisional"]==e["provisional"]
            assert r["latest_final_bulletin"]==(l["bulletin_id"] if l else "")
            assert dec(r["latest_final_index"])==D(l["index"]) if l else not r["latest_final_index"]
        cell_rows=rows(results/"cell_revisions.csv")
        expected_cells={(m,s) for (m,s),(e,l) in obs.items() if e["provisional"]=="1" and l and int(l["bulletin_id"])>int(e["bulletin_id"])}
        assert len(cell_rows)==len(expected_cells) and {(r["month"],r["series"]) for r in cell_rows}==expected_cells
        for r in cell_rows:
            e,l=obs[r["month"],r["series"]]
            assert abs(dec(r["revision_pct"])-100*(D(l["index"])/D(e["index"])-1))<D("1e-80")
        expected={}
        for h in [6,12]:
            for start,end in zip(months[:-h],months[h:]):
                pairs=[obs[m,s] for m in (start,end) for s in material+["all_commodities"]]
                if not all(l for e,l in pairs) or not any(e["provisional"]=="1" and int(l["bulletin_id"])>int(e["bulletin_id"]) for e,l in pairs):continue
                for name,w in profiles.items():
                    def change(s,v):
                        return 100*(D(obs[end,s][v]["index"])/D(obs[start,s][v]["index"])-1)
                    expected[name,str(h),start,end]=tuple(sum(D(wi)*change(s,v) for wi,s in zip(w,material))-change("all_commodities",v) for v in (0,1))
        actual=rows(results/"window_revisions.csv")
        assert len(actual)==len(expected) and {(r["basket"],r["horizon"],r["start"],r["end"]) for r in actual}==set(expected)
        for r in actual:
            a,b=expected[r["basket"],r["horizon"],r["start"],r["end"]]
            assert abs(dec(r["first_gap_pp"])-a)<D("1e-80")
            assert abs(dec(r["final_gap_pp"])-b)<D("1e-80")
            assert abs(dec(r["revision_pp"])-(b-a))<D("1e-80")
            assert int(r["strict_sign_flip"])==int(a*b<0)
        print(f"Independent audit: {n} endpoints, {len(cell_rows)} cell revisions, {len(actual)} window revisions matched")
if __name__=="__main__":audit(Path(sys.argv[1]),Path(sys.argv[2]))
