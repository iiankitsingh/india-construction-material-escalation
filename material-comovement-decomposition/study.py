"""Exact sample-covariance decomposition on frozen official WPI proxy data."""
import argparse,csv,hashlib,itertools,math
from fractions import Fraction as F
from pathlib import Path
FIELDS=("cement_lime_plaster","mild_steel_long","clay_building","glass","wood_panels","paints_coatings","concrete_articles")
HEAD="all_commodities"; ALL=FIELDS+(HEAD,"fuel_power")
WEIGHTS={"balanced":("0.25","0.30","0.15","0.05","0.10","0.05","0.10"),
         "structural":("0.30","0.45","0.10","0.03","0.04","0.03","0.05"),
         "finishing":("0.15","0.15","0.15","0.15","0.20","0.10","0.10")}
COHORTS=(("full_1m",0,48,1),("full_12m",0,48,12),("early_1m",0,24,1),("late_1m",24,48,1))
MONTHS=[f"{y}-{m:02}" for y in range(2022,2027) for m in range(1,13) if "2022-04"<=f"{y}-{m:02}"<="2026-03"]
HASHES={"data/observations_all_vintages.csv":"caf883fd7ff7d593b19de75f6da50dc8784f63efb0eba93d229a330b43babd94",
        "results/indices.csv":"90ae8e95c13e2920ebc4eb8096ecfa43758480706bb3a675cb8b9ce74f821b4c"}
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def load(source):
    for p,h in HASHES.items():assert hashlib.sha256((source/p).read_bytes()).hexdigest()==h
    chosen={};within={}
    for r in read(source/"data/observations_all_vintages.csv"):
        key=r["month"],r["series"]
        if key[0] not in MONTHS or key[1] not in ALL:continue
        value=F(r["index"]); assert value>0
        pair=key,int(r["bulletin_id"])
        assert pair not in within or within[pair]==value
        within[pair]=value
        score=(1-int(r["provisional"]),int(r["bulletin_id"]))
        if key not in chosen or score>chosen[key][0]:chosen[key]=(score,value)
    assert set(chosen)==set(itertools.product(MONTHS,ALL))
    v={(r["month"],s):F(r[s]) for r in read(source/"results/indices.csv") for s in ALL}
    assert v=={k:p[1] for k,p in chosen.items()}
    return v,sum(1-k[0][0] for k in chosen.values())
def avg(x):return sum(x,F(0))/len(x)
def cov(x,y):
    assert len(x)==len(y)>1
    n=len(x); mx,my=avg(x),avg(y)
    return sum((u-mx)*(v-my) for u,v in zip(x,y))/(n-1)
def returns(v,start,stop,h):
    return {s:[100*(v[MONTHS[j+h],s]/v[MONTHS[j],s]-1) for j in range(start,stop-h)] for s in (*FIELDS,HEAD)}
def corr(x,y,c):
    v,w=c[x,x],c[y,y];return float(c[x,y])/math.sqrt(float(v*w)) if v and w else ""
def write(path,fields,rows):
    with path.open("w",newline="") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(fields.split(","));w.writerows(rows)
def run(source,out):
    v,prov=load(source);out.mkdir(exist_ok=True,parents=True)
    mat=[];sd=[];pairs=[];summary=[];components=[];ret=[]
    for name,start,stop,h in COHORTS:
        x=returns(v,start,stop,h);n=len(x[HEAD]);names=(*FIELDS,HEAD)
        c={(a,b):cov(x[a],x[b]) for a in names for b in names}
        for a in names:
            sd.append((name,a,n,c[a,a],math.sqrt(float(c[a,a]))))
            for b in names:mat.append((name,a,b,c[a,b],corr(a,b,c)))
        for i in range(n):ret.append((name,MONTHS[start+i],MONTHS[start+i+h],*[x[s][i] for s in names]))
        for profile,raw in WEIGHTS.items():
            w=dict(zip(FIELDS,map(F,raw)));assert sum(w.values())==1
            b=[sum(w[s]*x[s][i] for s in FIELDS) for i in range(n)]
            g=[bb-hh for bb,hh in zip(b,x[HEAD])]
            vb=cov(b,b); vh=c[HEAD,HEAD]; cbh=cov(b,x[HEAD]); vg=cov(g,g)
            diagonal=sum(w[s]**2*c[s,s] for s in FIELDS)
            off=0
            for a,bb in itertools.combinations(FIELDS,2):
                value=2*w[a]*w[bb]*c[a,bb];off+=value
                pairs.append((name,profile,a,bb,value,value/vb if vb else ""))
            assert diagonal+off==vb and vb+vh-2*cbh==vg
            euler=gap_c=0
            for s in FIELDS:
                e=w[s]*cov(x[s],b);gc=w[s]*cov(x[s],g);euler+=e;gap_c+=gc
                components.append((name,profile,s,e,e/vb if vb else "",gc,gc/vg if vg else ""))
            hg=-cov(x[HEAD],g);gap_c+=hg
            components.append((name,profile,HEAD,"","",hg,hg/vg if vg else ""))
            assert euler==vb and gap_c==vg
            summary.append((name,profile,n,vb,vh,cbh,vg,diagonal,off,off/vb if vb else "",
                            math.sqrt(float(vb)),math.sqrt(float(vh)),math.sqrt(float(vg)),math.sqrt(float(diagonal)),
                            float(cbh)/math.sqrt(float(vb*vh)) if vb and vh else ""))
    write(out/"material_sd.csv","cohort,series,windows,variance,sd_pp",sd)
    write(out/"covariance.csv","cohort,series_a,series_b,covariance_pp2,correlation",mat)
    write(out/"pair_contribution.csv","cohort,profile,series_a,series_b,pair_contribution_pp2,share_of_basket_variance",pairs)
    write(out/"summary.csv","cohort,profile,windows,basket_variance,headline_variance,basket_headline_covariance,gap_variance,diagonal,off_diagonal,off_diagonal_share,basket_sd_pp,headline_sd_pp,gap_sd_pp,diagonal_only_sd_pp,basket_headline_correlation",summary)
    write(out/"component_contribution.csv","cohort,profile,series,basket_euler_pp2,basket_euler_share,gap_contribution_pp2,gap_share",components)
    write(out/"aligned_returns.csv","cohort,start,end,"+",".join((*FIELDS,HEAD)),ret)
    print(f"432 selected cells checked, {prov} provisional; {len(ret)} aligned cohorts/windows, {len(summary)} summaries, {len(mat)} covariance cells, {len(pairs)} pair contributions, {len(components)} component contributions.")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=Path(".."));p.add_argument("--out",type=Path,default=Path("results"));a=p.parse_args();run(a.source,a.out)
