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
