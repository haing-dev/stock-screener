APPROVED WITH CORRECTIONS

# CHECK_VIEWS_RUN: independent check of the one view-system replay (TRIAL_LOG T08)

Checker: a separate Opus agent that did not build, check or run the view code. Date 2026-12-10.
Object: docs/research/monitor/views_2026-12/replay.json and replay_stdout.log (run at HEAD 2c7040a, committed in
a88be47), against MONITOR_PROTOCOL.md part 3 (3.0-3.13).
Work: own clone in the session scratchpad (`views_runcheck/repo`, checked out at a88be47, branches monitor-data-2026-12-07,
situations-inputs and macro-data fetched). Read-only on the repository except this file. `--step replay` was NOT run.
My own numbers were computed in the analysis kernel (Python 3.13.18, numpy 2.5.3, pandas 3.0.5, the same versions as
the shell `python3` the runner used). Own code, written from the words of 3.2, 3.5-3.8 and 3.12-3.13: series loader,
windows / median / calls / base rates / edges / hit rates / spells, B1, B2 (ridge by augmented least squares, not the
runner's normal-equation solve), E2 as-of weights, stationary bootstrap (geometric block lengths, circular, own seeds),
Romano-Wolf step-down, Holm, placebo, forecast table, paper tilt weights and paper statistics. `macro.views.score` was
NOT imported for any number of mine; it was imported once, after my numbers existed, only to diff stance matrices.
What I took from the repository's code: the stances of the 17 views and of E1 from macro/site_data/views/views.json
(independently rebuilt by CHECK_VIEWS_CODE); group scores before 1975 for B2 from the runner's full grid
(`macro.views.runner.Build`, i.e. `macro.monitor.board.compute`; from 1975 they equal board_history.json, checked);
the 2.13 accounting of the paper portfolio (`run_portfolio`, called with MY weight table), as the brief allows.

Bottom line: every number of the replay that I recomputed matches to the last printed digit (deterministic parts) or
within bootstrap sampling error (p-values, intervals). Every label follows 3.7. No number is wrong. The corrections are
about the record's wording and what the pages must and must not say.

## Job 1. The run was clean

| Item | Evidence | Result |
|---|---|---|
| Pre-flight HEAD | replay.json `preflight.head` = 2c7040ae0b39...; replay_stdout.log line 1 | 2c7040a |
| Clean guarded paths | `preflight.git_status_clean` true for macro/views, tests/views_smoke.py | OK |
| Code = the rechecked code | `git rev-parse 83e3c08:macro/views 2c7040a:macro/views a88be47:macro/views` -> 77a1669b... three times; `git diff --stat 83e3c08 2c7040a -- macro/views tests/views_smoke.py` empty; `git diff --stat 83e3c08 a88be47 -- macro/ tests/` empty (so also macro/monitor, used by the loader and the paper line, unchanged) | identical |
| Fresh inputs | stdout: "fresh inputs in /tmp/views_replay_inputs_dbowr74c" (mkdtemp, runner.py 226) | OK |
| Truncation first, eight dates, cut month included | preflight.truncation: 1979-06 .. 2024-03, 54 .. 591 months compared, all PASS; `truncation_result` PASS | OK |
| Pins of 3.12 item 12 | replay.json `pins` = board 4f6fe7ca...32ac3, states ac87b42e...a617cce, monitor-data d28d93a(ea44...), macro-data 264d0a2(cc2f...), situations-inputs 8a941ade55b4...; `sha256sum` of both files at a88be47 gives the same two hashes; d28d93a and 8a941ade resolve on monitor-data-2026-12-07 / situations-inputs, 264d0a2 on macro-data; check_pins in my own Build printed "pins OK" | all equal to 3.12 item 12 |
| Written once | `git log --all -- .../replay.json .../replay_stdout.log` -> only a88be47; runner refuses when replay.json exists (runner.py 220-222, 246-247); stdout has one pre-flight and one "replay written" line | once |
| Order | commits 3e15702 (T08 logged before, 17:13) -> 2c7040a (RECHECK, 17:15) -> a88be47 (results, 17:18); TRIAL_LOG diff 3e15702..a88be47 only appends the "T08 RAN" lines | OK |
| Inputs reproduce | my own loader of the 21 scoring series (menu/targets at 8a941ade, par bonds from month-end DGS10 / DGS20 / DGS30 before IEF/TLT 2002-08, GOLD from 2004-12, HY from 1985-02) vs the runner's `Series.returns`: 0 availability mismatches, max abs difference 0.0 | identical |
| Stances reproduce | views.json (built 3b1bc38) vs a fresh Build at a88be47: 0 differing cells, 17 views + E1, both levels, 623 months (1975-01..2026-11) | identical |

Not covered by the pre-flight (already a SHOULD of the RECHECK, still open): the clean-tree guard covers macro/views
only, not macro/monitor (store, board, situations portfolio). Here it is moot: macro/ is unchanged in git, and my own
loader reproduces every series and every score.

## Job 2. Scores recomputed independently

All 81 member-level-sample rows (every view, E1, both levels; all / first / second half) were recomputed: max absolute
difference against replay.json 0.0 for score, 6- and 12-month edge, hit rates, calls and start months with a call. B1,
B2, E2 (own implementations, both levels, all three samples): identical scores; their stance matrices also equal the
runner's functions cell for cell (0 differing cells; E2 as-of weights max difference 0.0). Clean scores of the eight
dated views and the V08a four-item clean score: identical. Spells and M6 eligibility of every view: identical.
The worked example of 3.6 (a standing stance) scores exactly 0.0 in my code.

Members asked for (mine = file, to the printed digit; calls and hit rate 6 m / 12 m; edges in points):

| Level | Member | Calls | Hit rate | Edge 6 / 12 | Score all | First half | Second half | Clean (mine = file) |
|---|---|---|---|---|---|---|---|---|
| A | V13 | 2002 / 1996 | 0.5662 / 0.5959 | +6.272 / +8.703 | +7.488 | +7.135 | -1.022 | no date |
| A | V10 | 1527 / 1507 | 0.5501 / 0.5504 | +5.130 / +5.185 | +5.158 | +5.037 | +3.648 | no date |
| A | V02 | 4379 / 4331 | 0.5217 / 0.5505 | -0.700 / +1.368 | +0.334 | -0.229 | +1.130 | +1.118 (252 months) |
| A | V08a | 4362 / 4314 | 0.5301 / 0.5272 | +2.218 / +1.732 | +1.975 | +1.967 | +0.246 | +1.179 (224); four paper items +2.459 |
| A | E1 | 878 / 862 | 0.5308 / 0.5539 | +2.442 / +4.821 | +3.632 | +2.969 | +3.414 | no date |
| B | V10 | 714 / 706 | 0.5574 / 0.5765 | +6.028 / +8.007 | +7.018 | +7.194 | +5.618 | no date |
| B | V11 | 166 / 166 | 0.5602 / 0.6386 | +6.009 / +13.699 | +9.854 | +12.071 | +7.629 | no date |
| B | V08b | 3702 / 3666 | 0.5421 / 0.5423 | +3.796 / +3.547 | +3.671 | +5.795 | -2.740 | +1.774 (315) |
| B | E1 | 897 / 896 | 0.5162 / 0.5156 | +0.883 / +0.328 | +0.605 | +3.981 | -11.448 | no date |

Differences: none. (Notes for readers: V11 at level B tilts only SMALL, so 166 calls are 166 start months in 15 spells
over both halves; E1 at level B was right 41% / 39% of the time after 2011, which is the -11.4.)

## Job 3. Uncertainty and labels

Own stationary bootstrap, 10,000 draws, mean blocks 24 and 60, seeds different from 20261101; base rates recomputed in
every draw; centred studentised statistics; one-sided; the larger of the two block p-values decides. Expected
difference from the file: Monte Carlo only. For a p-value p the standard error of one run is sqrt(p(1-p)/10,000)
(0.0022 at p = 0.05, 0.0044 at p = 0.74), so two independent runs differ by about 1.4 times that; adjusted p-values move
somewhat more because each run also estimates sd* (relative error about 1% for most members, up to 2.5% for sparse
members such as V14), which shifts T = score / sd*. Interval ends (5th / 95th percentile of the centred draws) carry an
error of about 2% of sd*.

| Level | Member | sd* 24 / 60 mine (file) | raw one-sided p 24 / 60 mine | Romano-Wolf adjusted p ahead, mine (file) | 90% interval mine (file) |
|---|---|---|---|---|---|
| A | V13 | 2.599 / 2.738 (2.616 / 2.715) | 0.0023 / 0.0037 | 0.0644 [24: 0.038, 60: 0.064] (0.0628 [0.042, 0.063]) | 3.40 to 11.96 (3.38 to 11.98) |
| A | V10 | 3.141 / 2.862 (3.137 / 2.894) | 0.039 / 0.027 | 0.465 (0.455) | 0.35 to 10.64 (0.37 to 10.60) |
| A | V02 | 1.098 / 1.108 (1.100 / 1.107) | 0.378 / 0.383 | 0.975 (0.972) | -1.43 to 2.19 (-1.38 to 2.24) |
| A | V08a | 1.277 / 1.140 (1.277 / 1.149) | 0.044 / 0.026 | 0.516 (0.509) | 0.06 to 4.27 (0.10 to 4.33) |
| A | E1 | 3.131 / 2.883 (3.130 / 2.846) | 0.111 / 0.089 | 0.755 (0.738) | -1.30 to 8.99 (-1.27 to 9.07) |
| A | E2 | 3.713 / 3.815 (3.729 / 3.749) | 0.040 / 0.041 | 0.420 (0.417) | 0.48 to 12.48 (0.38 to 12.59) |
| B | V10 | 3.953 / 3.559 (3.985 / 3.561) | 0.034 / 0.026 | 0.258 (0.258) | 0.79 to 13.77 (0.68 to 13.75) |
| B | V11 | 5.574 / 4.644 (5.585 / 4.722) | 0.034 / 0.020 | 0.258 (0.258) | 1.05 to 19.23 (0.85 to 19.27) |
| B | V08b | 1.468 / 1.455 (1.469 / 1.481) | 0.0021 / 0.0016 | 0.0518 [24: 0.0518, 60: 0.0461] (0.0518 [0.0513, 0.0518]) | 1.69 to 6.48 (1.73 to 6.57) |
| B | E1 | 2.396 / 2.290 (2.356 / 2.309) | 0.352 / 0.361 | 0.785 (0.774) | -2.98 to 4.93 (-2.85 to 4.87) |

Behind-chance adjusted p: within 0.001 of the file for every member listed. All differences are within the expected
sampling error. Placebo (own 1,000 permutations, printed only): V13 A 0.005 (file 0.011), V10 A 0.035 (0.029), V02 A
0.328 (0.319), V08a A 0.041 (0.035), V10 B 0.044 (0.049), V11 B 0.246 (0.244), V08b B 0.005 (0.006), B2 B 0.283 (0.313):
within sampling error.

Romano-Wolf at level B was recomputed from my own bootstrap (replay.json keeps sd* and adjusted p but not the draws, so
the family cannot be rebuilt from the file alone). Family B = V02, V03, V05b, V06, V08b, V09, V10, V11 + B2, E1, E2 = 11
(file: 11 for both directions and both blocks); V15 left out as "too few calls" (M6: second half 41 / 40 start months
with a call, below 60; spells 25 / 22; mine = file). Family A = all 16 views + B2, E1, E2 = 19 (file 19). B1 not tested
(label "not tested"), as 3.7 says.

**V08b at level B: the adjusted p is NOT below 0.05.** File 0.0518 (block 24 0.0513, block 60 0.0518, larger decides).
Mine 0.0518; four further independent bootstraps 0.0514, 0.0502, 0.0531, 0.0502. Over six independent runs the decisive
(larger) p lies between 0.0502 and 0.0531, every time above 0.05. The label does not depend on it: 3.7 requires
"score > 0 in both halves", and V08b's second half is -2.740, so it reads "undecided" whether the p were 0.049 or 0.052.
V13 at level A: block 24 alone is below 0.05 in every run (0.036-0.043), block 60 is not (0.060-0.071); the larger
decides, so 0.06; and its second half is -1.022: "undecided" either way.

Labels against 3.7, every member: "ahead" needs adjusted p < 0.05, score > 0 and both halves > 0: no member meets it.
"Behind" needs the same with < 0: the smallest behind p are V03 B 0.355, V03 A 0.419 and B2 A 0.836: no member. So every
tested member reads "undecided", V15 B "too few calls", B1 "not tested". Matches the file.

Clean months (own Holm, per level, as the code does it):
- A: V01 (166 clean 12-month start months), V02 (252), V07 (334), V08a (224), V12 (308) in the family; V03 (106) and V05a
  (85) "too few clean months". Raw p mine / file: V01 0.376 / 0.370, V02 0.155 / 0.148, V07 0.242 / 0.240, V08a 0.176 /
  0.180, V12 0.241 / 0.245. Holm mine 0.775 for all five (file 0.740). Labels: all "undecided after publication" (clean
  scores +0.7, +1.1, +4.8, +1.2, +3.1, all > 0, Holm p far above 0.05). Matches.
- B: V08b (315) and V02 (252) in the family, V03 (106) "too few clean months". V08b Holm 0.190 (file 0.176) ->
  "undecided after publication"; V02 clean score -0.239 (<= 0) -> "did not hold up" (Holm 0.583 / file 0.576). Matches.
- The three wordings are applied in the order of 3.7 (held up only if adjusted p < 0.05 and score > 0; did not hold up
  if score <= 0; else undecided after publication). Clean eligibility (M6 over the clean months) passes for all seven;
  V07 has only 13 spells (stance changes rarely). Note: 3.7 does not say whether the clean family is per level or one
  family over both levels; the code uses one per level. With one family of seven no label would change (smallest raw p
  0.088 x 7 > 0.05).

## Job 4. B1, B2 and E2 use only windows ended by t

Code path: B1 (score.py 177-197) uses cumulative counts at index k - h, i.e. start months s <= t - h, windows ending by
t. B2 (209-242) fits for year y on rows with s + h <= December of y - 1 ... used January..December of y; standardisation
and bar from the fitting rows only; prediction reads group scores at the stance month. E2 (245-279) reads cumulative sums
at j = k - h for each horizon (calls, base rates, eligible months all with s + h <= t), and the 60-month rule from the
12-month cumulative call months.

Spot checks with my own code: the returns after month t were deleted (set missing) and B1, B2 and the E2 weights were
recomputed at t; the result equals the full-data value at t, both levels, both horizons, for t = 1995-06, 2008-09 and
2020-03 (all True). Worked by hand at 1995-06, level A: B1 US at 6 months = 396 windows (start months 1950-01..1994-12),
US beat the median in 60.35% (ties half) -> > 55% -> +1. E2 weights at 1995-06 (as-of scores, points): V04 7.686,
V06 2.001, V07 4.684, V13 10.390, V14 5.146, V15 5.851 positive (6 views, so E2 differs from E1); V01, V02, V03, V05a,
V05b, V08a, V10 negative (weight 0); E1 stance US -1, EM -1, others 0; E2 stance US -1, others 0. My E2 is not forced to E1
from 1981-04 at both levels; the census prints 1980-12 as the first month E2 CAN differ (3 views with 60 call months,
call counts only): consistent, different questions.

## Job 5. Forecast table and paper portfolio (3.8)

E1 now (2026-11), level A: US +1, T10 -1, T20 -1, others 0. Recomputed (identical to forecast_now):

| Item, 6 months | Months | Median | 25th to 75th | Share ahead of T-bills |
|---|---|---|---|---|
| US, same lean (+1) | 116 | +6.95% | +1.49% to +11.86% | 72.4% |
| US, all months | 617 | +6.96% | +0.56% to +13.02% | 71.0% |
| T10, same lean (-1) | 40 | +0.68% | -1.24% to +2.52% | 42.5% |
| T10, all months | 617 | +3.03% | -0.43% to +6.97% | 58.5% |

12 months (also identical): US same 112, median +12.04%; all 611, +15.03%. T10 same 38, median -1.49%, ahead of T-bills
21.1%; all 611, +6.23%. No cell is "too few cases" at either level. The "same lean" months are overlapping windows (40
T10 months are a handful of episodes).

Paper portfolio: my tilt weights from my own E1 mean (mean over views with a stance of stance / 2; equal to the runner's
m, max difference 0.0), 10 points x m, minus tilts clipped at the holding, plus and minus scaled to the smaller total, no
tilt on an item without a return in t + 1: max weight difference against the runner's table 1.1e-16. Run through the 2.13
accounting with MY table; statistics with my own formulas (Sharpe on returns minus T-bills, ddof 1, x sqrt 12):

| Half | Views: months, return, volatility, Sharpe, worst fall | 60/40: same | File (Sharpe views / 60/40) |
|---|---|---|---|
| First 1975-02..2010-12 | 431, 10.71%, 10.29%, 0.5226, -29.66% | 431, 10.77%, 10.35%, 0.5254, -29.25% | 0.5226 / 0.5254 |
| Second 2011-01..2026-11 | 191, 9.21%, 8.83%, 0.8708, -20.36% | 191, 9.24%, 8.83%, 0.8743, -20.50% | 0.8708 / 0.8743 |

Cross-check without the 2.13 accounting (month-end rebalance, no costs, no first-day returns): 0.5242 vs 0.5266 and
0.8707 vs 0.8722, same picture. The paper line cannot differ much from 60/40 by construction: tilts are on in 407 of 623
months, the mean one-way tilt is 1.0 point, the largest 4.0 points. HY has no first-day return, so its tilts trade at
the month-end close (k0 legs in 235 first-half and 99 second-half months; documented in BUILD_NOTE).
The paired Sharpe test printed in the file (dSR -0.0028, p 0.749; -0.0035, p 0.716) uses the 2.13 code; not re-run.
Note: this 60/40 baseline (0.525 in 1975-2010) is not the 0.549 of part 2's monitor portfolio (T06) because part 3
prices T10 before IEF from month-end daily yields, part 2 from monthly averages (3.2 (a)); the second halves agree (0.874).

## Job 6. Consequences (3.10), row by row

| Row | Occurred? | What 3.10 says must happen |
|---|---|---|
| A view ahead of chance | no | - |
| A view held up after it was published | no | - |
| A view behind chance | no | - |
| Every view undecided | YES (every tested member at both levels; V15 B too few calls) | shown so; the dashboard still shows every view's present stance and E1 |
| E2 above or below E1 | YES: above at both levels (A +6.4 vs +3.6; B +1.4 vs +0.6) | printed; headline stays E1 until the first live review |
| B2 above every investor view | no (A -2.4; B +1.0, below V11 +9.9) | (flag text in file: "did not score above every investor view") |
| Paper portfolio ahead of / behind 60/40 | YES, slightly behind in both halves (dSR -0.003 / -0.004) | printed; the monitor portfolio stays the 60/40 baseline |
| A reading missing in a month | YES (census counts; at the end V07.cape, V13.ey_gap and V15 S03 S07 S08 S11 S12 unread since 2025-03; V09.oil and V15 S14 since 2024-07) | no stance from that sub-rule; counted and printed |
| An item has no series in a window | YES (replay.json `stances_without_full_window`, e.g. V13 A 181 / 187) | not scored; counted |
| Truncation fails / pins differ | no | - |
| Family with fewer than two members | no (19 and 11) | - |
| Score, interval or p not computable | no (`left_out` empty at both levels; no NaN score) | - |
| E1 behind chance | no | - |
| Too few calls / too few clean months | YES: V15 B too few calls; V03 (A, B) and V05a (A) too few clean months | shown so with the record; stays in E1 |
| Did not hold up / undecided after publication | YES: V02 B did not hold up; V01, V02, V07, V08a, V12 (A) and V08b (B) undecided after publication | shown with that label beside the replay label; E1 keeps equal weights |
| Ahead of chance with placebo p >= 0.10 | no | - |
| Census: a view rarely on, or dark live | YES: V07 has no stance since 2025-03 (cape ends 2025-02), so it is dark from the first live month | printed; no rule changes; shown "no stance: source stopped since 2025-03"; out of E1 while dark (automatic: E1 averages views with a stance) |
| B1 above E1 or every view | no (A -3.5, B -6.2) | - |
| Live record differs from replay label | not yet | - |
| Ledger cannot be appended | not yet | - |
| Earlier edition of a dated source | none recorded | - |
| First live review | not yet | - |

Outcomes without a written consequence that occurred: none that changes anything. Two gaps in wording only: (1) a view
dark in PART (a sub-rule's source stopped while others still read: V09 oil, V13 earnings-yield gap, six V15 situations)
has no 3.10 row of its own; 3.12 item 4 (per sub-rule reading) covers it, so the pages should name the stopped sub-rules.
(2) E2 at level A has only 33 / 31 second-half start months with a call (it would be "too few calls" if it were a view);
3.7 applies M6 to views only, so E2 stays in the family as registered; its second-half -7.8 rests on 39 calls.

Trial-log T08 wording against the numbers:
- "V08b +3.7 [+5.8 / -2.7] (adjusted p 0.05, second half negative)": 0.0518 rounded; it can be read as "at the bar". It
  is above 0.05 (job 3). Correction M1.
- "Views paper portfolio ... : no difference": 3.8 calls the line described, never a test; the numbers (dSR -0.003 /
  -0.004, p 0.75 / 0.72; tilts average 1 point) support "no difference shown; by construction the line can barely differ",
  not a finding that tilting does nothing. Correction S1.
- The consequences sentence omits the dark-view row for V07 and the too-few-clean-months rows (V03, V05a). Correction M1.
- Everything else in the T08 lines matches the file at the printed rounding (checked: all 20 level-A and 13 level-B
  scores, halves, E1's interval -1.3 to +9.1, V13's 0.06, paper Sharpes).
- Minor: the pre-run entry says the runner writes "replay.json and the tables"; it writes replay.json only (stdout
  captured separately). No effect.

## Job 7. What the pages must show (from replay.json only), and must not say

Per member and level, copied from replay.json (rounding as below; never recomputed on the page):
score all-months with first and second half (1 decimal), 90% interval (1 decimal; block-24 basic interval, not adjusted
for the number of members: say so), calls and hit rate at 6 and 12 months, Romano-Wolf adjusted p ahead and behind (3
decimals; "not tested" for B1 and V15 B), label, placebo p (printed, no label depends on it), and for dated views the
clean months, clean score with its interval, Holm p and clean label (for V08a also the four paper items, +2.5).

Level A:

| Member | Score [first / second] | 90% interval | Adj. p ahead / behind | Label | Placebo p | Clean |
|---|---|---|---|---|---|---|
| V01 | -0.4 [-1.1 / +0.5] | -2.8 to +2.1 | 0.990 / 0.974 | undecided | 0.605 | 166, +0.7 [-3.3, +5.1], 0.740, undecided after publication |
| V02 | +0.3 [-0.2 / +1.1] | -1.4 to +2.2 | 0.972 / 0.997 | undecided | 0.319 | 252, +1.1 [-0.8, +3.1], 0.740, undecided after publication |
| V03 | -3.9 [-2.9 / -6.1] | -7.4 to -0.4 | 1.000 / 0.419 | undecided | 0.983 | 106: too few clean months |
| V04 | +4.1 [+11.7 / -2.4] | -3.8 to +10.6 | 0.867 / 0.999 | undecided | 0.054 | no date |
| V05a | -2.9 [-4.7 / +3.8] | -7.2 to +2.2 | 1.000 / 0.851 | undecided | 0.830 | 85: too few clean months |
| V05b | +1.1 [-1.5 / +5.1] | -3.5 to +5.8 | 0.972 / 0.997 | undecided | 0.175 | no date |
| V06 | +1.8 [+7.2 / -6.3] | -4.8 to +8.2 | 0.964 / 0.997 | undecided | 0.263 | no date |
| V07 | -0.4 [+3.6 / +1.5] | -10.1 to +7.0 | 0.988 / 0.987 | undecided | 0.552 | 334, +4.8 [-8.3, +13.1], 0.740, undecided after publication; no stance: source stopped since 2025-03 |
| V08a | +2.0 [+2.0 / +0.2] | +0.1 to +4.3 | 0.509 / 1.000 | undecided | 0.035 | 224, +1.2 [-1.4, +4.8], 0.740, undecided after publication; four paper items +2.5 |
| V09 | +0.2 [+4.7 / -7.2] | -6.3 to +6.7 | 0.988 / 0.993 | undecided | 0.400 | no date |
| V10 | +5.2 [+5.0 / +3.6] | +0.4 to +10.6 | 0.455 / 1.000 | undecided | 0.029 | no date |
| V11 | -2.9 [-4.6 / -1.2] | -10.2 to +3.8 | 0.998 / 0.934 | undecided | 0.755 | no date |
| V12 | +2.8 [+2.3 / +0.6] | -4.0 to +9.5 | 0.927 / 0.998 | undecided | 0.294 | 308, +3.1 [-4.8, +9.9], 0.740, undecided after publication |
| V13 | +7.5 [+7.1 / -1.0] | +3.4 to +12.0 | 0.063 / 1.000 | undecided | 0.011 | no date |
| V14 | +7.0 [+0.2 / +7.9] | -1.3 to +18.4 | 0.738 / 0.999 | undecided | 0.131 | no date |
| V15 | +0.3 [+0.6 / -5.9] | -7.0 to +7.4 | 0.988 / 0.993 | undecided | 0.467 | no date |
| E1 | +3.6 [+3.0 / +3.4] | -1.3 to +9.1 | 0.738 / 0.999 | undecided | - | - |
| E2 | +6.4 [+3.7 / -7.8] | +0.4 to +12.6 | 0.417 / 1.000 | undecided | - | - |
| B1 | -3.5 [-3.1 / -3.7] | -5.3 to -2.1 | not tested | yardstick, not tested | 0.998 | - |
| B2 | -2.4 [-5.6 / +3.1] | -6.0 to +1.2 | 1.000 / 0.836 | undecided | 0.895 | - |

Level B:

| Member | Score [first / second] | 90% interval | Adj. p ahead / behind | Label | Placebo p | Clean |
|---|---|---|---|---|---|---|
| V02 | +1.6 [+3.0 / -1.0] | -0.0 to +3.4 | 0.291 / 1.000 | undecided | 0.075 | 252, -0.2 [-2.3, +1.9], 0.576, did not hold up |
| V03 | -1.7 [-1.1 / -3.2] | -3.2 to -0.1 | 0.979 / 0.355 | undecided | 0.934 | 106: too few clean months |
| V05b | -1.0 [-1.2 / -0.8] | -4.1 to +2.2 | 0.932 / 0.942 | undecided | 0.768 | no date |
| V06 | -0.2 [+3.7 / -10.8] | -4.4 to +3.9 | 0.887 / 0.988 | undecided | 0.573 | no date |
| V08b | +3.7 [+5.8 / -2.7] | +1.7 to +6.6 | 0.052 / 1.000 | undecided | 0.006 | 315, +1.8 [-0.5, +6.1], 0.176, undecided after publication |
| V09 | +2.9 [+5.4 / -3.0] | -0.7 to +6.9 | 0.462 / 1.000 | undecided | 0.226 | no date |
| V10 | +7.0 [+7.2 / +5.6] | +0.7 to +13.7 | 0.258 / 1.000 | undecided | 0.049 | no date |
| V11 | +9.9 [+12.1 / +7.6] | +0.8 to +19.3 | 0.258 / 1.000 | undecided | 0.244 | no date |
| V15 | +2.8 [+1.4 / +1.2] | -6.6 to +14.8 | not tested | too few calls | 0.338 | no date |
| E1 | +0.6 [+4.0 / -11.4] | -2.9 to +4.9 | 0.774 / 0.996 | undecided | - | - |
| E2 | +1.4 [+1.7 / -5.5] | -1.1 to +4.8 | 0.694 / 0.999 | undecided | - | - |
| B1 | -6.2 [-6.8 / -8.2] | -9.8 to -2.7 | not tested | yardstick, not tested | 1.000 | - |
| B2 | +1.0 [+1.2 / -0.3] | -1.4 to +3.7 | 0.713 / 0.999 | undecided | 0.313 | - |

Exact words the pages must carry:
- With every replay label: "written in 2026 with the history known" (3.7); with every replay score: "the replay is
  slightly better informed than a live reader" (3.9 / 1.9). Both are in replay.json (`notes`, `label_words`).
- Label words exactly as 3.7: "undecided", "too few calls", "ahead of chance (replay)", "behind chance (replay)",
  "held up after it was published", "did not hold up", "undecided after publication", "too few clean months".
- 3.10 texts (from replay.json `flags`): "E2 scored above E1 on the replay: printed; the headline stays E1 until the
  first live review"; "B2 (the machine) did not score above every investor view"; "B1 scored neither above E1 nor above
  every view". Paper line: printed beside 60/40, "the monitor portfolio stays the 60/40 baseline".
- V07: "no stance: source stopped since 2025-03" (3.10 dark-view row).
- Paper portfolio per half: return, volatility, Sharpe, worst fall, paired test (dSR, p, interval), as in `paper`.
- Forecast table: `forecast_now` cells as stored, "too few cases" where stored; E1 stays the headline lean.

The pages must NOT:
- call any view a winner, best, proven, "most often right" or similar, or rank views as a league table with a top; V11 B,
  V13 A and V14 A have the highest scores and are "undecided" (V11 B rests on 166 single-item calls in 15 spells; V13's
  second half is -1.0; V14's first half +0.2).
- present an interval above zero (V08a A, V10 A/B, V13 A, E2 A, V08b B, V11 B) or a raw p as evidence of skill; the
  label decides, and the interval is not adjusted for 19 / 11 members.
- write V08b's p as "0.05" or say it "reached" or "nearly passed" the bar; it is 0.052 and the second half is negative.
- call B1 "behind chance" (it is a yardstick, never tested) or call any view "does not work"; "undecided" means history
  cannot tell (3.7 last bullet). "Did not hold up" for V02 B is only the label of a clean score of -0.2 with interval
  -2.3 to +1.9.
- show hit rates as the score (B1 A is right 55-56% of the time and scores -3.5: the edge removes the standing rate).
- hide E1's level-B second half (-11.4) or E2's second halves (-7.8 A on 39 calls; -5.5 B).
- show the paper line as an alternative to the monitor portfolio, or compare its 60/40 (0.525) with part 2's 60/40
  (0.549) without saying the T10 series differ.
- show Card 4 or the Macro Compass as scored views (3.4: context only).

## Corrections

MUST
- M1 (record, before the pages copy from it): add a dated correction line under T08 in TRIAL_LOG.md (no result changes;
  rule-change count stays 0): (a) V08b's adjusted p is 0.052 (block 24 0.051, block 60 0.052; the larger decides), not
  below 0.05, and its label is "undecided" in any case because its second half is negative; (b) the consequence rows that
  occurred and are not named: V07 dark since 2025-03 (shown "no stance: source stopped since 2025-03", out of E1 while
  dark), V03 (A, B) and V05a (A) "too few clean months", V15 B "too few calls" (shown with its record, stays in E1).
- M2 (pages, step 5): build the view pages only from replay.json with the numbers, labels and words of job 7 and none of
  the forbidden statements listed there; label the paper line's 60/40 (Sharpe 0.525 / 0.874) as the part-3 series and
  state why it differs from the monitor portfolio's 0.549 in 1975-2010.

SHOULD
- S1: reword "no difference" for the paper line to "no difference shown (described line, not a test; tilts average 1
  point, at most 4)".
- S2: state on the pages that the 90% interval is the block-24 interval and is not adjusted for the number of members,
  and print adjusted p-values to 3 decimals.
- S3: name the sub-rules whose source stopped (V09 oil since 2024-07, V13 earnings-yield gap since 2025-03, V15 S03 S07
  S08 S11 S12 since 2025-03 and S14 since 2024-07) beside the present stances.
- S4: print E2's second-half call counts (A 33 / 31 start months, 39 / 36 calls) beside its -7.8, and E1's level-B
  second-half hit rates (41% / 39%) beside its -11.4.
- S5 (carried from the RECHECK, still open): extend the clean-tree guard to macro/monitor for the live ledger step.
- S6: write in 3.7 (as a clarification, no outcome effect) that the clean-months family is formed per level, as the code
  does; one family over both levels would give the same labels here.
- S7: the forecast table's "same lean" months are overlapping windows; say so beside the counts (T10: 40 months).

Token usage of this check: not available to me (no counter is exposed in this session).
