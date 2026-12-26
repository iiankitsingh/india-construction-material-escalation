"""Extract selected official WPI numerical values from RBI bulletin tables.
No complete RBI HTML files included in public research output."""
import pathlib,urllib.request,csv,re,hashlib,io,json
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
IDS=[21231,21426,21559,21756,21818,21888,21952,22150,22349,22743,22884,22956,23220,23284,23351,23476,23540,23670,23739,23807,23874,23936,24004,24067,24135,24202,21626,22017,22083,22214,22281,22418,22480,23607]
CODES={"1.3.13.5":"cement_lime_plaster","1.3.14.4":"mild_steel_long","1.3.13.3":"clay_building","1.3.13.1":"glass","1.3.7.2":"wood_panels","1.3.10.5":"paints_coatings","1.3.13.6":"concrete_articles","1.2":"fuel_power","1":"all_commodities"}
MONTHS={m:i+1 for i,m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
def load(i):
    u=f"https://www.rbi.org.in/Scripts/BS_ViewBulletin.aspx?Id={i}"
    p=pathlib.Path("snapshots")/f"{i}.html"
    if p.exists():b=p.read_bytes()
    else:
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=20) as r:b=r.read()
        p.write_bytes(b)
    tables=pd.read_html(io.BytesIO(b))
    out=[];headers={}
    for t in tables:
        if len(t)<10 or t.shape[1]<6 or t.shape[1]>12:continue
        text=" ".join(str(x) for x in t.iloc[:3,0]);headlines=any(re.match(r"^1\.?\s+ALL COMMODITIES",str(x),re.I) for x in t.iloc[:,0])
        if "Wholesale Price Index" not in text and not headlines:continue
        # Table header rows are merged cells: year row then calendar-month row.
        candidates=[i for i in range(min(4,len(t)-1)) if str(t.iloc[i,0]).strip().lower()=="commodities" and str(t.iloc[i,1]).strip().lower()=="weight" and str(t.iloc[i+1,1]).strip().lower()=="weight"]
        if len(candidates)!=1:continue
        k=candidates[0]
        columns={}
        for j in range(2,t.shape[1]):
            y=str(t.iloc[k,j]).strip();m=str(t.iloc[k+1,j]).strip()
            match=re.match(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)",m,re.I)
            if not re.fullmatch(r"20\d\d",y) or not match:continue
            mo=MONTHS[match.group(1).title()];columns[j]=(f"{y}-{mo:02}", "P" in m.upper()[3:],m)
        for _,row in t.iloc[k+2:].iterrows():
            z=str(row.iloc[0]).strip()
            match=re.match(r"^(\d+(?:\.\d+)*)\.?\s+",z)
            if not match:continue
            code=match.group(1)
            if code not in CODES:continue
            for j,(month,prov,header) in columns.items():
                try:v=float(row.iloc[j])
                except (TypeError,ValueError):continue
                if v<=0:continue
                out.append((month,CODES[code],v,int(prov),str(i),code,z,u,header,hashlib.sha256(b).hexdigest()))
        headers[str(i)]=list(columns.values())
    assert out,f"No WPI data {i}"
    return out,headers
if __name__=="__main__":
    all_rows=[];header={}
    with ThreadPoolExecutor(max_workers=4) as ex:
        for i,f in zip(IDS,ex.map(load,IDS)):
            rows,h=f;all_rows.extend(rows);header.update(h); print(i,len(rows),h,flush=True)
    with open("data/observations_all_vintages.csv","w",newline="") as f:
        w=csv.writer(f);w.writerow(["month","series","index","provisional","bulletin_id","code","label","url","header","html_sha256"]);w.writerows(sorted(all_rows))
    pathlib.Path("data/headers.json").write_text(json.dumps(header,indent=2))
