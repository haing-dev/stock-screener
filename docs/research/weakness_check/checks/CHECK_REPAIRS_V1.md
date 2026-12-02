# CHECK_REPAIRS_V1: independent check of PC job gm_repairs_v1 (before it runs)

Checked: gm/CHANGES.md entry "Weakness-check repairs, PC job gm_repairs_v1" (items 1-9 and the "Code and cloud gates"
note), TESTING_PROTOCOL 7.13 and 7.14, WEAKNESS_REGISTER R05 / R17 / R18 / R21 / R27 / R33; code at main 9daa48f:
tools/bbgq/lib/repairs.py 1.0.0 (sha256 b23064dd...), tools/bbgq/jobs/gm_repairs_v1.py (5649f68b...),
tests/gm_repairs_smoke.py, the build_engine diff (de36679: packages lib + job only); patterns reused: holdout.py
(Unlock, build, run, same, window_end, criteria), site_export.py (SiteUnlock), core_v1.py, rebuild_s4.py, gm/book.py,
gm/execution.py, gm/vol.py, gm/panel.py; committed reports gm_core_v1.txt, gm_a2_v1.txt, gm_holdout_v1.txt.
`python3 tests/gm_repairs_smoke.py`: GM REPAIRS SMOKE OK (all checks PASS, 12.5 s). LIB_SHA pins equal the repo files;
the CHANGES note's hashes match.

## Verdict: APPROVED WITH CORRECTIONS (2 must-fix before the run, both print-only; the rest can wait)

## What holds

Safety
- RepairsUnlock: subclass of holdout.Unlock, does not call its constructor; needs freeze sha256 = FREEZE_SHA, the marker
  PRESENT, header naming report-lines sha 4f6e71dc..., body of 101 lines hashing to it; `mark()` raises. No code path
  calls `mark`, constructs `holdout.Unlock`, or writes (A1.build does not save; `a1_panel.save_panel` is not called;
  only `ensure_free_inputs` rewrites, as registered). `sys.dont_write_bytecode` set before lib imports.
- No holdout verdict: the CRITERION lines are recomputed only inside `gate()`, which prints PASS/FAIL and the index of
  the first differing line, never line content. No VERDICT line is formed.
- STOP order: freeze -> marker present -> lib pins -> holdout report block -> gm code / data / freeze items / A2 and Core
  reports / free inputs -> sealed reproduction gates (S3, S4, challenger) -> unlock -> panel identity, unsealed = sealed
  (<= 2010-11), E = 2026-09, CRITERION gate, A1 cells <= 2010-12 -> items. Every gate failure calls `stop()` before the
  items header; item failures print "<id> | NOT COMPLETED" with frames only.
- Print rules: every item value is a book / part / family aggregate or synthetic; R33, R21, R27, R17 use the 60-month
  cell rule; R18 prints dates and counts only (values read only to drop non-numeric rows, as gm.panel does). No
  Bloomberg / LSEG value or per-market return is printed.

Correctness
- R05: `core_books` and `s3_detail` are core_v1.report's books and `gm.stats.tail_test(without, with)` on
  `core_v1._cut` months exactly; breach flags mirror tail_test's pass condition (strict `<` vs `>=`). Value-out form =
  {trend, carry} equal-risk book; without trend = carry alone, without carry = trend alone (as registered). Deciding
  months on the common months with gm.stats.maxdd's convention. Synthetic: `garch_t` identical to power_3_3 (diffed),
  GEN identical, parts = SR x 10%/12 + 10%/sqrt12 x z (annual Sharpe = SR), books scaled to 10% by full-sample vol,
  cells and 2-part forms as registered.
- S3/S4/challenger/CRITERION gates compare against the committed lines (3 / 3+2 / 3 / 6 lines, prefixes unique in each
  report; RB.VERSION string = rebuild_s4-1.1.0 as committed).
- R33: d_sr = rb_sr - eng_sr; d_mean = (rb_mean - eng_mean) x 100 with means already x 12 (%/yr); own windows per
  series, common-month Sharpes and correlation. No pass mark.
- R21: CF.A2_CHALLENGER (gm-2.2.1-a2-challenger), holdout run via holdout.run k = 1, gated by the A2 lines (design) and
  unsealed = sealed (<= 2010-11); window 2011-01..E via holdout.cut.
- R27: groups match the registration; all 21 names exist in gm/panel.py; RT = exactly the markets whose return reads
  rate3m GB / EZ (equities EZ/GB, bd_gb_10y, st_gb_5y, st_de_2y via "EZ", fx_eur, fx_gbp); DE and FR 3-month series
  run to 2026-09 in the cache, so their omission is right. Columns leave both R and the daily panel; S is passed
  unchanged (family_positions keeps only columns of R); vol is per column. Design runs on the sealed panel.
- R17: `book_scaler` + `positions_from` copy gm.book.run (non-parts path) and `_finish` line for line (block scalers,
  `_fw`, active, raw on k = 0 R, 36/24 window, shift(1), market cap, gross cap); fam_pos = by_fam x s x shrink as the
  engine; contributions = fam_pos_f(t-1) x R_earn(t); caps = gross - sum, costs = gross - net; Sharpe contribution =
  mean x 12 / (sd ddof 1 x sqrt 12), so terms add to the book's Sharpe (same ddof as holdout.sharpe). Scaler eras on
  decision months; corr uses s(t-1) vs net(t) filtered on net months = corr(s(t), net(t+1)).
- Windows: design 1975-01..2010-12, holdout 2011-01..E (inclusive), identity to 2010-11 (holding cut), E = 2026-09
  gate. No look-ahead found (all reads causal or on frozen inputs). Units consistent (%/yr, points, months).

## Corrections

1. MUST-FIX before the run. tools/bbgq/jobs/gm_repairs_v1.py line 347 (`r05_line`): every R05 line ends with
   "S3 PASS" / "S3 FAIL", including the two Value-out lines. For the registered form that quotes the registered result;
   for the Value-out form it is a NEW pass/fail verdict on an unregistered form, against entry item 3 ("no label,
   verdict or rule word except quoting a registered one"), and it invites a relabel of trend/carry. Fix: print the
   S3 word only on the registered-form lines (e.g. "registered S3 FAIL"), and on Value-out lines print the breach
   words only (already there) plus "(descriptive, no verdict)". Update the smoke test's line check.

2. MUST-FIX before the run (additive print). repairs.py lines 367-374 (`missing_design`) + job lines 462-489 (R18
   TOTAL): cm_aqr_ew is a column of the free panel that ENDS BY RULE at 2000-12 (gm/panel.py `R["cm_aqr_ew"] =
   ... .where(GRID <= 2000-12)`), so 2001-01..2010-12 (120 months) are counted as "missing" and a GAP line is printed
   for them. The registration says "interior missing months"; the holdout half already stops at the last value. The
   TOTAL line would overstate gaps by ~120 market-months and not be comparable with META's 358 / CHECK_CORE's 373.
   Fix: print per market the trailing run after its last value <= 2010-12 separately ("ends yyyy-mm, trailing n"),
   count interior months only up to that last value (a missing 2010-12 counts as interior only if the market has a
   value in 2011+ on the holdout panel), and print the TOTAL both without and with trailing runs. Adjust the smoke
   check "a missing 2010-12 counts" accordingly.

3. Should fix (text only; else state it in the write-up). Job lines 396-398 (R27 header): "other markets' signals
   unchanged" is true of the scores (S), but removing columns re-forms carry v2 and value ranks inside the class
   (G.cs_rank), the per-class 1/n sizing, block scalers and the book scaler (gm/book.py 126-146, 404-413). Suggested
   wording: "other markets' scores unchanged; ranks, class sizing and scalers re-formed over the remaining markets as
   coded". Matches the registration's "the book re-sizes as coded"; no number changes.

4. Can wait. Job section 1 (lines 92-94) checks only that the marker EXISTS; its header/body hash is checked in
   RepairsUnlock after the whole sealed part (A1 build, 5 Core books, rebuild, 5 S4 parts, the gridded challenger). A
   changed marker would STOP late. Cheap: call `SE.read_marker` + the same sha/len test in section 1. Low risk (the
   marker passed SiteUnlock on 2026-12-01).

5. Can wait. repairs.py line 581 (`ident`): the identity "sum + caps - costs = net" is true by construction (caps and
   costs are residuals), so it cannot fail except through NaN; the substantive checks are pos_diff and fam_diff. The
   write-up should call "caps" "residual from uneven clipping (per-market and gross caps vs one shrink factor)". The
   smoke mock should include a binding per-market cap so a non-zero caps term is exercised.

6. Can wait. repairs.py line 601: a family's "own Sharpe" uses the book's months with zeros where the family holds
   nothing (fillna 0); say so in the write-up. Job line 341 (`r05_line`) prints values without the 60-month guard;
   every expected n is >= 403, so no breach, but a guard is cheap.

7. Note. R17's design check "Sharpe = 1.439" is not an explicit gate; it is covered by DG.as_run (A2 report, 3
   decimals) on the same series and the printed figure.

## Plain summary
The job is safe: it cannot write or move the holdout marker, cannot produce a new holdout verdict, stops before any
result if anything differs from the frozen record, and prints only whole-book or synthetic figures. The calculations
match the engine and the registered definitions. Two printed lines need a small change first: the "tail test without
Value" lines must not print a PASS/FAIL word (that would be a new, unregistered verdict), and the commodity-gap count
must not count the AQR index's planned end in 2000 as 120 "missing" months.
