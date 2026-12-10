VERDICT: APPROVED WITH CORRECTIONS (4 MUST before the replay, 6 SHOULD)

# Independent check of the view-system code and census (MONITOR_PROTOCOL.md part 3, 3.11 step 3)

Checked 2026-12-10 by an independent Opus agent that did not write the code, in its own clone of haing-dev/stock-screener
at commit 3b1bc38 (all branches fetched). Spec, read word for word: Part 3, 3.0-3.12. Code: macro/views/ (registry, inputs,
dials, stance, series, score, paper, forecast, ledger, census, runner), tests/views_smoke.py, the 8 lines added to
tests/run_tests.py, macro/site_data/views/views.json. Builder's papers: views_2026-12/BUILD_NOTE.md, CENSUS.md, census.csv,
truncation_real.txt; earlier check CHECK_VIEWS_REGISTRATION.md.

**No outcome was computed, printed or looked at on the real data.** On the real data this check computed only readings,
dials, sub-rule states, stances, E1, call counts, spells and the presence of returns. `--step replay` was not run. Every
scoring check below ran on synthetic data. The checker's scripts are in its scratch folder only (restance.py, compare.py,
mycensus.py, synth_score.py, plant_run.py); nothing was committed.

---

## Job 1. Registry against the 3.4 table (own reading, item by item, sign by sign)

From each 3.4 row I wrote down the sub-rules, conditions and tilts myself and compared them with `macro/views/registry.py`
(VIEWS, lines 92-326) and with the conditions coded in `macro/views/stance.py` (lines 47-186).

| View | Sub-rules and conditions (3.4) | Tilts (3.4) | Registry / code |
|---|---|---|---|
| V01 | growth dir; infl dir | impr: US DM EM HY CMD +1, T10 T20 -1; det: reverse. rising: CMD +1, US DM EM T10 T20 -1; falling: reverse | same |
| V02 | clock = growth dir x infl dir | 4 phases, 9 + 10 cells each as in the row | same (every item, sign, size) |
| V03 | cycle = growth level x growth dir | Early / Mid / Late (no level-A tilt) / Recession as in the row | same |
| V04 | R1 oil_12m > 0, dollar_12m > 0, FF > FF(t-12), tail 12; R2 FF - FF(t-12) >= 0.25 and >= 2 of the readable warnings (curve < 0, baa_speed > 0, m2 < m2(t-24)), tail 12; R3 FF(t-3) - FF >= 0.25, S(baa) < 50, val(trend) > 0, tail 12; R4 core_cpi > 5.0 and FF < core_cpi, no tail | R1, R2: T10 T20 +1; R3: US +1, T10 T20 -1; R4: T10 T20 -1, US -1, CMD +1 | same (stance.py 76-120, FF differences rounded to 6 dp) |
| V05a | S(baa) >= 67 / <= 33 | HY +2 US +1 / HY -2 US -1 | same |
| V05b | S(baa_speed) >= 67 / <= 33 | HY US -1, T10 T20 +1; SMALL FIN DISC IND -1, STAP UTIL HLTH +1 / reverse | same |
| V06 | val(curve) < 0 at any of t..t-11; else S(curve) <= 33 | T10 T20 CASH +1, US HY -1; STAP UTIL HLTH +1, SMALL FIN DISC IND -1 / US HY +1, CASH -1; SMALL FIN DISC IND +1 | same (one sub-rule, "Else" branch) |
| V07 | S(cape) >= 80 / <= 20 | US -1 / US +1 | same |
| V08a | each item but CASH: level(t) > mean of 10 levels t-9..t | +1 / -1; CASH +1 when > half of read items are -1 | same |
| V08b | 11 sectors, >= 8 with a 6-month return; top 3 / bottom 3; tie to earlier menu item | +1 / -1; SMALL none | same |
| V09 | oil_curve > 0 and oil_12m > 0 / both < 0; S(copper_12m) <= 33 / >= 67 | CMD +1; ENE +2, DISC -1 / reverse; EM +1; MAT IND +1 / reverse | same |
| V10 | S(dollar_12m) >= 67 / <= 33 | US +1, DM EM CMD GOLD -1; MAT ENE -1 / reverse | same |
| V11 | S(m2) <= 33 and fed_gate < 1.0 / S(m2) >= 67 and fed_gate >= 1.0 | US EM HY GOLD +1; SMALL +1 / US EM HY -1, CASH +1; SMALL -1 | same |
| V12 | S(aaii) >= 67 / <= 33 | US -1, CASH +1 / reverse | same |
| V13 | ey_gap, realyield, baa pairs at 67 / 33 | US -1 T10 +1 / reverse; T10 T20 +1 / T10 T20 -1, GOLD +1; HY +1 / HY -1 | same |
| V14 | R1 realyield < 0; R2 y10_12m >= 1.5 and S&P 12m % >= -10 x y10_12m, tail 12 | T10 T20 -1; US -1 | same |
| V15 | S01-S14 state 1 adds its move, grey unread; S17 none | as in the row (S04 level B only; S12 unconditional) | same |

**Differences: none.** Thresholds in `args` (hi / lo 67/33, 80/20) and in stance.py (0.25, 5.0, 50, 1.0, 1.5, -10, 33,
11, 12, 3, 24, 8, 3/3) all equal the row text.

Would the builder's own registry test (tests/views_smoke.py lines 37-103) catch an error? It parses the tilts out of the
exact rule fragments, requires every fragment to be verbatim in the 3.4 cell and the fragments to cover every tilt of the
cell: it **would catch a wrong sign, a wrong size, a missing or extra item**, a wrong level or date. It **would not catch a
wrong threshold** (hi / lo in `args` and the constants in stance.py are never compared with the fragment text), **nor a
branch wired to the wrong condition** (e.g. "high" and "low" swapped in a pair, V09's copper branches), nor a wrong V08a /
V08b mechanism (only constants are text-checked; hand cases cover V08a, V08b, V04 R1 tail and R2 at 0.25, but not V06, V09
oil, V11, V14 R2, V04 R3 / R4 thresholds). No such error exists today (job 2: my independent stances equal the build's in
every cell), so this is SHOULD S1.

## Job 2. Stances by my own re-implementation

Script `restance.py` (checker scratch), written from 3.3, 3.4 and 3.12 without importing macro.views. It uses only the
part-1 board code to compute the full grid before 1975 (`macro.monitor.board.compute` on a raw store I assembled myself
with `git archive 264d0a2` + `git archive d28d93a` into raw/monitor) and part 2's `par_monthly` (named by 3.2). Board:
board_history.json, sha256 4f6fe7ca... (checked); states_deciding.csv sha256 ac87b42e... (checked); menu / targets /
fund_start from `git show 8a941ade:...`. FF read from raw/monitor/FEDFUNDS.csv (the board Store's first folder), month m at
end of m, carried at most 2 months. Exact rational arithmetic for FF differences, the growth-direction means and E1.

Comparison (`compare.py`) with views.json month by month and item by item, ALL views and both levels, 1975-01..2026-11
(623 months):

```
V01 A, V02 A/B, V03 A/B, V04 A, V05a A, V05b A/B, V06 A/B, V07 A, V08a A, V08b B, V09 A/B, V10 A/B, V11 A/B, V12 A,
V13 A, V14 A, V15 A/B: differing cells 0 (has-stance and every item)
E1 A: 0   E1 B: 0   dials growth_level / growth_dir / infl_dir: 0 months differ
TOTAL differing cells 0
```

Months with a stance agree too (e.g. V07 602, V10 516, V11 431, V12 352; all others 623). So every view required by the
job (V01, V02, V04, V06, V08a, V08b, V12, V14, V15, E1) and every other view was compared in full, not only on 24 months.
Both sides took the same reading of every sentence; the four readings where two builders could differ are job 3.

## Job 3. The four "needs the checker" readings

I re-ran my own implementation under each alternative; the effects equal those in BUILD_NOTE (one omission, S4).

1. **Months before 1975-01 from the runner's full grid.** Supported, but not decided word for word. For the build: 3.12
   item 10 ("all eight group scores present (the runner's full grid before 1975)") and 3.1 ("reads the board (part 1) as
   known at a month-end"; the board's grid starts 1950-01); the registration check assumed it ("V01-V03 1975-01 if the
   runner's grid has the groups at 1974-07"). Against: 3.12 item 1 "S(x) and G(g) are as stored in the pinned board", and
   the pinned board file starts 1975-01. The full grid equals board_history.json in every score, group score, used value
   and S&P level from 1975-01 (checked by the code and by my rebuild). Code need not change; the protocol needs a logged
   clarification because item 1 alone reads the other way and the choice changes 1975 stances (my rerun: V01 6, V02 6, V03 6,
   V04 9, V06 11 months; V02 / V03 first stance 1975-07, V06 1975-12; E1 A 8 months, E1 B 9 months; growth_dir 6 months).
   **NEEDS A LOGGED CLARIFICATION** (C3 (a)).
2. **Tails need every month looked back.** Decided for the build by 3.12 item 4: "A sub-rule is read when every reading it
   needs is available at t (for tails: at the months looked back)". No change. (Alternative changes only V04 1984-03..1984-11,
   9 months, as stated.)
3. **V03 Late = an all-zero level-A stance counted in E1.** Decided for the build by 3.12 item 4 ("A view has a stance at a
   level in a month when at least one sub-rule with tilts at that level is read; ... (0 for items without such a tilt)" -
   V03's one phase sub-rule has level-A tilts and is read) and item 8 ("including views whose stance is 0 on every item").
   No change. (Alternative: 130 Late months, E1 A 41 cells in 34 months, as stated.)
4. **V08a "all 10 needed" = 9 returns.** Decided for the build by the 3.4 cell: "its levels at the 10 month-ends t-9..t
   (t included; all 10 needed)". Ten levels at t-9..t are the base at t-9 and the returns of t-8..t; a return in month t-9
   would need an 11th level (t-10). No change. (Alternative: 4 months differ, DM 1975-09 as well as HY 1985-10, EM 1990-03,
   GOLD 2005-08; BUILD_NOTE omits DM and the CASH line in 1975-09, S4.)

C3 records all four (and the spell definition) so that no later reader can re-open them after the outcome.

## Job 4. The four source points

- (a) **Moskowitz and Grinblatt 1999: CONFIRMED (date and set-up), set-up from secondary sources.** Journal of Finance
  54(4), pp. 1249-1290, August 1999 ([RePEc](https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1249-1290.html);
  [AQR page, dated 1 Aug 1999](https://www.aqr.com/insights/research/journal-article/do-industries-explain-momentum?aqrPDF=1)).
  20 industries from two-digit SIC as in MG99, value-weighted industry returns, six-month ranking
  ([IJBE paper following MG99](https://ijbe.fcu.edu.tw/past_issues/NO.6-1/pdf/vol_6-1-3.pdf)); "buying the top three
  winning industries and selling the bottom three losing industries"
  ([Alpha Architect](https://alphaarchitect.com/2023/06/industry-classification-and-the-momentum-factor/)). The paper's own
  text could not be read (the full-text copy at scispace.com was not approved in time; summit.sfu.ca refused). Keep the row
  and the date 1999-08; C3 (f) records that the set-up rests on secondary descriptions.
- (b) **Marks, "Mastering the Market Cycle": CONFIRMED 2018-10** (US edition published 02 Oct 2018,
  [Tattered Cover, ISBN 9781328479259](https://www.tatteredcover.com/products/9781328479259);
  [Google Books](https://books.google.com/books?id=8hhDDwAAQBAJ)).
- (c) **Fisher and Statman 2000: date and contrary sign CONFIRMED; AAII CANNOT BE CONFIRMED.** FAJ 56(2), March 2000,
  pp. 16-23; abstract: "a negative relationship between the sentiment of each of these three groups and future stock
  returns ... statistically significant for Wall Street strategists and individual investors"; "Sentiment can be useful for
  tactical asset allocation" ([CFA Institute](https://rpc.cfainstitute.org/en/research/financial-analysts-journal/2000/investor-sentiment-and-stock-returns)).
  No accessible text names the individual-investor series (a later paper says only that Fisher and Statman (2003) used AAII,
  [NBER w10794](https://www.nber.org/papers/w10794.pdf)). The "no small-cap link found" words in V12's source cell could not
  be confirmed either. Conservative choice, as the registered row already says ("else a stand-in, noted"): keep V12 and its
  date 2000-03 (the source states the item, stocks, and the sign); record S(aaii) as a stand-in for the paper's
  individual-investor series and the small-cap words as unconfirmed and unused (C3 (f)).
- (d) **Investment Clock Table 6: CONFIRMED cell by cell.** Greetham and Hartnett, Merrill Lynch, 10 November 2004, "Table 6:
  U.S. Broad Sector Returns Relative to the Market" (geometric average annual rates)
  ([copy](https://ks3-cn-beijing.ksyun.com/attachment/114caaf9991619a15e81a0a4b590837f), fetched copy of 2026-12-09):

  | Sector (item) | Reflation | Recovery | Overheat | Stagflation |
  |---|---|---|---|---|
  | Consumer Discretionary (DISC) | 8.9 (+1) | 3.8 (+1) | -5.8 (-1) | -8.9 (-1) |
  | Telecoms (COMM) | -10.2 (-1) | 3.7 (+1) | -0.9 (0) | 0.0 (0) |
  | Technology (TECH) | -4.6 (-1) | 3.3 (+1) | 4.7 (+1) | -12.5 (-1) |
  | Financials (FIN) | 11.0 (+1) | 1.4 (0) | -1.8 (0) | 1.6 (0) |
  | Industrials (IND) | -4.5 (-1) | -0.4 (0) | 4.3 (+1) | 2.1 (+1) |
  | Basic Materials (MAT) | 0.5 (0) | -2.4 (-1) | -3.6 (-1) | 2.1 (+1) |
  | Consumer Staples (STAP) | 13.3 (+1) | -3.1 (-1) | 1.1 (0) | 2.5 (+1) |
  | Utilities (UTIL) | -4.7 (-1) | -3.1 (-1) | -3.2 (-1) | 6.4 (+1) |
  | Oil & Gas (ENE) | -12.8 (-1) | -4.4 (-1) | 4.2 (+1) | 14.7 (+1) |
  | Pharmaceuticals (HLTH) | 5.6 (+1) | -4.5 (-1) | 2.9 (+1) | 11.6 (+1) |

  The +/-2.0 cut applied to these numbers gives exactly V02's 40 sector cells (and RE, SMALL 0). Cells within 0.5 of the cut:
  Stagflation IND and MAT (2.1, +1), Overheat FIN (-1.8, 0); they follow the registered cut. The text also confirms "Cash is
  the best asset class" (stagflation) and high yield "outperforming Treasuries in the Recovery and Overheat phases".

## Job 5. Look-ahead

truncation_real.txt: PASS at the eight monitor dates, and "the cut month itself also unchanged" at all eight. The test
(runner.py `truncation`, lines 89-115) cuts board history, raw store (full grid, FF, daily yields), menu / targets and states
at each date and compares dials, sub-rule states, stances of every view and E1. Whether it would catch:

- (i) a later board row, (ii) a series value after t, (iii) E1 reading ahead: **yes if the look-ahead reaches two or more
  months; NO for a one-month look-ahead.** The gate compares only months BEFORE the cut month (line 105, `pd.Period(c, "M")`);
  the cut build still holds the cut month's data, so a stance at t that reads month t+1 is unchanged at every gated month.
  The cut month itself is compared (line 106) but only printed, never gated (line 110 `ok &= not bad`).
- **Planted look-aheads** (scratch worktree of the same commit; three cuts 1994-12-31, 2007-06-30, 2019-12-31):

  ```
  no plant           GATE PASS  (cut month unchanged at all three)
  V12 reads S(aaii) at t+1       GATE PASS  cut month differs at 2007-06 and 2019-12 (V12, E1 A)
  V08a reads returns t-7..t+1    GATE PASS  cut month differs at all three
  V08a reads returns t-6..t+2    GATE FAIL  at all three (V08a items, V08a stance, E1 A)
  ```

  The synthetic check (a-synth, one cut at 1999-06, gates the cut month) catches the V08a t+1 plant (3 FAIL) but PASSED the
  V12 t+1 plant (the permuted readings happened to leave the branch unchanged). So a one-month look-ahead in a board reading
  could pass both tests today. Fix: gate the cut month (C1). On the real data nothing changes: truncation_real.txt already
  shows the cut month unchanged at all eight dates.
- V15's input states_deciding.csv is cut by rows only; look-ahead inside it is covered by part 2's own truncation test
  (situations-inputs 8a941ade truncation.log: PASS at 8 dates). B1, B2 and E2 (as-of) were checked for look-ahead on
  synthetic data (job 6).

## Job 6. Scoring code against 3.6-3.8 and 3.12 (synthetic data only)

My own cases (`synth_score.py`), answers worked by hand, run against macro.views.score / paper:

| Case | Hand answer | Code |
|---|---|---|
| 3.6 worked example: always +1, U = above, above, equal, below | right 2.5, edge 0 | 2.5, 0.0 PASS |
| standing -1 on the same months | edge 0 | 0.0 PASS |
| tie at the median through `outcome()`: 5 items, two tie at M | U = [-1, 0, +1, 0, -1] and [+1, +1, 0, -1, -1] | equal PASS |
| two calls, one on a tied item (+1 DM), one wrong (-1 US) | base 0.75 + 0.5, edge (0.5 - 1.25) / 2 = -0.375 | -0.375 PASS |
| late-entering item, standing +1 in its two eligible months | edge 0 (base over its own months only) | 0.0 PASS |
| late item, stance before entry + one right call | edge (1 - 0.5) / 1 = 0.5 | 0.5 PASS |
| a bootstrap draw (count vector) vs the same sample expanded | identical | identical PASS |
| spells [1,1,0,1,2,2,-1] | 4 | 4 PASS |
| Romano-Wolf by hand (T 3, 2, 0.5; 4 draws) | 0.6, 0.6, 0.6 (raw 0.6, 0.6, 0.4, made monotone) | PASS; a NaN draw never reaches the max PASS |
| B1, B2, E2 as-of: returns after t multiplied by -3 | nothing at or before t changes; later E2 changes | PASS |
| paper tilts: m = US +0.5, T10 -0.5, GOLD +1 | US 0.6 + 0.05/3, T10 0.35, GOLD 0.1/3 | PASS |
| paper: only a minus tilt on an unheld item | clipped to 0, no plus tilt left -> 60/40 | PASS |

(One further line of mine, a spell case with a missing window, was a wrong hand answer; reworked, the code is right. The
code counts a spell as a run of CALLS, so a month without a full window splits a run ([1,1,1] with the middle window
missing -> 2 spells). The text counts runs of stances. No scored series has a month missing inside (CENSUS section 6) and M
exists in every start month from 1975, so the two readings give the same counts here; C3 (e) records the build's reading.)

Read against the text:
- Base rates per sample and inside each draw: `Parts.edge` computes them from count-weighted sums (score.py 66-81), per
  item and sign, over months where the item has a full window and M exists. Correct.
- M6 (score.py 128-143): per half and per horizon, >= 60 start months with a call and >= 3 spells. Correct. Clean months:
  the same rule over clean start months. Correct.
- Blocks 24 and 60, same seed, larger p decides (Romano-Wolf adjusted p and clean p): correct (score.py 412-427, 466-478).
- Romano-Wolf (score.py 153-170, 396-411): centred (score* - score) / sd*, studentised by the member's own bootstrap sd,
  one-sided max over members not yet rejected, (1 + count) / (D + 1), monotone; "behind" = the same on minus the score, a
  separate family; same draws for every member and both families; both levels use the same axis and seed. Correct.
- Clean-months family: >= 120 clean start months with a 12-month window, M6 over clean months, raw p from the same draws
  restricted to clean months, Holm at 5%, labels "held up after it was published" / "did not hold up" (clean score <= 0) /
  "undecided after publication"; V08a's Faber-items clean score printed. Correct.
- Placebo (score.py 497-512): permutes the computed stance columns with one permutation for all months; items without a
  series take no call; p = (1 + count) / 1,001; printed for views, B1, B2; "the item choice may not matter" beside an
  "ahead" label with placebo p >= 0.10. Correct.
- B1 (windows with s + h <= t, >= 60), B2 (fit on s + h <= December y, >= 120, ddof 0, used for y + 1; group scores from the
  full grid before 1975), E2 (as-of weights, 60 start months with a 12-month call ended by t, E2 = E1 with fewer than three
  positive weights): match 3.5 and 3.12 items 9-10.
- Forecast table: windows ended (s + h <= now), same E1 stance as now, >= 24 cases, yardstick T-bills (A) / US (B). Correct.
- Paper portfolio: tilt 10 points x m_i, clip at the baseline holding, plus and minus scaled to the smaller total, held only
  with a return in t + 1, timing / first-day / era costs / double cost of gold and commodities through run_portfolio (k1),
  paired Sharpe test of 2.13. Correct; HY has no first-day return (month-end execution, tallied), as noted by the builder.
- `python3 tests/views_smoke.py` in my clone: 75 check lines PASS, 0 FAIL; last lines:
  `PASS (a) REAL pinned inputs cut at the monitor's eight dates: every earlier dial, sub-rule state and stance of every view
  and of E1 unchanged` / `VIEWS SMOKE OK` (1 min 25 s).

## Job 7. Census against 3.11 step 3 and M13

- Required content present: share of months with a stance per view, level and decade (section 1); share of months in each
  state / branch by decade (section 3); first month with a stance per level (section 1); unread sub-rules by decade
  (section 2); spells per half (section 4, per horizon); first month E2 can differ (section 5); shared readings (section 8);
  dark sources (section 9); splice table of both versions (section 7); the corrected rows unchanged (registry = 3.4).
- My own recount (`mycensus.py`, from my stances and the presence of returns only): calls, call months and spells per half
  and horizon for every view and E1, and first stance month per view and level: **349 cells compared, 0 differ.** First
  month E2 can differ from E1: level A 1980-12, level B 1980-12, equal to CENSUS.md.
- "Too few calls" under M6 from the counts: **V15 at level B only** (second half: 41 start months with a 6-month call, 40
  with a 12-month call; 60 needed). Every other view and level meets the counts in both halves at both horizons.
- Clean-month positions from presence counts (no outcome): V03 A/B (106 clean start months with a 12-month window) and V05a
  (85) will read "too few clean months"; V01, V02 A/B, V07, V08a, V08b, V12 have >= 120 and meet M6 over clean months, so
  the clean family is V01, V02, V07, V08a, V12 at level A and V02, V08b at level B.
- Dark sources: V07 (cape) no stance since 2025-03; V09 oil sub-rule unread since 2024-07; V13 ey_gap since 2025-03; V15
  S03, S07, S08, S11, S12 since 2025-03 and S14 since 2024-07 (CENSUS section 9; my stances agree). 3.10's row covers what
  the code does: a view with no read sub-rule has no stance and so is out of E1 (V07 since 2025-03); a view with some
  sub-rules dark keeps the stance of its read sub-rules and stays in E1, which is the reading 3.12 item 4 prescribes for 3.1's
  last sentence. The dashboard (step 5) must show "no stance: source stopped since 2025-03" for V07 and the dark sub-rules of
  V09, V13, V15.

## Job 8. The replay step as built (not run)

- Refusal: `main()` (runner.py 281-282) refuses `--step replay` without `--i-am-the-logged-run T08` before any build; and
  `step_replay` refuses again (line 200). Tested in views_smoke (PASS).
- Pins: `Build` calls `check_pins` first (sha256 of board_history.json and states_deciding.csv, the three commits resolve,
  board version monitor-1.0.1), then assembles inputs by `git archive` / `git show` at the pinned commits, and stops if the
  full grid differs from board_history.json. **Gap:** `assemble` reuses an existing work folder whenever its STAMP.json
  matches (inputs.py 81) without checking the files, so a stale or edited menu.csv / targets.csv (the outcome series) in a
  reused folder would go undetected (C2).
- Computes: per level, the 17 views (where they have the level), E1, E2 (as-of), B1, B2; scores (all, halves, live),
  describe lines, M6, Romano-Wolf ahead / behind at both blocks, labels with the hindsight words, 90% intervals, clean months
  with Holm, Faber clean score, placebo; forecast table for the latest month; paper portfolio vs 60/40 by half. Nothing sorts
  or selects a winner. These are the registered outputs; 3.10's plain-words lines (B2 above every view, B1 above E1 or every
  view, E2 vs E1) and the count of stances on items without a full window are not written by the code (S3).
- Writes: only `<out>/replay.json` (default `./views_replay` relative to the working directory, not the registered
  docs/research/monitor/views_2026-12/, S2). It does not rerun the truncation test, does not record the code commit, and would
  overwrite an earlier replay.json (C2).
- Missing before the replay: macro/CHANGES.md monitor-2.0.0 entry (1.6); TRIAL_LOG T08 entry (3.11 step 4); the
  clarification C3. Not needed before the replay: ledger rows for B1 / B2 / E2 (3.9; step 5, after the replay, since their
  as-of stances read past returns).

## Job 9. Anything else that should stop the replay

Nothing beyond C1-C4. Checked and fine: views.json holds stances only (scores, labels, E2, B1, B2 null); run_tests lines
added correctly; the replay driver runs end to end on synthetic data through `step_replay` itself; HY's missing first-day
returns are tallied, not dropped.

---

## Corrections

1. **C1 (MUST, before the replay).** Gate the truncation test on the cut month too. runner.py line 105: replace
   `n, bad = compare(full, b, pd.Period(c, "M"))` by `n, bad = compare(full, b, pd.Period(c, "M") + 1)` (months up to and
   including the cut month; the cut dates are month-ends, so month t's stance must be unchanged). Re-run
   `python3 -m macro.views.runner --step census --out docs/research/monitor/views_2026-12 --truncation` and
   `python3 tests/views_smoke.py`; commit the new truncation_real.txt. Expected PASS (the current file already shows the cut
   month unchanged at all eight dates).
2. **C2 (MUST, before the replay).** Replay pre-flight in runner.py: for `--step replay` (a) assemble the raw store and
   situations inputs into a new empty directory (`tempfile.mkdtemp()`), never a reused stamped work folder; (b) run
   `truncation(b, ...)` (with C1) first and stop on FAIL, writing the lines into replay.json; (c) record
   `git rev-parse HEAD` and require `git status --porcelain -- macro/views tests/views_smoke.py` to be empty, stored in
   replay.json; (d) refuse if `<out>/replay.json` already exists.
3. **C3 (MUST, before the replay).** Add to MONITOR_PROTOCOL.md, after 3.12, in a commit before the replay:

   "## 3.13 Clarifications written with the code check (2026-12-10, CHECK_VIEWS_CODE; before any outcome; no rule above
   changed)
   (a) Readings of months before 1975-01 (needed for t - 6, t - 12 and the tails at the first months) are those of the
   runner's full grid (macro.monitor.board.compute on the pinned raw store, rounded as board_history.json stores them), as
   item 10 says for B2; from 1975-01 they are board_history.json, and the two are checked equal at every run.
   (b) A sub-rule with a tail or look-back (V04 R1-R3, V06, V14 R2) is read at t only when its own condition is readable at
   every month looked back (item 4).
   (c) In a Late month V03 has a level-A stance of 0 on every item (its phase sub-rule has level-A tilts and is read,
   item 4) and counts in E1's mean at level A (item 8).
   (d) V08a's 10 levels at t-9..t need the returns of months t-8..t (the level at t-9 is the base of month t-8's return).
   (e) A spell (3.7) is a run of consecutive start months in which the item has a call (non-zero stance, full window, M
   exists) with the same stance value; a change of size (+1 to +2) starts a new spell; spells and M6 are counted at each
   horizon in each half.
   (f) Sources checked by the code check: the Investment Clock's Table 6 confirmed cell by cell; Marks 2018-10 confirmed;
   Moskowitz and Grinblatt 1999-08 confirmed (20 industries, top and bottom three, 6-month ranking from secondary
   descriptions; the paper's own text was not read); Fisher and Statman 2000-03 confirmed for the contrary sign of
   individual investors' sentiment; that their individual-investor series is the AAII survey could not be confirmed, so
   S(aaii) is recorded as a stand-in for it (date kept: the source states the item and the sign); the words 'no small-cap
   link found' in V12's source cell are unconfirmed and no rule uses them."
4. **C4 (MUST, before the replay).** Write the macro/CHANGES.md entry for monitor-2.0.0 (1.6) and the TRIAL_LOG T08 entry
   (3.11 step 4: commit, command, output folder docs/research/monitor/views_2026-12/) before running
   `--step replay --i-am-the-logged-run T08`.
5. **S1 (SHOULD).** Extend the registry test (tests/views_smoke.py, section (g)): parse the numbers in each pair fragment and
   compare them with `args` hi / lo and with the branch name (">= hi" -> "high", "<= lo" -> "low"); add hand cases for V06
   (inverted at t-11 vs t-12; steep at 33 / 34), V09 oil (both > 0, mixed), V11 (33 and fed_gate 1.0 edges), V14 R2 (the
   -10 x y10_12m edge), V04 R3 (S(baa) 50) and R4 (5.0).
6. **S2 (SHOULD).** runner.py line 298: default `--out` for the replay to `docs/research/monitor/views_2026-12` (3.11 step 4)
   instead of `views_replay` in the working directory.
7. **S3 (SHOULD).** Have the replay write, per level, flags for 3.10's plain-words rows (B2 score above every view's; B1
   above E1 or above every view; E2 above / below E1) and, per member, the count of non-zero stances on items without a full
   window ("counted", 3.10), so the write-up copies them rather than picks them.
8. **S4 (SHOULD).** BUILD_NOTE "needs the checker" item 4: add that DM's first V08a stance also moves (1975-09 -> 1975-10)
   and with it V08a's CASH line and E1 A in 1975-09.
9. **S5 (SHOULD).** views_smoke (a-synth): use at least two cut dates and add a planted one-month look-ahead in a board
   reading that must FAIL, so the synthetic check cannot pass a one-month look-ahead by chance.
10. **S6 (SHOULD).** At step 5, the dashboard shows V07 as "no stance: source stopped since 2025-03" and lists the dark
    sub-rules of V09, V13 and V15 beside their stances (3.10).

## Summary in plain terms

The code does what the registered text says. I rebuilt every view's stance from the protocol's words with my own code and
got the same answer in every month for every item; the census counts also match my own recount. The scoring code passed my
hand-worked cases, and the four investment sources are confirmed except one detail I could not reach (whether Fisher and
Statman's small-investor survey was AAII), which only needs a note. Four things must be done before the one replay run: make
the look-ahead test also check the cut month (it currently misses a one-month peek, which I showed with a planted error),
make the replay start from freshly pinned inputs and record the code version, write a short logged clarification of four
readings the text left loose, and write the change-log and trial-log entries.

---

## RECHECK (2026-12-10)

VERDICT: APPROVED FOR THE REPLAY, once the TRIAL_LOG T08 entry is written (C4's second half; that is a log entry, not code).

Checked in the checker's clone at 83e3c08 (corrections) on top of d43e6da (3.13, macro/CHANGES.md). No outcome was
computed on the real data and `--step replay` was not run.

1. **`git diff 3b1bc38 83e3c08 -- macro/views tests/views_smoke.py`, read in full.**
   - **C1** is exactly as written: runner.py `n, bad = compare(full, b, pd.Period(c, "M") + 1)`, so the gate covers every
     month up to and including the cut month.
   - **C2** is as written. `replay_preflight`:
     - (d) refuses if <out>/replay.json exists, and step_replay checks again;
     - (c) records `git rev-parse HEAD` and requires a clean `git status --porcelain -- macro/views tests/views_smoke.py`;
     - (a) assembles the inputs into a new `tempfile.mkdtemp()` folder;
     - (b) runs the truncation test first, and on FAIL stops and writes the lines into replay.json.
     The default --out is docs/research/monitor/views_2026-12 (S2).
   - **score.py** changes are additions only. `stances_without_full_window` counts non-zero stances on items with no
     full window: presence of returns only. `flags_310` turns the all-months scores into 3.10's plain-words rows (B2 above
     every view; B1 above E1 / every view; E2 vs E1). It names no view and orders nothing, so it selects no winner. No
     existing scoring line changed.
   - stance.py, dials.py, inputs.py, registry.py, series.py, census.py, paper.py, forecast.py and ledger.py are
     unchanged (`git diff --quiet`).
   - The new tests (S1 thresholds and branch names, edge cases for V06 / V09 oil / V11 / V14 R2 / V04 R3-R4; S5 two cut
     dates, cut month gated, planted S(baa) look-ahead) are sound.
2. **Unchanged outputs, unchanged stances.**
   - views.json, CENSUS.md and census.csv are byte-identical at 3b1bc38, at 83e3c08 and in the working tree.
   - My independent re-implementation against views.json: 0 differing cells.
   - My re-implementation against the CURRENT code (a fresh Build at HEAD): 0 differing cells across stances, E1 and dials.
3. **Smoke test and the planted look-ahead.**
   - `python3 tests/views_smoke.py`: 92 PASS, 0 FAIL, exit 0, last line `VIEWS SMOKE OK`.
   - Replanted look-ahead (V12 reads S(aaii) at t+1) in a scratch worktree of HEAD. The real-data gate now gives
     **GATE FAIL**:
     - cut 2007-06-30 FAIL {V12.aaii, stance V12 A, E1 A};
     - cut 2019-12-31 FAIL (same);
     - cut 1994-12-31 PASS, because aaii is not scored before 1997-07.
   - truncation_real.txt at 83e3c08: PASS at all eight dates, cut month included.
4. **Protocol 3.13.** Items (a)-(f) are C3's text word for word. Item (g) is accurate: 0 differing cells over 17 views,
   both levels and 623 months; census counts equal; C1 and C2 made before the replay; neither changes a stance or a score.
   The macro/CHANGES.md monitor-2.0.0 entry is present.

**Still open before `--step replay --i-am-the-logged-run T08`**
- (MUST) Write the TRIAL_LOG T08 entry: commit, command, output folder. docs/research/monitor/TRIAL_LOG.md has no T08 at
  83e3c08.
- (SHOULD, cheap) The pre-flight guards only macro/views and tests/views_smoke.py. Stances and the paper line also run
  code in macro/monitor (board, par_monthly, run_portfolio); adding "macro/monitor" to GUARDED would also refuse
  uncommitted edits there.
- Note: a truncation FAIL in the pre-flight leaves a "stopped" replay.json, which then blocks any later replay. That is
  as intended (the replay runs once); any rerun after a fix would need a logged decision.

In plain terms: the fixes are in, they change no stance and no score, the look-ahead test now catches a one-month peek,
and the protocol records the clarifications. The one replay can run as soon as its trial-log entry is written.
