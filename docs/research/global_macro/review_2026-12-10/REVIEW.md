# Quant book review, 2026-12-10

Scope: the Global Macro Book as it runs today (A2-final book gm-2.0.4-candidate-x1; 61 markets; Trend 45%, Carry 25%,
Value 15%, Economic trend 15% of risk; monthly; 10% volatility target). Read the way a portfolio manager would read a
book before giving it money: where the return came from, what the risk really is, what it costs, what breaks.
Everything is descriptive: the 2011-2026 holdout is spent, so no number here tests anything and none may be used to
choose a rule. What was computed was written down first (REGISTRATION.md, Q1-Q15); code diagnostics.py, printed
results output.txt. Rule changes after a result (running count): 8, unchanged by this review (first written as 5, which was out of
date; corrected by the referee, checks/REFEREE_RISK_CANDIDATE.md).

## 1. The record in one table (after costs, above cash)

| | 1975-89 | 1990-2010 | 2011-2026 |
|---|---|---|---|
| Book: return a year / volatility / Sharpe | 13.0% / 10.6% / 1.22 | 16.6% / 10.4% / 1.60 | 2.7% / 7.2% / 0.37 |
| Worst fall, longest time below a high | -19.0%, 27 months | -16.8%, 32 months | -16.1%, 85 months |
| Trend alone (Sharpe) | 1.26 | 1.14 | 0.08 |
| Carry alone | 0.76 | 1.30 | 0.22 |
| Economic trend alone | 0.26 | 0.71 | -0.09 |
| Value alone | -0.46 | 0.39 | -0.20 |

Five-year blocks of the book: 2010-14 0.74, 2015-19 0.07, 2020-24 0.06, 2025-26 (21 months) 1.29. Ten-year Sharpe
fell below 0.5 in November 2018 and is 0.28 now. In the book, 2011-2026 (% a year): Trend +2.3, Carry +1.1, Economic
trend +0.5, Value 0.0, costs -1.2. By type of market: bonds +2.0, commodities +0.9, currencies +0.7, stocks +0.4
(currencies made +7.9 a year in 1990-2010).

What holds up: the four types of market carry about equal risk (17-34% each); the book made money in 18 of the S&P
500's 20 worst months of 1990-2010 and 13 of 20 in 2011-2026 (correlation with the S&P -0.28 since 2011); the live
run reproduces the frozen record (correlation 0.996) and records every month.

## 2. Weaknesses, most important first

**W1. The limit on borrowing counts face value, so low-risk notes use it up and the whole book is cut.** (Q11)
The book may hold at most 5 times its capital in face value. A Japanese 2-year note needs enormous face value to
carry any risk: it averaged 1.5 times capital on its own in 2011-2026, and 2- and 5-year notes took 56% of all face
value. The limit was hit in 66% of months since 2011, and each time every position was cut by 41% on average
(20-26% of months before 2011). Result: the book delivered 7.2% volatility against its 10% target (11.0% before the
limit). About a third of the intended risk was never taken. The Sharpe ratio is not much changed by
this; the return and every comparison with stocks are.

**W2. Markets whose price is held still are sized as if they were safe.** (Q14)
Positions are sized by dividing by recent volatility. A managed currency or a pinned bond shows almost no volatility,
so it gets a very large position, until the peg breaks. January 1999: the book lost 9.6% (9.5% in the cloud re-run used here), and all of it was one
position, the Brazilian real (volatility 17% of the other currencies', position 0.29 of capital, loss 9.9% of
capital, 57 times the volatility it was sized on). The Korean won was in this state in every month of 1975-89;
Japan's 2-year note in every month since 2011 and its 10-year bond in 81%. Among the 15 largest single-position
shocks, such markets are three times as common as elsewhere (2 of the 15, 13%, against 4% of all positions held).
A second consequence: in 1975-2010 these markets earned 1.9 to 3.0% a year before costs, in 2011-2026 0.35%. Part of
the old Sharpe ratio came from smooth, managed prices that could not have been traded at those sizes.

**W3. Some positions cost more to hold than they can earn.** (Q15)
Holding Japan's 2-year note cost 0.48 Sharpe units a year in 2011-2026 (median market: 0.03): it made 0.20% a year
before costs and cost 0.20%. The markets above 0.10 (the 2-year notes of Japan, Germany, Canada, the US and
Australia, the won, the Mexican peso) took 55% of face value and 39% of all costs for a net 0.16% a year.

**W4. Costs took a third of the return since 2011** (1.24% a year of 3.94% before costs; 7-8% before 2011). (Q6, Q13)
More than half is the cost of holding and rolling face value, which W1-W3 drive. The Trend score flips sign in
26-31% of market-months and a sign lasts two months (median), but removing its 1-month reading would save only
0.13% a year, so churn is not the main cost and is no reason to change Trend.

**W5. Single months of 5 to 7 times the usual size.** (Q2, Q8, Q12)
October 1987 -19.0% (stocks -13.0), January 1999 -9.6%, April 1980 -9.5%. Alone, the rules had months of -13.1%
(Trend, 1987), -17.5% (Carry, 1999) and -37.4% (Economic trend, March 2020: long five energy markets, scaled up as a
stand-alone book). I tested whether reading risk from the positions held (a covariance model) would have warned: it
would not. It put October 1987 at 7.8 times its forecast and was wrong by more than 3 forecasts in 4.0% of months,
against 2.1% for the present method. Not built. Crashes and peg breaks cannot be read from volatility; W2 covers the
peg part; a monthly book stays in a stock crash to the month end. Plan for a month of -15 to -20% once in decades.

**W6. Value earns nothing and still holds 15% of the risk.** In the book: -0.1, +1.1, 0.0% a year by era; it failed
every registered test before the holdout (Core book v1). Changing its share now would be a choice made after seeing
2011-2026; it belongs to the live record and to the set-aside markets.

**W7. Economic trend has no reading of growth** (only inflation, trade, policy rates, risk appetite): the first-release
growth data exist in the code and did not help in design; no clean sample is left to try again except live months.

**W8. Breadth.** 61 markets, many near copies (four US maturities, three US stock indexes, four oil products).
Weighting by correlation was tried in design and changed nothing. The clean way to add breadth is the 45 set-aside
markets: one run, cannot be undone, needs the user's yes.

**W9. Data and operations.** Six commodities had no free November price, so their positions were "held, not
verified"; 8 of 15 commodity series are doubtful against LSEG; the UK 3-month rate ends and must be replaced before
January 2027.

**W10. Timing.** Positions change once a month; a one-month delay cuts the 2011-2026 Sharpe from 0.37 to 0.22, so the profit
sits in the first weeks after a signal. Weekly staggering was only ever tested inside a bundle that failed.

## 3. What is done about it

| Class | What | Status |
|---|---|---|
| A, errors and operations | UK 3-month rate: the registered default (a third set of candidate sources; if none passes, the three UK markets go flat when the carried value runs out). Commodity prices: filling a missing monthly bar from the daily file is already in the live run (data entry D3, 7 December); the six markets without a November price had no daily bar either, so they need a second free source (not built) | UK rate in this round; second source open |
| B, risk design | One candidate, **gm-3.0.0-risk**: (F1) size on at least half the volatility of comparable markets; (F2) no position where holding costs more than 0.10 Sharpe units a year; (F3) count notes in 10-year equivalents under the 5x limit. Fixed by convention, nothing fitted. Judged on 1975-2010 by risk measures written beforehand; 2011-2026 printed beside the old book; then a live line next to the frozen book | registered, refereed, built outside the frozen engine, run once: see section 4 |
| C, signals | Value's share, growth reading, slower Trend, weekly staggering: live challengers only; the 45 set-aside markets on the user's yes | not changed |
| D, expectations | Planning Sharpe stays 0.37 (range 0.03-0.74); at the full 10% risk that is about 3.7% a year above cash; one month near -10% a decade, -15 to -20% possible | stated |

Tested and dropped as fixes (no support in the data): a covariance model for the book's risk (W5); removing the
1-month Trend reading for cost reasons (W4); a no-trade band (registered D2: turnover is 96% signal); weights by
correlation (design trial: no change); a faster book scaler (registered D3).

## 4. Result of the risk package (added 2026-12-10, after the one deciding run)

Record: risk_run/RISK_RUN_REPORT.txt; checks in docs/research/weakness_check/checks/ (REFEREE_RISK_CANDIDATE,
CHECK_RISK_CODE, CHECK_RISK_RUN: the run check recomputed every deciding number with its own code).

| 1975-2010, decided at the month end, traded a day later | Frozen book | Risk package |
|---|---|---|
| Largest loss from one position in a month | -9.9% of capital | -4.5% |
| Months the borrowing limit cut the book (1975-89 / 1990-2010) | 20% / 26% | 8% / 1% |
| Cost per unit of risk | 0.109 | 0.095 |
| Sharpe (1975-89 / 1990-2010) | 1.22 / 1.58 | 1.11 / 1.40 |

By the rule written beforehand: the three risk checks held (the first two were bound to hold by construction and are
not evidence), but the package lowered the 1975-2010 Sharpe by 0.146, with a lower bound of -0.263 against the allowed
-0.10. Consequence: it runs as a shadow line beside the frozen book ("shadow: lowered the 1975-2010 Sharpe by more
than the 0.10 margin"), first live month January 2027. The frozen book stays the headline. The package is never called
tested: 1975-2010 is where the faults were seen and 2011-2026 was known when the rules were written.

2011-2026, description only: 3.3% a year at 10.5% volatility (Sharpe 0.32) against 2.7% at 7.2% (0.37); the limit cut
10% of months against 65%; its worst month and worst fall were larger (-9.2% against -6.0%; -20.4% against -16.1%),
as expected of a book that takes the full intended risk.

Where the cost came from (described, never chosen between): the volatility floor alone 1.21 / 1.51, the limit in
10-year equivalents alone 1.26 / 1.57, the cost ceiling alone 1.11 / 1.42. So the cost ceiling carries the fall: the
markets it removes (Korean won, Mexican peso, Japan's 2-year note, the real) earned money in the old data, and W3's
reason for it ("cannot earn its keep") was not borne out. A version without the cost ceiling would be a new
registration, made after seeing this result, and needs the user's word.

UK 3-month rate (class A): no free source passed the registered check in two more attempts (the Bank of England's
OIS file has no overlap with the old series; the Debt Management Office's site blocks automated readers), so by the
registered fallback the pound, the 10-year gilt and the 5-year gilt hold no position from the February 2027 decision.

## 5. The live record's data (added 2026-12-12, extended 2026-12-13; W9 was larger than written above)

**The price source does not give the same answer twice.** On 11 December the monthly live run failed its continuity
check twice (book and Trend, 18 of 1,551 position cells over the limit) and recorded nothing. The code was not at
fault: the same code on the saved inputs reproduces the record exactly. Yahoo's monthly price series for the 16 front
futures have no entry for any month that starts on a Sunday, for a set of markets that changes within hours, and one
missing month books two months of that market as zero return. November 2026 starts on a Sunday (next: August 2027,
October 2028). So each monthly run passed or failed on the source's answer of the day; this is also why six
commodities had "no free November price" on 7 December. Evidence: docs/research/global_macro/live_gate_2026-12-11/.

**Fix, in force since 12 December (data entry D4, gm/CHANGES.md).** The 78 Yahoo monthly files are kept in our own
append-only store (branch gm-price-store). Months up to September 2026 are the saved inputs, gaps included (filling
old gaps was tested by the referee and breaks the continuity check itself, 52 cells). From October 2026 the 16 futures
take each month-end price from their daily series (equal to the monthly entry in 3,234 of 3,234 past months); the
other 62 files take the monthly entry. A month is stored once and never changes. Referee, independent code check and
recheck: docs/research/weakness_check/checks/REFEREE_D4_PRICE_STORE.md and CHECK_D4_CODE.md. Two dry runs on GitHub
gave the same 156 prices although the downloads differed; the first real run (48972661428) passed the continuity
check with no cell over the limit, stored the 156 prices and restated two months, old rows kept:

| Book, after costs | Recorded 7 December | Now |
|---|---|---|
| October 2026 | -2.35% (official) | -2.36% (official) |
| November 2026 | -0.03% (held, not verified: six commodities without a price) | +1.08% (official) |

Rule changes after a result, running count: 11 (9 at section 4; +1 for the store, +1 for moving the start of the
daily fill to October 2026 for the futures); 12 with the late-data rule below.

**A second fault, found in that first run: a month could be closed before its data had arrived.** The Fed's daily
exchange rates are the first source for currencies, and in the downloads of 3 and 7 December they ended on 23
November. The month was closed on the last rate in the file, a week early, and written down as official (Carry
-0.65% against -0.08% with the full month; Value +0.10% against +0.59%; neither holds a commodity). Of November's
1.1-point restatement of the book, the price store accounts for about 0.3 on the same downloads; the other 0.8 is
the difference between the downloads of 7 and 12 December, mainly this. The run of the 10th exists to catch late
data and failed this month for the first reason. The referee found the same weakness in two more places: a line's
monthly return also uses each market's price on the first trading day of the next month, and without it the engine
quietly used the month-end price; and when a download fails, the run keeps an older saved copy of the file.

**Fix, in force since 13 December (data entry D5, gm/CHANGES.md).** A month's result counts as verified only when
every daily series the engine reads (63 live series: the Fed's 17 exchange rates, 6 Treasury series, 10
central-bank yield series, 30 daily price series) holds a date on or after the next month's first New York trading
day. Until then each line that held a market of a late series is written down as "held, not verified", with the
late series named, and a health note says what is waited for; a later run that finds the data complete makes the
result official. A futures price taken from a daily series enters the price store only once that series is
complete. The rule changes labels and the timing of a store entry only: no return, position or old month changes.
Referee, independent code check and two rechecks: docs/research/weakness_check/checks/REFEREE_D5_DAILY_SOURCES.md
and CHECK_D5_CODE.md (final verdict: approved, nothing left to fix). The rehearsal on GitHub (run 49045493862)
and the first real run (49047378061, 13 December) found every series complete for October and November 2026 and
changed no label and no number: the record stands as written on 12 December, and the price store is unchanged.

What to expect from now on: the run of the 4th will usually leave the month "held, not verified", because the Fed
publishes a week's rates on the following Monday, and the run of the 10th will usually make it official (on the
Fed's usual calendar the 10th is enough in 48 to 59 of the next 60 months, a run on the 13th in all 60;
live_gate_2026-12-11/fed_calendar_count.py). December 2026 is the known exception: its first trading day after the
month-end is 4 January and that week's rates appear on 11 January, after both scheduled runs, so December becomes
official with a run on or after 12 January, otherwise with the run of 4 February.

**What remains.** (a) The store covers Yahoo's monthly files only; every other input is still read as fetched, and
the continuity check passes with a thin margin (largest difference 0.0016 against a limit of 0.002). (b) The
late-data rule labels a month, it does not replace a source: a series that stops for good keeps its markets "held"
until a new entry deals with it. (c) Found by the referee in the old record and left as it is, because those months
are locked: the energy agency's daily files stop on 5 April 2024 and were the first source then, so the record's
April 2024 returns of the four energy markets end on that day (crude oil +5.45% in the record, -0.44% over the full
month; natural gas -10.62% against -0.89%). From May 2024 the months are complete.

## In plain terms

The four rules are ordinary and sound; they simply earned much less after 2010, as the same rules did for the large
public funds. The fixable faults are not in the rules but in the plumbing around them: a borrowing limit that
low-risk Japanese notes fill up, so the book has run at about 70% of its intended size since 2011; positions in
pinned markets that are far too large (one of them caused the whole of the second-worst month); and a few holdings
that cost as much as they earn. Those three were turned into one risk package. Run once under rules written beforehand, it cut the single-position
accident and the borrowing-limit problem but cost more of the old Sharpe ratio than allowed, almost all of it from
one of its three rules; it therefore runs as a shadow line next to the frozen book, not instead of it.
The rules themselves are left alone, because any change chosen after looking at 2011-2026 would only look better on
paper.
Added 12 December: the live record itself had a data fault. The free price source sometimes leaves out a whole month
for commodities, so a monthly run could fail or lose returns depending on the day it ran. The record now keeps its
own copy of the monthly prices it has used and only adds to it; it is running again, with October and November 2026
restated once. A second fault showed in the same run: exchange rates arrive a few days late, and a run early in
the month had closed the month on the last rate it had. Since 13 December a month's result is marked "held, not
verified" until every daily source has passed the first trading day of the next month. That rule changes labels,
never numbers; in most months the result will be provisional on the 4th and final on the 10th.
