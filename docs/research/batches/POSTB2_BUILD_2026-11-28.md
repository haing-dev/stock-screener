# Post-B2 build (2026-11-28): replication check (R) and second-look sizing re-test (S), the PC job

Commit ids as pushed (rebased before the push; content identical): registration 1ea0650 (was 2195a0f), readings
16e7938 (was ab536d9), code 2055cf0 (was 1edbb85). The ids in this paragraph, in postb2.py's comment and in the code
commit message are the pre-rebase ones (CHECK_POSTB2 M1; postb2.py not edited for this).

Registered in gm/CHANGES.md "Post-B2: replication check (R) and sizing re-test (S)" and TESTING_PROTOCOL 7.12 (2195a0f),
readings closed while writing the code (ab536d9), both BEFORE the code commit. NOT RUN: no statistic of part R or of
the overlay was computed in the cloud on Bloomberg, LSEG, A1 or free data; every cloud test ran on the synthetic panel,
invented card inputs and invented fund-index series (tests/b2_mocks.py, tests/postb2_smoke.py). gm/ is unchanged (the
gm code equals engine_ref.json's code block: 0 files differ), so engine_ref.json is unchanged and the k = 0 reproduction
and engine truncation of 2026-11-28d stand.

Why: the user asked, after B2, why the investors outperform if their rules do not make money. Part R measures how much
of real fund-index returns 1980-2010 our book explains; part S re-tests the ten B2-judged card rules with a cut / add
sizing overlay ("size up when right, cut fast when wrong"), a SECOND LOOK after the B2 results (hindsight-flagged,
Incubator at best, never Core; the B2 verdicts stand). No card quote gives a cut level, a gain level or an add multiple
(entry item 7), so every overlay number is a registered grid value and a tuned knob.

**UPDATED for postb2 1.0.1** (independent check CHECK_POSTB2, APPROVED WITH CORRECTIONS; corrections registered in
gm/CHANGES.md at 7b064c0 BEFORE the 1.0.1 code; record of pushed ids at 91e5961, M1):
- M2: a month inside a run of 6 or more equal index levels (5+ zero changes, bbg_check STALE) has no return; dropped,
  counted and dated on the R TARGET line ("zero-change months n | stale runs (>= 6 equal levels) k: first..last |
  months dropped m"). bbg_check_v2 flags one such run in BARCSYST (STALE(1)): its 1975-89 cell is read with that line.
- C2: R ERAS cells use their own regression months; C3: an empty target is NOT USED; C5: a not-judgeable overlay item
  also prints ERAS, POD and TUNED KNOBS; C9: the OVERLAY line states "an added group holds 2 units of rule risk (20%
  volatility at held size)".
- For the outcomes paragraph (no code change): C1, F0 of card 4 R1 / R3 is counted on the averaged position, and the
  overlay cuts versions separately, so it can break the form A / form C netting that made B2's 6 episodes; a "not
  judgeable" there comes from netting and the episode rule, not from the overlay's effect (PAYOFF SHAPE and CELL lines
  still print). C8, 7.12 item 3 is met as entry item 16 writes it: 50 pod rows (the average and the four cells alone),
  not 248.
- Smoke 50 checks (1.0.0 had 46; "51" in the first version of this note was a miscount). Truncation mock 8 of 8, controls
  FAIL: tools/bbgq/results/postb2_trunc_mock_2026-11-28b.txt. run_tests ALL TESTS PASSED:
  tools/bbgq/results/run_tests_gm_2026-11-28g_postb2.txt.

## What the job prints (tools/bbgq/jobs/gm_postb2_v1.py on the PC)

1. Checks, STOP before any Bloomberg or LSEG value on a FAIL: gm code = engine_ref.json; `PASS lib engine_ref.json`;
   engine gm-2.2.1 and the four config hashes; 12 lib files and 5 LSEG config lists = LIB_SHA (19 `PASS lib` lines with
   the trial log); `PASS lib gm\trials.csv book / pod rows | 53 rows | digest bf660c0e...`; reports gm_a2_v1 (A2 facts),
   gm_core_v1 (CORE BOOK V1 EMPTY), gm_b2_v1 (`PASS report gm_b2_v1.txt: ok | lines sha256 aac264a0...`: B2 JOB DONE, the
   registered B2 SUMMARY, F0 and POD lines); Bloomberg LOCK_v2; LSEG LOCK_LSEG_v5; LOCK_CARD_v1; free inputs.
2. Free arm vs reference; A1 panel rebuilt, `PASS A1 PANEL ID e7f98d44...`; `PASS A2-final book as run (A2 report)`.
3. `card inputs | ...` (counts), as the B2 job.
4. `LSEG | forward EPS months n (no strip contract read)`; ten `PASS IDENTITY <rule> vs diag_preb 1.1.1`; ten `PASS
   OVERLAY OFF = B2 | <rule> | max abs difference net 0, positions 0`; ten `PASS B2 AS RUN | <rule> | held months |
   episodes | Sharpe (months) | B2 report ...` (else STOP); `POSTB2 TRUNC <date> | stages N | differing: none | PASS` x 8
   and `PASS POSTB2 truncation` (else STOP).
5. Part R: `R SETS` (pod months entered as 0), `--- PART R ...`, per index `R TARGET` (used / NOT USED with status; 1.0.1: zero-change months, stale runs with dates, months dropped),
   `R INDEX` (months, mean excess, Sharpe, correlations with the k = 1 book and S&P), `R FIT` x 5 sets (a1 book, a2 four
   pods, b + S&P, c + four Incubator rules, d + ten rules: months, R2, adj R2, alpha %/yr, NW t, betas, share
   explained), `R ERAS` x 5, `R SUMMARY`; `R LIMITS` x 3, `R NOT AVAILABLE`; then per used index `R FIT ... set a1 at
   k = 0 (context)` and `R INDEX K0`.
6. Part S: `--- PART S ...`; per rule (`--- card n Rk + sizing overlay`): `OVERLAY` (versions = B2 x 4 cells, s0,
   episodes, episodes cut / added per cell), `WINDOW` (F0), `T1`, `T2`, `T3` (overlay re-run on every placebo), `T4 n/a`,
   `SECOND-LOOK VERDICT | ... | INCUBATOR (second look) / SHELVED (second look) | B2 verdict of <rule> unchanged: ...`,
   `PAYOFF SHAPE` (overlay minus fixed size: dSR, lb95, p; mean difference, lb95), `FIXED SIZE`, 4 `CELL`, `CELLS`,
   `ERAS`, `POD`, `TUNED KNOBS`; then two selection-inflation lines (shipped log; with this run's 50 pod rows) and
   `POSTB2 S SUMMARY`.
7. 55 `TRIAL ROW {...}` lines (10 rule + overlay "pod", 40 cell-alone "pod", 5 "diag"; fewer diag rows if an index is
   not used), then `POSTB2 JOB DONE`.
Printing: values only over at least 60 months (else count and sign); no index level or return; no LSEG value.

## Cloud gates (no post-B2 statistic computed)

- gm/ unchanged: gm code = engine_ref.json's code block (0 differing); k = 0 reproduction 24/24 and engine truncation
  8/8 of 2026-11-28d stand.
- Overlay truncation gate on the mock inputs with values planted after 2010: PASS at all 8 cut dates, 308 stages each
  (every B2 rule stage + trigger P&L per group, factors per cell, overlay positions / daily positions, gross, net);
  control `next_return` FAILS at 2007-06-30 (monthly) and at 1984-12-31 on a card 4 stage (daily, day k + 2):
  tools/bbgq/results/postb2_trunc_mock_2026-11-28.txt (script tools/bbgq/postb2_trunc_mock.py).
- tests/postb2_smoke.py (in tests/run_tests.py): factors by hand (cut absorbing, add persistent, cut checked first, new
  run resets, strict levels, control), the daily trigger by hand, overlay off = B2 exactly for all ten rules, a by-hand
  overlay of card 2 R1, pairs scaled by one factor, card 1 R5 groups, card 4 trigger on the price return only, placebo
  identity map and runs, paired difference, index excess convention, OLS / NW = gm.stats, a known linear index
  explained, eras printing, k = 0 context lines, the as-of read ending at 2010-11 with the 20-day delay, status 'copy'
  and missing rows not used, seal, truncation at 2 dates + both controls, every report line, verdict words, printing,
  55 trial rows, B2 report facts and the line-normalised sha, job STOP paths (no reports, wrong B2 report, real B2 report
  passes, no Bloomberg store, changed postb2.py), no .pyc.
- run_tests: ALL TESTS PASSED (1.0.0: tools/bbgq/results/run_tests_gm_2026-11-28f_postb2.txt; 1.0.1: run_tests_gm_2026-11-28g_postb2.txt).
- `python3 tools/bbgq/build_engine.py`: engine_pkg/ rebuilt; packaged postb2.py and gm_postb2_v1.py byte-identical.

Known, stated: k = 1 months start one trading day after the index month-end (the a1 at k = 0 context line shows the
size of that offset); the Bloomberg Benchmarks2 tickers carry the request's '?' (identity unverified); hedge-fund index
biases (entry item 6).

## Queue order (coordinator)

1. `python3 tools/bbgq/build_engine.py` (done for this note; rerun if anything changes).
2. Copy to `C:\Users\admin\Documents\WRDS results\local\` (same relative path) the files marked new or changed below.
   lib\gm\trials.csv must be the repo version (with the 13 B2 rows; the job pins its book / pod rows: 53, bf660c0e...).
3. Read every copied file back (stage it) and compare its sha256 with the table BEFORE queuing.
4. Queue `jobs\gm_postb2_v1.py` -> `local\jobs\`; it needs `local\results\gm_a2_v1.txt`, `gm_core_v1.txt`,
   `gm_b2_v1.txt` (all already on the PC), `work\bbg\` (LOCK_v2), `work\lseg\` (LOCK_LSEG_v5), `work\free\gm_free_inputs.zip`
   and `work\free\gm_card_inputs.zip`. Do NOT set POSTB2_N_PLACEBO (test override). Expected run time: A1 rebuild and
   as-run (a few minutes), identity and truncation (9 rebuilds, a few minutes), part R (four pod books, a few minutes),
   part S (10 x 1,000 placebos with the overlay, about 10-30 minutes).
5. After the run: commit the report to tools/bbgq/results/gm_postb2_v1.txt; append the TRIAL ROWs to gm/trials.csv; an
   "outcomes" paragraph under the CHANGES entry (item 19), with a plain-terms summary for the user.

| File (PC destination under local\) | Status | sha256 |
|---|---|---|
| jobs\gm_postb2_v1.py (1.0.1 pins) | new | 26032c936108b7ed427de2562a23394e3288c8120dbb37bde72db2fa385c079d |
| lib\postb2.py (1.0.1; replaces 1.0.0 fe29bd4d...) | new | ecfa54ce28e6809c3ad2d5a6139050dde93709bf7b3016bc3070beac538e27f6 |
| lib\gm\trials.csv (90 lines: + the 13 B2 rows; book / pod digest bf660c0e..., N 53) | changed | 9ef5e75d3700b650ad382986fb8a56c8ba8c3fadb7350e487f030a872580a0d9 |
| lib\gm\CHANGES.md (documentation, not checked) | changed | the repo version at the build-note commit |
| lib\b2_batch.py (1.0.1) | unchanged (verify) | b16b68a44295b59a483e6cc323fa2e2cebfdd3f8f07c363df2d36c8bb211d0d9 |
| lib\diag_preb.py (1.1.1) | unchanged (verify) | 2e9cadd9d41250b8009ca159e23fc69f5c73d44bc79dd9cca51cc8aa4a4ee102 |
| lib\card_inputs.py (1.0.0) | unchanged (verify) | 4091f84bcbb11f43061bcc0330520a4a5580cb775895148a38849c0fbcab7b80 |
| work\free\gm_card_inputs.zip (LOCK_CARD_v1) | unchanged (verify) | 4f84b01d07ad59da05ad7e8ca4e78b31b1ed687941c6852da804c685be1b068d |
| lib\engine_ref.json (gm-2.2.1) | unchanged (verify) | cebd4932e8643f14c541258abe68809a4e3c119f0c384beaa3d656b44c955e39 |
| results\gm_b2_v1.txt (the B2 report; lines sha256 aac264a0d236816f689432d97bf659f350b181c612fb9927c1b6984e4f61b5d4) | unchanged (verify) | - |
| lib\diag_a2.py (1.0.1) | unchanged | 3264a5381c13b124d2566d02f263e21905f4e901680c1af7c2134f0bd558be1b |
| lib\a2_batch.py (1.1.1) | unchanged | 35339f673f351f43315ad3c7010ba733b6fb8990a6a41feb1ef20de324de58c6 |
| lib\a1_panel.py (1.1.0) | unchanged | eb9ef3f7fbd12760e174f9ef1df8573890bed6ca8d36f7d4e5c63eadd822ebb5 |
| lib\gm_engine.py (1.3.0) | unchanged | ac43a33cd8943719ba0efb9bb246473c7bbf59018a6d3b7398f64520eeebd721 |
| lib\bbg_panel.py | unchanged | e0b67a42793e67c129ec8a6c3ed2082390933ea9317898b59b8854387ecf1dcd |
| lib\bbgdata.py | unchanged | 0b26bb21b50671dca7c2153d3d66a2a09f7f33eeaa7c96ca536b69bbca8e6351 |
| lib\lsegdata.py (1.0.0) | unchanged (verify) | 0d1b500ddb2e931ab4069ac8fd6fed0c16778da85b2665d3fcafadfae16198de |
| lib\lseg_rules.py (1.1.0) | unchanged (verify) | 5686999172a22c76b7190f8df210c93ffc09a6737f32301df030080dccc42da9 |
| lib\lseg_engine_map.csv, lseg_exclusions.csv, lseg_live_sources.csv, lseg_roots.csv, lseg_untouched.csv | unchanged (pinned) | as B2_BUILD_2026-11-28.md |
| lib\gm\ (.py files) | unchanged (the job checks them against engine_ref.json) | - |
