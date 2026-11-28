# Independent review: tools/equity/wrds/eq_score.py 1.0.0 (commits 7863e14 registration, 1214d3c code), before it runs on WRDS

Reviewer: Opus, read-only on the repo (main at 1214d3c after `git pull --rebase`). What I read:
- eq_score.py in full;
- V04_REGISTRATION A8, A10 and A14;
- plan v0.5 section 7 and TRIAL_LOG T002-T004;
- the relevant parts of eq_ref 1.1.0, eq_recall 1.2.1 (recipes, stored-panel columns, measures), eq_conv (eq_conv_panel), gm/stats.py (alpha_boot, _stationary_idx) and the RECIPE_v2 SELL/SIZE/K1 text for kantesaria_v2;
- the smoke test.

## Verdict

**SAFE TO RUN (eq_score_v1, all four steps). No blockers.**
- I found no look-ahead and no read past 2025-12.
- No identifier is printed.
- The statistics match A14 as written: placebo p with ties, Holm, the bootstrap of alpha, the random portfolios, the ranks and the fill rule.
- The column names of the stored data sets match what eq_recall, eq_ref and eq_conv write.

There are four SHOULD-FIX items. S1-S3 change or omit *reported or label* lines, not the decisive W1 or C1 numbers. S4 is a latent Holm bug that only bites if a pod has no flags. Two items, S1 and S3, are readings that A14 does not register. The cheapest course is to log them as readings in an A14 line before the run, or fix them in a 1.0.1. Either way, nothing here invalidates a run done as is.

Checks run (item 6):
- `python3 tests/eq_score_smoke.py` -> **SCORE SMOKE OK**. It covers the units, planted T003 W1 PASS (p 0.0020), random T004 not passed (p 0.894), the outputs (4.8k / 8.3k / 8.3k / 1.4k characters, no identifiers) and the seal (2026 rows cut, results identical). It took 38 s. Profile: sim_inv about 8 ms per run on the mock, so the real 5 x 1,000 C2 runs per pod should take minutes, not hours. The runner has no step timeout.
- `seal_check.code_hash(file text)` = `120556a738b45c3c8231c80d4dfe26af0170d53b5b337ea205ea1fc481fdc795`. This equals `code_sha256` of job `history_scorecard` in tools/equity/seal_exempt.json, and the hash in A14 / TRIAL_LOG.
- `python3 tools/equity/seal_check.py tools/wrdsq/jobs/eq_score_v1.json` -> **PASS** (input 44f3d012..., lock 5bbb04bc...).

## 1. Registration against code (A14, with A10 / plan s7 where A14 is silent)

| Item | Code | Status |
|---|---|---|
| A14-1 T002 pass set = top tenth by all_pct, 2009-01..2025-11; house eligible set | 760-764 | ok (see N1 on the rev copy) |
| A14-1 screens: dec of rc_pass_<recipe>, panel rows = eligible, stored cell | 769-782 | ok |
| A14-2 first flags: 12 month-ends / 4 quarter-ends, flag0 201001 / 201012, 36-month spacing ("exactly 36 later counts") | 797-818 | ok |
| A14-3 returns t+1..t+H, mthret (delisting incl.), sector EW fill of the eligible set at the month-end before; rank avg/n; win >0.8, big >0.9, lose <=0.2, big <=0.1; perm <=-50%, double >=+100%; LIMIT 12/36/60 | 51, 518-590, 822-837 | ok |
| A14-4 placebo: 5,000; cell -> sector x month -> month; seeds 20261128, +2, +3, +12/+60; p=(1+#>=)/5,001; era rule (>=30 flags, 1 sd); W2 cell x fifth (ceil 5p, NaN = own group, <5 others drops the third); early = 36-month past not >0.8, early-only pool | 853-918, 980-1060 | ok |
| A14-5 Holm 0.025 per batch for W1 and test 1; T002 alone; >=100 flags | 1652-1693 | ok (S4 is an edge case) |
| A14-6 H 12/60, time to recognition (sum and median), business winners (restated, printed so), thesis dates, post-thesis W1 >=30 | 1052-1101, 1136-1155, 1619-1627 | ok |
| A14-7 check B N/A printed; check C on W (t-12..t+36, >=1%, same draws, sign and half); check C on C1 | 1103-1122, 1386-1393 | ok |
| A14-8 R1 p=(1+#<=)/5,001; perm reported; R2 N/A; R3 equal risk 1/vol, -2 pt fall / -1 pt month; broad form vs sector-matched also printed | 1123-1132, 1158-1170, 1396-1400 | ok |
| A14-9 C1: min(1/n, 2.5%), rest in names' sector baskets (none: EW universe), drift to next quarter-end, 10/25/10 bp, 2010-01..2025-12; OLS on [book, sector-matched]; test 1 centred stationary bootstrap (block 6, 10,000, seed, p = share with a_b-a >= a); test 2 era mean >= -NW se (6 lags); test 3 doubled costs; test 4 1,000 random spell portfolios, > 95th pct | 1174-1402 | ok (same form as gm/stats.alpha_boot) |
| A14-10 C2 KAN: N 10, 1/N filler first then pro rata, VW filler, no rebalancing, cap 32% spread; S1 (B2, B6, A1-A4), S2 (A5), S3 swap with quality (missing 0), S4; K1 thirds then P1 gap | 1406-1541 | ok, except the max_new reading (S3 below) |
| A14-10 C2 NYG: N 50, 2%, cash filler, S1 PV >= 0.90, trim at 4% to cash, S2 not run (printed), ranking ascending PV then V10+g | same | ok |
| A14-10 keep non-eligible holdings unless no CRSP return in the review month; draws 1,000 (random purchase, S3 trigger as recipe, bought name random); sound / helps bars; curve 5/10/20/40, caps 32% / 2/N / 2.5/N; T002 curve sell rule | 1457-1463, 1544-1593 | ok (N-note on the T002 benchmark line) |
| A14-11 classes: T002 no class; screens Incubator = W1 p <= 0.05 unadjusted or test 4; labels printed | 1714-1724 | ok (S1, N6) |
| A14-12 inputs cut at 2025-12-31 on load, quarters known later dropped, stored hs_* | 153-196, 435, 653 | ok (N9) |
| A10-4 "Reported: investor form under its stated sell rule against never selling and against R4's rank rule" | absent | **S2** |

## 2. Look-ahead and the seal: clean

- **Load cut (l. 170-176).** Every frame is cut on yyyymm / ym / datadate / statpers / date / rdate. Quarters with rdq after 2025-12-31 are dropped (l. 435), and annual years known after 2025-12-31 are dropped too (l. 653).
- **Return matrix (l. 527).** It runs 2007-01..2025-12 only, and rf is mapped only into those months.
- **Outcome windows.** They use months t+1..t+H: `CL[tidx+H+1]-CL[tidx+1]` (l. 581), with LIMIT keeping t+H <= 2025-12. C1 and C2 grow over cols ti+1..ti+k, and the last k = 3 months stop at 2025-12 (l. 1236, 1450).
- **T002 pass set.** It is point in time:
  - accounts as of avail <= t_end (rdq+1 else datadate+45, at most 270 days old);
  - I/B/E/S within 35 days before t;
  - momentum from past months;
  - size, price and liquidity at t;
  - GICS from co_hgic on the date.
- **Screen pass sets** are eq_recall's stored flags, already reviewed.
- **Recomputed K1 / PV inputs** use only data at t: cross-section ranks at t, Treasury at t, annual data at datadate+90.
- **Business measure.** The value at t+36 is read as of the end of t+36, which is <= 2025-12 for flags up to 2022-12 (l. 1141-1147).
- **Check C.** It reads 13F quarter-ends up to t+36 <= 2025-12. This is an allowed robustness cut (A14-13).
- **Delisting returns.** They are in ref_msf `mthret` from msf_v2 (eq_ref l. 69-71).
- **No 2026 rows.** The smoke test confirms this.

## 3. Statistics: correct

- **Placebo (l. 853-888).**
  - It draws uniformly from the other cell members: `u in [0, ct-1)`, then `j = u + (u >= pos)`, which skips the flagged stock.
  - The fallback levels need at least the stated number of *other* stocks.
  - The p-value (l. 900) counts ties as at least as extreme, with 1e-12 tolerance.
  - The R1 / perm one-sided p (l. 926) uses <=.
- **Era rule (l. 905-917).** It uses the placebo mean minus one placebo sd (ddof 0) and is judged only with >= 30 flags.
- **Holm (l. 1652).** It is the standard step-down at 0.025/(m-i).
- **alpha_boot (l. 1193).** It uses the circular stationary index of gm/stats and re-fits the 3-column OLS in every resample (einsum / solve). p = mean(a_b - a >= a), as registered (count / n, no +1, the same as gm/stats).
- **Test 4 (l. 1243-1254).** The substitute is drawn from the same sector's eligible stocks at the start of each spell. It is kept while the name stays in the pass set and the substitute stays eligible in that sector. Weights and costs are the same as the pod's.
- **Ranks.** `rank(pct=True, method="average")` gives average rank / n (l. 827). The early and business ranks are among non-missing values only, so a missing value counts as early, or as no business measure.
- **Fill (l. 548-590).** For each month, S[s, m] is the equal-weight return in month m of the stocks eligible at m-1. A stock's missing months take its sector-at-t series. The same rule is used in C1 and C2 through `grow`.

## 4. Consistency with stored data: ok

- **rc_pass_<recipe>** is written as `permno, yyyymm, cell, dec, ref, f_<criteria>` (eq_recall l. 2561; the same keepc in 1.1.1 and 1.1.2, which made the stored panels).
  - kantesaria_v2 criteria give f_B1-B3, B5, B6, P1, A1-A5. eq_score reads B2, B6, A1-A5 for the sells and B3, B5, B6, P1 for the agreement check.
  - nygren_v1 gives f_B1, B2, P4, A1-A3. eq_score reads P4 and B2.
  - In eq_recall, A-flags are True when the stock is *not* excluded, so `bad = ~(B2 & B6 & A1..A5)` is the right sign.
- **ref_series** has `ym, book, secm` (eq_ref l. 521, 629).
- **ref_msf columns** match what eq_score reads (ret = mthret, prc, shrout, cfpr, usincflg, permco).
- **ref_dv_2008..2025** = eq_ref's `range(y0+1, y1+1)`.
- **eq_conv_panel** = `mgrno, yyyymm (13F rdate month), permno, w, ...` (eq_conv l. 80). held_set / held_around read the right columns. For check C on C1, the 13F quarter-end yyyymm equals the screen's quarter-end t.
- **K1 / PV copies.** score_quarter_measures, annual_subset, _ibes_match, ntm_eps / nygren_value and the p1gap formula match eq_recall 1.2.1, apart from changes that do not alter the values (Treasury returns the dict only; the avail cut). Agreement with the stored flags is printed (see N5).

## 5. Output: ok

- **Identifiers.** No out() prints a company, ticker, permno, gvkey, CUSIP or row. The smoke test checks this, and the only hard-coded permno (14593) prints only a direction.
- **Size.** Steps are about 5-9k characters on the mock, and the real by-year and era lines are about the same length, so every step is far under 60,000.
- **What is stored.** hs_flags_<pod> (permno, t) is stored on WRDS only.

## BLOCKER

None.

## SHOULD-FIX

**S1. The W2 label requires W1 to pass (l. 1697); A10 / A14 do not say so.**
`if W1 and v.get("w2_p",1) <= 0.05 and w2_eras_ok`.
- A10 item 3 says: "W2, label 'beyond the reference book': the same against the factor-matched placebo, p <= 0.05". That makes it a separate label at 0.05 unadjusted, with no dependency on the Holm-adjusted W1.
- The "finds them early" label (l. 1699) is *not* made conditional on W1, so the two labels are treated inconsistently.
- Fix (one of):
  - (a) drop `W1 and` and add `v.get("w1_n",0) >= MIN_FLAGS` (W2 uses the same flags);
  - (b) register in A14 that W2 is only awarded with W1.

Labels are printed only (both screens are capped at Incubator), but the label line is part of the logged result.

**S2. The A10 item 4 reported line is missing: the investor form under its stated sell rule against never selling and against R4's rank rule.**
- A14 says "A10 items 2-7 ... stay in force". This line is neither implemented nor listed in A14-13's limits.
- Fix: in c2_block, add two more ranked runs of sim_inv for the screens: `sell` emptied (never sell), and `sell` = holdings with `sec_pct < 0.8` or not ranked (A8 2b). Print ann, worst fall and end wealth beside the stated-rule run.
- Alternatively, print "not run" and add it to the A14-13 limits.

The cost is small (3 runs).

**S3. kantesaria_v2's "at most 3 new names in any 12 months" also limits refills of vacated slots (l. 1488), not only S3 swaps.**
- `allow = min(slots, max(max_new - recent(), 0))` after the first formation. A14-10 writes the cap inside S3 ("S3 (when N are held ... ; at most 3 new names in any 12 months after the first formation ...)").
- The recipe's S3 cell reads "at most 3 new names in any 12 months ... caps the churn", which supports the code's broader reading, but the choice is not registered.
- It matters:
  - after an S1 / S2 sale, the slot stays in the value-weighted filler until the 12-month count allows a purchase;
  - in the curve at N = 20 / 40, the pass set is about 23-46 names (eq_recall_v2b section 1), so the book fills at most 3 names a year after the first formation. The KAN N = 20 / 40 curve points are then mostly filler.
- This changes the "concentration sound" and "ranking helps" numbers.
- Fix: register the reading (an A14 line), and print it in the "sell and rank rules run" line (l. 1551). Optionally also print how many review-quarters had an empty slot because of the cap.

**S4. _holm sorts NaN p-values unpredictably (l. 1654).**
- `sorted(..., key=p)` with a NaN p (a pod with no counted flag never sets w1_p, so `.get` returns NaN at l. 1685) can put the NaN first. Then `go=False` blocks the other pod's rejection.
- Fix: `key=lambda kv: kv[1] if np.isfinite(kv[1]) else np.inf`. Keep the pod in m: it is part of the batch, which is conservative.

This is latent: it only bites if T003 or T004 has zero flags with a 36-month outcome.

## NOTE

**N1. The T002 rev copy is eq_recall's variant (l. 480), not eq_ref 1.1.0's.**
`last = D["msf"]...cfpr.last()` takes the last factor over all CRSP lines. eq_ref takes it over the usincflg = Y, deduplicated msf. The two differ only for lines whose incorporation flag changed, so a handful of stock-months may differ from T001's top tenth. A14-1 says "eq_ref 1.1.0's code (copied)".
Fix: print the T002 pass-set size per year (or the overlap with T001's tranches), or accept and log it as is.

**N2. I/B/E/S adjusted estimates are on the pull-date (2026) share basis, while CRSP cfpr is cut at 2025-12** (l. 480-483, 706-712; inherited from eq_ref / eq_recall). For a stock that split in 2026, the size of rev, and of the provisional PV, is off by the split factor. The sign is unchanged. This is measurement error, not return look-ahead. NYG uses the unadjusted file when it is readable.

**N3. Holdings that leave the eligible set are kept with no rule (l. 1459, as A14-10).** For kantesaria_v2 this includes a holding reclassified into a house-excluded industry (4010 / 4030 / 4040 / 60 / biotech), where the recipe's S1 (A1 / A4) would sell it. This is rare. Print the count of holding-quarters held while not eligible.

**N4. T002 curve: a passer with all_pct >= 0.9 and sec_pct < 0.8 is sold (l. 1420) and can be bought back at the same review (round-trip cost).** This is inherited from A8 2b (selection on the overall rank, keep on the sector rank). The curve is descriptive.

**N5. The agreement of the recomputed K1 / PV flags is printed only (l. 681-683, 737-740).**
- If P4 or P1 agree poorly (for example a share-basis mismatch), the C2 ranking and NYG S1 are wrong, but the run goes on and the one logged run is spent. R6 allows a logged rerun, but consider a STOP below, say, 98% for any decisive flag.
- Also: the Treasury helper does not stop when the value is missing (l. 608-617). p1gap or PV then become NaN silently. The stored flags already required the Treasury value, so this should not happen.

**N6. Incubator uses `w1_p <= 0.05` with no >= 100-flag or era condition (l. 1719).** A10 item 6 ("W1's placebo ... passed at 0.05 unadjusted") is ambiguous. Print n and the era result in the class line so a reader sees it (n is already in the line above).

**N7. A missing delisting return falls back to the sector fill (A10 2d as registered).** This can understate the permanent-loss and big-loser shares (R1 bias in the pod's favour if flags delist more often). Suggest printing the number of counted flags with any filled month at H = 36, against the placebo pool.

**N8. The runner prints `traceback.format_exc(limit=4)` on an error (wrdsq.py l. 310).** A KeyError on a permno lookup (`rets.pi.loc[...]`, l. 788) would print ids. Today this path cannot occur, because pi is built from the same msf. A try/except around run_pod that prints the exception type only would close it.

**N9. The printed "rows dated later dropped" count leaves out the rows dropped by the avail <= 2025-12-31 filters (l. 435, 653).** Trivial.

**N10. Compustat as restated** includes restatements made after 2025-12. This is printed as a limit (A14-13).

**N11. The VW filler (Z3) weights by line market value (l. 564).** The recipe says L01c company value. Negligible.

**N12. The T002 C2 curve does not print the T001 sector-matched universe** it is "against" (A14-10). `sb` is computed but unused (l. 1547). Add one line with its ann and worst fall.

**N13. NYG entry when cash is below 2%: the rest is funded pro rata from the holdings (l. 1472).** A14 is silent on this. It is a neutral reading and rare.

## Summary in plain terms
The scorecard code does what was registered and does not peek at 2026 or at the sealed future. It is safe to run. Four small things should be tidied, ideally before the run:
- one label is stricter than written;
- one reported comparison (stated sell rule vs never selling vs the rank rule) is missing;
- the "3 new names a year" rule for Kantesaria is applied more broadly than the registration says;
- a corner case in the multiple-testing adjustment should be fixed.

None of them changes the main pass/fail numbers (W1, C1).
