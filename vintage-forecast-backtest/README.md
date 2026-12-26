# Can Indian construction-material escalation be forecast from historical WPI?

Independent research extension to [Beyond Headline Inflation](../paper/PAPER.md) · Ankit Singh · 27 December 2026. Prepared with automated development assistance. Not peer reviewed.

## Question and information discipline

Do simple price-change rules beat a no-change forecast when earlier, potentially provisional index vintages are used instead of hindsight-perfect historical inputs? The [pre-computation protocol](PROTOCOL.md) uses the original 34 sampled RBI Bulletin tables and the same three illustrative material baskets as the parent working paper. Origins are the newest reference month reported in each sampled bulletin, with only observations in that and earlier bulletin IDs available. This is a historical reference-month backtest, not a true publication-calendar trading or procurement exercise. Earlier reference-month values from the original extracts can supply necessary annual history. Forecast targets are non-provisional values in the parent panel, expressed relative to the origin-known index level; revisions to origin values are not retrospectively supplied to forecasts.

The five fixed methods are no change (persistence), 3-month and 12-month linearized momentum, seasonal repeat of the equivalent prior-year window, and a common headline-WPI 3-month momentum forecast. Each horizon includes only origins with every required input and non-provisional target, and all methods share the same origin support. The cost weights are hypothetical, not an observed project bill of quantities. No parameters were fitted to the evaluation results.

## Main results

Pooled mean absolute error (MAE) in percentage points, lower is better. Pooling the three scenarios does not create independent observations.

| Method | 1 month | 3 months | 6 months |
|---|---:|---:|---:|
| No change | 0.720 | **1.116** | **1.207** |
| Material 3-month momentum | 0.817 | 1.729 | 2.459 |
| Material 12-month momentum | 0.722 | 1.285 | 1.505 |
| Seasonal repeat | 0.800 | 1.663 | 2.120 |
| Headline 3-month momentum | **0.603** | 1.454 | 1.543 |

- One-month horizon: 24 distinct eligible origins (April 2023–January 2026), 72 profile-origin pairs. The headline-momentum baseline was 16.2% lower in pooled MAE than persistence and beat it on 48 of 72 profile-origin pairs (3 ties). It also had lower MAE in each of the three material profiles.
- Three-month horizon: 23 origins (February 2023–November 2025), 69 profile-origin pairs. Persistence was best for pooled MAE and each profile.
- Six-month horizon: 23 origins (November 2022–August 2025), 69 profile-origin pairs. Persistence was again best on pooled MAE and each profile. Extending recent material momentum performed especially poorly in this sample.

In these particular observations, extrapolating recent price changes is not reliably better than assuming no change. A short-term aggregate index signal is worth further study, but longer-horizon results do not support a historical trend rule as a reliable project-forecasting model. The best historical method may not be best out of sample. This finding concerns the national historical index, not a recommendation to ignore contingency or set construction contract prices.

## Verification and reuse

- 1,050 forecasts (70 eligible origin-horizon pairs × 3 profiles × 5 models).
- 2,240 vintage-qualified historical input references checked for exact source selection.
- 29 excluded origin-horizon pairs (missing inputs or nonfinal/missing target).
- 60 metric rows, exact rational forecast and error audit; seven unit tests.
- Both original extensions retained unchanged. All four new CSVs reproduced byte-for-byte.

See the [predictions](results/predictions.csv), [metrics](results/summary.csv), [input provenance](results/input_vintages.csv), and [exclusions](results/excluded_origins.csv). The independent oracle queries the eligible source records directly for every input and forecast, checks all eligible/excluded pairs and compares all errors exactly, separately from the sequential forecaster. Run from this directory using Python 3 only:

```sh
python3 -m unittest -v
python3 backtest.py --out fresh-results
python3 audit.py --out fresh-results
```

The official underlying wholesale-price numerical extracts retain their [source attribution](../data/SOURCES.md). Original software follows the parent [MIT code license](../LICENSE-CODE); data and paper are not relicensed.

## Limits

Only 48 months of target panel and selected (not complete) bulletin publications were sampled, with overlapping horizons and varying eligible origin sets by horizon. No actual release timestamps are verified for this backtest; the simulated decision point is the point at which the sampled bulletin is available, not the month-end exactly. The forecasts are not compared with contractor purchase-order data or local price quotes. No labor, land, financing, taxation, site-access or contractual cost terms are modeled. The results are descriptive; no significance, causal relation, live future prediction or guarantee is claimed. The original 2011–12-base WPI series is not spliced with the 2022–23-base series.
