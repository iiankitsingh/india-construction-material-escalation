"""Independent arithmetic audit and optional source-cell verification."""
import argparse,csv,math,re,hashlib
from collections import defaultdict
from pathlib import Path
from fractions import Fraction as F

def read(path):
    with path.open(newline="") as f:return list(csv.DictReader(f))
def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-10),(a,b)
def expanded(table):
    """Independent rectangular expansion of row/col spans in a table."""
    carried={};grid=[]
    for tr in table.xpath("./tr|./thead/tr|./tbody/tr|./tfoot/tr"):
        row={col:v for col,(v,n) in carried.items()};new={col:(v,n-1) for col,(v,n) in carried.items() if n>1}
        col=0
        for cell in tr.xpath("./td|./th"):
            while col in row:col+=1
            v=" ".join(cell.text_content().split());w=int(cell.get("colspan","1"));h=int(cell.get("rowspan","1"))
            for j in range(w):
                row[col+j]=v
                if h>1:new[col+j]=(v,h-1)
            col+=w
        carried=new
        grid.append([row.get(j,"") for j in range(max(row,default=-1)+1)])
    return grid
def cells(path):
    from lxml import html
    b=path.read_bytes();doc=html.fromstring(b);result={}
    for tbl in doc.xpath("//table"):
        # No enclosing layout tables; only direct data rows.
        g=expanded(tbl)
        if len(g)<10:continue
        h=[i for i,row in enumerate(g[:4]) if len(row)>4 and row[0].lower()=="commodities" and row[1].lower()=="weight" and len(g)>i+1 and g[i+1][1].lower()=="weight"]
        if len(h)!=1:continue
        i=h[0];cols={}
        for j,(year,month) in enumerate(zip(g[i],g[i+1])):
            if not re.fullmatch(r"20\d\d",year):continue
            m=re.match(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)",month,re.I)
            if m:cols[j]=(year+'-'+f'{"Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split().index(m.group(1).title())+1:02}',int("P" in month[3:].upper()))
        for row in g[i+2:]:
            if not row:continue
            match=re.match(r"^(\d+(?:\.\d+)*)\.?\s+",row[0])
            if not match:continue
            for j,(m,flag) in cols.items():
                if j<len(row):
                    try:v=F(row[j])
                    except ValueError:continue
                    result[(m,match.group(1),flag)]=v
    return result,hashlib.sha256(b).hexdigest()

def audit(root,out,verify_sources=False):
    all_rows=read(root/"data/observations_all_vintages.csv");selected=read(out/"selected_vintages.csv");chosen={(r["month"],r["series"]):r for r in selected}
    assert len(chosen)==432
    # Recompute vintage ordering, with exact rational values.
    for r in selected:
        candidates=[x for x in all_rows if (x["month"],x["series"])==(r["month"],r["series"])]
        final=[x for x in candidates if x["provisional"]=="0"]; winner=max(final or candidates,key=lambda x:int(x["bulletin_id"]))
        assert winner["bulletin_id"]==r["bulletin_id"] and F(winner["index"])==F(r["index"])
    if verify_sources:
        lookup={}
        for r in selected:
            bid=r["bulletin_id"]
            if bid not in lookup:lookup[bid]=cells(root/"snapshots"/f"{bid}.html")
            c,sha=lookup[bid]
            assert sha==r["html_sha256"];assert c[(r["month"],r["code"],int(r["provisional"]))]==F(r["index"]),r
        print("432 selected source cells cross-checked via independent HTML span parser.")
    weights={"balanced":(25,30,15,5,10,5,10),"structural":(30,45,10,3,4,3,5),"finishing":(15,15,15,15,20,10,10)}
    fields=("cement_lime_plaster","mild_steel_long","clay_building","glass","wood_panels","paints_coatings","concrete_articles")
    records=read(out/"windows.csv")
    for r in records:
        a,b=r["start"],r["end"];p=r["profile"]
        def v(m,s):return F(chosen[m,s]["index"])
        # Independent price-relative total, scaled to percent.
        basket=sum(F(w)*v(b,s)/v(a,s) for w,s in zip(weights[p],fields))-100
        head=100*v(b,"all_commodities")/v(a,"all_commodities")-100
        close(r["basket_pct"],basket);close(r["wpi_pct"],head);close(r["gap_pp"],basket-head);close(r["gap_rupees_per_crore"],100000*(basket-head))
    assert len(records)==324
    for r in read(out/"window_summary.csv"):
        g=[F(x["gap_pp"]) for x in records if x["profile"]==r["profile"] and x["horizon_months"]==r["horizon_months"]];n=len(g);assert n==int(r["n"])
        close(r["mean_gap_pp"],sum(g)/n);close(r["max_gap_pp"],max(g));close(r["min_gap_pp"],min(g))
        assert int(r["above_headline"])==sum(x>0 for x in g)
        close(r["p90_absolute_gap_pp"],sorted(abs(x) for x in g)[math.ceil(.9*n)-1])
    print("432 vintage selections, 324 horizon calculations and nine aggregate summaries checked independently with exact rational price relatives.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=Path(__file__).parent);p.add_argument("--out",type=Path,required=True);p.add_argument("--verify-sources",action="store_true");a=p.parse_args();audit(a.source,a.out,a.verify_sources)
