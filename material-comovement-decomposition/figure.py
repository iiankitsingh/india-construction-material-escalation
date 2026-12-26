"""Deterministic correlation heatmap for descriptive full-period windows."""
import csv,sys
from pathlib import Path
def plot(out):
    rows=list(csv.DictReader((out/"covariance.csv").open()))
    labels=["Cement","Steel","Clay","Glass","Wood","Paints","Concrete","Headline"]
    keys=list(dict.fromkeys(r["series_a"] for r in rows)); assert len(keys)==8
    vals={(r["cohort"],r["series_a"],r["series_b"]):float(r["correlation"]) for r in rows}
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 485" font-family="sans-serif">','<rect width="1000" height="485" fill="white"/>','<text x="500" y="30" text-anchor="middle" font-size="21" font-weight="bold">Indian WPI material price proxies: historical co-movement</text>','<text x="500" y="52" text-anchor="middle" font-size="13">Apr 2022–Mar 2026, fixed aligned windows; correlation is descriptive and not a forecast.</text>']
    for p,c in enumerate(("full_1m","full_12m")):
        left=100+p*500;top=100;cell=42
        s.append(f'<text x="{left+4*cell}" y="80" text-anchor="middle" font-size="15" font-weight="bold">{"1-month, 47 windows" if p==0 else "12-month, 36 overlapping windows"}</text>')
        for i,label in enumerate(labels):
            y=top+(i+.5)*cell; x=left+(i+.5)*cell
            s.append(f'<text x="{left-5}" y="{y+4}" font-size="12" text-anchor="end">{label}</text>')
            s.append(f'<text transform="translate({x},{top+8*cell+8}) rotate(40)" font-size="11">{label}</text>')
            for j in range(8):
                v=vals[c,keys[i],keys[j]]; base=(38,90,160) if v>=0 else (185,55,55)
                color='#' + ''.join(f'{int(255+(b-255)*abs(v)):02x}' for b in base)
                txt="white" if abs(v)>.65 else "#111"
                s.append(f'<rect x="{left+j*cell}" y="{top+i*cell}" width="{cell}" height="{cell}" fill="{color}"/>')
                s.append(f'<text x="{left+(j+.5)*cell}" y="{y+4}" fill="{txt}" font-size="11" text-anchor="middle">{v:.2f}</text>')
    s.append("</svg>")
    (out/"correlation.svg").write_text("\n".join(s)+"\n")
if __name__=="__main__":plot(Path(sys.argv[1] if len(sys.argv)>1 else "results"))
