# Monitor trial log (MONITOR_PROTOCOL.md part 2, section 2.18)

Every registered computation of the monitor's situation work, listed BEFORE it is run. Rows are appended, never
deleted; each run adds its date, code version, board version (and board_history.json hash), and the result file.
Status: registered = not run. Rule changes made after a result: 0.

2026-12-07: monitor-1.1.1 = corrections of CHECK_STEP3_REGISTRATION (MONITOR_PROTOCOL 2.22, M1-M6 and S1-S12)
registered BEFORE any outcome was computed; corrections before a result, so the rule-change count stays 0. Changes to
the rows below: T00 inputs pinned and stricter rule (M3, M5); new T01c runner check (M1); T02 / T04b "shown not to
work" by the exact bound (M4) and one counted-episode definition (S2); T04b k = 1 decisive (M2); 2.17 rows G1-G10 (M6).
Code commit of monitor-1.1.1 (same day, after the registration commit 7c08726): galt_admit.py sha256
c870a2e419282083d95d93340409f547d0458cd4f1b8f8148dea82da4abab165 (pinned for T00); runner macro/monitor/situations/
inputs.py + runner.py; mon_s17-1.1.0. Synthetic tests only; no outcome computed. Runbook: MONITOR_PROTOCOL 2.23.

## T00 Galt admission (2.14) - runs first

| id | what | status | run date | code | inputs | result |
|---|---|---|---|---|---|---|
| T00 | John Galt forecast record: pools A+B resolved rows with base rate; counted if n >= 20, >= 6 start months, start months span >= 36 months, and the 2.5th percentile of the block bootstrap of hit - base rate above 0 (2.22 M5; 90% interval reported) | run | 2026-12-07 | tools/fcast/score.py (sha256 60151341...8d76) + scorecard.py (bcc1c559...40d2) + galt_admit.py (sha256 recorded with the code commit, below) | macro-vault a09a036 pipeline/forecasts/ledger.csv sha256 355d5deb...3aab, 2,102 rows, 239 with who = John Galt and source_id = MT228 (2.22 M3); cache refreshed <= 7 days | NOT COUNTED (n 6 < 20); GALT_ADMISSION_2026-12-07.md |

## T01 Board re-check and trigger-only facts (2.1 steps 2-3)

| id | what | status | run date | board version / hash | result |
|---|---|---|---|---|---|
| T01a | Board monitor-1.0.1 (M1-M5 fixed): built, independent re-check, truncation test at 8 dates | registered | | | |
| T01c | Runner (2.22 M1) built and checked by a separate agent: truncation at 8 dates, splice table + line starts, one k = 1 month by hand, mon_s17_v1 / mon_s17_port_v1 dry runs on the synthetic panel | registered | | | |
| T01b | Trigger-only facts (after T01c; counted = complete window AND a line, 2.22 S2): scorable months, episodes, counted episodes per half and version, too-few-cases list (S01-S16; S15, S16 only if T00 counted) | registered | | | |

## T02 History test S01-S16 (2.4-2.11)

Per situation: two versions (W = with the priced-in leg, deciding; O = without, not deciding) x two halves (D = 1975-2010,
S = 2011-last). Main claim: read-outs, usual rate, yardstick, placebo p, episode-bootstrap interval, label. Other cells:
each listed target and the main target at 3, 6, 12 months (descriptive).

| id | situation | main claim | other cells (descriptive) | conditional on | status |
|---|---|---|---|---|---|
| T02-S01 | Credit squeeze | S&P 500 fall 6 m (W, O) x (D, S) | small caps (fall); high-yield bonds (fall); banks (fall); tech (fall); all at 3/6/12 m |  | registered |
| T02-S02 | Tightening into a slowdown | S&P 500 fall 12 m (W, O) x (D, S) | long Treasuries (rise); small caps (fall); banks (fall); all at 3/6/12 m |  | registered |
| T02-S03 | Rate shock | S&P 500 fall 6 m (W, O) x (D, S) | tech (fall); long Treasuries (fall); small caps (fall); all at 3/6/12 m |  | registered |
| T02-S04 | Fuel shock | consumer discretionary fall 6 m (W, O) x (D, S) | S&P 500 (fall); long Treasuries (fall); energy (rise); oil (fall at 12 months, Galt); all at 3/6/12 m |  | registered |
| T02-S05 | Inflation flare-up: bonds stop hedging | long Treasuries fall 12 m (W, O) x (D, S) | S&P 500 (fall); tech (fall); energy (rise); gold (rise); all at 3/6/12 m |  | registered |
| T02-S06 | Recession onset | S&P 500 fall 6 m (W, O) x (D, S) | small caps (fall); high-yield bonds (fall); long Treasuries (rise); all at 3/6/12 m |  | registered |
| T02-S07 | Liquidity drain | S&P 500 fall 12 m (W, O) x (D, S) | tech (fall); small caps (fall); emerging-market stocks (fall); all at 3/6/12 m |  | registered |
| T02-S08 | Froth narrowing | S&P 500 fall 12 m (W, O) x (D, S) | tech (fall); small caps (fall); all at 3/6/12 m |  | registered |
| T02-S09 | Dollar squeeze | S&P 500 fall 12 m (W, O) x (D, S) | emerging-market stocks (fall); non-US developed stocks (fall); gold (fall); oil (fall); all at 3/6/12 m |  | registered |
| T02-S10 | Fragile calm | S&P 500 fall 12 m (W, O) x (D, S) | small caps (fall); high-yield bonds (fall); all at 3/6/12 m |  | registered |
| T02-S11 | Crowded long | S&P 500 fall 3 m (W, O) x (D, S) | small caps (fall); tech (fall); all at 3/6/12 m |  | registered |
| T02-S12 | Washout (opportunity) | S&P 500 rise 12 m (W, O) x (D, S) | small caps (rise); high-yield bonds (rise); all at 3/6/12 m |  | registered |
| T02-S13 | Fed turns to easing in a weak economy (opportunity) | long Treasuries rise 12 m (W, O) x (D, S) | S&P 500 (rise later; Citrone, Dalio) / fall (Gerstner 2001); gold (rise); all at 3/6/12 m |  | registered |
| T02-S14 | Tight commodity supply (opportunity) | oil rise 12 m (W, O) x (D, S) | energy (rise); broad commodities (rise); all at 3/6/12 m |  | registered |
| T02-S15 | Gold tailwind (opportunity) | gold rise 12 m (W, O) x (D, S) | the dollar (fall); emerging-market stocks (rise); all at 3/6/12 m | T00 counted | registered |
| T02-S16 | Leading industries roll over | S&P 500 fall 12 m (W, O) x (D, S) | banks (fall); consumer discretionary (fall); small caps (fall); long Treasuries (rise); all at 3/6/12 m | T00 counted | registered |

Misses per fall target and half (descriptive): T02-MISS | registered.
Behaving-as-expected line per situation and pooled (reported): T02-BAE | registered.

## T03 Outside checks (2.10, descriptive)

| id | what | status |
|---|---|---|
| T03-S03 | S03 without-version on UK, Germany, Japan, Canada, Australia; country stock market fall 6 m; per country + pooled | registered |
| T03-S10 | S10 without-version on the same five countries; country stock market fall 12 m | registered |

## T04 S17 on WRDS (2.15)

| id | job | what | status |
|---|---|---|---|
| T04a | mon_s17_pull_v1 | Compustat annual + quarterly items, CRSP names/codes, CCM links, CRSP month-end market values (row counts only) | registered |
| T04b | mon_s17_v1 | S17 trigger-only facts first; then labels per half and version (W = price-to-book in leg 3, deciding; O = rel12 only); 49 industries (deciding) and 44 without Banks, Insur, RlEst, Fin, Other (reported); quarterly version from 1985 (reported); move test on 1975-2010 and 2011-last at k = 1 (decisive; k = 0 and one-month delay beside; 2.22 M2); bridge check 2010-2025, two lines, the live-mimicking line sets the flag (2.22 S4); US-incorporated filter (S1); backfill line (S6) | registered |
| T04c | mon_s17_port_v1 | only if S17 selected: combined monitor portfolio inside WRDS | registered (conditional) |

## T05 Move tests and selection (2.12)

| id | what | status |
|---|---|---|
| T05a | Move test on 1975-2010 per situation with >= 5 counted design episodes (alone column of 2.13; S12 in context, S12 alone reported): dSR, one-sided p | registered |
| T05b | Holm at 5% across S01-S17 (after T04b); selected set committed | registered |
| T05c | Out-of-sample check 2011-last: labels of the selected set (Holm within it), move dSR with 90% interval | registered |

## T06 Monitor portfolio (2.13)

| id | what | status |
|---|---|---|
| T06a | Baseline and monitor portfolio (selected moves), 1975-2010 (in-sample, labelled) and 2011-last (out-of-sample reading); k = 1 decisive, k = 0 and one-month delay reported, 2x costs reported, investable share | registered |
| T06b | Macro Compass 5.0.2 frozen comparison line (labelled tuned on the whole history) | registered |

## T07 Final check (2.1 step 8)

| id | what | status |
|---|---|---|
| T07 | Independent check of steps 3-7 by a separate agent before the pages | registered |

## Run record

- **T00 run 2026-12-07** (2.1 step 1; GitHub Actions workflow .github/workflows/situations_inputs.yml, run 47752445532,
  triggered by a push to tools/situations_trigger/; the step ran BEFORE the runner and was committed alone as the first
  commit of branch situations-inputs, 0bbbab9 at 2026-12-07 05:11:01 UTC). Cache: a separate copy of the macro raw store
  (macro-data 264d0a2) refreshed in the run by `python -m macro.run fetch,research_fetch` (stamps raw 2026-12-07 04:54
  UTC, research 04:56 UTC; 0 series older than 7 days; not refreshed because the source failed: 30 research series, the
  same 30 that failed in the 2026-11-01 snapshot, and raw CAPE, which score.py does not read; list in situations-inputs
  galt/fcast_cache.md). The
  runner kept reading the restored store the board was built from. Vault worktree at the pinned a09a036; score.py exit 0
  (`rows 2102 ... newly frozen 10`; the frozen rows stay in the run's worktree, the vault branch is unchanged); galt_admit.py
  exit 0, pins all as registered (ledger sha256 355d5deb..., 2,102 rows, 239 Galt rows; score.py 60151341..., scorecard.py
  bcc1c559..., galt_admit.py c870a2e4...). Result: pools A + B 161 rows (resolved 6, open 28, duplicate 94, unscored 30,
  excluded 3); resolved with a base rate n = 6 from 2 start months spanning 2 months; hit rate 33%; hit - base rate -1.3 pp
  (no interval: span <= 12 months); hit - trend -16.7 pp (n 6). **Decision: NOT COUNTED** (fewer than 20 resolved rows
  with a base rate; the span rule would also fail). Consequence (2.14, 2.17): S15 and S16 are dropped before the history
  test (no outcome of theirs is computed), listed with the near misses ("second investor not established"); later
  admission only by the 2.14 routes (quarterly re-score, rule unchanged). The decision does not depend on the 31 failed
  series (n 6 and a 2-month span are far below 20 rows and 36 months). Record: docs/research/monitor/
  GALT_ADMISSION_2026-12-07.md (copied unchanged from situations-inputs 0bbbab9; sha256 6b64652a...). Next step's flag:
  `--galt not-counted`.
- **T01c inputs built 2026-12-07** (2.1 step 2b, inputs only; the separate runner check is still due). Run 1 (47752445532)
  stopped in the runner: the French international file now holds one fixed-width .Dat file per country (no .csv).
  Code fix 9f8471e (inputs.py layout C: each country's Mkt column of its first Dollar-returns monthly table; the workflow
  keeps the committed Galt record on a re-run; no rule changed). Run 2 (47755117801, 05:18 UTC) passed: board
  monitor-1.0.1, board_history.json sha256 249e743f..., 0 mismatches 1975-01..2026-10; truncation PASS at all 8 dates;
  S17 public inputs built (S11: row t+1 used). Outputs on branch situations-inputs (85153ad): runner_facts.md (splice table,
  line starts, fund starts, first-day tally), status.md, truncation.log, mon_s17_inputs.py and the input files. Data gaps
  printed for the check: the CPALTT01<cc>M661N CPI index series return HTTP 400 on FRED for all five countries (the
  registered M659N fallback is present for GB, DE, JP, CA in the macro-data research store; Australia has none, so its
  realyield score is empty). No outcome computed.
- **T01c rerun 2026-12-07** (2.1 step 2b closed; CHECK_RUNNER APPROVED WITH CORRECTIONS, items M1, M2, S1-S6, N1 closed;
  MONITOR_PROTOCOL 2.24, sources in 2.19, written before step 3). M1: monitor_week.yml got a push trigger
  (tools/monitor_trigger/**); run 47759651528 fetched the monitor store for the first time; the SEC user agent broke the
  header and its error text quoted the private contact into monitor-data's manifest, so the fetch was fixed (4266a7d)
  and run 47760290771 replaced the store (monitor-data d28d93a, pinned on branch monitor-data-2026-12-07) and rebuilt
  the board with the unchanged monitor-1.0.1 code: **board_history.json sha256 4f6fe7ca4b832062124fddc072787252c272f9890cf7ec2c1d8dbea191732ac3**
  (main 9bb32f3; 1975-01..2026-11; was 249e743f..., 1975-01..2026-10). Now present: claims (from 1978-01), core_cpi,
  y10_ngdp (from 1975-10), gdp, infl_priced stand-in (scored 1975-01..2002-12; breakeven segment from 2012-12).
  Still failed: multpl (cape, ey_gap, erp end 2025-02), EIA futures files end 2024-04 (oil_curve ends 2024-06), Ritter,
  MSPD (unused). Board truncation re-run: 0 changes at the 8 dates (step2_coverage/truncation_real_2026-12-07.txt).
  Runner monitor-1.1.2 (code bb1bbe8; tests ALL TESTS PASSED), situations_inputs run 47766652696 (situations-inputs
  8a941ad; Galt record kept, not re-run): board check 0 mismatches against 4f6fe7ca...; truncation PASS at all 8
  dates (now incl. rf and the S17 inputs); S17 public inputs built (row t+1). Changes against run 2 in months to
  2026-09 (the only ones): tsy_long / tsy_20 1987-01 and 1993-10 (M2: +0.41% and +1.20%), hy 1980-02..1985-01 added
  (S5; 12-month line 1990-12, was 1995-12), tsy_1_3 1976-06 (S6), first-day tallies XLK 186 -> 0, XLV 234 -> 0, XLP
  162 -> 0 (N1), non_us 200 -> 186 (S4). Foreign realyield now scored for AU (1979-07 on; was none); JP ends 2021-09.
  Gold stays the monthly-average file (LBMA HTTP 403). Deciding versions' first scorable month (from the committed
  scores, trigger-only): S05 2012-12 -> 1968-01; S01-S04, S06-S14 unchanged. No outcome computed (--run-outcomes
  never passed). Next: 2.1 step 3 (`--facts --galt not-counted`) on this board and raw store.
- **T01b run 2026-12-07** (2.1 step 3, trigger-only facts; no return value read). Code a95907a (runner monitor-1.1.2,
  unchanged). RAW restored as situations_inputs run 47766652696 did: macro-data 264d0a2, monitor-data-2026-12-07 d28d93a
  (pinned branch; not monitor-data), situations-data c264bb9 (the files that run saved). Inputs rebuilt locally
  (`runner --raw RAW --out OUT`): board monitor-1.0.1 accepted, board_history.json sha256 4f6fe7ca..., 0 mismatches
  1975-01..2026-11; every input file byte-identical to situations-inputs 8a941ad (targets, menu, menu_first, fund_start,
  foreign scores/returns, compass line, S17 MONTHLY/FIRST_DAY, scores, runner_facts). Command: `runner --raw RAW --out OUT
  --skip-build --facts --galt not-counted` (exit 0) -> docs/research/monitor/results_2026-12/trigger_facts.md (sha256
  fd678a5c...). S15, S16 dropped (Galt not counted). Deciding versions with >= 5 counted design-half episodes (complete
  window and a line): S01 (5), S03 (7), S11 (7); all others "too few cases" on 1975-2010 (S02 3, S04 2, S05 2, S06 0,
  S07 3, S08 0, S09 1, S10 2, S12 1, S13 3, S14 3). Second half >= 5: S04 (6), S12 (5). Next: step 4 (T02, T03, T05a).
- **T02, T03, T05a run 2026-12-07** (2.1 step 4; history test S01-S14, outside checks, per-situation move tests with
  RAW one-sided p). Code 7216239 (runner monitor-1.1.2 unchanged; no code or rule changed), same OUT and RAW as T01b
  (board 4f6fe7ca..., inputs identical to situations-inputs 8a941ad). Command: `runner --raw RAW --out OUT --skip-build
  --run-outcomes --step history --galt not-counted` (exit 0, 89 s, no crash) -> docs/research/monitor/results_2026-12/
  history.json (sha256 f6c125168e8b8171...), states_deciding.csv (sha256 ac87b42e1563f6bf...), history_run.log.
  Committed as produced, before any report was written. Not run: --step select and --step portfolio (they wait for the
  S17 WRDS result, T04). Labels in the report that follows are provisional (Holm without S17).
- **Step 4 report 2026-12-07** (from the committed history.json; nothing recomputed): docs/research/monitor/results_2026-12/
  HISTORY_REPORT.md (every cell; written by make_report.py in the same folder, which reads history.json and only
  applies E.label with a provisional Holm over S01-S14) and HISTORY_SUMMARY.md (plain table + 2.17 consequences).
  Deciding labels 1975-2010: S01, S03, S11 undecided; all others too few cases; none "shown not to work". 2011-2026: S04,
  S12 undecided; all others too few cases. Every raw placebo p in a family cell is >= 0.194, so no label can change
  when S17 joins Holm. Move family (>= 5 design episodes): S01 dSR -0.013 p 0.886, S03 +0.010 p 0.189, S11 0.000 p
  0.492 (k = 1, costs x1, raw); none can pass Holm at 5%. One label display fix in make_report.py before the report was
  committed (consumer discretionary key name); no number affected.
- **T04 package prepared 2026-12-07** (2.23 step 5; nothing queued): tools/wrdsq/lib/mon_s17_inputs.py = the module
  built by situations_inputs run 47766652696 (situations-inputs 8a941ad), sha256 fe5aa7c19271edb1e3fe97106a108390e6cd8e2d561022d67e24224b58a80446
  (a local rebuild from the same raw files gives identical decoded tables; only the build stamp, gzip headers and
  float noise in two META diagnostics differ, so the run's copy is shipped); tools/wrdsq/lib/mon_s17.py sha256
  57d267b239d09eafa368334e1dbd213b120bac59ae780c7d2d73199efea1cd59 (mon_s17-1.1.x as committed). Copies for the PC
  runner lib in the session outputs (s17/). tests/monitor_situations_smoke.py passes with the module present.
  Next: the coordinator copies both to the PC runner lib, reads them back, queues mon_s17_pull_v1 (re-queue until ALL
  PULLS COMPLETE), then mon_s17_v1; then s17_result.json -> 2.1 step 6.
- **T04 run 2026-12-07** (2.23 step 5; S17 on WRDS, statistics only; no code or rule changed). PC runner lib read back
  before queuing: mon_s17.py sha256 57d267b2..., mon_s17_inputs.py fe5aa7c1... (the T04 package). mon_s17_pull_v1: ALL
  PULLS COMPLETE (six data sets; report on the PC). mon_s17_v1 (mon_s17-1.1.0; queued 22:10 UTC, ran 22:21-22:50 UTC on a
  WRDS batch node, 1,739 s) -> docs/research/monitor/results_2026-12/mon_s17_v1_report.txt (sha256 0b4dc0138b23ee96...,
  as received, no data rows) and s17_result.json (typed from the two DECIDING rows and the k = 1 costs x1 move row; a
  script compared every typed number with the report text: all equal). Deciding version (annual, with the priced-in
  reading, 49 industries): 1975-2010 50 episodes, 13 hits (26.0%) against a usual 26.1%, D -0.001 [-0.118, 0.129],
  placebo p 0.4845 -> undecided before Holm; 2011-2025 21 episodes, 6 hits (28.6%), usual 29.4%, D -0.008 [-0.136,
  0.118], placebo p 0.5672 -> undecided before Holm. Move test 1975-2010, k = 1, costs x1: dSR -0.001, one-sided p
  0.8010 (costs x2: 0.9170; move on in 32% of months). Bridge, live-mimicking line (2020-2025): same-state share 0.753
  (>= 0.70) -> live source validated. Reported, not deciding: without the priced-in reading (80 and 13 episodes) undecided;
  the 44-industry versions undecided with placebo not computable (0 offsets); quarterly "with" 2011-2025: 29 episodes,
  5 hits, D -0.126 [-0.229, -0.022] -> "shown not to work" (a reported version; the deciding one is annual).
  Next: step 6 (`--step select --galt not-counted --s17 s17_result.json`).
- **T05b run 2026-12-07** (2.1 step 6; Holm and selection, 2.12). Code ed2dd39 (runner monitor-1.1.2 unchanged since
  bb1bbe8; no code or rule changed). OUT rebuilt from the committed files: the inputs of situations-inputs 8a941ad
  (board 4f6fe7ca..., the pinned store) + history.json (sha256 f6c125168e8b8171...) and states_deciding.csv (ac87b42e...)
  as committed at T02. Command: `runner --out OUT --skip-build --run-outcomes --step select --galt not-counted --s17
  docs/research/monitor/results_2026-12/s17_result.json` (exit 0) -> results_2026-12/selected.json, selection.md,
  select_run.log. Move family (>= 5 counted design-half episodes): S01, S03, S11, S17. Holm-adjusted move p: S03 0.755
  (raw 0.189), S01 1.0 (0.886), S11 1.0 (0.492), S17 1.0 (0.801). Design labels: S01, S03, S11, S17 undecided; all
  others too few cases; none "shown", none "shown not to work". Second half: S04, S12, S17 undecided; others too few
  cases. **SELECTED SET: NONE** -> by 2.17 the monitor portfolio = the baseline, the page says no move passed, the
  live rule (2.12 item 7) continues; out-of-sample reading "not applicable (no move selected)" (G8).
  Correction of a log line (no number in any result file affected): the T01b entry above lists S07 with 3 counted
  design-half episodes; trigger_facts.md and history.json say 3 counted of which 2 have a complete window and a line,
  and 2 is the count that decides ("too few cases" either way). Next: step 7 (`--step portfolio`).
- **T06 run 2026-12-07** (2.1 step 7; monitor portfolio, 2.13). Code 38f7a0a (runner monitor-1.1.2 unchanged), same OUT
  as T05b, selected.json as committed there (selected set NONE). Command: `runner --out OUT --skip-build --run-outcomes
  --step portfolio --galt not-counted` (exit 0) -> results_2026-12/portfolio.md, portfolio_run.log. With no move
  selected the monitor portfolio IS the baseline (60% US stocks, 40% 7-10 year Treasuries): 1975-2010 (432 months,
  k = 1, costs x1) 11.0% a year, volatility 10.2%, Sharpe 0.549, worst fall -29.2%, worst month -13.5%, investable
  share 0.23; 2011-01..2026-11 (191 months) 9.2% a year, volatility 8.8%, Sharpe 0.874, worst fall -20.5%, worst month
  -7.4%, investable share 1.00. dSR 0.0 in every line; out-of-sample reading "not applicable (no move selected)" (G8).
  Printed beside, not a test: Macro Compass 5.0.2 Sharpe 0.798 (1975-2010) and 0.797 (2011 on). mon_s17_port_v1 not
  needed (S17 not selected). Next: step 8 (T07, final check by a separate agent) before the pages.
- **T07 final check 2026-12-07** (2.1 step 8; separate agent, did not build or run steps 3-7):
  docs/research/weakness_check/checks/CHECK_T07_FINAL.md. **APPROVED WITH CORRECTIONS**, no must-fix. Verified: hashes
  of history.json, states_deciding.csv and the S17 report; commit order T04 -> T05b -> T06; no situation code changed
  since the history run; selected.json, selection.md, portfolio.md and states_deciding.csv reproduced byte for byte
  from the committed files; selection and all 30 labels recomputed by hand with own code (same result); S17 typing
  (deciding version, every number, the interval of D); own 60/40 Sharpe 0.5503 and 0.8722 against the printed 0.549
  and 0.874; every outcome got its written 2.17 consequence; rule-change count 0; the S17 report holds aggregates only.
  The run record supersedes the status column of the tables above: T01a, T01c, T01b, T02 (S01-S14, misses, behaving
  line), T03, T04a, T04b, T05a, T05b, T06a, T06b and T07 RAN on 2026-12-07; T02-S15 and T02-S16 were not run (T00 not
  counted); **T04c (mon_s17_port_v1): not needed** (S17 not selected); **T05c: not applicable** (no move selected; G8).
  Corrections recorded from the check (no result, label or selection changes; rule-change count stays 0):
  (S1) 2.15 lists "the misses count" among mon_s17_v1's printed statistics; mon_s17-1.1.0 has no such line and the
  report prints none: S17 misses = NOT COMPUTED (descriptive only; a later logged re-run may add it, marked reported).
  (S2) The T04 entry's "placebo not computable (0 offsets)" for the 44-industry rows is wrong in wording: the code runs
  the placebo only for the 49-industry set, so for those reported rows the placebo was NOT RUN; their "undecided"
  could not be "shown" without it. G3 does not apply (reported rows, not in a family).
  (S3, S4) The quarterly S17 version (reported, not deciding) reads "shown not to work" on 2011-2025 (29 episodes, 5
  hits, D -0.126 [-0.229, -0.022]); it decides nothing (2.2, 2.9) and is shown beside S17's record in the summary and
  on the page. S17's second half is 2011-2025 (data end) while S01-S14 run to 2026-11; stated where both appear.
  (S5) HISTORY_SUMMARY.md and HISTORY_REPORT.md got a dated "Final (steps 5-7)" note (old text kept): final
  second-half placebo Holm 0.581 for S04, S12 and S17 (the provisional 0.387 was without S17), and the wording "acting
  on them would not have improved" is corrected to "no improvement could be shown" (S03's move: dSR +0.010, raw p
  0.189).
  (S7, OPEN, code) history.json is not byte-reproducible: runner.history builds the misses dict from a set, so the key
  order changes between runs (a re-run gave equal data, other bytes). The logged hash f6c12516... holds for the
  committed bytes. Fix (sorted keys) belongs to the next logged code version; not changed now.
  Notes of the check: git timestamps show only the commit order; select_run.log carries no exit code; zero moves
  selected is the outcome 2.19 named as likely. Next: the pages and step 5 of the plan (write-up, live record).

## T08 (2026-12-10) - the view system's ONE replay (MONITOR_PROTOCOL part 3, 3.11 step 4), written BEFORE the run
- What: every registered view (V01-V15 with V05a/b and V08a/b), the baselines B1 and B2 and the combinations E1 and E2,
  replayed from 1975-01 on the pinned inputs of 3.12 item 12 and scored as 3.6-3.8 (edges at 6 and 12 months, labels
  by Romano-Wolf per level, clean months, placebo, forecast table, views paper portfolio). No rule, threshold, item or
  view is chosen from the result (3.10); E1 stays the headline whatever it shows.
- Code: macro/views at commit 83e3c08 (build 3b1bc38 + the code check's corrections C1, C2, S1-S5); the run's own
  pre-flight records `git rev-parse HEAD`, requires macro/views and tests/views_smoke.py unchanged, builds the pinned
  inputs in a fresh folder, runs the truncation test first and refuses a second replay over an existing replay.json.
- Checks before it: registration check CHECK_VIEWS_REGISTRATION (corrections written in, 0edd71b); code and census
  check CHECK_VIEWS_CODE (independent rebuild of every stance: 0 differing cells; corrections C1-C4) and its RECHECK
  of commit 83e3c08; clarification 3.13 (d43e6da). The replay is started only after the recheck reads APPROVED.
- Command: `python3 -m macro.views.runner --step replay --i-am-the-logged-run T08`
  Output folder: docs/research/monitor/views_2026-12/ (replay.json and the tables the runner writes).
- Known before the run (census, no outcome): V15 at level B has too few calls in the second half (M6); V07 has no
  stance since 2025-03; expect most labels to read "undecided" (about 50 separate 12-month windows since 1975).
- Rule changes after a result (monitor): 0.
- T08 RAN 2026-12-10 (one run; pre-flight HEAD 2c7040a, tree clean, fresh pinned inputs, truncation PASS at the eight
  dates; replay.json + replay_stdout.log in docs/research/monitor/views_2026-12/). Start months 1975-01..2026-05.
  RESULT, as registered: every view reads "undecided" at both levels (V15 at level B: "too few calls"); no view is
  ahead of or behind chance after the Romano-Wolf step; no view "held up after it was published" (V02 at level B: "did
  not hold up"; the others with 120+ clean months: undecided after publication). Scores, points more often right than a
  standing stance, all months [first half / second half]: level A: V13 +7.5 [+7.1 / -1.0] (adjusted p 0.06), V14 +7.0
  [+0.2 / +7.9], E2 +6.4 [+3.7 / -7.8], V10 +5.2 [+5.0 / +3.7], V04 +4.1, E1 +3.6 [+3.0 / +3.4] (90% interval -1.3 to
  +9.1), V12 +2.8, V08a +2.0, V06 +1.8, V05b +1.1, V15 +0.3, V02 +0.3, V09 +0.2, V07 -0.4, V01 -0.4, B2 -2.4, V11 -2.9,
  V05a -2.9, V03 -3.9; B1 -3.5 (yardstick, not tested). Level B: V11 +9.9 [+12.1 / +7.6], V10 +7.0 [+7.2 / +5.6],
  V08b +3.7 [+5.8 / -2.7] (adjusted p 0.05, second half negative), V09 +2.9, V02 +1.6, E2 +1.4, B2 +1.0, E1 +0.6
  [+4.0 / -11.5], V06 -0.2, V05b -1.0, V03 -1.7; B1 -6.2. Views paper portfolio against 60/40: Sharpe 0.523 against
  0.525 (first half), 0.871 against 0.874 (second half): no difference. Consequences (3.10): shown so; E1 stays the
  headline; E2 above E1 is printed only; the monitor portfolio stays 60/40. Independent check of the run: next.
- T08 CHECK (2026-12-10): docs/research/weakness_check/checks/CHECK_VIEWS_RUN.md, APPROVED WITH CORRECTIONS. The run
  was clean (pre-flight, pins, one replay.json); 81 member / level / sample scores, B1, B2, E2 and the clean scores
  recomputed with the checker's own code: identical to replay.json; its own bootstrap, Romano-Wolf and Holm steps agree
  within sampling error; every label follows 3.7; B1, B2 and E2 use no later data; forecast table and paper portfolio
  reproduced. Corrections to the T08 lines above (no result changes; rule-change count stays 0):
  (a) V08b at level B: the adjusted p is 0.052 (block 24: 0.051, block 60: 0.052; the larger decides), NOT below 0.05;
  its label is "undecided" in any case because its second half is negative.
  (b) Consequence rows of 3.10 that occurred and were not named above: V07 has no stance since 2025-03 ("no stance:
  source stopped since 2025-03"; left out of E1 while dark); V03 (levels A and B) and V05a (level A) read "too few
  clean months"; V15 at level B reads "too few calls", is shown with its record and stays in E1. Partly dark views
  (V09's oil sub-rule, V13's earnings-yield gap, six situations of V15) are handled per sub-rule (3.12 item 4).
  (c) The paper line: "no difference shown; the tilts average 1 point (4 at most)"; its 60/40 (Sharpe 0.525 / 0.874)
  is the part-3 series (7-10 year Treasuries priced from month-end yields) and so differs from the monitor
  portfolio's 0.549 for 1975-2010. The 90% intervals come from the block-24 bootstrap and are not adjusted for the
  number of members. The forecast table's "same lean" months are overlapping windows.
  Open (SHOULD, next logged code version): the pre-flight's clean-tree guard should also cover macro/monitor; 3.7
  should say that the clean-months family is formed per level, as the code does (one family over both levels gives
  the same labels here).
