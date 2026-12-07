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
and 9; the user's answers of 2026-12-07 in 2.0). Monitor version **monitor-1.1.0** (macro/CHANGES.md). Part 1 is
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
  percentile interval of D (usual rate held fixed).
- **Holm** at 5% across the situations with at least 5 counted episodes in that half (deciding versions), on the
  placebo p. S17 joins the family when its WRDS statistics return (2.1 step 6); labels are final only then.
- **Labels** (one per situation and half, deciding version; the three-way reading of TESTING_PROTOCOL 7.14 item 3
  adapted to a hit-rate claim):
  - "too few cases": fewer than 5 counted episodes;
  - "shown": Holm-adjusted placebo p below 0.05 AND the 90% interval of D above 0;
  - "shown not to work": the upper end of the 90% interval of D below +0.10 (10 points over the usual rate: the
    smallest gain treated as worth a warning);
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
- **Timing (decisive, one trading day late)**: a state read at month-end t changes the weights from the close of the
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
- S17 is a monitor research line, not an equity pod: job names do not start with eq_, read US data 1963-2025 only and
  no equity data set; the equity seal (non-US and 2026 months) is not touched.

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
| Bridge check | agreement < 70% | live S17 flagged "live source not validated"; still shown |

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
- The move test compares Sharpe ratios of a baseline and a 20% overlay; small dSRs are hard to detect (power was not
  simulated for this design).
- Stand-in returns before the funds (index returns without fees; synthetic Treasury returns from yields; gold and oil
  price only; non-US developed stand-in before 1990 equal-weighted).
- Compustat restatements and French's recomputed BE/ME are not strictly point in time (S17).
- Galt's rows were model-coded with knowledge of history to mid-2026.
- The board's own known limits (part 1, 1.9) carry into every situation, e.g. monthly-average yields of month m used at
  the end of m (the replay is slightly better informed than a live reader was).

## 2.20 Code and checks

- Situation engine: macro/monitor/situations/ (new files only: spec.py, engine.py, portfolio.py), version
  monitor-1.1.0; smoke test tests/monitor_situations_smoke.py on synthetic data only (in tests/run_tests.py).
- Galt admission: tools/fcast/galt_admit.py (statistics only; tested on synthetic rows in the same smoke test).
- S17: tools/wrdsq/lib/mon_s17.py, tools/wrdsq/build_mon_s17_inputs.py, jobs tools/wrdsq/jobs/mon_s17_pull_v1.json,
  mon_s17_v1.json, mon_s17_port_v1.json; local dry run on a synthetic panel in the smoke test.
- An independent check of this part and of the code by a separate agent is due before step 1 of 2.1 runs.

## 2.21 Clarifications written with the code (2026-12-07, before any outcome; no rule above changed)

- Labels (2.8): when both the "shown" and the "shown not to work" conditions hold (a claim that beats chance by less
  than 10 points), the label is "shown", printed with a note.
- Placebo (2.8, 2.15): an offset that yields no counted episode counts as below the actual D.
- S17 (2.15): a firm's latest fiscal year counts for at most 12 months after it became available (a firm that stops
  filing leaves the sums); in the quarterly version a quarter counts for at most 4 months, the prior year is the same
  firm's quarter four back, and capital spending is the sum of the last four quarters; firms whose SIC matches no
  Siccodes49 range are left out; the placebo shifts all industries by one common offset over the half's calendar
  months; the move test inside WRDS uses month-end execution for both legs (no daily industry returns are shipped),
  printed as such.
- Code: macro/monitor/situations/ (spec.py, engine.py, portfolio.py), tools/fcast/galt_admit.py,
  tools/wrdsq/lib/mon_s17.py, tools/wrdsq/build_mon_s17_inputs.py, jobs mon_s17_pull_v1 / mon_s17_v1 / mon_s17_port_v1,
  tests/monitor_situations_smoke.py (synthetic data). The runner that wires the real board and target series into the
  engine (and writes the MONTHLY_CSV of the S17 input builder) is the next build step; it reads nothing until 2.1 steps 1-2 are done.
