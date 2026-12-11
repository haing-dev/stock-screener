# Market monitor protocol (MONITOR_PROTOCOL.md)

Part 1: the board and the time machine. Registered 2026-12-06, before any code of step 2 was written (plan v1.1,
docs/research/monitor/MONITOR_AND_STRATEGY_PLAN_v1.1_2026-12-06.md, sections 3.1, 3.4, 5 and 9). Monitor version
**monitor-1.0.1** (macro/CHANGES.md; 1.0.1 of 2026-12-07 = the corrections of the independent check
docs/research/weakness_check/checks/CHECK_STEP2_BOARD.md, registered before their code). Part 2 (situations, history test by episode, outcome tables, moves, live scoring)
is registered separately at step 3, before any outcome is computed (done 2026-12-07: Part 2 below, monitor-1.1.0).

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


---

# Part 2: situations, history test by episode, moves, monitor portfolio, live scoring

Registered 2026-12-07, BEFORE any outcome of any situation was computed (plan v1.1, sections 3.2, 3.3, 3.5, 3.7, 3.8
and 9; the user's answers of 2026-12-07 in 2.0). Monitor version **monitor-1.1.0** (macro/CHANGES.md), corrected by
**monitor-1.1.1** (section 2.22: the corrections of the independent check CHECK_STEP3_REGISTRATION, registered before
any outcome; where 2.22 and an earlier section differ, 2.22 wins). Part 1 is
unchanged; the board fixes M1-M5 of docs/research/weakness_check/checks/CHECK_STEP2_BOARD.md are the board version
monitor-1.0.1 (registered the same day by another session) and must be built and re-checked before the history test
runs (2.1). Part 2 reads the board version that passes that re-check.

What was seen when this was written: the plan, part 1, the situation draft (docs/research/monitor/SITUATIONS_DRAFT_2026-12-06.md
and situations_draft.json, itself written blind to results), TESTING_PROTOCOL 7.14, the forecast-ledger rules and code,
the weakness register, the WRDS job conventions and the board code. No return, hit rate, outcome, chart of what
followed a reading, or forecast score was computed or opened for this part. Metadata only were read from the forecast
ledger (239 ledger rows by John Galt, all from MT228, made 2025-08 to 2026-11; 161 of them in pools A or B by the
pool rule; no outcome column was opened). The author had seen the project notes (CLAUDE.md), which summarise earlier
Macro Compass, card-rule and book results: a recorded limit (2.19).

## 2.0 The user's answers (2026-12-07), as given

1. AI/tech example: "Add via WRDS". Register S17 "Borrowed-money boom in one sector": for each of the 49 Fama-French
   industries, legs = industry capital spending growth and industry debt growth high against the industry's own
   real-time past (Compustat quarterly/annual aggregates, point in time with report-date lags), industry leading the
   market and priced high, AND credit starting to tighten (board credit leg); target = that industry's return against
   the market (Ken French 49 industries, free) at 12 months; tested across all industries from the 1970s (episodes:
   industry-months). Specify the WRDS job (statistics only return: episode counts, hit rates, intervals; no company or
   industry-month rows leave WRDS) and the live source (SEC company facts for the largest companies of each industry
   from 2009, or a quarterly WRDS job), with the source switch stated. Cap becomes 17.
2. John Galt (pseudonymous X account counted as the second investor for S15 and S16): "decide quantitatively whether
   he is right". Register: score his dated forecasts (macro-vault MT228, 188 dated forecasts) with the existing
   forecast-ledger rules (SCORING_RULES v1: base rate 1990-2010, trend baseline, 90% block-bootstrap interval) fixed
   now; he counts as an independent investor only if >= 20 resolved rows and hit rate minus base rate has its 90%
   interval above zero; otherwise S15 and S16 are kept only if another independent investor supports them, else they
   are dropped before the history test. The Galt scoring must be run and recorded BEFORE any situation outcome is
   computed.
3. Strike or add: "decide quantitatively, based on return". Register a selection rule that is honest about selection:
   all admitted situations are tested; the decision about which situations get a live MOVE (and enter the monitor
   portfolio) is made ONLY on 1975-2010 (design half): a situation qualifies if (a) its main claim is not 'shown not to
   work' on 1975-2010 and (b) its pre-set move improves the baseline (60/40) portfolio's return per unit of risk on
   1975-2010, by paired whole-month (or block) bootstrap, one-sided, Holm across all tested situations at 5%, with >= 5
   episodes; 2011-2026 is then reported as the out-of-sample check of the SELECTED set and of the monitor portfolio
   built from it (no re-selection on 2011-2026). Situations with too few design-half episodes are 'too few cases':
   shown with their record, no move until the live record decides (state the live rule). Every situation stays on the
   page with its full record whatever the result.

Nothing was struck from the draft. Items 1-3 are implemented in 2.15, 2.14 and 2.12.

## 2.1 Order of work (each step recorded in docs/research/monitor/TRIAL_LOG.md before the next starts)

1. **Galt scoring** (2.14): refresh the forecast data cache, score, print the admission line, commit the result.
   Nothing of any situation is computed before this commit.
2. **Board fixes re-check**: the board version with M1-M5 fixed is checked by a separate agent (truncation test at
   eight dates passes; CHECK_STEP2_BOARD items closed). The history test reads that board version and records its
   version string and the hash of board_history.json it used.
2b. **Runner and its independent check** (2.22 M1): the runner that builds every input of steps 3-7 is written and
   checked by a separate agent (truncation test, splice table and line starts, one month worked by hand at k = 1, dry
   runs of mon_s17_v1 and mon_s17_port_v1 on the synthetic panel). No step from 3 on runs before this check passes.
3. **Trigger-only facts** (no outcome): for S01-S16 (S15, S16 only if admitted) and both versions, the months each can
   be on, its episodes and counted episodes per half, and which are "too few cases". Printed and committed first.
4. **History test S01-S16** (2.4-2.11): read-outs, placebo, intervals, both halves, outside checks, behaving-as-expected
   line; per-situation move test on 1975-2010 with its raw one-sided p (2.12). The Holm step for the move decision
   is NOT applied yet (S17 is still missing).
5. **S17 WRDS job** (2.15): same statistics for S17, run on WRDS Cloud, statistics only.
6. **Holm and selection** (2.12): the family of all tested situations (S01-S17) is completed, Holm is applied, the
   selected set is fixed and committed.
7. **Monitor portfolio** (2.13): built from the selected set; 1975-2010 (in-sample, labelled) and 2011-2026 (the
   out-of-sample check). If S17 is selected, the portfolio history runs inside WRDS (job mon_s17_port_v1).
8. Independent check of 3-7 by a separate agent, then the pages.

Exact commands for every step: 2.23 (runbook).

Before step 4, a separate agent lists every outcome of steps 4-7 and confirms each has a written consequence in 2.17
(TESTING_PROTOCOL 7.14 item 6a).

## 2.2 The situations (cap 17)

Legs and priced-in legs as in the draft json (board ids; "(m)" = mirror, 100 minus the score). Deciding version =
the version whose labels and move test count (2.9): for every situation the version WITH the priced-in leg (for S17,
price-to-book inside leg 3). Main claim = one target, one direction, one horizon; it decides
the label. Other targets are descriptive.

| # | Situation | Main legs | Priced-in leg | Main claim | Galt needed? |
|---|---|---|---|---|---|
| S01 | Credit squeeze | baa + baa_speed + quality; banks + lending | credit_priced | S&P 500 fall, 6 m | no (3 without him) |
| S02 | Tightening into a slowdown | fed_gate; housing + indpro | (m)fed_priced_1y + (m)fed_priced_2y | S&P 500 fall, 12 m | no |
| S03 | Rate shock | y10_speed + y10_12m; realyield + y10_ngdp | erp | S&P 500 fall, 6 m | no (4) |
| S04 | Fuel shock | oil_12m + oil_6m; oil_real | vix | consumer discretionary fall, 6 m | no (3) |
| S05 | Inflation flare-up: bonds stop hedging | core_cpi + cpi_speed + expect | infl_priced | long Treasuries fall, 12 m | no |
| S06 | Recession onset | sahm + claims + payrolls; curve | credit_priced + vix | S&P 500 fall, 6 m | no (4) |
| S07 | Liquidity drain | m2 | erp | S&P 500 fall, 12 m | no |
| S08 | Froth narrowing | cape; leadership; breadth + breakdowns | skew + vix | S&P 500 fall, 12 m | no (3) |
| S09 | Dollar squeeze | dollar_12m + dollar_break; y10_12m | (m)em_fx | S&P 500 fall, 12 m | no (2) |
| S10 | Fragile calm | (m)vol + vix | skew | S&P 500 fall, 12 m | no |
| S11 | Crowded long | aaii | erp | S&P 500 fall, 3 m | no |
| S12 | Washout (opportunity) | drawdown + vol + breakdowns; (m)aaii + (m)vix | (m)erp | S&P 500 rise, 12 m | no |
| S13 | Fed turns to easing in a weak economy (opportunity) | fed_priced_1y + fed_priced_2y; sahm + claims | y10_12m | long Treasuries rise, 12 m | no |
| S14 | Tight commodity supply (opportunity) | oil_curve; oil_12m + (m)copper_12m | (m)energy_rel | oil rise, 12 m | no |
| S15 | Gold tailwind (opportunity) | (m)realyield; (m)dollar_12m | infl_priced | gold rise, 12 m | YES (1 without him: Bessent) |
| S16 | Leading industries roll over | cyc_def + homebuilders + banks; staples_disc | erp | S&P 500 fall, 12 m | YES (1 without him: Druckenmiller) |
| S17 | Borrowed-money boom in one sector (new, 2.15) | per industry: capex growth; debt growth; rel12 + price-to-book; credit leg = S01 leg 1 | price-to-book inside leg 3 | that industry against the market fall, 12 m | no (2: Rzepczynski, Karsan) |

Counts in brackets = firms whose quoted words state the mechanism, without Galt (from the draft, frozen now). Other
targets (descriptive): as listed in the draft json for S01-S16; S13's "S&P 500 (rise later) / fall" is shown both
ways; S17: none. The near misses of the draft stay near misses except the borrowed-money boom (now S17).

## 2.3 Draft points settled (draft section 1.3) and other conventions

1. **Mirror scores are allowed**: a mirrored indicator enters a leg as 100 minus its registered score (same month).
2. **Leg score** = the average of the leg's indicators that have a score that month, provided at least half of them
   are scored (count >= n / 2: 1 of 1, 1 of 2, 2 of 3, 3 of 5); otherwise the leg is unscored and the situation is
   grey that month. A priced-in leg follows the same rule.
3. **Grey**: a situation is grey in a month when any of its legs (in the version read) is unscored. Grey ends an
   episode at that month-end like a switch-off; the next switch-on needs every leg at 65 or more.
4. **The two approximations stay as written**: S06 reads "curve low against its past" (not "steepening after an
   inversion"); S12 ends when any leg falls below 55 (not "then the first improvement").
5. **Horizons** are the draft's: main claims as in 2.2; every other cell is computed at 3, 6 and 12 months.
6. **On-from dates** in the draft were estimates from the store of 2026-11-01. The binding dates are the ones the
   history test computes from the re-checked board (step 3 of 2.1), printed before any outcome.
7. **Licensed versions** (rate_path_fut for S02, fwd_erp for S03): not run at monitor-1.1.0 (only fifths 1-5 leave
   the PC; the 65/55 rule needs scores). They can be added later only as reported versions, by a new registered entry.
8. **Class C readings** never enter a leg (part 1, 1.2).

## 2.4 States and episodes

- Month-end grid, the board's real-time scores as stored for each month-end (board_history.json of the re-checked
  board version; scores before 1975-01 come from the same board computation on the full grid).
- State machine per situation and version, from its first scorable month: OFF; switches ON at a month-end when every
  leg is 65 or more; stays ON until a month-end when any leg is below 55 or unscored (OFF or grey). If the situation
  is already ON at its first scorable month, that episode is left-censored and never counted.
- **Episode** = switch-on month-end to switch-off month-end. **Counted episode**: an episode whose switch-on is more
  than h months after the switch-on of the previous counted episode of the same situation (h = the main claim's
  horizon); otherwise it is a re-trigger (shown, not counted). Episodes are dated by their switch-on month.
- **Halves**: design 1975-01..2010-12; second 2011-01..the last complete month at the run. An episode belongs to the
  half of its switch-on month. A design-half episode whose horizon window ends after 2010-12 is left out of every
  design-half count and statistic (listed as "window crosses 2010"); no design-half number reads a 2011+ return.
- An episode whose window is not yet complete at the run is "open" and left out of the statistics until it is.
- "Too few cases" = fewer than 5 counted episodes with complete windows in that half (deciding version). Counts are
  trigger-only facts and are printed before any outcome (2.1 step 3).

## 2.5 Targets (fixed list) and their return series

Total return in US dollars, month-end to month-end, ETF where it trades (adjusted close), the stand-in before. A
target's first month is the first month of its series; months without a value are missing (never filled).

| Target | Series |
|---|---|
| S&P 500 | SPY from 1993-02; Kenneth French market (Mkt-RF + RF) before (same splice as the board's market) |
| tech | XLK from 1999-01; average of French Chips, Hardw, Softw before |
| small caps | IWM from 2000-06; average of the three Small portfolios of French's 6 size/book-to-market portfolios before |
| banks | KBE from 2005-12; French Banks before |
| consumer discretionary | XLY from 1999-01; average of French Rtail, Autos, Clths, Meals before (the board's proxy) |
| energy | XLE from 1999-01; French Oil before |
| long Treasuries | TLT from 2002-08; before: a 20-year par bond priced from the 20-year constant-maturity yield (FRED GS20; GS30 where GS20 is missing), monthly return = coupon accrual plus price change at the new yield |
| high-yield bonds | HYG from 2007-05; VWEHX (Vanguard High-Yield Corporate, Yahoo adjusted close) before where Yahoo has it |
| gold | GLD from 2004-12; month-end gold price (Macro Compass gold history file, price only) before |
| oil | WTI spot month-end (FRED DCOILWTICO from 1986), WTISPLC monthly average before (price only, no roll) |
| the dollar | the board's dollar level (DXY; Fed trade-weighted before), price only |
| non-US developed stocks | EFA from 2001-09; French Developed ex US market (Mkt-RF + RF) from 1990-07; before: equal-weighted average of the French international country returns available that month |
| emerging-market stocks | EEM from 2003-05; French Emerging markets market (Mkt-RF + RF) from 1989-07; none before |
| broad commodities (S14 descriptive only) | DBC from 2006-03; AQR commodity index (excess return) plus French RF before |
| S17: industry against the market | French 49 industries, value-weighted, against the French market (2.15) |

The first full month after an ETF's first trading day is its first month.

## 2.6 Hit lines (fixed per target from its own real-time past)

- For a start month m and horizon h: window statistic W(m) = the lowest (fall claims) or highest (rise claims)
  cumulative total return of the target from month-end m to month-ends m+1, ..., m+h.
- Line at m = the 25th percentile (fall) or 75th percentile (rise) of W over all earlier start months whose windows
  were complete by month-end m (start month + h <= m), at least 120 such windows; otherwise no line (cell not scored).
- **Hit** = W(m) at or beyond the line at m. **Lead time** of a hit = months from m to the first month-end at which the
  cumulative return crosses the line.
- The same rule serves every target, horizon and both halves; nothing in it is tuned to a situation. By construction
  about a quarter of all start months are hits; the usual rate (2.7) measures it exactly.

## 2.7 Read-outs per situation, version and half

- Main claim: counted episodes, hits, false alarms (= counted episodes without a hit), hit rate, lead time (median and
  range), re-triggers, episodes left out because their window crosses 2010.
- **Usual rate** = share of eligible month-ends followed by a hit; eligible = in the half, the version scorable (not
  grey), the line exists, the window complete inside the half.
- **Yardstick 2**: the same read-outs for the plain rule "the target is below its 10-month average" (fall claims) or
  "above its 10-month average" (rise claims): ON at a month-end close below (above) the average of the last 10
  month-end total-return levels, OFF when back above (below), counted with the same re-trigger rule. Shown, not
  tested.
- Other cells (descriptive): each other target and the main target at 3, 6 and 12 months: counted episodes, hit rate,
  usual rate.
- **Misses** (per fall target and half, descriptive): fall episodes of the target = from a month-end peak of its
  total-return level to the lowest month-end before the level regains that peak, kept when the fall is at least the
  target's own annualised volatility at the peak (standard deviation of the previous 120 monthly returns times
  sqrt(12)). For each: the situations (deciding versions) that list the target as falling (main or other) and switched
  on within the 12 months before the peak ("early"), between peak and trough ("late"), or none ("miss").

## 2.8 Better than chance, and the labels

- Statistic D = hit rate of the counted episodes minus the usual rate (main claim, deciding version, one half).
- **Date-shift placebo**: the version's month-by-month ON/OFF path over its scorable months inside the half (N
  months, taken in order) is shifted circularly by every offset from h + 12 to N - h - 12 months; switch-ons,
  counted episodes and D are recomputed at each offset on the same months with the same lines and usual rate. p = (1 + number of offsets
  with D at or above the actual D) / (1 + number of offsets).
- **Episode resampling**: 10,000 bootstrap draws of the counted episodes (with replacement; seed 20261207); 90%
  percentile interval of D (usual rate held fixed). (Placebo offsets without a counted episode: 2.22 S3.)
- **Holm** at 5% across the situations with at least 5 counted episodes in that half (deciding versions), on the
  placebo p. S17 joins the family when its WRDS statistics return (2.1 step 6); labels are final only then.
- **Labels** (one per situation and half, deciding version; the three-way reading of TESTING_PROTOCOL 7.14 item 3
  adapted to a hit-rate claim):
  - "too few cases": fewer than 5 counted episodes;
  - "shown": Holm-adjusted placebo p below 0.05 AND the 90% interval of D above 0;
  - "shown not to work": the upper end of the 90% interval of D below +0.10 (10 points over the usual rate: the
    smallest gain treated as worth a warning); **amended by 2.22 M4**: the upper end is the exact one-sided 95%
    Clopper-Pearson bound of the hit rate, not the bootstrap;
  - otherwise "undecided".
- Both halves are shown side by side with the same rules; neither is a clean test (the indicators and situations
  were chosen in 2026). The design half decides moves (2.12); the second half is the out-of-sample check.
- Known power limit: with N scorable months the smallest attainable placebo p is about 1 / (N - 2h - 22); a situation
  scorable only from 2000 cannot be "shown" on the design half if Holm asks for less than that. Printed per situation.

## 2.9 Priced-in versions

- Two versions per situation run side by side: with the priced-in leg (as an extra leg under the same 65/55 rule) and
  without it. Deciding version: with the leg where its data start by 1990 (plan 3.2); every priced-in leg of S01-S16
  starts by 1990, so every deciding version is the "with" version.
- Data start is not score start: a priced-in leg whose indicators are scored only later (vix and skew from about 1999,
  infl_priced breakeven segment from 2012 unless the stand-in segment is in the store) makes the deciding version grey
  until then. This is applied as written (no switch to the "without" version); the "without" version's longer record
  is shown beside it, never deciding.
- Both versions are in the trial log; the "without" version gets labels too, marked "not deciding".

## 2.10 Outside checks (other countries, descriptive)

- Run where every main leg can be read with at least half of its indicators from market prices (a yield minus that
  country's not-seasonally-adjusted consumer prices counts as a market price): S03 (y10_speed, y10_12m; realyield) and
  S10 ((m)vol), "without" versions (no foreign priced-in readings). Countries: United Kingdom, Germany, Japan, Canada,
  Australia.
- Data: 10-year government yields (FRED IRLTLT01{GB,DE,JP,CA,AU}M156N, monthly averages, 1-month delay); consumer
  prices (FRED CPALTT01{GB,DE,JP,CA,AU}M661N or the OECD equivalent, not seasonally adjusted, 1-month delay;
  Australia quarterly with the 3-month rule of part 1); country stock market total return in US dollars (Kenneth
  French international country returns, from 1975). Same definitions, same 120-reading minimum, same 65/55 rule,
  same line rule; target = that country's stock market falling at the situation's main-claim horizon.
- Printed per country and pooled (episodes of all five; bootstrap over calendar-year clusters of switch-on months):
  counted episodes, hit rate, usual rate, D with interval, placebo p. Descriptive: never changes a label or a move.
- S17's own cross-section of 49 industries is its outside check (2.15).

## 2.11 Behaving as expected (plan 3.8), replayed as a reported line

- For each counted episode (deciding version), the first item of the situation's "behaving as expected" list in the
  draft json is read at month-ends 1 and 2 after switch-on: the cumulative move of that series (relative to the
  S&P 500 or to T-bills where the item says so) against its standard deviation, sd = monthly sd of the same series
  over the 36 months before switch-on times sqrt(k). "Going the wrong way" = beyond one sd against the expected
  direction at month 1 or month 2.
- Reported per situation and pooled: share of "wrong way" episodes that ended without a main-claim hit, against the
  same share among the other episodes, with the episode-bootstrap 90% interval of the difference. S05's correlation
  item cannot be read from two monthly points: its second item is skipped and its first is used.
- It never switches a move off; that would need a new registered version (rule-change procedure, 2.18).

## 2.12 Which situations get a live move (the user's answer 3)

1. **Every admitted situation is tested** (S01-S14, S17; S15 and S16 if admitted by 2.14) and stays on the page with
   its full record (both halves, every cell, its label) whatever the result.
2. **Move test on 1975-2010 only.** Test portfolio = the baseline (60% US stocks, 40% 7-10 year Treasuries, rebalanced
   monthly) plus the situation's pre-set move while its deciding version is ON, with the timing, costs and fallbacks of
   2.13 ("alone" column). Return per unit of risk = annualised Sharpe ratio of monthly net returns in excess of
   T-bills (French RF), 1975-01..2010-12. dSR = Sharpe (baseline plus move) minus Sharpe (baseline), same months.
   One-sided p for H0 dSR <= 0 from a paired stationary block bootstrap of whole months (both portfolios' months move
   together; mean block 12 months, 10,000 resamples, seed 20261207, centred: p = (1 + number of resamples with dSR* - dSR
   at or above dSR) / 10,001); the same algorithm as gm/stats.py paired_sr_test with block 12, re-implemented in the
   monitor code (the monitor imports nothing from gm/).
3. **Family and Holm**: all admitted situations with at least 5 counted design-half episodes (deciding version),
   S17 included; Holm at 5% on the move-test p.
4. **A situation qualifies for a live move** if all three hold: (a) its main-claim label on 1975-2010 is not "shown
   not to work"; (b) its Holm-adjusted move-test p is below 0.05; (c) at least 5 counted design-half episodes.
   The selected set is fixed and committed at step 6 of 2.1, before any 2011+ statistic of the monitor portfolio is
   printed. 2011-2026 never re-selects.
5. **S12 (washout) is tested in context**: its move only puts back stock weight that risk moves took out (it reads
   "up to the baseline stock weight"), so alone on the baseline it does nothing. Its test portfolio = baseline plus the
   moves of all admitted risk situations (combined rules of 2.13) with S12, against the same without S12. Printed
   beside it, not deciding: S12 alone as "20% from 7-10 year Treasuries into US stocks".
6. **Out-of-sample check (reported, never re-selects)**: for every selected situation, its 2011-2026 main-claim label
   (Holm across the selected set) and its move's dSR with the 90% interval; for the monitor portfolio built from the
   selected set (2.13), dSR against the baseline on 2011-2026 with the 90% interval (same bootstrap) and the reading
   "shown" (lower end above 0), "shown not to work" (upper end below 0.05, the protocol's smallest dSR of interest),
   else "undecided". The non-selected situations' 2011-2026 records are shown too, marked "no move".
7. **Too few cases** (fewer than 5 counted design-half episodes): shown with their record, no move. **Live rule**: at
   the first monthly run of each January, every situation without a move that is not "shown not to work" on
   1975-2010 and has at least 5 counted LIVE episodes with complete windows (switch-on after the monitor-record launch)
   is reviewed: it gets its move if (a) its main-claim label on live episodes alone is not "shown not to work" and (b)
   its move's live dSR against the baseline (live months only, same bootstrap) passes Holm at 5% across the situations
   reviewed that January. Situations that failed on 1975-2010 but are not "shown not to work" follow the same live
   rule. A situation "shown not to work" on 1975-2010 never gets a move without the rule-change procedure (2.18).
8. Losing a move: a selected situation keeps its move; if its live record later reads "shown not to work" (at least 5
   counted live episodes), the page flags it and a change needs the rule-change procedure.

## 2.13 The monitor portfolio (plan 3.5)

- **Baseline** (choice 1): 60% US stocks, 40% 7-10 year Treasuries, rebalanced monthly to these weights.
- **Menu and series** (index or stand-in before the fund; months before a fund's first full month are "not
  investable"): US stocks (SPY / French market), small caps (IWM / French small), the 11 sector funds (XLK, XLF, XLE,
  XLV, XLY, XLP, XLI, XLB, XLU from 1999-01, XLRE 2015-11, XLC 2018-07; before: averages of French industries: XLK
  Chips+Hardw+Softw; XLF Banks+Insur+Fin+RlEst; XLE Oil+Coal; XLV Hlth+MedEq+Drugs; XLY Rtail+Autos+Clths+Meals;
  XLP Food+Soda+Beer+Smoke+Hshld; XLI Aero+Mach+ElcEq+Trans; XLB Chems+Steel+Paper+Boxes+Mines; XLU Util; XLRE RlEst;
  XLC Telcm), non-US developed and emerging markets (2.5), Treasuries 1-3 year (SHY from 2002-08; 2-year par bond from
  GS2, GS1 before 1976-06), 7-10 year (IEF from 2002-08; 10-year par bond from GS10), 20 year+ (TLT; 2.5), T-bills
  (French RF; TB3MS / 12 where French has not published), gold (2.5), broad commodities (2.5).
- **Moves** (each 20% of the portfolio; the "combined" text is the draft's; "alone" = what it does on the baseline):

| # | Combined (draft) | Alone on the 60/40 baseline |
|---|---|---|
| S01 | out of small caps and the tech fund, rest from US stocks -> T-bills | US stocks -> T-bills |
| S02 | US stocks -> 7-10 yr Treasuries | same |
| S03 | 10% from 20 yr+ Treasuries, 10% from US stocks -> T-bills | 10% 7-10 yr -> T-bills, 10% US stocks -> T-bills |
| S04 | consumer discretionary and industrials funds, rest from US stocks -> energy fund | US stocks -> energy fund |
| S05 | out of 7-10 yr and 20 yr+: 10% -> T-bills, 10% -> broad commodities | from 7-10 yr: 10% -> T-bills, 10% -> commodities |
| S06 | small caps and US stocks -> 7-10 yr | US stocks -> 7-10 yr |
| S07 | US stocks (tech fund first) -> T-bills | US stocks -> T-bills |
| S08 | tech fund, rest from US stocks -> T-bills | US stocks -> T-bills |
| S09 | emerging, non-US developed, broad commodities (in that order) -> T-bills | US stocks -> T-bills |
| S10 | US stocks -> T-bills | same |
| S11 | US stocks -> T-bills | same |
| S12 | T-bills (then 1-3 yr Treasuries) -> US stocks, up to the baseline stock weight | tested in context (2.12 item 5) |
| S13 | T-bills (then US stocks) -> 20 yr+ | US stocks -> 20 yr+ |
| S14 | US stocks -> energy fund 10% + broad commodities 10% | same |
| S15 | T-bills (then 7-10 yr) -> gold | 7-10 yr -> gold |
| S16 | consumer discretionary, financials, industrials funds -> consumer staples, health care, utilities funds (equal thirds) | US stocks -> the three defensive funds |
| S17 | the ON industries' share of the US stock holding moved pro rata into the rest of US stocks ("US stocks without those industries"; French industry weights), at most 20% of the portfolio | same |

- **Fallback rule** (both columns): a named source that holds less than needed gives what it holds; the rest comes
  from the same kind of baseline holding (stock funds -> US stocks; Treasury funds -> 7-10 yr Treasuries); T-bills and
  1-3 yr Treasuries have no fallback except where the move names one. A move that cannot be filled is partly filled
  and the month is logged.
- **Combined portfolio**: each month start from the baseline weights and apply the ON moves of the selected
  situations in id order (S01 ... S17). With n moves ON, each move's size is 20% x min(1, 3 / n), so all moves together
  move at most 60%. S12 never lifts the stock weight above the baseline's 60%.
- **Timing (decisive, one trading day late; S17 included, 2.22 M2; the "old holding" = the weights drifted to the close
  of month t, 2.22 S12)**: a state read at month-end t changes the weights from the close of the
  first trading day after t. Monthly approximation: in month t+1 the changed part earns the new holding's month return
  minus its first-day return plus the old holding's first-day return, from daily series where both have a daily value
  (Yahoo daily ETFs; French daily market and industries; daily Treasury yields DGS2, DGS10, DGS30 priced as par bonds;
  T-bills RF / 21). Where a leg has no daily value that day, its first-day return is 0 (month-end execution) and the
  month is counted in a printed tally. Printed beside, never deciding: month-end execution (k = 0) and a one-month
  delay.
- **Costs by era** (per 100% of the portfolio traded one way, stock and bond funds; gold and commodities twice):
  1975-1989 0.30%, 1990-2002 0.15%, 2003 on 0.05%. A convention, not sourced; every dSR is also printed at twice the
  costs (reported). Monthly rebalancing of the baseline is charged the same way in both portfolios.
- **Investable-years marking**: a month is "investable" when every holding with a non-zero weight has its fund in
  that month; the share of investable months is printed beside every portfolio figure, and the page marks the rest
  "index or stand-in, not investable".
- **Printed** for baseline and monitor portfolio, each half: annual return, volatility, Sharpe, worst fall, worst
  month, share of months with any move on, investable share; dSR with its 90% interval. Macro Compass 5.0.2's tuned
  rule is printed beside as a frozen line, labelled "tuned on the whole history: not a test".
- 1975-2010 figures of the monitor portfolio are labelled "in-sample: these years chose the moves".

## 2.14 John Galt: admitted as an independent investor only by his record (the user's answer 2)

- **Rows**: forecast-ledger rows (macro-vault pipeline/forecasts/ledger.csv) with who = "John Galt" (source MT228),
  scored by tools/fcast/score.py under SCORING_RULES v1 unchanged (pools, horizons, bands, levels, duplicates, base
  rate 1990-2010, trend baseline, freezing of resolved rows).
- **Run**: refresh the macro research cache (all series the scorer uses fetched within 7 days of the run), run
  `python3 tools/fcast/score.py <vault>` (freezing on), then `python3 tools/fcast/galt_admit.py <vault>`. The script
  prints counts and statistics only (no row), the cache stamps and the decision line; the report is committed as
  docs/research/monitor/GALT_ADMISSION_<date>.md and logged before step 2 of 2.1.
- **Pinned inputs and the stricter rule: 2.22 M3 and M5** (they add to the items below).
- **Decisive set**: pools A and B (kind = forecast, coder resolvable yes or partly), resolved, not duplicates, with a
  base rate. **Counted** if all hold: (1) at least 20 such rows; (2) from at least 6 distinct start months (the
  ledger's cell minimum, SCORING_RULES 5); (3) mean (hit - base rate) has its 90% interval above 0 (circular block
  bootstrap over start months, blocks of 12, 2,000 draws, seed 20261112, SCORING_RULES 5). An interval that cannot be
  formed (start months spanning 12 months or fewer) = not counted.
- **Reported beside, not deciding**: hit rate with interval; mean (hit - trend hit) with interval; pools C, D, E
  separately; open rows by expected resolution quarter; the MT228 share of the blind 20% recode and its agreement.
- **Consequences**: counted -> S15 and S16 are admitted (Galt is their second independent investor). Not counted ->
  S15 and S16 are dropped before the history test: no outcome of theirs is computed, they are listed with the near
  misses ("second investor not established"), and their supporter counts without Galt stay as frozen in 2.2 (1 each;
  no new search of the library for them before this decision). They can be admitted later only by (i) a later Galt
  re-score that reaches "counted" (re-run after a forecast-cache refresh, at most once a quarter), or (ii) a second
  independent investor stating the mechanism in quoted words in transcripts added to the library after 2026-12-07;
  either is logged with its date. A late-admitted situation is tested by these same rules in a family of its own
  (Holm within the late family) and its move decision still reads only 1975-2010.
- The other situations Galt supports (S01, S03, S04, S06, S08, S09, S17) keep at least two investors without him; his
  result does not change their admission.
- Known limits: his rows were coded by a model that knew history to mid-2026 (weakness R29); most rows were made in
  2026-06..11 with default 12-month horizons, so many will still be open at the run; a single X account's posts
  selected by one extraction.

## 2.15 S17 Borrowed-money boom in one sector (the user's answer 1)

**Mechanism** (near-miss entry of the draft: Galt, Rzepczynski, Karsan, Dunne relaying Marks; against: Eisman,
Jensen): an industry that borrows to build fast, is priced for success and leads the market is exposed when credit
starts to tighten; it then lags the market.

**Units**: each of the 49 Kenneth French industries (SIC definitions of Siccodes49), all 49 deciding. Reported beside:
the same without Banks, Insur, RlEst, Fin and Other (balance sheets are the business).

**Legs** (each scored per industry against that industry's own real-time past with the part 1 rank rule: expanding
percentile, ties half, at least 120 monthly readings; ON when every leg is 65 or more, OFF when any leg is below 55):

1. **Capital spending growth** (higher = pressure): sum of capital expenditure (Compustat annual CAPX) of the
   industry's firms in their latest fiscal year available at the month-end against the sum of the same firms' prior
   fiscal year, %; firms with both years only; at least 5 such firms, else unscored.
2. **Debt growth** (higher = pressure): the same with total debt (DLTT + DLC).
3. **Leading and priced high**: average of (a) industry 12-month total return minus the market's (French VW, French
   market; higher = pressure) and (b) industry price-to-book = 1 / (Sum of BE / Sum of ME) from French's 49-industry
   file (annual, value for year t used from July of year t, Fama-French timing; score window "two"). Half rule of
   2.3. Version "without" = (a) only (not deciding).
4. **Credit starting to tighten**: S01 leg 1 of the board (baa, baa_speed, quality; half rule), the same for every
   industry.

**Point in time**: an annual Compustat value is used from 6 months after its fiscal year end (Fama-French lag, covers
the 10-K deadline); industry membership from Compustat historical SIC (SICH) where present, else CRSP SICCD at the
fiscal year end (CRSP names history), else the Compustat header SIC (marked); US common stocks (CRSP share codes 10,
11; exchange codes 1-3) linked through the CCM link table (LC, LU; primary P, C). Compustat is not a point-in-time
snapshot (restated values can sit in it): recorded limit. Reported version, not deciding: quarterly Compustat (CAPXY
year-to-date differenced, DLTTQ + DLCQ; last four quarters; available from the report date RDQ + 1 day) from 1985.

**Target**: the industry's total return against the market, 12 months, fall: W = lowest value of (cumulative industry
return / cumulative market return - 1) over month-ends m+1..m+12; line = 25th percentile of the industry's own completed
past W (at least 120 windows); hit = W at or below the line.

**Tests**: as 2.4-2.8 with these changes: counted episodes per industry (re-trigger rule per industry); usual rate over
eligible industry-months; placebo = one common circular shift of all industries' state paths (keeps the clustering in
time that the shared credit leg creates); episode resampling by calendar-year clusters of switch-on months (10,000
draws, seed 20261207); halves 1975-2010 and 2011 to the last month of Compustat/CRSP on WRDS. Move test (2.12, "alone"
column of 2.13) computed inside WRDS with public inputs shipped in (US stocks, 7-10 yr Treasuries, T-bills, French
industry weights).

**WRDS jobs** (runner tools/wrdsq; module tools/wrdsq/lib/mon_s17.py; public inputs in tools/wrdsq/lib/mon_s17_inputs.py
built by tools/wrdsq/build_mon_s17_inputs.py from the free files: French 49 industries, industry weights and BE/ME, the
board's S01 leg-1 score, baseline asset returns):
- `mon_s17_pull_v1`: pulls Compustat annual (and quarterly for the reported version) items, CRSP names and
  share/exchange codes, CCM links, CRSP month-end market values (for the bridge size ranks), into ~/wrdsq/data
  (prefix mon_s17_); reports row counts and date ranges only.
- `mon_s17_v1`: builds the industry legs on WRDS and prints statistics only: per half and version, counted
  episodes, hits, hit rate, usual rate, D with 90% interval, placebo p, lead-time median and range, episodes by decade
  and by industry (counts only, no dates), the move test (dSR, p, 90% interval), the misses count, the bridge check
  below, and the trigger-only facts first. No company, industry-month or date-level row leaves WRDS.
- `mon_s17_port_v1` (only if S17 is selected at step 6 of 2.1): the combined monitor portfolio history (2.13) computed
  inside WRDS with the other selected situations' public states shipped in; statistics only.
- S17 is a monitor research line, not an equity pod: job names do not start with eq_, read US data 1959-2025 only
  (Compustat fiscal years from 1959 and CRSP months from 1960, so that growth exists from 1960 and 120 readings by
  about 1975; 2.22 S10) and no equity data set; the equity seal (non-US and 2026 months) is not touched.
- 2.22 changes for S17: one-day-late move test (M2), "shown not to work" (M4), US-incorporated filter (S1), bridge
  (S4), backfill line (S6), quarterly gaps (S9), industry weight row (S11).

**Live source and the switch**: legs 1-2 cannot be shown live from WRDS (industry-month rows may not leave WRDS).
Live S17 reads SEC company facts (free, public): for each industry the 10 largest SEC filers by dei:EntityPublicFloat
of their latest 10-K, industry from the SEC submissions SIC (current, not historical: recorded limit) mapped to the 49;
capital spending = PaymentsToAcquirePropertyPlantAndEquipment, debt = LongTermDebt (else LongTermDebtNoncurrent) plus
LongTermDebtCurrent where filed, annual values as first filed, usable from the filing date (part 1, 1.3 item 6); same
firms in both years, at least 5. The SEC series is its own series, ranked only against its own past (first readings
from FY2009 filings; scorable after 120 monthly readings); it is never spliced with the WRDS series. Legs 3-4 are
public and identical in history and live. **Switch**: history (both halves) = WRDS legs 1-2; live (from the
monitor-record launch) = SEC legs 1-2. **Bridge check** (inside mon_s17_v1, statistics only): the Compustat legs
recomputed on the 10 largest firms per industry by CRSP market value, 2010-2025, against the full-universe legs:
share of industry-months in the same leg state (65 or more / below 55 / between) and the median rank correlation. If
the share is below 70%, live S17 is shown with the flag "live source not validated". A quarterly WRDS re-run may
print only these agreement statistics, never live states.

**On the page**: S17's record as statistics only (no history of which industry was ON when); live states from SEC.

## 2.16 Live scoring (plan 3.7)

- Ledger branch monitor-record, appended every Saturday before the week starts: board scores, situation states (both
  versions), moves, monitor-portfolio weights, and the stated odds.
- Odds per situation, target and horizon at switch-on = (H + 5u) / (E + 5): H hits among E resolved counted episodes
  known before that date (history plus live), u = the as-of usual rate. Weekly odds are shown; only the odds stated in
  the week of a counted switch-on are scored.
- Scored as they come due: hits and false alarms per situation (live episodes only, same rules); Brier score of the
  scored odds against the usual rate's Brier; checkpoints every 200 resolved odds (TESTING_PROTOCOL 7.10 item 6);
  monitor portfolio against the baseline (monthly, own ledger).
- Weekly behaving-as-expected state (plan 3.8) for every situation that is ON, from daily data since switch-on; shown,
  never acts (2.11).

## 2.17 Every outcome and its written consequence

| Step | Outcome | Consequence |
|---|---|---|
| Galt | counted | S15, S16 admitted and tested |
| Galt | not counted (any reason, incl. too few rows or no interval) | S15, S16 dropped before the history test; near-miss list; later admission only by 2.14 routes |
| Board re-check | fails | history test waits; nothing computed |
| Trigger facts | a situation has < 5 counted design episodes | "too few cases"; outside the move family; no move; live rule 2.12 item 7 |
| Trigger facts | a situation is never scorable in a half | that half shows "not scorable"; same as too few cases |
| Labels | shown / undecided | eligible for a move if the move test passes |
| Labels | shown not to work (design half) | no move; never a move without the rule-change procedure; stays on the page |
| Move test | Holm-adjusted p < 0.05 and label not "shown not to work" and >= 5 episodes | selected: live move, enters the monitor portfolio |
| Move test | otherwise | no move; record shown; live rule 2.12 item 7 unless "shown not to work" |
| Selection | no situation selected | the monitor portfolio = the baseline; the page says no move passed; live rule continues |
| S17 job | fails to run or WRDS unavailable | S17 enters the family with p = 1 (Holm counts it) only after 60 days without a result; until then step 6 waits |
| OOS check | monitor portfolio "shown" / "undecided" | reported; moves stay |
| OOS check | monitor portfolio "shown not to work" on 2011-2026 | reported first on the page; moves stay (no re-selection); any change only by the rule-change procedure with the user's yes |
| OOS check | a selected situation "shown not to work" on 2011-2026 | flagged on the page; move stays unless changed by the rule-change procedure |
| Outside checks | any result | reported only |
| Behaving line | any result | reported only |
| Bridge check | agreement < 70% (the live-mimicking line, 2.22 S4) | live S17 flagged "live source not validated"; still shown; its move does not act (G7) |
| Runner check (2.1 step 2b) | fails | steps from 3 wait; nothing computed |
| Galt (G1) | run impossible as registered (cache refresh fails, ledger or script hash differs, row counts differ, script error) | no decision; steps from 3 wait for a valid run for at most 30 days (the pinned ledger is in git at a09a036 and can be restored); after 30 days without one, S15 and S16 are treated as not counted (dropped; the 2.14 routes stay) |
| Trigger facts (G2) | >= 5 counted episodes but < 5 with a complete window AND a line | cannot occur: one definition everywhere (2.22 S2); a situation below 5 by it is "too few cases" |
| Labels (G3) | placebo not computable (no offset, or no offset with a counted episode) with >= 5 episodes | p = 1 in Holm (counted in the family); cannot be "shown"; "shown not to work" still possible (M4); printed "placebo not computable" |
| S12 (G4) | selected while no risk move is selected | stays selected; inert in the monitor portfolio (the page says so) while no risk move is active |
| S17 job (G5) | result arrives after the selection was committed with S17 at p = 1 | selection unchanged; S17's statistics reported ("arrived after selection"); S17 then follows the late-family route of 2.14 (own family, move decided on 1975-2010) and G9 |
| S17 (G6) | selected and mon_s17_port_v1 fails or cannot run | portfolio history printed without S17, labelled "S17 move not included (port job failed)"; the job is retried; the live portfolio includes S17's move (the selection stands; G7 applies) |
| Bridge (G7) | live-mimicking bridge line (2.22 S4) below 70% | live S17 state shown with the flag; its move does NOT act in the live monitor portfolio until a quarterly bridge re-run reaches 70% |
| Selection (G8) | zero situations selected | monitor portfolio = baseline; the out-of-sample reading is "not applicable (no move selected)", never "shown not to work" (code fixed) |
| Late admission (G9) | a late-admitted situation (S15/S16 by the 2.14 routes, or S17 by G5) passes its own family | its move joins the live monitor portfolio from the first month after its admission is committed, never back-dated; the committed 1975-2010 and 2011-2026 portfolio lines stay frozen; a second line "with late additions" is printed beside, labelled |
| Holm (G10) | adjusted p exactly 0.05, or tied p-values | not selected / not "shown" (strictly below 0.05); tied p-values get the same adjusted value, so their order does not matter |
| OOS check | a selected situation "too few cases" or not scorable on 2011-2026 | reported as such; move stays |
| Live rule | January review; a selected situation later "shown not to work" live | 2.12 items 7-8 ("shown not to work" by 2.22 M4) |

## 2.18 Trial log and rule changes

- docs/research/monitor/TRIAL_LOG.md lists every registered cell before it is computed: situation x version x target
  x horizon x half, the move tests, the outside checks, the Galt admission, the S17 jobs. Every run appends its date,
  code version, board version and the result file; nothing is deleted after a result.
- Rule changes follow TESTING_PROTOCOL 7.14 item 6 (written before the affected result, referee agent, old result
  printed beside the new, the user's yes when a decision or a pass mark changes). The monitor keeps its own count of
  rule changes made after a result: 0 at this entry.

## 2.19 Known limits

- Hindsight: the indicators, legs and situations were chosen in 2026 by people and models who know 1975-2026; the
  design half is not clean, and the second half is only cleaner for the moves (selection reads 1975-2010 only). The
  author of this part had read summaries of earlier tests in the project notes.
- Ten main claims are "S&P 500 falls": they are not independent; Holm treats them as separate claims.
- Few episodes: big moves are rare; intervals will be wide and many labels "undecided" or "too few cases".
- The move test compares Sharpe ratios of a baseline and a 20% overlay; small dSRs are hard to detect. Expected power
  (synthetic, from CHECK_STEP3_REGISTRATION; 2.22 S7): with 10 episodes of 6 months ON (14% of months), a stock mean 2
  points per month lower while ON passes Holm's first step (0.05/14) in 41% of samples and raw 0.05 in 94%; 1 point
  lower: 3% and 38%; with 6 episodes and 2 points: 4% and 75%; under no effect the raw rejection rate is 0.05-0.06.
  Labels: an effect that matters (hit rate 20-40 points above the usual quarter) is "shown" in only 10-40% of samples
  at Holm's first step and 35-77% at its last with 5-12 episodes; under no effect "shown" occurs in 0-7% before Holm.
  So most labels will read "undecided", the selected set will most likely be empty or one to two situations, and
  "zero selected" is a probable outcome, not a corner case.
- Deciding versions grey for most of the design half (2.22 S8, known before any outcome): S04 (vix), S08 (skew +
  vix), S10 (skew) and S11 (aaii, main leg) are scorable only from about 1997-2000 (data 1987-1990 plus 120 readings);
  with 6-12 month claims they will likely be "too few cases" on 1975-2010, i.e. no move from history, only by the live
  rule. Printed with the trigger facts.
- Compustat backfill (2.22 S6): firms added to Compustat with earlier years filled in (mainly before about 1980) are
  not point in time; the CRSP-at-fiscal-year-end filter limits but does not remove it. mon_s17_v1 prints the firm-year
  counts by decade and the share that are a firm's first or second Compustat year (reported only).
- Stand-in returns before the funds (index returns without fees; synthetic Treasury returns from yields; gold and oil
  price only; non-US developed stand-in before 1990 equal-weighted).
- Compustat restatements and French's recomputed BE/ME are not strictly point in time (S17).
- Galt's rows were model-coded with knowledge of history to mid-2026.
- The board's own known limits (part 1, 1.9) carry into every situation, e.g. monthly-average yields of month m used at
  the end of m (the replay is slightly better informed than a live reader was).
- Sources that failed or stopped when the monitor store was first fetched (2026-12-07, written before 2.1 step 3; CHECK_RUNNER
  M1; board_history.json sha256 4f6fe7ca..., monitor-data d28d93a, monitor_week runs 47759651528 and 47760290771):
  - multpl.com refused the connection from GitHub Actions in both runs, and Shiller's ie_data file (fetched fresh) has
    earnings only to 2024-06 (prices to 2024-09). So cape, ey_gap and erp end 2025-02 (registered carry of earnings).
    Their legs are grey from 2025-03: S03 (erp, priced-in leg), S07, S11, S12 (erp) and S08 (cape). This shortens the
    second half by 21 months for those versions; the design half is untouched.
  - EIA's NYMEX crude futures files (eia_cl1 / eia_cl2, fetched fresh) end 2024-04-05: EIA no longer updates them. So
    oil_curve ends 2024-06 and S14 (oil_curve alone) is grey from 2024-07 (29 months of the second half).
  - Ritter's IPO table and the Treasury MSPD file failed; no situation reads them (descriptive board rows only).
  - Gold before GLD (2004-12) is a monthly-average price, not month-end: the LBMA daily file answered HTTP 403 from
    GitHub Actions (2.24 S2). Descriptive other target only.
  - Japan's consumer prices end 2021-06 in both FRED's copy and the OECD file: Japan's realyield is grey from 2021-10,
    so the S03 outside check has 4 countries from then on (descriptive).
  - Present now over the whole history: claims (from 1978-01), core_cpi, y10_ngdp (from 1975-10), gdp, and the
    infl_priced stand-in (GS10 minus core CPI; scored 1975-01..2002-12). The breakeven segment (from 2003) is ranked
    only within itself (registered "segments" rule, 120 readings), so infl_priced is grey 2003-01..2012-11 and S05's
    deciding version is grey there; S05's design half now has 1975-2002.

## 2.20 Code and checks

- Situation engine: macro/monitor/situations/ (new files only: spec.py, engine.py, portfolio.py), version
  monitor-1.1.0; smoke test tests/monitor_situations_smoke.py on synthetic data only (in tests/run_tests.py).
- Galt admission: tools/fcast/galt_admit.py (statistics only; tested on synthetic rows in the same smoke test).
- S17: tools/wrdsq/lib/mon_s17.py, tools/wrdsq/build_mon_s17_inputs.py, jobs tools/wrdsq/jobs/mon_s17_pull_v1.json,
  mon_s17_v1.json, mon_s17_port_v1.json; local dry run on a synthetic panel in the smoke test.
- An independent check of this part and of the code by a separate agent is due before step 1 of 2.1 runs (done:
  docs/research/weakness_check/checks/CHECK_STEP3_REGISTRATION.md, APPROVED WITH CORRECTIONS; corrections 2.22).
- Runner (2.22 M1): macro/monitor/situations/inputs.py (fetch of the extra free files and the series builders) and
  runner.py (one command; stops before any outcome unless --run-outcomes); its own independent check at 2.1 step 2b.

## 2.21 Clarifications written with the code (2026-12-07, before any outcome; no rule above changed)

- Labels (2.8): when both the "shown" and the "shown not to work" conditions hold (a claim that beats chance by less
  than 10 points), the label is "shown", printed with a note.
- Placebo (2.8, 2.15): an offset that yields no counted episode counts as below the actual D. (Replaced by 2.22 S3.)
- S17 (2.15): a firm's latest fiscal year counts for at most 12 months after it became available (a firm that stops
  filing leaves the sums); in the quarterly version a quarter counts for at most 4 months, the prior year is the same
  firm's quarter four back, and capital spending is the sum of the last four quarters; firms whose SIC matches no
  Siccodes49 range are left out; the placebo shifts all industries by one common offset over the half's calendar
  months; the move test inside WRDS uses month-end execution for both legs (no daily industry returns are shipped),
  printed as such. (Withdrawn by 2.22 M2: S17's move test is one trading day late like S01-S16; it was a departure,
  not a clarification.)
- Code: macro/monitor/situations/ (spec.py, engine.py, portfolio.py), tools/fcast/galt_admit.py,
  tools/wrdsq/lib/mon_s17.py, tools/wrdsq/build_mon_s17_inputs.py, jobs mon_s17_pull_v1 / mon_s17_v1 / mon_s17_port_v1,
  tests/monitor_situations_smoke.py (synthetic data). The runner that wires the real board and target series into the
  engine (and writes the MONTHLY_CSV of the S17 input builder) is the next build step; it reads nothing until 2.1 steps 1-2 are done.

## 2.22 Corrections of the independent check (monitor-1.1.1; registered 2026-12-07 BEFORE any outcome)

Source: docs/research/weakness_check/checks/CHECK_STEP3_REGISTRATION.md (APPROVED WITH CORRECTIONS: must-fix M1-M6,
should-fix S1-S12). Written after the check and before any outcome, return of a situation, hit rate, forecast score or
placebo was computed on real data (none has been computed; the Galt scoring has not run). Each item corrects a defect
the check found; none changes the user's answers (2.0). They are corrections before a result, not rule changes after
one: the monitor's rule-change count (2.18) stays 0. Where this section and an earlier one differ, this section wins.

**M1. The runner and its independent check come before step 3.**
- Runner = macro/monitor/situations/inputs.py + runner.py, one command (2.23). Given the raw store it builds, and
  writes to an output folder: (1) the board scores on the full grid from 1950 (macro.monitor.board.compute, rounded to
  whole numbers as board_history.json stores them; for 1975-01 on they must equal board_history.json, whose version
  string and sha256 are recorded, else the runner stops); (2) the target return series of 2.5 with every splice; (3)
  the menu series of 2.13, the fund first months and the first-trading-day returns of every menu asset; (4) the
  10-month-average yardstick inputs (the targets' own levels); (5) the foreign scores of 2.10 (y10_speed, y10_12m,
  realyield, vol for the United Kingdom, Germany, Japan, Canada, Australia, same definitions and rank rule as the
  board, the delays of 2.10) and the country stock returns; (6) the Macro Compass 5.0.2 comparison line, read from its
  frozen output (out/compass.json.gz on branch macro-data: derisk.backtest.curves.strategy), never recomputed or
  retuned; (7) the S17 MONTHLY_CSV and FIRST_DAY_CSV (and, for mon_s17_port_v1, the states, menu and fund-start
  files). It then STOPS. Outcomes are computed only with the flag --run-outcomes, at the registered step (history,
  select, portfolio).
- It prints, as trigger-only or target-only facts (no outcome): the splice table (target or menu asset, segment,
  source, first month, last month), the first month with a line (120 complete windows) for every target, horizon (3,
  6, 12) and direction, the fund first months, and per asset the number of months without a first-day return.
- The extra free files (Kenneth French daily and international files, Siccodes49, Yahoo funds not yet stored, FRED
  series not yet stored) cannot be fetched from the cloud sandbox: inputs.fetch() runs in GitHub Actions (draft
  workflow macro/monitor/situations/situations_inputs.yml.draft) or on the PC and writes <raw>/situations/; every file
  is public.
- The runner's independent check (separate agent; TRIAL_LOG T01c; before 2.1 step 3): (a) truncation test: the runner
  rebuilt with the raw store cut at 1985-06-30, 1990-12-31, 1995-06-30, 2000-12-31, 2005-06-30, 2008-09-30,
  2010-12-31 and 2018-06-30 gives every target, menu, first-day, foreign and S17 input series identical to the full
  build in every month before the cut month (runner --truncation); (b) the splice table and line starts read against
  2.5 and 2.13; (c) one month worked by hand at k = 1 for one switch (runner --explain-month YYYY-MM, which assumes
  S10's alone move switches ON at that month-end: an assumed switch, not a situation's state); (d) mon_s17_v1 and
  mon_s17_port_v1 dry-run on the synthetic panel of tests/monitor_situations_smoke.py. Until it passes, no step from 3
  on runs (2.17).

**M2. S17's move test is one trading day late, like S01-S16 (decisive).** 2.21's month-end execution is withdrawn.
The public inputs ship the first trading day's return (the first trading day after month-end t, used in month t+1) of
the 49 French industries (49_Industry_Portfolios_daily, value weighted), of the French market (daily Mkt-RF + RF), of
US stocks (SPY daily from its first full month; the French daily market before), of 7-10 year Treasuries (IEF daily
from its first full month; DGS10 priced as a 10-year par bond before) and of T-bills (French daily RF). The first-day
return of "US stocks without the ON industries" is built like its monthly return: US stocks' first day + ((market's
first day - sum of the ON industries' weights x first-day returns) / (1 - their share) - market's first day). The same
k = 1 formula as portfolio.run_portfolio applies (with S12 below). A leg without a daily value that day has first-day
return 0 (month-end execution) and the month is counted in a printed tally (as in 2.13). k = 0 and a one-month delay
are printed beside, never deciding; for S01-S16 they are printed beside k = 1 as in 2.13.

**M3. Galt's input rows are pinned.** Macro-vault commit a09a036; pipeline/forecasts/ledger.csv sha256
355d5debe1272a24ee584c376af14d9295a195680d77572f223ece24509a3aab, 2,102 rows, 239 with who = "John Galt", all with
source_id = "MT228". The row filter is who = "John Galt" AND source_id = "MT228" (the same 239 rows at the pin; both
are checked). Script hashes at this registration (sha256): tools/fcast/score.py
60151341a9b5b78cbf4aa80be8924288035166550d500d0bf1a523b35ce68d76, tools/fcast/scorecard.py
bcc1c559aa92f7def6c583f0d9ab178afccc65cd9f849664b72a97c797b540d2. galt_admit.py changes with M3 and M5; its sha256 is
recorded in TRIAL_LOG T00 with the code commit, before the run. galt_admit.py hashes the vault's ledger.csv, score.py,
scorecard.py and itself, counts the ledger rows and the Galt rows, checks that every Galt row of outcomes.csv is one of
the 239 pinned forecast ids, prints all of it, and STOPS without a decision if anything differs (outcome G1 of 2.17).
A change of the coded rows before the run needs the rule-change procedure (2.18). SCORING_RULES v1 is unchanged.

**M4. "Shown not to work" uses an exact bound.** For S01-S16 (both halves), the outside checks, the live labels
(2.12 items 7-8) and late families (2.14): "shown not to work" = U - u below +0.10, where U is the one-sided 95%
Clopper-Pearson upper bound of the hit rate given k hits in n counted episodes (the largest p with P(X <= k | n, p)
>= 0.05; U = 1 when k = n) and u is the usual rate, held fixed. The 10,000-draw episode bootstrap stays for the
reported 90% interval of D and for "shown". Examples at u = 0.25: 0 of 5 -> U 0.451 (does not fire); 0 of 8 -> 0.312
(fires); 0 of 10 -> 0.259 (fires); 1 of 10 -> 0.394 (does not); 1 of 15 -> 0.279 (fires). S17 (episodes clustered in
time): "shown not to work" needs at least 10 counted episodes, the upper end of the year-cluster bootstrap 90% interval
of D below +0.10, AND the Clopper-Pearson condition above (added as the more conservative reading, since episodes
clustered in time make the exact bound too narrow on its own). The precedence of 2.21 is unchanged ("shown" wins).

**M5. The Galt rule is stricter on short records.** Counted only if all hold: (1) at least 20 rows; (2) at least 6
distinct start months; (3) the lower end of the circular block bootstrap of mean (hit - base rate) (blocks of 12, 2,000
draws, seed 20261112: the SCORING_RULES 5 algorithm, unchanged) taken at the 2.5th percentile is above 0 (replacing the
5th percentile; the check calls it "the 95% one-sided bound (2.5th percentile)": the 2.5th percentile, the stricter
reading, is used); (4) the resolved rows' start months span at least 36 months (last minus first start month + 1).
The registered 90% interval (5th-95th) is reported beside. The simulated false-admission rate of this final rule
(the check's design: synthetic rows, a forecaster with no edge, galt_admit.decide unchanged) is recorded in the note
below at the code commit, before the run. Foreseeable from the dates alone, before any score: his rows were made from
2025-08, so a 36-month span cannot be reached before mid-2028; at step 1 Galt will read "not counted (record too
short)" and S15 and S16 are dropped before the history test; the quarterly re-score route of 2.14 stays, and the rule
above applies unchanged at every re-score.

**M6. Every outcome has a written consequence.** Rows G1-G10 (and the minor rows) are added to the table of 2.17. In
code: with zero situations selected the out-of-sample reading is "not applicable (no move selected)".

**Should-fix items registered here (code follows in the same version):**
- S1: mon_s17_pull_v1 keeps only US-incorporated common stocks (CRSP v2 usincflg = 'Y', in addition to the share and
  exchange filter).
- S2: one definition of a counted episode everywhere (trigger facts, family membership, too-few-cases, labels):
  counted, switch-on inside the half, window complete inside the half, AND a line at the switch-on month. The first
  month with a line is a target-only fact (it counts completed windows); the trigger facts print it and use it.
- S3: placebo offsets that give no counted episode are dropped from both the numerator and the denominator: p = (1 +
  number of offsets with a counted episode and D at or above the actual D) / (1 + number of offsets with a counted
  episode); none left = "placebo not computable" (G3). Known approximation, stated: the shifted path runs over the
  half's scorable months only (grey months are left out, so episodes can join across a grey gap) and its re-trigger
  rule counts within the half only, while the actual path counts across the half start.
- S4: the bridge check prints two lines: (i) as registered (Compustat top 10 per industry ranked against their full
  history); (ii) LIVE-MIMICKING: the top-10 series ranked only against their own readings from 2010-01 (scorable after
  120 readings, about 2020), compared with the full-universe legs over 2020-2025. Line (ii) sets the 70% flag (G7).
- S5: smoke test strengthened (code): the tautological cap check, a NaN placebo no longer passes, an S17 planted-effect
  test, a hand-worked k = 1 month, zero selected in select() and the out-of-sample reading.
- S6: Compustat backfill recorded in 2.19; mon_s17_v1 prints firm-year counts by decade and the share that are a
  firm's first or second Compustat year (reported only, no filter).
- S7, S8: written into 2.19.
- S9: quarterly S17 version (reported): CAPXY is differenced only against the immediately preceding quarter of the
  same fiscal year; the four-quarter sum and the prior-year quarter need four consecutive quarter ids; any gap leaves
  the value missing.
- S10: text aligned with the pull (2.15: US data 1959-2025).
- S11: industry weights for a state read at month-end t = number of firms x average firm size from the row of French's
  file that weights month t+1's value-weighted returns. The input builder prints the file's section title and, for
  rows t and t+1, how closely their weights reproduce the French market return of month t+1 (mean absolute
  difference); the row that reproduces it more closely (expected: row t+1, i.e. market values at the end of t) is
  used, and the runner check confirms it. The last month, where row t+1 is not yet published, uses row t (marked).
- S12: at k = 1 the "old holding" whose first-day return is earned is the weights drifted to the close of month t
  (2.13 text), not the previous target weights; code corrected.

**Note recorded at the code commit (synthetic data only; no rule changed).** Simulated false admission of the final
Galt rule (M5; the check's design: no-edge forecaster, hit probability = base rate 0.5 plus a common month shock with
sd 0.25, AR(1) across months rho 0 or 0.8, 40-180 rows, 400 records per cell, galt_admit.decide as committed):

| start months spanned | 13 | 24 | 36 | 48 | 60 |
|---|---|---|---|---|---|
| rho 0 | 0.000 | 0.000 | 0.080 | 0.055 | 0.060 |
| rho 0.8 | 0.000 | 0.000 | 0.152 | 0.122 | 0.060 |
| (beside: rule (3) at the 5th percentile, span rule kept) rho 0 / 0.8 | 0 / 0 | 0 / 0 | 0.105 / 0.168 | 0.075 / 0.155 | 0.087 / 0.090 |

Reading: the span rule removes the short-record problem entirely; at 36-60 months the rule still admits a no-edge
forecaster in about 6-15% of synthetic records (nominal 2.5%), most with strongly persistent month shocks. Recorded, not
tuned (a further change would be a new registered entry before any Galt score; the first possible admission is a
re-score from mid-2028).

**Runner details fixed at the code commit (before any outcome; 2.22 M1, within N3 of the check):**
- Targets tech, banks, consumer discretionary, energy and the S&P 500 use the board's own splice (ETF return where
  present, the French proxy where the ETF has no return); every other target and every menu fund uses "fund where it
  trades, stand-in before its first full month" (later gaps stay missing). The splice table prints both.
- Par bonds (2.5, 2.13): semiannual coupon, bought at par at month-end t-1's yield, repriced at month t's yield with
  n - 1/12 years left, plus one month's coupon (monthly yields are FRED's monthly averages, as registered). First day:
  bought at par at the last daily yield of month t, repriced at the first trading day's yield, coupon accrued over the
  calendar days; only when the yield's first date in t+1 is the first NYSE trading day (French daily market dates, then
  ^GSPC). 20 yr+ stand-in on the first day: DGS30 priced as a 20-year par bond (the monthly stand-in's maturity).
- T-bills on the first day: monthly RF / 21 (2.13). Gold, broad commodities and emerging markets have no first-day
  stand-in before their funds (month-end execution, tallied).
- Foreign CPI: CPALTT01<cc>M661N (index, 12-month change, 1-month delay); Australia CPALTT01AUQ661N (quarterly, part 1's
  quarterly rule); the growth-rate series M659N only where no index exists. Country returns: Kenneth French
  international country file (one column per country, or one section per country; the runner prints which countries
  it found).
- S12's context (2.12 item 5) = the admitted risk situations S01-S11 (and S16 if admitted) without S17, whose states
  never leave WRDS; printed with the S12 line.
- The Macro Compass line is read, never recomputed, from out/compass.json.gz of branch macro-data.

## 2.23 Runbook (the order of 2.1, exact commands)

Paths: repo root; RAW = cache/macro/raw restored as in situations_inputs.yml.draft (branches macro-data, monitor-data,
situations-data); OUT = the runner's output folder (branch situations-inputs once the draft workflow runs); VAULT = a
macro-vault worktree. Every result file is committed and logged in TRIAL_LOG before the next step.

1. Galt scoring (T00): refresh the forecast cache (all series fetched within 7 days), then
   `git -C VAULT checkout a09a036 -- pipeline/forecasts/ledger.csv` (the pinned rows),
   `python3 tools/fcast/score.py VAULT`, then
   `python3 tools/fcast/galt_admit.py VAULT --write YYYY-MM-DD` (exit code 2 = run impossible as registered, G1).
   Commit docs/research/monitor/GALT_ADMISSION_YYYY-MM-DD.md; the decision sets --galt counted|not-counted below.
2. Board re-check (T01a): done by RECHECK_STEP2_BOARD (approved); the runner records the board version and hash.
2b. Runner and its check (T01c): run the draft workflow situations_inputs.yml (copied to .github/workflows with the
   user's go) or, with RAW present locally:
   `python -m macro.monitor.situations.runner --raw RAW --out OUT` (inputs only; prints the splice table, line starts,
   tally) and `python -m macro.monitor.situations.runner --raw RAW --out OUT --truncation`;
   one month by hand: `python -m macro.monitor.situations.runner --raw RAW --out OUT --skip-build --explain-month 1998-09`;
   S17 dry runs: `python3 tests/monitor_situations_smoke.py` (mon_s17_v1 and mon_s17_port_v1 on the synthetic panel);
   then the separate check agent writes docs/research/weakness_check/checks/CHECK_RUNNER.md.
3. Trigger-only facts (T01b): `python -m macro.monitor.situations.runner --raw RAW --out OUT --skip-build --facts
   --galt GALT` -> OUT/trigger_facts.md (commit).
4. History test S01-S16 (T02, T03, T05a): `python -m macro.monitor.situations.runner --raw RAW --out OUT --skip-build
   --run-outcomes --step history --galt GALT` -> OUT/history.json, states_deciding.csv.
5. S17 on WRDS (T04): build the public inputs
   `python3 tools/wrdsq/build_mon_s17_inputs.py --french49 RAW/situations/french/49_Industry_Portfolios_CSV.zip
   --siccodes RAW/situations/french/Siccodes49.zip --monthly OUT/s17_monthly.csv --first-day OUT/s17_first_day.csv`,
   copy tools/wrdsq/lib/mon_s17.py and lib/mon_s17_inputs.py to the PC runner lib (read them back), then queue
   tools/wrdsq/jobs/mon_s17_pull_v1.json (re-queue until ALL PULLS COMPLETE), then mon_s17_v1.json. Type the deciding
   statistics of its report into s17_result.json: {"design": {"episodes", "hits", "usual", "ci": [lo, hi],
   "placebo_p"}, "second": {...}, "move_p_design": the k = 1 costs x1 one-sided p}.
6. Holm and selection (T05b): `python -m macro.monitor.situations.runner --raw RAW --out OUT --skip-build
   --run-outcomes --step select --galt GALT --s17 s17_result.json` (after 60 days without a WRDS result:
   `--s17-missing`) -> OUT/selected.json, selection.md (commit before step 7).
7. Monitor portfolio (T06): `python -m macro.monitor.situations.runner --raw RAW --out OUT --skip-build --run-outcomes
   --step portfolio --galt GALT` -> OUT/portfolio.md. If S17 is selected: rebuild the inputs module with
   `--states OUT/port_states.csv --menu OUT/menu.csv --menu-first OUT/menu_first.csv --fund-start OUT/fund_start.json
   --selected <ids incl. S17>`, copy to the PC runner lib, queue tools/wrdsq/jobs/mon_s17_port_v1.json.
8. Final check (T07): a separate agent checks steps 3-7 against this protocol before the pages.

## 2.24 Runner check corrections (monitor-1.1.2; written 2026-12-07 BEFORE any outcome)

Source: docs/research/weakness_check/checks/CHECK_RUNNER.md (APPROVED WITH CORRECTIONS: M1, M2, S1-S6, N1). Written
after that check and before 2.1 step 3; no state, hit, outcome or placebo has been computed on real data. These are
code and data-source fixes; no rule of 2.0-2.23 changes (rule-change count 2.18 stays 0). Where this section and an
earlier one differ, this section wins.

- M1 (board): the monitor store was fetched (workflow monitor_week.yml, now also started by a push to
  tools/monitor_trigger/**) and the board rebuilt with the unchanged monitor-1.0.1 code: board_history.json sha256
  4f6fe7ca4b832062124fddc072787252c272f9890cf7ec2c1d8dbea191732ac3, 1975-01..2026-11, from macro-data 264d0a2 +
  monitor-data d28d93a. Board truncation re-run: 0 changes at the eight dates (step2_coverage/
  truncation_real_2026-12-07.txt). The board is not rebuilt again before steps 3-7 have run (the weekly Saturday run
  of monitor_week.yml rebuilds it: steps 3-7 use the raw store pinned on branch monitor-data-2026-12-07 (= d28d93a)
  and this board_history.json, or run before 2026-12-12 13:23 UTC; the runner stops if the scores differ from the board
  it was given). Sources still missing: 2.19.
- M2 (long Treasuries, 2.5): each monthly return of the 20-year par bond is priced from ONE yield series in both
  months: the GS20 return where GS20 has both months, else the GS30 return. Changes 1987-01 and 1993-10 only.
- S1: runner --truncation also compares T-bills and the S17 inputs (MONTHLY_CSV with the credit leg from a board built
  on the cut store; FIRST_DAY_CSV).
- S2 (gold, 2.5 "month-end gold price"): before GLD, month-end LBMA gold price PM in US dollars (free daily file of the
  LBMA, from 1968-04) where it has a return; before its first return, and in every month if the LBMA file cannot be
  fetched, the named Macro Compass gold file, which holds MONTHLY AVERAGES (like WTISPLC for oil), labelled so in the
  splice table. Gold is a descriptive other target only (S15 dropped). Run 47766652696 (2026-12-07): the LBMA file
  answered HTTP 403, so the gold stand-in before GLD is the named file's MONTHLY AVERAGE in every month (clarification
  of 2.5: "month-end gold price" reads "the Macro Compass gold history file as stored, monthly averages"); recorded in
  2.19.
- S3 (foreign CPI, 2.10 "or the OECD equivalent"): FRED's index series (CPALTT01..661N) return HTTP 400; the
  registered fallback, FRED's growth-rate copies (CPALTT01..659N, Australia ..Q659N), is used where it has a value,
  and after it the OECD equivalent (OECD consumer prices, national, not seasonally adjusted, growth over 1 year:
  same quantity), monthly for GB, DE, JP, CA, quarterly for Australia with the registered quarterly rule (the figure
  for a quarter enters at the end of the quarter's last month plus the 1-month delay, carried at most 3 months).
  runner_facts.md prints the source and the scored months per country and indicator. Countries or months still
  without a CPI stay grey (2.19). Run 47766652696: realyield scored GB 1970-01..2026-11, DE 1966-05..2026-11, CA
  1965-01..2026-11, AU 1979-07..2026-11 (FRED Q659N to 2025-07, OECD quarterly after), JP 1999-01..2021-09 (both FRED
  and OECD end 2021-06).
- S4 (first day, 2.22 M2): a first-day return compounds a file's rows from the day after month-end through the NYSE
  first trading day (a non-US file has rows on US holidays). Unchanged for files on NYSE days.
- S5 (high yield, 2.5 "VWEHX ... where Yahoo has it"): before the monthly Yahoo file's first return (1985-02), month-end
  to month-end of Yahoo's daily adjusted close of VWEHX (from 1980-01). In 1980-1984 the daily file changes once a
  month, on a day between the 25th and the month's last day (recorded). hy's first return moves from 1985-02 to
  1980-02 (12-month line from 1990-12 instead of 1995-12). No registered start date is involved.
- S6: tsy_1_3 uses the GS2 return from 1976-07 (its first month with GS2 in both months) and the GS1-priced return
  before (the 1976-06 gap is closed).
- N1: the first-day stand-in of a sector fund averages the French industries that have data that day, like the board's
  monthly proxy (before: all had to be present; only months before 1970 change).
- Also fixed (fetch only, no rule): the monitor fetch sends the SEC user agent on one line, and a stored fetch error
  never quotes a private header (run 47759651528 had written the contact into monitor-data's manifest; run 47760290771
  replaced it).


---

# Part 3. The view system (monitor-2.0.0; registered 2026-12-10, BEFORE any code and before any outcome number)

Corrected 2026-12-10 by the independent check (docs/research/weakness_check/checks/CHECK_VIEWS_REGISTRATION.md, APPROVED
WITH CORRECTIONS): M1-M13 and S1-S5, S7-S11 are written in below, BEFORE any code and before any outcome; the first wording
is in git at fe79a3a. S6 (never order the views by score) is not adopted: the user asked to see which view has been right
most often, so the scoreboard may be sorted by score; every row carries its label and its interval, and the headline lean
is E1, never the top row.

## 3.0 What the user asked (2026-12-09), as given
"prepare a macro dashboard that can provide reads and forecast for next 6 months-12 months based on current metrics
... all top systematic investors must hold a view on current market situation and where to park their money to avoid
risk/capture opportunity, from asset classes, to sectoral view ... prepare a system of intelligence that can provide a
similar thing ... the view/forecast system can be backtested, so it is okay to have multiple version of investors views
and then test them all to see which one is most often right about their view/forecast of the market".

## 3.1 What part 3 is, and what it is not
- A **view** is a fixed rule that reads the board (part 1) as known at a month-end and gives every item of a fixed menu
  a stance for the next 6 to 12 months: overweight (+1, +2), neutral (0) or underweight (-1, -2). Seventeen views are
  registered: three take their asset and sector tables from published allocation papers (Bridgewater 2012, Merrill Lynch
  2004, Fidelity 2017; the timing rule that applies them is ours); four take a signal from an academic paper (Campbell and
  Shiller, Faber, Moskowitz and Grinblatt, Fisher and Statman) with the items they name; two (V04, V14) are our own coded
  versions of investors' statements from the playbook cards, with stand-ins, all hindsight; one (V15) is part 2's
  situations; seven (V05a in its sizes, V05b, V06, V09, V10, V11, V13) are written here. Two baselines and two
  combinations are added. Nothing is fitted: every threshold is a convention fixed here (thirds: 33 / 67; halves: 50;
  fifths: 20 / 80), but the choice of items, signs and sizes was made in December 2026 with the history known.
- Every view is replayed over 1975 to today and scored on how often its calls were right. The replay is NOT a clean
  test: the tables were written in December 2026 by people who know the history. Three things limit that: (a) each
  table cell is taken from its source, not from outcomes (3.4; checked before any outcome is computed); (b) for a
  view whose source has a publication date, the months after that date are scored apart ("clean months", 3.7);
  (c) the live record from December 2026 on (3.9) is the only real test.
- Part 2's history test (every situation "undecided") was known when part 3 was written; V15 takes every situation without
  selection.
- Parts 1 and 2 are unchanged: the board, the situations, their labels, the 60/40 monitor portfolio (selected set
  none) and the January live rule stand. Rule changes after a result (monitor): 0, unchanged. The Global Macro Book
  (gm/) is separate; nothing here reads or changes it.
- Readings of class L (licensed) and class C are never used by a view. A view has no stance in a month in which a
  reading it needs is missing or not yet scorable (1.4); this is read per sub-rule (3.12 item 4).

## 3.2 The menu
Total return in US dollars, month-end to month-end, series and splices exactly as 2.5 and 2.13 (ETF where it trades,
the stand-in before; a month without a value is missing).
- **Level A, asset classes (9):** US stocks (US), non-US developed stocks (DM), emerging-market stocks (EM),
  7-10 year Treasuries (T10), 20 year+ Treasuries (T20), T-bills (CASH), high-yield bonds (HY), gold (GOLD), broad
  commodities (CMD).
- **Level B, inside US stocks (12):** the 11 sector funds of 2.13, technology (TECH), financials (FIN), energy (ENE),
  health care (HLTH), consumer discretionary (DISC), consumer staples (STAP), industrials (IND), materials (MAT),
  utilities (UTIL), real estate (RE), communication services (COMM), and small caps (SMALL).
- Series used for scoring (columns of menu.csv and targets.csv on situations-inputs 8a941ade): US us_stocks, DM non_us,
  EM em, T10 tsy_7_10, T20 tsy_20, CASH tbills, GOLD gold, CMD commod, HY targets hy; TECH XLK, FIN XLF, ENE XLE, HLTH
  XLV, DISC XLY, STAP XLP, IND XLI, MAT XLB, UTIL XLU, RE XLRE, COMM XLC, SMALL small. Two changes for part 3 only (part 2's
  results stand): (a) before IEF and TLT, T10 and T20 are par bonds priced from MONTH-END values of the daily
  constant-maturity yields (DGS10 for T10; DGS20 for T20, else DGS30 priced as a 20-year bond, one series in both months
  as 2.24 M2), not from FRED's monthly averages; a month without a month-end yield is missing; (b) GOLD is missing before
  GLD's first full month (2004-12), because the stored stand-in is a monthly average. A return from an averaged price
  starts half a month before the stance date and is autocorrelated, so it would favour trend views. HY is scored from
  1985-02 (the earlier daily VWEHX file updates once a month, 2.24 S5). The splice table prints both versions.
A view gives stances only at the level(s) named for it.

## 3.3 Dials (read at month-end t, as the board knew them; S(x) = score of indicator x, 0-100, high = more pressure
## as registered in 1.7; G(g) = group score of 1.4; val(x) = the reading itself; FF = the Fed funds rate of 3.12 item 2)
- Growth level: strong if G(growth) < 50, weak if > 50; at exactly 50 the previous month's level holds (unread if none).
- Growth direction: the mean of the growth members' A and B scores that are scored at both t and t - 6 (at least two),
  at t against t - 6: improving if lower, deteriorating if higher, equal = the previous month's direction (unread if
  none). A dial that needs t - 6 is unread when fewer than two members are scored at both dates.
- Inflation direction: rising if val(cpi_speed) > 0 (12-month CPI inflation above its value 6 months earlier), falling if
  < 0, equal = the previous month's direction (unread if none).

## 3.4 The seventeen views (tilts not listed are 0; a view's stance = the sum of its tilts that are on, cut to -2..+2; sub-rules: 3.12 item 4)
Source = where the table comes from; date = the month the source was published ("none" = stated by an investor in
2018-2026 or written here: no clean months). A date is kept only where the source itself states the items and signs; a
signal taken from a paper with tilts written here has no clean months. The check before the build verifies every cell and
date against the source and corrects them BEFORE any outcome exists (3.11).

| View | Source, date | Level | Rule |
|---|---|---|---|
| V01 Growth and inflation boxes (Bridgewater) | Bridgewater, "The All Weather Story", 2012-01: the four boxes (growth rising: equities, commodities, corporate credit, EM credit; growth falling: nominal and inflation-linked bonds; inflation rising: inflation-linked bonds, commodities, EM credit; inflation falling: equities, nominal bonds). The source holds all four boxes at equal risk without forecasting; the timing rule (the dials of 3.3) and the minus tilts (assets of the opposite box) are written here | A | growth improving: US DM EM HY CMD +1, T10 T20 -1; deteriorating: US DM EM HY CMD -1, T10 T20 +1. Inflation rising: CMD +1, US DM EM T10 T20 -1; falling: US DM EM T10 T20 +1, CMD -1 |
| V02 Investment clock (Merrill Lynch) | Greetham and Hartnett, "The Investment Clock", Merrill Lynch, 2004-11 (Table 4 and its text for asset classes; Table 6 for sectors; phases there from the OECD output gap and US CPI, here from the dials). Asset classes: best +2, second +1, third -1, worst -2 (stocks = US DM EM, bonds = T10 T20; stagflation follows the text, "Cash is the best asset class"); HY +1 where the text says it beats Treasuries. Sectors: +1 where Table 6 is +2.0 points or more, -1 where it is -2.0 or less (Pharmaceuticals = HLTH, Telecoms = COMM, Oil & Gas = ENE, Basic Materials = MAT; RE and SMALL not in the source) | A, B | phase = growth direction x inflation direction. Reflation (deteriorating, falling): T10 T20 +2, US DM EM +1, CASH -1, CMD -2; STAP FIN DISC HLTH +1, ENE COMM UTIL TECH IND -1. Recovery (improving, falling): US DM EM +2, T10 T20 +1, HY +1, CASH -1, CMD -2; DISC COMM TECH +1, HLTH ENE STAP UTIL MAT -1. Overheat (improving, rising): CMD +2, US DM EM +1, HY +1, CASH -1, T10 T20 -2; TECH IND ENE HLTH +1, DISC MAT UTIL -1. Stagflation (deteriorating, rising): CASH +2, CMD +1, T10 T20 -1, US DM EM -2; ENE HLTH UTIL STAP IND MAT +1, TECH DISC -1 |
| V03 Business cycle phases (Fidelity) | Fidelity Leadership Series, "The Business Cycle Approach to Equity Sector Investing", edition of January 2017 (2017-01; the earliest edition located; data 1962-2010), sectors as its text states; asset classes from the companion "The Business Cycle Approach to Asset Allocation" (2014-09), which gives directions only (sizes written here). Phases there from Fidelity's model, here from the dials | A, B | phase = growth level x growth direction. Early (weak, improving): US DM EM +2, HY +1, T10 T20 -1, CASH -2; DISC FIN IND TECH RE +1, ENE COMM UTIL -1. Mid (strong, improving): US DM EM +1, HY +1, CASH -1; TECH +1, MAT UTIL -1. Late (strong, deteriorating): no level-A tilt; ENE MAT STAP HLTH UTIL +1, DISC TECH -1. Recession (weak, deteriorating): T10 T20 +2, CASH +1, US DM EM -2, HY -2; STAP UTIL COMM HLTH +1, IND TECH RE FIN MAT -1 |
| V04 Policy and liquidity (Druckenmiller, Bessent) | card 1 rules R1-R4 (CARD_1.4_policy_liquidity.md), one version each: R1 L 12, rate FF, R4 gate off; R2 T 12, k 2, gate off; R3 spread below its median, no gold; R4 threshold 5.0, action B. Stand-ins: 10-year minus 3-month for 5-year minus 2-year, the board's dollar for TWEXMMTH / DTWEXBGS, the S&P 500 total-return trend for its price trend, CPILFENS for CPILFESL; T20 added beside the card's 2-year and 10-year; R5 (not on the menu) and R6 (held back) left out; none | A | R1 squeeze: val(oil_12m) > 0, val(dollar_12m) > 0 and FF above FF 12 months earlier: T10 T20 +1. R2 tightening into warnings: FF at least 0.25 above FF 12 months earlier and at least two of the warnings that can be read (val(curve) < 0; val(baa_speed) > 0; val(m2) below val(m2) 24 months earlier); with only two readable, both: T10 T20 +1. R3 easing into strength: FF at least 0.25 below FF 3 months earlier, S(baa) < 50 and val(trend) > 0: US +1, T10 T20 -1. R1, R2 and R3 are on at t when their condition held at t or at any of the 12 month-ends before (card 1 section 4: until 12 months after the last such month). R4 behind on inflation: val(core_cpi) > 5.0 and FF < val(core_cpi): T10 T20 -1, US -1, CMD +1 (no tail) |
| V05a Credit cycle, against the crowd (Marks) | Marks, "Mastering the Market Cycle", 2018-10 (direction only; thirds and sizes written here) | A | S(baa) >= 67 (spreads wide): HY +2, US +1. S(baa) <= 33 (tight): HY -2, US -1 |
| V05b Credit cycle, with the direction | written here; idea from Gilchrist and Zakrajsek (American Economic Review, 2012-06), whose measure (the excess bond premium, class C) is not used and who give no asset or sector table; none | A, B | S(baa_speed) >= 67 (widening fast): HY US -1, T10 T20 +1; SMALL FIN DISC IND -1, STAP UTIL HLTH +1. S(baa_speed) <= 33 (narrowing fast): HY US +1, T10 T20 -1; SMALL FIN DISC IND +1, STAP UTIL HLTH -1 |
| V06 Yield curve | written here; signal from Estrella and Mishkin (FRBNY Current Issues 2(7), 1996-06: the 10-year minus 3-month spread warns of recession about four quarters ahead), who give no asset or sector table; none | A, B | val(curve) < 0 at t or at any of the 11 month-ends t-1..t-11: T10 T20 CASH +1, US HY -1; STAP UTIL HLTH +1, SMALL FIN DISC IND -1. Else, if S(curve) <= 33 (steepest third): US HY +1, CASH -1; SMALL FIN DISC IND +1 |
| V07 Valuation (Campbell and Shiller) | Campbell and Shiller, Journal of Portfolio Management 24(2), Winter 1998 (1998-01); their horizon is ten years, ours 6-12 months | A | S(cape) >= 80: US -1; S(cape) <= 20: US +1 |
| V08a Trend, asset classes | Faber, "A Quantitative Approach to Tactical Asset Allocation", Journal of Wealth Management, 2007-03 (his items: US, DM, T10, CMD and REITs; "below" there means out, here -1); the rule is applied here also to EM, T20, HY, GOLD; the CASH line is written here | A | each item but CASH: total-return level at t above the average of its levels at the 10 month-ends t-9..t (t included; all 10 needed): +1, else -1. CASH +1 when more than half of the other items with a V08a stance at t are -1, else 0 |
| V08b Trend, sectors | Moskowitz and Grinblatt, Journal of Finance, 1999-08 (20 industries ranked on 6-month returns, top and bottom three; the build's check confirms these against the paper before any outcome) | B | among the 11 sector items with a 6-month total return to t (at least 8 needed): the 3 highest +1, the 3 lowest -1; a tie at the cut goes to the item earlier in the menu order of 3.2; SMALL no stance |
| V09 Oil and copper | written here, from card 5's causal model (CARD_1.4_commodity_balances.md chain 3: the curve as a gauge of tightness); the card states no trade on the curve's sign, and its one forward rule (R1) was dropped by its diagnostic C5-D2; none | A, B | val(oil_curve) > 0 and val(oil_12m) > 0: CMD +1; ENE +2, DISC -1. val(oil_curve) < 0 and val(oil_12m) < 0: CMD -1; ENE -2, DISC +1. S(copper_12m) <= 33 (copper strong): EM +1; MAT IND +1. S(copper_12m) >= 67: EM -1; MAT IND -1 |
| V10 Dollar cycle | written here (no source table); none | A, B | S(dollar_12m) >= 67: US +1, DM EM CMD GOLD -1; MAT ENE -1. S(dollar_12m) <= 33: the reverse |
| V11 Money and the Fed | written here from card 1's chain C5, which card 1 marks ASSERTED and calls its weakest link; none | A, B | S(m2) <= 33 (money growing fast) and val(fed_gate) < 1.0: US EM HY GOLD +1; SMALL +1. S(m2) >= 67 and val(fed_gate) >= 1.0: US EM HY -1, CASH +1; SMALL -1 |
| V12 Sentiment, against the crowd | Fisher and Statman, Financial Analysts Journal 56(2), 2000-03 (individual investors' and strategists' sentiment is a contrary sign for the S&P 500; no small-cap link found); AAII is the individual-investor survey (the build's check confirms the paper used it; else a stand-in, noted); CASH is the allocation counterpart (written here) | A | S(aaii) >= 67: US -1, CASH +1. S(aaii) <= 33: US +1, CASH -1 |
| V13 Yields and spreads | written here (the earnings-yield gap, the real yield and the Baa spread are not in Campbell and Shiller); none | A | S(ey_gap) >= 67 (stocks dear against bonds): US -1, T10 +1; S(ey_gap) <= 33: US +1, T10 -1. S(realyield) >= 67: T10 T20 +1; S(realyield) <= 33: T10 T20 -1, GOLD +1. S(baa) >= 67: HY +1; S(baa) <= 33: HY -1 |
| V14 Debt cycle rules (Bridgewater card) | card 2 rules R1-R2 (CARD_1.4_regime_debt_cycle.md): R1 bar 0.0, no hedge gate, headline CPI (the board's realyield) for CPILFESL; R2 X 1.5, no labour gate; T20 added beside the card's 10-year; none | A | R1 not paid to hold: val(realyield) < 0: T10 T20 -1. R2 rates-only repricing: on at t when, at t or at any of the 12 month-ends before, val(y10_12m) >= 1.5 and the S&P 500's 12-month price change in % (board spx level) >= -10 x val(y10_12m): US -1 |
| V15 The situations of part 2 | part 2 (2.2, 2.13 "combined" column), registered 2026-12-07; states from docs/research/monitor/results_2026-12/states_deciding.csv (sha256 as pinned in 3.12 item 12) and, live, the weekly deciding states; none | A, B | every situation with state 1 adds its move; state 0 or grey ('') adds nothing. S01: US -1, CASH +1; SMALL TECH -1. S02: US -1, T10 +1. S03: T20 -1, US -1, CASH +1. S04: no level-A tilt; ENE +1, DISC IND -1. S05: T10 T20 -1, CASH +1, CMD +1. S06: US -1, T10 +1; SMALL -1. S07, S08: US -1, CASH +1; TECH -1. S09: EM DM CMD -1, CASH +1. S10, S11: US -1, CASH +1. S12: US +1, CASH -1 (unconditional here; in part 2 it only restores stock weight). S13: T20 +1, CASH -1. S14: US -1, CMD +1; ENE +1. S17: no stance at this menu. V15 has a stance at a level in a month when at least one situation with a tilt at that level is not grey |

Card 4 (Karsan: windows of days to two months) and the Macro Compass (tuned on the whole history) are not views:
they are shown on the dashboard as context and are never scored here.

## 3.5 Baselines and combinations
- **B1 Standing ranking** (no reading of the present): item i is +1 at t if, among all windows of the same length
  that ended by t, it beat the level's median in more than 55%, -1 if in fewer than 45% (at least 60 such windows).
  Exact definition: 3.12 item 9.
- **B2 Regression machine:** for each item and horizon, a ridge regression (penalty 10 on standardised inputs,
  intercept free) of the item's return minus the level's median on the eight group scores (growth, inflation, rates,
  credit, stress, internals, valuation, fuel) at the start month, fitted each December on the windows that ended by
  then (at least 120); stance +1 / -1 when the prediction is above / below a quarter of the target's standard
  deviation in the fitting sample, else 0. Exact definition: 3.12 item 10.
- **E1 All views, equal weight:** m_i(t) = the mean over the seventeen views that have a stance at that level at t of
  stance / 2 (3.12 item 8). E1 is +1 if m_i >= 0.2, -1 if m_i <= -0.2, else 0. E1 is the dashboard's headline lean. E1
  counts a shared reading once per view that uses it (Baa spread in V05a and V13; FF in V04 and V11; real yield in V13
  and V14; dollar in V04 and V10). Equal weight is kept; the overlap is printed in the census.
- **E2 Views weighted by their record so far** (per level): weight w_V(t) = max(0, as-of score of V at t), where the
  as-of score is the average of V's 6-month edge over its calls with start month s and s + 6 <= t and its 12-month edge
  over its calls with s + 12 <= t, base rates (3.6) computed only on start months whose window ended by t. A view needs at
  least 60 start months with a call whose 12-month window ended by t, else w_V(t) = 0. m_i(t) = sum over views with a
  stance at the level and w_V(t) > 0 of w_V(t) x stance / 2, divided by the sum of those w_V(t); same cuts as E1. E2 = E1
  in any month in which fewer than three views have w_V(t) > 0. The first month in which E2 can differ from E1 is printed
  in the census.

## 3.6 Scoring a view
- Start months t from 1975-01. For horizon h (6 and 12 months), R_i = the item's total return from month-end t to
  month-end t+h; M = the median of R_i over the level's items with a full window (at least 5 at level A, 6 at B).
- A call = an item with a non-zero stance at t and a full window. It is right if (stance > 0 and R_i > M) or
  (stance < 0 and R_i < M); R_i = M counts half.
- Base rate of a call on item i with sign s at horizon h in a sample: among the sample's start months in which item i has
  a full window and M exists, the share with R_i > M (s = +) or R_i < M (s = -), plus half the share with R_i = M. Edge =
  (right calls - sum of the calls' base rates) / calls. A call counts the same whatever its size (+1 or +2). A view that
  holds the same stance on the same items in every start month of a sample scores exactly 0 in that sample (worked
  example: always +1 on US, R_US above M, above, equal, below in four months: right 2.5, base rate 0.625, edge 0). The
  base rates use the whole sample on purpose: the score compares a view with a standing stance over the same months; it
  is a yardstick, not something anyone could have traded. They are computed separately for each sample (all, halves,
  clean, live) and inside each bootstrap draw.
- **The view's score** at a level = the average of its 6-month edge and its 12-month edge, in percentage points.
  Also printed: the plain hit rate, calls, start months with a call, the rank correlation of stance and R_i by month,
  the average return of + items minus - items, each by horizon.
- Samples: all (1975-01 to the last start month with a full window); first half (windows ending by 2010-12); second
  half (start months from 2011-01); clean months (3.7); live (3.9).

## 3.7 Chance, and the labels
- A view gets a label at a level only if, in EACH half, it has at least 60 start months with a call at each horizon and at
  least 3 spells (a spell = a run of consecutive start months with the same non-zero stance on the same item; spells are
  counted over all items). Otherwise it reads "too few calls", is shown with its record, is left out of the Romano-Wolf
  family, and is never "ahead" or "behind". The same rule (over the clean months) applies to "held up after it was
  published".
- Uncertainty: stationary bootstrap of start months (mean block 24 months, 10,000 draws, seed 20261101), the same
  draws for every view; base rates are recomputed inside each draw. Every bootstrap p is also computed with mean block 60
  months (same seed); the larger of the two p-values decides. Reason: stances that last years make one regime one
  observation.
- Two families per level (A, B): every view with a label-eligible score at that level (first bullet) plus B2, E1 and E2
  (B1 is the yardstick the edge already removes; it is printed, not tested). Statistic per member: T_V = score_V / sd*_V,
  sd*_V = standard deviation of the member's bootstrap scores. Bootstrap statistics are centred: T*_V = (score*_V -
  score_V) / sd*_V. Romano-Wolf step-down (Romano and Wolf 2005, one-sided, max statistic over the members not yet
  rejected), adjusted p = (1 + number of draws with max T* at or above T_V) / 10,001, made monotone. "Ahead" uses the
  score; "behind" runs the same procedure on minus the score, as a separate family. A member whose score or sd* cannot
  be computed is left out and printed. The same 10,000 draws serve every member and both families.
- **ahead of chance (replay):** adjusted one-sided p < 0.05 for score > 0 on all months, and score > 0 in both halves.
  **behind chance (replay):** the same for score < 0. **undecided:** everything else. Every replay label is shown
  with the words "written in 2026 with the history known".
- **Clean months:** for a view with a dated source, start months after the publication month. With at least 120
  clean start months that have a full 12-month window, the view's clean score and its 90% interval are printed and
  the views in that position form a third family: one-sided p from the same bootstrap restricted to clean start months
  (centred, as above), Holm at 5%: **held up after it was published** if the adjusted p is below 0.05; **did not hold
  up** if the clean score is at or below 0; otherwise "undecided after publication". Fewer than 120: "too few clean
  months". V08a's clean score is also printed on the paper's four items (US, DM, T10, CMD) alone.
- Placebo, printed per view (no label depends on it): 1,000 random permutations pi of the items inside the level. The
  placebo permutes the computed stance vector inside the level (stance'_j(t) = stance_pi(j)(t), the same permutation pi
  in every month), so it applies equally to table views and to V08a, V08b, B1, B2. An item without a series that month
  takes no stance. p = (1 + number of permutations with a score at or above the view's) / 1,001.
- Power: 1975-2025 holds about 50 separate 12-month windows (35 in the first half, 15 in the second) and slow views
  change stance a few times. Only a view right on the order of 15-20 points more often than a standing stance, in both
  halves, can be labelled. Most views will read "undecided": history cannot tell, which is not the same as "does not
  work". "Held up after it was published" rests on 10-25 separate windows and will rarely be reached.

## 3.8 Forecast table and paper portfolio (described lines, never tests)
- **What happened after leans like today's:** for each item and horizon, among past start months whose windows have
  ended and in which E1's stance on the item was the same as now: the number of months, the median return, the middle
  half (25th to 75th percentile), the share ahead of T-bills (level A) or of US stocks (level B); beside it the same
  for all months. Fewer than 24 months: "too few cases".
- **Views paper portfolio (level A only):** start from the 60/40 baseline of 2.13 (US 60%, T10 40%). Tilt of item i =
  10 points x m_i (3.5); a holding cannot go below zero; the plus tilts and the minus tilts are scaled to the same
  total (the smaller of the two); timing, first-day returns and era costs as 2.13. Printed against the baseline for
  the first half, the second half and the live months: return, volatility, Sharpe, worst fall, and the paired Sharpe
  test of 2.13. It is a paper line beside the monitor portfolio; it never replaces it. Because the baseline holds only
  US and T10, minus tilts on the other items are clipped to zero; the line shows mostly the plus tilts.

## 3.9 Live record
- From the first run, at every month-end the stance of every view, baseline and combination on every item is
  appended to an append-only ledger (branch monitor-record, views_ledger.csv, with the board's data hash); rows are
  never rewritten. A call is scored when its 6-month and its 12-month windows end; the live scoreboard shows the
  count of scored calls and the live score beside the replay.
- Live stances are computed when the board holds month t's readings (monthly averages of month t are published 1-3
  business days after month-end, 1.9). A live call's windows start at the close of the day its ledger row is appended,
  from daily closes of the menu funds (as 2.13's first-day method), not at month-end t. The replay keeps month-end windows
  and every replay score carries the 1.9 note ("the replay is slightly better informed than a live reader").
- Live review: each January once at least 36 live start months have a full 12-month window. Until then no live
  result changes anything.

## 3.10 Every outcome and its written consequence
| Outcome | Consequence |
|---|---|
| A view is ahead of chance (replay) | shown with the label and the hindsight words; E1 keeps equal weights |
| A view held up after it was published | shown with that label as the strongest evidence history can give; E1 keeps equal weights |
| A view is behind chance (replay) | shown with the label; it stays in E1 (no view is removed on the replay) |
| Every view undecided | shown so; the dashboard still shows every view's present stance and E1 |
| E2 scores above or below E1 on the replay | printed; the headline stays E1 until the first live review |
| B2 (the machine) scores above every investor view | printed in plain words; nothing changes |
| The paper portfolio is ahead of or behind 60/40 | printed; the monitor portfolio stays the 60/40 baseline (part 2) |
| A reading a view needs is missing in a month | no stance for that view that month (read per sub-rule, 3.12 item 4); counted and printed |
| An item has no series in a window | not scored in that window; counted |
| The truncation test fails, or the board or menu inputs differ from the pinned ones | no outcome is computed; stop and report |
| A family has fewer than two members with a score | that family is not tested; printed |
| A score, an interval or a p-value cannot be computed | printed as "not computed" with the reason; the label is undecided |
| E1 is behind chance (replay) | shown on the headline with the label and the hindsight words; E1 stays the headline until the first live review |
| A view is "too few calls" or "too few clean months" | shown so with its record; it stays in E1 |
| A view did not hold up after it was published, or is undecided after publication | shown with that label beside its replay label; E1 keeps equal weights |
| A view is ahead of chance and its placebo p is 0.10 or more | both printed side by side with the words "the item choice may not matter"; the label stands |
| The census shows a view rarely on, or a view dark live (a source stopped) | printed; no rule changes; a dark view is shown "no stance: source stopped since <month>" and is left out of E1 while dark |
| B1 scores above E1 or above every view | printed in plain words; nothing changes |
| A live record differs from its replay label before the first live review | printed; nothing changes before the review |
| The views ledger cannot be appended, or its board hash is not the pinned or the weekly board's | no row is written that month; the gap is printed and never filled later |
| An earlier edition of a dated source is found after the build | the date is NOT moved earlier (more clean months would be selection); recorded in TRIAL_LOG |
| First live review | written before it is run, in a logged entry, with a referee (the 7.14-style procedure) |

## 3.11 Order of work, code and checks
1. Independent check of this part (sources of every cell and date, ambiguities, look-ahead, the statistics, outcomes
   without a consequence): corrections are written into this part BEFORE the build (done 2026-12-10:
   CHECK_VIEWS_REGISTRATION, written into 3.1-3.12).
2. Build macro/views/ (registry, dials, scoring, runner), tests/views_smoke.py: (a) truncation: the data cut at eight
   dates leaves every earlier stance unchanged; (b) planted skill is found and planted no-skill is not; (c) a view
   that always holds the same stance scores exactly zero. Inputs pinned: as 3.12 item 12 (board_history.json is on
   main; branch monitor-data-2026-12-07 holds the raw store; menu, targets on situations-inputs; deciding states in
   docs/research/monitor/results_2026-12/).
3. Regime census (no outcome): for every view, the share of months in each state and with a stance, by decade. The
   corrected rows (3.4) go to the census unchanged; the census also prints, per view: the first month with a stance per
   level, unread sub-rules by decade, spells per half (3.7 first bullet), and the first month E2 can differ from E1. The
   independent check of code and census comes before the replay.
4. ONE replay run, logged in docs/research/monitor/TRIAL_LOG.md (T08), results in
   docs/research/monitor/views_2026-12/.
5. Dashboard pages, the ledger and the weekly refresh; final check of numbers and pages.
Every agent that builds or checks is Opus; the session lead proposes and does not approve.

## 3.12 Definitions fixed before the build (CHECK_VIEWS_REGISTRATION M5)
1. S(x) and G(g) are as stored in the pinned board (whole numbers). val(x) is the stored value, used only in months in
   which x is also scored (1.4), so that every reading starts the same way for every builder: dollar_12m from 1983-12, m2
   from 1991-01, oil_curve from 1994-12; cape and ey_gap end 2025-02 and oil_curve 2024-06 (2.19).
2. FF = FRED FEDFUNDS, monthly average, from the pinned raw store; month m's value is read at the end of m, as fed_gate
   does (1.9). "FF k months earlier" = the value of month t - k.
3. The S&P 500's 12-month price change = 100 x (spx(t) / spx(t - 12) - 1), spx = the board's month-end price level
   (1.3 item 8).
4. Sub-rules. Each sentence of a rule in 3.4 is a sub-rule (each R of V04 and V14, each situation of V15, each threshold
   pair of V05a-V13, each phase dial of V01-V03). A sub-rule is read when every reading it needs is available at t (for
   tails: at the months looked back); otherwise it is unread and adds nothing. A view has a stance at a level in a month
   when at least one sub-rule with tilts at that level is read; its stance on each item is then the sum of the tilts of the
   read sub-rules that are on, cut to -2..+2 (0 for items without such a tilt). With no read sub-rule at that level, the
   view has no stance. Unread sub-rules are counted by view and decade and printed. Section 3.1's last sentence is read
   this way.
5. Dials: as written in 3.3 (growth level and direction from the growth group; inflation direction from val(cpi_speed)).
6. Look-backs: "at t or at any of the k month-ends before" = months t, t - 1, ..., t - k; a tail of 12 months after the
   last on month is this look-back with k = 12.
7. Full window: item i has a full window at start month t and horizon h when it has a return in each month t + 1 .. t + h.
   M = median of R_i over the level's items with a full window (at least 5 at A, 6 at B, else the start month is not
   scored at that level and horizon).
8. Has a stance versus neutral: E1's mean (3.5) runs over views with a stance at the level at t, including views whose
   stance is 0 on every item. B1 and B2 are not in E1 or E2.
9. B1, per item and horizon: windows (s, s + h) with s + h <= t in which the item and M have full windows; share with
   R_i > M plus half the share with R_i = M; at least 60 such windows. B1 has a 6-month and a 12-month stance; each is
   scored only at its own horizon.
10. B2, per item and horizon: fitted each December y on start months s with s + h <= December of y and all eight group
    scores present (the runner's full grid before 1975); inputs standardised with the fitting sample's mean and standard
    deviation; objective = sum of squared errors + 10 x sum of squared slope coefficients, intercept not penalised; at
    least 120 windows; used for start months January to December of y + 1; a start month with any group score missing has
    no B2 stance. One stance per horizon, scored as B1.
11. Level B before the sector funds uses the French industry stand-ins of 2.13; COMM is telecom before XLC (2018-07), and
    XLF's stand-in includes the French RlEst industry, which is also the RE item: both printed in the splice table.
12. Pinned inputs: board macro/site_data/monitor/board_history.json on main, sha256
    4f6fe7ca4b832062124fddc072787252c272f9890cf7ec2c1d8dbea191732ac3 (monitor-1.0.1); raw store monitor-data
    d28d93a + macro-data 264d0a2 (branch monitor-data-2026-12-07); menu.csv and targets.csv at situations-inputs
    8a941ade55b484788f8f9f555653237fdca6f97c; deciding states docs/research/monitor/results_2026-12/states_deciding.csv
    sha256 ac87b42e1563f6bfdc8354a7077341a6de33aacde03ea70edfdbc6600a617cce; the runner stops if any hash differs.

## 3.13 Clarifications written with the code check (2026-12-10, CHECK_VIEWS_CODE; before any outcome; no rule above changed)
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
link found' in V12's source cell are unconfirmed and no rule uses them.
(g) The code check (docs/research/weakness_check/checks/CHECK_VIEWS_CODE.md, APPROVED WITH CORRECTIONS) rebuilt every
stance from the words of 3.3, 3.4 and 3.12 with its own code: 0 differing cells over 17 views, both levels and 623
months; census counts equal. Its corrections C1 (the truncation gate includes the cut month) and C2 (replay
pre-flight: fresh pinned inputs, truncation first, code version recorded, no second replay over an existing one) are
made in the code before the replay; neither changes a stance or a score.
(h) (added 2026-12-11 with the final check of the pages, CHECK_VIEWS_SITE_AND_RISK_LINE, before the first live append
after the first one of 2026-11; no rule changed; rule-change count stays 0.) 3.9 'when the board holds month t's
readings' is read as: every delay-'none' monthly average the views use (curve, fed_gate and FF, baa, baa_speed,
y10_12m, dollar_12m) is scored at t with data month t (age 0) on the weekly board; until then no row is written and the
step waits for the next Saturday (a wait is not a gap). Without this the Saturday of 2027-01-02 would have frozen
December's stances from November's averages.
(h, continued; added 2026-12-11 with the recheck, section RECHECK of CHECK_VIEWS_SITE_AND_RISK_LINE: APPROVED; the code
of 555851c already does this; no rule changed; rule-change count stays 0.) A READY reading that is not scored at t
because its source stopped does not hold the append; the views read it as missing (3.12 item 4). Known limit, recorded
and not fixed (the session lead's reading of macro/views/live.py, not part of the recheck; a fix would be a rule and is
registered first): the live step appends only the board's last complete month. If a READY reading stays late (scored
at t, age above 0) at every Saturday run until the board's last month moves on, that month is never appended: a gap for
every view, with "waiting" in the status log (branch monitor-status) each week. With the board's 2-month carry
(Store.monthly), a source that stops leaves two such months before its reading goes missing.
(i) (added 2026-12-11, BEFORE the code change and before the first weekly rebuild after the pin; no rule changed;
rule-change count stays 0; no stance, score or replay number can change.) 3.12 item 12 pins the board by its sha256 at
the path macro/site_data/monitor/board_history.json on main. That file is rebuilt and committed every Saturday by the
weekly workflow (1.5), so from the first rebuild after the pin (expected 2026-12-12) the working file no longer has the
pinned sha256 (shown on a copy of the repository on 2026-12-11: with only the build stamp changed, check_pins stops
with "PIN DIFFERS" and tests/views_smoke.py ends with exit 1). Reading of item 12: the pinned board is the content with
the pinned sha256. When the working file has another sha256, every pinned step (census, truncation, dashboard history,
tests) reads the pinned content from the git history of that path on main (a commit whose file has the pinned sha256),
checks the sha256 of what it read, and stops with "PIN DIFFERS" if no commit holds it. No view of a pinned step is
ever computed from a board other than the pinned one. The live step is unchanged: it reads the weekly board (3.9) and
records that board's sha256 in every ledger row (3.10).
(j) (added 2026-12-11 with the check of the fix for (i), CHECK_VIEWS_PIN_FIX: APPROVED WITH CORRECTIONS, no must-fix;
no content changed.) 3.12 item 12 names branch monitor-data-2026-12-07 for both raw-store commits; that branch holds
d28d93a only. Until today macro-data 264d0a2 and situations-inputs 8a941ade were each kept by one branch that a
workflow can overwrite (macro.yml on a push under macro/** without "[skip actions]"; situations_inputs.yml on a start by
hand). From 2026-12-11 each pinned commit is also held by a branch that no workflow writes: monitor-data-2026-12-07
(d28d93a), macro-data-pin-264d0a2 (264d0a2), situations-inputs-pin-8a941ad (8a941ade). These three branches are never
moved or deleted.
