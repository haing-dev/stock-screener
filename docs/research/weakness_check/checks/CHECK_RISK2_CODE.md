APPROVED WITH CORRECTIONS

# Independent code check: risk version gm-3.1.0-risk2 (entry item 13 step 3; ADDENDUM 2026-12-21)

Checker: a separate Opus agent, 2026-12-22. I did not propose, referee or build this version. I worked in my own clone
of haing-dev/stock-screener at bc8e8af (origin/main HEAD; the build is a8703bd + bb28ee7, nothing under tools/gm_risk,
the two jobs, tests/gm_risk2_smoke.py or tests/run_tests.py changed after bb28ee7). Two extra worktrees: a8703bd~1
(0cf5527) and HEAD. For tests that need real free inputs I copied the store restored from macro-data 264d0a2
(`cache/`, 894 files). That is NOT the registered 239-file store: 67 Yahoo files differ, and the licensed MSCI file and
one RBI file are missing.

Specification read in full: gm/CHANGES.md entry "risk version gm-3.1.0-risk2" (items 1-14) and its ADDENDUM 2026-12-21;
REFEREE_RISK2_NO_CEILING.md (review and ADDENDUM RULING); RISK_RUN_REPORT.txt, candidate_net_2011-01_2026-09.csv,
INPUT_MANIFEST_2026-12-10.txt, FREEZE_2026-11-28.json, engine_ref.json, tools/bbgq/build_engine.py (conversion),
tools/bbgq/lib/gm_engine.py, the first package's CHECK_RISK_CODE.md and CHECK_RISK_RUN.md, and the PC runner
(tools/wrdsq/runner/wrds_watch.ps1, local jobs section).

Code checked: tools/gm_risk/risk2.py, tools/gm_risk/inputs2.py, tools/gm_risk/build_risk2_job.py,
tools/bbgq/jobs/gm_risk2_v1.py (sha256 f32b44950387b79d5ed65395b557cfa5fd935524184304fc2ad0a4bad2bf700e, as expected),
tools/bbgq/jobs/gm_risk2_gate_a_v1.py (a9a0d9c9f38c11fda8fce3738fcbfdc315b883d882a1d157283a24239aba7a5b, as expected),
tests/gm_risk2_smoke.py, the hook in tests/run_tests.py, and the gate log build_gates_cloud_2026-12-21.txt.

Hard rule kept (entry item 3, addendum item 3). I computed NO return, cost, risk or other performance figure of RISK2
on real data. RISK2 ran on real-sized data only in the truncation test (gate (b)) and in one structural check. Both
are positions-only, and I read them only as PASS / FAIL, cell counts and the count of F1's floored market-months. The
job's deciding logic ran on invented data only (the synthetic panel of run.py `synth`). The reproduction books
(incumbent, gm-3.0.0-risk, F1 alone, F3 alone) ran on the restored cache once, to test the real-sized code path. A
guard made any RISK2 run raise an error. Their figures are not in this file, only the gate's PASS / FAIL per figure
(they do not match on this cache, as expected). Every number of a book in this file comes from invented data, except
the 2026-12-10 figures copied from the report.

Scratch (not in the repo): /home/claude/agents/risk2_checker/scratch/ (tools/plant.py + plants.json + plants/*.log,
tools/mytest.py, tools/cmp.py, tools/inputs_cases.py, tools/layout_test.py, tools/realpath_test.py,
tools/struct_check.py, tools/trialrows.py, tools/trials_missing.py, tools/fake_pc.sh, suite_*.log, smoke_full_head.log).
Tokens used by this check: about 0.6M (estimate).

## Verdict

APPROVED WITH CORRECTIONS. RISK2's definition, the input check, the reproduction gate, the deciding block, the
decision letters, the GATE R file and the trial rows do what the entry and the addendum say. I found no error that
would make the deciding job print a wrong decision. There are two MUST items:
- M1 is in the gate (a) PC job. It accepts differences that the addendum says must be 0.
- M2 is a preflight check that keeps a missing or wrong trial log on the PC from using up the one repeat that 8 (g)
  allows.

Queue order after the corrections:
1. The lead applies M1 and M2 and re-runs tests/gm_risk2_smoke.py.
2. A short recheck of the diff (a new agent or me) confirms the two new sha256 values.
3. gm_risk2_gate_a_v1 is queued and its report committed.
4. gm_risk2_v1 is queued.

The SHOULD items are recommended. Applying any of them to gm_risk2_v1.py changes its sha256, so it falls under the
same recheck. If the lead declines M2 (see its text), the current gm_risk2_v1.py (f32b4495...) may be queued
unchanged once gate (a) passes after M1.


QUEUE STATUS OF THE TWO PC JOBS AS THEY STAND (sha256 re-checked on origin/main f7571db):
- tools/bbgq/jobs/gm_risk2_gate_a_v1.py, a9a0d9c9f38c11fda8fce3738fcbfdc315b883d882a1d157283a24239aba7a5b: NOT to be
  queued as it is (M1).
- tools/bbgq/jobs/gm_risk2_v1.py, f32b44950387b79d5ed65395b557cfa5fd935524184304fc2ad0a4bad2bf700e: approved as code.
  Queue it only after gate (a) has passed with the M1-corrected job and its report is committed, and either after M2
  is applied and rechecked, or as it is if the lead declines M2 under the condition written in M2.

## Findings by item of the brief

### 1. RISK2's definition (entry item 1)

- risk2.py builds RISK2 = `CF.variant(A1_INCUMBENT, name="gm-3.1.0-risk2", vol_floor=deepcopy(RK.VOL_FLOOR),
  gross_weights=deepcopy(RK.GROSS_WEIGHTS))`. There is no cost_ceiling key. I checked that RISK2 equals RISK_CANDIDATE
  without its cost_ceiling key, renamed (dict equality). Its config hash is 3c0890a465. `check_definition()` returns
  []. The F1 / F3 objects are equal to risk.py's, and they are deep copies.
- risk.py and run.py are byte-identical at a8703bd~1, bb28ee7 and HEAD (5b99b67f...e0b5 and 51ca76ce...f5c0). Nothing
  under gm/ except gm/CHANGES.md changed between a8703bd~1 and HEAD. tools/gm_live and every workflow are unchanged by
  the build (a8703bd~1..bb28ee7). The one later workflow, .github/workflows/forecast_dry.yml, is Part 4's (bc8e8af),
  not the build's. tools/bbgq/lib, engine_ref.json, the freeze record, the manifest, tests/gm_sources_smoke.py and
  tests/gm_store_smoke.py are unchanged. `build_risk2_job.py --check` gives PASS for both jobs: the payloads are the
  repository files byte for byte.
- The wrappers are risk.py's own. The job imports risk.py from its payload and checks its sha256 twice, after writing
  and after importing. `run_books` installs the wrappers around each call and checks they are removed. Structural
  check on the restored cache, sealed design run, positions only:
  - RISK2's v*, v and F1 floor mask equal F1 alone's cell for cell (0 cells differ). The F1 mask also equals
    gm-3.0.0-risk's. RISK2 floors 729 market-months to 2010-12, the same count as the builder's log.
  - The F2 mask is all False and f2_h is None.
  - RISK2's positions after the per-market cap equal F1 alone's (0 cells differ). The final positions differ only in
    months where the 5x limit binds in one of the two books. So F3's weights act through the limit only.
  - After the wrapped runs, gm.vol.estimate, gm.book.family_positions / trend_signal / run / cap_positions and
    gm.signals.x1_seasonal are the original objects again (identity check).
- I found no path by which F2 or another key enters: `Job.configs()` returns `R2.RISK2` itself, and `check_definition`
  compares every key with A1_INCUMBENT. The job prints the hash before any input is built. But the job does not
  compare the hash with the registered 3c0890a465, and it does not repeat the definition check just before the RISK2
  runs (S2; plant P03 shows why).

### 2. Input check (addendum item 1 (a)-(g))

- The order is (a) to (g). Each STOP raises `InputStop` before `build_inputs`, and the job maps it to "entry item 8
  (b), closed 'not run: registered inputs not available'". The builder tests each STOP once. I added 12 cases of my
  own on an invented store that has the 239 registered NAMES (invented bytes) and 17 recorded conversions
  (tools/inputs_cases.py):

| case | result |
|---|---|
| clean store, 17 recorded conversions | PASS exact 222, converted 17 |
| a file name in upper case on disk (the Windows case-insensitive situation) | STOP (e) |
| a renamed file | STOP (e) |
| a research file moved under raw/research/ (raw/ prefix mapping) | STOP (e) |
| a research file moved under raw/ | STOP (e) |
| a converted file changed after shipping | STOP (f) |
| an extra file in a research subfolder | STOP (e) |
| the original .xls bytes on disk (an exact file) | PASS exact 223, converted 16 |
| extra files outside raw/ and research/ | PASS (outside the addendum's scope) |
| the zip holds other member bytes (only inputs_manifest.json is read) | PASS (as written) |
| a .csv added to the zip's converted list, bytes exact | PASS (exact wins; harmless) |
| a TAMPERED zip record: a converted file replaced AND its 'sha256' in the zip record changed to match | PASS: not caught |

- The last row is a property of addendum item 1 (f) as written. Step (c) ties only `original_sha256` to the freeze
  record. The 'sha256' of the shipped bytes is not pinned anywhere, because the xlsx conversion is not byte-stable. The
  reproduction gate is the registered backstop. S8 adds a cheap cross-check between the two PC reports.
- `inputs2.original_digest` equals `gm_engine.original_digest` (tested on the invented store). Over the 239 manifest
  lines with the raw/ mapping it gives 378d65b0...4414, the freeze's `free_inputs_original_digest`, and the file set
  equals engine_ref.json "inputs".
- Copy into the first run's layout: `check_store` copies raw/x to <tmp>/store/raw/x and research/x to
  <tmp>/store/raw/research/x, and compares each copy with a second read of its source (S3: better to compare with the
  hash that step (f) accepted). Layout test (tools/layout_test.py) on the restored cache, with a fake manifest of the
  cache's own bytes passed through the job's test hooks:
  - the job's copy holds 894 of 894 files;
  - `run.build_inputs(copy)` and `run.build_inputs(cache/macro/raw)` give the same R, D, S.E, S.C, S.V and NYSE days
    in both the design and the live form (0 cells differ);
  - `agree` is all 0;
  - the 65 panel columns pass `check_names` for all five configs.
  So build_inputs reads only the copy:
  - P.RAW and P.RD point at the copy;
  - BBG.PATH points at a file that cannot exist in the copy, because only listed files are copied and a research
    subfolder is a STOP (e);
  - `gm_engine.setup(None)` adds no A1 panel cells;
  - the design inputs are cut at the seal and the live inputs are uncut (run.py, unchanged).
  The only other file gm reads is lib\gm\data (RBI), which the job checks against engine_ref.json's gm_data hashes.
- Neither job calls `run.check_manifest` or `gm_engine.ensure_free_inputs` (only the comments mention them). The gate
  (a) job reads work\free in place and does not write to it. I found no write in gm/ outside `__main__` blocks.

### 3. Reproduction gate (entry item 5, addendum item 6)

- The 22 figures in REF are the report's and the RESULT paragraph's. I read them myself; the table is at the end. The
  smoke test also re-reads them with regular expressions. The 2011-2026 Sharpe values printed beside (not gating) are
  the report's: 0.373, 0.315, 0.381, 0.346.
- The tolerances are as registered:
  - every figure is compared as the string formatted to the report's printed digits;
  - (i) is compared with its market and month;
  - the csv is compared month by month within 1e-8 over the union of months: a missing or extra month fails, and a
    month set on one side only fails;
  - the reference csv is carried in the payload with sha256 7582128610d1...0bf4, checked.
  The 1975-2010 Sharpe uses gm.stats.sharpe (ddof 1, as the report's era statistics and paired_sr_test use; with ddof 0
  1.4292 would print 1.428).
- Any failure raises Stop before any RISK2 run, under item 8 (c). Plants P09-P12 below show it. Real-sized code path
  (tools/realpath_test.py): on the restored cache the eight reproduction books ran, and the gate FAILED (10 of 23; the
  1975-1989 figures reproduce, the 1990-2010 and 2011-2026 ones do not, as the 67 different Yahoo files predict). The
  job stopped with "entry item 8 (c)". No RISK2 book was run (guarded), nothing was written to results\, and the
  temporary folder was removed.
- The reproduction books are not written to trials: `trial_rows` builds the two RISK2 rows only.

### 4. The deciding run (entry item 6)

- The measures and the decision come from run.py's own functions (byte-identical): largest_loss, limit_share with
  RISK2's own capture record (RISK2's F3 weights), cost_per_risk, decide. RETURN is
  `ST.paired_sr_test(incumbent net, RISK2 net, n=10000, block=6, seed=CF.TEST_SEED)` on the design months of the
  sealed runs. NI_MARGIN is -0.10, strict. H2 and H3 (also at 10% volatility) are printed and do not gate. The five
  largest losses of each book are printed.
- My independent recomputation on invented data (tools/mytest.py, synthetic panel, clean job), each compared with the
  job's printed line:
  - RETURN = my own `paired_sr_test` call with the registered arguments (n, dSR, lb95, p equal to 4 decimals);
  - (ii) for both eras = my own computation from RISK2's capture record with RISK2's weights (equal to 4 decimals);
  - the GATE R csv = RISK2's seal=None net 2011-01..2026-09 (189 months, within 1e-10);
  - two trial rows with family 'risk';
  - the rows printed for the lead equal the last two lines that run.py append_trials wrote to the temporary copy, byte
    for byte. Appending them to a copy of gm/trials.csv leaves the book / pod digest at 6c3d104e... (103 rows).
- Letters: the builder's 19 cases pass. My 10 extra cases (tools: inline) also give the registered letter:

| case | letter |
|---|---|
| (ii) incumbent 0 and RISK2 nan | f |
| (ii) incumbent 0, RISK2 higher (counts as held) | d |
| both eras with incumbent 0 | d |
| identical flag while (i) ties | g |
| RISK fails and lb95 nan | f |
| lb95 just above -0.10 | d |
| lb95 exactly -0.10 with dSR > 0 | e |
| (iii) nan and RETURN identical | g |
| empty series (n 0, all nan) | g |
| (i) -0.0 against 0.0 | f |

  The 'g' cases (n != 432, an identical series, a crash after RISK2 started) take precedence over d / e / f, as 8 (g)
  reads.
- Nothing is printed as a test of RISK2 against gm-3.0.0-risk: the package's measures appear only as "old: ..."
  beside each line. The running count 13 is printed at the start, in every STOP path and at the end.
- The plain summary: see S6. It can say more than the measure shows, and for 'e' it can contradict its own figure.

### 5. Licence and privacy of the report

- The report prints statistics, counts, market names and months, hashes, and the step lines of the input check (file
  names, plus sha256 for the 17 converted files and for any file that differs). It prints no series value. The
  licensed MSCI file is copied only into the temporary folder and removed with it; its values are never printed.
- The GATE R csv holds RISK2's own monthly net return and nothing else (checked above). gm's console output is
  discarded unread. On a crash the report shows only the exception type and code frames, with numbers scrubbed.
- One caveat: if the runner kills the job (150-minute timeout) the `finally` block does not run, and the temporary
  folder, with a copy of the store including the licensed file, stays in %TEMP% on the PC. Nothing leaves the PC. I
  estimate the runtime at under 10 minutes (first run: 104 s; my restored-cache run up to the gate: 198 s on a busy
  2-core machine), so this is unlikely.

### 6. Gate (a) PC job

- It runs no risk configuration: `gm_engine.run` covers BASE and CANDIDATE only, and "keys off" is True for both. It
  runs once unwrapped and once wrapped, and compares the wrapped fingerprint with engine_ref.json and with the
  unwrapped one. It does not rewrite the store (no ensure_free_inputs) and stops by the same input check. Fake-PC runs
  (tools/fake_pc.sh): with no zip it stops at (b); with an edited lib\gm\book.py it stops before the input check.
- M1: the verdict uses gm_engine.compare's tolerances (1e-8 book, 1e-6 positions and statistics), not "difference 0".
- S1: an edited lib\gm_engine.py or lib\gm\data file is not stopped before the engine runs.

### 7. Build gates of entry item 2 as the addendum reads them

- (a) Cloud form: logged, and I re-ran it in `--full`: wrapped = unwrapped, 24 of 24 items identical. Against
  engine_ref.json 1 of 24 items pass on this cache, wrapped and unwrapped alike, as the log says. PC form: see 6 and
  M1.
- (b) I re-ran the truncation test with RISK2's keys on, on the restored cache: 8 of 8 cut dates PASS, 9 stages, 0
  differing stages end to end and stage alone. The cell counts compared at each date are identical to the builder's
  log (97,271 ... 296,105), and F1 floors 729 market-months, as logged. `tests/gm_risk2_smoke.py --full` at HEAD with
  the restored cache: 100 passed, 0 failed (1,423 s).
- (c) HOLDS as addendum item 4 reads it: the same named D4 / D5 tests fail at a8703bd~1 and at HEAD, with the same lines, on both input forms. The table is below.

### 8. Runner fit on the PC

- The runner (wrds_watch.ps1, local jobs) starts `py -3 -u <job>` with working directory local\, PYTHONPATH
  local\lib;local\pylib, BBG_WORK=local\work and a 150-minute limit. The job:
  - takes local = cwd, lib = local\lib, work = BBG_WORK (else local\work), results = RESULTS_DIR (else
    local\results);
  - writes its payload to %TEMP%\gm_risk2_*\pkg and imports tools.gm_risk from there (first on sys.path);
  - imports from lib\ only gm (checked against the freeze AND engine_ref.json, plus gm\data against engine_ref.json),
    gm_engine.py and diag_a2.py (both checked against the freeze lib pins). Nothing else is imported from lib on the
    job's path (run.py's holdout / repairs2 imports sit in functions the job does not call).
- Python, numpy, pandas and scipy versions are printed beside "first risk run (2026-12-10): not recorded" and beside
  engine_ref.json's versions, labelled as such (addendum item 5).
- If lib\gm differs from the freeze (book.py edited), the job prints "STOP: not the registered engine ... nothing run".
  A changed gm\data file, gm_engine.py or freeze record also stops it (fake-PC runs, tools/fake_pc.sh). It ran under
  `python -I` with only the cwd layout.
- Temporary folders are removed in `finally` (checked after STOP paths and after full synthetic runs).
- A partial failure can leave something behind: if the job stops after the GATE R csv is written (the trial-row step),
  the csv stays in results\ beside a report that says 8 (g) (S7, and M2 for the likely cause).
- Memory is small (ten books of about 800 x 65). Runtime is well under the 150-minute limit.

## Corrections

**M1 (MUST, before gm_risk2_gate_a_v1 is queued). Gate (a) must require difference 0.** Addendum item 2: "24 of 24
reference cells against engine_ref.json, difference 0". The job counts an item as passing when `r["pass"]`, which is
gm_engine.compare's tolerance test (`maxdiff <= 1e-8` for book returns, `<= 1e-6` for positions, volatility, signals and
statistics).
- Demonstration: I added invented offsets to a copy of engine_ref.json's own fingerprint (+5e-9 to every book-year sum,
  +5e-7 to every position sum) and ran `GE.compare(copy, engine_ref)`. Result: 24 of 24 items "pass", 4 of them with a
  nonzero difference. With such a store the job would print "GATE (a) PASS".
- Fix in tools/bbgq/jobs/gm_risk2_gate_a_v1.py:
  - after `rows = GE.compare(fp1, ref)`, count an item as passing only when
    `r["missing"] == 0 and r["maxdiff"] == 0.0`;
  - print PASS / FAIL per item by that rule;
  - say "difference 0" in the GATE line: `npass = sum(1 for r in rows if r["missing"] == 0 and r["maxdiff"] == 0.0)`;
  - keep `ok = npass == len(rows) == 24 and nsame == len(rows0)`.
- Add a smoke case that feeds the counting function a row with maxdiff 1e-12 and expects FAIL. This changes only the
  gate job, not the deciding job.

**M2 (MUST, before gm_risk2_v1 is queued; or the lead declines it in writing). Check the trial log BEFORE any input is
built.** The job reads lib\gm\trials.csv only in `trial_rows`. That comes after RISK2's decision, the reported lines,
the 2011-2026 lines and the GATE R csv are printed or written. A missing or unreadable lib\gm\trials.csv, or a crash
there, ends the job as "STOP after RISK2's run started ... entry item 8 (g)". Item 8 (g) allows ONE repeat, and a
second error closes the entry "not run cleanly". So a missing file on the PC would use up the only repeat. The file
is not pinned by the gm code hashes (.py only).
- Demonstration (invented data, tools/trials_missing.py): the clean synthetic job with lib\gm lacking trials.csv
  printed "DECISION ... CONSEQUENCE 8f", wrote the GATE R csv, then printed "STOP after RISK2's run started ... entry
  item 8 (g)". The csv was left in results\.
- Fix in gm_risk2_v1.py `check_engine`:
  - stop (Stop, "not the registered engine ...") unless `os.path.join(gm_dir, "trials.csv")` exists and
    `diag_a2.trial_rows_digest(path)[:2] == (freeze["trial_log"]["digest"], freeze["trial_log"]["book_pod_rows"])`;
  - in `trial_rows`, also require `before == (freeze digest, 103)` and stop with 8 (g) wording otherwise (it cannot
    then fail for a reason that was checkable earlier).
  The same preflight line can go in the gate (a) job, so the PC's trial log is seen before the deciding job is queued.
- The lead may decline M2 only if the gate (a) job's report (or a stdlib-only one-line job) shows lib\gm\trials.csv
  present with the freeze's book / pod digest before gm_risk2_v1 is queued. The risk is then the same.

**S1 (SHOULD) Gate (a) job: pin what computes its verdict.** It checks lib\gm\*.py against engine_ref.json but not
lib\gm_engine.py, whose run / fingerprint / compare produce the verdict, nor lib\gm\data.
- Demonstration (fake_pc.sh): with "# x" appended to lib\gm_engine.py, or a byte added to the gm\data csv, the job
  passes its pre-checks and reaches the input check. The deciding job stops on both.
- Fix: compare sha256(lib\gm_engine.py) with `freeze["lib_sha256_existing"]["gm_engine.py"]` and
  `GE.gm_data_hashes()` with `ref["code"]["gm_data_sha256"]`, and stop before the input check.

**S2 (SHOULD) Pin RISK2's config hash in the deciding job and re-check the definition just before RISK2 runs.**
- Add `RISK2_HASH = "3c0890a465"`. In `print_configs` stop unless `CF.cfg_hash(R2.RISK2) == RISK2_HASH`. Right before
  `self.run_books(..., (R2L,))` repeat `R2.check_definition()` and the hash comparison.
- Plant P03 shows the gap: a risk2.py that adds the cost_ceiling key AND blinds `check_definition`, with the payload
  regenerated, ran RISK2 with F2 to a decision letter. Only the smoke test's own config checks caught it. The PC job
  would not stop.

**S3 (SHOULD) Verify each store copy against the hash that step (f) accepted.**
- `inputs2.check` could return `{"files": ..., "sha": {rel: manifest sha for exact files, zip 'sha256' for converted
  ones}}`, and `check_store` would compare `sha_file(dst)` with it, instead of with a second read of the source. Today a
  source changed between the check and the copy would be copied and "verified". The risk is low on the user's own PC.

**S4 (SHOULD) Tests that pin the deciding computations.** Plants P13 (RETURN with block = 12), P14 ((ii) of RISK2
measured with the incumbent's weights) and P15 (the GATE R csv written from 'gross') all pass tests/gm_risk2_smoke.py
(87 / 87). My end-to-end check caught all three.
- Fix: in part_job, recompute on the synthetic run:
  - `paired_sr_test(n=10000, block=6, seed=TEST_SEED)` and compare with the RETURN line;
  - (ii) from RISK2's capture record with RISK2's weights, compared with the (ii) lines;
  - the GATE R csv compared with RISK2's seal=None net.
  tools/mytest.py in my scratch does exactly this. The run check (item 7) recomputes the deciding numbers anyway.

**S5 (SHOULD) Name the consequence on every STOP.**
- A STOP for "design inputs and uncut inputs disagree", and a crash during the inputs or reproduction phase, print
  "STOP during ..., before any RISK2 book was run" without a letter.
- Item 8 (c) ("the reproduction gate fails ... the cause is found; ... ONE repeat") is the nearest registered case. Say
  so in the line, so that the lead does not have to judge it later.

**S6 (SHOULD) Plain summary: say no more than the measures show.**
- For 'e', `plain()` says the version "earned less per unit of risk on 1975-2010 than the main book by more than the
  allowed 0.10 (Sharpe difference X)". With dSR -0.030 and lb95 -0.12 it prints exactly that, which contradicts its own
  figure. When RETURN cannot be computed it prints "(Sharpe difference nan)" (demonstrated on invented values).
- For 'd' it says the version "made the book's single worst losses smaller, let the 5x limit bind less often" without
  "on 1975-2010 data" or "expected by construction, not evidence" (entry item 6).
- Fix: print the registered label (A or B) word for word. Then, in plain words, give what the measures show: "on
  1975-2010 data the lower 95% bound of the Sharpe difference was L (point estimate D); the rule is that L must be above
  -0.10", or "RETURN could not be computed". Add one sentence: "(i) and (ii) are checks that the rules work as built,
  not evidence".
- Label B's own words are registered and stay as they are.

**S7 (SHOULD) The GATE R csv in results\.**
- Write it to the temporary folder and move it to results\ only after the trial rows succeed. Or delete it in the STOP
  path when the stop comes after it was written.
- Add the run's UTC start time to its name, so that a repeat under 8 (g) cannot overwrite the first run's file. 8 (g):
  "both kept".

**S8 (SHOULD, procedural) Cross-check the zip record between the two PC reports.**
- Both jobs print the zip's sha256 and the sha256 of each of the 17 converted files. The run check (CHECK_RISK2_RUN.md)
  should confirm that gm_risk2_v1's lines equal gm_risk2_gate_a_v1's.
- This partly closes the one input-check case that passes by design: a replaced zip record whose converted files match
  it (section 2).

**S9 (SHOULD, test wording) tests/gm_risk2_smoke.py `_gm_untouched`.**
- The check is labelled "no change under gm/ since the registration commit", but it runs only
  `git status --porcelain -- gm`, which sees uncommitted changes. It also returns True when git fails.
- Fix: `git diff --quiet <registration commit> HEAD -- gm ':!gm/CHANGES.md'`, and FAIL when git is unavailable.

## Planted defects

Each plant was applied to a scratch worktree at HEAD (payloads regenerated where the plant is in a payload file, so
that the defect reaches the job). Three checks were then run:
- the builder's tests/gm_risk2_smoke.py (invented data);
- my end-to-end check against the clean job's figures and csv (tools/mytest.py + cmp.py, invented data: the way the PC
  run meets the 2026-12-10 report);
- where noted, the job's own stops.

| # | plant | builder's smoke | job itself / my e2e | caught |
|---|---|---|---|---|
| P01 | risk2.py: RISK2 gets cost_ceiling (F2 enters) | 5 FAIL + crash | job STOPs at the definition check (no RISK2 run) | yes |
| P02 | risk2.py: F1 ratio 0.4 in RISK2's copy | 5 FAIL + crash | job STOPs at the definition check | yes |
| P03 | P01 + check_definition blinded to cost_ceiling | 4 FAIL (independent config checks) | job runs RISK2 with F2 to a letter (S2) | yes (smoke only) |
| P04 | inputs2 (f): converted file accepted without the zip's sha256 | 1 FAIL | - | yes |
| P05 | inputs2 (e): files not listed ignored | 1 FAIL | - | yes |
| P06 | inputs2 (c): original digest not compared | 1 FAIL | - | yes |
| P07 | inputs2 (d): original_sha256 not compared | 1 FAIL | - | yes |
| P08 | inputs2 (a): manifest sha256 not compared | 1 FAIL | - | yes |
| P09 | job: csv tolerance 1e-6 instead of 1e-8 | 1 FAIL | - | yes |
| P10 | job: one 2026-12-10 figure wrong in REF (0.0079 -> 0.0097) | 1 FAIL (figures re-read from the report) | - | yes |
| P11 | job: reproduction gate never stops | 3 FAIL | - | yes |
| P12 | job: RISK2 books run before the gate | 3 FAIL | - | yes |
| P13 | job: RETURN with block = 12 | 0 FAIL | e2e: RETURN line differs | smoke NO, e2e yes (S4) |
| P14 | job: (ii) of RISK2 with the incumbent's weights | 0 FAIL | e2e: (ii) and DECISION lines differ | smoke NO, e2e yes (S4) |
| P15 | job: GATE R csv written from 'gross' | 0 FAIL | e2e: csv differs | smoke NO, e2e yes (S4) |
| P16 | job: trial rows with family 'book' | 1 FAIL | e2e: trial rows differ | yes |
| P17 | job: letter ignores the job's identical-series flag | 1 FAIL | - | yes |
| P18 | job: RISK2 / reproduction books run without the wrappers | smoke crashes (run_tests FAIL) | job STOPs: capture record missing, before any RISK2 run | yes |
| P19 | job: the decision measured on gm-3.0.0-risk's book instead of RISK2's | 1 FAIL | e2e: 6 lines differ | yes |
| P20 | gate (a) job: engine output off by 5e-9 / 5e-7 (invented offsets) | - | the job would print GATE (a) PASS | NO (M1) |
| P21 | store: a converted file and its zip record replaced together | - | input check PASS | NO (by design; S8) |
| P22 | PC lib: gm\book.py edited / gm\data edited / gm_engine.py edited / freeze edited | - | deciding job STOPs in all four; gate (a) job stops on book.py and the freeze, not on gm\data or gm_engine.py | yes / partly (S1) |
| P23 | store: upper-case name, renamed file, file under raw/research/, file under raw/, subfolder file, changed conversion | - | input check STOP (e) or (f) | yes |
| P24 | PC lib\gm\trials.csv missing | - | job reaches the decision, then STOP 8 (g); csv left in results\ | late (M2) |

The builder's smoke caught 16 of the 19 code plants (P01-P19). My end-to-end check caught the other 3. The job's own
stops caught P01, P02, P18, P22 and P23 without any test. Not caught: P20 (M1) and P21 (a design limit of the
addendum, S8). P24 is caught late, at a cost (M2).

## Gate (c): full suite at a8703bd~1 and at HEAD, both input forms

Run in two worktrees of my clone, a8703bd~1 (0cf5527) and HEAD (bc8e8af; no test or code file of the suite changed
after bb28ee7). Each was run without any cache and then with the restored cache copied in. The machine was shared
with other agents' suites, so the times are long.

| commit | input form | checks ok | failing test ids (run_tests check names) | result |
|---|---|---|---|---|
| a8703bd~1 | no cache | 1,265 | gm_sources_smoke T6 "local holidays" | EXIT 1 (2,785 s) |
| HEAD | no cache | 1,266 (+ "gm_risk2 smoke" ok) | gm_sources_smoke T6, same FAIL line and same detail line | EXIT 1 (2,002 s) |
| a8703bd~1 | restored cache | 1,274 | gm_store_smoke T2 "gate on the frozen inputs read through the store"; gm_sources_smoke T9 "map" | EXIT 1 (4,844 s) |
| HEAD | restored cache | 1,274 up to the last section, + "gm_risk2 smoke" ok | gm_store_smoke T2, gm_sources_smoke T9: FAIL lines identical to a8703bd~1 | killed by a server restart during the last section (screens_smoke). I ran that section alone at HEAD with the cache afterwards: SCREENS SMOKE OK |

- The failing tests (tests/gm_sources_smoke.py, tests/gm_store_smoke.py, tools/gm_live) are files the build did not
  change: identical a8703bd~1..HEAD.
- `tests/gm_risk2_smoke.py --full` at HEAD with the cache: 100 passed, 0 failed.
- Gate (c) as addendum item 4 reads it: HOLDS. The failing test ids are the ones the addendum names (no cache: T6;
  cache: T2, T9).
- Item 9 (the live line) still needs ALL TESTS PASSED with no exception.

## The 22 reproduction figures (entry item 5 + addendum item 6), read by me

Sources: RISK_RUN_REPORT.txt (line numbers in docs/research/global_macro/review_2026-12-10/risk_run/RISK_RUN_REPORT.txt)
and gm/CHANGES.md line 1061 (RESULT paragraph of the entry "risk candidate gm-3.0.0-risk"). The job's REF equals all 22.

| # | figure | 2026-12-10 value | source |
|---|---|---|---|
| 1 | incumbent Sharpe 1975-1989 | 1.219 | report line 279 |
| 2 | incumbent Sharpe 1990-2010 | 1.578 | report line 280 |
| 3 | gm-3.0.0-risk Sharpe 1975-1989 | 1.113 | report line 281 ("candidate") |
| 4 | gm-3.0.0-risk Sharpe 1990-2010 | 1.401 | report line 282 |
| 5 | F1 alone Sharpe 1975-1989 | 1.211 | report line 283 |
| 6 | F1 alone Sharpe 1990-2010 | 1.510 | report line 284 |
| 7 | F3 alone Sharpe 1975-1989 | 1.256 | report line 287 |
| 8 | F3 alone Sharpe 1990-2010 | 1.567 | report line 288 |
| 9 | (i) incumbent, market and month | fx_brl 1999-01 -0.09893 | report lines 264-265 |
| 10 | (i) gm-3.0.0-risk, market and month | eq_au_asx 1987-10 -0.04490 | report lines 264, 266 |
| 11 | (ii) incumbent 1975-1989 | 0.2000 | report line 267 |
| 12 | (ii) incumbent 1990-2010 | 0.2619 | report line 268 |
| 13 | (ii) gm-3.0.0-risk 1975-1989 | 0.0778 | report line 267 |
| 14 | (ii) gm-3.0.0-risk 1990-2010 | 0.0079 | report line 268 |
| 15 | (iii) incumbent | 0.10946 | report line 269 |
| 16 | (iii) gm-3.0.0-risk | 0.09541 | report line 269 |
| 17 | RETURN n | 432 | report line 270 |
| 18 | RETURN dSR | -0.1457 | report line 270 |
| 19 | RETURN lb95 | -0.2634 | report line 270 |
| 20 | RETURN p | 0.9574 | report line 270 |
| 21 | incumbent Sharpe 1975-2010 | 1.429 | gm/CHANGES.md line 1061; entry item 5 "i.e. 1.429" (CHECK_RISK_RUN 1.4292) |
| 22 | gm-3.0.0-risk Sharpe 1975-2010 | 1.284 | gm/CHANGES.md line 1061 (CHECK_RISK_RUN 1.2835) |
| + | gm-3.0.0-risk seal=None net 2011-01..2026-09 | 189 months, within 1e-8 | candidate_net_2011-01_2026-09.csv, sha256 7582128610d1...0bf4 (report line 336) |

The entry's item 5 counts 8 + 2 + 4 + 2 + 4 = 20 figures; addendum item 6 adds 21-22. Entry items 5 and 6, the
addendum and the job agree.

Running count of rule changes made after a result: 13 (this check changes no definition).

## In plain words

The new version (the risk rules without the cost limit) is built as registered. It is the first package with the cost
limit taken out, and nothing else changed. The job that will run it on the PC does these things in order:
1. checks that the PC holds exactly the registered data, accepting the 17 converted spreadsheets only when the PC's
   own record says so;
2. re-makes the December results before it touches the new version, and stops if a single figure differs;
3. then decides, as the entry says.

I tried 24 ways of breaking it. The tests or the job caught almost all of them. Two things must be fixed first:
- the small job that checks the engine on the PC would accept tiny differences that the rules say must be zero;
- a missing trial-log file on the PC would only show up after the new version's results were printed, and that would
  use up the one repeat the rules allow.
Nothing about how well the new version does has been measured. That happens only in the PC run.

## RECHECK 2026-12-27 (corrections of 248a5ab, build note 84ba644)

Verdict: **APPROVED.** There is no code MUST. One procedural item, RM1, stands before queuing; it needs no code change.

Scope: I rechecked ONLY the diffs since 537b1d3, in my clone at main 930fee8 (no later commit touches tools/gm_risk,
the risk2 jobs or their tests). I read BUILD_RISK2_CORRECTIONS.md and three diffs: gm_risk2_gate_a_v1 -> v2 and
gm_risk2_v1 -> v2 (outside the PAYLOAD blocks), and tools/gm_risk/inputs2.py 1.0.0 -> 1.0.1. The `desks/` merge and the
D6 changes under tools/gm_live are not part of this recheck. No RISK2 figure was computed on real data: only invented
data and fake PC folders with no store.

**Nothing registered changed.**
- risk.py and run.py are byte-identical: 5b99b67f...e0b5 and 51ca76ce...f5c0. risk2.py is unchanged (3e10c873...f5b2).
- gm/ is untouched except CHANGES.md.
- In gm_risk2_v2.py the following are character-identical to v1 (the diff shows no line of them):
  - REF (the 22 reproduction figures), INFO_LATE, CSV_TOL 1e-8 and N_EXPECTED 432;
  - figures(), csv_compare(), gate_rows() and letter();
  - the measures and the RETURN call in deciding(): paired_sr_test, n 10000, block 6, TEST_SEED, strict NI_MARGIN.
- So the consequences 8d / 8e / 8f / 8g and their conditions are as checked before. RISK2's config hash is 3c0890a465,
  now pinned in the job.
- `build_risk2_job.py --check` gives PASS for both v2 jobs and pins both frozen v1 jobs at their old sha256.
- `tests/gm_risk2_smoke.py` at HEAD: 139 passed, 0 failed.

**M1 (gate (a) v2): CLOSED.**
- `item_pass(r)` = missing == 0 and maxdiff == 0.0. nan and a missing key FAIL. It decides each item line and the
  GATE line. gm_engine.compare's tolerance flag is no longer used.
- `gate_verdict` requires 24 of 24 reference items at difference 0 AND wrapped = unwrapped in 24 of 24.
- My plant (item_pass put back to compare's own flag) is caught by 3 smoke checks, including P20 (offsets of 5e-9 /
  5e-7).

**M2 (deciding v2): CLOSED.**
- `check_engine` stops unless lib\gm\trials.csv exists with the freeze's book / pod digest and 103 rows. This happens
  before the input check, so before any input is built.
- `trial_rows` checks the copy again, with 8 (g) wording.
- Fake PC folder without lib\gm\trials.csv: "TRIAL LOG PREFLIGHT ... not found | FAIL", then STOP before INPUT CHECK
  (a). With the file present: PREFLIGHT PASS (6c3d104e..., 103 rows), then STOP at input step (b) (no zip), 8 (b). The
  gate (a) v2 job prints the same preflight line.
- Plants caught: preflight blinded (1 FAIL); re-check at the trial-row step removed (1 FAIL).

**S items: all applied, none declined.**
- S1: the gate (a) job pins lib\gm_engine.py to the freeze and gm\data to engine_ref.json, and stops before the input
  check otherwise.
- S2: the hash is pinned; `recheck_risk2()` runs right before the RISK2 books run. My plant removing the hash stop is
  caught.
- S3: each copy is compared with the sha256 that input step (f) accepted.
- S4: independent recomputation tests. My plants P13 (block 12), P14 ((ii) with the incumbent's weights) and P15 (GATE R
  csv from gross), each applied to gm_risk2_v2.py, are each caught (2 FAIL each).
- S5: every STOP names a consequence. Where the entry names none, the job prints the nearest case and leaves the
  counting to the lead and the run check, which is right.
- S6: the plain summary gives the label word for word plus the printed measures only.
- S7: the GATE R file goes to the temporary folder first and is moved after the trial rows. Its name carries the UTC
  start time; an existing file means STOP 8 (g). The registered repository path (GATE_R_REPO) is unchanged.
- S8: the input record digest is printed by both jobs.
- S9: the git-diff based test. Its two extra exclusions are reasonable: gm/trials.csv may only grow, and gm/site_data
  is read by neither the engine nor the freeze.

**Plants of this recheck:** 7 of 7 caught by tests/gm_risk2_smoke.py (M1, M2 preflight, M2 trial-step re-check, P13,
P14, P15, S2 hash pin).

**Job names (RM1, procedural, before queuing).**
- The ADDENDUM 2026-12-21 names the jobs literally: item 1 "gm_risk2_v1 and gm_risk2_gate_a_v1"; item 2 "the PC job
  tools/bbgq/jobs/gm_risk2_gate_a_v1.py". The v2 names therefore do not match the registered text, although they are
  the same jobs with this check's corrections.
- Entry items 1-14 name no job file. The GATE R repository path of item 6 is unchanged.
- Before queuing, the lead appends a one-line note under the entry that gm_risk2_gate_a_v2 / gm_risk2_v2 stand for the
  addendum's v1 names, and that the v1 files are never queued. The note changes no definition and does not count.

**The two jobs:**

| job | sha256 | may be queued as it is? |
|---|---|---|
| tools/bbgq/jobs/gm_risk2_gate_a_v2.py | 2f628e64cf1ceb6322db22898dc7f9a9b467d7c0dff0e73ddb0dc2c46474eac5 | YES, FIRST (after the RM1 note) |
| tools/bbgq/jobs/gm_risk2_v2.py | ecabee5ecab992ddcc71aefae9c260a72559107fd3e1a989f75651acb9900d56 | YES, SECOND: only after the gate (a) v2 report shows GATE (a) PASS and TRIAL LOG PREFLIGHT PASS and is committed |

The v1 files (a9a0d9c9..., f32b4495...) are never queued. When queuing, read each written job back and compare its
sha256 with the table above.

In plain words: the two must-fixes and all nine smaller items are done correctly. Nothing that decides the outcome
changed. The engine check now demands an exact match, and the deciding job now checks the trial log before it starts.
The corrected jobs have new names, so the lead should add a one-line note saying they replace the old ones. Then the
engine check runs on the PC first, and the deciding job runs after it passes.
