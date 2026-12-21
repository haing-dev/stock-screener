# Seal gap: Korea bond futures, RUB and EM-yield codes not flagged held back (facts, 2026-12-21)

Found by the independent check of the B3 stage-1 job (`docs/research/b3/CHECK_B3_DATACHECK_V1.md`, item S5); facts
collected by the builder from the repo only. Nothing was changed: no held-back list, lock or reader. A change needs a
registered entry, a referee and the user's yes (it changes a lock's config hash). The stage-1 job v2 reports these
codes as `seal_warning` lines (names and words only).

Korea government bonds are one of the 45 set-aside markets (registered rows `GVSK3YR Index`, `GVSK10YR Index` in
`tools/bbgq/untouched_markets.csv`, lines 71, 72 and 358). The Korea bond FUTURES below are a different instrument of the
same market and are not on either held-back list.

## 1. Which codes, in which lock, flagged or not

| code | source, where | in the lock? | held-back flag |
|---|---|---|---|
| `KE1 Comdty` (Korea 3y 1st, label `Korea 3y 1st ?`) | Bloomberg file 3 sheet `RatesFutExtra`; re-pulled in R10 (visit 13 Nov) | Bloomberg lock v2 (built by job `bbg_visit_merge_v1`): status ok, source R10 | no: not in `tools/bbgq/untouched_markets.csv` |
| `KAA1 Comdty` (Korea 10y 1st, label `Korea 10y 1st ?`) | Bloomberg file 3 `RatesFutExtra`; re-pulled in R8 | Bloomberg lock v2: status ok, source R8 | no |
| `HP:KTBc1` CLOSE, monthly (L8-138, "Korea 3y bond (guess)") | LSEG L8 | LSEG lock v5 (`LOCK_LSEG_v5.json`: first design 1999-09-30, last design 2010-12-31, design count 136, later count 190) | no: `tools/lseg/lseg_untouched.csv` has no pattern for it |
| `HP:10TBc1` CLOSE, monthly (L10-135, "Korea 10y bond (guess 2)") | LSEG L10 | LSEG lock v5 (first design 2008-02-29, last design 2010-12-31, design count 16, later count 190) | no |
| `HP:LKTBc1` (L8-139, "Korea 10y bond (guess)") | LSEG L8 | not stored: status empty ("Cannot retrieve ViewList") | no pattern |
| RUB codes (`RUB=`, `RUB1M=`, `RUB3M=`) | not pulled on LSEG | - | `lseg_untouched.csv` has no RUB pattern (its currency pattern lists TRY PLN HUF CZK ILS SGD THB HKD CNH CNY INR IDR PHP TWD MYR CLP COP PEN) |
| EM 10-year yield RICs (`<CC>10YT=RR`, e.g. `KR10YT=RR`) | not pulled on LSEG | - | no pattern |

`docs/research/bbg/LOCK_v2.json` (metadata in the repo) does not list per-ticker rows, so KE1 / KAA1 do not appear in it;
their catalog rows are in the PC lock and in the job reports below.

## 2. Past job outputs in the repo that show anything derived from these codes

| file, line | what was printed | kind |
|---|---|---|
| `tools/bbgq/results/lseg_pull_2026-11-12_read_v1c.txt` 142 | `10TBc1`: "numbers 207, dated rows 207: 2008-02-29 to 2026-11-30 (typical gap 31 days, calendar month-end 100%)" | counts and dates |
| same file, 1285 | `KTBc1`: "numbers 327, dated rows 327: 1999-09-30 to 2026-11-30 (...)" | counts and dates |
| same file, 1286 | `LKTBc1`: "cell text: Cannot retrieve ViewList" | error text |
| `tools/bbgq/results/lseg_check_v1.txt`, `_v2.txt`, `_v3.txt`, line 157 each | `GAP M HP:10TBc1|CLOSE | runs over 2 months: 4 | longest 8 months after 2008-09-30 | design range 2008-02-29 .. 2010-12-31` | dates and counts: computed from the observation DATES of the design table (`tools/lseg/jobs/lseg_check_v3.py` lines 148-160: months between consecutive observation keys), not from values. The check calls it a stale-run count; it is a gap count of missing months |
| `tools/bbgq/results/lseg_build_v1..v5.txt` (FAILED line) | `LKTBc1|CLOSE | empty` | status |
| `docs/research/batches/META_lseg_v5_2026-11-27.csv` lines 3319, 3617 | `M,HP:10TBc1|CLOSE,2008-02-29,2010-12-31,16`; `M,HP:KTBc1|CLOSE,1999-09-30,2010-12-31,136` | dates and counts |
| `docs/research/lseg/LOCK_LSEG_v1..v5.json` | per series first design, last design, design count, later count | dates and counts |
| `tools/bbgq/results/bbg_inventory_v2.txt` 1394-1395 | KE1 / KAA1: 683 rows, 1969-12-31..2026-10-30, `PX_LAST=40` | counts and dates |
| `tools/bbgq/results/bbg_check_v1.txt` 276, 2377-2378 | flags `[SHORT]`; rows `ok | 2004-04-30 | 2010-12-31 | 81 | 0` (first pull) | status, dates, counts |
| `tools/bbgq/results/bbg_check_v2.txt` 276, 2400-2401 | flags `[COPY]`; rows `copy | - | - | 0 | 0 | first` | status |
| `tools/bbgq/results/bbg_visit_check_v1.txt` 53, 138 | KE1 `ok | 1999-09..2026-10 n=326`; KAA1 `ok | 2008-02..2026-10 n=225` | status, dates, counts |
| `tools/bbgq/results/bbg_visit_merge_v1.txt` 2656-2657 | KE1 `ok | 1999-09-30 | 2010-12-31 | 136 | 0 | R10`; KAA1 `ok | 2008-02-29 | 2010-12-31 | 35 | 0 | R8` | status, dates, counts |
| `tools/bbgq/results/bbg_visit_merge_v1.txt` 525 | KE1 `[JUMP(1)]`; KAA1 `[SHORT,STALE(2),NONPOS(12)]` | COUNTS DERIVED FROM VALUES (design years only, 1999-2010 / 2008-2010), produced by the `bbg_check_v2` code: JUMP(n) = number of monthly changes with a robust z above 10; STALE(n) = number of runs of 6 or more months with an unchanged value; NONPOS(n) = number of non-positive values (`tools/bbgq/jobs/bbg_check_v2.py` lines 111-134). No value itself was printed |

No other job output in `tools/bbgq/results/` names these codes (searched for `KE1 Comdty`, `KAA1 Comdty`, `KTBc1`,
`10TBc1`). No engine run used them: none of the engine's markets maps to them (`gm/bloomberg.py`, `gm/panel.py`).

## 3. The exact lines a registered change would add (not applied)

`tools/bbgq/untouched_markets.csv` (columns `file,sheet,ticker,label,reason`):

```
3,RatesFutExtra,KE1 Comdty,Korea 3y 1st ?,emerging-market government bond yield not traded by the book (Korea): bond futures
3,RatesFutExtra,KAA1 Comdty,Korea 10y 1st ?,emerging-market government bond yield not traded by the book (Korea): bond futures
```

`tools/lseg/lseg_untouched.csv` (columns `pattern,reason`; patterns match the upper-case code without `< >` and spaces):

```
^(KTB|10TB|LKTB)C\d+$,emerging-market government bond not traded by the book (Korea): bond futures
^RUB[0-9A-Z]*=$,emerging-market currency not traded by the book (RUB): spot / forward / NDF / implied vol
^(KR|CN|IN|ID|TH|MY|TW|PH|BR|MX|CO|CL|PE|ZA|PL|HU|CZ|TR|RU)\d+YT=RR$,emerging-market government bond yield not traded by the book
```

Effects of such a change (for the referee): both files are hashed into their lock (`config` in the manifests), so the
Bloomberg lock id and the LSEG lock id change and both builds must be re-run; the `reason` text of the Bloomberg rows
must keep the form `... (Korea)` so that the stage-1 job maps them to the Korea market (its `classify_bbg` reads the
parenthesis; sheet `RatesFutExtra` would get kind `other`, i.e. info); the stage-1 job's registered lock ids
(`REG_BBG_LOCK`, `REG_LSEG_LOCK`) would then need a new job version.
