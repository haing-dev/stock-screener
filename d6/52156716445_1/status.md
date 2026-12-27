# D6 check: UK 3-month rate from the Bank of England's 3-month OIS rate (one run)

Registered in gm/CHANGES.md (data entry D6, 6cd2b93; referee REFEREE_D6_UK_OIS_RATE.md) BEFORE this data is read again. Run 52156716445 (attempt 1), commit 2dbf69f105c4a49143df6b596ebefe2cc7d30811, 2026-12-27 19:03 UTC, tools gm_d6_check-1.1.0 + gm_d6-1.0.1; run month 2026-12.

## Verdict: PASS

Run classification (item 5): completed: the verdict stands (no code fault)

Earlier runs of mode d6 on branch gm-d2-check (code check M2): none

## Inputs

- reference: IR3TIB01GBM156N from branch macro-data-pin-264d0a2, commit 264d0a2cc2f74d02264b30a52d5e8f0950db9cca, last month 2026-01
- candidate source: Bank of England, yield curve data (OIS / SONIA spot curve, short end, 3 months); monthly file cand_gb_ois3m.csv on this branch
- download archive: 936049 bytes
- download latest: 349368 bytes
- archive workbook read: OIS month end data_2016 to 2024.xlsx | sheet 3. spot, short end | maturity row 4 | column 4 | 108 days, first 2016-01-31, last 2024-12-31
- archive workbook read: OIS month end data_2025 to present.xlsx | sheet 3. spot, short end | maturity row 4 | column 4 | 23 days, first 2025-01-31, last 2026-11-30
- archive workbook without a 'spot, short end' sheet: OIS month end data_2009 to 2015.xlsx
- latest workbook read: OIS daily data current month.xlsx | sheet 3. spot, short end | maturity row 4 | column 4 | 13 days, first 2026-12-01, last 2026-12-17
- latest file: read; months it added after the archive: 2026-12
- candidate rows 132, first month 2016-01, last month 2026-12, last observation date 2026-12-17

## Check (item 4; mean absolute difference = candidate minus reference, % a year, unrounded; pass mark 0.25)

- available (an observation after 2026-01, the last within 3 months of the run month): yes (last month 2026-12)

| Period | Role | Months (n of expected) | First | Last | Mean abs diff | Largest abs diff (month) | Mean signed diff |
|---|---|---|---|---|---|---|---|
| 2016-01..2026-01 (window) | all months required | 121 of 121 | 2016-01 | 2026-01 | 0.096235 | 0.580649 (2020-04) | -0.078380 |
| 2016-01..2026-01 (whole window) | GATE | 121 of 121 | 2016-01 | 2026-01 | 0.096235 | 0.580649 (2020-04) | -0.078380 |
| 2022-01..2026-01 | GATE | 49 of 49 | 2022-01 | 2026-01 | 0.069895 | 0.282402 (2022-09) | -0.043859 |
| 2016-01..2019-12 | reported | 48 of 48 | 2016-01 | 2019-12 | 0.123931 | 0.313659 (2016-07) | -0.120124 |
| 2020-01..2021-12 | reported | 24 of 24 | 2020-01 | 2021-12 | 0.094623 | 0.580649 (2020-04) | -0.065372 |

## Old beside new (item 6)

- third attempt's rule (overlap up to 2010-12): no overlap up to 2010-12: LISTED, not offered; fallback in force (recomputed this run: 0 months up to 2010-12)
- this entry's rule (2016-01..2026-01, two gates): PASS

## Candidate after 2026-01 beside the carried value the engine uses now (the level at the splice)

| Month | Candidate (BoE 3-month OIS, month-end) | Carried now (IR3TIB01GBM156N, gm/panel.py) |
|---|---|---|
| 2026-02 | 3.545102 | 3.710000 |
| 2026-03 | 3.815558 | 3.710000 |
| 2026-04 | 3.807325 | 3.710000 |
| 2026-05 | 3.760554 | 3.710000 |
| 2026-06 | 3.754066 | 3.710000 |
| 2026-07 | 3.771739 | 3.710000 |
| 2026-08 | 3.786349 | 3.710000 |
| 2026-09 | 3.880043 | 3.710000 |
| 2026-10 | 4.006510 | 3.710000 |
| 2026-11 | 4.196499 | 3.710000 |
| 2026-12 | 4.081968 | 3.710000 |

Running count of rule changes made after a result (entry item 13): 14 (registration); one more only at switch-on.

Consequences fixed in the entry (item 7): PASS -> the user is asked again with these numbers, nothing changes before her yes; FAIL or NOT AVAILABLE -> nothing changes, the fallback stays; CODE FAULT -> one second run after the fix and a new code check. Nothing of any strategy line is computed here.

