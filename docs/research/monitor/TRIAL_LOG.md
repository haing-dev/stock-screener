# Monitor trial log (MONITOR_PROTOCOL.md part 2, section 2.18)

Every registered computation of the monitor's situation work, listed BEFORE it is run. Rows are appended, never
deleted; each run adds its date, code version, board version (and board_history.json hash), and the result file.
Status: registered = not run. Rule changes made after a result: 0.

## T00 Galt admission (2.14) - runs first

| id | what | status | run date | code | inputs | result |
|---|---|---|---|---|---|---|
| T00 | John Galt forecast record: pools A+B resolved rows with base rate; counted if n >= 20, >= 6 start months, 90% interval of hit - base rate above 0 | registered | | tools/fcast/score.py + galt_admit.py | macro-vault ledger.csv; cache refreshed <= 7 days | |

## T01 Board re-check and trigger-only facts (2.1 steps 2-3)

| id | what | status | run date | board version / hash | result |
|---|---|---|---|---|---|
| T01a | Board monitor-1.0.1 (M1-M5 fixed): built, independent re-check, truncation test at 8 dates | registered | | | |
| T01b | Trigger-only facts: scorable months, episodes, counted episodes per half and version, too-few-cases list (S01-S16; S15, S16 only if T00 counted) | registered | | | |

## T02 History test S01-S16 (2.4-2.11)

Per situation: two versions (W = with the priced-in leg, deciding; O = without, not deciding) x two halves (D = 1975-2010,
S = 2011-last). Main claim: read-outs, usual rate, yardstick, placebo p, episode-bootstrap interval, label. Other cells:
each listed target and the main target at 3, 6, 12 months (descriptive).

| id | situation | main claim | other cells (descriptive) | conditional on | status |
|---|---|---|---|---|---|
| T02-S01 | Credit squeeze | S&P 500 fall 6 m (W, O) x (D, S) | small caps (fall); high-yield bonds (fall); banks (fall); tech (fall); all at 3/6/12 m |  | registered |
| T02-S02 | Tightening into a slowdown | S&P 500 fall 12 m (W, O) x (D, S) | long Treasuries (rise); small caps (fall); banks (fall); all at 3/6/12 m |  | registered |
| T02-S03 | Rate shock | S&P 500 fall 6 m (W, O) x (D, S) | tech (fall); long Treasuries (fall); small caps (fall); all at 3/6/12 m |  | registered |
| T02-S04 | Fuel shock | consumer discretionary fall 6 m (W, O) x (D, S) | S&P 500 (fall); long Treasuries (fall); energy (rise); oil (fall at 12 months, Galt); all at 3/6/12 m |  | registered |
| T02-S05 | Inflation flare-up: bonds stop hedging | long Treasuries fall 12 m (W, O) x (D, S) | S&P 500 (fall); tech (fall); energy (rise); gold (rise); all at 3/6/12 m |  | registered |
| T02-S06 | Recession onset | S&P 500 fall 6 m (W, O) x (D, S) | small caps (fall); high-yield bonds (fall); long Treasuries (rise); all at 3/6/12 m |  | registered |
| T02-S07 | Liquidity drain | S&P 500 fall 12 m (W, O) x (D, S) | tech (fall); small caps (fall); emerging-market stocks (fall); all at 3/6/12 m |  | registered |
| T02-S08 | Froth narrowing | S&P 500 fall 12 m (W, O) x (D, S) | tech (fall); small caps (fall); all at 3/6/12 m |  | registered |
| T02-S09 | Dollar squeeze | S&P 500 fall 12 m (W, O) x (D, S) | emerging-market stocks (fall); non-US developed stocks (fall); gold (fall); oil (fall); all at 3/6/12 m |  | registered |
| T02-S10 | Fragile calm | S&P 500 fall 12 m (W, O) x (D, S) | small caps (fall); high-yield bonds (fall); all at 3/6/12 m |  | registered |
| T02-S11 | Crowded long | S&P 500 fall 3 m (W, O) x (D, S) | small caps (fall); tech (fall); all at 3/6/12 m |  | registered |
| T02-S12 | Washout (opportunity) | S&P 500 rise 12 m (W, O) x (D, S) | small caps (rise); high-yield bonds (rise); all at 3/6/12 m |  | registered |
| T02-S13 | Fed turns to easing in a weak economy (opportunity) | long Treasuries rise 12 m (W, O) x (D, S) | S&P 500 (rise later; Citrone, Dalio) / fall (Gerstner 2001); gold (rise); all at 3/6/12 m |  | registered |
| T02-S14 | Tight commodity supply (opportunity) | oil rise 12 m (W, O) x (D, S) | energy (rise); broad commodities (rise); all at 3/6/12 m |  | registered |
| T02-S15 | Gold tailwind (opportunity) | gold rise 12 m (W, O) x (D, S) | the dollar (fall); emerging-market stocks (rise); all at 3/6/12 m | T00 counted | registered |
| T02-S16 | Leading industries roll over | S&P 500 fall 12 m (W, O) x (D, S) | banks (fall); consumer discretionary (fall); small caps (fall); long Treasuries (rise); all at 3/6/12 m | T00 counted | registered |

Misses per fall target and half (descriptive): T02-MISS | registered.
Behaving-as-expected line per situation and pooled (reported): T02-BAE | registered.

## T03 Outside checks (2.10, descriptive)

| id | what | status |
|---|---|---|
| T03-S03 | S03 without-version on UK, Germany, Japan, Canada, Australia; country stock market fall 6 m; per country + pooled | registered |
| T03-S10 | S10 without-version on the same five countries; country stock market fall 12 m | registered |

## T04 S17 on WRDS (2.15)

| id | job | what | status |
|---|---|---|---|
| T04a | mon_s17_pull_v1 | Compustat annual + quarterly items, CRSP names/codes, CCM links, CRSP month-end market values (row counts only) | registered |
| T04b | mon_s17_v1 | S17 trigger-only facts first; then labels per half and version (W = price-to-book in leg 3, deciding; O = rel12 only); 49 industries (deciding) and 44 without Banks, Insur, RlEst, Fin, Other (reported); quarterly version from 1985 (reported); move test on 1975-2010 and 2011-last; bridge check 2010-2025 | registered |
| T04c | mon_s17_port_v1 | only if S17 selected: combined monitor portfolio inside WRDS | registered (conditional) |

## T05 Move tests and selection (2.12)

| id | what | status |
|---|---|---|
| T05a | Move test on 1975-2010 per situation with >= 5 counted design episodes (alone column of 2.13; S12 in context, S12 alone reported): dSR, one-sided p | registered |
| T05b | Holm at 5% across S01-S17 (after T04b); selected set committed | registered |
| T05c | Out-of-sample check 2011-last: labels of the selected set (Holm within it), move dSR with 90% interval | registered |

## T06 Monitor portfolio (2.13)

| id | what | status |
|---|---|---|
| T06a | Baseline and monitor portfolio (selected moves), 1975-2010 (in-sample, labelled) and 2011-last (out-of-sample reading); k = 1 decisive, k = 0 and one-month delay reported, 2x costs reported, investable share | registered |
| T06b | Macro Compass 5.0.2 frozen comparison line (labelled tuned on the whole history) | registered |

## Run record

(none yet)
