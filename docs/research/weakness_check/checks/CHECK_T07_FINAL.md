# CHECK_T07_FINAL: independent final check of steps 3-7 (MONITOR_PROTOCOL part 2, 2.1 step 8)

Checker: separate agent (did not build or run steps 3-7). Date 2026-12-07. Repo main at fe6f283. Nothing in the repo was
changed except this file; nothing committed. No network, no WRDS. No new outcome statistic computed: the only figures
computed here are reproductions of committed results and one plain baseline Sharpe asked for by the brief.

**VERDICT: APPROVED WITH CORRECTIONS.** The result stands: move family S01, S03, S11, S17; Holm-adjusted move p S03
0.755, others 1.0; SELECTED SET = NONE; monitor portfolio = the 60/40 baseline; out-of-sample reading "not applicable
(no move selected)" (G8). No defect found changes the selected set or any deciding label. The corrections are record
and wording fixes (no must-fix).

## The 8 checks

| # | check | result | evidence |
|---|---|---|---|
| 1 | Chain of custody | PASS (with notes N1, N2) | sha256 history.json f6c12516...44ad and states_deciding.csv ac87b42e...7cce = TRIAL_LOG T02; mon_s17_v1_report.txt 0b4dc013...5d00e2 = T04. Commits: trigger_facts 7216239 (06:53:40) < history 2f6309e (06:55:27) < S17 report ed2dd39 (22:58:53) < selection 38f7a0a (22:59:32) < portfolio fe6f283 (22:59:57). `git diff 2f6309e HEAD` on macro/monitor/, mon_s17.py, galt_admit.py, the smoke test: no change (only mon_s17_inputs.py ADDED in 691b6df, sha fe5aa7c1... = situations-inputs 8a941ad copy). mon_s17.py 57d267b2... and galt_admit.py c870a2e4... = the logged pins. Re-runs from committed files: history (data-equal; byte order of one dict differs, N2), states_deciding.csv byte-identical, selected.json and selection.md byte-identical, portfolio.md byte-identical. |
| 2 | S17 typing | PASS (notes S3, S4, N3) | Deciding = annual, WITH price-to-book in leg 3, 49 industries (2.2, 2.9, 2.15): the report marks exactly "A with ... 49 DECIDING". s17_result.json = report: design 50 / 13 / usual 0.261 / D interval [-0.118, 0.129] / placebo 0.4845; second 21 / 6 / 0.294 / [-0.136, 0.118] / 0.5672; move p 0.8010 = "MOVE TEST 1975-2010 k = 1 (DECISIVE) costs x1". Interval typed = interval of D (year-cluster bootstrap), as runner.s17_label needs. runner.s17_label = 2.22 M4 S17 form (n >= 10, upper end of D below 0.10 AND exact Clopper-Pearson U - u below 0.10; "shown" = Holm p < 0.05 and lower end > 0; too few < 5); same rule as mon_s17.label. Quarterly "shown not to work" (2011-2025) is a reported version (2.15): no 2.17 row, no effect on any decision (2.2: only the deciding version's label counts); it is not yet carried to the summary (S3). Bridge line (ii) 0.753 >= 0.70 (2.15, G7): live source validated, no flag. |
| 3 | Selection | PASS | Recomputed with own code (no import of the monitor package; scratch recompute_select.py): family by >= 5 counted design episodes = S01 5, S03 7, S11 7, S17 50 (S07 = 2: see below). Holm by hand (sort ascending, adjusted = running max of (m - i) x p, capped at 1; ties get the same value, G10): S03 4 x 0.1887 = 0.7547; S11 max(0.7547, 3 x 0.4922) = 1; S17, S01 = 1. 2.12 item 4: (a) no design label "shown not to work", (b) no Holm p < 0.05, (c) only the family has >= 5 -> selected = none. All 30 labels equal selected.json: design family placebo p S01 0.771, S03 0.889, S11 0.474, S17 0.4845 -> Holm 1.0 each -> undecided (exact U - u 0.394 / 0.258 / 0.361 / 0.120 all >= 0.10); second-half family S04 0.248, S12 0.194, S17 0.567 -> Holm 0.581 each -> undecided (U - u 0.593 / 0.617 / 0.193); all others too few cases. S07: trigger_facts row "with design": counted 3, complete with a line 2, complete without a line 0 (the third crosses 2010); history.json episodes 2, window_crosses_half_end 1; 2 is the registered count (2.22 S2). T05b correction of the T01b line is right. |
| 4 | Portfolio | PASS (note N4) | OUT rebuilt from origin/situations-inputs (all files except galt/) + committed history.json, states_deciding.csv, selected.json; `runner --step portfolio` exit 0; portfolio.md byte-identical (sha 7beb1208...). Own 60/40 Sharpe from menu.csv (0.6 us_stocks + 0.4 tsy_7_10 - tbills, no costs, month-end): 1975-2010 0.5503 (printed 0.5490, gap 0.0013), 2011-01..2026-11 0.8722 (printed 0.8743, gap 0.0021); tolerance 0.01: within. Printed k = 0 (0.5484 / 0.8717) sits next to mine, as expected without timing. G8 reading "not applicable (no move selected)" on every second-half line: registered (2.17 G8, 2.22 M6). "In-sample: these years chose the moves" on 1975-2010: the registered 2.13 wording (vacuous with no move, N4). Second half ends 2026-11 = last complete month at a 2026-12-07 run (2.4), 191 months. |
| 5 | Consequences | PASS (notes S5, S6) | Occurred and applied: Galt not counted -> S15/S16 dropped (2.14); < 5 design episodes -> too few cases, outside the family, live rule (S02, S04-S10, S12-S14); undecided + move test fails -> no move (S01, S03, S11, S17); no situation selected -> baseline (2.17 "Selection"), G8 reading; bridge >= 70% -> no flag; S17 result arrived before selection (no 60-day / G5 route). Did not occur: shown, shown not to work (deciding), never scorable in a half (every deciding version has scorable months in both halves), G3 in a family (no deciding version with >= 5 episodes lacks a placebo), S17 job failure, G6, G9. Occurred with NO 2.17 row: S17 quarterly (reported) version "shown not to work" 2011-2025; covered by 2.2 / 2.9 / 2.15 (non-deciding versions decide nothing) but should be shown (S3). T05c (OOS of the selected set) is empty and not logged as such (S6). Rule-change count: TRIAL_LOG header 0; MONITOR_PROTOCOL last changed a95907a (06:51:28) and code bb1bbe8 / 4ac2af4, all before step 3 (7216239, 06:53:40): still 0. |
| 6 | Public-repo hygiene | PASS | mon_s17_v1_report.txt (48 lines): aggregates only: firm-period totals, SIC-source shares, backfill counts by decade, episode counts by decade and by French industry (counts only, no dates: registered in 2.15), statistics, bridge shares. No firm name, gvkey, permno, CUSIP, ticker, date-level or industry-month row. The input stamp holds only public French-file diagnostics. |
| 7 | Tests | PASS | `python3 tests/monitor_situations_smoke.py` -> "SITUATIONS SMOKE OK", exit 0 (80 s, synthetic data only). |
| 8 | Other findings | NOTE | S1 (S17 misses count not printed), S2 (44-industry placebo "not computable" is really "not run"), S3-S7 below; N1-N5. None changes a decision. |

## Must-fix

None.

## Should-fix (record and wording; no result changes)

- **S1. S17 "misses count" registered but not produced.** 2.15 lists "the misses count" among mon_s17_v1's printed
  statistics; mon_s17.py has no misses code and the report has no such line. Descriptive only, so no decision is
  affected. Smallest fix: append a TRIAL_LOG line recording the omission (and, if wanted, add it in a later logged
  re-run marked "reported"); until then the page says "S17 misses: not computed".
- **S2. 44-industry placebo is "not run", not "not computable".** report_stats calls half_stats with
  `with_placebo=(tag == "49" ...)`, so the 44-industry rows print "placebo p not computable (offsets 0)" by code choice,
  and TRIAL_LOG T04 repeats "placebo not computable (0 offsets)". G3 does not apply (reported rows, not in a family).
  Fix: append a TRIAL_LOG correction ("placebo not run for the 44-industry reported rows; their 'undecided' cannot be
  'shown' without it"); in a future mon_s17 version print "not run" in that case.
- **S3. Carry the S17 quarterly reading to the summary and the page.** The quarterly version (report-date timing, the
  more point-in-time form) reads "shown not to work" on 2011-2025 (29 episodes, D -0.126 [-0.229, -0.022]). It is
  correctly non-deciding, but HISTORY_SUMMARY.md and the page should show it beside S17's deciding record, labelled
  "reported version, not deciding".
- **S4. Note the decisive month-ends of S17's second half.** S17's second half is 2011-2025 (Compustat/CRSP end) while
  S01-S14 run to 2026-11; the second-half Holm family mixes the two spans. Registered (2.15); state it in the summary
  table header ("2011-2026; S17 2011-2025").
- **S5. HISTORY_SUMMARY.md / HISTORY_REPORT.md are stale after steps 5-7.** The summary still says "Steps not run here:
  `--step select` and `--step portfolio` (they wait for S17)" and HISTORY_REPORT prints provisional second-half Holm p
  0.387 for S04 and S12 (final 0.581 with S17). Labels did not change (as the summary predicted). Fix: append a dated
  "Final (steps 5-7)" paragraph pointing to selection.md / portfolio.md, with the final Holm values; do not rewrite
  the old text. Also soften "Acting on them would not have improved a plain 60/40 portfolio" to "no improvement could
  be shown" (S03's move had dSR +0.010, raw p 0.189).
- **S6. TRIAL_LOG bookkeeping.** (a) T05c (out-of-sample check of the selected set) is not logged; add "T05c: not
  applicable (no move selected; G8)". (b) The status column still reads "registered" (= "not run" per the header) for
  T01b, T02, T03, T04a/b, T05a/b, T06a/b although they ran; add one line saying the run record supersedes the status
  column, or append the run status. (c) T04c is noted "not needed" only inside the T06 entry; one explicit line helps.
- **S7. Make history.json byte-reproducible.** runner.history builds the misses dict by iterating a Python set
  (`set(sit["other"]) | {...}`), so its key order follows the string-hash seed: a re-run on the same inputs gave a file
  equal as data but with a different sha256 (3dd1fb7e... vs the committed f6c12516...). Fix in a later version: iterate
  `sorted(...)` or dump with `sort_keys=True`; meanwhile the logged hash is valid only for the committed bytes.

## Notes

- **N1. Commit order is consistent but not proven by git.** Selection was committed 39 s after the S17 result and the
  portfolio 25 s after the selection; git timestamps cannot show that step 6 ran after the T04 commit. It does not
  matter here: selected.json and portfolio.md are byte-reproduced from the committed history.json, s17_result.json and
  inputs, so no step could have read a later result. select_run.log is the same bytes as selection.md (no exit code or
  timing), unlike the other logs.
- **N2.** Covered by S7 (states_deciding.csv reproduced byte-identical; history.json data-identical).
- **N3. Bridge.** Line (ii) uses 93 industry-leg series against 98 in line (i); 0.753 clears 0.70 by 0.053. No effect
  now (S17 not selected); the live S17 state is shown without the flag.
- **N4.** With no move the 1975-2010 "in-sample" label and the k = 0 / one-month-delay lines are trivially equal to the
  baseline; the baseline's investable share 0.234 = 101 of 432 months (IEF from 2002-08), as 2.13 defines it.
- **N5.** Power: 2.19 predicted "zero selected is a probable outcome"; the result matches the registered expectation,
  so it is not evidence that the situations fail (none is "shown not to work" on 1975-2010; all stay on the live rule).

## Commands run (repo root /home/claude/stock-screener; scratch = /tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/t07)

```
sha256sum docs/research/monitor/results_2026-12/*
git log --format='%h %ci %s' -- <each result file>
git diff --stat 2f6309e HEAD -- macro/monitor/ tools/wrdsq/lib/mon_s17.py tools/fcast/galt_admit.py tools/wrdsq/lib/mon_s17_inputs.py tests/monitor_situations_smoke.py
git log 2f6309e..HEAD -- macro/ tools/wrdsq/lib/ tools/fcast/ tests/ ; git log -- docs/research/monitor/MONITOR_PROTOCOL.md
sha256sum tools/wrdsq/lib/mon_s17.py tools/wrdsq/lib/mon_s17_inputs.py tools/fcast/galt_admit.py
git show origin/situations-inputs:mon_s17_inputs.py | sha256sum
OUT=scratch/out: every origin/situations-inputs file except galt/ + history.json, states_deciding.csv, selected.json
python3 -m macro.monitor.situations.runner --out scratch/out --skip-build --run-outcomes --step portfolio --galt not-counted   # portfolio.md identical
python3 -m macro.monitor.situations.runner --out scratch/out_select --skip-build --run-outcomes --step select --galt not-counted --s17 docs/research/monitor/results_2026-12/s17_result.json   # reproduction only; identical
python3 -m macro.monitor.situations.runner --out scratch/out_hist --skip-build --run-outcomes --step history --galt not-counted   # reproduction only; states identical, history data-equal
python3 scratch/recompute_select.py      # own Holm, labels (scipy beta Clopper-Pearson), selection
python3 scratch/baseline_sharpe.py scratch/out/menu.csv
python3 tests/monitor_situations_smoke.py
```

## In plain words

The test was run the way it was written down. I re-did the selection by hand and re-ran the portfolio step: same
answer, byte for byte. None of the 15 warning signals earned a live move, so the monitor holds the plain 60/40 mix,
and that is the written consequence. The fixes asked for are about the record: a few log lines and summary sentences are
out of date or slightly misworded, one registered side statistic for S17 was never printed, and the quarterly S17
version (which looked bad after 2011) should be shown on the page next to the deciding one. None of them changes what
was selected.
