# How sensitive is construction-material escalation to the procurement mix?

An extension to [Beyond Headline Inflation](../paper/PAPER.md) · Ankit Singh · 27 December 2026. Independent research, with automated development assistance; not peer reviewed.

## Research question

The original study compares hypothetical fixed material baskets with national headline WPI. Actual procurement baskets vary by project and stage. Instead of assuming one exact weight vector, we ask whether the direction of the gap persists under bounded variations in the material shares.

For all 36 overlapping 12-month windows from April 2022–March 2026, each of the three original illustrative material mixes is allowed to vary by 2.5, 5 and 10 **absolute percentage points per material share**, subject to total weight exactly 100% and no negative shares. We use the frozen original nine-series panel (seven materials plus two context indices), unchanged. Radii are hypothetical sensitivity assumptions, not observed uncertainty, probabilities or recommended procurement plans.

## Method

For material i, coefficient c_i is its 12-month indexed price change minus headline WPI change in percentage points. The basket gap is the sum of w_i × c_i. The linear objective reaches its extreme by allocating remaining weight to ascending or descending coefficients after assigning all lower-bound shares. We calculate exact rational extrema, and independently enumerate every feasible vertex of the bounded simplex (all but at most one share at a bound). The latter supplies a separate exact oracle, not another greedy algorithm. CSVs retain exact fractions, basis-point extremizers, and decimal presentation.

The [frozen protocol](PROTOCOL.md) preceded computation. No estimation of actual project weights or prediction is attempted.

## Results

Numbers of 12-month windows where **all** allowed baskets have a positive gap, a negative gap, or where the permissible range contains zero:

| Profile | Share uncertainty | Positive | Negative | Contains zero |
|---|---:|---:|---:|---:|
| Balanced | ±2.5 pp | 7 | 21 | 8 |
| Balanced | ±5 pp | 7 | 19 | 10 |
| Balanced | ±10 pp | 0 | 14 | 22 |
| Structural | ±2.5 pp | 3 | 28 | 5 |
| Structural | ±5 pp | 1 | 25 | 10 |
| Structural | ±10 pp | 0 | 18 | 18 |
| Finishing | ±2.5 pp | 13 | 19 | 4 |
| Finishing | ±5 pp | 7 | 16 | 13 |
| Finishing | ±10 pp | 3 | 10 | 23 |

Each row contains 36 windows. For the 5 pp radius, mean range widths are 2.08 pp for balanced, 2.00 pp for structural and 2.08 pp for finishing. Wider weight allowances naturally widen the admissible intervals. The smallest possible structural gap at this radius is −7.01 pp (October 2023–October 2024).

**A robust historical example.** The May 2022–May 2023 finishing-heavy gap in the original working paper was +4.14 pp. Its exact feasible range remains positive under each tested radius:

| Share uncertainty | Minimum gap | Maximum gap |
|---|---:|---:|
| ±2.5 pp | +3.46 pp | +4.82 pp |
| ±5 pp | +2.77 pp | +5.51 pp |
| ±10 pp | +1.41 pp | +6.87 pp |

At the 5 pp radius, this is a hypothetical ₹2.77–₹5.51 lakh difference per ₹1 crore material-only baseline expenditure. This is **not** an observed expense, financing requirement, or recommended contract escalation adjustment. For many other windows, the sign becomes uncertain: 23/36 finishing windows include zero at the broadest radius.

## Interpretation and limitations

Historical direction is not universal, even with a narrowly defined material basket. More reliable project monitoring should use a real dated bill of quantities, actual purchase orders and stage-specific exposure, rather than substituting national headline inflation. This analysis neither incorporates local delivered prices nor labor, land, financing, equipment, tax, contractual indexation rules or site schedules. All windows overlap; the ranges are sensitivity bounds, not confidence intervals. The 2011–12-base data end March 2026 (provisional in the sampled series for that month), without splicing the newer base series. Source attribution remains in the parent [numerical source trace](../data/SOURCES.md).

## Reproduction and verification

Run from this directory with Python 3, no dependencies:
```sh
python3 -m unittest -v
python3 sensitivity.py --out fresh-results
python3 audit_vertices.py --out fresh-results
```
Seven tests passed, 45,756 feasible vertices independently enumerated, 324 min/max pairs and nominal values verified exactly, nine summaries validated, and a fresh run reproduced both numerical CSVs byte-for-byte. See [validation](VALIDATION.txt), [bounds](results/bounds.csv), [summary](results/summary.csv), and [protocol](PROTOCOL.md). Original software follows the repository's [MIT code license](../LICENSE-CODE); underlying official numeric observations and paper retain their attribution and separate rights.
