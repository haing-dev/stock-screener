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
After the code check this section is superseded by section 10 (the corrected steps): never use GitHub's "Re-run jobs"
(it is a second run on the same commit and is now refused), record the run id, read the classification line before the
verdict (code check S7).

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

## 10. After the code check (corrections M1-M3, S1-S7)

Code check docs/research/weakness_check/checks/CHECK_D6_CODE.md (e650652): APPROVED WITH CORRECTIONS, M1-M3 before the
one check run. Corrections applied 2026-12-23 by an Opus builder that neither proposed, refereed nor checked D6, on main
baa02a5. Nothing was downloaded from the Bank of England, branch gm-d2-check was not opened or written, no workflow was
started, mode d6 was never run on real files, record.py was never run against gm-live-record or gm-price-store. Every
test uses invented workbooks, invented series and scratch copies. The entry text in gm/CHANGES.md is unchanged; gm/,
tools/gm_live/rates.py, tests/gm_d2_smoke.py, tools/gm_live/sources.py and mode.txt ("d6") are unchanged.

### 10.1 Per item

| Item | Applied | What changed (file, function) |
|---|---|---|
| M1 | yes | tools/gm_d2_check/d6_check.py: new `unreadable(e)` (zipfile.BadZipFile, xml.etree.ElementTree.ParseError, KeyError "There is no item named ...") exactly as the check's accepted rule; `run()` records such an exception from rates.boe_ois as a source error of the archive ("not a zip file (BadZipFile)" / "not readable as a workbook (ParseError / KeyError)") instead of re-raising it; any other exception (TypeError, other KeyError, ...) still re-raises = CODE FAULT. Found on the way and fixed with it: when the archive could not be read, status.md said the latest file was "read" although nothing was parsed; it now says "not read (not parsed: the archive was not read)". |
| M2 (a) | yes | .github/workflows/gm_d2_check.yml = tools/gm_d2_check/gm_d2_check.yml (identical): new step "Earlier runs" before Check (read-only clone of gm-d2-check into prior/, prior/d6 created); Check gets `id: check` and passes `--prior prior/d6 --run-attempt "${{ github.run_attempt }}"`; the Result step no longer runs `git init` + `push -f`: it moves the clone to res/, copies the run into res/d6/<run id>_<attempt>/ (plus commit.txt = github.sha and check_outcome.txt = steps.check.outcome), copies the files to the top level (= the latest run) and pushes HEAD:gm-d2-check WITHOUT -f. Stricter than the check's snippet (see 10.4 item 1): the branch's existence is tested with `git ls-remote --exit-code`; if it exists but cannot be cloned the step fails and nothing runs. |
| M2 (b) | yes | d6_check.py: new `prior_runs(prior_dir)` and `refusal(...)`; `run(..., prior_dir, run_attempt, in_actions, today_flag)` refuses BEFORE any download (status.md "REFUSED: ...", result.json classification "REFUSED: ...", no verdict, exit 1) when: run attempt is not 1; an earlier d6 run is classified anything but CODE FAULT (spent); two earlier runs exist (item 7 (d), not judged); the one earlier CODE FAULT run has the same commit (or an unknown one); additionally (10.4 item 3) on Actions without --run-attempt or without --prior, and when an earlier result.json cannot be read. REFUSED runs and runs whose Check step never started (check_outcome "skipped") are not runs; a folder whose Check step ran but holds no result.json counts as CODE FAULT ("status.md not written", item 5). d2_check.py (gm_d2_check-5.1.0): new `--prior`, `--run-attempt` (else GITHUB_RUN_ATTEMPT), passed in mode d6 only. |
| M2 (c) | yes | d6_check.run: the outer handler adds " (after the verdict was computed: the verdict above is on record)" when res holds "check"; the fallback status (status writer failed) now starts with "## Verdict: ..." (the verdict, or "not judged"); status_text reads res.get("old_rule") and res.get("after_2026_01", []). Ruling (check M2): a second run after a CODE FAULT prints the first run's table beside its own (new `prior_gates`, section "The first run's table beside this run's", "same table and verdict: yes / NO"); which stands when they differ is not coded (referee's addendum). |
| M3 | yes | tools/gm_live/record.py (D6_VERSION gm_live-2.6.1-d4), `run()` right after the existing --d6 check: `--d6` without `--dry-run` raises ValueError while d6.SPLICE_M is None (the check's text word for word); tools/gm_live/week.py (D6_VERSION gm_live-week-1.3.1-d4), `run()` first lines: `--d6` raises ValueError while SPLICE_M is None (week is never a dry run). Both before anything is read. The dry run (item 11 (e)) still takes M provisionally from --d6-latest. |
| S1 | yes | d6_check.run: with months read, the line is "completed: the verdict stands (no code fault)" plus "; latest file not read: <error type>" and/or "; a workbook read with 0 days (<key> <workbook>)"; with no month read the same notes follow "source failure (not a code fault): ...". |
| S2 | yes | d2_check.py mode d6: `--today` on GitHub Actions (GITHUB_ACTIONS = "true") is not used and the run is REFUSED (d6_check `today_flag`); status.md prints "Run <id> (attempt <n>)". |
| S3 | yes | gm_d2_check.yml (both copies), Reference step: `[ "$(cat ref_commit.txt)" = 264d0a2cc2f74d02264b30a52d5e8f0950db9cca ]` (bash -e: a moved pin fails the step; Check never starts; nothing is downloaded). |
| S4 | yes | tests (10.2): P20 (K3 after-2026-01 table), P21 (K12 S1 classification of a latest-file failure), P17 (K8 compares with the entry's literal four markets), P14 (R4, record run on the positions-gate FAIL world). |
| S5 | yes | tools/gm_live/d6.py (gm_d6-1.0.1): new `live_guard(latest_json, dry_run, fixed)`, called by record.run (every --d6 run) and week.run: with SPLICE_M set, a --d6-latest whose decision_month >= SPLICE_M and whose "tool" does not match `gm_live-2\.6\.\d+-d4` (D6_TOOL_RE) is refused (D6Error, before anything is read). Also in the steps (10.3): switch on on a day without a scheduled run (not the 4th, 10th or 13th, and not a Tuesday for gm_week). |
| S6 | yes | d6.py `append()`: a row whose month is not YYYY-MM or is before STORE_FROM (2026-02) is refused (D6Error; the CLI exits 2), before the file is read or written. |
| S7 | yes | this section (10.3) and a pointer at the end of section 6; tools/gm_d2_check/RUN.txt gains two lines (Re-run jobs refused; second run only by a new dispatch after a CODE FAULT). |

All seven SHOULD items applied; none changes behaviour beyond what the check describes, except the additions listed in
10.4 (each stricter, none relaxes a rule).

### 10.2 Tests

tests/gm_d6_smoke.py: 53 -> 77 checks in full (the quick form GM_D6_QUICK prints 70 lines, one of them the R SKIP line), GM D6 SMOKE PASSED in full on
2026-12-23 (30 min) and in the quick form on the rebased tree 2026-12-27; the full suite below re-runs it in full. New: K12 (21 checks), one K3 check (P20), K8 literal list (P17), R4
(P14); R2's non-dry record run and its week run now set SPLICE_M = "2026-12" in-process (subprocess `python -c "import
tools.gm_live.d6 as D; D.SPLICE_M = ...; ... R.main(...)"`), the dry run sets it to None in-process and must print M
provisional; tests restore the module constant, so they stay valid after the switch-on commit sets it.

| Item | Test (K12 unless named) | On the code before the corrections (worktree at baa02a5, new test file) |
|---|---|---|
| M1 | worksheet XML cut in half (ParseError) / no xl/workbook.xml (KeyError) -> source failure, exit 0, NOT AVAILABLE; TypeError and KeyError("old_rule") raised in rates.boe_ois -> CODE FAULT exit 1 | first two FAIL (CODE FAULT exit 1); the last two are guards and pass on both |
| M2 (c) | RT.check raising after the verdict; status writer raising: status.md keeps "## Verdict: PASS" + "after the verdict was computed" | both FAIL |
| M2 (b) | 10 refusals (attempt 2, attempt unknown, --prior missing, spent after "completed", spent after "source failure", two CODE FAULT runs, same commit, folder without result.json with the same commit, unreadable result.json, --today on Actions), each exit 1 with no download; empty prior -> run goes ahead with "(attempt 1)"; an earlier CODE FAULT with another commit (plus a REFUSED and a "skipped" folder) -> second run goes ahead, first run's table beside, "same: yes" | FAIL (run() has no prior_dir; no AFTER_VERDICT) |
| M2 (a), S3 | workflow text (step order, --prior / --run-attempt, no `git push ... -f` anywhere, HEAD:gm-d2-check, folder name, commit and outcome files, pin assertion); the "Earlier runs" and "Result" scripts run with bash -eo pipefail against a local bare repository: run 2 sees run 1 in prior/d6, both folders and the old history stay, top-level status = latest; on a repository without the branch the first run creates it | FAIL ("Earlier runs" missing) |
| S1 / P21 | latest file fails beside PASS -> exactly "completed: the verdict stands (no code fault); latest file not read: HTTPError 404"; a workbook with no 3-month column named | both FAIL |
| S2 | d2_check.main mode d6, GITHUB_ACTIONS=true, --today -> REFUSED, nothing downloaded | FAIL (unknown argument) |
| M3 | record.run and week.run with --d6, no --dry-run, SPLICE_M None -> ValueError naming SPLICE_M before anything is read; record.main -> "ERROR - nothing written", exit 2 | both FAIL |
| S5 | live_guard on 7 states; record.run refuses with SPLICE_M set and a non-D6 latest.json at 2026-12 | FAIL (no live_guard) |
| S6 | append of 2026-01 / 2015-12 / "26-03" refused, file unchanged; CLI exits 2, file unchanged | both FAIL (2026-01 accepted) |
| S4 P20, P17 | K3 after-table rows; K8 literal markets | pass on both (the code was right); planted P20 and P17 in scratch copies of this build: each caught |
| S4 P14 | R4: record.py --store --d5 --d6 (SPLICE_M in-process) on GS.real_world(fail=True): FAIL - nothing written, no d4_append.csv, no d6_append.csv, store untouched, d6_report.txt written | planted P14 (d6_append.csv written on a gate FAIL) in a scratch copy: caught (d6_append True) |

Old-code run: 16 failures in K12 (every M and S item's new test), all other checks pass.
tests/gm_d2_smoke.py (unchanged): GM D2 SMOKE PASSED (12 checks).
Full suite `python3 tests/run_tests.py` on the final tree: see 10.5.

### 10.3 The ONE check run, corrected steps (replaces section 6; after the recheck of these corrections approves)

1. Confirm main holds these corrections; `tools/gm_d2_check/mode.txt` reads "d6"; the two gm_d2_check.yml copies are
   identical (`cmp .github/workflows/gm_d2_check.yml tools/gm_d2_check/gm_d2_check.yml`).
2. `gh workflow run gm_d2_check.yml --ref main` ONCE. Record the run id (`gh run list --workflow gm_d2_check.yml -L 1`).
   NEVER use GitHub's "Re-run jobs" or "Re-run failed jobs": it is the same commit and is refused (attempt != 1).
3. When done: `git fetch origin gm-d2-check && git show origin/gm-d2-check:d6/<run id>_1/status.md` (also
   d6/<run id>_1/result.json, cand_gb_ois3m.csv, commit.txt, check_outcome.txt; the top-level files are the same run).
   The Actions log echoes the reference commit; the Reference step fails if it is not 264d0a2cc2f7...cca (then the Check
   step never started, nothing was downloaded, the branch is not written: it is not a run of item 5).
4. Read in this order: the run line (run id, attempt 1, commit, tools gm_d6_check-1.1.0 + gm_d6-1.0.1, run month); the line
   "Earlier runs of mode d6 ...: none"; then "Run classification (item 5)" BEFORE the verdict:
   - "REFUSED: ..." (red, exit 1): nothing was downloaded; this is not a run. Read the reason (it should not happen on a
     first dispatch); a REFUSED folder never counts.
   - "CODE FAULT ..." (red, exit 1): if it ends "(after the verdict was computed ...)", the verdict line above is on record.
     Fix the code, new code check, then ONE new dispatch (not a re-run) of the fixed commit; that run prints the first
     run's table beside its own ("same table and verdict: yes / NO"; if NO, report both in R2: which stands needs a
     referee's addendum). A second CODE FAULT = "not judged", consequence as FAIL (7 (d)); a third dispatch is refused.
   - "source failure (not a code fault) ..." with "## Verdict: NOT AVAILABLE": the one run is spent; consequence as FAIL
     (7 (c)); no second run (any further dispatch is refused).
   - "completed: the verdict stands (no code fault)" (possibly with "; latest file not read: ..." or "; a workbook read
     with 0 days (...)"): the verdict stands.
5. Then as the check's section 7 items 3-7: reference line (branch macro-data-pin-264d0a2, commit 264d0a2..., last month
   2026-01), the two download lines, each archive workbook with days > 0, the latest file, candidate rows / months / last
   date, no CONTRADICTION line; "available"; the table (window 121 of 121; GATE rows 121 of 121 and 49 of 49 against 0.25
   printed to 6 places; the two reported rows do not decide); "## Verdict:" agreeing with the table; old beside new; the
   candidate after 2026-01 beside the carried value; count 14.
6. PASS -> R2 paragraph, then the user is asked with these numbers (item 7 (a)); nothing is switched on before her yes.
   FAIL / NOT AVAILABLE -> R2 paragraph, the fallback stays, the user is told (7 (b), (c)).

Switch-on (section 7) after a PASS and her yes, additions: the dry run is the only --d6 run allowed before SPLICE_M is
set (a real record run or week run with --d6 refuses: M3); set SPLICE_M from gm-live-record's latest.json and push the
switch-on commit on a day WITHOUT a scheduled gm_live run (not the 4th, 10th or 13th) and not on a Tuesday (gm_week),
so that no decision is published in between (S5; if one is, every --d6 run refuses until SPLICE_M is set again). If
D6_VERSION in record.py ever moves past gm_live-2.6.x-d4, widen d6.D6_TOOL_RE in the same commit. Tests to update in the
switch-on commit: K4 "SPLICE_M is None", K9 WF_SHA / draft comparison (as section 7 said); K12 and R2 set the constant
in-process and need no change.

### 10.4 Where the check's fix text and the entry were read literally, or code goes beyond the check (for the recheck)

1. M2 (a): the check's line `git clone ... 2>/dev/null || mkdir -p prior/d6` would treat a FAILED clone of an existing
   branch as "no earlier run", so a spent run could be repeated after a transient error. Built: `git ls-remote
   --exit-code --heads` decides; exit 2 (no branch) -> empty prior; any other failure -> the step fails, Check does not
   start, the Result push (fresh repository, no -f) is rejected by the existing branch: nothing is written.
2. Folder files beyond the check's snippet: commit.txt and check_outcome.txt. Reason: item 5 counts "status.md is not
   written" as a CODE FAULT, which needs the commit for the "same commit" rule; and a run whose Check step never started
   (e.g. the S3 pin assertion failed) downloaded nothing and must not spend the run. Literal reading kept: a job
   cancelled or killed by the 15-minute timeout DURING Check, leaving no result.json, counts as CODE FAULT ("status.md
   is not written"), not as a source failure; a referee may rule otherwise.
3. Extra refusals: on GitHub Actions a run without --run-attempt or without --prior is refused (so the spent-run check
   cannot be bypassed by a changed workflow line), and an unreadable earlier result.json is refused (a person decides).
4. M2 ruling implemented as printing only (first run's table beside the second's, "same: yes / NO"); no rule picks one.
5. Entry item 9: "--d6 in record.py and week.py, needs --store and --d5". week.py still needs --store only (ruling 4
   ACCEPTABLE). M3 in week.py refuses whenever SPLICE_M is unset (the check: "week.py is never a dry run").
6. S5 guard applies to dry runs too when SPLICE_M is set (harmless: a dry run after switch-on reads a D6 latest.json).
7. Version strings: gm_d6-1.0.1, gm_d6_check-1.1.0, gm_d2_check-5.1.0 (5.1.0 is also printed by the dead modes check /
   probe: a label only), record.py D6_VERSION gm_live-2.6.1-d4, week.py D6_VERSION gm_live-week-1.3.1-d4. Without --d6
   every printed string is unchanged (byte identity, 10.5).
8. No point where the check's fix contradicts the entry was found; the M1 rule reads entry item 5's "cannot be ...
   read (HTTP error, missing file, missing sheet or column)" as covering bytes that cannot be read as a workbook, as the
   check ruled.

### 10.5 Verification

- --d6 off, record.py: R1 of the full gm_d6_smoke run (record.py --store --d5, code at bc8e8af = before the D6 build vs
  this tree, same invented world): 90 output files identical apart from the run time, raw folders identical (bc8e8af and
  the pre-correction build were already shown identical by the check, R1 and its own reproduction).
- --d6 off, week.py: scratch run (code at baa02a5 = before these corrections vs this tree, same world, week.py --store,
  run day 2026-12-15): exit 0 / 0, 2 of 2 outputs identical, raw folder 896 of 896 identical, store identical.
- gm/: `git diff baa02a5 -- gm/` empty (tracked files byte-identical).
- Live workflow copies and the dry file, sha256 before = after: gm_live.yml x3 2f63041e...8c987fd, gm_week.yml x3
  96b6e87f...48f5bd, gm_live_d4_dry.yml da02edf9...d201b2 (also K9).
- Full suite: `python3 tests/run_tests.py` on the rebased tree (4828b4e0, 2026-12-27, about 3 h 40 min on 2 shared cores): 1357 ok, 2 FAILED = tests/gm_store_smoke.py T2 and tests/gm_sources_smoke.py T9, the two known failures on the restored cache; every gm_d6_smoke check ok in full (R1 90 / 90 files identical, R4 no append list), gm_d2_smoke ok.

### 10.6 sha256 of the changed files (final tree)

| File | sha256 |
|---|---|
| tools/gm_live/d6.py | ca0d3ac8891e9957348e0ffb2689e8113717def6ea3dfa4931c27e6ee58e8a6b |
| tools/gm_d2_check/d6_check.py | 15c79e81ff2702281e6ce71f870dbd19be6632f44f831a47ed502fb05dc377d7 |
| tools/gm_d2_check/d2_check.py | c38b3e9f0334bb6fdcd037c4277bc04946066c49ee0478ac7e881cb01fbf49f5 |
| tools/gm_live/record.py | d700eeb17f2cc95b8d33eacbd37d9d24c61bf421076b3eb720ff4f577c74bf8d |
| tools/gm_live/week.py | 4ac3a988ee521257fb2ded01f35b683c82f79b17b16cdb8f94a060d617482cff |
| .github/workflows/gm_d2_check.yml | 808aebd5c09cb357db82264a0e0a143718919c7ec3090ddaeca44d8665255ea4 |
| tools/gm_d2_check/gm_d2_check.yml | 808aebd5c09cb357db82264a0e0a143718919c7ec3090ddaeca44d8665255ea4 |
| tools/gm_d2_check/RUN.txt | 89a55049185236a892e0c51637ef4ef73a12e99f804b53a69d4bb36469503346 |
| tests/gm_d6_smoke.py | 19744cc25172d78abd66f7793fc3a18a1fdaf5cf2838971ff9a191ea3aa2a1c6 |

Code commit: dbf570f2 (rebased onto ad8138df; main had moved, none of the D6 files, gm/ or the live workflows changed meanwhile; only tests/run_tests.py by others).

### 10.7 In plain words

The three things the checker said must be fixed before the one comparison are fixed and tested. A damaged file from the
Bank now counts as "could not be read" (no second try). Every run's result is now kept on its branch, a GitHub re-run is
refused, and a repeat is only allowed after a real code fault with changed code; if a fault happens after the verdict,
the verdict stays on record. The real monthly and weekly runs refuse to use D6 until the switch-on sets its start month,
so a start month worked out only for the rehearsal can never reach the record. Without the new switch, the monthly and
weekly runs give exactly the same files as before. No Bank of England number was looked at and nothing was run.
