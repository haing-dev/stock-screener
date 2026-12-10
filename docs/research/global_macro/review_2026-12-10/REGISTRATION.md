# Quant book review 2026-12-10: what is computed, written before any number

Purpose: a portfolio-manager review of the Global Macro Book (A2-final book gm-2.0.4-candidate-x1, engine gm-2.2.1).
Status of every number below: DESCRIPTIVE. The 2011-2026 holdout is spent (one run, 2026-11-29), so nothing here is a
test and nothing here may be used to choose a rule, a knob or a market. No verdict, pass mark or locked data changes.
Running count of rule changes made after a result (TESTING_PROTOCOL 7.14): 5, unchanged by this file.

Inputs (all committed, public): gm/site_data/series.csv (book, base, four rules alone after costs, S&P, cash; 621 months
1975-01..2026-09), gm/site_data/positions.csv (in-book contributions by type of market and by rule, net positions,
caps, costs), gm/site_data/rules_detail.csv.gz + rules_markets.csv (per market and month: position of the book and of
each rule, signals, 1/3/12-month returns where publishable). Licensed readings stay masked; coverage is printed.
Eras: 1975-1989, 1990-2010, 2011-2026 (to 2026-09). Annualisation x12 / sqrt(12). Returns are in excess of cash.

Diagnostics (fixed list; each printed for the book and, where it applies, per rule and per type of market):
- Q1 Record by era and by 5-year block: mean, volatility, Sharpe, worst fall, longest time below the previous high.
- Q2 Risk delivered vs the 10% target: realised volatility by era and by trailing 12 months (share of months with
  trailing volatility above 15% or below 6.7%); skew, excess kurtosis; the ten worst months with their dates.
- Q3 Dependence on stocks and bonds: correlation and slope to the S&P 500 by era, separately in months the S&P fell
  and rose; mean return in the S&P's 20 worst months; the same against the US 10-year note return (rules_detail r1).
- Q4 Standing position vs timing: per market, contribution = mean position x mean next-month return (standing) plus
  the remainder (timing), summed by type of market and by rule, by era. Only market-months with a published return;
  coverage printed. (Position at month t earns the return of month t+1.)
- Q5 Concentration: share of gross exposure and of in-book profit by type of market and by country block; share of
  months in which one type of market made more than half of the absolute contribution; effective number of
  independent bets from the correlation of the four class contributions and of the four rule contributions.
- Q6 Trading and costs: one-way turnover a year by type of market (sum of absolute position changes), cost drag a
  year by era (positions.csv costs), and cost as a share of the before-cost return.
- Q7 The rules together: correlation of the four rules alone by era; share of market-months where Trend and Carry
  (and Trend and Value) hold opposite signs; in-book contribution of each rule by era.
- Q8 Bad months: every month the book lost more than 5.8% (twice the monthly volatility implied by the target) and
  the rule and type of market that lost it; for each rule alone, its worst month against its own typical month.
- Q9 Signal churn: share of market-months in which the Trend score changes sign; median months a sign is held.
- Q10 Decay: Sharpe over rolling 120 months for the book and each rule; first month it falls below 0.5.

What may follow from them: findings go to REVIEW.md, classified
  A (errors and operations: fixed now, registered in gm/CHANGES.md before code),
  B (risk design by first principles: a registered candidate, judged on live months only unless the rule-change
     procedure of 7.14 is completed; nothing is tuned on 1975-2026),
  C (signal design: registered challengers, live months and the set-aside markets only),
  D (expectations).
No diagnostic outcome selects between versions.

## Addendum 1 (2026-12-10, written after Q1-Q10 were read, before any number below)
Q1-Q10 showed: delivered volatility 7.2% a year in 2011-2026 against the 10% target; the worst months are 5 to 7 times
the monthly volatility; costs take about a third of the before-cost return in 2011-2026; the Trend score changes sign
in more than a quarter of market-months. Three follow-up diagnostics, same status (descriptive, no verdict, no choice
between versions). Input: the A2-final book re-run in the cloud from the cached free inputs at k = 1, seal off
(correlation with the PC record printed; the PC record stays the record).
- Q11 Where the risk target is lost: per era, the average book scaler; share of months the 5x gross cap binds and its
  average scale-down; share of market-months at the per-market cap; gross notional by type of market; volatility of
  the book before the caps, after the per-market caps, after the gross cap.
- Q12 Risk read from the positions held against risk read from past profit and loss: each month, the predicted
  volatility of the positions held = sqrt(w' D C D w), D = the engine's own volatilities, C = correlation of the
  trailing 60 monthly returns (at least 24, pairwise), shrunk half-way to zero off the diagonal (fixed here, by
  convention, before any number), w = the final positions. Reported: its level by era; the ratio of next-month
  |return| to prediction; whether months with a high prediction (top fifth) had higher volatility afterwards than
  months with a low one (bottom fifth); the prediction entering the ten worst months of Q2; the same three numbers
  for the engine's present method (trailing 36-month volatility of the book's own return, i.e. always the target).
- Q13 What is traded: one-way turnover in notional and cost by rule family (change of each family's positions),
  by type of market, by era; for Trend, turnover with the 1-month reading removed from the score (positions rebuilt
  with horizons 3 and 12 only, costs only, NO return printed).

## Addendum 2 (2026-12-10, written after Q11-Q13 were read, before any number below)
Q11-Q13 showed: the 5x cap on gross notional binds in two thirds of the months of 2011-2026 (it cuts every position by
about 40% when it binds) because 2-year and 5-year notes take more than half of the notional; more than half of the
cost is the cost of holding (rolling) notional; a covariance model of the positions held did NOT read the risk better
than the present method (it is dropped as a fix); removing the 1-month Trend reading saves only about 0.13% a year.
Two follow-ups, same status (descriptive, cloud re-run of the frozen book, no verdict):
- Q14 Pinned markets: for each market and month, the engine's sizing volatility divided by the median of its peer
  group, the groups fixed here: stock indexes; currencies; commodities; notes up to 2 years; 5-year notes; bonds of
  10 years and more. Reported: share of market-months below half the peer median, by market; the notional held in
  them; their profit and loss in the ten worst months of Q2 and in total by era; the largest one-month loss of any
  single market in units of its own sizing volatility (list of the 15 largest, with market and month).
- Q15 Cost of holding per unit of risk: for each market, (trading + rolling cost per year of the position held) /
  (position x sizing volatility), in Sharpe units a year, median by era; the markets above 0.10 and above 0.20; the
  net contribution after own costs of those markets by era (in % a year of capital).

## Erratum (2026-12-10, referee)
The running count of rule changes made after a result was 8 when this file was written, not 5 (strategy-record
amendment A8, 2026-12-06). Nothing else changes.
