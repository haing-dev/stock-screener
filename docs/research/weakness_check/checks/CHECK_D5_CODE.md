# Independent code check of data entry D5 (item 14 (b))

Checker: an Opus agent that neither proposed, refereed nor built D5. Date 2026-12-12.
Object: commit 5977709 on main (base 004a471): tools/gm_live/sources.py (gm_sources-1.0.0, new), tools/gm_live/record.py
(`--d5`, tool gm_live-2.5.0-d4), tools/gm_live/store.py (item 8 behind `--d5`), tests/gm_sources_smoke.py (T1-T15, in
tests/run_tests.py), .github/workflows/gm_live_d4_dry.yml (`--d5` added), the rehearsal REHEARSAL_D5_2026-12-12.md and
rehearsal_d5.py. The law is the first entry of gm/CHANGES.md (items 1-14); the tests are section 5 of the referee's
review REFEREE_D5_DAILY_SOURCES.md.

All work ran in a private scratch folder, on my own clone and worktrees (004a471 and 5977709), with the frozen inputs,
the card input files of 264d0a2, and local copies of branch gm-live-record (ed25800) and gm-price-store (624f2ac) read
from git. Nothing was pushed to a data branch, no workflow was started, no schedule was touched. No code was changed:
the mutations ran in a throw-away worktree and were reverted after each test (`git status` clean afterwards). Scripts,
logs and outputs are in `check_d5_code/` next to this file.

## Verdict: APPROVED WITH CORRECTIONS

There is one MUST: a count line that every report prints. There are four SHOULD items and eight NOTES. The rule is
built as registered:

- With D5 off, every output is byte-identical to the code before D5 (004a471). This holds in a passing world and a
  failing one, in all three modes.
- With D5 on, only statuses, reasons, the tool string, the D5 report sections and the health flags change. In five
  worlds no value, ledger row, position or lines.json / latest.json number moved.
- The tests caught 10 of the 12 defects I planted that change behaviour. They missed "a missing file counts as
  complete" (S2) and "the store invariant skips every futures month" (M13). One more planted change made no
  difference to behaviour, so no test could catch it.

## MUST (blocks switch-on)

**M1. Under D5 the running count still prints 11, but the entry says 12.** tools/gm_live/store.py:54
`RUNNING_COUNT = 11` is printed by store.py:844 into every d4_report.txt and status.md ("running count of rule changes
made after a result: 11"). That includes runs with `--d5`: my runs n_pass_d5 (status.md line 215), n_early_d5 and
n_fail_d5 all print 11.

- Entry item 13: "Running count of rule changes after a result (7.14 item 6 (d)): 12".
- TESTING_PROTOCOL 7.14 item 6 (d): "every report prints the running count".
- Effect: from switch-on, every run's report would print the wrong count. No test checks this line (grep of tests/:
  none).
- Expected: 12 in every report written with `--d5`. D5 off must stay byte-identical to 004a471 (check A), so the
  D4-only path keeps today's text. Whether the D4-only path should also say 12 after registration is the lead's call.
- Reproduce: run record.py with `--store S --d5` on any world, then `grep "running count" OUT/status.md`.

## SHOULD

**S1. The early_source flag names lines as "held" that the run kept "official"** (entry item 7: "names ... the lines
and months held"). sources.py:307-331 builds the list of held lines and months from the D5 reason map (`d5map`).
record.py:1181 passes `d5["map"]`, not the final statuses. Under amendment A1 (item 6 (d)), an official row whose value
has not moved stays official, but it is still in the map.

- Reproduction (check_d5_code/inproc.py, output inproc_output.txt): earlier rows official, same values, the run then
  finds the 17 Fed files early.
  - Map pairs for 2026-11: 7. Final status "held": 0.
  - The flag still says "Until then these results are recorded as held, not verified (November 2026: Macro book, BASE
    book, Trend, Carry, Economic trend, Value, risk)".
- The same wording appears when the positions gate FAILS and nothing is recorded (run n_fail_d5: early_source flag
  present, 0 rows written).
- Effect: the health box on the site would contradict the table beside it.
- Expected: list only the (month, line) pairs whose row this run records as "held, not verified" because of D5. Use
  the statuses of `comp` / `rr`, as d5_report already does. When the gate failed, say nothing was recorded.
- Statuses and values are not affected.

**S2. No test catches "a missing or empty file counts as complete"** (entry item 3: a series without an observation
on or after f(t+1) is EARLY; item 4: only the 16 EIA files are dead).

- The code is right. check_d5_code/corrupt_output.txt shows a header-only DEXUSEU.csv, DGS10.csv, D_GC_F.csv and each
  central-bank file read as "early", and STALE.
- Mutation M09 (in `state_for`, `last is None` -> complete) passed all 15 tests that ran.
- Expected: add a test that removes or empties one series file in the T1 world (for example DEXUSEU.csv, or one
  Yahoo daily file). It should hold the lines that held its markets, give flag level "on", and leave the S&P 500 and
  cash official.

**S3. The store can hold month t+1 while month t waits. This is allowed by item 8 as written, but the coordinator's
expected property ("never") does not hold.**

- Reproduction (check_d5_code/hole.py, hole_output.txt): an invented store world on 2027-01-06. D_LE_F.csv ends on
  2026-11-30, before f(2026-12) = 2026-12-01. November comes from the daily close and waits. December has no daily
  close, so it comes from the monthly bar, is settled, and is appended.
- Store after the append: `['2026-10', '2026-12']`.
- No value is lost or changed:
  - the waiting month is used in the run and named open;
  - D5 holds every line that held cattle in November and December, because the file is EARLY for both;
  - the next run with a complete file appends 2026-11 from the daily close (T12 (b) shows that step);
  - after_append writes files in month order and the append-only check passes.
- Expected: no code change is needed for correctness. The lead or referee should either record in the entry's results
  that a gap inside the store is allowed while a month waits, or register that a waiting month also holds back the
  later months of the same file. That second option changes D4 item 5 again, so it needs its own amendment.

**S4. No test guards the item 8 skip set of the invariant.** record.py:1131-1133 passes
`skip={(n, m) for n, ms in d5["waiting"].items() for m in ms}` to store.invariant.

- Mutation M13 widened the skip to every kind F file and every month from 2026-10 to 2027-12. All 15 tests that ran
  still passed.
- Today the skip set is right (N2). The risk is that a later edit widens it without anyone noticing. A wider skip
  would let an official row rest on an unstored price, against D4 item 5, which item 8 keeps in force.
- Expected: add a test that runs `--store --d5` with a kind F month that is settled, not waiting (complete daily
  file), and missing from the plan (drop its row, as gm_store_smoke T7 does without D5). The invariant must still
  fire, and the run must end ERROR with nothing recorded.

## NOTE

- **N1. Unreadable files.** The D5 readers raise exactly where the engine's own readers raise: an empty or binary-junk
  Fed / Treasury / Yahoo csv, and any broken EIA xls. They use the same functions (gm.daily._daily_csv,
  pd.read_excel with the same arguments), and the engine reads those files first, so D5 adds no new ERROR path.
  Header-only files, unparseable dates and non-numeric values read as "early" and STALE, with no crash
  (corrupt_output.txt). check_scope raises when a gm/ table changes size. That stops the run as ERROR, so nothing is
  recorded, including the S&P 500 and cash. This is acceptable, because the tables change only with a registered
  engine version.
- **N2. Futures without a daily file.** CL=F, HO=F, NG=F and RB=F have no D_ file (the d4 report says "no daily
  file"), so their months always come from the monthly bar and item 8 never touches them. The only kind F daily files
  are the 12 of gm.daily CM_DAILY, and all 12 are D5 series. So the item 8 skip set and the D5 holds are read from the
  same files and the same f(t+1), and the invariant's skip cannot cover a price behind an official row. I checked this
  by reading the code and in every run. Mutation M13 shows that no test guards the skip set itself (S4).
- **N3. More known effects than item 11 lists.** The rule has no tolerance, so a local holiday on f(t+1) holds lines
  on the run of the 4th, and the run of the 10th usually clears them. Examples: China's National Day week (Shanghai
  closed 1-7 October, so September waits for lines holding eq_cn) and Japan's 3-5 May holidays. Item 11 names only
  the Fed. This is intended by item 3 ("a local holiday ... resolves when the source has passed it"). It is worth one
  line in the user's plain-words summary.
- **N4. A stale central-bank source holds every engine line for two months.** World w_pass (tests/gm_store_smoke.py
  real_world) carries Australia's F2 file only to 2026-10-28. With D5, October holds book, base, trend, carry, econ
  and risk; November holds Value too, through clause (b). This is correct by item 6 (a)/(b). The real files reach
  December (the ledger at ed25800 has no Australian hold), but the RBA file's update rhythm should be read from the
  dry run of item 14 (c).
- **N5. Builder's choices, all within the entry.**
  - A missing EIA file counts as dead. The engine also skips a missing EIA file (gm/panel.py eia_curve), and item 4
    says "ignored".
  - A revived source holds its markets in every live month that is not cut (item 4 gives no month limit).
  - Months with no f(t+1) get no D5 text (item 6 (e); T14).
  - The flag is written only for the decision month (item 7). Series are grouped by source, and one date is shown
    when they all share it, otherwise one date per series.
- **N6. Builder's notes on T8 and T13.**
  - T8: the planted 18th Fed currency is caught by the count check (`scope: fed: 18 series, registered 17`), not by
    the file inventory. That is the only place it can be caught, because series_list reads gm.panel.DEX itself, so a
    new currency joins the series list automatically. The inventory side is shown by the monthly plant (TB3MS).
    There is no plant of a daily file that the engine reads through a reader outside the tables; that would need an
    engine change in the test. Acceptable.
  - T13: the referee's premise ("Value holds no fx_jpy") does not hold in this world, because Value holds
    eq_jp_nikkei. The builder added a copy of the positions with no yen markets, so the positions clause is shown as
    the only reason. That is stronger than the referee's test. Acceptable.
- **N7. Equivalent mutant.** Changing `elif d5_reason` to `if d5_reason` in month_checks (M11) changes nothing:
  line_reasons already gives no reason for a month without f(t+1). Both layers guard item 6 (e), and T14 tests the
  outer one.
- **N8. Run time and site.**
  - Run time: SRC.series_list + evaluate on 79 series took 31.8 s on a 2-core machine that was running three other
    jobs (the EIA xls reads dominate). The second compute_returns call is negligible.
  - Site: a ledger, returns and health set written with `--d5` (n_pass_d5: flag level "on", 13 D5 reasons) builds
    with `python -m gm_site` (encrypted and unencrypted preview). tests/gm_site_smoke.py passes with those files in
    gm/site_data. The data file carries the flag and all 13 reasons. gm_site/web/strategy.js healthBlock already maps
    "waiting" (label "waiting", CSS class .lv.waiting in base.html, used today by bands_wait). No site change is
    needed.

## What I ran (with outputs)

**A. D5 off = 004a471.** I ran record.py from a 004a471 worktree and from 5977709 on identical copies of each world,
with the real ledgers (ed25800) and the real store (624f2ac), on run date 2026-12-11.

- Worlds: w_pass (gm_store_smoke real_world) and w_fail (the same with US 10-year yields +1 point from 2023, so the
  positions gate fails).
- Modes: plain, `--store`, `--store --dry-run`; plus `--store` on w_early.
- Result (check_d5_code/runs_A_B.txt):
  - All 7 pairs: every output file identical byte for byte, or identical once the run time is masked: changes.json,
    d4_append.csv, d4_report.txt, d4_would_store.csv, ledger.csv.gz, returns.csv, lines.json, latest.json,
    health.json, status.md.
  - stdout identical (times and the run folder masked) in the 6 pass/fail pairs.
- `git diff --stat 004a471 5977709`: nothing under gm/. week.py, gm_live.yml, gm_week.yml and their draft copies are
  unchanged. Only the dry-run workflow changed (a comment, and `--d5` on the record line).

**B. D5 on changes statuses only.** I ran `--store` against `--store --d5` (5977709) in five worlds (runs_A_B.txt):

| world | what is early | rows official -> held | values, ledger, lines/latest | S&P 500, cash | other |
|---|---|---|---|---|---|
| w_pass | Australia F2 to 2026-10-28 (stale) | 7 | identical | official | flag on |
| w_fail (gate FAIL) | same | 0 (nothing recorded) | identical | — | D5 section in status and d4 report |
| w_early | + the 17 Fed files to 2026-11-23 | 7 (Nov reasons name the Fed series) | identical | official | card lines official |
| w_dgs | DGS2/5/10/30 to 2026-11-23 | 8 | identical | official | c3r2 held (holds bd_us_2y/10y); c2r1, c4r1, c4r5 official |
| w_restored | Fed to 2026-10-23, DGS10 to 2026-10-28 (the macro-data copy) | 8 | identical | official | exit 0, flag on |

- Every run: old reason kept inside the new one; d4_append.csv identical; the flags other than early_source and
  dead_source identical; health.json identical apart from the flag.
- `--store --d5 --dry-run` (w_early): exit 0, DRY RUN wording, ledgers and store unchanged (diff -r).
- `--d5` without `--store`: ValueError, exit 2.
- Side doors looked for: d5_evaluate runs after the engine and touches no value; month_checks only appends to the
  reason list; compute_returns is called twice and the D5-free result is used only for the report. The store sees D5
  only through `append_plan(d5=True)` (it holds back rows, never alters them) and the invariant's skip.

**C. Item by item.**

- Item 1: 79 series (17 Fed, 4 Treasury, 2 real, 10 central bank, 16 EIA, 30 Yahoo). They come from gm.panel.DEX /
  BONDS / SHORT / EIA_ROOT and gm.daily EQ_DAILY + CM_DAILY, and the counts are checked. Stooq is included only when
  the file exists (none today). T8 in both suites: files read 301 (239 present), of which 77 are D5 series files and
  162 monthly. This is the referee's 239 / 77.
- Items 2-3: f(m) is taken from the ^GSPC dates (T15: f(2027-01) = 2027-01-04). COMPLETE means an observation on or
  after f(t+1); STALE means more than 14 days. T6 covers DE 31 Dec / 4 Jan, CA 30 Sep and the Fed's closed
  2021-12-31.
- January (check_d5_code/jan.py, jan_output.txt, invented world with the Fed to 2026-12-31):
  - run 2027-01-04: 17 Fed series early for December, flag "waiting";
  - run 2027-01-10: the same, still "waiting" (10 days);
  - run 2027-01-12 with all files to 2027-01-11: all complete, no flag. This is item 11.
- Short ^GSPC: the month is "cut" and only the holding-cut reason applies (T14).
- Item 4: EIA dead (T7); revived -> "dead source revived: eia_cl2.xls", flag dead_source "on" (T7).
- Item 5: the map equals the T9 sets (Fed without MSCI 28, with MSCI 14, Treasury 5, central banks 11, real 1,
  companions 0). Card positions use panel names (c3r2 holds bd_us_10y, bd_us_2y), so the Treasury series reach card
  lines (w_dgs).
- Item 6 (a)-(f): checked in the runs above and T1, T5, T11, T13, T14. The reason text is exact (T1). There is no run
  date in it (mutation M07 is caught). A1 keeps an unchanged official row official (T11; M04 caught). The S&P 500 and
  cash are never held.
- Item 7: flag level "waiting" or "on" (T1, T5; M10 caught). Text: see S1.
- Item 8 (critical):
  - A kind F month from a daily file that is not complete is used in the run, not stored, and named open, and the
    next run appends it (T12 (b); M06 caught).
  - The invariant still fires for a removed price outside the skip set (gm_store_smoke T7 passes in both suites;
    after_append refuses any change to a stored month).
  - D5 off: the store path is byte-identical (check A: d4_append.csv, d4_would_store.csv, d4_report.txt).
  - Tool string gm_live-2.5.0-d4 ends in "-d4" (T12 (c)).
  - "Never t+1 without t" does not hold: see S3.
- Item 9: status.md and d4_report.txt carry "## Daily sources", the table, "status per line and live month, without
  D5 / with D5" and the list of reasons. d4_report.txt is copied into d4/<date>_<run id>_<attempt>/ by the workflow
  (gm_live.yml line 131).
- Item 10: nothing else changed (check A, git diff).

**D. Tests against the referee's section 5.** T1-T15 are all present and correspond to the referee's list. T3 compares
D5 on with D5 off on the new code, not with the code before D5 as the referee wrote; my check A closes that gap
(byte-identical to 004a471). T8 and T13 are judged in N6.

**G. Full suites.** I ran tests/run_tests.py on 5977709 as it is, and on a switch-on copy (`--d5` added by sed to the
record line of .github/workflows/gm_live.yml, tools/gm_live/gm_live.yml.draft and tools/gm_live/workflows/gm_live.yml.d4;
3 files, 3 lines). The two suites ran side by side with my other runs on 2 cores and were stopped at my 2-hour
background limit during the "Situations runner" section.

- By then each had 1,251 checks "ok" and 0 "FAIL", including the whole D4 section (24), the strategy-record smoke with
  the three-copies draft check ("drafts: ... after the switch-on, the draft itself": ok), and all 17 checks of
  gm_sources_smoke.
- I then ran the rest of run_tests.py (header plus every section from "Situations runner" to the end) in both trees:
  1,251 + 10 checks ok, 0 FAIL, "ALL TESTS PASSED" in both trees (20 minutes each).
- Result: the whole of run_tests.py passes on 5977709 as it is and with the switch-on edit.
- On an idle runner the full suite fits the 75-minute limit as the builder reported. I could not time it here.

## Mutation table (D)

Each mutation was made in a throw-away worktree of 5977709, the modules were reloaded, tests/gm_sources_smoke.run was
executed, and the file was restored. The engine call (record.run_lines) was memoised by a hash of the raw folder's
contents, because no mutation touches the engine. The baseline with the memo passes 17 of 17. T8 and T9 (engine
builds) ran only for the baseline and M08. Script: check_d5_code/mutdrv.py; log: mutations.log.

| # | defect planted (file) | caught by |
|---|---|---|
| M01 | complete when the last observation is on or after f(t+1) minus one day (sources.state_for) | T2 |
| M02 | complete at the last NYSE day of t instead of f(t+1) (state_for) | T2, T15 |
| M03 | clause (b) dropped (line_reasons) | T5, T13 |
| M04 | A1 guard dropped when D5 is on (record.compute_returns) | T11 |
| M05 | D5 changes the value of a held row by 1e-6 (record.month_checks) | T1 |
| M06 | item 8 off: incomplete kind F month stored (store.append_plan) | T12 (b) |
| M07 | run date put into the reason text (line_reasons) | T1, T13 |
| M08 | a source family dropped (DFII10 / T10YIE) and its registered count set to 0, so the count check passes (sources.series_list) | T8, T9 |
| M09 | a missing or empty file counts as complete (state_for) | **none** (S2) |
| M10 | flag level ignores STALE (health_flags) | T5 |
| M11 | D5 reason also when the holding-cut reason applies (month_checks `elif` -> `if`) | none: equivalent mutant (N7) |
| M12 | f(t+1) from a weekday calendar, not the ^GSPC dates (state_for) | T15 |
| M13 | the invariant's skip set covers every kind F file and month (record.run) | **none** (S4) |

## Summary in plain words

D5 is the rule that a month's result counts as checked only when every daily price file it uses has reached the
first trading day of the next month. Until then the result is marked "held, not verified".

I checked the new code without trusting the builder's tests:

- With the rule switched off, the program gives exactly the same output as before, byte for byte.
- With it switched on, only the labels change ("official" or "held, not verified"), the reasons, and the health notes.
  No number in the record moves.
- I tried this in five made-up situations, including the late Fed files of early December and the stale backup copy
  the workflow falls back to. In every one the S&P 500 and cash lines stayed official, nothing crashed, and nothing was
  saved to the price store that should wait.
- The January runs behave as the entry says. On the 4th and the 10th, December waits for the Fed. A run by hand after
  12 January can confirm it.

One thing must be fixed before switching on. Every report prints "running count of rule changes ... 11", and after D5
it must say 12.

Four smaller things should be fixed:

1. The health note can say results are "held" when the record actually kept them "official", or when nothing was
   recorded at all.
2. No test checks that a missing or empty price file is treated as late.
3. No test checks the safety net that stops the price store from missing a price behind an official result.
4. The price store can briefly hold a later month while an earlier month waits. That loses nothing, but it should be
   written down as allowed or ruled out.

The site needs no change. The full test suite passes, both as the code is now and with the switch-on edit.

## Recheck of 15cdc93

Commit 15cdc93 on main (parent 507dc93) answers M1 and S1-S4. The code changes are in tools/gm_live/record.py,
sources.py and store.py; the test changes are in tests/gm_sources_smoke.py and tests/run_tests.py. I checked it as
the same independent checker, using my own runs.

- Worktrees: 15cdc93 as it is, and a switch-on copy with `--d5` added by sed to the record line of the three
  gm_live.yml copies (3 files, 3 lines; gm_live.yml is byte-identical to the draft).
- Inputs: the same seven worlds as before (w_pass, w_fail, w_early, w_dgs, w_restored), the real ledgers (ed25800) and
  the real store (624f2ac).
- Nothing was pushed to a data branch, no workflow was started, and no code, gm/ file, gm_live.yml copy or CLAUDE.md
  was edited. Mutations ran in a throw-away worktree and were reverted (`git status` clean).
- New scripts and logs in check_d5_code/: cmpC.py, mutdrv2.py, inproc2.py (+ inproc2_output.txt),
  recheck_runs.txt, recheck_mutations.log, recheck_tests.txt.

### Verdict: APPROVED WITH CORRECTIONS

No MUST. M1, S2, S3 and S4 are closed. S1 is closed for normal runs; the correction covers recorded runs and A1 as
asked. Two small SHOULD items remain in the new flag wording, and neither touches a status, value, row or the store:
the gate-FAIL wording is untrue when an earlier run's held rows stand, and record.run's `held=` wiring has no test.
D5 off is still byte-identical to 004a471. D5 on differs from 5977709 only in the four expected places.

### MUST

None.

### SHOULD

**R1. The gate-FAIL wording can be untrue.** record.py:1183-1186 passes `held=set()` and `recorded=False` whenever the
positions gate fails. The flag then always says "This run recorded nothing (the positions check failed), so no result
is held for this and no new positions were published."

- On a gate FAIL the record stays as the earlier runs left it (`rr` = the old rows).
- Example: the run of the 4th holds November because the Fed lags. The run of the 10th fails the positions gate while
  the Fed still lags. The ledger still shows those November rows "held, not verified" with this run's D5 text, but
  the flag says "no result is held for this".
- Item 7 asks for "the lines and months held". The record as the run leaves it (the builder's own rule for case (e)
  below) has them held.
- Expected: on a FAIL, list `SRC.held_pairs(d5["map"], rr, HELD)` (rr = the old rows there), and say "This run
  recorded nothing (the positions check failed) and published no new positions" without "no result is held".
- Shown from the code and my inproc2 case (b). C-S1c covers only a FAIL with no earlier held rows.

**R2. No test reads the `held=` that record.run passes.** C-S1a uses a run with no earlier rows, where held_pairs gives
every pair of the map, the same as `held=None`. C-S1b calls held_pairs and health_flags directly, not through
record.run.

- Mutation N6 (record.run passes `held=None`) is not caught by any test. N7 (held_pairs fed the old rows instead of
  the rows after this run) is caught by C-S1a.
- Expected: one record run with `--d5` whose input ledger already holds the November rows as official with this run's
  values (the A1 world, through record.run, e.g. with `--returns`). It should assert that the early_source flag in
  health.json says no result is held. That kills N6.

### NOTE

- **R3. Case (e) is right.** A pair held by an earlier run with the same D5 text, not rewritten by this run, is still
  listed (inproc2 case (e): 0 rows added, 7 pairs listed). Item 7 asks for the lines and months held. Those rows are
  held in the record this run leaves, for the reason this run still finds, so listing them is right and leaving them
  out would hide a held result.
- **R4. Dry run wording.** A `--dry-run` with `--d5` writes the same flag into health.json ("are recorded as held ...
  The positions just published ..."). status.md turns the first part into "would be recorded as held" through
  DRY_WORDS, but keeps "The positions just published" (r_pass_d5dry status.md line 351). Nothing was published in a
  dry run. This goes only to branch gm-live-dry, never to the site, and the sentence is item 7's own ("the decision
  just published"). Changing it is optional.
- **R5. The two clauses of held_pairs.** The status check and the reason-text check each make the other redundant
  today. A row carrying D5 text is always "held, not verified", and an official row never carries D5 text
  (month_checks; the A1 re-check passes no D5 reason). So N2 (drop the text clause) and N3 (drop the status clause)
  change nothing, and N1 (drop both) is caught by C-S1b. Keeping both is a reasonable safeguard.
- **R6. October listed under a November heading.** The flag lists held pairs of every live month under a sentence
  about the decision month ("They must reach 2026-12-01 ... before November 2026 counts as checked. Until then these
  results are recorded as held (October 2026: ...; November 2026: ...)"). October's rows need 2026-11-02, not
  2026-12-01. This wording is not new (5977709 printed the same) and is minor.
- **R7. The unasked change (ERROR-path health.json) is right.**
  - Without `--d5` it is unchanged: `getattr(args, "d5", False)` is False, so the old expression decides. My error
    runs: `--dry-run` without `--store` -> gm_live-2.3.0, as before.
  - With `--d5` the error health.json says gm_live-2.5.1-d4, like every other output of a `--d5` run. That includes
    the invocation error `--d5` without `--store` (exit 2) and an unreadable store path. In the first case D5 never
    ran, but the tool string names the code that refused, which is acceptable.
- **R8. S3 recording.** C-S3 asserts only what hole.py showed, plus things the entry already says. It checks:
  - the waiting month comes from the daily close and the later month from the bar;
  - the store holds 2026-10 and 2026-12 without 2026-11;
  - D5 holds a line that held cattle in both months;
  - the next run with the complete file appends 2026-11 from the daily close;
  - no stored value changes, and the invariant and append-only checks pass at each step.

  The hold in both months comes from items 3 and 6 (a); nothing in C-S3 goes beyond item 8. I see no reason against
  the coordinator's wording ("a gap in the store while a month waits is a property of item 8 as registered, no
  amendment"). No reader of the store needs months in a row:
  - the kind B scale factor uses only kind B files;
  - kind F reads month by month;
  - week.py reads the store read-only, as the monthly run does;
  - after_append / apply_append write in month order and check append-only.

  One thing worth adding to the record: the gap closes only when the daily file catches up. If a daily file stays
  short for good, the month stays open (named in every status and flagged price_store_open). D5 holds the lines that
  held the market, so this never produces an official row on an unstored price.

### What I ran (with outputs)

**1. D5 off = 004a471 (recheck_runs.txt).** 15cdc93 against my earlier 004a471 outputs, same worlds and inputs.

- Runs: w_pass and w_fail x plain / `--store` / `--store --dry-run` (6 pairs).
- Every output file is identical, or identical with run times masked: changes.json, d4_append.csv, d4_report.txt,
  d4_would_store.csv, ledger.csv.gz, returns.csv, lines.json, latest.json, health.json, status.md.
- `git diff 5977709 15cdc93`: nothing under gm/ and no workflow changed.

**2. D5 on: 15cdc93 against 5977709 (cmpC.py).** Five worlds with `--d5`, plus `--d5 --dry-run` in w_early.

- After masking run times and the three expected strings (count 11/12, gm_live-2.5.0/2.5.1-d4, gm_sources-1.0.0/1.0.1)
  and the early_source text, every file is identical in all six runs: changes.json, d4_append.csv /
  d4_would_store.csv, d4_report.txt, ledger.csv.gz, lines.json, latest.json, returns.csv, health.json, status.md.
- No status, reason, value, ledger row, store plan or other flag differs.
- Raw differences, exactly:
  - returns.csv, lines.json, latest.json, health.json: the tool string;
  - d4_report.txt: the count line and the gm_sources version in the "## Daily sources" header;
  - status.md: the same two lines inside the D5 block, and the flag text in w_fail.
- Flag text:
  - w_pass, w_early, w_dgs, w_restored and the dry run: identical to 5977709. Every pair was held by this run, so the
    lists match. In w_dgs, "Steepener (card 3 R2)" is still listed.
  - w_fail: "Until then these results are recorded as held ... (October 2026: ...; November 2026: ...). The positions
    just published ..." became "This run recorded nothing (the positions check failed), so no result is held for
    this and no new positions were published."
  - The first part (series and their last dates) is identical in every world, and the level is "on" in all.

**3. M1.** The count line in status.md and d4_report.txt:

| run | count |
|---|---|
| r_pass_d5, r_fail_d5 (gate FAIL), r_pass_d5dry, r_fail_d5dry | 12 (both files) |
| r_pass_store, r_fail_store | 11 |

**4. S1 (inproc2.py, one captured record run in the complete d5_world on 15cdc93, then the flag computed as record.run
does).**

| case | pairs listed | text after "...counts as checked." |
|---|---|---|
| (a) earlier rows official, same values, Fed early | none | "No result is held for this: the results concerned were already on record as official and their values have not changed, so they stay official. The positions just published ..." |
| (b) gate FAIL | none | "This run recorded nothing (the positions check failed), so no result is held for this and no new positions were published." (see R1) |
| (c) no earlier rows, Fed early | the 7 engine lines, as 5977709 listed them | "Until then these results are recorded as held, not verified (November 2026: Macro book, BASE book, Trend, Carry, Economic trend, Value, risk). ..." |
| (d) mixed: book/base/trend official and unchanged, carry/econ/value/risk official but moved by 0.01 | carry, econ, value, risk only (the 4 restated rows) | "... (November 2026: Carry, Economic trend, Value, risk). ..." |
| (e) held by an earlier run with the same D5 text, nothing new written | the 7 engine lines | as (c) (see R3) |

Read as the site's health box, (a), (c) and (d) are plain and true. (b) is true only when no earlier held rows stand
(R1). The positions sentence is wrong only in a dry run (R4).

**5. Tests.** I ran tests/gm_sources_smoke.py, tests/gm_store_smoke.py and tests/gm_record_smoke.py on 15cdc93 as it
is and on the switch-on copy (recheck_tests.txt):

| test | 15cdc93 as is | switch-on copy |
|---|---|---|
| gm_sources_smoke.py | GM SOURCES SMOKE OK, 24 ok / 0 FAIL (T1-T15 + C-M1, C-S1a-c, C-S2, C-S3, C-S4), 38 min | same, 38 min |
| gm_store_smoke.py | GM STORE SMOKE OK, 24 ok / 0 FAIL, 16 min | same, 16 min |
| gm_record_smoke.py | GM RECORD SMOKE OK, 45 ok / 0 FAIL | same, incl. "drafts: ... after the switch-on, the draft itself" ok |

The times were measured with two or three heavy jobs sharing 2 cores. I did not repeat the full run_tests.py; the
coordinator runs it on the exact switch-on commit.

### Mutation table (recheck)

Method as before (check_d5_code/mutdrv2.py, log recheck_mutations.log). The baseline with the memo passes 22 of 22;
T8 and T9 were not re-run per mutation.

| # | defect planted | caught by |
|---|---|---|
| M09 | a missing or empty file counts as complete (re-plant) | C-S2 |
| M13 | the invariant's skip covers every kind F file and month (re-plant) | C-S4 |
| N1 | held_pairs returns every map pair that has a row (status and reason ignored) | C-S1b |
| N2 | held_pairs ignores the reason text | none: no behaviour change (R5) |
| N3 | held_pairs ignores the status | none: no behaviour change (R5) |
| N4 | `recorded` always True | C-S1c |
| N5 | the store's default count 12, so 12 is also printed without `--d5` | C-M1 |
| N6 | record.run passes `held=None` (the flag lists the whole map again) | **none** (R2) |
| N7 | record.run feeds held_pairs the old rows instead of the rows after this run | C-S1a |
| N8 | `sources.RUNNING_COUNT = 11` (11 printed under `--d5`) | C-M1, C-S1c |
| N9 | the gate-FAIL wording branch dropped | C-S1c |

So 9 of the 11 planted defects (2 re-plants and 9 new) change behaviour, and the tests catch 8 of those 9. The one
they miss is N6, R2. N2 and N3 make no difference to behaviour.

### Summary in plain words

The builder fixed what the first check asked for:

- Reports written with the new rule now print the right count of rule changes (12). Reports without it still print 11.
- The health note no longer says a result is "held" when the record kept it "official".
- New tests now catch the two mistakes my first round showed nobody would notice.

With the rule switched off, the program still gives exactly the same output as before the rule existed. With it
switched on, it gives the same records as the first version: the same labels, the same numbers and the same store,
apart from the count line, the version names and the corrected health note.

Two small points remain, both about the health note only:

1. When a run fails its positions check, the note says "no result is held", even if an earlier run's held results
   are still in the record.
2. The way the main program passes the list of held results to the note has no test of its own.

Neither changes any number or label in the record. The gap in the price store while a month waits can be recorded as
a property of the rule as registered.

## Second recheck of 3ca4f80

Verdict: APPROVED. There is no MUST and no SHOULD. R1 and R2 are closed. Three notes follow; none needs a change before switch-on.

Commit 3ca4f80 (parent b1b7954) answers R1 and R2 of the recheck. The code diff is tools/gm_live/record.py (5 lines)
and tools/gm_live/sources.py; the tests are tests/gm_sources_smoke.py and tests/run_tests.py. No workflow, gm/,
week.py or store.py change.

I checked it as the same independent checker, with my own runs:

- worktrees at 3ca4f80 as it is, and a switch-on copy (`--d5` added by sed to the record line of the three
  gm_live.yml copies; gm_live.yml is byte-identical to the draft);
- the same worlds, real ledgers (ed25800) and real store (624f2ac) as before;
- one extra ledger with planted rows, for R1.

Nothing was pushed to a data branch, no workflow was started, and no code, gm/, workflow file, CLAUDE.md or
gm/CHANGES.md was edited. Mutations ran in a throw-away worktree and were reverted (`git status` clean). Scripts and
logs are in check_d5_code/: recheck2_runs.txt, recheck2_mutations.log, recheck2_tests.txt, mutdrv3.py, runB.sh,
recin_r1_planted_rows.csv.

### MUST

None.

### SHOULD

None.

### NOTE

- **Q1. A source that came back after it was registered as ended.** A row held only because of "dead source revived"
  (item 4) is not listed in the gate-FAIL sentence. That fits its wording ("because of late daily data"), and the
  dead_source flag names those markets separately. But a recorded run (PASS) does list such a pair under "recorded as
  held". The two paths differ only when the early_source flag and a revived source occur together. No change is
  needed.
- **Q2. No flag when the decision month is complete.** The early_source flag (and so the gate-FAIL list) exists only
  when a series is EARLY for the decision month (item 7). If a run fails its gate after every series has caught up,
  earlier D5-held rows are not mentioned in any flag. They stay visible in the record with their reasons. This
  follows item 7's scope.
- **Q3. Months other than the decision month.** The gate-FAIL list can name months other than the decision month, for
  example "October 2026: Economic trend; November 2026: ...". The sentence before it is about the decision month's
  cutoff date. This is the same wording note as R6. It is still true: those rows "stay as they are".

### Item by item

**1. R1 is closed.** The gate-FAIL wording no longer says "no result is held".

- Tests: C-S1c (no earlier held rows: no list, no "no result is held") and C-R1a (planted rows) pass.
- My own planted run (`s_fail_d5_held`: the w_fail world, the real ledger with four rows appended, `--d5`) gives:
  
  - Rows planted as the newest rows (check_d5_code/recin_r1_planted_rows.csv):
    - 2026-10 econ held with a D5 text for 2026-10;
    - 2026-11 risk (period "before the rules were written-restated") held with a D5 text and the positions clause;
    - 2026-11 book held with a D5 text plus "; data entry D4";
    - 2026-11 c3r2 held only for "dead source revived: eia_cl2.xls".
  - Flag: "This run recorded nothing (the positions check failed) and published no new positions. Results recorded
    earlier as held, not verified, because of late daily data stay as they are (October 2026: Economic trend;
    November 2026: Macro book, risk)."
  - So October is listed under its own month, the risk line is listed, and the D5 text followed by another reason is
    listed. The dead-source-only row is not listed (Q1).
  - Nothing was written: returns.csv out = in, byte for byte.
  - C-R1a covers the rest:
    - a D5 text naming other series than this run's: listed;
    - another reason followed by a D5 text: listed;
    - a non-D5 reason only: not listed;
    - a D5 opening for the wrong month: not listed;
    - a pair whose newest row is official: not listed.
- Restated rows and reasons rewritten under A2 are read from the newest row, which is right.
- The risk line's rows (period "before the rules were written...") are keyed by month and line like any other row,
  and are listed as "risk".
- There are no rows before 2026-10 in returns.csv. Only D5 ever writes the opening "daily source not complete for
  <month>", so no other reason can match it.
- Reason texts written by 5977709 and 15cdc93 runs use the same opening, so a record written by any D5 version is read
  correctly. The reasons that 3ca4f80 writes are byte-identical to 15cdc93's in all five worlds (see 3).
- Read as a site reader would: "This run recorded nothing (the positions check failed) and published no new
  positions. Results recorded earlier as held, not verified, because of late daily data stay as they are (...)." is
  plain and true in each case. With no such pair, only the first sentence is given.

**2. R2 is closed.** N6 (record.run passes `held=None`) is now caught by C-R2. The new defects are in the mutation
table below.

**3. Nothing else moved.**

- D5 on, 3ca4f80 against 15cdc93 (cmpC.py), in five worlds plus two dry runs:
  - PASS worlds (w_pass, w_early, w_dgs, w_restored) and the w_early dry run: every file is identical apart from
    gm_live-2.5.1/2.5.2-d4 (returns.csv, lines.json, latest.json, health.json, status.md) and gm_sources-1.0.1/1.0.2
    (the D5 header in d4_report.txt and status.md). The early_source text is identical. The D5 reason texts in
    returns.csv are byte for byte those of 15cdc93.
  - Gate-FAIL world w_fail and its dry run: apart from the version strings, only the early_source text differs, from
    "..., so no result is held for this and no new positions were published." to "... and published no new
    positions."; returns.csv, lines.json and ledger are identical.
- D5 off: 3ca4f80 against 004a471, pass and fail x plain / `--store` / `--store --dry-run`. All 6 pairs are identical, or identical with run times masked (0 differences; recheck2_runs.txt 3a).
- Count: 12 in status.md and d4_report.txt with `--d5`: PASS, gate FAIL, both dry runs, and the planted FAIL run. 11
  without `--d5`: `--store` and `--store --dry-run`, PASS and FAIL.

**4. Tests (recheck2_tests.txt).**

| test | 3ca4f80 as is | switch-on copy |
|---|---|---|
| gm_sources_smoke.py | GM SOURCES SMOKE OK, 26 ok / 0 FAIL (T1-T15, C-M1, C-S1a-c, C-S2-S4, C-R1a, C-R2), 45 min | same, 45 min |
| gm_store_smoke.py | GM STORE SMOKE OK, 24 ok / 0 FAIL, 18 min | same, 18 min |
| gm_record_smoke.py | GM RECORD SMOKE OK, 45 ok / 0 FAIL | same, incl. the "drafts ... after the switch-on" check |

The times were measured with 4-5 heavy jobs sharing 2 cores.

**5. The rest of the diff.**

- REASON_OPEN replaces the literal in line_reasons without changing the text: the reasons are byte-identical, see 3.
- _listing gives the same order and wording on the PASS path: the flag text is identical, see 3.
- held_on_record is used only on the FAIL path.
- Version strings were bumped (gm_live-2.5.2-d4, gm_sources-1.0.2). The D4 suffix "-d4" is kept.
- Nothing I see should not go into force.

### Mutation table (second recheck)

Method as before (mutdrv3.py, log recheck2_mutations.log). The baseline with the memo passes 24 of 24 (T8 and T9 not
re-run).

| # | defect planted | caught by |
|---|---|---|
| N6 | record.run passes `held=None` (re-plant) | C-R2 |
| P1 | FAIL path passes `earlier=None` | C-R1a |
| P2 | FAIL path reads this run's map instead of the record | C-S1c, C-R1a |
| P3 | held_on_record ignores the status | none: no behaviour change (an official row never carries the D5 opening, as R5 above) |
| P4 | held_on_record ignores the month (any D5 opening counts) | C-R1a |
| P5 | held_on_record reads the oldest row instead of the newest | C-R1a |
| P6 | REASON_OPEN altered in line_reasons ("daily source incomplete for ") | T1, T13 |
| P7 | REASON_OPEN altered in held_on_record (space dropped) | C-R1a |
| P8 | FAIL list dropped | C-R1a |
| P9 | old FAIL wording back ("so no result is held for this") | C-S1c, C-R1a |

So 9 of the 10 planted defects change behaviour, and the tests catch all 9. P3 makes no difference.

### Summary in plain words

The builder fixed the two small points from the last round.

1. When a run fails its positions check, the health note no longer says "no result is held". It now lists the
   results that earlier runs left "held, not verified" because of late data, and it reads that list from the record
   itself.
2. A new test checks that the main program passes the right information to the note. The mistake that went unnoticed
   last time is now caught.

My own runs show that nothing else changed:

- the same labels, numbers, reasons and price store as the previous version;
- with the rule switched off, exactly the same output as before the rule existed;
- the right count of rule changes (12 with the rule, 11 without).

I planted ten deliberate mistakes in the new code. The tests caught every one that changes behaviour; the remaining
one makes no difference. The price, store and record tests pass both as the code is now and with the switch-on edit.
I found nothing that should keep this version from being switched on.
