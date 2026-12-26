# Material-price co-movement and the mismatch with headline inflation

Companion to the parent [India construction-material escalation working paper](../README.md), using its frozen 48-month snapshot of the 2011–12-base national WPI material proxies (Apr2022–Mar2026). The parent asked how the hypothetical fixed-composition material basket changes relative to headline WPI. This extension asks a different question: how much of the **observed variation** in basket changes comes from individual constituent variation versus their contemporaneous co-movement, and how does basket/headline co-movement affect the variability of their gap?

![Full-cohort descriptive correlation matrices](results/correlation.svg)

## Findings

Each row below reports the sample standard deviation of historical price-relative changes (percentage points), rather than a forecast, cost estimate, or probability of future escalation. The 12-month windows overlap heavily.

| Horizon/profile | Basket SD | Headline SD | Basket–headline gap SD | Diagonal-only basket SD | Signed off-diagonal share of basket variance |
|---|---:|---:|---:|---:|---:|
| 1m balanced | 0.750 | 0.705 | 1.037 | 0.708 | +10.8% |
| 1m structural | 0.795 | 0.705 | 1.031 | 0.760 | +8.5% |
| 1m finishing | 0.652 | 0.705 | 1.035 | 0.618 | +10.2% |
| 12m balanced | 1.882 | 1.742 | 2.283 | 1.923 | −4.5% |
| 12m structural | 1.859 | 1.742 | 2.077 | 1.886 | −2.9% |
| 12m finishing | 1.406 | 1.742 | 2.263 | 1.757 | −56.1% |

- Contemporaneous co-movement contributed positively to the three one-month basket variances, but negatively to all three 12-month basket variances. The finishing profile's 12-month observed basket variance was lower than its diagonal-only algebraic comparator: the off-diagonal term is −56.1% of observed variance (not a 56.1% reduction relative to the diagonal-only baseline). This is not a recommendation to change material mix; those weights are hypothetical and actual designs constrain quantities.
- Even the lower-variability finishing basket has a 12-month basket–headline gap SD of 2.263 pp. Its contemporaneous basket/headline correlation is −0.022 on these 36 windows. Headline and basket movements can differ, but this does not assert predictability or future lead-lag.
- In the one-month structural basket, mild-steel-long-products proxy contributes 62.0% of observed variance under the signed covariance allocation; clay building materials contribute 52.6% and 67.2% in balanced and finishing, respectively. These allocations are association-based, not causal shares of escalation. Some components have negative signed contributions, reflecting offsetting historical co-movement.
- Time-period sensitivity: off-diagonal contribution for the structural 1-month scenario changes from −1.9% of observed variance in Apr2022–Mar2024 to +18.9% in Apr2024–Mar2026. Each contains only 23 within-era transitions, excluding the boundary month change. This cautions against interpreting the full-period covariance as stable.

## Definitions and checks

Frozen [protocol](PROTOCOL.md) before calculation; exact price-relative changes 100×(end index/start index−1), fixed start-period expenditure shares in the parent's balanced, structural and finishing profiles. For historical material changes r_i and fixed weights w_i, basket B=sum_i w_i r_i. The sample variance of B decomposes into diagonal sum_i w_i² Var(r_i) and off-diagonal 2 sum_{i<j} w_i w_j Cov(r_i,r_j). Component allocations w_i Cov(r_i,B) sum to Var(B) exactly; signed shares sum to one but individual shares need not lie in [0,1]. For headline H, gap G=B−H, Var(G)=Var(B)+Var(H)−2 Cov(B,H), and allocations w_i Cov(r_i,G) and −Cov(H,G) sum to Var(G). Sample covariance uses n−1 denominator. The diagonal-only SD is an algebraic reference holding measured marginal variances fixed and ignoring co-movement, not a realizable independent price scenario or counterfactual policy.

Four fixed cohorts: full one-month (47 changes), full 12-month (36 changes), early and late within-era monthly (23 changes each). Complete 129 aligned windows across cohorts; early and late overlap the parent full data, so they are not independent replications. All seven material proxy series and headline are aligned exactly. Parent source commit 34d17c189fa4fa2332394e1ee5f3654fd98f3298; both source observations and selected indices SHA-256 verified. Latest non-provisional-first rule reproduced every 432 selected series-month cells; nine entries at the latest month are provisional.

## Reproduction

Python 3.12.16 standard library only; no newly fetched source material. Run from this subdirectory in a parent checkout containing the pinned data files:

```sh
sha256sum -c FROZEN.sha256
python -m unittest -v
python study.py --source .. --out fresh-results
python audit.py --source .. --out fresh-results
python figure.py fresh-results
diff -r results fresh-results
sha256sum -c ARTIFACTS.sha256
```

Six unit tests passed. Independent exact rational audit rebuilt 432 selected indices, 129 aligned windows, 256 covariance cells, 32 marginal summaries, 12 basket summaries, 252 pair terms and 96 component allocations via a separate direct-product-sum formula; Python statistics.covariance independently checked against the exact values (max numerical difference 1.78e-15 pp²). All eight outputs, including the SVG, were byte-identical in a complete replay.

Source: Office of Economic Adviser, DPIIT, Ministry of Commerce & Industry, 2011–12-base WPI, as reproduced in RBI Monthly Bulletin detailed WPI tables. See the parent's [source inventory](../data/SOURCES.md), selected vintages and numerical observations, which retain original source URLs, bulletin IDs and HTML hashes. Original analysis code covered by parent MIT code license; no new license over agency publications or data. These broad national price indices and illustrative weights are not site quotes, construction specifications, material substitutions, actual costs, investment guidance, or a forecast. No new policy, causal or inferential claim; no peer review or institutional endorsement. Prepared with automated development assistance.
