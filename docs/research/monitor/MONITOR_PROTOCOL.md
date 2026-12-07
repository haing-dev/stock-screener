# Market monitor protocol (MONITOR_PROTOCOL.md)

Part 1: the board and the time machine. Registered 2026-12-06, before any code of step 2 was written (plan v1.1,
docs/research/monitor/MONITOR_AND_STRATEGY_PLAN_v1.1_2026-12-06.md, sections 3.1, 3.4, 5 and 9). Monitor version
**monitor-1.0.1** (macro/CHANGES.md; 1.0.1 of 2026-12-07 = the corrections of the independent check
docs/research/weakness_check/checks/CHECK_STEP2_BOARD.md, registered before their code). Part 2 (situations, history test by episode, outcome tables, moves, live scoring)
is registered separately at step 3, before any outcome is computed.

## 1.1 What part 1 covers, and what it does not

- Covers: the list of board indicators, how each is read in real time, how each is ranked, how groups are coloured, how
  the board as known at every month-end since 1975 is stored (the time machine), the weekly refresh, and the licensed
  (LSEG) readings that are turned into fifths on the user's PC.
- Does NOT cover, and step 2 does not compute: any return after a reading, hit rates, odds, outcome tables, situations,
  moves, portfolios, written commentary. The only market path stored next to the board is the S&P 500 price level,
  shown as plain context in the time machine; no statistic is computed from it.
- Independence (plan section 2): the monitor never reads strategy positions or returns (gm/, tools/gm_live/).
- Macro Compass 5.0.2 (macro/registry.py, macro/engine.py, its site and its paused workflow) stays frozen and unchanged;
  it is kept only as a comparison line at step 4.

## 1.2 Real-time classes

- **A**: a market price, a survey or a count that is never revised (or never revised in practice), or a published
  accounting figure used only after a registered delay long enough for it to be final (earnings: 6 months).
  "In practice" accepts small later corrections that are not stored as vintages (1.0.1): jobless claims (advance figure
  revised the next week), Ritter's IPO counts, Shiller's earnings, Kenneth French's industry returns.
- **B**: first-published values. The vintage start is recorded (the "Data from" column); months before the first
  published value are not read, and a B reading is scored only after 10 years of its own first-published readings.
- **C**: a model estimate, or a series revised later without stored vintages. Shown with its rank and marked
  "estimate"; never part of a group colour, a trigger or any evidence.
- **L**: licensed data (LSEG) read on the user's PC. Only the fifth (1-5) and an on/off flag leave the PC (plan section 9;
  docs/research/lseg/LICENCE_STATEMENT.md). Not part of a group colour (group colours must be reproducible from free data).

## 1.3 Reading a value in real time

1. Month-end grid from 1950-01; the time machine shows 1975-01 onward. The live board adds the current, unfinished month
   with the data known on the run day.
2. Release delay: a monthly figure for month m enters at the end of month m + delay. Quarterly figures are dated at the
   quarter's last month before the delay is added. Daily and weekly figures enter on their date plus the registered
   number of days (claims 5 days after the week ends; CFTC 3 days after the Tuesday report date); the month-end value is
   the last one known on the month's last day.
3. A published monthly figure is carried for at most 2 further months (quarterly: 3) when the next one is late; after that
   the reading is missing. Each reading stores its data date (the month of the oldest input it used).
4. First-published level series (B) with a changing index base: a base change is a month in which the first-published
   monthly log change differs from the latest-revised series' monthly log change by 0.05 or more (the latest series is used
   only to find this month, never as a value). Applies to INDPRO and to quarterly real GDP from ALFRED. A change over k
   months that spans a base change leaves out the base-change month and scales the other monthly changes to k months.
   RTDSM readings are computed inside one vintage and need no such rule.
4b. Units of first-published level series (1.0.1): the series used by mcap_gdp and hh_equity are read in their source's
   first unit, declared per series (NCBEILQ027S and HNOCEAQ027S millions of dollars, TFAABSHNO and GDP billions). A
   one-step change of x1000 between consecutive first releases (base-10 log of the ratio within 0.5 of +3 or -3) is a
   unit change: the values from that observation on are rescaled to the first unit, so later data never changes an
   earlier reading. After this, any one-step change of more than x10 in a class B level input (first-release PAYEMS,
   INDPRO, HOUST, M2SL, GDP, NCBEILQ027S, HNOCEAQ027S, TFAABSHNO, UNRATE) stops the build: no board is written.
5. Philadelphia Fed real-time data set (RTDSM): at month-end m the latest vintage dated in month m or earlier is used,
   and growth is computed within that vintage. ALFRED first releases are used for months that no RTDSM vintage covers.
6. SEC company facts (tech capital spending and debt): a figure enters on its filing date; a later filing of the same
   period (an amendment or the next year's comparative) does not replace the first-filed value. The 4-quarter sum needs
   all four quarters filed (fourth quarter = fiscal year minus the first three); a company with a missing quarter is left
   out of that month and the change is computed on the companies present in both periods. Each company's change is
   computed inside one XBRL concept (1.0.1): the first in the registered order with figures at both dates (capital
   spending: PaymentsToAcquirePropertyPlantAndEquipment, then PaymentsToAcquireProductiveAssets; debt: LongTermDebt,
   then LongTermDebtNoncurrent).
7. Splices: industry, tech and market returns use the ETF where it trades and the Kenneth French industry (or market)
   return before; months French has not yet published use the ETF. A level indicator spliced from two sources is ranked
   as one series. The inflation stand-in is the one exception (window "segments", item 1.4).
8. Earnings: Shiller's monthly earnings; after Shiller's last month, multpl.com trailing earnings; both counted 6 months
   after their month. S&P 500 price: month-end close (Yahoo ^GSPC daily) from 1970, Shiller's monthly price before.
9. Averages over a number of trading days of a daily file (put/call, 1.0.1): the readings averaged must fall within 35
   calendar days of each other, else the reading is missing (an average never spans a gap in the stored file).

## 1.4 Score (rank) rule

- Score of a reading = its percentile (0-100) among all of the indicator's own readings up to and including that month,
  after multiplying by the direction (+1: higher = more pressure; -1: lower = more pressure); ties count half. As
  registered for Macro Compass on 2026-10-23 (macro/engine.py expanding_pct).
- At least 120 own monthly readings (10 years) before a score is given; before that the tile is grey ("not yet scorable").
- Window "two" (levels that drift for decades): the average of the percentile among all past readings and the
  percentile among the last 240 readings (20 years).
- Window "segments": the stand-in readings and the breakeven readings are ranked each among their own segment only
  (each with the 120-reading minimum); the tile shows which segment it is in.
- Window "none": not ranked (calendar).
- In "Priced in" a high score means the market prices little risk or much good news; in "Positioning and flows" a high
  score means crowded, leveraged or one-sided toward risk. Everywhere else a high score means more pressure.
- Group score = the average of the A and B scores in the group that month, shown only when at least 2 are scored. C and L
  readings are shown beside it, never inside it.
- Fifths (used for L readings and shown for all): 1 = score below 20, ..., 5 = score 80 or more. Flag "on" = score 80
  or more.
- Reference lines quoted by investors (column "Pressure when") are shown on the indicator chart; they never change a score.

## 1.5 The board, the weekly refresh and the time machine

- Board today (macro/site_data/monitor/board_now.json): for each group its score and tile colour; for each indicator its
  value, score, fifth, class, data date and whether it is stale (data date older than its registered delay plus 2 months).
- Time machine (board_history.json): for every month-end from 1975-01, every indicator's value, score and data date and
  every group score, exactly as the code computes them with the data cut at that month; plus the 14 fixed episodes of
  gm/site_data/episodes.json as stops (titles and dates only) and the S&P 500 month-end price level as plain context.
- Truncation test (tests/monitor_smoke.py): the raw data cut at eight dates leaves every reading of every earlier month
  unchanged (values, scores, data dates, group scores).
- Weekly refresh (draft workflow macro/monitor_week.yml.draft, not switched on): Saturdays; fetch free data incl. the Cboe
  files; rebuild the board JSON; commit it; dispatch gm_site.yml.
- LSEG fifths: the user refreshes small workbooks on her PC (docs/data_requests/lseg_monitor_2026-12-06/); a PC job turns
  them into real-time fifths and flags with the rule of 1.4. Since 1.0.1 the fifths never reach git in readable form
  (the repository is public; licence statement: results only on the password-protected site): the job encrypts them
  (gzip JSON, AES-256-GCM, key PBKDF2-SHA256 with 250,000 iterations and a random salt in the file header, as the site
  payload) with the site password that the user saves once in a text file on her PC
  (G:\My Drive\Screener project\LSEG\11_monitor\site_key.txt) and writes no fifths without it. The report holds
  counts, dates, formula texts and the ciphertext only. The ciphertext is committed as
  macro/site_data/monitor/lseg_buckets.enc; the site build decrypts it with its password and merges the fifths into the
  encrypted site payload. board_now.json and board_history.json on main hold no LSEG fifths.

## 1.6 Changes

Any change to an indicator, a source, a delay or a rule = a new monitor version, logged in macro/CHANGES.md before the
code changes. Indicators are never dropped after looking at how they behaved; the cap is 85.

## 1.8 Build notes (added with the code, 2026-12-06; no rule above changed)

- The time machine stores complete month-ends only; the current, unfinished month appears on the board today only.
- Board today: each tile shows its latest reading, this month's or else last month's, with its own data date; the group
  score on the board today is the average of the A and B ranks shown in its tiles (at least two).
- Raw folders are read in the order monitor/ (weekly fetch), research/, the Macro Compass raw folder; the board never writes
  to them. Pushes that change macro/ carry "[skip actions]" so the paused Macro Compass workflow does not start.
- Coverage before and after the history repair, with the review's method (dates and counts only):
  docs/research/monitor/step2_coverage/coverage_step2.txt; truncation test on the stored free data:
  truncation_real.txt (0 changed readings at all eight cut dates).
- LSEG fifths are computed by tools/bbgq/lib/mon_lseg.py (same rank rule; the gm/ 2011 seal does not apply to the
  monitor, a separate research line).

## 1.9 Known limits (recorded at 1.0.1, not fixed; a later version that fixes one is registered first)

- Monthly averages with delay "none" (GS10, TB3MS, GS1, GS2, FEDFUNDS, BAA10YM, AAA10YM, the H.10 exchange rates,
  TWEXMMTH: rows curve, y10_*, fed_*, realyield, stockbond, baa*, quality, em_fx, dollar_*, credit_priced, erp, ey_gap,
  fed_priced_*, infl_priced stand-in) are published 1-3 business days after the month ends. The time machine uses
  month m's average at the end of m, while the live board built on the first days of m + 1 shows m - 1's; the last
  time-machine row changes at the next rebuild. The replay is slightly better informed than the live board was.
- Other class B changes (payrolls, housing, m2, indpro, sahm) take each level from its own first release, so annual
  benchmark and seasonal revisions (payrolls about 0.3-0.5% of the level each February; industrial production 1-2%)
  fall inside "now against k months earlier"; the 0.05 rule of 1.3 item 4 catches re-basings only. m2's "as known at
  the time" is met only in this sense.
- calendar counts weekdays; exchange holidays are not taken out.
- 12-month (and longer) changes start in 1951 because the grid starts in 1950-01; "Data from" describes the source,
  not the first board reading.
- Plan v1.1 section 3.1 asks for at least four real-time indicators per group from 1975. Scored by 1975: inflation 3
  (4 once core_cpi is fetched), global 2, priced in 3, positioning and flows 0 (1 by 2000): "Positioning and flows" is
  grey before about 2000 (docs/research/monitor/step2_coverage/coverage_step2.txt).
- Some sources are fetched from pages whose links are found by pattern (Ritter, FINRA): the first weekly manifest shows
  whether they matched; each source fails on its own and keeps the old file.

## 1.7 The 85 indicators (12 groups)

Classes: 63 A, 11 B, 5 C, 6 L. "New fetch" = a free source added by this step (macro/monitor/fetch.py); its readings
appear after the first weekly fetch.

**Economy** (Is the economy slowing?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| sahm | Unemployment rate, 3-month average, minus its lowest 3-month average of the previous 12 months | higher (reference line 0.5) | B | 1960-03 | ALFRED first release of UNRATE | 1 month | all |
| payrolls | Payroll jobs now against 6 months earlier, % at an annual rate | lower | B | 1955-05 | ALFRED first release of PAYEMS | 1 month | all |
| indpro | Industrial production against 12 months earlier, %; across a change of index base the base-change month is left out and the other 11 monthly changes are scaled to 12 months | lower | B | 1927-01 | ALFRED first release of INDPRO (latest INDPRO only to find base changes) | 1 month | all |
| housing | Housing starts, average of the last 3 months against the 3 months ending 6 months earlier, % | lower | B | 1960-07 | ALFRED first release of HOUST | 1 month | all |
| claims | Initial jobless claims (not seasonally adjusted), last 4 weeks against the same 4 weeks a year earlier, % | higher | A | 1967-01 | FRED ICNSA (new fetch) | 5 days after the week ends | all |
| curve | 10-year Treasury yield minus the 3-month Treasury bill rate (monthly averages) | lower (reference line 0.0) | A | 1953-04 | FRED GS10, TB3MS | none | all |
| gdp | Real GDP growth in the latest quarter at an annual rate, as first published | lower | B | 1965-11 (RTDSM) / ALFRED vintages of A191RL1Q225SBEA | Philadelphia Fed real-time data set ROUTPUT vintages, growth inside one vintage (new fetch); where RTDSM has no vintage, the ALFRED first release of A191RL1Q225SBEA (BEA's published % change at an annual rate; new fetch) (1.0.1) | 2 months after the quarter | all |

**Inflation** (Are prices speeding up?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| cpi | Consumer price index, all items, not seasonally adjusted (never revised), against 12 months earlier, % | higher | A | 1913-01 | FRED CPIAUCNS | 1 month | all |
| core_cpi | Consumer prices excluding food and energy, not seasonally adjusted (never revised), against 12 months earlier, % | higher (reference line 2.0) | A | 1957-01 | FRED CPILFENS (new fetch) | 1 month | all |
| cpi_speed | Consumer-price inflation over the past year minus the same measure 6 months earlier, points | higher | A | 1913-01 | FRED CPIAUCNS | 1 month | all |
| expect | University of Michigan survey: expected inflation over the next 12 months, % | higher | A | 1978-01 | FRED MICH | none (final reading at month-end) | all |
| stockbond | Correlation of monthly S&P 500 and 10-year Treasury returns over the last 12 months | higher (reference line 0.0) | A | 1953-04 | market returns (French market before SPY), GS10 | none | all |

**Rates and the Fed** (Is money getting tighter?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| fed_gate | Fed funds rate minus its lowest monthly level of the previous 24 months, points | higher (reference line 1.0) | A | 1954-07 | FRED FEDFUNDS | none | all |
| y10_12m | 10-year Treasury yield, change over 12 months, points | higher | A | 1953-04 | FRED GS10 | none | all |
| y10_speed | 10-year Treasury yield, change over 3 months, points | higher | A | 1953-04 | FRED GS10 | none | all |
| realyield | 10-year Treasury yield minus consumer-price inflation over the past year (CPI not seasonally adjusted), points | higher | A | 1953-04 | FRED GS10, CPIAUCNS | 1 month (CPI) | all |
| y10_ngdp | 10-year Treasury yield minus nominal GDP against 4 quarters earlier as known at the time, points | higher (reference line 0.0) | B | 1965-11 (RTDSM) | GS10; Philadelphia Fed RTDSM NOUTPUT vintages, growth inside one vintage (new fetch); missing where RTDSM has no vintage (1.0.1) | 2 months after the quarter | all |
| bondvol | Standard deviation of daily changes in the 10-year Treasury yield over the last 63 trading days, annualised, points | higher | A | 1962-01 | FRED DGS10 (daily) | none | all |
| m2 | M2 money supply against 12 months earlier, %, as known at the time | lower | B | 1980-01 | ALFRED first release of M2SL | 1 month | all |

**Credit** (Is borrowing getting harder?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| baa | Moody's Baa corporate bond yield minus the 10-year Treasury yield (monthly averages), points | higher | A | 1953-04 | FRED BAA10YM | none | all |
| baa_speed | Change in the Baa spread over 6 months, points | higher | A | 1953-04 | FRED BAA10YM | none | all |
| quality | Moody's Baa yield minus Moody's Aaa yield, points | higher | A | 1953-04 | FRED BAA10YM, AAA10YM | none | all |
| hy_vs_tsy | Return of the high-yield bond fund HYG minus the 7-10 year Treasury fund IEF over 3 months, points | lower | A | 2007-04 | Yahoo HYG, IEF | none | all |
| banks | Bank stocks (KBE; Fama-French banks before it trades) minus the market, 6-month return, points | lower | A | 1926-07 | Yahoo KBE, French 49 industries, SPY / French market | none | all |
| lending | Net share of banks tightening standards on business loans to large and mid-size firms (Fed senior loan officer survey), % | higher (reference line 0.0) | A | 1990-04 | FRED DRTSCILM | 2 months after the survey quarter's first month | all |
| ebp | The part of corporate bond spreads not explained by expected default (Gilchrist-Zakrajsek, Federal Reserve) | higher | C - model estimate, revised: shown only | 1973-01 | Federal Reserve EBP file | 1 month | all |

**Market stress** (Are markets in risk-off mode?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| vol | Standard deviation of the last 6 monthly S&P 500 returns, annualised, % | higher | A | 1926-07 | market returns (French market before SPY) | none | all |
| trend | S&P 500 total return level against its 10-month average, % | lower (reference line 0.0) | A | 1926-07 | market returns (French market before SPY) | none | all |
| drawdown | S&P 500 total return level against its highest month-end of the last 12 months, % | lower | A | 1926-07 | market returns (French market before SPY) | none | all |
| dollar_break | Dollar index against its highest level of the previous 12 months, % | higher | A | 1973-01 | Yahoo DXY; Fed trade-weighted dollar before | none | all |
| small_large | Small minus large US stocks, 6-month return (Fama-French size factor; IWM minus SPY in months French has not published), points | lower | A | 1926-07 | French factors, Yahoo IWM, SPY | none | all |

**Market health** (Are most industries joining in?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| cyc_def | Cyclical industries (home builders, banks, transports, retail, metals) minus defensive (utilities, staples, health care), 6-month return, points | lower | A | 1926-07 | industry ETFs, French industries before | none | all |
| staples_disc | Consumer staples minus consumer discretionary, 6-month return, points | higher | A | 1926-07 | XLP, XLY, French industries before | none | all |
| breadth | Share of the 20 industries above their 10-month average, % | lower | A | 1926-07 | industry ETFs, French industries before | none | all |
| breakdowns | Share of the 20 industries 20% or more below their 12-month high, % | higher | A | 1926-07 | industry ETFs, French industries before | none | all |
| homebuilders | Home builders' return relative to the market against its best level of the last 24 months, % | lower | A | 1926-07 | ITB, French construction industries before | none | all |

**Valuation** (Are stocks priced for perfection?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| cape | S&P 500 price over the 10-year average of earnings after inflation, earnings counted 6 months after their month | higher | A - published earnings used only after 6 months, when final | 1881-01 | Shiller ie_data (P, E, CPI); S&P 500 month-end close; multpl earnings after Shiller's last month (new fetch) | earnings 6 months | two |
| ey_gap | Last 12 months' earnings (counted 6 months late) over the S&P 500 price, minus the 10-year Treasury yield, points | lower | A | 1953-04 | Shiller / multpl earnings, S&P 500, GS10 | earnings 6 months | all |
| mcap_gdp | Market value of US corporate equity against GDP (Fed financial accounts), as first published, % (units: 1.3 item 4b) | higher | B | 2013-04 | ALFRED first release of NCBEILQ027S and GDP | 3 months after the quarter | two |
| rally | 6-month S&P 500 return divided by its swings (standard deviation of the 6 monthly returns times the square root of 6) | higher | A | 1926-07 | market returns | none | all |
| leadership | S&P 500 12-month return minus that of the median of the 20 industries, points | higher | A | 1926-07 | market and industry returns | none | all |

**Fuel** (Are energy costs biting?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| oil_12m | WTI crude oil (monthly average spot price) against 12 months earlier, % | higher | A | 1946-01 | FRED WTISPLC | 1 month | all |
| oil_6m | WTI crude oil against 6 months earlier, % | higher | A | 1946-01 | FRED WTISPLC | 1 month | all |
| oil_real | WTI crude oil divided by consumer prices (CPI not seasonally adjusted), index | higher | A | 1946-01 | FRED WTISPLC, CPIAUCNS | 1 month | two |
| energy_rel | Energy stocks (XLE; French oil industry before) minus the market, 6-month return, points | higher | A | 1926-07 | Yahoo XLE, French industries | none | all |
| oil_curve | WTI futures: nearest contract against the second, % (above zero: supply is tight now) | higher (reference line 0.0) | A | 1983-04 | EIA NYMEX contracts 1 and 2 | none | all |
| fuel_share | Spending on energy goods and services as a share of all consumer spending, % | higher | C - revised national accounts: shown only | 1959-01 | FRED DNRGRC1M027SBEA, PCE (new fetch) | 1 month | two |

**Tech** (Is the tech trade stretched or cracking?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| tech_lead | Tech stocks (XLK; average of French chips, computers and software before) minus the market, 12-month return, points | higher | A | 1926-07 | Yahoo XLK, French industries | none | all |
| tech_break | Tech stocks' return relative to the market against its best level of the last 24 months, % | lower | A | 1926-07 | Yahoo XLK, French industries | none | all |
| tech_breadth | Share of tech industries (chips, computers, software, lab equipment, telecom) above their 10-month average, % | lower | A | 1926-07 | French industries; SMH, IGV, VOX where French has not published | none | all |
| chips_break | Chip stocks (SMH; French chips industry before) against their highest month-end of the last 12 months, % | lower | A | 1926-07 | Yahoo SMH, French industries | none | all |
| tech_capex | Capital spending of Apple, Microsoft, Alphabet, Amazon, Meta, Nvidia and Oracle, last 4 quarters against the 4 before, %, as first filed | higher | B | 2009-01 | SEC company facts (new fetch; XBRL PaymentsToAcquirePropertyPlantAndEquipment) | from the filing date | all |
| tech_debt | Long-term debt of the same seven companies against a year earlier, %, as first filed | higher | B | 2009-01 | SEC company facts (new fetch; LongTermDebt, LongTermDebtNoncurrent) | from the filing date | all |
| cap_vs_equal | Cap-weighted S&P 500 (SPY) minus equal-weighted S&P 500 (RSP), 12-month return, points | higher | A | 2003-05 | Yahoo SPY, RSP | none | all |
| tech_fwd_pe | Information technology sector forward price/earnings over the S&P 500's (I/B/E/S 12-month forward earnings) | higher | L - licensed: shown only as a fifth 1-5 | 1985 (expected) | LSEG Datastream I/B/E/S (user's PC) | none | all |

**Global and the dollar** (Is the rest of the world pulling back?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| dollar_12m | Dollar index against 12 months earlier, % | higher | A | 1973-01 | Yahoo DXY; Fed trade-weighted dollar before | none | all |
| em_fx | Average 12-month change of the South African rand, Indian rupee, Korean won, Mexican peso and Brazilian real against the dollar (those quoted), % | lower | A | 1971-01 | FRED EXSFUS, EXINUS, EXKOUS, EXMXUS, EXBZUS | none | all |
| copper_12m | Copper (World Bank monthly average) against 12 months earlier, % | lower | A | 1960-01 | World Bank commodity prices (pink sheet) | 1 month | all |
| yields_abroad | Average 12-month change of the German and UK 10-year government bond yields, points | higher | A | 1956-05 | FRED IRLTLT01DEM156N, IRLTLT01GBM156N (OECD) | 1 month | all |
| cli_major | OECD composite leading indicators, average of the G7, change over 6 months | lower | C - revised: shown only | 1990-01 | OECD CLI | 1 month | all |
| cli_china | OECD composite leading indicator for China, change over 6 months | lower | C - revised: shown only | 1990-01 | OECD CLI | 1 month | all |

**Priced in** (How much good news do prices already assume?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| fed_priced_1y | 1-year Treasury yield minus the Fed funds rate, points (below zero: cuts are priced) | lower (reference line 0.0) | A | 1954-07 | FRED GS1, FEDFUNDS | none | all |
| fed_priced_2y | 2-year Treasury yield minus the Fed funds rate, points | lower (reference line 0.0) | A | 1976-06 | FRED GS2, FEDFUNDS | none | all |
| infl_priced | 10-year breakeven inflation (from 2003); before that the 10-year yield minus core inflation over the past year, marked as a stand-in and ranked only against the stand-in's own history | lower | A | 1958-01 (stand-in) / 2003-01 | FRED T10YIE; GS10 and CPILFENS for the stand-in | none (stand-in: 1 month) | segments |
| erp | Earnings yield (12 months' earnings counted 6 months late over price) minus the real 10-year yield (10-year minus CPI inflation), points | lower | A | 1953-04 | Shiller / multpl earnings, S&P 500, GS10, CPIAUCNS | earnings 6 months, CPI 1 month | all |
| credit_priced | Baa spread over the 10-year divided by stock market swings (the 'vol' indicator / 100) | lower | A | 1953-04 | FRED BAA10YM, market returns | none | all |
| vix | Cboe VIX index, month-end | lower | A | 1990-01 | Cboe VIX history (FRED VIXCLS, Yahoo before the new fetch) | none | all |
| vix_term | VIX divided by VIX3M (below 1: calm is priced; above 1: stress now) | lower (reference line 1.0) | A | 2006-07 | Cboe VIX3M (Yahoo before the new fetch) | none | all |
| skew | Cboe SKEW index, month-end | lower | A | 1990-01 | Cboe SKEW history | none | all |
| vvix | Cboe VVIX index, month-end | lower | A | 2007-01 | Cboe VVIX history (new fetch) | none | all |
| spx_iv_1m | S&P 500 options, 1-month at-the-money implied volatility | lower | L - licensed: shown only as a fifth 1-5 | unknown (probe) | LSEG (user's PC) | none | all |
| spx_iv_slope | 1-month minus 12-month at-the-money implied volatility (above zero: stress now) | lower | L - licensed: shown only as a fifth 1-5 | unknown (probe) | LSEG (user's PC) | none | all |
| spx_skew_25d | 1-month 25-delta put minus 25-delta call implied volatility | lower | L - licensed: shown only as a fifth 1-5 | unknown (probe) | LSEG (user's PC) | none | all |
| fwd_erp | S&P 500 12-month forward earnings (I/B/E/S) over price, minus the real 10-year yield (10-year minus CPI inflation) | lower | L - licensed: shown only as a fifth 1-5 | 1985 (expected) | LSEG Datastream I/B/E/S (user's PC), GS10, CPIAUCNS | none | all |
| rate_path_fut | 3-month rate implied by the futures contract about a year out minus the nearest one, points (Eurodollar to 2018, SOFR from 2019) | lower | L - licensed: shown only as a fifth 1-5 | 1981-12 (expected) | LSEG Datastream Eurodollar and SOFR futures (user's PC) | none | all |

**Positioning and flows** (Who is crowded in, and who could be forced out?)

| id | Definition | Pressure when | Class | Data from | Source | Release delay | Score window |
|---|---|---|---|---|---|---|---|
| spx_spec | Large non-commercial traders' net long position in all S&P 500 futures contracts, % of open interest (CFTC) | higher | A | 1995-01 (1986 after the new fetch) | CFTC legacy futures-only reports | 3 days after the Tuesday report date | all |
| margin | Margin debt (FINRA customer debit balances) against 12 months earlier, % | higher | A | 1997-01 | FINRA margin statistics (new fetch) | 1 month | all |
| hh_equity | Share of household financial assets held in corporate equities (Fed financial accounts), as first published, % (units: 1.3 item 4b) | higher | B | 2013-04 | ALFRED first release of HNOCEAQ027S, TFAABSHNO | 3 months after the quarter | two |
| ipo | Number of US IPOs over the last 12 months against the monthly average of the previous 5 years, ratio | higher | A | 1960-01 (expected) | J. Ritter IPO statistics (new fetch) | 1 month | all |
| bill_share | Bills as a share of marketable Treasury debt, change over 12 months, points (falling: more long-dated supply) | lower | A | 2001-01 | US Treasury monthly statement of the public debt (fiscaldata, new fetch) | 1 month | all |
| netliq | Fed balance sheet minus the Treasury's cash account minus reverse repos, change over 3 months, $bn | lower | A | 2002-12 | FRED WALCL, WTREGEN, RRPONTSYD | none | all |
| putcall | Cboe equity put/call volume ratio, average of the last 21 trading days | lower | A | 2006-11 (expected) | Cboe put/call ratio files (new fetch) | none | all |
| aaii | AAII survey: bulls minus bears, average of the last 8 weeks, points | higher | A | 1987-07 | AAII sentiment file | none | all |
| gex | Estimated dealer gamma exposure in S&P 500 options, 21-day average (low or negative: dealers add to moves) | lower | C - vendor model: shown only | 2011-05 (expected) | SqueezeMetrics public DIX/GEX file (new fetch) | none | all |
| calendar | Trading days to the next monthly option expiry (third Friday); quarter-end and year-end windows (last 5 trading days of March, June, September, December) | not ranked | A - not ranked: shown as days and on/off windows | any date | calendar | none | none |
