# D5 rehearsal (builder, 2026-12-12; real ledgers and real store, invented later months, no network)

Script: `rehearsal_d5.py` (next to this file), run in the builder's scratch folder; nothing was pushed. Code:
gm_live-2.5.0-d4 (`record.py --d5`), gm_sources-1.0.0, gm_store-1.0.1 (item 8 behind `--d5`).

Inputs:
- ledgers = branch gm-live-record at ed25800 (returns.csv 41 rows, ledger, lines.json), read from git;
- price store = branch gm-price-store at 624f2ac (holds 2026-10 and 2026-11), copied into a local git folder;
- raw data = the frozen inputs + card input files (264d0a2) + ONE invented world with data to 2027-01-11
  (tests/gm_sources_smoke.py d5_world); the worlds of R0 and R1 are that world cut at their run's data date, so a
  finished month has the same prices in every run.

Every run is the workflow's command `python -m tools.gm_live.record OUT --raw RAW --store STORE --today DATE [--d5]`
(subprocess, the method before D4 run in full), followed by the workflow's store step (`store append`,
`store verify --prev`; no push).

## R0: today's state (data to 2026-12-11, run date 2026-12-12), --d5 on and off

| | on | off |
|---|---|---|
| exit | 0 | 0 |
| returns.csv rows | 62 | 62 |
| rows that differ on / off | none | |
| ledger.csv.gz | identical | |
| rows to store | 0 | 0 |
| health flags | gb_rate, ez_rate, c3_ffrange, falsifier x2, bands_wait, price_store | same |

D5 changes no status and no value (item 12 (a)). The 21 rows R0 adds to the real 41 restate 2026-10 / 2026-11 because
the invented daily prices differ from the real ones; they are the same with and without D5. Limit: the real downloads
of 12 December are not in the sandbox, so this is today's calendar on invented data; the real check is the dry run of
item 14 (c).

## R1: "on the 4th" (run date 2027-01-04, data to 2027-01-04; the Fed's 17 files end 2026-12-31, gold's daily futures file ends 2026-12-31), --d5 on and off

New rows with D5 (all for 2026-12; 2026-10 and 2026-11 unchanged):

| line | value | status | reason |
|---|---|---|---|
| book, base, trend, econ, risk | -0.01810, -0.01709, -0.02454, -0.01445, -0.02243 | held, not verified | daily source not complete for 2026-12 (needs data dated 2027-01-04 or later): DEXBZUS, ..., DEXUSUK, D_GC_F |
| carry | 0.00614 | held, not verified | same, the 13 Fed series of the currencies it held |
| value | 0.00210 | held, not verified | same, the 11 Fed series of the markets it held |
| c2r1, c3r2, c4r1, c4r5, spx, cash | | official | (none) |

- Without D5 the same seven rows are written with the same values, "official", reason empty; every other row and the
  ledger are identical.
- Health flag early_source, level "waiting":
  "Waiting for daily data: the Fed's daily exchange rates: 17 series (AUD, BRL, CAD, CHF, CNY, EUR, GBP, HKD, INR, JPY,
  KRW, MXN, NOK, NZD, SEK, TWD, ZAR) up to 2026-12-31; Yahoo's daily index and futures prices: 1 series (GC=F) up to
  2026-12-31. They must reach 2027-01-04, the first trading day after December 2026, before December 2026 counts as
  checked. Until then these results are recorded as held, not verified (December 2026: ...). The positions just
  published for the end of December 2026 used these data and are restated when the data are complete."
  (The run printed the lines in alphabetical order. The line order of the ledger was set after this run, and the
  test on invented data shows it.)
- Store (item 8): 77 rows to store with D5, 78 without. The one left out is Y_GC_F.csv 2026-12: it was used in the run
  and named open in status.md and d4_report.txt ("kind F months used in this run but not stored until their daily
  file reaches the next month's first trading day ...: Y_GC_F.csv 2026-12"). Store step: 77 rows added, verify
  --prev OK.
- status.md and d4_report.txt carry the D5 table: each series, its files, last date, COMPLETE / EARLY / STALE / DEAD
  for 2026-10, 2026-11, 2026-12, and its markets. They also give each line's status without and with D5 for every live
  month, and the seven D5 reasons.
- Dry run with the same inputs (`--store --d5 --dry-run`, as gm_live_d4_dry.yml): exit 0, "PASS - new months would
  be recorded (DRY RUN: nothing was recorded)", returns.csv and ledger unchanged, store folder unchanged.

## R2: R1's inputs again (after R1)

Exit 0. No new row, ledger identical to R1's, nothing to store.

## R3: a run after 11 January (run date 2027-01-12, data to 2027-01-11, every file complete; item 11 of the entry: the Fed's week of 4-8 January appears on 2027-01-11)

New rows: exactly one "-restated" row per held line, all "official" with an empty reason:

| line | R1 (held) | R3 (official) |
|---|---|---|
| book | -0.01810469 | -0.01741151 |
| base | -0.01709335 | -0.01647941 |
| trend | -0.02453625 | -0.02366602 |
| carry | 0.00613707 | 0.00613707 |
| econ | -0.01444621 | -0.01408561 |
| value | 0.00209939 | 0.00209939 |
| risk | -0.02243412 | -0.02153622 |

Five of the seven values moved. The reason is the next-day term: the 4 January prices of the currencies and of gold
were missing on the 4th, and the engine fell back to the month-end form without saying so. That is the error D5
exists to catch. Store: 1 row added (Y_GC_F.csv 2026-12, 3900.650928, daily close), verify --prev OK. No early_source
flag.

## Summary in plain words

The new check holds a month's results back while a daily source has not yet reached the next month's first trading
day. Today it changes nothing, because every source is up to date. On a run of the 4th, when the Fed's exchange rates
lag, the main book and its parts are marked "held, not verified", and the health box says what is missing and until
when. A run once the data have arrived marks them official, with the corrected numbers. Running the same inputs twice
writes nothing new. A futures price whose daily file is late is used but not saved to the price store until the file
catches up.
