# CHECK_RISK2_LIVE_CODE: independent code check of the live line 'risk2' (risk2 entry item 9)

**VERDICT: APPROVED WITH CORRECTIONS.** The record code is right as registered; it may be dry-run from its branch now.
It may NOT be merged to main until MUST 1 and MUST 2 are closed (merging IS the switch-on: see F).

Checked: `git diff 85fc59b..2c640a0` (branch agents/risk2_live_check, HEAD 2c640a0 = main 85fc59b + the builder's six
commits). Checker: Opus, neither proposer, referee nor builder of this entry. Yardstick: gm/CHANGES.md "risk version
gm-3.1.0-risk2" items 8 (8e, label B), 9, 10, 14 and RESULT (a)-(d); the 'risk' addendum a-e of the strategy-record
entry; addendum 2026-12-21 item 4; D5 item 6; CHECK_RISK2_RUN.md MUST 2 and its "live line" list. Nothing was pushed
except this file; no workflow, PC job or real ledger was touched; no performance figure of 'risk2' was computed or
printed (the identity run prints booleans and GATE R PASS / FAIL with month counts only).

## MUST

1. **"ALL TESTS PASSED with no exception" is not yet shown, and the NOT RUN form needs a ruling before the merge.**
   Addendum item 4: "Item 9 (the live line) needs ALL TESTS PASSED with no exception: those tests belong to D4 / D5 ...
   and their cause is found in a separate piece of work." CHECK_RISK2_RUN.md, live line item 2: "must be found and
   fixed in a separate piece of work first. This is a blocker for the live line." The build found the cause (inputs,
   not code; BUILD note part 4: I agree with the diagnosis as far as it can be checked here) and changed the three
   checks to print NOT RUN. Two facts the referee must see:
   (a) as built, gm_store_smoke T2 and gm_sources_smoke T9 can run NOWHERE: their precondition is all 239 manifest
       files byte-exact (tests/frozen_store.py `status()`); the cloud lacks the licensed MSCI file, RBI_CALLMONEY_M.csv
       and holds 67 different Yahoo files; the PC holds 17 files as converted xlsx (builder's choice 14 says so). So the
       two checks are switched off in practice, although no assertion text was weakened;
   (b) a store that is present but wrong (one file changed) gives NOT RUN, not FAIL (by design of the precondition;
       the reason line names the count). On the restored cache a real code regression in the T2 / T9 paths would
       therefore also show as NOT RUN.
   Required before the merge: the full suite on the final tree observed once (the lead's run), AND a referee's
   ruling (builder's Unclear 3) whether "ALL TESTS PASSED (n checks not run: ...)" meets addendum item 4. If it does
   not, make the precondition one the PC can meet (apply the manifest's "converted by record" rule in
   frozen_store.status) and run T2 / T9 once where it is met, or rule otherwise. RESULT (f) must print what was ruled.
2. **The dry run must cover the path the live run will use, and it must come BEFORE the merge.** No workflow file
   changes: gm_live.yml already calls record.py without --no-risk2, so merging puts 'risk2' into the next scheduled
   monthly run (cron 17 22 4,10,13: 2027-01-04 22:17 UTC). Item 9 orders code check -> dry run -> switch-on; the
   merge commit is the switch-on commit (RESULT (f) must name it so). Also: `.github/workflows/gm_live_d4_dry.yml`
   on main now runs `record ... --store --d5 --d6 --d6-latest ... --dry-run` (line 91), i.e. the D6 path
   (`engine_lines_d6`, provisional M), while gm_live.yml (line 107) runs `--store --d5`, the path without D6 that
   item 9 names ("gm_live_d4_dry.yml, with --store --d5"). Do: dispatch the dry run with `--ref` a branch holding this
   code (workflow_dispatch takes the file from that ref) once in the registered form (--store --d5 --dry-run, no
   --d6; a dry-only branch copy of the workflow file, never merged) and read status.md: 'risk2' present, its GATE R
   line, the eleven lines' rows as without it. The D6-form dry run may be run as well; it is the only runtime
   evidence for the D6 path with 'risk2' (see SHOULD 1).

## SHOULD

1. D6 path untested with 'risk2': no test runs `engine_lines_d6` with risk2 (gm_d6_smoke R1/R2/R4 pass --no-risk2;
   the risk2 smoke uses the non-D6 path). Plant R17 (D6 path drops 'risk2') passed every test. Close it before
   --d6 is switched on (item 9: "D6 as for 'risk' when switched on").
2. Order of the shadow lines in outputs is untested by the targeted smokes (plant R9, SHADOW swapped, passed them;
   by reading, gm_sources_smoke C-S1a "in the ledger's order" on the restored cache would catch it: not run).
   Add a check that returns rows / status list 'risk' before 'risk2'.
3. Site numbers untested: plant S5 (risk2's worst month taken from the book's column) passed. Add a node render of
   risk2Block with invented data that checks the worst month and worst fall of both rows by hand.
4. record.py docstring line 36 still says "Without --store every output is what gm_live-2.3.0 writes" (now 2.3.1);
   gm_d6_smoke comment names "tests/gm_record_risk2_identity.py" (the file is gm_record_risk_identity.py --risk2).
5. run_tests.py's final line is not tested (plant N4: "ALL TESTS PASSED" printed although checks failed, when any
   check was NOT RUN, passed everything). A three-line test of the summary logic would close it. Also: on a fresh
   clone with no cache, T2 and T9 print the older "SKIP (no frozen inputs)" and count as ok, while T6 counts as
   NOT RUN (builder's choice 18): the final line then says "1 check not run" although T2 and T9 were not run either.
   Say so in the suffix or count the SKIPs apart.
6. compute_returns defaults a line missing from `gr` to `{"ok": True}`; today run() always sets gr['risk2'] (plant
   R8 caught by a source-text check). A line in lines without a gate entry could be refused instead of passed.

Note (outside this build, for the lead): tools/gm_live/sources.py RUNNING_COUNT = 12 is printed by every --d5 report,
while the repository's count is 14 (13 at the risk2 entry). gm_sources_smoke asserts "12". Not the builder's change;
whether it should move is the lead's / referee's question.

## Answers

### A. tools/gm_live/record.py

1. YES. `run_risk2` (record.py 257-275): `EX.run_k1(R, RK2.RISK2, D, S, days, seal=None)`; checks
   `CF.cfg_hash(RK2.RISK2) == "3c0890a465"` and `RK2.check_definition()` first. Called from `_shadow_runs` inside
   `engine_lines` (312) and `engine_lines_d6` (341) with the same R, D, S, days as 'risk' (same fills, same D2
   fallback, same D4 rebuilt files, D5 applies through `d5_evaluate` / `line_reasons`). k = 1 = `run_k1`.
2. YES. `with RK.installed():` around the one run (risk.py 288-311: try/finally restores every target and clears
   _ORIG, _STACK, _FP, also on an exception); before and after it `RK.is_installed()` must be False (raises
   otherwise). risk.py keeps no other module state between runs (only _ORIG, _STACK, _FP, _CAPTURE). 'risk' runs and
   unwinds before 'risk2' starts; the ten lines run before both. Plant R1 (wrappers left installed) caught.
3. NO change. The shadow runs come after the ten lines (as before); run_lines adds 'risk2' only to `lines`;
   `ALL + shadow_here(...)` keeps the old order and appends 'risk2' last; status text of 'risk' is byte-equal
   (tested); the D3 comparison runs `risk=False, risk2=False` as before. Evidence: invented data (risk2 smoke: every
   key of the six engine runs and 'risk', run_lines' eleven lines) and real data (identity run, see E). gm_d6_smoke
   R1 compares outputs with the base commit's after reading the tool strings back.
4. YES. RISK2_REF = review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv, sha256 40d3bab1...0036 (record.py
   118-120; the file's sha256 recomputed here: equal); `read_risk_ref` refuses any other sha256; `gate_r_risk2` uses
   `gate_r_line` (R_CORR 0.99 with >= 24 non-zero months, else R_TOL 0.0005), the same function as 'risk'. A fail
   holds the rows (`compute_returns` -> `month_checks(..., g["ok"], ...)`) and adds one gate_r health flag; nothing
   else moves (tested). Nothing writes the reference.
5. YES. RISK2_LIVE_FIRST = "2027-01"; `period_of` gives "before the rules were written" for m < 2027-01 (restated
   rows "...-restated" as for 'risk'). Matches item 9 (entry on main fa3f5c1, 2026-12-21, before 2026-12-31 21:00 UTC).
6. YES. sources.py ENGINE_LINES = (book, base, trend, carry, econ, value, risk, risk2) (item 9 word for word);
   `d5_evaluate` passes `ALL + shadow_here(res["lines"])` minus EXTRA; `line_reasons` holds 'risk2' by its own held
   markets and by the positions clause. Plants X1 caught, R5 missed by the targeted smokes (see E).
7. YES. RISK2_LABEL = label B word for word (smoke compares with gm/CHANGES.md); RISK2_NOTE = item 9's sentence;
   TWO_TRIES names Holm over both; status section prints all three. No "better", "safer" or "tested" claim in
   record.py. MUST 2 of the run check is scoped to the message to the user and the RESULT paragraph; the record's
   status page does not repeat the figures (fine).
8. YES. --store, --d5, --d6 (refusals unchanged, SPLICE_M None untouched in d6.py), --dry-run, --no-risk, --no-risk2
   (independent; default off) all pass through to run_lines and d4_old_method. Versions 2.3.1 / 2.4.2-d4 /
   2.5.3-d4 / 2.6.2-d4: minor = data entry, D6_TOOL_RE `gm_live-2\.6\.\d+-d4` still matches, every D4 string ends
   -d4; week.py does not compute the line and keeps its own versions (correct: no weekly estimate).
9. YES. `git diff --stat 85fc59b..2c640a0 -- gm .github tools/gm_risk` is empty; sha256 risk.py 5b99b67f...e0b5,
   run.py 51ca76ce...f5c0, risk2.py 3e10c873... as registered.

### B. week.py

Nothing needed. Item 9: "no weekly estimate". week.py uses record.py only for `_quiet`, names neither shadow line,
and 'risk' is treated the same way (tested in the risk2 smoke: "week.py does not name it").

### C. Site

- Never alone: risk2Block returns "" unless D.live.risk is set, the same condition under which riskBlock shows;
  rendered only on the book page after riskBlock (plants S1, S3 caught). Builds without 'risk2' ledger rows (the
  saved series is enough; tested by the builder in node, and the loader accepts the rows when they exist).
- Item 9's "Shown": beside the frozen book and 'risk' (yes); months from 2011-01, saved series then own rows (yes,
  they feed the table); the sentence word for word (yes, from live.py); worst month and worst fall beside the main
  book's over the same months (yes); no planning Sharpe, health band or weekly estimate (yes). Losses shown (worst
  month, worst fall), plain words.
- The tension (builder's Unclear 1): item 9 says "1975-2010 not shown"; the site adds one sentence with the
  1975-2010 point estimate (-0.044) and lower bound (-0.118). MUST 2 of CHECK_RISK2_RUN.md is scoped to "the message
  to the user and the RESULT paragraph", not to the site, and the 'risk' addendum's "1975-2010 is not shown (not
  saved)" refers to the series. The sentence adds no series and makes label B harder to misread, but it is a
  1975-2010 figure on the page that item 9 does not list. **For the referee.** Until then I see no reason to hold the
  dry run for it; if the referee rules "remove", it is one paragraph and one smoke clause.

### D. NOT RUN machinery

- Absent store: T2 and T9 print one loud "NOT RUN (needs the frozen input store): ..." line with the reason and
  are counted in frozen_store.NOT_RUN; run_tests.py imports the smokes in-process, so its last line lists them and
  ends "ALL TESTS PASSED (n checks not run: need the frozen input store)" only when `failures` is empty; with failures
  it reads "k FAILED: ... (n checks not run ...)". Honest as written (but untested: SHOULD 5).
- Present store: compared with 85fc59b line by line, T2's check text and condition are unchanged; T9 only gains an
  early return; T6's real-file half is unchanged when its two files exist; T10's pin moves 2.3.0 -> 2.3.1 only.
- No other check uses frozen_store (grep: only gm_store_smoke, gm_sources_smoke, gm_record_risk2_smoke, run_tests).
- Present but wrong: T6 runs and FAILS (its precondition is only that the two files exist); T2 and T9 report
  NOT RUN (MUST 1 (b)). On the restored cache here: gm_sources_smoke "OK (1 check not run)" = T9; T6 ran and passed.

### E. Tests run here (own clone; cache absent, then restored from macro-data-pin-264d0a2, 894 files)

No cache (fresh clone):
- tests/gm_record_risk2_smoke.py: GM RECORD RISK2 SMOKE OK | 37 checks (7.6 s).
- tests/gm_record_smoke.py: GM RECORD SMOKE OK.
- tests/gm_site_smoke.py: GM SITE SMOKE OK.
- tests/gm_sources_smoke.py: "GM SOURCES SMOKE OK (1 check not run: need the frozen input store)" = T6's real-file
  half; T1-T5, T7-T14 print the older "SKIP (no frozen inputs)" and count as ok.
- tests/gm_store_smoke.py: GM STORE SMOKE OK (T1, T2, T10-T12 "SKIP", counted ok; no NOT RUN).
- GM_D6_QUICK=1 tests/gm_d6_smoke.py: GM D6 SMOKE PASSED (R1-R3 skipped by the quick switch).

Restored cache (branch macro-data-pin-264d0a2 copied to cache/macro/raw; frozen_store: 170 of 239 equal, 67 differ,
2 missing, as the builder reported):
- tests/gm_sources_smoke.py (about 30 min): "GM SOURCES SMOKE OK (1 check not run ...)" = T9; T6 ran and passed;
  C-S1a / C-S1b / T13 / C-S2 (the lists with 'risk2') passed.
- tests/gm_store_smoke.py: "GM STORE SMOKE OK (1 check not run ...)" = T2 (the gate lines still printed: book largest
  difference 0.0006, 0 cells over 0.002, PASS); T10, T11, T12 passed with record.py 2.3.1 (their runs include
  'risk2').
- tests/gm_record_risk_identity.py (without --risk2): six engine lines identical with 'risk' added; wrappers removed;
  'risk' GATE R PASS 189 months (unchanged behaviour of the old mode).
- tests/gm_record_risk_identity.py --risk2: with 'risk2' added every key of book, base, trend, carry, econ, value and
  'risk' identical (True x 7); wrappers removed; GATE R of 'risk2' PASS, 189 months, 0 missing (no figure printed).
  This is the real-data evidence item 9 asks for (eleven lines: the six engine lines + 'risk'; the four card lines are
  compared on invented data only, as for 'risk').
- Not run: tests/run_tests.py (the lead's run); gm_d6_smoke R1-R4 in full (the builder reports them re-run).

### F. Dry run and merge

Dry run: YES now, from a branch with this code (`gh workflow run gm_live_d4_dry.yml --ref <branch>`), in the
registered form --store --d5 (MUST 2). Merge to main: NOT as it is: merging is the switch-on (no workflow changes),
so it waits for MUST 1 (full suite seen + referee on the NOT RUN form) and the dry run read clean (MUST 2).

## Rulings on the builder's choices

1. Tool strings raise the last number, minor = data entry: AGREE (d6.D6_TOOL_RE and D4's suffix need it).
2. 'risk' then 'risk2', wrappers per run: AGREE (item 9 "only around this run").
3. risk2=None follows risk in Python; --no-risk2 independent on the command line: AGREE.
4. Definition check besides the hash: AGREE (item 1).
5. Same GATE R reason texts and flag text: AGREE (item 9 "same thresholds"; ten lines' flags unchanged).
6. Status section only when the ledger has rows: AGREE.
7. lines.json without 'risk2': AGREE ('risk' addendum d: one line beside the book, no holdings).
8. D4 table and D5 report list 'risk2': AGREE (same data entries as 'risk').
9. Site block only when the 'risk' block shows: AGREE ("never alone").
10. No 2011-2026 a-year column: ACCEPTABLE; item 9 asks for the months from 2011-01 and the worst month / fall
    beside the book's, which are shown. Not required either way.
11. MUST 2 sentence on the site: FOR THE REFEREE (C).
12. Site wording: AGREE (matches F1 + F3, no ceiling; two tries).
13. sources 1.0.3, not counted: AGREE (item 9).
14. Frozen store = 239 byte-exact files: AGREE as a definition, but see MUST 1 (a): it makes T2 / T9 unrunnable.
15. T6 split, precondition = its two files: AGREE (present but wrong still FAILS).
16. T2: engine runs and gate lines printed, only the assertion NOT RUN: AGREE.
17. gm_d6_smoke R1 with --no-risk2 and tool strings read back: AGREE, but see SHOULD 1.
18. Old "SKIP (no frozen inputs)" left as ok: ACCEPTABLE, SHOULD 5.
Unclear 1: for the referee (C). Unclear 2: the identity on the restored cache is what the sandbox allows; the dry
run (MUST 2) is the first run on live free data; AGREE. Unclear 3: for the referee (MUST 1).

## Plant table

Planted one at a time in a scratch copy (/tmp/plant/base, never the clone); tests run per plant: record plants and
NOT RUN plants -> gm_record_risk2_smoke + gm_record_smoke; site plants -> gm_site_smoke. Caught = a FAIL line or a
non-zero exit. **Caught 25 of 34** (record 16 of 19 + sources 1 of 1; site 5 of 6; NOT RUN 3 of 8).

| id | fault (one change) | result |
|---|---|---|
| R1 | wrappers entered and never removed around the risk2 run | caught (engine: wrapped single run) |
| R2 | risk2 gated against risk's reference file | caught (gate R sha / reference tests) |
| R3 | GATE R correlation 0.99 -> 0.95 | caught |
| R4 | first live month 2027-01 -> 2026-12 | caught |
| R5 | d5_evaluate lists 'risk' but not 'risk2' | MISSED by the targeted smokes (by reading, gm_sources_smoke C-S1a on the restored cache would fail; not run with the plant) |
| R6 | label B altered ("Not yet tested.") | caught (word for word vs gm/CHANGES.md) |
| R7 | risk2 run with RISK_CANDIDATE | caught |
| R8 | gr['risk2'] not set in run() (held status lost) | caught (source-text check) |
| R9 | SHADOW order swapped (risk2 before risk) | MISSED (SHOULD 2) |
| R10 | config hash check removed | caught |
| R11 | reference sha256 check removed | caught (both smokes) |
| R12 | risk2 at seal='design' | caught |
| R13 | period boundary < -> <= | caught (both smokes) |
| R14 | risk2 forced off in run() (no-D6 path) | caught (source-text check) |
| R15 | two-tries sentence dropped from status | caught |
| R16 | GATE R forced ok for risk2 | caught |
| R17 | D6 path drops risk2 | MISSED (SHOULD 1) |
| R18 | item 9 sentence altered | caught |
| R19 | D4 old method drops risk2 | caught (source-text check) |
| X1 | sources ENGINE_LINES without 'risk2' | caught |
| S1 | risk2 block shown without the 'risk' block | caught |
| S2 | label B altered in gm_site/live.py | caught |
| S3 | risk2 block not rendered | caught |
| S4 | sha256 check of the saved series bypassed | caught |
| S5 | risk2's worst month taken from the book column | MISSED (SHOULD 3) |
| S6 | MUST 2 figure -0.044 -> -0.44 | caught |
| N1 | frozen store "ok" with 2 files wrong | caught |
| N2 | summary suffix always empty | caught |
| N3 | NOT RUN not counted | caught |
| N4 | run_tests prints ALL TESTS PASSED when checks failed but any was NOT RUN | MISSED (SHOULD 5) |
| N5 | gm_store_smoke T2 always NOT RUN, even with the store | MISSED (by construction: the store is never present, MUST 1 (a)) |
| N6 | gm_sources_smoke T9 always NOT RUN | MISSED (same) |
| N7 | T2 failure turned into NOT RUN (condition `fs["ok"] and mx < 0.00005`) | MISSED (same) |
| N8 | T6 real-file half always NOT RUN | MISSED (with the cache the count goes 1 -> 2; nothing asserts the count) |

N5-N8 were run against the two record smokes only; their own smokes would print the same NOT RUN lines with and
without the plant on any input that exists today (judged by reading the branch logic, not run with the plants).

## In plain words

1. The second risk line is computed the way the registered text says, after the other lines, without changing them.
2. Its check against the saved series, its first live month (January 2027) and its label are as registered.
3. 25 of my 34 planted faults were caught; the misses are in the D6 path, the line order, site numbers and the
   test-reporting code.
4. The three failing tests were turned into "not run"; two of them can now never run anywhere, so a referee must say
   whether that meets "all tests passed with no exception" before the code goes to main.
5. Merging it to main switches the line on, so the dry run (in the form the live run uses) must be read first.

## RECHECK 2026-12-28

Read: `git diff 4f38863 40224ce` (branch agents/risk2_live2, round 2 after REFEREE_RISK2_LIVE.md M1-M10). Same checker,
same rules. Nothing pushed except this section.

**VERDICT: APPROVED.** The PC job tools/bbgq/jobs/gm_frozen_checks_v1.py (sha256 5b37a003...8276) MAY BE QUEUED AS IT IS.
The tree may go to the final full suites (M4, both input forms), the repeated dry run in the --store --d5 form (M7) and
the merge (M8), in that order, after the PC job's report reads VERDICT PASS (M3). No MUST. Two conditions taken from
the referee's text, not new findings: (i) M9's count 14 must reach main before the 2027-01-04 22:17 UTC run even if the
merge waits (it is on this branch only); (ii) M10's dry-run half (the D6 switch-on's dry run shows the 'risk2'
section) belongs to whichever of the two switch-ons lands second.

### 1. M1 / M2 (three states, final line)
- tests/frozen_store.py `status()`: ABSENT = no zip, unreadable zip / manifest, or any of the 239 files missing; CORRECT
  = zip found, digest = FREEZE free_inputs_original_digest 378d65b0..., file list = the manifest, every file exact or
  (.xls, listed as converted, sha256 = the zip record's) converted by record; WRONG = zip found but digest, list or any
  file otherwise different. `gate()`: CORRECT -> the caller asserts its old condition; ABSENT -> one NOT RUN line,
  counted; WRONG -> a FAIL line through check(). True on every path I read: gm_store_smoke T2 (both the no-cache
  branch and the cache branch), gm_sources_smoke T9 (both branches). The assertions behind the gate are the
  85fc59b text (T2's `g["ok"] and mx < 0.00005 and no cell over`, T9 unchanged). T6's real-file half keeps its own
  two-file precondition (absent -> NOT RUN; present but wrong -> runs and FAILS), as ruled.
- Fresh clone (cache moved away): T2 and T9 print NOT RUN, not SKIP ("zip not found; 0 exact + 0 converted by record
  of 239; 239 missing"); gm_sources_smoke "OK (2 checks not run)" = T6 real half + T9; gm_store_smoke "OK (1 check not
  run)" = T2.
- Restored cache (macro-data-pin-264d0a2; no zip): T2 and T9 NOT RUN as ABSENT (no zip), T6 runs and passes; see 4.
- Final line `final_line()`: "ALL TESTS PASSED" only with no failure, "(n checks not run ...)" appended in both
  forms; "k FAILED: ..." whenever a check failed, whatever was not run. Tested (risk2 smoke) and used by run_tests.py
  and both smokes. Honest in all three forms.

### 2. M3, the PC job
(a) `python3 tools/bbgq/build_frozen_checks_job.py --check`: PASS, sha256 5b37a00321ec0f3b47bfd5f3a7970d6a2fd166b2f35c9432ec14cfc0c92c8276
    = the lead's figure; the payload (31 files + empty tools/__init__.py) is this tree's files.
(b) What can reach the report: the python version and the free-store path; one line per job file (name, sha256,
    PASS/FAIL); "STAGED n files"; the input check line (state, counts, and up to three NAMES of files that differ or are
    missing); PASS/FAIL + check name for each check (every check name in t1, t2_t10, t6, t9 is a constant string:
    checked by AST, no formatted value); NOT RUN names; IMPORTED module -> path; COUNTS; one VERDICT line; END with
    seconds. The tests' own stdout/stderr (which carry numbers) is captured in a buffer that is never printed, also on
    a FAIL. On an exception: only the exception TYPE and up to six file:line:function frames, never the message or a
    value. The `detail` argument of check() is dropped. No value of any input file can reach the report by these paths.
(c) Reads: local\work\free (BBG_WORK overrides local\work) by copying raw\, research\ and the zip into its own
    mkdtemp folder; pylib is the only local path put on sys.path; local\lib is never named, local\work2 never named,
    build_engine never called (smoke checks the head of the file). Writes: only the temporary folder (the tests' outputs
    go to <tmp>/pkg/_work and the job's own cache path); removed in `finally`, also on an exception or STOP, and the
    report says whether it is gone. The job removes this process's gm / tools / test modules before import and fails
    the verdict if a guarded module came from outside its folder.
(d) REFUSED unless state CORRECT and counts exactly (222, 17) (checked before any test runs and again in verdict());
    PASS only when T2, T9 and T6's real-file half are each present and passed, 0 failed, 0 not run. Tested on invented
    stores (PASS, four FAIL forms, REFUSED x3, STOP).
(e) YES, as it is. Queue it as registered: write under a new unique outputs name, read back, compare the sha256 above.
    Two gaps of the TESTS (not of the code; SHOULD R1, R2 below): the real `run_checks` and the exception path are
    never executed by the smoke (it passes a runner hook), so the "captured output never printed" and "no exception
    message" properties rest on reading the 30 lines, which I did.

### 3. Other items
- M9 CLOSED: sources.py RUNNING_COUNT 14 (gm_sources-1.0.4); C-M1 and the status assert 14; the risk2 smoke pins 14.
- M10 CLOSED (test half): a test runs engine_lines_d6 with 'risk2' and compares every key with the non-D6 path; plant
  R17 now fails it.
- M6 CLOSED: label B first and word for word; then -0.044, -0.118 against -0.10 as RESULT (c) gives them (smoke
  check kept); the clause on (i), (ii) as checks of the build; no Sharpe level, era figure, (i)-(iii) value, series or
  chart; no word claiming better risk (gm_site-6.1.1).
- SHOULD 2 (order) CLOSED (R9 now caught); SHOULD 3 CLOSED (node render checks the two worst-month / worst-fall rows;
  S5 now caught); SHOULD 4 CLOSED (docstring 2.3.1; comment); SHOULD 5 folded into M2 and CLOSED (N4 caught);
  SHOULD 6 CLOSED: a shadow line without a gate entry is held with reason "no GATE R entry for this line" (the ten
  lines keep the old default).

### 4. Tests run (this clone)
No cache: gm_record_risk2_smoke OK (45 checks); gm_record_smoke OK; gm_frozen_checks_smoke OK (14); gm_site_smoke OK;
gm_store_smoke "OK (1 check not run)"; gm_sources_smoke "OK (2 checks not run)"; GM_D6_QUICK=1 gm_d6_smoke PASSED.
Restored cache: gm_store_smoke "OK (1 check not run)" (T2, ABSENT: no zip); gm_sources_smoke "OK (1 check not run)" (T9, ABSENT: no zip; T6 ran and passed).

### 5. Scope
`git diff --stat 4f38863 40224ce -- gm .github tools/gm_risk`: empty (risk.py, run.py, risk2.py unchanged). Existing
lines' code paths: record.py changes only the default gate of a SHADOW line missing from `gr` (run() always sets it)
and a docstring; sources.py only the printed count and version; nothing else of the ten lines or 'risk'.

### Plant table (recheck): 17 of 20 caught
Scratch copy /tmp/plant/base2; tests per plant: record / NOT RUN / job plants -> gm_record_risk2_smoke,
gm_record_smoke, gm_frozen_checks_smoke; site -> gm_site_smoke. NOTE: any change to a payload file (record.py,
sources.py, the two smokes, frozen_store.py) is also caught by the job smoke's "payload = tree" check; the table names
the specific check that caught the fault.

| id | fault | result (specific catcher) |
|---|---|---|
| R5 | d5_evaluate without 'risk2' | caught (D5 list check) |
| R9 | SHADOW order swapped | caught (order check) |
| R17 | D6 path drops 'risk2' | caught (D6 path check, M10) |
| S5 | worst month from the book column | caught (node render) |
| N4 | "ALL TESTS PASSED" with failures when anything not run | caught (final-line check) |
| N5 | T2 never asserted | caught (source check "asserted behind the three-state gate") |
| N6 | T9 always returns | caught (same) |
| N7 | T2 failure turned into skip | caught (same) |
| N8 | T6 real half always NOT RUN | caught (T6 invented-files check) |
| F1 | WRONG reported as NOT RUN | caught (gate check) |
| F2 | converted file accepted without its sha256 | caught (WRONG .xls check) |
| F3 | digest / file list ignored | caught (WRONG digest check) |
| F4 | missing file not ABSENT | caught (ABSENT check) |
| F5 | run_tests prints "ALL TESTS PASSED" unconditionally | caught (final-line source check) |
| J1 | job accepts counts other than 222 / 17 | caught |
| J2 | job ignores NOT RUN | caught |
| J3 | job prints the captured test output | MISSED (real run_checks never executed: SHOULD R1) |
| J4 | temporary folder kept | caught |
| J5 | builder --check always PASS | MISSED (the smoke trusts --check; I ran the real --check: PASS, and sha256 equals the lead's) |
| J6 | exception message printed on STOP | MISSED (exception path untested: SHOULD R1) |

### SHOULD (recheck; none blocks the queue or the merge)
- R1. The job smoke never runs the real `run_checks` nor an exception inside the job: add one invented-store case
  with a fake test module that prints a sentinel and one that raises with a sentinel in its message; assert neither
  sentinel reaches `out`. (Plants J3, J6.)
- R2. `--check` is the only guard that payload = tree; add a test that changes one payload byte in a copy and expects
  `--check` to exit 1 (plant J5).

### In plain words
1. The three "frozen store" tests now say NOT RUN when the store is missing, FAIL when a store is there but wrong,
   and run normally only on the right store.
2. The one-off PC job that runs them on your PC's store prints only names, pass/fail and counts, never data, and
   cleans up after itself.
3. The referee's other points (count 14, the D6 test, the site sentence) are done.
4. 17 of my 20 new planted faults were caught; the three misses are in test coverage of the PC job, not in its code.
5. Next: queue the PC job, then the two full test runs, the dry run, and the merge.
