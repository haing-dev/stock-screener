# History test S01-S14: summary (2.1 steps 3-4, run 2026-12-07)

Runner monitor-1.1.2 (code unchanged), board monitor-1.0.1 (board_history.json sha256 4f6fe7ca...), raw store
macro-data 264d0a2 + monitor-data-2026-12-07 d28d93a + situations-data c264bb9 (inputs identical to situations-inputs
8a941ad). Galt NOT counted, so S15 and S16 were dropped before the test and none of their outcomes was computed. S17
runs on WRDS (step 5). Files: trigger_facts.md (step 3), history.json + states_deciding.csv (step 4, committed as
produced), HISTORY_REPORT.md (every cell, from make_report.py).

## The table

Deciding version = with the priced-in leg. "Episodes" = counted episodes with a complete window and a line (2.22 S2).
"Hit rate vs usual" = how often a warning was followed by the predicted move, against how often that move followed any
month. Move p = raw one-sided p of the 1975-2010 move test (k = 1, costs x1); it exists only for situations with at
least 5 design-half episodes. Labels are provisional until S17 joins the Holm family (2.8), but see the note below the
table: none of them can change.

| # | situation | main claim | label 1975-2010 | label 2011-2026 | episodes (1975-2010 / 2011-2026) | hit rate vs usual 1975-2010 | hit rate vs usual 2011-2026 | move p (raw) |
|---|---|---|---|---|---|---|---|---|
| S01 | Credit squeeze | S&P 500 falls, 6 m | undecided | too few cases | 5 / 2 | 1 of 5 = 20% vs 26% | 0 of 2 vs 26% | 0.886 |
| S02 | Tightening into a slowdown | S&P 500 falls, 12 m | too few cases | too few cases | 3 / 1 | 1 of 3 vs 26% | 0 of 1 vs 22% | not tested |
| S03 | Rate shock | S&P 500 falls, 6 m | undecided | too few cases | 7 / 0 | 1 of 7 = 14% vs 26% | none vs 28% | 0.189 |
| S04 | Fuel shock | consumer discretionary falls, 6 m | too few cases | undecided | 2 / 6 | 0 of 2 vs 40% | 3 of 6 = 50% vs 25% | not tested |
| S05 | Inflation flare-up: bonds stop hedging | long Treasuries fall, 12 m | too few cases | too few cases | 2 / 0 | 0 of 2 vs 24% | none vs 56% | not tested |
| S06 | Recession onset | S&P 500 falls, 6 m | too few cases | too few cases | 0 / 1 | none vs 26% | 0 of 1 vs 26% | not tested |
| S07 | Liquidity drain | S&P 500 falls, 12 m | too few cases | too few cases | 2 / 1 | 0 of 2 vs 27% | 0 of 1 vs 23% | not tested |
| S08 | Froth narrowing | S&P 500 falls, 12 m | too few cases | too few cases | 0 / 0 | none vs 45% | none vs 23% | not tested |
| S09 | Dollar squeeze | S&P 500 falls, 12 m | too few cases | too few cases | 1 / 2 | 0 of 1 vs 27% | 1 of 2 vs 22% | not tested |
| S10 | Fragile calm | S&P 500 falls, 12 m | too few cases | too few cases | 2 / 0 | 0 of 2 vs 45% | none vs 22% | not tested |
| S11 | Crowded long | S&P 500 falls, 3 m | undecided | too few cases | 7 / 1 | 2 of 7 = 29% vs 30% | 0 of 1 vs 25% | 0.492 |
| S12 | Washout (opportunity) | S&P 500 rises, 12 m | too few cases | undecided | 1 / 5 | 0 of 1 vs 11% | 2 of 5 = 40% vs 19% | not tested |
| S13 | Fed eases into a weak economy (opportunity) | long Treasuries rise, 12 m | too few cases | too few cases | 3 / 2 | 3 of 3 vs 48% | 0 of 2 vs 27% | not tested |
| S14 | Tight commodity supply (opportunity) | oil rises, 12 m | too few cases | too few cases | 3 / 1 | 2 of 3 vs 69% | 0 of 1 vs 29% | not tested |

Raw placebo p of the cells with at least 5 episodes: 1975-2010 S01 0.771, S03 0.889, S11 0.474; 2011-2026 S04 0.248,
S12 0.194. No label is "shown not to work" (the exact Clopper-Pearson bound stays above usual + 10 points everywhere,
e.g. S03 1 of 7: upper bound 52% vs usual 26%).

**Why the labels cannot change at step 6.** "Shown" needs a Holm-adjusted placebo p below 0.05; every raw placebo p
above is already larger than 0.05, and adding S17 to the family can only raise adjusted p-values. "Too few cases" and
"shown not to work" do not use Holm. So the labels above are final for S01-S14; step 6 only adds S17's own label.

**Move tests (1975-2010, the "alone" move on the 60/40 baseline, k = 1).** Only S01, S03 and S11 have 5 or more
design-half episodes, so only they are in the move family: dSR -0.013 (p 0.886), +0.010 (p 0.189) and 0.000 (p 0.492).
k = 0, the one-month delay and twice the costs give the same picture (smallest p 0.171, S03 at k = 0; HISTORY_REPORT.md). The smallest raw p is 0.189,
so none of S01-S14 can pass Holm at 5% whatever S17 adds.

Other read-outs (all in HISTORY_REPORT.md): lead times, re-triggers, the "without" versions (not deciding; e.g. S10
without the skew leg: 13 / 9 episodes, 23% vs 26% and 44% vs 22%), yardstick 2 (the target below or above its own
10-month average, S&P 500 falls at 6 months: 37% vs 26% in 1975-2010 and 40% vs 26% in 2011-2026, i.e. the plain trend rule warned
more often than chance where most situations did not, shown and not tested), the other targets at 3/6/12 months, misses
(S&P 500 falls of at least one year's volatility: 1975-2010 5, of which 3 warned early, 1 late, 1 missed; 2011-2026 2,
both warned early), the behaving-as-expected line (0 to 7 episodes per situation: too few to read), and the outside checks
(S03 pooled over five countries 1975-2010: 24 episodes, 17% vs 25%, placebo p 0.82; S10 pooled 52 episodes, 27% vs
28%, 0.62; 2011-2026 S10 31 episodes, 32% vs 28%, 0.27; descriptive only).

## What 2.17 says happens next

| outcome here | consequence (2.17) |
|---|---|
| S02, S04-S10, S12-S14: fewer than 5 design-half episodes ("too few cases") | outside the move family; no move from history; shown on the page with the full record; live rule 2.12 item 7 (January review once there are at least 5 counted LIVE episodes) |
| S01, S03, S11: "undecided" on 1975-2010, raw move p 0.886 / 0.189 / 0.492 | eligible in principle, but the move test cannot pass Holm (smallest raw p 0.189 > 0.05): no move; record shown; live rule 2.12 item 7 |
| no situation "shown not to work" on 1975-2010 | none is barred from the live rule |
| S04 and S12 "undecided" on 2011-2026; the rest "too few cases" there | reported only (2011-2026 never selects) |
| outside checks, behaving-as-expected line | reported only |
| S17 (step 5) | the coordinator runs mon_s17_pull_v1 then mon_s17_v1 on WRDS and types the deciding statistics into s17_result.json; then step 6 (`--step select --s17 s17_result.json`) completes the Holm families. S17 can be selected only if its own move test p, Holm-adjusted over the 4-member family (S01, S03, S11, S17), is below 0.05 (i.e. raw p below 0.0125 if it is the smallest), its 1975-2010 label is not "shown not to work" and it has at least 5 counted design episodes. If no S17 result arrives within 60 days, S17 enters with p = 1 (`--s17-missing`) |
| selection empty (the likely outcome unless S17 passes) | monitor portfolio = the 60/40 baseline; the page says no move passed; the out-of-sample reading is "not applicable (no move selected)" (G8); the live rule continues |
| S17 selected | S17's move enters the monitor portfolio; its history runs in WRDS (mon_s17_port_v1) with the selected states shipped in (G6, G7 apply) |

Steps not run here: `--step select` and `--step portfolio` (they wait for S17). Step 8 (independent check of steps 3-7)
follows step 7.

## In plain words

We replayed 14 warning signals over 1975-2010 and checked them again on 2011-2026, using only what was known at each
date. Most signals fired too rarely to judge (fewer than 5 times in 36 years), mainly because several of their inputs
(VIX, skew, investor polls, price-to-earnings data) only start in the 1990s. The three that fired often enough (credit
squeeze, rate shock, crowded long) did not beat chance: after they fired, stocks fell about as often as they do after
any month, or less. Acting on them would not have improved a plain 60/40 portfolio. Nothing was proven useless either:
the records are simply too short. So, unless the borrowed-money-boom signal (S17, being tested on WRDS) passes on its
own, the monitor will hold the plain 60/40 portfolio and keep scoring the signals live until they have enough cases.

## Final (steps 5-7 and the final check), added 2026-12-07; the text above is kept as written

Files: mon_s17_v1_report.txt and s17_result.json (step 5), selection.md and selected.json (step 6), portfolio.md
(step 7), ../../weakness_check/checks/CHECK_T07_FINAL.md (step 8: APPROVED WITH CORRECTIONS, no must-fix).

| # | situation | main claim | label 1975-2010 | label 2011-2025 | episodes | hit rate vs usual 1975-2010 | hit rate vs usual 2011-2025 | move p (raw) |
|---|---|---|---|---|---|---|---|---|
| S17 | Borrowed-money boom in one sector | that industry lags the market, 12 m | undecided | undecided | 50 / 21 | 13 of 50 = 26.0% vs 26.1% | 6 of 21 = 28.6% vs 29.4% | 0.801 |

- S17's second half ends 2025-12 (the company data end); S01-S14 run to 2026-11.
- S17, reported versions (they decide nothing): without the price-to-book reading 80 and 13 episodes, undecided; the
  quarterly version (report-date timing) reads "shown not to work" on 2011-2025 (29 episodes, 5 hits = 17% vs a usual
  30%, D -0.126 [-0.229, -0.022]) and undecided on 1975-2010 (38 episodes, 12 hits). The 44-industry rows had no
  placebo run. S17 misses: not computed. Bridge to the live source: 75% of months in the same state (bar 70%): valid.
- Final Holm values. Placebo, 1975-2010 family S01, S03, S11, S17: 1.0 each. Placebo, second-half family S04, S12, S17:
  0.581 each (the 0.387 printed in HISTORY_REPORT.md was provisional, without S17). No label changed.
- Move family S01, S03, S11, S17: Holm-adjusted p 1.0, 0.755, 1.0, 1.0. **Selected set: none.**
- Consequence (2.17): the monitor portfolio is the 60/40 baseline; the page says no move passed; the out-of-sample
  reading is "not applicable (no move selected)"; every situation stays on the page with its record and on the live
  rule (January review once a situation has at least 5 counted live episodes).
- The baseline itself (k = 1, costs x1): 1975-2010 11.0% a year, volatility 10.2%, Sharpe 0.549, worst fall -29.2%;
  2011-01..2026-11 9.2% a year, volatility 8.8%, Sharpe 0.874, worst fall -20.5%.
- Correction of wording above ("In plain words"): "Acting on them would not have improved a plain 60/40 portfolio"
  should read "no improvement could be shown" (S03's move: dSR +0.010, raw p 0.189; S01 -0.013; S11 0.000; S17 -0.001).

In plain words: the borrowed-money-boom signal did no better than chance either (26 hits in 100 against the usual 26),
and avoiding the flagged industries did not help the portfolio. None of the 15 signals earned a move, so the monitor
holds the plain 60/40 mix and keeps scoring every signal live. Zero moves was the outcome the protocol named as
likely before the test: 36 years hold too few cases for most of these signals. It does not show the signals are useless.
