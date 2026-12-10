# Risk candidate gm-3.0.0-risk: build note (steps 7e (1)-(3))

Builder: a separate Opus agent, 2026-12-10. Spec: gm/CHANGES.md, top entry "risk candidate gm-3.0.0-risk" (items 1-8,
corrected by docs/research/weakness_check/checks/REFEREE_RISK_CANDIDATE.md). This note is for the independent code
check (7e step 4, weakness_check/checks/CHECK_RISK_CODE.md). The deciding job (step 5) was NOT run. No return,
Sharpe, volatility, loss or cost of the candidate or of F1 / F2 / F3 alone was computed on real data; the only real-data
outputs are PASS / FAIL lines, missing-pattern checks and counts of touched market-months.

## Files added

| file | what |
|---|---|
| tools/gm_risk/__init__.py | package marker |
| tools/gm_risk/risk.py | "gm-3.0.0-risk, code 1.0.0": the name lists, RISK_CANDIDATE, F1_ALONE, F2_ALONE, F3_ALONE; floor_vol (F1), cost_ceiling (F2); the context manager `installed()`; `capture()`; `limit_cut` |
| tools/gm_risk/run.py | the deciding job of item 6 (complete, NOT run on the real store); `--check-only` and `--dry` (synthetic panel) |
| tests/gm_risk_smoke.py | (a) + synthetic (b) by default; `--full` adds (b) on the cached store, (c), (d) |
| tests/run_tests.py | runs the default (synthetic) part of gm_risk_smoke (about 15 s) |
| this note | |

gm/ is not touched: `print_config` in run.py and tests/holdout_smoke.py both compare the gm file hashes, engine_ref.json
and the A1_INCUMBENT hash with FREEZE_2026-11-28.json (IDENTICAL, 21 files, A1_INCUMBENT 77374d7bef).

Config hashes (gm.config.cfg_hash): candidate gm-3.0.0-risk ed349d7609, F1 alone 9ee5692249, F2 alone 820d8febbc,
F3 alone 496069c9e3, incumbent A1_INCUMBENT 77374d7bef.

## Hook points (gm/ at 0a19ebc, line numbers of the unchanged files)

All are module attributes replaced while `installed()` is active and restored on exit, also on error (tested).

| rule | wrapped function | where the engine calls it | effect |
|---|---|---|---|
| F1 | gm.vol.estimate (vol.py 56) | book.py 107 (family_positions), 247 (family_positions_v); 192 only for a grid (refused) | returns v* where the config holds vol_floor, else the original result object |
| F1 / F2 | gm.book.family_positions (book.py 95) | book.py 396 / 398 (run), 423 (_run_parts) | with vol_floor or cost_ceiling: computes v (original estimate), v*, the F2 mask; passes a copy of S with the BUILT econ score S["E"] (read as the score at book.py 113 / 202-205), the value score S["V"] (110 / 210) and theme scores ET (116 / 198) masked; calls the original; checks that the volatility the engine sized with equals v*. Keys absent: the original is called with the same arguments |
| F2 | gm.book.trend_signal (book.py 60) | book.py 108, 196 | inside such a call: the Trend score is computed with v (not v*) and masked |
| F2 | gm.signals.x1_seasonal (signals.py 458) | book.py 112, 207 (the final carry frame) | inside such a call: the carry AFTER the X1 adjustment is masked |
| record | gm.book.run (book.py 370) | execution.run_k1, tranches, trials | with vol_floor / cost_ceiling: adds 'vol_raw' (v), 'f1_floor', 'f2_excl', 'f2_h' (seal-checked); 'vol' is the engine's own output (= v*). Keys absent: the output dict is untouched |
| record | gm.book.cap_positions (book.py 319) | _finish 466 | records the positions after the per-market cap inside `capture()` only; returns the result unchanged |
| F3 | none | _finish 467-469 | the existing key gross_weights, written in full (65 columns) |

What then follows from the engine's own code (not re-implemented): the class rank drops the excluded market
(signals.cs_rank 538: no rank with fewer than 3), Carry 'half' keeps its sign half (book.py 138), the class count n
drops it (book.py 145-146 / 272-273), its total position is filled with 0 (book.py 410), so the trade out and back in
are costed (_finish 481-482); v* reaches the per-market cap (_finish 465) and the alternative-commodity share
(book.py 147-155, inactive).

## Gate results

Gate (2), reproduction with the wrappers installed and the keys off (gm_engine.run: BASE and CANDIDATE, sealed, k = 0;
fingerprint vs tools/bbgq/engine_ref.json): **PASS, 24 of 24 items**, every engine_ref number within its tolerance
(run twice: first full smoke and the rerun below).

Gate (3), truncation at the eight registered cut dates (gm_engine.CUT_DATES 1980-06-30 .. 2010-12-31) with the keys on
(candidate and F2 alone; sealed, k = 1): every loader cut at T (gm_engine.Cut) end to end, and the book stage alone on
the full inputs masked at T; compared for months <= T: v*, v, F1 mask, F2 mask, the four family positions and the final
positions (9 stages, tolerance 1e-12, missing pattern exact): **PASS at all 8 dates**, 0 differing stages end to end and
0 alone, for both configs (97,271 cells compared at 1980-06-30 up to 296,137 at 2010-12-31).

Other checks (tests/gm_risk_smoke.py --full, final run 100 passed, 0 failed, 1,030 s):
- keys off, cached store, wrappers installed vs not, BIT FOR BIT (every output frame: positions, net, gross, cost, vol,
  family positions, blocks, turnover, k = 1 returns and flags): A1_INCUMBENT k = 1 seal='design' and seal=None; F3 alone
  (no wrapper acts) both seals; A1_INCUMBENT Core parts book (the version path). Synthetic: the same plus the A2 grid
  tranches.
- keys on, cached store (sealed candidate): v* missing exactly where v is missing, v* >= v; cm_aqr_ew, the sp_ columns
  and the 5-year group never floored; final position exactly 0 in all 644 excluded market-months that carry a book
  position; both position paths give the same family positions (within 1e-12, columns aligned by name); counts of
  touched market-months 1975-2010: F1 floored 750, F2 excluded 661.
- (a): 32 checks on synthetic frames and a synthetic panel (F1 median with the market itself, min_group, missing,
  basket and 2-market group; F2 formula with cost_bp, 12-row mean with 6 present, strict >, mask on final scores only
  with R and S untouched, carry masked after X1 (masking before X1 would change later months), class count n (x 3/2),
  cs rank below 3 holds nothing, Carry's sign half, final position 0 with a costed exit; F3 limit on the weighted sum
  after the per-market cap; uninstall on error; trial rows with family 'risk' leave the 103-row digest unchanged).
- Gate history (7f): the FIRST full smoke failed one check, "both position paths give the same family positions", on
  the cached store. Cause: the test compared column ORDER (the version path orders a class's columns by panel order,
  the single path by the score frame's order); values and missing patterns were equal within 1e-12 (separate
  diagnosis, all families and classes, incumbent, candidate, F1 and F2 alone). The test was changed to compare the same
  column set aligned by name; no code of tools/gm_risk changed; every gate was re-run (results above).
- tests/run_tests.py with the synthetic part added (about 15 s of it): **ALL TESTS PASSED** (34 min here, run concurrently
  with the full smoke; the same suite before the change: ALL TESTS PASSED, 27 min). The `--full` parts are not in
  run_tests (about 17 min on the cached store).

## Choices the spec left open (for the checker)

None of these changes a position of the candidate under the referee's M4 / M5 wording as far as I can see; items marked
(*) are where another reading is possible.

1. (*) Hook for the econ and value scores. They arrive built in the signals dict and the engine reads them directly as
   the family score; the wrapper passes a masked copy of S to the original family_positions. This is masking "after the
   score is built" (the frame read at book.py 113 / 110 is the final score); R and S["C"] are never touched. The F2
   "hook point" of item 1 is therefore three wrappers (family_positions, trend_signal, x1_seasonal), plus two
   recording-only wrappers (run, cap_positions).
2. The Trend score is computed with v, not v* (item 2: "a graded Trend score keeps v"); for the 'sign' Trend of every
   config here v is not read, so this changes nothing now.
3. A config with a version grid, or with F2 and an xsmom weight > 0, is refused (NotImplementedError): a grid's Trend
   versions call estimate() with their own configs and read volatility in the graded score, and the xsmom score is built
   inline from R. The candidate and the single-rule configs have neither.
4. "Present" in F1 and F2 = not missing (pandas notna). The median includes the market itself; at least min_group = 3
   present. F1 floored mask = v* > v strictly.
5. F2 applies to every column of the book, including cm_aqr_ew (a Trend market; cm_ cost 4 bp, 5 rolls: line 4.8%) and
   the three sp_ columns (they hold no position, so their mask changes nothing). vbar = rolling(12, min_periods=6) mean
   of v*. A zero vbar would give h = inf (excluded); never seen.
6. Earning months for (i), (ii), (iii): months in the window where the book's net return exists. (i) uses
   pos.shift(1) x R_earn (the run's k = 1 returns).
7. (ii) uses the positions after the per-market cap recorded at cap_positions, the config's own gross_weights and
   gross_cap; "cut" = weighted gross > 5.0 strictly, at the decision month m-1.
8. (iii) cost charged = gross - net in the month (the engine's cost_mult x (trading + rolls + EM short borrow), as
   charged); the EM borrow is therefore included.
9. Twice-the-costs nets for H2 = 2 x net - gross (exact: positions do not depend on cost_mult; book.py 484), not two
   more runs; so the trial log has 10 rows (5 books x design / 2011-2026 runs).
10. H3 at 10% realised volatility: one static factor per book, 0.10 / (std x sqrt 12) over the common 1975-2010 months
    (not gm.stats.rescale's trailing 36-month form).
11. Design inputs are built with every loader cut at 2010-12-31 (gm_engine.Cut, as the registered sealed design runs)
    and then run with seal='design'; the 2011-2026 lines use an uncut build with seal=None (as live.py). The job prints
    the cells that differ between the two builds on design months (expected 0).
12. R13 era table: repairs2.era_mult(form 'a') read unchanged, applied to h by the month the cost is charged (decision
    month + 1, repairs2's own convention); printed for the candidate and F2 alone, described only.
13. F2 exits / re-entries: excluded at t and not at t-1 / the reverse; their cost = one-way cost x |position at t-1| /
    |position at t|, summed over the era, % of capital.
14. Gross notional by era: sum of |position decided at m-1| over earning months, mean and largest, unweighted and with
    the book's own weights; printed for the incumbent and the books with gross_weights.
15. GATE R reference: risk_run/candidate_net_2011-01_2026-09.csv ("month,net", 10 decimals) from the seal=None run.
16. Trial rows: trial "risk:<book>:<design|2011-2026>", family 'risk', fields from gm.stats.summary of that run's net,
    through gm.trials.log_row; the job checks the book / pod digest before and after (smoke: unchanged, 103 rows).
17. Kurtosis printed as excess kurtosis (pandas). PC record = gm/site_data/series.csv column book.
18. `--dry` runs every step on a synthetic panel (real names, name lists cut to its columns) into a temporary folder and
    a copy of the trial log; its printed figures are of invented data.

## What blocks the deciding run

Nothing in the code. Steps left: (4) the independent code check (CHECK_RISK_CODE.md) approved; then (5)
`python3 tools/gm_risk/run.py` from the repository root with cache/macro/raw = the store of the manifest (this
container's store matches it: 239 of 239 files, manifest sha256 ce51b176...). The run takes about 10 book runs plus two
input builds (roughly 5-8 minutes here) and writes gm/trials.csv, the report and the GATE R csv.

## After the independent code check (2026-12-10)
Check: docs/research/weakness_check/checks/CHECK_RISK_CODE.md, APPROVED WITH CORRECTIONS (its own rebuild of F1 and F2
matched the build in every cell; gm/ untouched).
- M1 done: the truncation test now also compares F2's h (tests/gm_risk_smoke.py, `risk_stages`: stage "F2 h"), because
  the checker's planted look-ahead in the 12-month mean moved h without flipping a mask cell. Full smoke re-run in the
  shared tree by the session lead: `GM RISK SMOKE OK | 100 passed, 0 failed | full | 586s`; truncation with the keys on
  PASS at all 8 cut dates with 10 stages (0 differing). No file under tools/gm_risk changed.
- M2: the deciding run is started from origin/main at the commit that holds this note, after `--check-only`.
- SHOULD S1 (sp_ columns printed apart) and S3 (report written in a finally block) would change tools/gm_risk/run.py
  after its check, so they are NOT made before the run; S2: gm.trials rewrites the file and turns 27 old CRLF rows
  into LF (content and the book/pod digest unchanged); S4 is cosmetic.
