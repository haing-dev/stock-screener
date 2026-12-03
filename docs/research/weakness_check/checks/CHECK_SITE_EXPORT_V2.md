# CHECK_SITE_EXPORT_V2 (independent check, commit 0c874ad, 2026-12-03)

Scope: tools/bbgq/lib/site_export2.py (site_export2-1.0.0), tools/bbgq/jobs/gm_site_export_v2.py,
tools/bbgq/site_positions_from_report.py, tests/site_export2_smoke.py, against gm/CHANGES.md "Site v2" item 4 and
"Code and cloud gates, item 4". Nothing in the repo was changed. Helper scripts in this folder: handcheck.py (mock),
cloud_design.py, single.py, caps0.py, voltrunc.py (sealed free-data cloud run, design months only; no market return
printed).

## Verdict: APPROVED WITH CORRECTIONS

The code does what item 4 says; my independent recomputation agrees to 1e-17; timing matches the site's convention;
pins match; smoke test passes. One conflict with the letter of the registration must be closed before the run.

## MUST FIX before the PC run

1. Single-market class contributions (registration: "NO per-market return or contribution is shown").
   site_export2.py:204-205 prints c_<class> = sum over the class of pos(t-1) x R_earn(t). When a class holds exactly
   one earning market, that value IS one market's contribution. Evidence (single.py, sealed free-data design run):
   cm has exactly one earning market, cm_aqr_ew, in 134 months 1975-01..1986-02 (231 months with <= 2). On the PC the
   A1 panel adds Bloomberg cells (corn, gold returns, WTI c2), so a single- or two-market cm month could also carry a
   vendor-sourced return x position. Fix (both parts, before the run):
   (a) write an addendum under the Site v2 entry in gm/CHANGES.md stating that a class contribution in a month with
       one earning market equals that market's contribution, that this is allowed only for design months and
       free-data (non-A1) returns, and that the site labels such months;
   (b) in gm_site_export_v2.py, in section 5 before "PASS SITE EXPORT V2 GATES", add a gate: for each class and month
       count markets with pos(t-1) != 0 and R_earn(t) present; print one line per class
       `SINGLE-MARKET CLASS MONTHS | <class> | n <n> | <first>..<last> | markets <keys>`; STOP (no POS line) if any such
       month is after 2010-12 or its single market's return in that month is an A1 extension cell (a1["added"]).
       Record the new job sha256 in CHANGES (the lib and its pin can stay unchanged if the gate lives in the job).

## SHOULD FIX (can wait)

1. Add one non-tautological attribution gate (job section 5): in earning months whose positions (set at t-1) were not
   capped (engine pos(t-1) = total(t-1) x s(t-1) exactly), |caps| <= 1e-12, and in uncapped decision months each class
   total = sum of its four part exposures (1e-12). caps0.py on the design cloud run: 201 of 432 months uncapped, caps
   there 2.8e-17 (elsewhere up to 3.6e-02), class total - parts there 5.6e-17. This catches a wrong lag or a wrong
   family grouping in the parts, which the registered identity gates cannot (see Q3).
2. Parser (site_positions_from_report.py:79-103): also require the last month = 2026-09 and 621 rows (or >= the
   registered E), and no market repeated within a row's top six. A report whose POS lines stop early but carry a
   matching POS SHA is accepted today (handcheck.py, "TRUNCATED end": rc 0).
3. Timing text: line 2010-12's contributions come from the sealed run, whose k = 1 holding is cut at the 2010-12-31
   close; the 2011-01 first-day return of the 2010-11 positions appears on no line (same as series.csv, so the book
   gate holds). The POS HEADER says every line t runs "to the close of the first NYSE day of month t+1". Do not change
   the header (pinned in lib and parser); say it on the site's method note instead.
4. Section 4: the unlock try only catches FreezeMismatch / MarkerMissing / MarkerMismatch
   (gm_site_export_v2.py:260-263); any other exception prints a raw traceback with its message. Wrap it like the other
   sections (stop(frames(e))). Same as gm_repairs_v1, so low risk.
5. Top values print "%+.4f": a market with |pos x vol| < 0.00005 shows "+0.0000" and loses its sign
   (site_export2.py:265). Only in months with very few positions; print more decimals or skip such entries.

## Notes

- Column ORDER differs from the interim file (interim: part-major eq_trend, bd_trend, ...; PC: class-major eq_trend,
  eq_carry, ..., as registered in (f)). paper.load_positions reads by name, so no effect. Same column set.
- The PC export starts at 1975-01; the interim file starts at 1974-12. held_rows for an episode starting 1975-01
  returns None; no registered episode starts before 1979-10.
- Part exposures use fam_pos (one book-wide cap shrink per month) while caps bind per market, so class totals minus the
  four parts (the caps leftover) are up to 0.058 (cm) in design months, and in 3 of 432 months cm's total and the sum
  of its parts have opposite signs. The "caps" contribution is an attribution residual (up to 3.6 points in a month),
  not a cost of the caps. Label both that way on the site.
- Exposures are annualised stand-alone risk (vol = out["vol"], annualised; median 0.127 in 1990-2010 design months),
  signed sums inside a class: long and short in the same class net out; it is not the class's risk.
- fx_* is long the foreign currency vs USD (gm/panel.py FXM, daily.py inverts quotes): positive fx exposure = short the
  dollar. bd includes st_* (2-5 year notes). cm includes cm_aqr_ew, a basket of the same commodities.
- Unsealed = sealed for position x vol is safe: the volatility estimate is unchanged by truncation (voltrunc.py: cut at
  2005-12, diff 0, missing pattern 0).

## Answers

1. Registration conformity / print lines. Lines the job can print: banner, END, STOP (status); freeze, marker, lib
   pins, holdout report, BOOK_REF, versions, gm code, gm\data, free inputs, freeze items, A2 / Core report lines
   (status); "A2-final book as run" (registered aggregates already in gm_a2_v1: design Sharpes); free arm vs reference,
   A1 PANEL ID, BOOK STRUCTURE (counts, family names), R17 REPLICATION (diff statistics), unlock line, HOLDOUT PANEL =
   A1, UNSEALED = SEALED (diff statistics), window rule, CRITERION reproduction (PASS/FAIL + index of the first
   differing line only, never the line), A1 late cells (count), MONTHLY IDENTITIES, BOOK NET, EXPORT = SOURCE,
   GATES (gate/status); POS HEADER, POS lines, POS SHA, DONE (registered aggregates). STOP texts carry counts, family
   names or exception type + code frames with numbers scrubbed (frames()). No per-market return, price or
   contribution field exists in FIELDS; the only per-market numbers are the registered top-six pos x vol. NOT
   registered in substance: c_cm in single-market months (MUST FIX 1).
2. Seal and unlock. Export2Unlock calls SiteUnlock's checks, prints its own line, mark() raises; the job never opens a
   file for writing (only ensure_free_inputs as in every job; smoke: marker unchanged, no .pyc). HO.build (the only
   2011+ read) runs after sections 1-3 have all passed (each failure -> stop -> sys.exit before it). Every export gate
   STOPs before section 6; sl is printed only after "PASS SITE EXPORT V2 GATES". Smoke "reference 1e-6 off" -> STOP,
   no POS line. No path prints POS lines after a failed gate.
3. Decomposition. Exposures: pos(t) x vol(t), vol = bk["vol"] (annualised, the estimate the caps use), same frame for
   totals and parts (site_export2.py:188-200). Totals use pos (final, capped); parts use fam_pos (by_fam x s x shrink).
   Contributions: pos.shift(1) x R_earn = the engine's gross (book.py:478, lag 1, R_earn = k = 1 returns of
   execution.k1_returns). Gates: class identity = re-grouping of the engine's own products (tautology except that it
   proves every held market is in a class); parts + caps - costs = net is a tautology (caps := gross - parts, costs :=
   gross - net); R17 replication is a real re-formation of positions and fam_pos (shares B.family_positions and
   B.cap_positions, so it checks the composition, not the families); unsealed = sealed and the BOOK NET gate against
   series.csv (made by gm_site_export_v1) are real cross-checks of net and splice but say nothing about attribution.
   A wrong part lag or a mis-classed market would pass; SHOULD FIX 1 closes that.
4. Top six: ranked by |pos x vol| of the book position, sign kept, ties by key, zeros and NaN dropped. Synthetic row
   (handcheck.py): fx_a and fx_b tie at 0.02 with eq_a at -0.02 -> order cm_z, eq_a, fx_a, fx_b, st_x, cm_y; bd_q (0)
   and eq_c (NaN) dropped. Correct.
5. Hand check (handcheck.py, own code, mock panels, months 1979-10, 1995-06, 2010-12, 2011-01, 2013-07, 2016-10, both
   sides of the splice): all 16 part exposures, 4 class totals, 4 class and 4 part contributions: diff 0; caps 8.7e-18;
   costs recomputed independently from positions with book.cost_bp (trades, rolls, EM borrow): 3.0e-18; top six equal.
   pos(2010-12) holdout = sealed (0); R_earn(2010-12) differs between runs (holding cut), so line 2010-12 must come from
   the sealed run, as coded.
6. Parser: refuses a STOP line (before or after the SHA), missing gates line, missing done line, wrong POS SHA, a gap,
   a duplicate month, a wrong field count, a wrong period label, a malformed month, a changed header (smoke). Accepts a
   report that ends early with a consistent SHA and a duplicated top market (SHOULD FIX 2). Output loads with
   paper.load_positions: source "pc" (first line not "#"), 502 mock months, contrib present; held_rows(1979-10..1982-08)
   -> rows 1979-09..1982-07; held_rows(2010-12..2011-03) -> 2010-11, 2010-12, 2011-01, 2011-02 (crosses the splice);
   row m = set at month-end m, contributions on row m = earned in m: agrees with paper.py and the registration.
7. PC first run: input paths (cwd lib/pylib, BBG_WORK, RESULTS_DIR, lib\FREEZE, results\gm_holdout_v1.txt) and the
   gate sequence are those of gm_repairs_v1 (diff: S3/S4/challenger gates and core_v1/rebuild_s4 dropped, structure /
   R17 / export gates added). Repo sha256 = pins: holdout.py c5c9e6bc, site_export.py fa29e3fd, repairs.py d7a675ca
   (all as pinned by gm_repairs_v1, which passed on the PC), site_export2.py 2ce921b3; job abe72e93 and parser
   656a8813 = CHANGES. repairs.py imports core_v1 only inside functions decompose does not call. Imports: stdlib,
   numpy, pandas and the deployed libs; nothing new. Only new PC file: lib\site_export2.py (+ the job). No Windows path
   issue found. RP.FAMS = the four parts, so r17_check's parts test holds; families on the cloud run: carry, econ,
   trend, value; sp_* (3 markets) hold nothing; structure PASS; R17 diffs 0.
8. tests/site_export2_smoke.py: SITE EXPORT2 SMOKE OK (all checks PASS, ~5 s).
9. Misleading-reader risks: single-market class months (MUST FIX 1); caps leftover and caps contribution are
   attribution residuals, sometimes large; signed class sums net long against short; fx sign = against the dollar;
   bd includes 2-5 year notes; cm includes the AQR basket next to its own constituents; the 2010-12/2011-01 one-day
   gap (SHOULD FIX 3). No month without positions in 1975-01..2010-12 on the cloud run.

Approximate tokens used: ~150k.

In plain words: the export code is correct and safe to run once one thing is fixed. In the early years the
"commodities" line holds just one market, so its monthly gain is really that one market's gain, which the rules say
must not be shown; write that down as allowed (for old, free-data months only) and make the job stop if it ever
happens with paid data or after 2010. Two smaller improvements would make the check of the split by rule stronger and
the file reader stricter.

## Re-check of the corrections (commit 94e7d17): APPROVED to run
- Hashes: job 1c7880a4..., parser 3307d8e1..., lib 2ce921b3... unchanged = CHANGES "Corrections applied".
- single_gate = MUST FIX 1 exactly; "earning market" = the terms that enter c_<class>; prints class, count, span, keys only.
- split_gate = SHOULD FIX 1; real (smoke: lag +1 and class regrouping FAIL); uncapped months are exact (factor 1.0), no
  false-STOP margin issue; holdout need=False.
- gates2.py (job functions exec'd on the sealed free cloud run, pandas 3.0.5): single gate PASS with E as Period or
  str and realistic a1["added"] formats (('R'|'C', market): (first, last, n)); planted R cell on cm_aqr_ew -> FAIL (7);
  split gate PASS (217 / 216 months, 2.8e-17, 5.6e-17).
- No path prints POS lines after a failed gate. Smoke: SITE EXPORT2 SMOKE OK.
