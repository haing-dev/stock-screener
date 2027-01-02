# Unusual trades: registration v1 (trial T011)

Written 2027-01-01, BEFORE any flag, outcome or result of this test exists. The only things seen so far are facts
about the sources (`STEP0_PROBES_2027-01-01.md`: which files answer, their columns and how far back they go). The
owner's ask (31 Dec 2026): find footprints that show someone knew something and acted on it, such as the option
buying before a merger in the GreenSky case, and replay in history whether they come before price jumps; first
without paid option data. Plan v1 (private project doc) named six families and twelve metrics; this text fixes them.
The draft was re-read twice by an independent reader, on copies with three and then two planted faults (all five
found); this is the text after both re-reads. The changes made after the second one were not read a third time.

## 1. The question, and what each label leads to
Does a footprint that the public could see on a given day come before a large price move or a takeover bid more often
than on comparable stock-days, and is a paper position taken after it worth anything after costs?
A pass says only that history does not reject the footprint. It is not a claim of an edge and not evidence that
anyone traded illegally. For a metric without a side, a pass on the outcome BIG shows that the footprint comes before
large moves, not which way. PASSED: goes to live paper tracking. PARTLY: described, not tracked; it may be registered
again as a new test with its own count. NOT SHOWN: dropped. TOO FEW: described only. History can only reject.

## 2. Periods and universe
- DESIGN years 2010-01-01 to 2017-12-31: used to fix the cut-offs of section 6, and printed on the scoreboard marked
  as not a test.
- TEST years 2018-01-01 to 2025-12-31 (CRSP ends 2025-12): each labelled test of section 7 is run once (a repeat
  after a technical failure: section 11). A metric whose data end earlier is tested to the end of its data.
- Universe on day p, judged on day p-1: ordinary common shares of a US company on NYSE, NYSE American or Nasdaq in
  CRSP daily (the old share codes 10 and 11); close of $2 or more; market value of $100m or more; median daily
  dollar volume of $1m or more over the 60 trading days to p-1; at least 250 trading days of history.
- For a ratio, the volume of a day and of its history are restated to the share units of day p with CRSP's factors.
  The $2, $100m and $1m tests use the price, volume and market value as they stood on the day, not adjusted.
- While rule 24.6 of the desk system is in force, no return ending after 2026-12-31 is computed in this test.

## 3. Outcomes (events), the same for every metric
Market-adjusted return = the stock's daily total return minus the CRSP value-weighted market return of that day; over
several days, the compound stock return minus the compound market return.
- UP-JUMP: a trading day with a market-adjusted return of +10% or more; DOWN-JUMP: -10% or less; close of the day
  before $2 or more. A delisting return is not a jump. An EARNINGS DAY is the report date of quarterly earnings in
  Compustat (`rdq`) and the next trading day; a quarter without a report date has no earnings day (their number is
  printed).
- MERGER FORMS: Form 425, SC TO-T, SC TO-C, SC 14D9, SC14D9C, PREM14A, DEFM14A, PREM14C, DEFM14C and SC 13E3 in the
  SEC's quarterly form index, under the company's own SEC number. The SEC number is tied to the CRSP stock through
  Compustat's company record and the CRSP-Compustat link valid on the form's date.
- TAKEOVER BID: a company that leaves CRSP by a merger (CRSP's delisting action "merger", the old codes 200 to 299)
  and has a merger form dated within the 18 months before its last trading day; THE FIRST FORM is the earliest such
  form inside those 18 months. Its ANNOUNCEMENT DAY a = the trading day with the largest market-adjusted return
  between 120 trading days before the first form and 10 trading days after it, when that return is +10% or more;
  else the day with the largest market-adjusted return among the six trading days that end on the first form. The
  number of bids dated by each branch is printed. (The forms often come days or weeks after the news; the price
  dates it. This is hindsight in the dating of an outcome only: no flag, control or cut-off uses it.) LSEG's deal list is used on the owner's PC only,
  to count how many days a lies from LSEG's day announced (counts only; it changes nothing).
- A flag dated after 2024-12-31 is judged on the jump part of its outcome only, and so are its controls: bids of 2025
  that had not closed by the end of CRSP are not in the takeover set.
- Composite outcomes in the outcome window of a flag: UP = a takeover announcement day or an up-jump; DOWN = a
  down-jump; BIG = any of the three. The window has H = 20 trading days for every labelled test; H = 1 and 5 are
  printed beside it.

## 4. Flags: rules common to every metric
1. PUBLIC DATE p = the first trading day by whose close the public could have seen the flag. A price or volume of
   day t: p = t. A Form 4, a Schedule 13D or another SEC form: the trading day after its filing date (the files give
   no time of day); an amended form counts from its own filing date and the first filing is used as first filed.
   Short interest: its settlement date plus nine trading days. FINRA's daily short-sale file of day t: p = t+1. A
   bond trade: the day it was reported to the public; trades cancelled, corrected or reported on a later day are not
   used. Nothing with a public date after p enters a flag dated p.
2. WINDOWS. The outcome window of a flag is the trading days p+1 to p+H. The paper position is bought at the close of
   p+1 and sold at the close of p+21. The one day between them is on purpose: the outcome asks what followed the
   flag; the position could only be opened after the flag was seen.
3. ORDER. (i) the quantity of the metric meets its definition on p; (ii) the stock is in the universe on p; (iii)
   rule 4 below; (iv) ONE FLAG A STOCK: a flag that passed (i) to (iii) stops further flags of the same metric on
   that stock for 20 trading days. A metric that describes a state (B3) flags on the first day the state holds and
   not again until the state has ended and begun anew; the 20 days do not apply to it.
4. NOT A REACTION. A flag of families A, C, D or E is dropped when the stock had an up-jump, a down-jump or an
   earnings day in the five trading days to and including p, or when a merger form of the company became public (rule 1) in
   the 250 trading days to and including p (whether or not the company later left CRSP). Family B is not under this
   rule: its controls are matched on what came before (section 7).
5. A "ratio" = the value of the day over the stock's own median of the 60 trading days before it, of which at least
   40 must hold a value; for counts (D2, E1) the median counts as at least 1. A standard deviation of zero gives no
   flag.

## 5. The twelve metrics
Sides: up, down, or none.

| Id | Footprint | Definition of the flag | Side | Outcome of the labelled test |
|---|---|---|---|---|
| A1 | Quiet volume | share-volume ratio at or above its cut-off, on a day whose absolute market-adjusted return is under 2% and with no Form 8-K (8-K or 8-K/A, any item) of the company that became public on p-1 or p | none | BIG |
| A2 | Run-up | market-adjusted return over the five days p-4 to p at or above its cut-off, with the mean of the five days' volume ratios at or above its cut-off, and no Form 8-K of the company that became public on p-5 to p | up | UP |
| A3 | Informed-trading series | the published daily informed-trading measure of Bogousslavsky, Fos and Muravyev (the one of the file's measures that is trained on Schedule 13D days) at or above its cut-off | none | BIG |
| B1 | Opportunistic insider buy | open-market purchases (code P) of one officer or director on one trade date adding up to $25,000 or more, when that insider is not routine: routine = bought in the same calendar month in each of the three years before; an insider with less than three years of filings is not routine | up | UP |
| B2 | Cluster of insider buys | the third distinct officer or director with an open-market purchase of $10,000 or more (summed as in B1) whose trade dates lie within 30 calendar days; p is the public date of the filing that completes the three; only filings public by p count | up | UP |
| B3 | Selling stops | officers and directors of the company had open-market sales (code S) in eight or more of the twelve calendar months that end before the month in which the 90 calendar days to p begin, and none with a trade date in those 90 days, on filings public by p. The state ends when a sale becomes public or the count falls under eight. States are followed from 2007 on: one that already held when a period starts gives no flag | up | UP |
| C1 | Short-volume spike | short-sale volume over total volume in the daily files of FINRA's reporting facilities, summed (not the consolidated file, which starts in 2018), minus the stock's own mean of the 60 days before, over their standard deviation, at or above its cut-off | down | DOWN |
| C2 | Short-interest jump | change of split-adjusted short interest from the report before (10 to 20 calendar days earlier, else no flag), over CRSP's shares outstanding at the settlement date, at or above its cut-off | down | DOWN |
| D1 | Bonds move first | five-day return of the issuer's bonds at or beyond its cut-off on either side, while the stock's five-day market-adjusted return is within 2% of zero. A bond's price of a day = the volume-weighted mean price of its trades; its return = the price of p over its latest price in p-9 to p-5 (both needed); the issuer's = the mean over its bonds weighted by par traded | the bond's | a jump of the bond's side, or a takeover announcement day when the bonds rose |
| D2 | Large bond trades | number of trades of $1m par or more in the issuer's bonds (a size the public could tell from the tape for every kind of bond), ratio at or above its cut-off | none | BIG |
| E1 | Customer option volume | customer call volume (up) or put volume (down) of the stock in the options clearing house's free file, ratio at or above its cut-off | by kind | none: described only |
| E2 | Implied volatility | a jump of implied volatility, and calls priced above puts, before a takeover bid (LSEG sample) | up | none: described only |

E1 and E2 cannot be tested in this design: the free option data hold about two years and LSEG's option codes wait for
an extension of the request-file check. They are described when their data arrive (E1 from the first month the source
serves, with returns from the price vendor to 2026-12-31 at the latest; its cut-off is the 99th percentile of its
ratio over its first twelve months and its description covers the months after), carry no label, and still count
among the looks of section 7.
A3 gets a labelled test only on test years that lie after the last year its authors used to fit the measure, read
from their paper before any run; if that leaves too little (section 7), A3 is described only.
The Schedule 13D (family F) is not a thirteenth metric: the 60 trading days before the public date of a first
Schedule 13D on a company (both names of the form) are days on which informed buying is known to have happened. How
often A1, A2 and A3 flag inside those days, against the controls of section 7 drawn for the same days, is printed as
a calibration without a label (for A3 it is not independent: the measure was fitted on such days).

## 6. Cut-offs
Every cut-off of section 5 except E1's is the 99th percentile of that quantity over all universe stock-days of the
DESIGN years, whatever else the definition asks of the day (for a two-sided quantity the 0.5th and 99.5th; for A2 each
of its two quantities at its own 95th percentile, both required). B1, B2 and B3 have no cut-off: the event is the
flag. No cut-off, definition, floor or window is chosen or changed after an outcome of any year has been seen.

## 7. The labelled test of a metric (test years only)
- CONTROLS of a flag dated p: universe stocks on p without a flag of that metric on p or in the 20 trading days
  before; passing rule 4.4 on p where the metric is under it; in the same fifth of market value among universe
  stocks on p-1 and the same one of the twelve Fama-French industries (CRSP's industry code as dated at p-1); with
  the same answer to "is an earnings day inside the outcome window". A control meets every
  condition of the flag's definition except the quantity at its cut-off (the quiet return and the Form 8-K days
  for A1; the Form 8-K days for A2; the 2% band of the stock for D1) and takes its flag's side for the outcome
  and for the paper return. Further, by metric: B1's and B2's are companies with a Form 4 of an officer or director
  public in the 24 months to p; B3's are companies that meet B3's eight-of-twelve condition and had a sale in the 90
  days; C2's and D's have a short-interest report, or traded bonds, for that day. Of those, the three closest by the
  sum of two rank differences (percentile ranks among the candidates of that flag together with the flagged
  stock, each quantity ranked on its own): the standard deviation of the daily market-adjusted return over the
  60 trading days to p-1, and the market-adjusted return over the 20 trading days to p-1 (ties: the lower CRSP
  number). A stock may serve as a control of several flags. Fewer than three: those there are. None: the flag is
  left out and counted.
- COUNTS FIRST. The number of flags that pass section 4 and have a control, by year, is printed before any outcome
  of the metric is computed.
- LIFT = the share of flags followed by the metric's outcome, over the same share of their controls, pooled over the
  period named.
- THE TEST. A USABLE MONTH has ten or more flags (each with a control) on five or more different days. For each
  usable month, d = the flags' share minus their controls' share. The statistic is the mean of d over its standard
  error (Newey-West, one lag); one-sided p from the normal distribution.
- PAPER RETURN. The flag's return from the close of p+1 to the close of p+21 (for a down-side metric the position is
  short; for a metric without a side it takes the side of the stock's market-adjusted return over p-4 to p, long when
  that is zero or more), minus the mean return of its controls taken on the flag's side, minus a round-trip cost of
  0.30% (market value of $2bn or more at p-1) or 0.60% (below). Returns include CRSP's delisting return; a missing
  one counts -30% for a delisting for cause (CRSP's old codes 400 to 599) and zero otherwise; after the last trading day the value stands still.
  Its mean over usable months and t (Newey-West, one lag) are printed. The cost of borrowing a stock is not in it.
- TWELVE LOOKS. The p-values of the ten metrics with a labelled test are judged by Holm's method at 5% with TWELVE
  in the count (E1 and E2 take the two last places without a p; a metric labelled TOO FEW takes p = 1).
- LABELS, given only when all ten p-values exist (reports before that print counts, lifts and p-values without a
  label). TOO FEW: fewer than 300 flags with a control, or fewer than 24 usable months, in the test years inside the
  metric's data, or fewer than 12 usable months in either half of them (2018-2021, 2022-2025). Otherwise PASSED:
  Holm holds, the paper return after costs has t of +2 or more, and the lift is above 1 in both halves (no
  significance is asked of a half; a half whose controls show no event counts as not above 1). PARTLY: Holm holds
  but the paper-return condition or the both-halves condition (or both) does not. NOT SHOWN: Holm does not hold.

## 8. Printed beside it, without a label
- BACKWARD. Of all up-jumps and down-jumps of the test years and all takeover announcement days of 2018 to 2024: the
  share with a flag of each metric in the ten trading days a-11 to a-2 (a = the day of the event; two clear days
  before it, against dating error), beside the share of the event stock's controls with a flag in the same ten days.
  These controls are drawn as in section 7 for the day a-2, except that having a flag does not bar them.
- The outcome split by earnings day or not, by H = 1, 5 and 20, before and after 2020-01-01, by the fifth of market
  value, and the number of flags by year (a fixed cut-off meets changing markets).
- TOGETHER. How many families flag the same stock within ten trading days, and the outcome share by that count.

## 9. Data and where each thing is computed
| Thing | Source | Where |
|---|---|---|
| Prices, volumes, delistings, industry codes, earnings days, short interest, bond trades | CRSP daily, Compustat, TRACE on WRDS | WRDS Cloud |
| The informed-trading series (A3, to 2024) | the authors' published file | downloaded on the owner's PC, copied to WRDS |
| Insider trades (B), Schedule 13D, Form 8-K and merger forms | the SEC's insider data sets (from 2006) and quarterly form index | downloaded on the owner's PC, copied to WRDS |
| Daily short-sale volume (C1, from 2009-09) | FINRA's files, built the same way in every year | as above |
| Customer option volume (E1) | the options clearing house's free query | a GitHub runner or the PC |
| Deal list and option sample (cross-check of a; E2) | LSEG | the owner's PC only |

WRDS rows stay on WRDS: only pooled statistics come back (counts, shares, means, t-values; no company, no stock-day).
LSEG values stay on the PC. Nothing that names a company together with a flag goes into the public repository or into
a chat: lists of flags travel from the PC to WRDS and are never committed.

## 10. Guards against hindsight (each is checked in the code review)
1. Every flag carries its public date; nothing with a later public date enters it (4.1).
2. Universe, controls and cut-offs use only data to p-1 or of the design years; a condition that a definition puts
   on day p itself uses day p. The one future date a control is matched on is the scheduled earnings day.
3. The outcome window starts the day after the public date; the paper position is opened one close later (4.2).
4. The backward reading leaves two clear days before the event. Reaction flags of families A, C, D and E are dropped
   (4.4); family B's controls are matched on the return and the volatility before the flag instead.
5. Whether a flag is dropped never depends on something that happened after p.
6. A company enters the takeover set only by public records: a merger form and a merger delisting.

## 11. Rounds, records, changes
- Round 1: outcomes and family A on WRDS; families B and F. Round 2: families C and D. Round 3: family E, the
  prints of section 8, the scoreboard and the labels. A metric's test is run once, when its code has been checked on
  a copy with planted defects; a run that fails for a technical reason is repeated only after the reason is written
  down, its partial output is not read for results, and the repeat is said in the report.
- Trial T011 in `docs/research/equity/TRIAL_LOG.md`. These tries are counted here (twelve looks) and not under
  protocol P1 of the investor screens.
- What this text leaves to be fixed from the sources' own layout (which of FINRA's files are summed; how a bond is
  tied to its issuer's stock; which trades of TRACE are left out, such as those not shown to the public at the time;
  the names of fields) is written as ADDENDUM 1 before the first outcome table of round 1 is read, from facts about
  the sources only. A detail that turns up later is fixed by a reader who has seen no outcome of this test.
- Any other change is an addendum with its reason; a change made after a result of the affected metric is counted
  and said in every report of that metric.

## 12. Limits known now
- Withdrawn bids are missing from the takeover set, and bids of 2025 that had not closed (section 3); a bid of 2024
  still pending at the end of 2025 is missing too. A company that was itself a buyer in the 18 months can take the
  form of that earlier deal as its first form: this misdates an outcome, not a flag.
- The day a rests on the price; how far it lies from LSEG's day is counted, not corrected.
- Whether a day had public news is known only from the earnings dates and the Form 8-K index: news that was not
  filed is unseen, and a Form 8-K filed on day p itself is not used (its time of day is unknown).
  Earnings days come from Compustat's report dates as known today; many small companies lack some.
- A volume footprint can pass on BIG simply because volume comes before volatility: controls are matched on the
  volatility and the return before the flag to take most of that out, not all.
- Insiders may not buy while they know of a bid: the takeover part of B1 and B2 leans against them.
- D1 does not count a bid that follows falling bonds (a buy-out with debt).
- The free short-sale files cover off-exchange trades only. Borrowing costs are not in the paper returns of the
  down-side metrics, and 0.60% is a low cost for the smallest companies.
- A control may itself be flagged or have news after p: this leans against the flags.
- Option footprints, the case that started this, cannot be tested before 2025 without LSEG's option codes or a paid
  feed: what this test can say about them is limited to a description.

---
ADDENDUM 1 (2027-01-02, before any flag, outcome or result): `UT_ADDENDUM_1.md` in this folder (section 11).
