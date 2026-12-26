"""Independent strict completeness/value audit for the frozen historical WPI tables."""
import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
MANIFEST_SHA = "63a5a800f5758be53db32e6062970c8220a60c64f2340aea3376311e94227d77"
CODES = {"cement_lime_plaster": "1.3.13.5", "mild_steel_long": "1.3.14.4",
         "clay_building": "1.3.13.3", "glass": "1.3.13.1", "wood_panels": "1.3.7.2",
         "paints_coatings": "1.3.10.5", "concrete_articles": "1.3.13.6",
         "all_commodities": "1", "fuel_power": "1.2"}
MATERIALS = tuple(CODES)[:7]
WEIGHTS = {"balanced": (25, 30, 15, 5, 10, 5, 10),
           "structural": (30, 45, 10, 3, 4, 3, 5),
           "finishing": (15, 15, 15, 15, 20, 10, 10)}
MONTHS = tuple(f"{y}-{m:02}" for y in range(2022, 2027) for m in range(1, 13)
               if "2022-04" <= f"{y}-{m:02}" <= "2026-03")
HORIZONS = (6, 12, 18)
SOURCE_COLUMNS = ("month", "series", "index", "provisional", "bulletin_id", "code",
                  "label", "url", "header", "html_sha256")
WINDOW_COLUMNS = ("profile", "horizon_months", "start", "end", "basket_pct",
                  "wpi_pct", "gap_pp", "gap_rupees_per_crore")
SUMMARY_COLUMNS = ("profile", "horizon_months", "n", "mean_gap_pp", "median_gap_pp",
                   "min_gap_pp", "max_gap_pp", "above_headline", "gap_gt2pp",
                   "gap_gt5pp", "p90_absolute_gap_pp")
MATERIAL_COLUMNS = ("series", "first_index", "last_index", "period_pct", "min_index",
                    "max_index", "max_yoy_pct", "max_yoy_start", "max_yoy_end",
                    "min_yoy_pct", "min_yoy_start", "min_yoy_end")


def require(test, detail):
    if not test:
        raise ValueError(detail)


def table(path, columns):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        require(tuple(reader.fieldnames or ()) == columns, f"{path.name}: unexpected columns")
        result = list(reader)
    require(all(None not in r and all(v is not None for v in r.values()) for r in result),
            f"{path.name}: malformed CSV row")
    return result


def indexed(rows, keys, expected, label):
    output = {}
    for row in rows:
        key = tuple(row[k] for k in keys)
        require(key not in output, f"{label}: duplicate key {key}")
        output[key] = row
    require(set(output) == set(expected), f"{label}: incomplete or unexpected key coverage")
    return output


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_trace(root):
    """Verify archived extracts' internal provenance, not current remote HTML."""
    require(sha(root/"SHA256SUMS") == MANIFEST_SHA, "Historical checksum manifest differs")
    checks = dict((path.lstrip("./"), digest) for digest, path in
                  (line.split(maxsplit=1) for line in (root/"SHA256SUMS").read_text().splitlines()))
    for name in ("data/SOURCES.md", "data/headers.json", "data/observations_all_vintages.csv",
                 "PROTOCOL.md"):
        require(sha(root/name) == checks[name], f"{name}: differs from frozen input")
    sources = {}
    pattern = re.compile(r"^- \[(\d+)\]\((https://www\.rbi\.org\.in/Scripts/BS_ViewBulletin\.aspx\?Id=\d+)\) — SHA-256 `([0-9a-f]{64})`$")
    for line in (root/"data/SOURCES.md").read_text(encoding="utf-8").splitlines():
        match = pattern.fullmatch(line)
        if match:
            bid, url, digest = match.groups()
            require(bid not in sources and url.endswith("Id="+bid), "Duplicate or wrong source identifier")
            sources[bid] = (url, digest)
    headers = json.loads((root/"data/headers.json").read_text(encoding="utf-8"))
    require(len(sources) == 34 and set(sources) == set(headers), "Expected 34 matching source/header IDs")
    rows = table(root/"data/observations_all_vintages.csv", SOURCE_COLUMNS)
    require(len(rows) == 1260, "Expected 1260 original extract rows")
    used, seen, groups = set(), set(), defaultdict(list)
    equivalent_header_spellings = 0
    def normalized(s):
        return re.sub(r"[.\s]", "", s).casefold()
    for r in rows:
        bid, series = r["bulletin_id"], r["series"]
        require(sources.get(bid) == (r["url"], r["html_sha256"]), "Source URL/hash mismatch")
        require(CODES.get(series) == r["code"], "Unexpected material code")
        require(re.match(r"^"+re.escape(r["code"])+r"\.?\s", r["label"]) is not None,
                "Commodity label/code mismatch")
        require(r["provisional"] in ("0","1") and F(r["index"]) > 0, "Invalid index or flag")
        logical_header = [r["month"], r["provisional"] == "1", r["header"]]
        if logical_header not in headers[bid]:
            require(any(h[:2] == logical_header[:2] and normalized(h[2]) == normalized(r["header"])
                        for h in headers[bid]), "Unmatched source month/provisional header")
            equivalent_header_spellings += 1
        k = (r["month"], series, bid)
        require(k not in seen, "Duplicate extract month/series/bulletin")
        seen.add(k)
        used.add(bid)
        if r["month"] in MONTHS:
            groups[(r["month"], series)].append(r)
    require(used == set(sources), "Source list and observed IDs differ")
    require(set(groups) == {(m,s) for m in MONTHS for s in CODES}, "Incomplete selected vintage grid")
    selected = {}
    for k, rs in groups.items():
        nonprovisional = [r for r in rs if r["provisional"] == "0"]
        selected[k] = max(nonprovisional or rs, key=lambda r:int(r["bulletin_id"]))
    return selected, equivalent_header_spellings


def number_equal(actual, expected, label):
    # Independent exact fractions compared to the original precision-28
    # decimals; tolerate <1e-24 relative/absolute serialization roundoff.
    actual = F(actual)
    expected = F(expected)
    require(abs(actual-expected) <= F(1,10**24)*max(1,abs(expected)), f"{label}: numeric mismatch")


def exact_integer(actual, expected, label):
    require(F(actual) == expected, f"{label}: integer mismatch")


def verify_tables(root, out):
    selected, equivalent = source_trace(root)
    selected_rows = indexed(table(out/"selected_vintages.csv", SOURCE_COLUMNS),
                            ("month","series"), selected, "selected vintages")
    for k, row in selected_rows.items():
        require(row == selected[k], f"{k}: selected source row differs")
    v = {k:F(r["index"]) for k,r in selected.items()}
    indices = indexed(table(out/"indices.csv", ("month",*CODES)),
                      ("month",), [(m,) for m in MONTHS], "index panel")
    for (month,), row in indices.items():
        for s in CODES:
            require(F(row[s]) == v[month,s], f"{month}/{s}: extracted index mismatch")

    def change(series, start, end):
        return 100*(v[end,series]/v[start,series]-1)
    # Construct every eligible window independently; key coverage is mandatory.
    windows = {}
    grouped = defaultdict(list)
    for profile, weights in WEIGHTS.items():
        for horizon in HORIZONS:
            for start,end in zip(MONTHS, MONTHS[horizon:]):
                basket=sum(F(w,100)*change(s,start,end) for w,s in zip(weights,MATERIALS))
                head=change("all_commodities",start,end)
                gap=basket-head
                key=(profile,str(horizon),start,end)
                windows[key]=(basket,head,gap,100000*gap)
                grouped[(profile,str(horizon))].append(gap)
    supplied = indexed(table(out/"windows.csv", WINDOW_COLUMNS), WINDOW_COLUMNS[:4], windows, "scenario windows")
    for key,row in supplied.items():
        for field,value in zip(WINDOW_COLUMNS[4:],windows[key]):
            number_equal(row[field],value,f"{key}/{field}")

    summaries = indexed(table(out/"window_summary.csv", SUMMARY_COLUMNS), ("profile","horizon_months"),
                        grouped, "scenario summaries")
    for key,row in summaries.items():
        gaps=grouped[key]; n=len(gaps)
        expected={"n":n,"mean_gap_pp":sum(gaps)/n,"median_gap_pp":median(gaps),
                  "min_gap_pp":min(gaps),"max_gap_pp":max(gaps),
                  "above_headline":sum(x>0 for x in gaps),"gap_gt2pp":sum(x>2 for x in gaps),
                  "gap_gt5pp":sum(x>5 for x in gaps),
                  "p90_absolute_gap_pp":sorted(map(abs,gaps))[(9*n+9)//10-1]}
        for field,value in expected.items():
            check=exact_integer if field in ("n","above_headline","gap_gt2pp","gap_gt5pp") else number_equal
            check(row[field],value,f"{key}/{field}")

    material = indexed(table(out/"materials.csv", MATERIAL_COLUMNS), ("series",),
                       [(s,) for s in CODES], "material summaries")
    for (s,),row in material.items():
        values=[v[m,s] for m in MONTHS]
        yoy=[(change(s,a,b),a,b) for a,b in zip(MONTHS, MONTHS[12:])]
        highest,lowest=max(yoy),min(yoy)
        expected={"first_index":values[0],"last_index":values[-1],
                  "period_pct":change(s,MONTHS[0],MONTHS[-1]),
                  "min_index":min(values),"max_index":max(values),
                  "max_yoy_pct":highest[0],"min_yoy_pct":lowest[0]}
        for field,value in expected.items():
            number_equal(row[field],value,f"{s}/{field}")
        for field,value in zip(("max_yoy_start","max_yoy_end","min_yoy_start","min_yoy_end"),highest[1:]+lowest[1:]):
            require(row[field]==value, f"{s}/{field}: window endpoint mismatch")
    provisional=sum(r["provisional"]=="1" for r in selected.values())
    require(provisional==9, "Expected nine frozen provisional cells")
    return {"archived_extract_rows":1260,"recorded_bulletins":34,
            "equivalent_header_spellings":equivalent,"selected_vintages":len(selected),
            "provisional":provisional,"index_cells":len(v),"scenario_windows":len(windows),
            "scenario_summaries":len(summaries),"material_summaries":len(material)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=ROOT)
    parser.add_argument("--out",type=Path,required=True,help="Published tables or regenerated output directory")
    args=parser.parse_args()
    try:
        report=verify_tables(args.source,args.out)
    except (OSError,ValueError,ZeroDivisionError) as error:
        parser.exit(1,f"Strict verification failed: {error}\n")
    print(json.dumps(report,indent=2))
    print("Internal frozen-source trace and historical results verified. Remote HTML/DOI files were not checked.")


if __name__=="__main__":
    main()
