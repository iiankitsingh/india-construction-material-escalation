# Beyond Headline Inflation: Construction-Material Escalation Risk in India

Independent working paper by Ankit Singh, 27 December 2026. Not peer reviewed, not affiliated with a data provider, and not a project estimate or contractual recommendation.

Using 48 months (April 2022–March 2026) of national 2011–12-base wholesale price indices from 34 RBI Bulletins, the study compares 324 overlapping hypothetical material procurement windows with headline WPI. The largest 12-month positive difference is 4.14 percentage points for the finishing-heavy scenario; the largest negative difference is −6.39 points for the structural scenario. Weights are illustrative, not Indian industry averages.

## Read and reproduce

**One-command offline reproducibility check:** run `python3 -B replay_all.py` from a checkout with Python 3.12 or compatible standard library. It verifies the original frozen manifest (excluding only this living README, as documented in [STRICT-VERIFICATION.md](STRICT-VERIFICATION.md)), verifies all five extension manifests, runs 45 existing study tests and nine runner tests, and recomputes all six numerical studies in temporary directories. It checks 81 manifest entries (including repeated entries across manifests) and 27 regenerated files for exact byte equality. Tested on macOS arm64 with Python 3.12 and 3.15. No downloads, freshly fetched bulletin verification, PDF/PNG regeneration, data redistribution, or DOI changes. Original archived PDF and PNG are verified by checksum, not regenerated.

- [Zenodo working-paper DOI: 10.5281/zenodo.25666535](https://doi.org/10.5281/zenodo.25666535) · [Publication landing page](https://iiankitsingh.github.io/research/india-construction-material-escalation/)
- [Observed-vintage revision sensitivity](revision-risk-audit/README.md): 369 cell revisions, 225 basket windows, 14 headline-gap sign reversals.
- [Historical vintage-constrained forecast backtest](vintage-forecast-backtest/README.md): 1,050 exact predictions; simple persistence led at three and six months, headline momentum at one month.
- [Budget-mix sensitivity extension](basket-weight-sensitivity/README.md): exact bounds under uncertain material shares, independently verified using 45,756 feasible vertices.
- [Working paper (PDF)](paper/india-construction-material-escalation.pdf) and [text](paper/PAPER.md)
- [Analysis protocol](PROTOCOL.md)
- [Numerical inputs and source trace](data/observations_all_vintages.csv)
- [Scenario results](results/windows.csv), [summary](results/window_summary.csv), [chart](results/material_escalation.png)
- [Validation record](VALIDATION.txt)

The main calculations and independent rational-arithmetic audit require only Python 3. Run from this directory:

```sh
python -m unittest -v
python study.py --out fresh-results
python audit.py --out fresh-results
```

The six tests, 432 selected vintage cells, 324 calculations, and nine summaries were independently checked; the supplied numerical results reproduced byte-for-byte.

Optional: install requirements.txt in an isolated Python environment. Run `python fetch_extract.py` to retrieve official bulletin tables and extract numerical inputs. The source pages may change; source hashes are recorded with the extracted observations. Original raw HTML is deliberately not redistributed. This will regenerate the input files, so use a copy. With the retrieved snapshots, `python audit.py --out results --verify-sources` independently checks source cells. Run `python figure.py` to generate the chart and `python render_paper.py` to render the report (requires system DejaVu fonts at the script's specified path).

## Source and limitations

The underlying indices are published by the Office of the Economic Adviser, DPIIT, Ministry of Commerce & Industry, and reproduced in RBI Monthly Bulletin detailed WPI tables. Individual source URLs, codes, headers and SHA-256 hashes accompany the numeric observations. The nine March 2026 values are provisional in the selected vintages. New 2022–23-base WPI is not spliced into the older historical series. The data are national wholesale indicators, not site-specific purchase prices, actual project BOQs or retail housing prices. No original government publication is relicensed. Original software code is available under the [MIT License](LICENSE-CODE). The original working paper is separately licensed under [CC BY 4.0](LICENSE-PAPER.md). Third-party source material and official numerical extracts retain their respective rights and attribution; the MIT license applies only to original software.

## Follow-up: historical material-price co-movement

[Material co-movement covariance decomposition](material-comovement-decomposition/README.md) verifies 129 aligned historical windows, 256 covariance cells, and 252 pair contributions on the pinned official WPI snapshot. Signed off-diagonal variance shares differ between monthly and overlapping annual windows and between eras, illustrating dependence on the sample and horizon. Six tests, independent exact arithmetic audit and Mac replay matched. Illustrative national index baskets only, not a construction quote, engineering specification, financial advice, or forecast.

## Follow-up: within-window index-gap paths

[Intermediate divergence versus endpoint audit](within-window-gap-paths/README.md) evaluates 3,672 cumulative prefixes of all 324 fixed original profile-window cases. In 233 cases an intermediate absolute gap exceeds the terminal magnitude; 215 show an opposite-sign interim gap. All 432 selected vintage cells, 324 original endpoints and nine exact aggregate cohorts independently verified; seven tests and byte-identical cloud replay. Descriptive overlapping historical national-index proxies only, not actual costs, contracts or forecast; original paper and DOI unchanged.
