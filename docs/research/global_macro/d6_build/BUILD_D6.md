# D6 build note (entry item 11 (a))

Data entry D6, "UK 3-month rate from the Bank of England's 3-month OIS (SONIA swap) rate, fifth attempt for D2"
(gm/CHANGES.md, registered 2026-12-22 in 6cd2b93; referee docs/research/weakness_check/checks/REFEREE_D6_UK_OIS_RATE.md).
Builder: an Opus agent that neither proposed nor refereed D6. Built 2026-12-22 on main bc8e8af; build commit adaa1a8
(rebased onto e7ec3e5; first line carries "[skip actions]").

Nothing is switched on. No value of the candidate was read: the sandbox cannot reach the Bank of England, branch
gm-d2-check was not read, the check workflow was not started, d2_check was not run in mode d6 against real files. Every
test uses INVENTED workbooks, reference series and later months. gm/ is untouched (the D6 code swaps module attributes
in-process and restores them). tools/gm_live/rates.py and tests/gm_d2_smoke.py are unchanged (sha256 bbe75ea8...,
40954e67..., as recorded under the third attempt).

## 1. Files

| File | Version | sha256 | What |
|---|---|---|---|
| tools/gm_live/d6.py (new) | gm_d6-1.0.0 | 1aa97676...54cf25 | parser reuse with dates, fetch, M, store, guard, splice, per-month fallback, D5 series (g), flag, report, CLI |
| tools/gm_d2_check/d6_check.py (new) | gm_d6_check-1.0.0 | c5f95e13...6ce131 | the check of item 4, the one run of item 5, status of item 6, code-fault rule |
| tools/gm_d2_check/d2_check.py | gm_d2_check-5.0.0 | f6154fec...58ae2 | mode "d6" (mode.txt or --mode); modes "check" and "probe" unchanged |
| tools/gm_d2_check/mode.txt | | 3b4c5e22...d410 | "d6" (for the one run) |
| tools/gm_d2_check/RUN.txt | | 5f04b351...fa9 | text: started by hand only; run 5 line |
| .github/workflows/gm_d2_check.yml = tools/gm_d2_check/gm_d2_check.yml | | c14d4b1b...c9d1 | reference from macro-data-pin-264d0a2, commit printed; push trigger removed |
| tools/gm_live/record.py | D6_VERSION gm_live-2.6.0-d4 (only with --d6) | fbabce1c...6f96d75 | --d6, --d6-latest; engine_lines_d6; D5 (g); d6_report / d6_append / d6_would_store; gb_rate |
| tools/gm_live/week.py | D6_VERSION gm_live-week-1.3.0-d4 (only with --d6) | 811d3c5f...186126 | --d6, --d6-latest (read only) |
| tools/gm_live/sources.py | gm_sources-1.0.2 (string unchanged, see 4.11) | df36be9f...d419 | a series with first_t is "out of scope" before it; group text "boe" |
| tools/gm_live/workflows/gm_live.yml.d6 (new) | | 9c0a150b...bffb1b | draft for switch-on (item 11 (f)) |
| tools/gm_live/workflows/gm_week.yml.d6 (new) | | e004c0d6...bc44 | draft for switch-on |
| tools/gm_live/workflows/gm_live_d4_dry.yml.d6 (new) | | 2f650f95...abf4 | draft for the dry run (item 11 (e)) |
| tests/gm_d6_smoke.py (new) | | see section 8 | K1-K11, R1-R3 |
| tests/run_tests.py | | see section 8 | runs gm_d6_smoke after gm_sources_smoke |

Unchanged and byte-identical before and after (sha256): .github/workflows/gm_live.yml = tools/gm_live/gm_live.yml.draft =
tools/gm_live/workflows/gm_live.yml.d4 = 2f63041e...8c987fd; .github/workflows/gm_week.yml = tools/gm_live/gm_week.yml.draft
= tools/gm_live/workflows/gm_week.yml.d4 = 96b6e87f...48f5bd; .github/workflows/gm_live_d4_dry.yml = da02edf9...d201b2
(test K9 holds these values).

## 2. Entry items -> code -> tests

| Item | Code | Test |
|---|---|---|
| 1 candidate = third attempt's (c) | the candidate's months come from rates.boe_ois unchanged (d6_check.run); d6.parse_days repeats rates.parse_ois_zip's name / sheet rules and calls rates.read_xlsx and rates.ois_sheet_values only to keep the dates; d6.read_fetch requires its months = rates.boe_ois's on the same bytes (a difference = code fault / live ERROR) | K2 (three layouts), K3 |
| 2 reference from the pin branch | gm_d2_check.yml clones macro-data-pin-264d0a2, writes its commit, passes --ref-branch / --ref-commit | K9 |
| 3 available | d6_check.available = rates.check's rule (AFTER, FRESH_MONTHS) | K1 |
| 4 check | d6_check.check_d6: 121 months required, gates 2016-01..2026-01 and 2022-01..2026-01 (<= 0.25 unrounded), 2016-2019 and 2020-2021 reported; nothing averaged or adjusted | K1 (pass, whole-window fail, 2022+ fail, 120 of 121, not available x2, exact 0.25, month-end vs average) |
| 5 one run, code fault | d6_check.run: downloads once; HTTP / no answer / not a zip / no month = "source failure (not a code fault)"; an exception in repo code, a workbook with days > 0 none of whose months is in the candidate, or the day-level reading not equal to rates.boe_ois = "CODE FAULT" (exit 1, status.md still written) | K3 |
| 6 printed | status.md / result.json: run id, commit, tool versions, reference branch, commit and last month, each workbook (name, sheet, row, column, days, first and last date), latest file read or its error, candidate rows / first / last month / last date, available, every period (n of expected, first, last, mean abs, largest abs and month, mean signed), verdict, OLD BESIDE NEW, candidate after 2026-01 beside the carried value, count 14, source named (S3) | K3 |
| 7 outcomes | printed in status.md; nothing in code acts on a PASS (SPLICE_M stays unset) | K4 |
| 9 (a) splice | d6.spliced_gb: rate3m("GB") months >= M with a D6 value; others the engine's own; no adjustment; own constants (STORE_FILE, M) | K7, R3 |
| 9 (b) M | d6.m_rule / resolve_m; SPLICE_M constant (None now) set by the switch-on commit; before that provisional from --d6-latest | K4, R2 |
| 9 (c) store | d6.load_store / plan_store / append / verify / guard; settled(); rates/boe_ois3m_GB.csv on gm-price-store (see 4.1); d6_append.csv only when the positions gate passes; draft workflow appends and verifies it before the store push | K5, K9, R2 |
| 9 (d) fetch | `python -m tools.gm_live.d6 fetch RAW` (continue-on-error step) in the three .d6 drafts only | K9 |
| 9 (e) fallback per month | d6.uk_gaps + uk_fallback_months (trailing run masks from its first month on, exactly rates.uk_fallback) | K6 (trailing = rates.uk_fallback exactly; interior gap; uk_gaps vs uk_stop_month) |
| 9 (f) D5 (g) | d6.d5_series (markets fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse; first_t = M + 1; not dead); record.d5_evaluate(d6=); sources.evaluate "out of scope" before first_t | K8, R2 (D5 table) |
| 9 (g) affected | reached only through gm.panel.rate3m("GB") in-process; listed in the report | R3 (fx_gbp, eq_gb_ftse, bd_gb_10y, st_gb_5y move; earlier months and US identical) |
| 9 (h) gb_rate | d6.gb_flag replaces the gb_rate flag with --d6 | K10, R2 |
| 10 not changed | without --d6 nothing changes | R1 (byte-identical to the code before the build), K9, gm_d2_smoke unchanged |
| 11 (a) tests | tests/gm_d6_smoke.py in run_tests | section 3 |

## 3. Tests

tests/gm_d6_smoke.py: 53 checks in full (K1-K11: 47 cheap checks in seconds; R1-R3: 6 checks on record runs, about
15-30 minutes). R1: record.py --store --d5 with the code before the build (git worktree at bc8e8af) and with this build on
the same invented world: 90 output files identical apart from the run time, and the rebuilt raw folders identical.
tests/gm_d2_smoke.py (unchanged, sha256 40954e67...): GM D2 SMOKE PASSED (12 checks).
FULL SUITE `python3 tests/run_tests.py` on this tree (2026-12-22, 110 min, two other agents' suites running on the same
2 cores): 1,331 ok, 2 FAIL = gm_store_smoke T2 and gm_sources_smoke T9, the two known failures on the restored cache;
gm_sources_smoke T6 passed (cache present); gm_d6_smoke 53 of 53 ok; gm_record_smoke, gm_store_smoke (other checks),
gm_sources_smoke (other checks), gm_d2_smoke all ok.
Known failures before this build, not touched: gm_store_smoke T2 and gm_sources_smoke T9 fail on the restored cache
(macro-data 264d0a2 is not the frozen store); gm_sources_smoke T6 needs the cache.

## 4. Where the entry was unclear, and what was done

1. Store location (9 (c)): D4's store code (store.load / verify / apply_append) checks only top-level "Y_" files against
   its manifest, so it accepts rates/boe_ois3m_GB.csv in a sub-folder, and `store push` (git add -A) commits it with the
   78 files: the file goes on branch gm-price-store (test K5 on a real D4 seed). D4's `verify --prev` does not look at
   it, so the draft runs `python -m tools.gm_live.d6 verify store --prev store_prev` as well.
2. Store columns: exactly the four of the entry (month, obs_date, value, workbook); no "added" column as D4 has.
3. M (9 (b)) "at the commit that switches D6 on": a constant SPLICE_M in tools/gm_live/d6.py, None in this build; the
   switch-on commit sets it to `python -m tools.gm_live.d6 m-rule latest.json` on gm-live-record's latest.json at that
   time; later runs never move it. The dry run of 11 (e) comes BEFORE that commit, so while SPLICE_M is unset a --d6 run
   computes M provisionally by the rule from --d6-latest (the drafts copy gm-live-record's latest.json); without either it
   refuses to run.
4. week.py "--d6 needs --store and --d5": week.py has no --d5 (D5 does not cover the weekly estimate), so week.py --d6
   needs --store only. After switch-on it uses SPLICE_M (the week draft passes no --d6-latest).
5. Code fault (item 5): "a workbook read with days > 0 that yields no month" is read as: none of the months of that
   workbook's dates is in the candidate. Also treated as a code fault: the day-level reading differing from
   rates.boe_ois. A download error, a non-zip answer (BadZipFile) and a missing sheet / column are source failures. Any
   other exception, also one raised by rates.read_xlsx on a malformed workbook inside a valid zip, is a code fault (the
   narrow reading; a fix there would touch the third attempt's parser, which the entry forbids changing, so the code
   checker should rule on it before the run).
6. Item 9 (d) and the three identical copies: the brief keeps the six live copies byte-identical, so the fetch step and
   --d6 are in new draft files tools/gm_live/workflows/gm_live.yml.d6 and gm_week.yml.d6 (each = the live file plus lines
   ending "# D6", the run flag and two copy lists; K9 checks that). At switch-on they replace all three copies of each.
7. gm_live_d4_dry.yml: not changed now. Changing it now would let a hand-started dry run download and print the
   candidate before the check run; the draft tools/gm_live/workflows/gm_live_d4_dry.yml.d6 replaces it for 11 (e). It
   pushes only gm-live-dry (K9).
8. SETTLED: a month in the month-end archive is settled whatever the daily file says (as written). A daily-only month
   needs a date in the month and one on or after f(m + 1) from the ^GSPC calendar (sources.first_day).
9. Guard: with no stored month present in the fetch (first run after switch-on) nothing can be compared and the fetch
   counts as readable when it read any month. "More than half": 5 of 10 differing is readable, 6 of 10 unreadable (K5).
10. D5 (g) dates "in the store or the fetch": the store's observation dates plus every date of a READABLE fetch (archive
    month-end dates and the daily workbook); an unreadable fetch contributes none.
11. Version strings: sources.py keeps "gm_sources-1.0.2" and record.py / week.py keep their VERSION / D4 / D5 strings,
    because those strings are printed in outputs that must stay byte-identical without --d6 (R1). New strings are used
    only with --d6 (gm_live-2.6.0-d4, gm_live-week-1.3.0-d4; both end in -d4 as D4 item 8 reads).
12. Per-month fallback "other months as usual": positions at the gap months are zero for the three markets; months
    before the first gap are identical; later months follow the engine's own rules and can differ (the book's risk
    scaler sees the changed returns). For a trailing gap the code is exactly rates.uk_fallback (K6: identical positions
    and returns). Gaps are looked for from 2026-10 to the end of the rate's months.
13. Archive missing in a live run: rates.boe_ois reads the archive first, so without it the latest file alone gives no
    month (as the third attempt); the run then uses stored months only (then the carried value, then the fallback).
14. A live --d6 run stops with ERROR (nothing recorded) if the day-level reading differs from rates.boe_ois: a code fault
    is never used silently.
15. gm_d2_check.yml: the push trigger was removed (item 5 says the run is started by hand; the brief's "[skip actions]"
    rule protected only against pushes) and mode.txt is set to "d6" now. Not asked by the entry in so many words.
16. The status's count line prints 14 (D6's registration count, entry item 13); the seal entry registered after D6 did not
    change it (its item 11).

## 5. Not tested in the sandbox

The real Bank of England zips (names, sheets, rows, columns, dates), the real reference file of the pin branch (only its
header was seen), GitHub Actions (the check workflow, the drafts, the fetch step, the store push with the rates file to the
real branch). The weekly --d6 path is tested once (R2, invented world).

## 6. The ONE check run (lead, after the independent code check approves; entry items 5, 11 (c))

1. Confirm main holds this build (plus any corrections of the code check) and tools/gm_d2_check/mode.txt reads "d6".
2. `gh workflow run gm_d2_check.yml --ref main` (workflow_dispatch; no push starts it any more).
3. `gh run list --workflow gm_d2_check.yml -L 1` until done; then
   `git fetch origin gm-d2-check && git show origin/gm-d2-check:status.md` (also result.json, cand_gb_ois3m.csv).
status.md shows: "## Verdict: PASS | FAIL (...) | NOT AVAILABLE (...)", "Run classification (item 5): completed ... |
source failure (not a code fault) ... | CODE FAULT ...", the inputs (reference branch / commit / last month 2026-01; each
workbook with sheet, maturity row, column, days, first and last date; the latest file read or its error; candidate rows,
first and last month, last observation date), the table of the window, the two GATE rows and the two reported rows,
OLD BESIDE NEW, the candidate after 2026-01 beside the carried 2026-01 value (to 2027-01, then "none (fallback)"), the
count 14. The run exits 1 only on a CODE FAULT (then item 5: fix, code check, one second run). The RESULT paragraph R2
copies this; the classification decides whether a second run is allowed.

## 7. After a PASS and the user's yes (not now)

Dry run (11 (e)): copy tools/gm_live/workflows/gm_live_d4_dry.yml.d6 over .github/workflows/gm_live_d4_dry.yml, commit
with "[skip actions]", `gh workflow run gm_live_d4_dry.yml --ref main`, read `origin/gm-live-dry:status.md`: the D6
section (M provisional, settled months, months that would be stored), the D5 table with boe_ois3m, and no row that would
be restated. Switch-on (11 (f)): in ONE commit with "[skip actions]": set SPLICE_M in tools/gm_live/d6.py to the M that
`python -m tools.gm_live.d6 m-rule latest.json` prints for gm-live-record's latest.json; copy gm_live.yml.d6 over the
three gm_live copies and gm_week.yml.d6 over the three gm_week copies; update tests/gm_d6_smoke.py (WF_SHA and K4's
"SPLICE_M is None", K9's draft comparison) to the new state; count 15 and gm_site/web/record.html; full suite ALL TESTS
PASSED on that tree. A push touching tools/gm_live/** or gm_live.yml without "[skip actions]" starts a real monthly run.

## 8. sha256 of the test files at the build commit

| File | sha256 |
|---|---|
| tests/gm_d6_smoke.py | b37dce9355bf875b85427e532166f041263fb0f10751f789b4ff66008bea8997 |
| tests/run_tests.py | 35ffeadd3c0c5b39f301e4cdf5864ea2ab173527032b439ca1d57a4ed6dd4afd |

## 9. In plain words

The tools for the one comparison are ready: they read the Bank of England's 3-month swap rate exactly as the third
attempt did and compare it with the old UK rate over 2016-2026 and over 2022-2026 alone, each needing an average gap of at
most a quarter point. The comparison has not been run and no Bank of England number has been looked at. The tools for
using the rate later (saving each settled month for good, starting only after the last published decision, falling back
month by month if a month is missing, and treating late data as D5 does) are built and tested on made-up files, but
nothing is switched on; without the new switch the monthly record gives exactly the same output as before.
