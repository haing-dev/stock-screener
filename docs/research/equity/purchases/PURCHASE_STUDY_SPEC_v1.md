# Purchase study: spec v1 (2026-12-10)

**What it is.** A look at what the top-performer roster actually bought (13F), what each stock's screening
measures were just before the purchase, and how the purchase turned out, in order to work backwards from the
track record to a screen. Asked for by the user on 2026-12-10 ("start exploring their portfolio history, which new
position they bought, at what time, and how the screening metrics looked at the time, that turned out to be
successful; reverse engineer from the track record, with the transcripts as context").

**Status.** Exploratory and descriptive. Registered in `V04_REGISTRATION.md` addendum A19 BEFORE any outcome was
computed. It adopts no screen and labels nothing "shown". The most it can do is nominate paper candidates, which
are then judged on the live record only (protocol P2). Module `tools/equity/wrds/eq_rev.py`, WRDS jobs
`eq_rev_pull_v<n>` and `eq_rev_v<n>`; statistics only come back.

## 1. Investors (frozen in the module's input block)

Roster (16, rule v3 plus the user's picks, A12 and A18), with the 13F filer numbers of `tfn.s34`:
Harnisch (Peconic 10678), Zlatev (Analog Century 7142), Singer (Elliott 78988), August (Mangrove 13534),
Druckenmiller (Duquesne 13021 and 23704), Robotti (10247), Greenberg (Brave Warrior 16080), Stahl (Horizon Kinetics
44850 and 49373, firm-wide), Sacerdote (Whale Rock 11405), Nygren and Fitch (Harris Associates 43485, firm-wide),
Kantesaria (Valley Forge 14460), Li Lu (Himalaya 14546), Hohn (TCI 11194), Sosin (CAS 21801), Pilecki (Gator 8799),
Vinall (RV Capital 26263).

Comparison group = the registered control group (R1) with a 13F filer: Buffett 8350, Ellenbogen 9442, Chanos
12867, Lennon 9090, Keefe 5300, Van Den Berg 15095. It is not read, not screened and not added to the roster; it
only shows what the same tables look like for investors who were not picked on their record.

## 2. Data and dates

- 13F holdings: `tfn.s34`, first versions (`fdate = rdate`), `shares > 0`, quarter-ends 2009-12 .. 2025-12, shares
  summed per investor (all its filer numbers), quarter and CUSIP. CUSIP to CRSP line through `crsp.stocknames_v2`
  at the quarter-end.
- Prices, returns, share factors: CRSP monthly (`crsp.msf_v2`), 2007-01 .. 2025-12; delisting returns are inside
  the monthly return.
- Accounts: Compustat quarterly and annual as stored for the recall test; analysts: I/B/E/S summary; sectors: GICS
  history. **Limit (P6):** Compustat figures are as restated today, dated by the announcement date (quarterly:
  report date + 1 day, else fiscal quarter-end + 45 days; annual: fiscal year-end + 90 days). Printed on the result.
- Purchase quarters q: 2010-03 .. 2025-12. Measures are taken at the quarter-end BEFORE the purchase quarter
  (q - 3 months): the purchase was made some time in the three months after that date.
- No month after 2025-12 is read (seal end).

## 3. Books, weights and purchases

Per investor and quarter-end:
- Book = holdings matched to a CRSP common share line (US-listed common shares, foreign companies included) that
  has a month-end price. Value = shares x CRSP price; weight = value / value of the book.
- **New position** at q: held at q, not held at the quarter-end before, and the investor filed the quarter before.
  Positions in an investor's first filing are not new.
- **Addition** at q: held at both, split-adjusted shares up at least 20% (R2 / A4).
- **Conviction purchase** (R2): a new position or addition that ends among the five largest weights (a) or whose
  bought value is at least 1% of the book (b).
- **Holding spell**: consecutive quarter-ends with the stock in the book. It is closed when the investor files the
  next quarter without the stock; otherwise open (still held at the last filing, or a filing is missing).

Three sets of purchases, one event per investor, stock and quarter:
- **NEW1** = new positions of at least 1% of the book at the first quarter-end they appear.
- **NEW** = all new positions.
- **CONV** = conviction purchases (a or b), which also holds large additions.

**Profile set** of an investor (used for the profile, the winners table and the look-alike score): NEW1 if it has
at least 40 events with measures, else CONV if it has 40, else NEW if it has 40, else the largest of the three
(described only; below 20 events: "too few").

## 4. Stocks and matched groups

- **Stock set B(t)** at each quarter-end t: US-incorporated common share lines ranked in the 3,000 largest by
  market value among such lines, price at least $1, GICS sector known. All industries are in (banks, insurers, real
  estate and biotech too: several roster investors buy them). The registered test universe R3 (1,500 largest,
  price >= $5, median daily dollar volume >= $2m) is flagged inside it.
- **Cell** = quarter-end x GICS sector x size fifth (company market value inside the sector at that date).
- **Matched stocks** of a stock = the other stocks of its cell; if the cell has fewer than 10 other stocks, the
  other stocks of its sector at that date. (With about 3,000 stocks in 11 sectors a cell holds about 55.)

## 5. Measures (37), at the quarter-end before the purchase quarter

Each measure is turned into a place inside the sector: percentile p in (0, 1] among B(t) stocks of the same GICS
sector (1 = highest value of the measure). r = p minus the median p of the stock's matched group ("against
same-size sector peers"; the group median includes the stock itself and needs at least 5 stocks with the measure).

| Family | Key | Measure |
|---|---|---|
| value | ey | EBIT of the last four quarters / enterprise value |
| value | fcfy | (cash from operations - capital spending, four quarters) / market value |
| value | ep | net income of the last four quarters / market value |
| value | fep | consensus EPS for the current fiscal year / price |
| value | bp | common equity / market value |
| value | sp | sales of the last four quarters / enterprise value |
| value | dy | dividends per share of the last four quarters / price |
| quality | roe | net income / average common equity |
| quality | roc | EBIT / (net working capital + net fixed assets) |
| quality | gm | gross margin |
| quality | opm | operating margin |
| quality | fcfm | free cash flow / sales |
| quality | acc | accruals: (net income - cash from operations) / average assets (high = weaker) |
| quality | pio | Piotroski score |
| stability | s01 | loss years in the last ten fiscal years (high = less stable) |
| stability | s02 | spread of the operating margin over ten fiscal years (high = less stable) |
| growth | sg | sales growth, last four quarters against the four before |
| growth | gr3 | sales growth a year over three years |
| growth | g02 | EPS growth a year over five fiscal years |
| growth | dgm | change in gross margin over four quarters |
| growth | dopm | change in operating margin over three fiscal years |
| growth | e04 | expected EPS growth: next fiscal year / current fiscal year - 1 |
| growth | ltg | analysts' long-term growth forecast |
| capital | lev | net debt / assets |
| capital | b01 | net debt / EBITDA |
| capital | c04q | diluted shares now / twelve quarters ago (low = buybacks) |
| capital | c01 | capital spending / sales |
| capital | ag | asset growth over four quarters |
| price | mom | return of months t-11 .. t-1 |
| price | p02 | return of months t-5 .. t-1 |
| price | p03 | month-end price / highest month-end price of the last twelve months - 1 |
| price | r36 | return of the last 36 months |
| price | vol | spread of the last twelve monthly returns |
| attention | rev | change in the current-year EPS consensus over three months / price |
| attention | nown | number of 13F filers holding the stock one quarter earlier |
| attention | n1 | number of analysts in the current-year EPS consensus |
| size | size | company market value |

Formulas are those of the recall engine (`eq_recall` 1.2.1) where the measure exists there; the functions are
copied unchanged and a test checks that the copies are identical.

## 6. Outcomes ("did it turn out well")

For every stock of B(q), from two starting points: the purchase quarter-end q (first date the position is seen),
and the filing date, taken as the month-end two months after q (13F reports are due 45 days after the quarter-end:
the first date a follower could act). Horizons 12 and 36 months; a window must end by 2025-12.
- R = total return over the window; a month without the stock's own return takes the equal-weight return of its
  sector (A10 2d: proceeds reinvested in the sector).
- **Excess** x = R minus the mean R of the matched stocks.
- Place = (rank of R among the stock and its matched stocks - 0.5) / number of stocks in that group. **Beat** =
  place above 0.5; **winner** = above 0.8; **loser** = below 0.2 (symmetric for any group size); doubled = R >= +100%;
  halved = R <= -50%.
- One more window is reported beside these: the purchase quarter itself (the three months before q, matched stocks
  of the quarter-end before): it shows whether a stock was bought into strength or weakness, not what a buyer
  earned.
- **While held**: from q to the quarter-end after the last one at which the position is reported (open positions:
  to the investor's last filing or 2025-12); excess against the matched stocks of q over the same months.

By construction the stock set itself has beat 50%, winner 20%, loser 20% and mean excess about 0.

## 7. Tables (per roster investor; roster pooled; control pooled)

- **T1 Activity and coverage.** Quarters filed, book size, events in each set, share of new positions inside B and
  inside R3, share of 13F value matched to CRSP, weight at first report, quarters held.
- **T2 Profile and winners.** Per measure, for the profile set: events with the measure; median p of the
  purchases; median p of their matched stocks; gap (median r) over all years, over purchases up to 2016-12 and from
  2018-03; then "worked minus did not": median r of purchases that beat their matched stocks over 12 months minus
  the median r of those that did not (all years, up to 2016-12, from 2018-03, and with the 36-month outcome); and
  the same difference over the whole stock set (what is true of any stock).
- **T3 Outcomes.** For NEW1, NEW and CONV, each starting point and horizon and "while held": events, beat share,
  mean and median excess, winner, loser, doubled and halved shares; for the 12- and 36-month lines from the
  quarter-end also a one-sided p-value of the mean excess against 2,000 matched random draws (one random matched
  stock per event, seed 20261210) and a 90% interval from resampling purchase quarters. By purchase years 2010-14,
  2015-19 and 2020-24 for the profile set.
- **T4 Look-alike score (the reverse-engineering step).** Fit = profile-set purchases up to 2016-12 (their 12-month
  outcomes end by 2017-12); check = purchases from 2018-03 (2017 is left out so that no outcome month is shared).
  - Weights P ("what he buys"): a = median r over fit purchases, per measure; zero if fewer than 20 fit purchases
    have the measure, or |a| < 0.10, or |a| is less than twice the standard error of a median of that many places
    (0.72 / square root of n: 0.16 at 20 purchases, 0.11 at 40, below 0.10 from 52).
  - Weights W ("what he buys that worked"): the same over fit purchases that beat their matched stocks over 12
    months (at least 20 with the measure).
  - Printed only, no score: D = median r of fit purchases that worked minus those that did not (shown when it
    exceeds the same floor times the square root of 2).
  - Score of a stock at t = average over families (size left out) of the mean of a x r over the family's measures
    with a nonzero weight; no score if fewer than half of the nonzero-weight measures are present. A score needs at
    least two nonzero weights.
  - **Look-alike** = score in the top fifth of its cell (cells with fewer than 10 scored stocks: of its sector at
    that date).
  - Recall: share of check purchases whose stock was a look-alike at the quarter-end before the purchase quarter;
    base = share of look-alikes among scored stocks of the purchase's cell (of its sector for a small cell; about
    20%); lift = recall / base, with a 90% interval from 2,000 resamples of the purchases. Reference bar (the recall
    gate of A10): lift at least 2.0 with the interval above 1.25.
  - Outcome of look-alikes: the look-alike stocks at each check date (quarter-ends from 2017-12), outcome from the
    following quarter-end over 12 months (dates to 2024-09) and 36 months (to 2022-09). Per date the look-alikes'
    mean excess is taken sector by sector and the sectors are weighted by the sector shares of the investor's fit
    purchases ("in the sectors where he buys"); then the mean over dates, a Newey-West t, the share of dates above
    zero and the beat share.
  - Investors without 20 fit and 20 check purchases: profile from all purchases, no check ("not checkable").
  - Pooled profiles: roster = mean of the investors' fit medians per measure (investors with a fit and a check
    set, at least 4), weight if at least 0.10; recall on those investors' check purchases; sector weights from their
    fit purchases. Control likewise (at least 3 investors).

- **T5 Style and selection.** For each purchase with a 12-month outcome: its excess, and the mean excess over the
  same twelve months of the look-alike stocks of its sector at the quarter-end before the purchase quarter (fewer
  than 3 such stocks: of all look-alikes at that date) = "a stock with the same profile". Mean excess of the
  purchases = same-profile stocks (style) + difference (selection), with a 90% interval of the difference from
  resampling purchase quarters. Two lines: all years with the P weights taken from all the investor's purchases (in
  sample: describes), and the check years with the P weights of the fit years (out of time). A selection part near
  zero means a screen on these measures can reproduce what the purchases earned; a large one means the measures do
  not carry it. Pooled: each purchase against its own investor's profile.

## 8. How the result may be read (fixed before the run)

1. Nothing here is a test that can promote a screen. Rule v3 picked these investors on their 2011-2025 holdings
   returns, so their purchases are expected to look good on these years; the check years 2018-2024 lie inside the
   selection years. Only the live record is free of this.
2. Counting. Headline line per investor = mean 12-month excess of the profile set from the quarter-end: 16
   investors and the roster pool = 17 looks, bar 0.025 / 17 = 0.0015 for calling one investor's purchases "ahead of
   matched stocks on history". Look-alike outcome lines (P and W per checkable investor, the two pools) are tries
   under P1 and are added to the ten investors read so far when a bar is printed.
3. A look-alike score becomes a **paper candidate** only if, in the check years, (a) its recall lift is at least
   2.0 with the 90% interval above 1.25 AND (b) the look-alikes' mean 12-month excess is above zero. W is taken if
   it qualifies, else P. A candidate is then frozen and judged on the live record only; one that fails is dropped.
4. "From the filing date" lines say whether someone copying the report could have earned it; "while held" says
   what the investor's own decision earned against matched stocks. T5 is descriptive: it carries an interval, no
   p-value and no label.
5. Transcripts are context: where a card exists, the report sets the measured profile beside the card's rules. No
   weight, threshold or measure is changed after the outcome tables are seen. Any later change is a new version,
   logged, and counted.

## 9. Named file for the user

The job stores one row per purchase (investor, company, ticker, quarter, weight, the measures and their places,
the outcomes) on WRDS as `eq_rev_positions`. A separate export job copies it to the user's own PC
(`Documents\Screenerdata\data`), where a local job turns it into a workbook in
`G:\My Drive\Screener project\Investor purchases`. Claude does not read the rows (WRDS rule: no data rows into AI
tools); it sees counts only.

## 10. Known limits

- 13F shows US-listed long positions at quarter-ends, 45 days late: the purchase date is known to the quarter, the
  price paid is not, and shorts, options, bonds and non-US holdings are missing (Elliott, Duquesne, TCI and RV
  Capital hold much outside it). Firm-wide filers (Harris, Horizon Kinetics) report the firm, not the person.
- Concentrated investors have few purchases (Kantesaria about 12 new positions in ten years, Li Lu about 10): their
  tables describe, they cannot separate winners from losers.
- Late filers (Zlatev from 2021, Pilecki from 2022, Vinall from 2019, Sosin from 2018) have no fit years.
- Matched stocks remove sector and size, not style: an investor who buys growth stocks in a growth decade shows an
  excess that is partly the decade.
- Purchases of one investor are not independent (several stocks of one industry in one quarter, repeated additions):
  p-values from matched draws are too small to that extent; the interval from resampling quarters is the safer one.
