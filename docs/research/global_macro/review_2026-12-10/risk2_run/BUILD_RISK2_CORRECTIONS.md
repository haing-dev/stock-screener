# risk2 build: corrections of the independent code check (CHECK_RISK2_CODE.md, commit 537b1d3)

Builder: a separate Opus agent, 2026-12-23. I did not propose, referee or check gm-3.1.0-risk2. Clone of
haing-dev/stock-screener at baa02a5. Entry: gm/CHANGES.md "risk version gm-3.1.0-risk2" (items 1-14) and its
ADDENDUM 2026-12-21, read as binding and not edited. No RISK2 figure on real data was computed, printed or saved: every
new test uses invented data; on the restored cache only `tests/gm_risk2_smoke.py --full` ran (gate (a) on BASE /
CANDIDATE only, gate (b) truncation on positions, PASS / FAIL and cell counts). Nothing was queued on the PC and no
workflow was started.

## The jobs to queue: v2 (the v1 files stay, never queued)

| job (report = local\results\<name>.txt) | sha256 | replaces |
|---|---|---|
| tools/bbgq/jobs/gm_risk2_gate_a_v2.py | 2f628e64cf1ceb6322db22898dc7f9a9b467d7c0dff0e73ddb0dc2c46474eac5 | gm_risk2_gate_a_v1.py (a9a0d9c9...7a5b) |
| tools/bbgq/jobs/gm_risk2_v2.py | ecabee5ecab992ddcc71aefae9c260a72559107fd3e1a989f75651acb9900d56 | gm_risk2_v1.py (f32b4495...700e) |

- gm_risk2_gate_a_v1.py and gm_risk2_v1.py are unchanged in the repository, byte for byte as the code check read them.
  They must NEVER be queued. `python3 tools/gm_risk/build_risk2_job.py --check` pins their sha256 (list FROZEN) and
  no longer regenerates them. Their payloads carry inputs2.py 1.0.0, not the repository's 1.0.1.
- Names in the registered texts. The ADDENDUM 2026-12-21 names the jobs literally: item 1 "both PC jobs, gm_risk2_v1 and
  gm_risk2_gate_a_v1"; item 2 "the PC job tools/bbgq/jobs/gm_risk2_gate_a_v1.py: 24 of 24 ... difference 0 ... That job
  passes, and its report is committed, BEFORE the deciding job is queued". The referee's rulings (R2, C1, C3) and the
  check's queue order also use the v1 names. I did not edit these texts. The v2 jobs are the same jobs with the check's
  corrections, under new names because the content changed: gm_risk2_gate_a_v2 stands for "gm_risk2_gate_a_v1" in
  addendum items 1-2 and R2, and gm_risk2_v2 stands for "gm_risk2_v1" in addendum items 1, 6 and C1 / C3. Their
  reports are local\results\gm_risk2_gate_a_v2.txt and gm_risk2_v2.txt. The lead decides whether this mapping needs a
  note under the entry. I make no claim that it does or does not.
- Entry item 6 names the GATE R file's repository path literally:
  docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv. That path is unchanged
  (GATE_R_REPO). S7 changes only the name of the file on the PC: results\gm_risk2_v2_risk2_net_2011-01_2026-09_<UTC
  start>.csv. The lead commits it under the registered repository name, and the committed file must have the sha256
  that the job printed.

## Per item

| item | applied? | what changed |
|---|---|---|
| M1 | applied | gate (a) v2: `item_pass(r)` = `missing == 0 and maxdiff == 0.0`. It sets the per-item PASS / FAIL and the GATE (a) line ("PASS at difference 0"; `gate_verdict`: 24 of 24 and wrapped = unwrapped in 24 of 24). gm_engine.compare's `r["pass"]` is no longer used. |
| M2 | applied | deciding v2 `check_engine`: STOP ("not the registered engine ... entry item 4, nothing run") unless lib\gm\trials.csv exists and `diag_a2.trial_rows_digest(...)[:2] == (freeze digest, freeze book_pod_rows)` with 103 rows. This happens before the input check, so before any input is built. `trial_rows` checks the copy again (`(freeze digest, 103)`) and stops with 8 (g) otherwise. The gate (a) v2 job prints the same preflight line ("TRIAL LOG PREFLIGHT ... PASS / FAIL"). It is not part of gate (a), but the PC's trial log is seen before the deciding job is queued. |
| S1 | applied | gate (a) v2: sha256 of the imported lib\gm_engine.py against the freeze record's `lib_sha256_existing["gm_engine.py"]`, and lib\gm\data against engine_ref.json `gm_data_sha256`. A mismatch (or an empty gm\data) gives STOP before the input check. |
| S2 | applied | deciding v2: `RISK2_HASH = "3c0890a465"`. `print_configs` stops (8 (a)) unless `cfg_hash(risk2.RISK2)` equals it. The new `recheck_risk2()` runs right before the RISK2 books run. It repeats `check_definition()` and the hash, checks that the config about to run has no cost_ceiling key, and checks that outside tests it is the `risk2.RISK2` object. |
| S3 | applied | inputs2 1.0.1: `check()` also returns `"sha"` = the sha256 step (f) accepted (the manifest's for an exact file, the zip's recorded `sha256` for a converted one). `check_store` compares each copy with that hash, not with a second read of the source. A mismatch gives STOP. |
| S4 | applied (tests) | tests/gm_risk2_smoke.py `corr_s4`: on the clean synthetic run, RETURN (`paired_sr_test`, n 10000, block 6, TEST_SEED), (ii) of both eras (my own computation from RISK2's capture record `pos_after_cap` with RISK2's gross_weights and gross_cap, shifted one month, over earning months) and the GATE R csv (RISK2's seal=None net, 189 months, within 1e-10) are recomputed independently and compared with the printed lines and the file. The plants P13 (block 12), P14 ((ii) with the incumbent's weights) and P15 (csv from `gross`) are applied to copies of the job source, and each is caught. No job code changed for S4. |
| S5 | applied | every STOP now prints "consequence: ...". Input check: 8 (b). Definition, hash, recheck, RISK2's names: 8 (a). Reproduction gate: 8 (c). Inputs-disagree, a crash in the inputs or reproduction phase, other configs' names: the nearest registered case, 8 (c). Any stop after RISK2 started, the trial log, the GATE R move: 8 (g). Stops before the input check (job file damaged, engine / freeze / lib / trial-log preflight, a crash in the checks phase) print "none named by the entry ...; nearest registered case entry item 8 (c) ...; the lead and the run check confirm whether this counts as that repeat". A copy that differs from the accepted hash prints "8 (b) if the store itself no longer matches, otherwise nearest 8 (c)". See the open points. |
| S6 | applied | `plain(dec, m, r)` uses only the printed measures. For 8d / 8e it gives the registered label A / B word for word, then: "On 1975-2010 data the lower 95% bound of the Sharpe difference (RISK2 minus the main book) was L (point estimate D); the rule is that the bound must be above -0.10.", or "RETURN could not be computed (no lower bound).". Then the risk measures as printed, then "(i) and (ii) are checks that the rules work as built, not evidence." 8f names the failed check(s) with their printed values. 8g is unchanged. Label B's registered words are not touched. |
| S7 | applied | the GATE R csv is written to the temporary folder (sha256 printed) and moved to results\ only after the trial rows succeed ("GATE R file kept: ... sha256 ... PASS"). Its name carries the run's UTC start time (YYYYmmddTHHMMSSZ). If the file already exists, the job stops with 8 (g) rather than overwrite it. A trial-log digest change after the append is now a STOP with 8 (g) (v1 printed "TRIAL LOG FAULT" and went on), because the file is kept only after the rows succeed. |
| S8 | applied (code + procedure) | inputs2 1.0.1 prints and returns "INPUT RECORD DIGEST" = sha256 over "zip <sha>\n" plus the sorted "<rel> <sha on disk>\n" of the files converted by record. Both v2 jobs print it. CHECK_RISK2_RUN.md should confirm that the line in gm_risk2_v2.txt equals the line in gm_risk2_gate_a_v2.txt (the zip sha256 and the 17 per-file lines are still printed too). |
| S9 | applied, with two more exceptions | `_gm_untouched()` = `git diff --quiet fa3f5c1 -- gm ':!gm/CHANGES.md' ':!gm/trials.csv' ':!gm/site_data'` (working tree, so committed AND uncommitted changes count), plus `git status --porcelain --untracked-files=all` on the same paths (untracked files count), plus a check that gm/trials.csv equals the registration commit's file with lines appended only. Missing git or an unknown commit gives FAIL. fa3f5c1 is the commit that registered the entry. The two exceptions beyond the check's text: gm/trials.csv, because the lead appends the two RISK2 rows (entry item 6), so the test would otherwise fail after the run; it may only grow. gm/site_data, because site exports live there, the engine does not read them, and they are hashed neither in the freeze nor in engine_ref.json. |

Not changed: RETURN, RISK (i)-(iii), the 22 reproduction figures and the csv tolerance, `letter()` and therefore
consequences 8d / 8e / 8f / 8g and their conditions, the input check steps (a)-(g), the platform lines, risk2.py
(risk2 1.0.0), risk.py and run.py.

## Verification

- tools/gm_risk/risk.py sha256 5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5 and run.py
  51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0: byte-identical (the jobs' payloads carry them with
  these sha256).
- gm/: not touched. `git diff fa3f5c1 -- gm ':!gm/CHANGES.md'` is empty. RISK2 config hash 3c0890a465 (unchanged;
  now pinned in the job).
- Payloads: `build_risk2_job.py --check` gives PASS for both v2 jobs and for both frozen v1 jobs.
- Files: inputs2.py 1.0.1 b8da755b...313b; risk2.py 3e10c873...f5b2 (unchanged); build_risk2_job.py cbf0f53b...090d.
- Truncation (gate (b)) and gate (a) cloud form, on the store restored from macro-data 264d0a2 (894 files, copied from
  the lead's tree; the registered 239-file store is on the PC): see the test lines below.

## Tests

`python3 tests/gm_risk2_smoke.py`: GM RISK2 SMOKE OK | 139 passed, 0 failed | invented data (87 before; 52 new
checks, part (6) "corrections").

| item | tests (all invented data) | on the old code |
|---|---|---|
| M1 | item_pass on six rows (incl. maxdiff 1e-12, 5e-9 with r["pass"] True, nan, missing); plant P20 (engine_ref fingerprint +5e-9 / +5e-7: compare's flags pass 24 of 24, the job passes 20 of 24 -> GATE (a) FAIL); identical fingerprint -> PASS; source uses item_pass | FAIL (v1 has no item_pass) |
| M2 | lib\gm\trials.csv missing / digest changed -> STOP before any input, no book, no csv; replaced after the preflight -> STOP 8 (g) at the trial-row step, no trial row, no csv; clean run prints PREFLIGHT PASS before INPUT CHECK (a); gate (a) job prints PREFLIGHT FAIL without the file | FAIL (v1 reaches the decision, then 8 (g)) |
| S1 | gate (a) job in a clean interpreter on a fake PC lib: clean -> both PASS before the input check; '# x' appended to gm_engine.py -> STOP before the input check; a byte added to a gm\data csv -> STOP before the input check | FAIL (v1 reaches the input check) |
| S2 | RISK2_HASH = 3c0890a465 = cfg_hash; plant P03 (cost_ceiling + blinded check_definition) before print_configs -> STOP, nothing built; the same after the reproduction gate -> recheck STOP, no RISK2 book; a cost_ceiling in the config about to run -> STOP; clean run prints both PASS lines | FAIL (v1 runs RISK2 to a letter) |
| S3 | inputs2 returns the accepted sha256 for 239 files; a store file changed after the check -> STOP before any input | FAIL (v1 copies and "verifies" the changed file) |
| S4 | independent recomputation of RETURN, (ii) both eras and the GATE R csv on the clean run; plants P13, P14, P15 each caught | the old code is correct here; the plants are caught |
| S5 | STOP lines for inputs-disagree (8 (c)), a crash in reproduction (8 (c)), a crash in checks ("consequence:"), a store file that differs (8 (b)) | FAIL (no consequence in v1's lines) |
| S6 | plain() for 8e (dSR -0.030, lb95 -0.12), 8e with RETURN not computable, 8d, 8f; every decimal number of the clean run's plain line appears in the printed lines above it | FAIL (v1 plain(dec, r)) |
| S7 | clean run: name with UTC start, file kept after the trial rows with the printed sha256; a repeat with the same start time -> STOP 8 (g), first file unchanged; a crash at the trial-row step -> no csv in results\ | FAIL |
| S8 | record digest recomputed from the zip record and the 17 converted files; printed line | FAIL (inputs2 1.0.0 has none) |
| S9 | nine cases on a throw-away git repository (appended trial rows, CHANGES.md and site_data edits pass; an uncommitted edit, a committed edit (which `git status` alone misses), an untracked file, a rewritten trials.csv, no git, an unknown commit fail) | the case "edited and committed" is the one the old status-only test passed |

How "on the old code" was shown: the new tests/gm_risk2_smoke.py was run in a worktree of baa02a5 (old inputs2 1.0.0,
old builder) with GM_RISK2_JOB / GM_RISK2_GATE_A pointing at the v1 jobs. Result: 102 passed, 25 failed. The failures
are exactly the M1, M2, S1, S2, S3, S5, S6, S7 and S8 tests above (S4 and S9 are about the plants and the test itself).

`python3 tests/gm_risk2_smoke.py --full` (restored cache) and `python3 tests/run_tests.py`: results in the section
"Run results" at the end.

## PC steps (in this order; nothing is queued by the builder)

0. Before queuing: a short recheck of this diff by a separate agent (the check's queue order, step 2) confirms the two
   v2 sha256 values above.
1. Gate (a) job. Copy tools/bbgq/jobs/gm_risk2_gate_a_v2.py under a NEW unique outputs name and write it to
   Documents\WRDS results\local\jobs\gm_risk2_gate_a_v2.py. Read it back and compare its sha256 with
   2f628e64cf1ceb6322db22898dc7f9a9b467d7c0dff0e73ddb0dc2c46474eac5. lib\diag_a2.py must be in local\lib (it is, the
   freeze pins it). Wait for the runner's pass (every 10 minutes) and read local\results\gm_risk2_gate_a_v2.txt
   (+ .err.txt).
   - The report must show: every JOB FILE / IMPORTED line PASS; gm code vs engine_ref.json PASS; FREEZE PASS;
     "LIB gm_engine.py ... PASS"; "PASS gm\data vs engine_ref.json"; TRIAL LOG PREFLIGHT ... PASS; INPUT CHECK
     (a)-(g) PASS with exact 222 / converted 17; the INPUT RECORD DIGEST line; 24 lines "PASS wrapped vs engine_ref
     ... max abs diff 0.0e+00 | required: difference 0"; "wrapped = unwrapped in 24 of 24"; "GATE (a) PASS".
   - Commit the report to the repository (tools/bbgq/results/gm_risk2_gate_a_v2.txt; it holds counts, hashes and
     PASS / FAIL only), with "[skip actions]".
   - A FAIL follows ADDENDUM item 2 / entry item 8 (a). A TRIAL LOG PREFLIGHT FAIL is not a gate (a) failure, but the
     deciding job would stop on it: fix lib\gm\trials.csv first (restore the deployed copy; never edit rows).
2. Deciding job, only after step 1's report is committed with GATE (a) PASS. Same procedure for
   tools/bbgq/jobs/gm_risk2_v2.py (sha256 ecabee5ecab992ddcc71aefae9c260a72559107fd3e1a989f75651acb9900d56), written
   to local\jobs\gm_risk2_v2.py. ONE run. Report local\results\gm_risk2_v2.txt; GATE R file
   local\results\gm_risk2_v2_risk2_net_2011-01_2026-09_<UTC start>.csv.
3. After the run: commit the report and the GATE R file under the registered name
   docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv (sha256 = the printed one).
   Append the two printed TRIAL ROW lines verbatim to gm/trials.csv in one commit (tests/holdout_smoke.py must pass;
   the S9 test accepts appended lines only). Then CHECK_RISK2_RUN.md (entry item 7), which also compares the INPUT
   RECORD DIGEST line of both reports (S8).

## Open points for the lead

- Job names (above): the registered texts name the v1 jobs. The v2 names map one to one. I did not resolve whether a
  note is needed.
- S5: for stops before the input check (job file, engine, lib pins, trial-log preflight) the entry names no
  consequence. The job prints "nearest registered case 8 (c)" and leaves to the lead and the run check whether such a
  stop uses up the one repeat of 8 (c). In my reading it should not (nothing was built), but that is not mine to decide.
- S9: gm/trials.csv (append-only) and gm/site_data are excluded from the "nothing under gm/ changed" test beyond the
  check's literal fix (reasons in the table).
- The S2 recheck and the M2 checks add stops; none of them changes what is computed or decided.

## In plain words

The code check asked for two must-fixes and nine smaller ones. All are done. The PC job that confirms the engine now
accepts only an exact match, as the rules say. The deciding job now checks that the trial-log file is there and correct
before it starts, so a missing file can no longer use up the one allowed repeat. It also refuses to run if the
version's settings have been altered, names the rule that applies whenever it stops, and keeps its output file only
when the run finishes cleanly. Its closing summary now repeats only the numbers it printed. Because the jobs changed,
they have new names (v2); the old v1 files stay and must never be run. Nothing about how well the new version does has
been measured. That happens only in the one PC run, after a short recheck of these changes.

## Run results

- `python3 tests/gm_risk2_smoke.py` (no cache, at 248a5ab and again after the rebase on ad8138df):
  GM RISK2 SMOKE OK | 139 passed, 0 failed | invented data.
- `python3 tests/gm_risk2_smoke.py --full` (store restored from macro-data 264d0a2, 894 files):
  GM RISK2 SMOKE OK | 152 passed, 0 failed | full | 1041s. Gate (a) cloud form: wrapped = unwrapped in 24 of 24 items;
  against engine_ref.json 1 of 24 wrapped and unwrapped alike (not the registered store). Gate (b) truncation with
  RISK2's keys on: 8 of 8 cut dates PASS, 9 stages, 0 differing stages end to end and stage alone, cell counts 97,271 /
  124,699 / 152,433 / 180,505 / 209,631 / 240,087 / 271,539 / 296,105 (= the build log and the code check), F1 floors
  729 market-months to 2010-12. Positions only; no return figure.
- Full suite `python3 tests/run_tests.py` with the restored cache (23 Dec; the run was cut off by a server restart after
  1,904 lines): the only failing checks reached were gm_store_smoke T2 and gm_sources_smoke T9, the two the addendum
  names for that input form. Without a cache: see the line below.
- After the rebase: risk.py / run.py sha256 unchanged, `build_risk2_job.py --check` PASS for all four jobs, no change
  under gm/ apart from gm/CHANGES.md since fa3f5c1.
