APPROVED WITH CORRECTIONS

# Independent code check: risk candidate gm-3.0.0-risk (7e step 4)

Checker: a separate Opus agent, 2026-12-10, own clone of haing-dev/stock-screener at 74649e6 (= origin/main HEAD at the
time of the check) with a copy of the git-ignored store `cache/`. Spec: gm/CHANGES.md, entry "risk candidate
gm-3.0.0-risk", items 1-8 (referee-corrected). Code checked: tools/gm_risk/risk.py, tools/gm_risk/run.py,
tests/gm_risk_smoke.py, tests/run_tests.py (change in 74649e6), RISK_BUILD_NOTE.md.

Not done, as the brief requires: the deciding job (`python3 tools/gm_risk/run.py` with no flags) was not run. No return,
Sharpe, volatility of a book, loss or cost of the candidate or of F1 / F2 / F3 alone was computed for reading or printed
on the real store. On the real store I looked only at market volatilities, masks, positions, counts and PASS / FAIL
lines. The run measures were exercised on synthetic data only (`--dry` and hand-built cases). The figures printed by
`--dry` are invented data. This file holds no performance number of any new version.

Scratch (not in the repo): /tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/risk_check/
(chk_f1f2.py, chk_synth.py, run_plant.py, smoke_full.txt, f1f2_out.txt, fh_stage_clean.txt, holdout_smoke_with_risk_rows.txt,
dry.txt, checkonly.txt). My clone's gm/trials.csv was restored after the trial-log test (`git status` clean).

## Findings by job

### 1. gm/ untouched; wrappers removed on exit

- `git diff --stat 0a19ebc 74649e6 -- gm/` shows gm/CHANGES.md only (+128 lines). Nothing in gm/, engine_ref.json,
  gm_engine.py, repairs2.py, diag_a2.py or tests/holdout_smoke.py changed between 0a19ebc and origin/main.
- `run.py --check-only`: "GM CODE vs freeze record FREEZE_2026-11-28.json: IDENTICAL (21 files) | engine_ref.json
  IDENTICAL | A1_INCUMBENT hash 77374d7bef (frozen 77374d7bef)".
- `tests/holdout_smoke.py` passes ("HOLDOUT SMOKE OK", 39 PASS), also with 10 'risk' rows appended to gm/trials.csv
  (see job 6).
- I wrote my own uninstall test (chk_synth.py). An exception raised deep inside an engine run, inside the wrapped
  family_positions, and a KeyboardInterrupt inside `installed()` both leave every wrapped attribute restored
  (gm.vol.estimate, gm.book.family_positions / trend_signal / run / cap_positions, gm.signals.x1_seasonal). The stacks
  `_STACK` / `_FP` are empty afterwards and `capture()` is reset: PASS. A nested install is refused, and the outer
  install stays intact (risk.py 293-294, before the try).
- With the keys off, the wrappers installed give results bit for bit equal to the unwrapped engine, and the
  reproduction is 24/24 (smoke `--full` parts (b) and (d), below).

### 2. F1 (item 2): my own re-implementation, compared cell by cell

chk_f1f2.py implements F1 from the words of item 2 with plain Python loops and statistics.median. Groups are built
from the panel prefixes (eq_, fx_, cm_ except cm_aqr_ew) plus the three written note and bond lists. The input v is
gm.vol.estimate(R, A1_INCUMBENT, D) on the cached store, first with every loader cut at 2010-12-31 and sealed
(612 x 65), then uncut (804 x 65). My v* was compared with the frame the engine sized with, under the wrappers:

| config | inputs | v* cells | max abs diff | missing-pattern mismatches | floored-mask mismatches |
|---|---|---|---|---|---|
| candidate, F1 alone | design | 18,751 | 0.0 | 0 | 0 (750 floored) |
| candidate, F1 alone | uncut | 31,231 | 0.0 | 0 | 0 (1,153 floored) |
| F2 alone (v* = v) | both | as above | 0.0 | 0 | n/a |

- The median includes the market itself and only present values. min_group = 3 applies. cm_aqr_ew, the three sp_
  columns and the 5-year group are never floored (0 floored cells in those columns). v* is missing exactly where v is
  missing. vol_raw equals gm.vol.estimate exactly.
- Both position paths read v*: family_positions (single path) and family_positions(components=True) (version path)
  return v* (diff 0). The run wrapper refuses to continue if the engine's sizing frame differs from v* (risk.py 247).
- Per-market cap: _finish receives `vol` from family_positions (book.py 398 -> 465), which is v*. The alternative-
  commodity share (book.py 147-155, inactive) reads the same `vol`.
- The run output's `vol` is v* and `vol_raw` is v: smoke (a) "F1 run outputs", and (b) on the cached store.
- The Trend score keeps v. I checked this with a graded ('cont') Trend on synthetic data: the score is computed from
  v and the sizing from v*, matching a hand computation (chk_synth.py).
- The block-scaler and book-scaler formulas are untouched. They live in gm/book.py run / _finish, which are not
  edited, and the run wrapper calls the original with the same arguments.

### 3. F2 (item 3): my own re-implementation, the mask, and the class behaviour

- My h_i(t) = 2 x c x (n + 1) / vbar, with c and n from gm.book.cost_bp and vbar = the mean of the present v* in
  rows t-11..t (at least 6 present), with a strict > 0.10. Compared with the builder's frame: h max abs diff
  2.2e-16, 0 missing mismatches, and 0 mask mismatches in all four config x input cases. Design: candidate 661
  excluded cells, F2 alone 693.
- Every family's final position is missing at every excluded cell, in both position paths and in every family and
  class (0 present cells). R and S are unchanged after the calls (DataFrame.equals), on the real store and on
  synthetic panels.
- Carry is masked after X1: smoke (a) shows that masking before X1 would change later months and that the code masks
  after it. The econ and value scores are masked on a copy of S (they are the built scores the engine reads
  directly). Trend is masked through the wrapped trend_signal.
- My synthetic tests (chk_synth.py, 19 of 19 PASS):
  - In a class of 4 with one market excluded, the econ and trend positions of the other 3 are x 4/3 before the block
    scaler.
  - The 'cs' value rank is taken over the remaining 3.
  - A 'cs' class left with 2 holds nothing (smoke (a)).
  - Carry 'half' in a class of 3 left with 2 holds 0.5 x sign only.
  - A whole FI class excluded for 136 months: every family's FI frame holds nothing, and the FI block returns are
    missing in the following months.
  - The final book position is exactly 0 (not missing) at the excluded cells after warm-up.
  - The exit trade equals |pos(t-1)| and the re-entry trade equals |pos(t)|. The engine's cost line equals my hand
    formula (one-way x trade + rolls) in those months, so both trades are costed.

### 4. F3 (item 4)

- The weights are written in full for the 65 columns: 0.2 for the five notes up to 2 years, 0.5 for bd_us_5y and
  st_gb_5y, 2.0 for bd_us_30y, 1.0 otherwise (`--check-only` CONFIG line). The job's NAMES check stops on any
  mismatch with the panel columns (validate_config).
- The weighted sum is taken after the per-market cap (book.py _finish 465-469). gross_cap stays 5.0, inherited from
  A1_INCUMBENT. Synthetic check: final = after-cap x min(1, cap / weighted gross).
- The unweighted gross notional by era (mean and largest) is printed beside the weighted one (run.py gross_notional /
  _touch_lines).

### 5. Point in time

- `python3 tests/gm_risk_smoke.py --full` in my clone: **GM RISK SMOKE OK | 100 passed, 0 failed | full | 831s**.
  Reproduction 24 of 24 PASS (max abs diff 0.0). TRUNCATION TEST (keys on, 8 cut dates) PASS (654 s). Cached store:
  v* missing exactly where v is missing; final position 0 in 644 excluded market-months; both position paths agree;
  F1 floored 750, F2 excluded 661.
- Judgement on test (c):
  - **F1 group median.** A planted full-sample median in floor_vol (scratch copy) is CAUGHT: FAIL at 1993-12-31 and
    2002-12-31, with v*, the F1 mask, positions and family positions differing.
  - **F2 12-month mean.** NOT caught as built. A planted centred window (`rolling(..., center=True)`, reading 6
    months ahead) PASSES (c) at 1993-12-31 and 2002-12-31. The reason is that (c) compares the F2 mask but not h, and
    the look-ahead moves h without flipping any mask cell near T.
  - With the stage "F2 h" (bk["f2_h"]) added to risk_stages, the same plant FAILS (171 cells at 1993-12-31). The
    unchanged code PASSES the strengthened test at all 8 cut dates (10 stages, 0 differing, 553 s).
  - Correction M1 below.
- **A market entering the panel later.** (c) compares every column at months <= T. A rule that read a later
  market's data would differ between the cut and full builds, and _frame_diff counts missing-pattern mismatches.
  - A planted "members ever present" count for min_group passed (c). The cause: it changes v* in the same 19 early
    cells at every cut, because the group members it counts are already present by 1980-06. That is a rule
    deviation, not a leak at these cut dates.
  - Deviations of that kind are caught by the cell-by-cell re-implementation (job 2), which matched exactly. Limit:
    the first cut date is 1980-06-30, so (c) cannot see anything that acts only before it.
- **Sealed design run.** The job builds the design inputs with every loader cut at 2010-12-31 (gm_engine.Cut). It
  stops with SealBreach if any value after the seal reached R or D, then runs seal='design', and gm.seal.check_output
  guards the outputs; the wrapper seal-checks vol_raw / f1_floor / f2_excl / f2_h too (risk.py 280-283).
  build_inputs ran here (inputs only, no book): the cut and uncut builds agree on every design month (R 0, D 0, S.E 0,
  S.C 0, S.V 0, days 0 cells differing).

### 6. The deciding job (item 6)

- **Manifest.** `--check-only` on the store: MANIFEST sha256 = the registered ce51b176...; 239 / 239 files ok; PASS.
  On a scratch copy of the store, with one byte changed in IR3TIB01CAM156N.csv: "DIFFERS ... MANIFEST CHECK FAIL ...
  STOP: the input store differs from the manifest. Nothing was run." (rc 1). An added file gives NOT IN MANIFEST and
  STOP; a removed file gives MISSING and STOP. In main(), the manifest check and print_config come before any build.
  No gm loader fetches from the network (only P.RD / P.RAW / gm/data are read).
- **Order.** Sealed design runs first (run_books(design, "design")), then seal=None. The incumbent is
  gm.config.A1_INCUMBENT on the same inputs.
- **Measures, each checked against a hand-computed synthetic case (11 checks):**
  - (i) is the minimum of pos.shift(1) x R_earn (the k = 1 returns) over months with net present and all markets.
    Months outside the window or without net are excluded. A tie fails (strict >).
  - (ii) aligns the cut to the decision month m-1. It uses the book's own weights, ignores months without net, and
    treats a weighted gross of exactly 5.0 as not cut. An incumbent share of 0 counts as held.
  - (iii) = (mean of gross - net) x 12 / (std of gross x sqrt 12) over months with net present. A tie holds.
  - net2x = gross - 2 x cost.
- **decide().** All 12 combinations map correctly: 7a when RISK and RETURN hold, 7b when RISK holds and RETURN does
  not, 7c when any RISK measure fails. A RISK value that cannot be computed gives 7c; a RETURN that cannot be computed
  gives 7b; 'identical' holds; lb95 = -0.10 does not hold.
- **RETURN.** `ST.paired_sr_test(ni_, nc_, n=10000, block=6, seed=CF.TEST_SEED)` on the 1975-01..2010-12 slices of
  the sealed run, which pairs common months inside the function. Fewer than 24 months gives lb95 nan, so the RETURN
  does not hold. gm.stats.noninferiority(inc, cha, inc2x, cha2x) is printed and does not gate. H3 at 10% is printed
  with static factors.
- **Printing order.** The design block, the DECISION line and the consequence come first, then the design reported
  lines (all five books, touched counts, R13 table), then the 2011-2026 block.
- **GATE R reference.** risk_run/candidate_net_2011-01_2026-09.csv ("month,net", 10 decimals) from the seal=None
  run, with path and sha256 printed.
- **Report path.** docs/research/global_macro/review_2026-12-10/risk_run/RISK_RUN_REPORT.txt.
- **Trial log.** 10 rows, family 'risk', through gm.trials.log_row. The digest is checked before and after: UNCHANGED
  (6c3d104e..., 103 rows). With these rows in gm/trials.csv, tests/holdout_smoke.py still passes. One side effect
  (S2): log_row rewrites the whole file, and the 27 existing rows that carry CRLF endings (rows 51-77) come back
  with LF. The content and the digest are unchanged, but the commit will show 27 historic rows as modified.
- **Can a 2011-2026 number influence the consequence?** No. decide() reads only the design-run measures. The design
  inputs come from the cut build, and the seal=None runs share no state with them (installed() is re-entered per run
  set; the caches are cleared between builds). The only link is that an exception in a 2011-2026 run stops the whole
  job before printing, which 7f allows ("not published until ... lines exist").
- **`--dry`.** It runs every step on the synthetic panel (rc 0, "JOB DONE"), writes the report, the GATE R csv and a
  trial-log copy into the --out folder, and leaves the repository untouched.

### 7. The builder's choices

| # | choice | verdict |
|---|---|---|
| 1 | econ / value masked on a copy of S; three wrappers | CONSISTENT WITH THE ENTRY: S["E"] / S["V"] are the built scores the engine reads; S["C"] and R untouched (verified) |
| 2 | Trend score with v | CONSISTENT ("a graded Trend score keeps v"); verified with a graded Trend |
| 3 | grid / F2 with xsmom refused | CONSISTENT: the candidate and the single-rule configs have neither (xsmom 0.0); refusal raises before any number |
| 4 | present = notna; floored = v* > v | CONSISTENT |
| 5 | F2 on every column incl. cm_aqr_ew and the sp_ columns | CONSISTENT: item 3 says "each market i with a column in the book"; the referee's arithmetic lists cm_aqr_ew at 4.8%. cm_aqr_ew is never excluded on this store; the sp_ exclusions change no position (see S1 for the counts) |
| 6 | earning months = net present | CONSISTENT ((ii) says so explicitly; (i), (iii) "earning months") |
| 7 | (ii) on positions after the per-market cap, own weights, strict > 5.0 | CONSISTENT |
| 8 | cost charged = gross - net (incl. EM borrow) | CONSISTENT: equals cost_mult x (tc + borrow) shifted, as _finish charges it; differences are rounding only |
| 9 | twice the costs = 2 x net - gross | CONSISTENT: positions do not depend on cost_mult in _finish; exact up to rounding; H2 is printed only |
| 10 | H3 at 10% with one static factor per book over 1975-2010 | CONSISTENT ("rescaled to 10% realised volatility over 1975-2010") |
| 11 | design inputs with every loader cut at 2010-12-31, then seal='design' | CONSISTENT ("nothing after 2010-12-31 is read"); cut and uncut agree on design months (0 cells) |
| 12 | R13 table = repairs2.era_mult form 'a', by charged month t+1, applied to h | CONSISTENT (descriptive only; repairs2 read unchanged, sha printed) |
| 13-18 | exits/re-entries, gross notional, GATE R file, trial rows, excess kurtosis, --dry | CONSISTENT (S1 on the counts) |

No choice needs a new entry.

### 8. Other points

- The shared working tree /home/claude/stock-screener is at 0edd71b, which does not contain tools/gm_risk/risk.py,
  run.py or the smoke test (only the manifest). The deciding run must start from a tree at origin/main (74649e6 or
  later with M1). I ran `git fetch` there; this updated remote refs only, not the working tree.
- Cosmetic: the smoke (a) label says "62 grouped names" but the check asserts 61, which is the correct count.
- Under pandas 3, `DataFrame.stack()` keeps missing values. largest_loss still returns the true minimum (missing
  values sort last), and an all-missing window gives nan, which counts as failed.
- Nothing else found that should stop the run.

## Corrections

1. **M1 (MUST, before the run) Truncation test must compare h.** In tests/gm_risk_smoke.py, risk_stages, add F2's h
   as a stage:
   `"F2 exclusion mask": bk["f2_excl"].astype(float), "F2 h": bk["f2_h"], "positions": bk["pos"]}`
   Then re-run part (c), or `--full`, and record the result in the build note.
   - Why: without this stage, a look-ahead in F2's 12-month mean that does not flip a mask cell passes (c) (planted
     centred window: PASS).
   - With the stage, the plant fails, and the unchanged code passes at all 8 cut dates (10 stages, 0 differing; the
     checker's run).
   - This changes the test only, not tools/gm_risk or any definition, so no new entry is needed.
2. **M2 (MUST, before the run) Run from the checked code.** Run step 5 in a tree at origin/main containing 74649e6
   plus the M1 commit, with no change to tools/gm_risk/*.py since 74649e6. Run `python3 tools/gm_risk/run.py
   --check-only` first; it must print MANIFEST CHECK PASS and GM CODE ... IDENTICAL. The shared working tree is at
   present behind (0edd71b).
3. **S1 (SHOULD)** In run.py _touch_lines and exits_reentries, print the F2 counts for book markets separately from
   the three sp_ columns, which hold no position (design: 123 of the candidate's 661 excluded cells are sp_). A
   simple way is `[c for c in mask.columns if not c.startswith("sp_")]`. Otherwise label the line "incl. the three
   spread columns (no position)". This is descriptive; no consequence depends on it.
4. **S2 (SHOULD)** Trial log line endings. gm.trials.log_row rewrites the file and turns the 27 CRLF rows (51-77)
   into LF. Either say so in the commit message of the run record ("27 rows' line endings normalised, content
   unchanged; digest unchanged") or append the 10 rows with the csv module in append mode, keeping the same columns.
   The digest check in append_trials stays as it is.
5. **S3 (SHOULD)** run.py writes RISK_RUN_REPORT.txt only at the end. Write it in a `finally` block (or line by line)
   so that a fault after the decision lines, for example in save_gate_r or append_trials, still leaves the printed
   record on disk.
6. **S4 (SHOULD, cosmetic)** tests/gm_risk_smoke.py: change the label "62 grouped names" to "61 grouped names".

## In plain words

The code does what the registered rules say. I rebuilt the volatility floor and the cost ceiling myself, and they
match the builder's in every cell. The frozen engine is untouched, and the deciding job cannot be swayed by the years
after 2010. One gap: the time-travel test would not have noticed if the cost ceiling's 12-month average had peeked
ahead. A one-line test addition closes it, and with that addition the code still passes. Add it, run from the checked
code, and the deciding run can go ahead.
