# D4 rehearsal (builder, 2026-12-12; invented later months, no network)

Inputs: the frozen inputs (cache/macro/raw, INPUT_MANIFEST_2026-12-10) + the 19 card input files of branch macro-data
264d0a2 + INVENTED rows after 2026-09 (rehearsal_make_raw.py): Oct and Nov bars and a December bar + live row stamped
2026-12-10 for the 78 Yahoo files, 15 of the 16 futures WITHOUT a November bar (Sunday month), daily files to 2026-12-10
(invented D_CL_F, D_NG_F; HO=F and RB=F have no daily file), one fund (EWJ) re-scaled by 0.985 over its whole history,
other date,value files and the CA/DE/GB/JP central-bank yield files carried to 2026-11 / 2026-12-10 (AU left as is).
Run date --today 2026-12-11. Ledgers in = branch gm-live-record at 8f55c5f. Store = a scratch copy of the seed with a
local bare repo as its remote. Every number below is invented-data output: it tests the plumbing, nothing else.

Without --store the new record.py and the record.py of main (HEAD f91d5c1) wrote byte-identical files (status.md,
health.json, latest.json, lines.json, returns.csv, changes.json with the run minute masked; ledger.csv.gz identical bytes).

## Run 0: dry run (--store --dry-run; store and ledgers untouched, store tree sha256 equal before/after)

```
D4 price store: commit read fd8482f26dc1218a79b5e304d87de11098326743 | manifest sha256 a456ac0ba6352a240e58dfae27a213201562ac705c3ff655b72aef76909ca5a9 | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.0-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 122, returns rows 30
D4 positions gate on the rebuilt files (DECIDING, thresholds as registered):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 1.00000 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
GATE R (returns continuity, 2011-01..2026-09, each line against series.csv; corr >= 0.99 when >= 24 non-zero months, else every month within 0.0005)
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 1.00000 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
Old beside new, per line (earning month: method before D4 = fresh downloads alone with D3 as registered / D4 = rebuilt files):
  2026-10: book -1.6040% / -1.6040%; base -2.0875% / -2.0875%; trend -2.3874% / -2.3874%; carry +1.7319% / +1.7319%; econ -2.4083% / -2.4083%; value +0.9891% / +0.9891%; c2r1 +0.0000% / +0.0000%; c3r2 -0.7319% / -0.7319%; c4r1 -0.0041% / -0.0041%; c4r5 -0.0741% / -0.0741%; spx -2.0198% / -2.0198%; cash +0.3283% / +0.3283%; risk -2.6220% / -2.6220%
  2026-11: book +0.1667% / +0.1555%; base +0.4072% / +0.4076%; trend +0.1132% / +0.1014%; carry +0.0494% / +0.0494%; econ +0.2090% / +0.2056%; value -0.3283% / -0.3283%; c2r1 +0.0000% / +0.0000%; c3r2 +0.3176% / +0.3176%; c4r1 -0.1277% / -0.1277%; c4r5 +0.0000% / +0.0000%; spx -0.3085% / -0.3085%; cash +0.3283% / +0.3283%; risk +0.1720% / +0.1607%
  2026-12: book -0.0728% / +0.1150%; base -0.1997% / -0.0341%; trend +0.0696% / +0.3322%; carry +0.6213% / +0.6213%; econ -0.4939% / -0.4307%; value -0.6712% / -0.6712%; c2r1 +0.0000% / +0.0000%; c3r2 +0.3176% / +0.3176%; c4r1 -0.0068% / -0.0068%; c4r5 +0.1233% / +0.1233%; spx n/a / n/a; cash n/a / n/a; risk +0.0272% / +0.2761%
## Price store (data entry D4, gm_store-1.0.0)
store commit read: fd8482f26dc1218a79b5e304d87de11098326743 | manifest sha256 a456ac0ba6352a240e58dfae27a213201562ac705c3ff655b72aef76909ca5a9
months up to 2026-09 from the store only; later months: kind F (16 front futures) from the daily file's last close of the month, else the monthly bar; kind B (62) from the monthly bar x k
values to store this run (settled months the store does not hold): 154
  Y_000001_SS.csv: 2026-10 3652.200303 (monthly bar), 2026-11 3432.971406 (monthly bar)
  Y_AUDUSD_X.csv: 2026-10 0.705501 (monthly bar), 2026-11 0.711441 (monthly bar)
  Y_BNO.csv: 2026-10 60.406695 (monthly bar), 2026-11 59.919067 (monthly bar)
  Y_BRL_X.csv: 2026-10 5.337189 (monthly bar), 2026-11 5.300307 (monthly bar)
  Y_BZ_F.csv: 2026-10 115.007108 (daily close), 2026-11 113.378949 (daily close)
  Y_CAD_X.csv: 2026-10 1.388772 (monthly bar), 2026-11 1.378909 (monthly bar)
  ... (see d4_report.txt; one line per file)
k (kind B, where |k - 1| > 1e-06; range of store / fresh over the common months of the six-month window):
  Y_EWJ.csv k 0.98500000 at 2026-09, range 0.98499999..0.98500000
kind F daily files (match with the store up to 2026-09, needs 95% within 0.5%):
  Y_BZ_F.csv 100.0% over 197 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_CL_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_CT_F.csv 100.0% over 321 months -> daily close used | new months 2026-10,2026-11,2026-12
  Y_GC_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_HG_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_HO_F.csv n/a over 0 months -> monthly bar used | new months 2026-10,2026-12
  Y_KC_F.csv 100.0% over 275 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_LE_F.csv 100.0% over 262 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_NG_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_PL_F.csv 100.0% over 285 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_RB_F.csv n/a over 0 months -> monthly bar used | new months 2026-10,2026-12
  Y_SB_F.csv 100.0% over 273 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_SI_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZC_F.csv 100.0% over 269 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZS_F.csv 100.0% over 267 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZW_F.csv 100.0% over 269 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
files named (no fresh month, missing or unreadable fresh file): Y_HO_F.csv: no daily file; Y_RB_F.csv: no daily file
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
fresh download against the store, months up to 2026-09 (value where the store has none / none where the store has one / more than 0.5% away):
  Y_EWJ.csv 0 / 0 / 367
Y files not among the 78, read as fetched (0): none
sha256 of the fresh Y files (moved out of the raw folder):
sha256 of the daily D files (read as fetched):
sha256 of the rebuilt files:
next months that start on a Sunday (a missing monthly futures bar is expected there): 2027-08, 2028-10, 2029-04, 2029-07
running count of rule changes made after a result: 11
D4 invariant: every price of a settled month behind the 15 official rows of this run is in the store
DRY RUN: nothing written to the ledgers or the store; returns rows that would be added 1, restated 20; values that would be stored 154 (d4_would_store.csv; stored only if the positions gate passes: PASS)
gm_live-2.4.0-d4 | decision month 2026-11 | positions gate PASS | returns rows added 1, restated 20 | positions changed False | DRY RUN (nothing written)
```

## Run 1: real run into scratch ledgers; then store append + verify --prev + push (local remote)

```
D4 price store: commit read fd8482f26dc1218a79b5e304d87de11098326743 | manifest sha256 a456ac0ba6352a240e58dfae27a213201562ac705c3ff655b72aef76909ca5a9 | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.0-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 122, returns rows 30
D4 positions gate on the rebuilt files (DECIDING, thresholds as registered):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 1.00000 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
GATE R (returns continuity, 2011-01..2026-09, each line against series.csv; corr >= 0.99 when >= 24 non-zero months, else every month within 0.0005)
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 1.00000 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
Old beside new, per line (earning month: method before D4 = fresh downloads alone with D3 as registered / D4 = rebuilt files):
  2026-10: book -1.6040% / -1.6040%; base -2.0875% / -2.0875%; trend -2.3874% / -2.3874%; carry +1.7319% / +1.7319%; econ -2.4083% / -2.4083%; value +0.9891% / +0.9891%; c2r1 +0.0000% / +0.0000%; c3r2 -0.7319% / -0.7319%; c4r1 -0.0041% / -0.0041%; c4r5 -0.0741% / -0.0741%; spx -2.0198% / -2.0198%; cash +0.3283% / +0.3283%; risk -2.6220% / -2.6220%
  2026-11: book +0.1667% / +0.1555%; base +0.4072% / +0.4076%; trend +0.1132% / +0.1014%; carry +0.0494% / +0.0494%; econ +0.2090% / +0.2056%; value -0.3283% / -0.3283%; c2r1 +0.0000% / +0.0000%; c3r2 +0.3176% / +0.3176%; c4r1 -0.1277% / -0.1277%; c4r5 +0.0000% / +0.0000%; spx -0.3085% / -0.3085%; cash +0.3283% / +0.3283%; risk +0.1720% / +0.1607%
  2026-12: book -0.0728% / +0.1150%; base -0.1997% / -0.0341%; trend +0.0696% / +0.3322%; carry +0.6213% / +0.6213%; econ -0.4939% / -0.4307%; value -0.6712% / -0.6712%; c2r1 +0.0000% / +0.0000%; c3r2 +0.3176% / +0.3176%; c4r1 -0.0068% / -0.0068%; c4r5 +0.1233% / +0.1233%; spx n/a / n/a; cash n/a / n/a; risk +0.0272% / +0.2761%
## Price store (data entry D4, gm_store-1.0.0)
store commit read: fd8482f26dc1218a79b5e304d87de11098326743 | manifest sha256 a456ac0ba6352a240e58dfae27a213201562ac705c3ff655b72aef76909ca5a9
months up to 2026-09 from the store only; later months: kind F (16 front futures) from the daily file's last close of the month, else the monthly bar; kind B (62) from the monthly bar x k
values to store this run (settled months the store does not hold): 154
  Y_000001_SS.csv: 2026-10 3652.200303 (monthly bar), 2026-11 3432.971406 (monthly bar)
  Y_AUDUSD_X.csv: 2026-10 0.705501 (monthly bar), 2026-11 0.711441 (monthly bar)
  Y_BNO.csv: 2026-10 60.406695 (monthly bar), 2026-11 59.919067 (monthly bar)
  Y_BRL_X.csv: 2026-10 5.337189 (monthly bar), 2026-11 5.300307 (monthly bar)
  Y_BZ_F.csv: 2026-10 115.007108 (daily close), 2026-11 113.378949 (daily close)
  Y_CAD_X.csv: 2026-10 1.388772 (monthly bar), 2026-11 1.378909 (monthly bar)
  ... (see d4_report.txt; one line per file)
k (kind B, where |k - 1| > 1e-06; range of store / fresh over the common months of the six-month window):
  Y_EWJ.csv k 0.98500000 at 2026-09, range 0.98499999..0.98500000
kind F daily files (match with the store up to 2026-09, needs 95% within 0.5%):
  Y_BZ_F.csv 100.0% over 197 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_CL_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_CT_F.csv 100.0% over 321 months -> daily close used | new months 2026-10,2026-11,2026-12
  Y_GC_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_HG_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_HO_F.csv n/a over 0 months -> monthly bar used | new months 2026-10,2026-12
  Y_KC_F.csv 100.0% over 275 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_LE_F.csv 100.0% over 262 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_NG_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_PL_F.csv 100.0% over 285 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_RB_F.csv n/a over 0 months -> monthly bar used | new months 2026-10,2026-12
  Y_SB_F.csv 100.0% over 273 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_SI_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZC_F.csv 100.0% over 269 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZS_F.csv 100.0% over 267 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZW_F.csv 100.0% over 269 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
files named (no fresh month, missing or unreadable fresh file): Y_HO_F.csv: no daily file; Y_RB_F.csv: no daily file
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
fresh download against the store, months up to 2026-09 (value where the store has none / none where the store has one / more than 0.5% away):
  Y_EWJ.csv 0 / 0 / 367
Y files not among the 78, read as fetched (0): none
sha256 of the fresh Y files (moved out of the raw folder):
sha256 of the daily D files (read as fetched):
sha256 of the rebuilt files:
next months that start on a Sunday (a missing monthly futures bar is expected there): 2027-08, 2028-10, 2029-04, 2029-07
running count of rule changes made after a result: 11
D4 invariant: every price of a settled month behind the 15 official rows of this run is in the store
gm_live-2.4.0-d4 | decision month 2026-11 | positions gate PASS | returns rows added 1, restated 20 | positions changed True
```

## Run 2: same inputs again, store after run 1

```
D4 price store: commit read 395dfd43a682a657e233d7670acde3049ee96fa5 | manifest sha256 6523504a565f4207e83dbd2da4e7b0222678838eb9260a6a2e97386dbd936aba | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.0-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 244, returns rows 51
D4 positions gate on the rebuilt files (DECIDING, thresholds as registered):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 1.00000 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
GATE R (returns continuity, 2011-01..2026-09, each line against series.csv; corr >= 0.99 when >= 24 non-zero months, else every month within 0.0005)
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 1.00000 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
Old beside new, per line (earning month: method before D4 = fresh downloads alone with D3 as registered / D4 = rebuilt files):
  2026-10: book -1.6040% / -1.6040%; base -2.0875% / -2.0875%; trend -2.3874% / -2.3874%; carry +1.7319% / +1.7319%; econ -2.4083% / -2.4083%; value +0.9891% / +0.9891%; c2r1 +0.0000% / +0.0000%; c3r2 -0.7319% / -0.7319%; c4r1 -0.0041% / -0.0041%; c4r5 -0.0741% / -0.0741%; spx -2.0198% / -2.0198%; cash +0.3283% / +0.3283%; risk -2.6220% / -2.6220%
  2026-11: book +0.1667% / +0.1555%; base +0.4072% / +0.4076%; trend +0.1132% / +0.1014%; carry +0.0494% / +0.0494%; econ +0.2090% / +0.2056%; value -0.3283% / -0.3283%; c2r1 +0.0000% / +0.0000%; c3r2 +0.3176% / +0.3176%; c4r1 -0.1277% / -0.1277%; c4r5 +0.0000% / +0.0000%; spx -0.3085% / -0.3085%; cash +0.3283% / +0.3283%; risk +0.1720% / +0.1607%
## Price store (data entry D4, gm_store-1.0.0)
store commit read: 395dfd43a682a657e233d7670acde3049ee96fa5 | manifest sha256 6523504a565f4207e83dbd2da4e7b0222678838eb9260a6a2e97386dbd936aba
months up to 2026-09 from the store only; later months: kind F (16 front futures) from the daily file's last close of the month, else the monthly bar; kind B (62) from the monthly bar x k
values to store this run (settled months the store does not hold): 0
k (kind B, where |k - 1| > 1e-06; range of store / fresh over the common months of the six-month window):
  Y_EWJ.csv k 0.98500000 at 2026-11, range 0.98500000..0.98500000
kind F daily files (match with the store up to 2026-09, needs 95% within 0.5%):
  Y_BZ_F.csv 100.0% over 197 months -> daily close used | new months 2026-12
  Y_CL_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_CT_F.csv 100.0% over 321 months -> daily close used | new months 2026-12
  Y_GC_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_HG_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_HO_F.csv n/a over 0 months -> monthly bar used | new months 2026-12
  Y_KC_F.csv 100.0% over 275 months -> daily close used | new months 2026-12
  Y_LE_F.csv 100.0% over 262 months -> daily close used | new months 2026-12
  Y_NG_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_PL_F.csv 100.0% over 285 months -> daily close used | new months 2026-12
  Y_RB_F.csv n/a over 0 months -> monthly bar used | new months 2026-12
  Y_SB_F.csv 100.0% over 273 months -> daily close used | new months 2026-12
  Y_SI_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_ZC_F.csv 100.0% over 269 months -> daily close used | new months 2026-12
  Y_ZS_F.csv 100.0% over 267 months -> daily close used | new months 2026-12
  Y_ZW_F.csv 100.0% over 269 months -> daily close used | new months 2026-12
files named (no fresh month, missing or unreadable fresh file): Y_HO_F.csv: no daily file; Y_RB_F.csv: no daily file
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
fresh download against the store, months up to 2026-09 (value where the store has none / none where the store has one / more than 0.5% away):
  Y_EWJ.csv 0 / 0 / 367
Y files not among the 78, read as fetched (0): none
sha256 of the fresh Y files (moved out of the raw folder):
sha256 of the daily D files (read as fetched):
sha256 of the rebuilt files:
next months that start on a Sunday (a missing monthly futures bar is expected there): 2027-08, 2028-10, 2029-04, 2029-07
running count of rule changes made after a result: 11
D4 invariant: every price of a settled month behind the 0 official rows of this run is in the store
gm_live-2.4.0-d4 | decision month 2026-11 | positions gate PASS | returns rows added 0, restated 0 | positions changed False
```

## Run 3: fresh files with changed old months (x1.03 for 2019-01..2026-09, one month dropped, an extra old month for LE=F)

```
D4 price store: commit read 395dfd43a682a657e233d7670acde3049ee96fa5 | manifest sha256 6523504a565f4207e83dbd2da4e7b0222678838eb9260a6a2e97386dbd936aba | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.0-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 244, returns rows 51
D4 positions gate on the rebuilt files (DECIDING, thresholds as registered):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 1.00000 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
GATE R (returns continuity, 2011-01..2026-09, each line against series.csv; corr >= 0.99 when >= 24 non-zero months, else every month within 0.0005)
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 0.99486 (needs >= 0.99) | PASS
GATE CONTINUITY: FAIL
Old beside new, per line (earning month: method before D4 = fresh downloads alone with D3 as registered / D4 = rebuilt files):
  2026-10: book -1.8073% / -1.6040%; base -2.0298% / -2.0875%; trend -2.7995% / -2.3874%; carry +1.8561% / +1.7319%; econ -2.0370% / -2.4083%; value +0.6936% / +0.9891%; c2r1 +0.0000% / +0.0000%; c3r2 -0.7319% / -0.7319%; c4r1 -0.0040% / -0.0041%; c4r5 -0.0741% / -0.0741%; spx -4.8832% / -2.0198%; cash +0.3283% / +0.3283%; risk -2.9763% / -2.6220%
  2026-11: book +0.3206% / +0.1555%; base +0.5734% / +0.4076%; trend +0.2877% / +0.1014%; carry +0.0518% / +0.0494%; econ +0.2261% / +0.2056%; value -0.3094% / -0.3283%; c2r1 +0.0000% / +0.0000%; c3r2 +0.3176% / +0.3176%; c4r1 -0.1270% / -0.1277%; c4r5 +0.0000% / +0.0000%; spx -0.3085% / -0.3085%; cash +0.3283% / +0.3283%; risk +0.3230% / +0.1607%
## Price store (data entry D4, gm_store-1.0.0)
store commit read: 395dfd43a682a657e233d7670acde3049ee96fa5 | manifest sha256 6523504a565f4207e83dbd2da4e7b0222678838eb9260a6a2e97386dbd936aba
months up to 2026-09 from the store only; later months: kind F (16 front futures) from the daily file's last close of the month, else the monthly bar; kind B (62) from the monthly bar x k
values to store this run (settled months the store does not hold): 0
k (kind B, where |k - 1| > 1e-06; range of store / fresh over the common months of the six-month window):
  Y_EWJ.csv k 0.98500000 at 2026-11, range 0.95631068..0.98500000
kind F daily files (match with the store up to 2026-09, needs 95% within 0.5%):
  Y_BZ_F.csv 100.0% over 197 months -> daily close used | new months 2026-12
  Y_CL_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_CT_F.csv 100.0% over 321 months -> daily close used | new months 2026-12
  Y_GC_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_HG_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_HO_F.csv n/a over 0 months -> monthly bar used | new months 2026-12
  Y_KC_F.csv 100.0% over 275 months -> daily close used | new months 2026-12
  Y_LE_F.csv 100.0% over 262 months -> daily close used | new months 2026-12
  Y_NG_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_PL_F.csv 100.0% over 285 months -> daily close used | new months 2026-12
  Y_RB_F.csv n/a over 0 months -> monthly bar used | new months 2026-12
  Y_SB_F.csv 100.0% over 273 months -> daily close used | new months 2026-12
  Y_SI_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_ZC_F.csv 100.0% over 269 months -> daily close used | new months 2026-12
  Y_ZS_F.csv 100.0% over 267 months -> daily close used | new months 2026-12
  Y_ZW_F.csv 100.0% over 269 months -> daily close used | new months 2026-12
files named (no fresh month, missing or unreadable fresh file): Y_HO_F.csv: no daily file; Y_RB_F.csv: no daily file
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
fresh download against the store, months up to 2026-09 (value where the store has none / none where the store has one / more than 0.5% away):
  Y_000001_SS.csv 0 / 0 / 92
  Y_AUDUSD_X.csv 0 / 0 / 93
  Y_BNO.csv 0 / 1 / 92
  Y_BRL_X.csv 0 / 0 / 93
  Y_BZ_F.csv 0 / 1 / 79
  Y_CAD_X.csv 0 / 0 / 93
  Y_CHF_X.csv 0 / 0 / 93
  Y_CL_F.csv 0 / 1 / 79
  Y_CNY_X.csv 0 / 0 / 93
  Y_CORN.csv 0 / 1 / 92
  Y_CPER.csv 0 / 1 / 92
  Y_CT_F.csv 0 / 1 / 92
  Y_EURUSD_X.csv 0 / 0 / 93
  Y_EWA.csv 0 / 1 / 92
  Y_EWC.csv 0 / 1 / 92
  Y_EWG.csv 0 / 1 / 92
  Y_EWH.csv 0 / 1 / 92
  Y_EWJ.csv 0 / 1 / 366
  Y_EWQ.csv 0 / 1 / 92
  Y_EWT.csv 0 / 1 / 92
  Y_EWU.csv 0 / 1 / 92
  Y_EWW.csv 0 / 1 / 92
  Y_EWY.csv 0 / 1 / 92
  Y_EWZ.csv 0 / 1 / 92
  Y_EZA.csv 0 / 1 / 92
  Y_EZU.csv 0 / 1 / 92
  Y_FXI.csv 0 / 1 / 92
  Y_GBPUSD_X.csv 0 / 0 / 93
  Y_GC_F.csv 0 / 1 / 79
  Y_GLD.csv 0 / 1 / 92
  Y_HG_F.csv 0 / 1 / 79
  Y_HO_F.csv 0 / 1 / 79
  Y_INDA.csv 0 / 1 / 92
  Y_INR_X.csv 0 / 0 / 93
  Y_IWM.csv 0 / 1 / 92
  Y_JPY_X.csv 0 / 0 / 93
  Y_KC_F.csv 0 / 1 / 79
  Y_KRW_X.csv 0 / 0 / 93
  Y_LE_F.csv 1 / 1 / 79
  Y_MCHI.csv 0 / 1 / 92
  Y_MXN_X.csv 0 / 0 / 93
  Y_NG_F.csv 0 / 1 / 79
  Y_NOKUSD_X.csv 0 / 0 / 93
  Y_NZDUSD_X.csv 0 / 0 / 93
  Y_PL_F.csv 0 / 1 / 79
  Y_PPLT.csv 0 / 1 / 92
  Y_QQQ.csv 0 / 1 / 92
  Y_RB_F.csv 0 / 1 / 79
  Y_SB_F.csv 0 / 1 / 79
  Y_SEKUSD_X.csv 0 / 0 / 93
  Y_SI_F.csv 0 / 1 / 79
  Y_SLV.csv 0 / 1 / 92
  Y_SPY.csv 0 / 1 / 92
  Y_UNG.csv 0 / 1 / 92
  Y_USO.csv 0 / 1 / 92
  Y_WEAT.csv 0 / 1 / 92
  Y_ZAR_X.csv 0 / 0 / 93
  Y_ZC_F.csv 0 / 1 / 79
  Y_ZS_F.csv 0 / 1 / 79
  Y_ZW_F.csv 0 / 1 / 79
  Y__AXJO.csv 0 / 0 / 92
  Y__BSESN.csv 0 / 0 / 92
  Y__BVSP.csv 0 / 1 / 92
  Y__FCHI.csv 0 / 0 / 92
  Y__FTSE.csv 0 / 0 / 93
  Y__GDAXI.csv 0 / 0 / 92
  Y__GSPC.csv 0 / 1 / 92
  Y__GSPTSE.csv 0 / 1 / 92
  Y__HSI.csv 0 / 0 / 92
  Y__IXIC.csv 0 / 1 / 92
  Y__JN0U_JO.csv 0 / 0 / 92
  Y__KS11.csv 0 / 0 / 92
  Y__MXX.csv 0 / 1 / 92
  Y__N225.csv 0 / 0 / 92
  Y__NSEI.csv 0 / 0 / 92
  Y__RUT.csv 0 / 1 / 92
  Y__STOXX50E.csv 0 / 0 / 92
  Y__TWII.csv 0 / 0 / 92
Y files not among the 78, read as fetched (0): none
sha256 of the fresh Y files (moved out of the raw folder):
sha256 of the daily D files (read as fetched):
sha256 of the rebuilt files:
next months that start on a Sunday (a missing monthly futures bar is expected there): 2027-08, 2028-10, 2029-04, 2029-07
running count of rule changes made after a result: 11
D4 invariant: every price of a settled month behind the 0 official rows of this run is in the store
gm_live-2.4.0-d4 | decision month 2026-11 | positions gate PASS | returns rows added 0, restated 0 | positions changed False
```

## Weekly estimate with the store (after run 1)

```
D4 price store: commit read 395dfd43a682a657e233d7670acde3049ee96fa5 | manifest sha256 6523504a565f4207e83dbd2da4e7b0222678838eb9260a6a2e97386dbd936aba | 78 files rebuilt from the store (months up to 2026-09 from the store only)
# Global Macro Book: weekly estimate

Run 2026-12-12 07:17 UTC by gm_live-week-1.2.0-d4. ESTIMATE, not the official monthly figure; left out: carry income, interest on cash and trading costs (card 4 R1 includes its costs).

State: ok

Monthly prices of the 78 Yahoo files from the price store (data entry D4), commit 395dfd43a682a657e233d7670acde3049ee96fa5; read only.

Month 2026-12, positions decided at the end of 2026-11, traded 2026-12-01; week 2026-12-02..2026-12-04.

| Line | Last week | Month so far | Risk covered (month) |
|---|---|---|---|
| Macro book | +0.20% | +0.81% | 89% |
| BASE book | +0.08% | +0.74% | 91% |
| Trend | +0.33% | +0.72% | 84% |
| Carry | +0.00% | +0.00% | 100% |
| Economic trend | -0.05% | +0.15% | 89% |
| Value | -0.06% | +0.89% | 100% |
| Not paid to hold (card 2 R1) | +0.00% | +0.00% | n/a |
| Steepener (card 3 R2) | +0.00% | +0.00% | 100% |
| Disinflation steepener (card 4 R5) | +0.00% | +0.00% | 100% |
| Year-end window (card 4 R1) | -0.44% | -1.55% | 100% |
| S&P 500 (price) | -1.10% | -4.22% | |
```

## Store step after run 1 (CLI)

```
gm_store-1.0.0 append: 154 rows added; 78 files, 24336 rows; manifest sha256 6523504a565f4207e83dbd2da4e7b0222678838eb9260a6a2e97386dbd936aba
gm_store-1.0.0 verify: 78 files, 24336 rows, manifest sha256 6523504a..., 154 rows added since the earlier copy, none changed or removed: OK
gm_store-1.0.0 push: store pushed: 395dfd43a682a657e233d7670acde3049ee96fa5
```

Runs 2 and 3: returns.csv and ledger.csv.gz byte-identical to run 1's; changes.json positions false, returns false; 0
values to store. Run 3's reported gate on the fresh downloads alone FAILS (history moved), the deciding gate on the
rebuilt files PASSES. Weekly: decision 2026-11 = the monthly run's; its 78 rebuilt files byte-identical to run 2's; the
store tree unchanged.


## Round 2 (after the code check's corrections; gm_live-2.4.1-d4, gm_store-1.0.1; 2026-12-12)

Same invented world (rehearsal_make_raw.py; ledgers in = gm-live-record 8f55c5f), a scratch store = the pushed seed
(manifest fbc99b7a...) with a local bare remote, plus a FAIL world (US 10-year yields DGS10 / GS10 shifted up 1 point
from 2023: an input outside the 78). The draft's Record step was run as written (text taken from gm_live.yml.d4, run id
and remote substituted) against a local copy of gm-live-record after runs 1, 2 and 4.

### Dry run (status says 'would be recorded / would be restated'; run after run 1, so 0 values left to store; the one 'DRY RUN:' print line below still says 'restated 20': it was reworded to 'that would be restated' right after this run)

```
D4 price store: commit read 5599224d02803f1ed1668764c602a328fd4cadbf | manifest sha256 039839e3bab695ee1ed7ebdda517482a83ec1d4377dcc7086b87b3eca1a933a8 | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.1-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 122, returns rows 30
GATE CONTINUITY: PASS
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
GATE CONTINUITY: PASS
values to store this run (settled months the store does not hold): 0
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
D4 invariant: every price of a settled month behind the 15 official rows of this run is in the store
DRY RUN: nothing written to the ledgers or the store; returns rows that would be added 1, restated 20; values that would be stored 0 (d4_would_store.csv; stored only if the positions gate passes: PASS)
gm_live-2.4.1-d4 | decision month 2026-11 | positions gate PASS | returns rows that would be added 1, would be restated 20 | positions changed False | DRY RUN (nothing written)
```

### Run 1 (real, scratch ledgers)

```
D4 price store: commit read 3fa9a5e6d8e4506ea71f3cac332f87778ebc1240 | manifest sha256 fbc99b7a8fea7a8ee59418cc1188ca872eb85c992e6dd13863f7f3b07eef96c1 | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.1-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 122, returns rows 30
GATE CONTINUITY: PASS
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
GATE CONTINUITY: PASS
values to store this run (settled months the store does not hold): 154
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
D4 invariant: every price of a settled month behind the 15 official rows of this run is in the store
gm_live-2.4.1-d4 | decision month 2026-11 | positions gate PASS | returns rows added 1, restated 20 | positions changed True
```

### Run 2 (same inputs again)

```
D4 price store: commit read 5599224d02803f1ed1668764c602a328fd4cadbf | manifest sha256 039839e3bab695ee1ed7ebdda517482a83ec1d4377dcc7086b87b3eca1a933a8 | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.1-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 244, returns rows 51
GATE CONTINUITY: PASS
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
GATE CONTINUITY: PASS
values to store this run (settled months the store does not hold): 0
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
D4 invariant: every price of a settled month behind the 0 official rows of this run is in the store
gm_live-2.4.1-d4 | decision month 2026-11 | positions gate PASS | returns rows added 0, restated 0 | positions changed False
```

### Run 3 (fresh files with changed old months)

```
D4 price store: commit read 5599224d02803f1ed1668764c602a328fd4cadbf | manifest sha256 039839e3bab695ee1ed7ebdda517482a83ec1d4377dcc7086b87b3eca1a933a8 | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.1-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 244, returns rows 51
GATE CONTINUITY: PASS
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
GATE CONTINUITY: FAIL
values to store this run (settled months the store does not hold): 0
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
D4 invariant: every price of a settled month behind the 0 official rows of this run is in the store
gm_live-2.4.1-d4 | decision month 2026-11 | positions gate PASS | returns rows added 0, restated 0 | positions changed False
```

### Run 4 (gate FAIL with --store: nothing recorded, nothing appended; ledger, returns and lines byte-identical to the inputs; store unchanged)

```
D4 price store: commit read 5599224d02803f1ed1668764c602a328fd4cadbf | manifest sha256 039839e3bab695ee1ed7ebdda517482a83ec1d4377dcc7086b87b3eca1a933a8 | 78 files rebuilt from the store (months up to 2026-09 from the store only)
gm_live-2.4.1-d4 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-11 | previous ledger rows 244, returns rows 51
GATE CONTINUITY: FAIL
FAIL (positions): book: 73 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0150)
FAIL (positions): trend: 4 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0033)
FAIL (positions): carry: 22 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0073)
FAIL (positions): carry: same sign in 96.32% of 897 non-zero market-months (needs 98%)
FAIL (positions): value: 73 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0082)
FAIL (positions): value: same sign in 97.14% of 489 non-zero market-months (needs 98%)
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
GATE CONTINUITY: FAIL
values to store this run (settled months the store does not hold): 0
settled months still without a value (open; stored by the first later run that has one): Y_HO_F.csv 2026-11; Y_RB_F.csv 2026-11
D4 item 11 (b): positions gate FAIL - nothing recorded, nothing appended
D4 invariant: every price of a settled month behind the 0 official rows of this run is in the store (nothing appended: the positions gate failed)
gm_live-2.4.1-d4 | decision month 2026-11 | positions gate FAIL | returns rows added 0, restated 0 | positions changed False
```

### Gate FAIL without --store, new code (byte-identical to the code of 6a34474 on the same inputs: all files equal, run minute masked)

```
gm_live-2.3.0 | book gm-2.0.4-candidate-x1 | engine gm-2.2.2-live (gm-2.2.1 + live data entries v1) | data through 2026-12-10 | decision month 2026-10 | previous ledger rows 244, returns rows 51
GATE CONTINUITY: FAIL
FAIL (positions): book: 73 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0150)
FAIL (positions): trend: 4 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0033)
FAIL (positions): carry: 22 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0073)
FAIL (positions): carry: same sign in 96.32% of 897 non-zero market-months (needs 98%)
FAIL (positions): value: 73 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0082)
FAIL (positions): value: same sign in 97.14% of 489 non-zero market-months (needs 98%)
gm_live-2.3.0 | decision month 2026-10 | positions gate FAIL | returns rows added 0, restated 6 | positions changed False
```

### Store step after run 1

```
store commit read: 3fa9a5e6d8e4506ea71f3cac332f87778ebc1240
gm_store-1.0.1 append: 154 rows added; 78 files, 24336 rows; manifest sha256 039839e3bab695ee1ed7ebdda517482a83ec1d4377dcc7086b87b3eca1a933a8
gm_store-1.0.1 verify: 78 files, 24336 rows, manifest sha256 039839e3bab695ee1ed7ebdda517482a83ec1d4377dcc7086b87b3eca1a933a8, 154 rows added since the earlier copy, none changed or removed: OK
gm_store-1.0.1 push: store pushed: 5599224d02803f1ed1668764c602a328fd4cadbf
store commit written: 5599224d02803f1ed1668764c602a328fd4cadbf
```

### Branch gm-live-record after runs 1, 2 and 4 with the draft's Record step

```
./d4/2026-12-12_r1/d4_append.csv
./d4/2026-12-12_r1/d4_report.txt
./d4/2026-12-12_r1/d4_store_push.txt
./d4/2026-12-12_r2/d4_append.csv
./d4/2026-12-12_r2/d4_report.txt
./d4/2026-12-12_r4/d4_report.txt
./latest.json
./ledger.csv.gz
./lines.json
./returns.csv
./status.md
```

(Runs 2 and 4: no store step was simulated, so no d4_store_push.txt; on the runner the Store step writes it every run.)
Run 1 changed the ledgers (site dispatch output changed=yes); runs 2 and 4 added only their D4 folder (changed=no).
Readers of gm-live-record copy named files only (gm_site.yml: ledger.csv.gz, returns.csv, lines.json; the monthly and
dry-run workflows' Previous ledger step: ledger.csv.gz, returns.csv, lines.json); week.py does not read the branch.

