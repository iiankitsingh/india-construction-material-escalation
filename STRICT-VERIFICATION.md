# Optional strict audit of the historical working-paper tables

The original arithmetic audit and published protocol, data, tables, PDF,
DOI and checksum manifest remain untouched. This independent optional
verification additionally requires every expected row/key and checks
each field of all five archived numerical CSV tables.

```sh
python3 verify_frozen_tables.py --out results
python3 study.py --out fresh-results
python3 verify_frozen_tables.py --out fresh-results
python3 -m unittest -v test_study.py test_verify_frozen_tables.py
```

Use a separate fresh output directory. The verifier is stdlib-only, reads
files without writing to them, and checks both retained historical
source trace and calculated values. It checks the immutable source trace's
checksum and the 1,260 extract rows against all 34 recorded official bulletin
IDs, exact URLs, recorded HTML SHA-256 values, commodity codes, month and
provisional flags. Nine header strings differ only in spaces/punctuation
across tables within a bulletin (e.g. `Apr. (P)` and `Apr.(P)`); they match
the same month/flag and normalized spelling. The source trace is frozen
numeric extracts and attribution, not a copy of the RBI HTML. **No current
remote RBI HTML or deposited DOI file is fetched, revalidated or inferred
by this tool.**

It independently rebuilds exact best-vintage choices for the fixed
432 cells, checks the complete 48 month × 9 series index panel and
all 324 eligible historical profile/horizon/start/end windows, and
recalculates the nine scenario and nine material summary rows. It checks
key uniqueness/coverage, exact flags/integers, median and threshold counts,
window endpoints and numeric fields against independent rational values
(tolerance 1e-24 relative/absolute solely for the archived precision-28
decimal serialization). It rejects missing/duplicate rows, unknown
keys and incorrect values before reporting success. The original audit
could print nine aggregate summaries with a missing summary row
and does not read the material summary file; this additional check
covers both omissions. The verified original results do not change.

These calculations concern only the original hypothetical material-only
historical national index comparisons. They establish neither actual
construction costs, forecasts, financial/contractual advice, nor
endorsement by the issuing institutions.

## Historical checksum versus the living repository

The original `SHA256SUMS` (SHA-256
`63a5a800f5758be53db32e6062970c8220a60c64f2340aea3376311e94227d77`)
was fully matched to the historical Git snapshot
[b005b89f7807bdaa436cd8e759023625300966fc](https://github.com/iiankitsingh/india-construction-material-escalation/tree/b005b89f7807bdaa436cd8e759023625300966fc).
All 26 listed files at that Git snapshot matched. For exact historical
byte verification, use that snapshot and run `sha256sum -c SHA256SUMS`
(on macOS, `shasum -a 256 -c SHA256SUMS`).

At later checked Git snapshot
[154481c803c0fc9c83e90dc637b06ca5316b8359](https://github.com/iiankitsingh/india-construction-material-escalation/tree/154481c803c0fc9c83e90dc637b06ca5316b8359),
the 25 original non-README files still matched; the living README had
later follow-up links, so its historical checksum did not match. This
is documented drift, not a claim that the whole current repository is
the frozen historical snapshot. Do not rewrite the original checksum
manifest to include later work. A Git snapshot is not proof of deposited
Zenodo file identity.

The already-cited working-paper DOI
[10.5281/zenodo.25666535](https://doi.org/10.5281/zenodo.25666535)
has DataCite public metadata identifying this title, Ankit Singh,
working paper version 1.0 (2026), and the linked Git repository; this
is a citation metadata check only, not a peer-review or affiliation
claim. The DOI and original archive are unchanged.
