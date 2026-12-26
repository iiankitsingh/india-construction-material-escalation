"""Independent reconstruction using raw official-vintage cells and direct product sums."""
import argparse,csv,collections,itertools,math,statistics
from pathlib import Path
from fractions import Fraction as F

def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def verify(source,out):
    selected={}; candidates=collections.defaultdict(list)
    for r in read(source/"data/observations_all_vintages.csv"):
        if "2022-04"<=r["month"]<="2026-03":candidates[r["series"],r["month"]].append(r)
    frozen=read(source/"results/indices.csv"); months=[r["month"] for r in frozen]
    series=[k for k in frozen[0] if k!="month"]
    for r in frozen:
        for s in series:
            c=candidates[s,r["month"]]
            finals=[k for k in c if k["provisional"]=="0"]
            choice=max(finals or c,key=lambda k:int(k["bulletin_id"]))
            selected[s,r["month"]]=F(choice["index"])
            assert F(choice["index"])==F(r[s])
    assert len(selected)==432
    S=[s for s in series if s!="fuel_power"]; H="all_commodities"; M=[s for s in S if s!=H]
    weights={"balanced":[25,30,15,5,10,5,10],"structural":[30,45,10,3,4,3,5],"finishing":[15,15,15,15,20,10,10]}
    idx={"full_1m":(months,1),"full_12m":(months,12),"early_1m":(months[:24],1),"late_1m":(months[24:],1)}
    returns={}
    for cohort,(ms,h) in idx.items():
        returns[cohort]={s:[(selected[s,b]-selected[s,a])*100/selected[s,a] for a,b in zip(ms[:-h],ms[h:])] for s in S}
    counts=collections.Counter(); maxerr=0
    def covariance(a,b):
        nonlocal maxerr
        n=len(a)
        result=(n*sum(x*y for x,y in zip(a,b))-sum(a)*sum(b))/(n*(n-1))
        error=abs(float(result)-statistics.covariance(list(map(float,a)),list(map(float,b))))
        assert error<1e-10;maxerr=max(maxerr,error)
        return result
    for r in read(out/"aligned_returns.csv"):
        ms,h=idx[r["cohort"]];i=ms.index(r["start"]);assert ms[i+h]==r["end"]
        for s in S:assert F(r[s])==returns[r["cohort"]][s][i]
        counts["return_windows"]+=1
    for r in read(out/"covariance.csv"):
        x=returns[r["cohort"]];a,b=r["series_a"],r["series_b"]
        c=covariance(x[a],x[b]);assert c==F(r["covariance_pp2"])
        cor=float(c)/math.sqrt(float(covariance(x[a],x[a])*covariance(x[b],x[b])))
        assert abs(cor-float(r["correlation"]))<1e-12
        counts["covariance_cells"]+=1
    for r in read(out/"material_sd.csv"):
        a=returns[r["cohort"]][r["series"]];v=covariance(a,a)
        assert F(r["variance"])==v and abs(float(r["sd_pp"])-math.sqrt(float(v)))<1e-12
        assert len(a)==int(r["windows"]);counts["material_sd"]+=1
    for r in read(out/"summary.csv"):
        x=returns[r["cohort"]];ww=[F(v,100) for v in weights[r["profile"]]]
        b=[sum(w*v for w,v in zip(ww,row)) for row in zip(*(x[s] for s in M))]
        g=[i-j for i,j in zip(b,x[H])]
        vb,vh,vg,cbh=covariance(b,b),covariance(x[H],x[H]),covariance(g,g),covariance(b,x[H])
        diag=sum(w*w*covariance(x[s],x[s]) for w,s in zip(ww,M))
        pairs=sum(2*ww[i]*ww[j]*covariance(x[M[i]],x[M[j]]) for i,j in itertools.combinations(range(7),2))
        for field,v in (("basket_variance",vb),("headline_variance",vh),("gap_variance",vg),("basket_headline_covariance",cbh),("diagonal",diag),("off_diagonal",pairs),("off_diagonal_share",pairs/vb)):assert F(r[field])==v
        assert len(b)==int(r["windows"])
        for field,v in (("basket_sd_pp",vb),("headline_sd_pp",vh),("gap_sd_pp",vg),("diagonal_only_sd_pp",diag)):
            assert abs(float(r[field])-math.sqrt(float(v)))<1e-12
        assert abs(float(r["basket_headline_correlation"])-float(cbh)/math.sqrt(float(vb*vh)))<1e-12
        counts["summaries"]+=1
    for r in read(out/"pair_contribution.csv"):
        x=returns[r["cohort"]];a,b=r["series_a"],r["series_b"];ww=dict(zip(M,map(lambda u:F(u,100),weights[r["profile"]])))
        v=2*ww[a]*ww[b]*covariance(x[a],x[b])
        basket=[sum(ww[s]*x[s][i] for s in M) for i in range(len(x[H]))]
        assert F(r["pair_contribution_pp2"])==v and F(r["share_of_basket_variance"])==v/covariance(basket,basket)
        counts["pairs"]+=1
    for r in read(out/"component_contribution.csv"):
        x=returns[r["cohort"]];s=r["series"];ww=dict(zip(M,map(lambda u:F(u,100),weights[r["profile"]])))
        b=[sum(ww[k]*x[k][i] for k in M) for i in range(len(x[H]))];g=[v-u for v,u in zip(b,x[H])]
        if s==H:gc=-covariance(x[s],g)
        else:
            gc=ww[s]*covariance(x[s],g);e=ww[s]*covariance(x[s],b)
            assert F(r["basket_euler_pp2"])==e and F(r["basket_euler_share"])==e/covariance(b,b)
        assert F(r["gap_contribution_pp2"])==gc and F(r["gap_share"])==gc/covariance(g,g)
        counts["components"]+=1
    assert counts=={"return_windows":129,"covariance_cells":256,"material_sd":32,"summaries":12,"pairs":252,"components":96}
    (out/"audit.txt").write_text(f"432 selected cells, independent reconstruction of {dict(counts)}, exact rational agreement; statistics.covariance maximum absolute discrepancy {maxerr:.3g} pp².\n")
    print((out/"audit.txt").read_text())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,default=Path(".."));p.add_argument("--out",type=Path,default=Path("results"));a=p.parse_args();verify(a.source,a.out)
