# RECHECK_SITE_EXPORT_V3 (independent re-check of the corrections 0eae22f -> 1bc2f8d, gm_site_export_v3)

Scope: `git diff 0eae22f 1bc2f8d -- tools/bbgq tests/site_export3_smoke.py`, against the addendum registered first in gm/CHANGES.md (b76ae3d, 18:23; code 1bc2f8d, 18:26; the code commit only appends the "Code" paragraph). The repo was not changed: no edits, and no .pyc written (all runs used -B or sys.dont_write_bytecode). Cloud data: the sealed free-data run (design months 1975-01..2010-12) and the smoke-test mocks only.

## Verdict: APPROVED

## MUST FIX
None.

## Answers

**1. Gate 5 and the ranks (the must-fix): done, and it works.**
- `gate_carry_value` now defaults to `mf["carry_m"]` / `mf["value_m"]` (site_export3.py:461-462).
- `market_frame` builds `value_m` before the rank loop (:317) and ranks `carry_m` / `value_m` (:319).
- Sealed run, clean: PASS (carry 9,339 cells, value 8,015 cells, 4.4e-16).
- Planted errors, all FAIL:
  - value_m one month late: 3.0
  - carry_m one month late: 2.75
  - both late
  - value_m or carry_m of one market alone (bd_us_10y, fx_jpy, eq_us_spx)
- The 1.0.0 gate on the same plants: PASS. That was the defect, and it is now closed.
- Ranks do not change:
  - k, n and tie frames from 1.1.0 equal 1.0.0 (`DataFrame.equals` True for carry and value).
  - They equal the ranks of the printed measures within each block (diff 0, NaN pattern 0).
  - carry_m / value_m equal the engine frames C / V on block markets (diff 0).
  - The MK lines are identical (sha 7e56c899... for both libs).
  - The interim writer, rerun into scratch, gives rules_detail.csv.gz 52bddd6e... and rules_markets.csv 1759b93e..., byte-identical to before.
- This also holds on the PC, by construction. Block columns are a subset of R.columns (gm/book.py:131-133). The book's `total` and `pos` carry R.columns (gm/book.py, run). So on block columns carry_m ≡ C and value_m ≡ V, with no KeyError risk in `carry_rebuild` / `value_rebuild`.

**2. Gate LINES = V2 FRAME (site_export3.py:705-736; job :488).**
- **What it reads:** only the parsed MK lines (`pr`) and the v2 frames: sealed `mf_s_v2` for ≤ 2010-12 and holdout `mf_h_v2` for later months. That is the same split as `X2.splice`, whose lines are the ones the V2 FRAME = V2 RUN SHA gate checks.
- **Type of market:** taken from the market key (`X2.class_of`), the same function the v2 frame and the MKT table use.
- **Clean run:** PASS (432 months, 8,640 cells, max 8.6e-4, 0 failures).
- **Tolerance is right.** 5e-5 × lines + 1e-9 is the exact worst case for 4-decimal rounding.
  - Positions of equal size round the same way, so the errors add up. The clean run reaches 0.999 of the bound in one cell: 1980-08 stock-index trend, five lines at 0.01034994 / 0.00344998, all just below a half unit. 88 cells are above 0.9 of the bound, so any tighter rule would fail on clean data.
  - It cannot fail on clean data once gate 2 (≤ 1e-10) and EXPORT = SOURCE pass: each printed value is off by less than 5e-5, and the 1e-9 slack is larger than 1e-10.
  - Tolerance per cell: median 4.0e-4, max 9.0e-4 (≤ 18 lines). A typical v2 cell is 9.9e-3 (book cells 3.1e-2).
- **Planted errors on the sealed run:**
  - (a) Every line a month late: FAIL, 5,611 cells (5,672 if the last month is kept). Every line a month early: FAIL, 5,623.
  - (b) One market's lines all a month late: caught for 62 of 62 markets. The fewest failing cells is 52 (cm_brent), and no market is caught only at its first, last or gap months.
  - (b) One single line a month late: caught for 16,317 of 16,525 lines (98.7%; my fast version agrees with `gate_lines` on 40 of 40 samples). The 208 misses are tiny positions: largest field median 3e-4, max 1.1e-3.
  - (c) One market in the wrong type: caught for 186 of 186 (market, wrong type) pairs. Two markets of different types swapped: FAIL.
  - A line dated 1974-12: FAIL.
- **Job tail on the mocks** (the job's own sections 5-7):
  - Design lines a month late inside `long_rows`: EXPORT = SOURCE and the printed-form gate still PASS; **FAIL LINES**, STOP, no MK line.
  - One holdout line late: **FAIL LINES**, STOP, no MK line.
- **Can an empty month slip through?**
  - A v2 month with no lines: no. With zero lines the tolerance is 1e-9. Removing all lines of any design month is caught in 432 of 432 months, and no month has a non-zero v2 cell without lines.
  - Lines in a month where the v2 frame is empty: a blank v2 cell counts as 0. Such a month passes only if every type's sums are about 0, which happens in 0 of 432 months. Gate 2 also counts months with lines but no v2 frame.
  - Only exact cancellations inside one type of market pass at that level. On the sealed run: 1986-09 commodities, where cm_wti -0.0060 and cm_aqr_ew +0.0060 cancel; and 1999-07 stock indexes.
- **Limits (no change needed):**
  - The value column adds almost nothing: it is about 0 in 93% of cells because the ranks are demeaned. Book, trend and econ carry the test.
  - Swapping two markets' lines inside the same type passes every gate. The market names rest on the first checker's hand check of 11 market-months.

**3. NO MASKED RISK READING: correct** (site_export3.py:739-741; job :492-493).
- It counts lines whose risk reading is masked and not empty, which is exactly the lines that carry vendor_risk.
- The final STOP condition now includes `gl_[0] and nrisk == 0` (job :499). The MK, MKT, header, SHA and DONE lines print only after it.
- Sealed run: 0 lines. One planted mask: 1. A planted ('R', eq_us_spx) cell from 1995-01 to 1995-03: 3,423 lines.
- Job tail with that planted cell: FAIL NO MASKED RISK READING (1,220 lines), STOP, no MK line.
- The frozen A1 panel holds gold and corn return cells and a WTI carry cell (gm_a1_v2.txt: 4 admitted, 3 groups). Only a stock index's return cell sets a risk mask (:281-284), so the gate is expected to PASS on the PC.

**4. LIB_SHA: all five pins match the repo files.**
- holdout.py c5c9e6bc..., site_export.py fa29e3fd..., repairs.py d7a675ca..., site_export2.py 2ce921b3... (unchanged since 0eae22f), site_export3.py a76673a2e094defc...
- The job (f54f979b...), the interim writer (a5e7559a...) and the parser (351eb1d0...) match gm/CHANGES.md.
- build_engine.py still packages the lib and the job.

**5. Tests.**
- tests/site_export3_smoke.py: SITE EXPORT3 SMOKE OK, 24 PASS, 14.5 s.
- tests/site_export2_smoke.py: SITE EXPORT2 SMOKE OK, 21 PASS, 8.1 s.
- The full run_tests.py was not run.

**6. Side effects.**
- **Printed output:** two new gate lines and the VERSION string (site_export3-1.1.0). MK and MKT lines are unchanged. The parser reads only "PASS SITE EXPORT V3 GATES", STOP, DONE and the MK/MKT lines, so it is unaffected.
- **Earlier gates:** none is weaker. The final condition only gains two conditions. Gate 5 is equal on clean data and stricter on the printed frames.
- **PC (Python 3.15.0, numpy 2.5.4, pandas 3.1.1, per gm_site_export_v2.txt):**
  - No new imports.
  - Every pandas idiom used is already proven on the PC: `(b - a).n + 1` in gm/stats.py:271; `Series.get(t, np.nan)` on periods in holdout.py:513; `pd.concat`; `period_range`.
  - `gate_lines` takes 0.23 s for 16.6k lines.
- **Cosmetic only, not worth a re-pin before the run:** the job docstring (:13-20) and the lib docstring (:42) do not name the two new gates, and tests/run_tests.py:1118 still says "site_export3 1.0.0".

## Not blocking

1. The smoke test does not test the job's STOP on the two new gates. My job_tail_mock.py does; consider adding those two cases after the run.
2. The site side of the addendum (item 4: gm_site/rules.py, index.html) is not in this diff and is still open. It holds back publishing the per-market reasons, not the PC run.

## Evidence

Scripts and outputs in /tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/recheck_x3/:
- sealed_run.py (sealed run with both libs, pickle)
- plants.py with plants.txt and plants_run.txt
- job_tail_mock.py with job_tail_mock.txt
- ratio_cell.py, inspect_slip.py
- interim_run.txt and interim_out/
- smoke3.txt, smoke2.txt

Tokens used: about 135k.

## Plain summary

The fixes do what the check asked: the printed carry and value figures are now tested against the book, and a figure shifted by a month is caught.
The new check on the printed lines catches lines given the wrong month or the wrong type of market. The new rule stops the job before any licensed risk reading could be printed.
No printed number changes, every pinned file matches its hash, both tests pass, and the job is ready for its one PC run.
