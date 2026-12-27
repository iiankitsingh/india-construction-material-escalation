# Within-window index-gap paths versus terminal gaps

The original independent [India WPI working paper](../README.md) compares endpoint changes of three illustrative construction-material index baskets against headline all-commodities WPI. This retrospective extension asks a distinct descriptive question: **does the terminal magnitude capture the largest intermediate divergence inside that same fixed historical window?** It does not examine revised vintages, alternate weights, forecasts, actual project costs, procurement or contract escalation. No paper or DOI is changed.

## Method and interpretation

Use the original 48 selected months, April 2022–March 2026 (old 2011–12-base Indian WPI, nine March cells provisional), seven original material proxies, three original fixed expenditure-share scenarios, and 6-, 12-, and 18-month endpoints. For each original window starting at month s, evaluate its cumulative material-basket change minus headline change at each positive elapsed month j from 1 through the original terminal month h. Maintain the original start-level weights and denominator for all prefixes; this is not monthly rebalanced weighting. Exclude starting zero from sign analysis.

For each path define terminal absolute gap `|g(h)|` and peak absolute gap `max_j |g(j)|`. Excess is the peak minus terminal absolute magnitude, always nonnegative by construction. Count peak ties as terminal-is-peak; a strictly larger peak implies an intermediate prefix exceeded the terminal magnitude. Count a strict opposite-sign interim gap only when the terminal value is nonzero; zeros never count as positive or negative. No financial conversion or cost interpretation. The complete fixed design contains 324 profile-window cases and 3,672 cumulative prefixes, all from the existing snapshot.

## Aggregate results

The table reports the number of windows whose intermediate absolute peak exceeded the terminal magnitude, number with strict opposite-sign interim divergence, and the excess magnitude in percentage points. All nine fixed scenario-window cohorts are included (rounded here; [exact aggregates](results/summary.csv)).

| Illustrative profile | Horizon (months) | Windows | Intermediate peak > terminal | Opposite-sign interim gap | Median excess (pp) | P90 excess (pp) |
|---|---:|---:|---:|---:|---:|---:|
| Balanced | 6 | 42 | 25 | 23 | .324 | 1.277 |
| Balanced | 12 | 36 | 30 | 26 | .702 | 2.691 |
| Balanced | 18 | 30 | 26 | 23 | .811 | 2.606 |
| Structural | 6 | 42 | 23 | 25 | .087 | 1.247 |
| Structural | 12 | 36 | 28 | 25 | 1.035 | 2.762 |
| Structural | 18 | 30 | 21 | 20 | .621 | 2.393 |
| Finishing | 6 | 42 | 23 | 24 | .361 | 1.647 |
| Finishing | 12 | 36 | 30 | 25 | .793 | 2.457 |
| Finishing | 18 | 30 | 27 | 24 | 1.961 | 2.542 |

Across the entire specified grid, 233/324 profile-window cases have a strictly greater intermediate absolute divergence than the terminal value and 215/324 have a strict opposite-sign interim gap; all terminal gaps are nonzero on this snapshot. The excess is strictly greater than 1 pp in 117 cases and strictly greater than 2 pp in 57 cases. For example, the finishing 18-month cohort has 27/30 strictly greater intermediate peaks, 24/30 opposite-sign interim gaps, and 14/30 excesses greater than 2 pp. Its mean absolute terminal divergence is 2.082 pp, compared with mean maximum absolute path divergence of 3.724 pp. For shorter structural windows the median excess is small (.087 pp), illustrating that the discrepancy is not uniform across profiles and horizons.

An endpoint summary may therefore omit historical intermediate index divergence. That observation is partly mechanical because the peak includes the endpoint, and it is **not** a probability of actual cost overrun, evidence of financial exposure, a contract timing recommendation or a forecast. Overlapping windows and prefixes reuse the same observations; counts are finite design summaries, not independent tests or frequency estimates for a wider population. The three illustrative shares are not measured industry averages. National wholesale proxies do not measure locality-specific prices, retail prices, actual project quantities, contract escalation clauses, labor, equipment, taxes or other real cost factors. No claim regarding actual building costs or business decisions is made.

## Exact verification and reproduction

Use the existing parent checkout preserving original numerical files at commit `391e1325ec3bef1fba09787d79ac75daf22c01e1`. Original data provenance: Office of Economic Adviser, DPIIT, Ministry of Commerce & Industry WPI series as reproduced in RBI Monthly Bulletin tables; [parent source inventory](../data/SOURCES.md), [original numeric source trace](../data/observations_all_vintages.csv) and original source labels/URLs/hashes remain authoritative. No new source, later-base WPI stitching, interpolation, or change to underlying selected vintage. Original [Zenodo working-paper DOI](https://doi.org/10.5281/zenodo.25666535) metadata and deposited/frozen artifacts remain untouched. This extension is not a new paper, DOI or revision of the dated archive.

```sh
# From this extension directory; standard-library Python 3 only
python3 -m unittest -v
python3 study.py --out fresh-results
python3 audit.py --out fresh-results
diff -qr results fresh-results
```

The protocol and fixed categories were written and hashed before outcome computation ([PROTOCOL.md](PROTOCOL.md)). The runner verifies exact original source/data/endpoint/selected-table hashes and all 324 original endpoints: basket, headline and gap (972 fields) agree to the prespecified 1e-24 tolerance for their original Decimal representation. Independent audit reconstructs all 432 original selected series-month cells from frozen bulletin vintage observations, including all nine provisional flags, verifies selected indices, then derives each cumulative prefix using chained per-series exact rational relatives that telescope to the original start denominator. This independent arithmetic checks all 3,672 prefixes through the exact aggregate summaries, all 324 archived endpoints, exact signs/ties, nearest-rank quantiles, thresholds and nine complete cohorts. Seven mathematical controls passed. Two complete calculations produced byte-identical aggregate outputs on Linux Python 3.12.16 (standard library).

Only nine aggregate cohort rows and source/coverage fingerprints are included here, no individual window dates, trajectories, source values, rupee calculations or individual prefix records. Existing source attribution and parent code license apply; no new license or third-party data grant is made. Independent portfolio extension prepared with automated development assistance; not peer reviewed, an official endorsement, financial or engineering advice, or a causal/prospective claim.
