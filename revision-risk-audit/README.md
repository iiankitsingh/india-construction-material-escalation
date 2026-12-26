# How provisional WPI revisions change construction-material escalation signals
Companion analysis to [Beyond Headline Inflation](https://doi.org/10.5281/zenodo.25666535). This is a separate reproducible extension, not an amended DOI paper or peer-reviewed study.

## Question and result
Using the frozen April 2022–March 2026 official WPI extracts in the parent repository (Office of the Economic Adviser / RBI Bulletin, 2011–12 base), compare the earliest sampled bulletin with the latest sampled non-provisional bulletin for each month/series. Exact rational arithmetic and independent 90-digit Decimal reconstruction agree over all 432 endpoint records, 369 eligible cell revisions and 225 eligible basket-window comparisons. Across each of nine series, 41/48 months had a first provisional observation followed by a later sampled non-provisional observation. These are observed sampled-vintage comparisons, not a complete release calendar.

| Basket | Window | Eligible | Median absolute gap revision (pp) | Max absolute gap revision (pp) | Sign reversal | >1 pp |
|---|---:|---:|---:|---:|---:|---:|
| Balanced | 6 months | 40 | 0.325 | 1.253 | 1 | 2 |
| Structural | 6 months | 40 | 0.314 | 1.329 | 0 | 2 |
| Finishing | 6 months | 40 | 0.277 | 2.039 | 4 | 2 |
| Balanced | 12 months | 35 | 0.318 | 1.387 | 4 | 5 |
| Structural | 12 months | 35 | 0.272 | 1.347 | 3 | 2 |
| Finishing | 12 months | 35 | 0.277 | 2.180 | 2 | 3 |

14/225 gaps reverse sign (the same overlapping windows recur across baskets, not independent samples); 16/225 change by more than one percentage point. Largest observed absolute revision is 2.180 pp in the finishing basket over June 2022–June 2023. This illustrates how conclusions about whether material inflation exceeded headline inflation can change after revisions. On a hypothetical ₹1 crore *material-only* basket, 2.180 pp corresponds to ₹2.18 lakh in the computed gap, not a predicted cost or loss. Overlapping dates and reused observations mean counts are descriptive, not probabilities. Latest sampled non-provisional readings are not guarantees of a definitive final value. All 6/12-month endpoint cases with no later-finalized provisional input or missing final observations are explicitly excluded and counted.

## Reproduction
Run from this extension directory with Python 3.12 or compatible standard library:
```sh
python revision_audit.py --source ../data/observations_all_vintages.csv --out results
python audit.py ../data/observations_all_vintages.csv results
python -m unittest -v
```
The parent numeric source file SHA-256 is caf883fd7ff7d593b19de75f6da50dc8784f63efb0eba93d229a330b43babd94. All exact comparative figures and source bulletin IDs are in the output CSVs. Original code subject to parent MIT license; source values retain original attribution. No new source data or license grants. Automated development assistance used. Not financial, contract, or project-investment advice.
