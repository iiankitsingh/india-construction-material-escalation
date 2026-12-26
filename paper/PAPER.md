# Beyond Headline Inflation: Construction-Material Escalation Risk in India
## An empirical audit of official wholesale price indices, April 2022–March 2026

**Ankit Singh | Independent research portfolio | 27 December 2026**  
Technical working paper; prepared with automated development assistance. Not peer reviewed and not affiliated with RBI, MoSPI or the Office of the Economic Adviser.

### Abstract
India's residential construction budgets are exposed to cement, steel, bricks, concrete articles and finishing-material prices, yet headline wholesale inflation is an imperfect stand-in for these procurement costs. This study reconstructs 48 monthly observations of seven material indices, the all-commodities index and fuel/power index from 34 Reserve Bank of India bulletin editions reporting the Office of the Economic Adviser's 2011–12 WPI series. It computes 324 overlapping 6-, 12- and 18-month hypothetical procurement-cost changes across structural-heavy, balanced and finishing-heavy baskets, with all-commodities WPI as a benchmark. At 12 months, the average basket-minus-headline gap is −2.22 percentage points for the structural mix, −1.53 for the balanced mix and −0.76 for the finishing-heavy mix; however, the finishing-heavy basket exceeds headline inflation by as much as 4.14 pp. The largest structural overstatement by headline WPI is 6.39 pp. The results motivate material-specific escalation monitoring without claiming actual developer cost overruns, project price estimates or causal effects on housing affordability. The dataset, vintage-selection method, scenario assumptions and reproducible calculations are included.

### 1. Introduction
Headline WPI summarizes price changes across a broad goods basket, not the cost structure of a construction project. Material procurement exposure differs between reinforced concrete, masonry, and finishing phases. Cabinetry, glass, paint and concrete products may move differently from steel and cement, so a uniform headline escalator can overstate or understate a developer's material exposure. MoSPI's construction national-accounts methodology explicitly monitors several construction inputs, including cement, steel, bricks/tiles and glass [3]. This analysis asks a narrower question: how far does a hypothetical material basket diverge from the headline national WPI over realistic procurement horizons? It offers evidence for sensitivity analysis, not a project estimate or legal interpretation of escalation clauses.

### 2. Data, provenance and method
OEA/DPIIT defines WPI as a wholesale price measure. The study extracts the published numeric cells from 34 RBI Bulletin WPI tables [1] using exact commodity codes, year and month headers. It selects the newest available non-provisional vintage for each month/series, falling back to the latest provisional observation where no final value was available in the selected sources. The resulting panel contains 432 observations: 48 months × nine indices, including seven materials, all commodities and fuel/power. Nine observations (March 2026) are provisional. 291 month-series combinations have differing values across the sampled vintages. All 432 selected cells were cross-checked against their bulletin source by an independent HTML table parser.

| Material | Balanced | Structural | Finishing |
|---|---:|---:|---:|
| Cement, lime & plaster | 25% | 30% | 15% |
| Mild steel, long products | 30% | 45% | 15% |
| Clay building materials | 15% | 10% | 15% |
| Glass and glass products | 5% | 3% | 15% |
| Wood panels | 10% | 4% | 20% |
| Paints/coatings | 5% | 3% | 10% |
| Concrete articles | 10% | 5% | 10% |

These are illustrative expenditure shares for a material-only procurement budget, not industry-average BOQ weights. For start month s and end t, estimate basket change as 100 × [sum_j w_j I_j(t)/I_j(s) − 1]; headline change is 100 × [WPI(t)/WPI(s) − 1]. Compare the percentage-point difference on matched windows. The same base date is used for every item in each scenario, with no splicing or extrapolation. Mild steel long products is a rough proxy for structural steel/reinforcement, not a dedicated rebar price series. New 2022–23-base WPI was launched in June 2026 [2], so the analysis stops in March 2026 on the old base. It does not combine the two.

### 3. Results
**Table 1. Full-period change, April 2022–March 2026 (old base)**

| Index | Change |
|---|---:|
| Cement, lime & plaster | −0.75% |
| Mild steel long products | −10.87% |
| Clay building materials | +5.61% |
| Glass & glass products | +8.22% |
| Wood panels | +1.76% |
| Paints/coatings | −2.26% |
| Concrete articles | +4.90% |
| All commodities | +5.58% |

The national indices move in different directions. Clay building materials had the widest observed 12-month swings among these material series: +16.24% and −15.35% in different overlapping years. Glass's largest observed 12-month increase was +10.10%; mild steel's largest decline was −8.42%. Results are historical only.

![Material indices and 12-month escalation gaps](../results/material_escalation.png)

**Table 2. Material basket minus headline WPI (percentage points)**

| Scenario | Horizon | Windows | Mean gap | Minimum | Maximum | Above headline |
|---|---:|---:|---:|---:|---:|---:|
| Balanced | 6m | 42 | −0.70 | −4.01 | +2.89 | 14 |
| Balanced | 12m | 36 | −1.53 | −5.90 | +1.78 | 9 |
| Balanced | 18m | 30 | −2.71 | −7.61 | +2.55 | 3 |
| Structural | 6m | 42 | −1.06 | −4.46 | +2.72 | 13 |
| Structural | 12m | 36 | −2.22 | −6.39 | +0.96 | 7 |
| Structural | 18m | 30 | −3.72 | −8.70 | +1.70 | 2 |
| Finishing | 6m | 42 | −0.29 | −3.36 | +3.55 | 18 |
| Finishing | 12m | 36 | −0.76 | −5.38 | +4.14 | 15 |
| Finishing | 18m | 30 | −1.60 | −5.96 | +1.92 | 8 |

The 12-month finishing-heavy example May 2022–May 2023 shows +0.53% material escalation vs −3.61% headline WPI: a 4.14 pp gap. For an illustrative Rs 1 crore starting material-only budget, this is Rs 4.14 lakh more than a headline-based projection. Conversely, October 2023–October 2024 structural basket change was −3.63% vs headline +2.75%, a −6.39 pp gap. Neither example represents an actual contract, realized expense or recommended allowance.

### 4. Implications for construction procurement
Use material-specific purchase-order exposure and supplier quotes as a project budget's primary evidence; a headline WPI correction is a broad context check. Maintain a pricing schedule by procurement phase; run a separate stress scenario for structural and finishing packages rather than treating every input as moving at the same rate. Label provisional indices and revisit estimates when final vintages arrive. Where contracts use WPI, distinguish 2011–12 and 2022–23 base series and obtain a project-specific professional review of the applicable escalation mechanism. This analysis does not evaluate actual contractual obligations.

### 5. Limitations and future research
The price series measure national wholesale commodity-group movements, not site-specific acquisition or delivered prices. These are fixed, hypothetical material-only baskets; land, labour, finance, equipment, transport, taxes, schedule changes, wastage and approvals are excluded. Housing sale prices, household incomes and affordability are not measured. The overlapping windows are not independent and do not support probabilistic forecasts or formal inference. Vintage revisions, source coverage and broad material groups limit precision. Future work should validate the basket against anonymized project BOQs, independently recorded tender quotations in different cities, labour cost indices and the new WPI/PPI series, using an explicit bridge rather than a raw splice.

### 6. Reproducibility
The code selects the 432 observations, evaluates the 324 scenarios and generates nine summary rows. Six unit tests pass; an independent source-cell parser verifies each selected observation, and exact rational-price calculations verify every scenario and its summary. A fresh run reproduces tabular results byte for byte. The underlying selected numerical facts retain OEA and RBI attribution; raw website HTML is not redistributed. Exact source URLs and SHA-256 hashes appear in the data table. No claim of novelty, peer-reviewed publication or endorsement is made.

### References
[1] Reserve Bank of India, Monthly Bulletin, Wholesale Price Index detailed tables, April 2022–March 2026 analysis vintages. Example representative tables: July 2024 (ID 22743), July 2025 (ID 23540), December 2025 (ID 23874), May 2026 (ID 24202). OEA/DPIIT is the primary data provider. The numerical extract lists all 34 official source URLs and dates/month headers.
[2] Office of the Economic Adviser, Department for Promotion of Industry and Internal Trade, *Press Release on New Series of Wholesale Price Index and Producer Price Indices with Base Year 2022–23*, 15 June 2026, https://www.eaindustry.nic.in/archive_data/wpi_press_release_202223/press_release_202605.pdf
[3] MoSPI, *Report of the Sub-Committee on Regional Accounts*, construction methodology, https://mospi.gov.in/uploads/documents/ReportSubCommitteeOnRegionalAccounts.pdf
[4] Reserve Bank of India, *Handbook of Statistics on the Indian Economy*, Table 162, 31 July 2026, https://rbi.org.in/SCRIPTs/PublicationsView.aspx?id=23987 
