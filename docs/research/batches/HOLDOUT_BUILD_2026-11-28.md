# Holdout build (2026-11-28): the ONE-TIME holdout run of the A2-final book, the PC job

Registered in gm/CHANGES.md "Holdout run (one time)" and TESTING_PROTOCOL 7.13 (686e6b3), addendum c19388c (2022 STOP
and closed readings), both BEFORE the code commit. Freeze record docs/research/registration/FREEZE_2026-11-28.json,
sha256 e0a9c597fe0b0140f5d14427861e30746807de033690d97f95a0d590ebc1396e. NOT RUN: no statistic of any month after
2010-12 was computed in the cloud on any real data (free, card inputs, A1, Bloomberg or LSEG); every cloud test ran on
the mock loader set and invented card inputs of tests/holdout_smoke.py (data to 2016-12, invented). gm/ is unchanged
(gm code = engine_ref.json's code block), so engine_ref.json is unchanged and the k = 0 reproduction and engine
truncation of 2026-11-28d stand. gm/holdout.py (the old stub) is not used.

What it judges: the A2-final book gm-2.0.4-candidate-x1 (77374d7bef) at k = 1, net, 2011-01..E, on the six criteria
C1 net Sharpe >= 0.3, C2 worst fall > -25%, C3 correlation with the S&P <= 0.3, C4 2022 > 0, Q1 complete quarters
positive >= 50%, Q2 worst complete quarter > -12.5%. Pass = all six. Synthetic power (190 months, true Sharpe 0 / 0.4 /
0.8 / 1.2): four criteria 0.054 / 0.314 / 0.587 / 0.753, six 0.042 / 0.253 / 0.476 / 0.624 (tools/power/holdout_q_power.py,
docs/research/power/csv/holdout_q.csv). Expected Sharpe under the registered formula: 0.00 whatever the result (design
SUPERSEDED by addendum 2 below).

**UPDATED for holdout 1.0.1** (gm/CHANGES.md "Holdout run (one time)" addendum 2, 8b62682, registered BEFORE the 1.0.1
code, session lead's decision): the expected Sharpe uses the selection inflation over the family "book" rows only (40
rows, +0.26): PASS -> 1.439 - 0.26 = 1.18; FAIL -> min(1.18, holdout net Sharpe); floored at 0. The all-rows figure
(+1.78 over 102 book / pod rows) is printed as context only. The freeze record pins no formula, so it and its sha256
are unchanged. New sha256 of holdout.py and of the job (its LIB_SHA) in the table; smoke check of the new formula added;
truncation mock rerun (tools/bbgq/results/holdout_trunc_mock_2026-11-28b.txt, same outcome), build_engine rebuilt,
run_tests rerun (tools/bbgq/results/run_tests_gm_2026-11-28i_holdout.txt).

**UPDATED for holdout 1.0.2** (independent check CHECK_HOLDOUT, APPROVED WITH CORRECTIONS; docs-only addendum 3
a6635f1 BEFORE the run):
- M1: the marker work\holdout_done_<freeze sha256>.txt holds a header (freeze sha256, report lines sha256, line count)
  and then EVERY report line, written in the same exclusive create, before the first line is printed: the durable copy
  of the result (the runner truncates results\gm_holdout_v1.txt on any re-queue). Keep the marker file.
- M2: the test hook is gone; the job STOPs at its start if HOLDOUT_TEST_CUTS is set at all (nothing read).
- M3: addendum 3 lists every input that ends or switches inside the window (JP CPI from 2021-06 and its Economic trend /
  Value effects, MX / ZA / SE / NO / CH CPI, cm_copper -> CPER 2011-11, cm_wheat -> WEAT 2011-09, GB / euro and JP 3m
  rates, French files, NB*BIS, card inputs), used as coded; expected window 2011-01..2026-09 (189 months, 63 quarters;
  ^GSPC ends 2026-10-30).
- M4: CRITERION lines and the trial-row note print C1 / C3 to 4 decimals and C2, C4, Q1, Q2 to 3 decimals of a percent.
- Can-wait folded in: C1 (addendum 2 named a departure from 7.8 item 2, TESTING_PROTOCOL 7.13 item 4a); C2 holdout.same
  compares on the union of months and columns; C3 a flat cell prints 'flat (n)'; C4 noted in addendum 3 item 6; C5 the
  job also checks lib\gm\data against engine_ref.json; C6 a truncation FAIL line names stages only ('values differ' /
  'missing pattern differs'), no value; C7 labels. C8: expected run 50-70 minutes, under the runner's 150-minute limit.
- Gates: smoke (new checks for M1, M2, M4, C2, C3, C6), truncation mock 11 of 11 PASS with the control FAILING
  (tools/bbgq/results/holdout_trunc_mock_2026-11-28c.txt), build_engine rebuilt, run_tests ALL TESTS PASSED
  (run_tests_gm_2026-11-28j_holdout.txt). Freeze record unchanged.

## Files (sha256) to copy to the PC (Documents\WRDS results\local\)

| PC path | repo source | sha256 |
|---|---|---|
| lib\holdout.py | tools/bbgq/lib/holdout.py | c5c9e6bccbb87ed9df2bd636d1972bf18700753023602cb8e6fa4d1cd768bae8 |
| lib\FREEZE_2026-11-28.json | docs/research/registration/FREEZE_2026-11-28.json | e0a9c597fe0b0140f5d14427861e30746807de033690d97f95a0d590ebc1396e |
| lib\gm\trials.csv | gm/trials.csv (with the 55 post-B2 rows: 103 book / pod rows, digest 6c3d104e...) | 25d57e763296d2ec8f1b7a1abe142bca02f18e2e9f999c85e215b2263bde63f1 |
| jobs\gm_holdout_v1.py (then into local\jobs to queue) | tools/bbgq/jobs/gm_holdout_v1.py | b14c1cbe67375b7894002227f0e3192efa4493c7732318fd55956ad4ae3cea53 |

Already on the PC and pinned by the freeze record (unchanged since the post-B2 run; the job STOPs if any differs):
gm_engine.py ac43a33c..., a1_panel.py eb9ef3f7..., a2_batch.py 35339f67..., diag_a2.py 3264a538..., b2_batch.py b16b68a4...,
diag_preb.py 2e9cadd9..., card_inputs.py 4091f84b..., bbg_panel.py e0b67a42..., bbgdata.py 0b26bb21..., postb2.py
ecfa54ce..., lsegdata.py 0d1b500d..., lseg_rules.py 56869991...; lib\gm\*.py = engine_ref.json (gm-2.2.1); lib\engine_ref.json
cebd4932...; work\bbg (LOCK_v2), work\free\gm_free_inputs.zip (original digest 378d65b0...), work\free\gm_card_inputs.zip
(LOCK_CARD_v1 6c154f7d...); results\gm_a2_v1.txt, gm_core_v1.txt, gm_b2_v1.txt, gm_postb2_v1.txt (line-normalised sha256
2b7b60d8..., 4ee7fffe..., aac264a0..., 5bc02721...). The whole package is also in tools/bbgq/engine_pkg (build_engine.py).

## Queue

1. Copy the four files above; READ THEM BACK and compare the sha256 with this table (lesson of eq_ref v1b).
2. Put gm_holdout_v1.py into local\jobs. The runner's next pass (every 10 minutes) runs it once; expected run time about
   30-60 minutes (12 holdout builds: the full one + 11 truncation dates; 4 pods, 4 econ delays, 6 book variants).
3. Read local\results\gm_holdout_v1.txt; the marker work\holdout_done_<freeze sha256>.txt holds the same report lines
   (the durable copy: keep it). If it ends with a STOP before the 'MARKER written' line, nothing after 2010
   was printed: fix the cause, log the rerun in gm/CHANGES.md, re-queue (allowed). If the marker line is there, the
   holdout is spent: no rerun, whatever follows.

## What the job prints

1. `PASS freeze record`, `PASS one-time marker ... absent` (else STOP), versions.
2. `PASS gm code vs reference`, `PASS lib holdout.py`, the A2 / Core v1 / B2 report lines, `PASS free inputs`, then one
   `PASS freeze item <name>` per pinned item (engine, configs, gm files, 12 lib files, 4 reports, trial digest and rows,
   Bloomberg lock, card lock, free digest); any FAIL -> STOP before anything after 2010 is read.
3. Sealed design part: free arm vs reference, `PASS A1 PANEL ID e7f98d44... | freeze record ...`, `PASS A2-final book as
   run (A2 report)`, four `PASS B2 AS RUN | card ...`, `PASS holdout.card4_r1 on the sealed view = b2_batch card 4 R1`.
4. `HOLDOUT UNLOCK | holdout-1.0.2 | freeze sha256 e0a9c597...`; six `PASS HOLDOUT PANEL = A1 PANEL`; ten `PASS UNSEALED =
   SEALED (design months)` (judged book and BASE: positions, k0, k1; four cards); eleven `HOLDOUT TRUNC <date> | stages 10
   | differing: none | PASS` and `PASS HOLDOUT truncation`; `PASS window rule | E found | months n`.
5. `statistics formed ... (not printed yet)`, `MARKER written work\holdout_done_e0a9c597....txt | report lines sha256 ...`,
   then the report: `--- HOLDOUT RUN`, `WINDOW`, six `CRITERION`, `CRITERIA NOTES`, `HOLDOUT VERDICT PASS (6 of 6
   criteria)` or `HOLDOUT VERDICT FAIL (k of 6 criteria; failed: ...)`, `EXPECTED SHARPE` (book-row inflation decides; all-rows figure as context), `CONSEQUENCE`, the `QUARTER`
   table (book and BASE), two `QUARTERLY VIEW` lines, five `BOOK` variant lines (k = 0, one-month delay, costs x2, BASE k1,
   BASE k0), three `ERA`, four `POD`, `D5`, `P4`, `K1 FLAGGED SHARE`, four `CARD`, `CONTEXT (register C19 ...)`, `RULE 5`,
   one `TRIAL ROW` (family holdout), `HOLDOUT JOB DONE`.
Printing: pods, card rules and eras over >= 60 months only (else count and sign); the whole book's 2022 return and quarter
returns as numbers (entry item 6); market names and months only for markets that end early.

## Cloud gates (no holdout statistic computed)

- gm/ unchanged; engine_ref.json unchanged.
- tests/holdout_smoke.py (in tests/run_tests.py): unlock (registered record, changed / missing record, marker), every
  data path refuses without the token, every other caller still sealed after an unlock (gm.book.run, run_k1,
  a1_panel.free_inputs, card_inputs, the B2 view; seal constants unchanged), freeze items (= repo files, reports, trial
  log 103 rows), holdout panel = A1 panel (and a 1e-9 control fails), unsealed = sealed on the design months (2010-12 k1
  differs by the holding cut), card 4 R1 own windows = b2_batch exactly, card nets = sealed to 2010-11, compute + report
  on the mock, truncation PASS + look-ahead control FAIL, window rule (four conditions, gaps, 120-month and 2022 stops),
  criteria by hand, verdict words, expected Sharpe, printing rule, trial row, marker exclusive, job STOP paths, no .pyc.
- Truncation on the mock at all 11 registered dates: PASS; control (econ signal reads next month) FAILS at every date
  inside the mock's data: tools/bbgq/results/holdout_trunc_mock_2026-11-28.txt (tools/bbgq/holdout_trunc_mock.py).
- run_tests: ALL TESTS PASSED (1.0.0: tools/bbgq/results/run_tests_gm_2026-11-28h_holdout.txt; 1.0.1: run_tests_gm_2026-11-28i_holdout.txt; 1.0.2: run_tests_gm_2026-11-28j_holdout.txt); build_engine.py rebuilt
  tools/bbgq/engine_pkg with holdout.py, the freeze record and the job (hashes as in the table).
