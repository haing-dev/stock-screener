# Market monitor and strategy record: plan v1.1

2026-12-06. FINAL DESIGN, adopted by the user ("do the version with step a,b,c,d"); nothing registered, built or run
yet. v1.1 = v1.0 (2026-12-04) plus additions A-D of docs/research/monitor/GAP_TO_INVESTORS_2026-12-06.md: A priced-in
leg (3.2), B positioning and flows group (3.1), C forward-view box (3.6), D behaving-as-expected check (3.8); option data
sources in 5.6. Replaces plan v0.1 (docs/research/site/MACRO_DASHBOARD_PLAN_2026-12-04.md).

## 0. The two purposes (user, 2026-12-04)

1. SITUATIONAL MONITOR. "The writeup and analysis is used to have an understanding of risks and opportunities in the
   market, e.g. a shrewd investor would somewhat be able to predict a drawdown in AI/tech trade due to credit risks, or
   understand that rate change or treasury yield are at a level that can cause a drawdown or that rising fuel costs
   would cause xxx, so that they can shuffle assets accordingly ... must be back-testable ... based on historical level
   in real-time, at that real-time, how does the major indicators act." More data can be obtained if needed.
2. STRATEGY PAPER PORTFOLIO. It "is acting with a lot of tools and strategies that a normal investor doesn't have
   access to (futures, call puts ...) and should function independently and record return separately."

## 1. Weakness review of what exists

Evidence read for this review: macro/engine.py and macro/registry.py 5.0.2, docs/research/hf_macro (AUDIT.md,
README.md), the stored free data (branch macro-data, fetched 2026-11-01), review_2026-12-04/coverage.txt (made for
this review: dates and counts only), tools/gm_live/live.py 1.2.0, gm/site_data/series.csv, TESTING_PROTOCOL 7.10,
WORKFLOW section 4 (steps W1-W6).

### 1.1 For the monitor (Macro Compass is the nearest thing we have)

| # | Weakness | Evidence |
|---|---|---|
| M1 | It answers one question: how much US stock to hold (plus 20 industry tilts). It cannot say "credit stress hits tech", "a rate shock hits stocks and bonds", "fuel hits consumers". | Per indicator the only record is a 15%+ S&P 500 fall within 12 months (engine.derisk) and the mean 12-month market return (report_card). No other target, no link from a cause to what it hits. |
| M2 | Its real-time memory is short and uneven. | Indicators with a real-time score: 19 of 43 by 1975, 24 by 1990, 27 by 2000, 33 by 2010. Growth: 1 of 7 before 1986, 2 of 7 before 2010 (truck tonnage scored from 2026-03, youth unemployment 2024-09, vehicle sales 2023-07, card delinquencies 2022-08). Inflation before 2002: oil and the stock-bond link only (core CPI from 2007-12, core PCE 2011-08). Froth: 2 of 5 from 2023-08 only. Cause: several first-published files are short, and a score needs 10 years. |
| M3 | Credit, the user's first example, is the thinnest area. | Before 2017 the only credit readings are the Baa spread, its change and bank stocks. The high-yield spread on FRED is now cut to 3 years (file starts 2023-10-31). No loans, no default swaps, no sector credit, no tech borrowing or capital spending. |
| M4 | No replay. | The engine stores every month's real-time score, but the page shows today only; the warning lines on the indicator cards use all history up to today (right for today, wrong for a past date). |
| M5 | The evidence is counted by month, not by episode. | Overlapping months are averaged. No list of episodes, no false alarms, no misses, no lead time, no error band. |
| M6 | The allocation rule was tuned on the whole history, so its backtest is not a test. | Audit: picked from a 300-variant grid scored on 1975-2026; after counting the trials the gain is not significant (deflated Sharpe probability 0.87); two layers rest on 2-3 episodes each. Of 690 investor rules coded as portfolio cuts, 7 passed the screen and 1 passed the multiple-testing bar; credit, valuation, curve and oil-shock cuts were among the rejected. |
| M7 | A few inputs are estimates that get rewritten later (term premium, the latest CAPE earnings) but are treated like prices. | registry.FRED: THREEFYTP10 lag 0, not first-published; CAPE from a web table. |
| M8 | US only, monthly only, paused, almost no live record. | Schedule paused 2026-11-02; branch macro-record holds one month (2026-10). |
| M9 | No explanation layer. | Each indicator cites an investor, but there is no cause -> effect map and no write-up. |
| M10 | Hindsight cannot be removed. | The indicator list was chosen in 2026; we and any AI know the history. A history test is a replay, not proof. Clean evidence = the live record and checks on other countries. |

### 1.2 For the strategy record

| # | Weakness | Evidence |
|---|---|---|
| S1 | The live ledger stores positions, not returns. There is no live return series for the book or any rule, and nothing weekly. | Branch gm-live-record: columns = positions and readings only. |
| S2 | Only one of ten lines runs live. | The frozen record has ten lines (book, base book, the four rules alone, the four watch-list rules); live.py computes the book only. The registered weekly cycle W1-W6 (data checks, ledger, health flags, weekly page) is not built. |
| S3 | Free-data holes. | Six commodities had no November return; 8 of 15 commodity markets were 'doubtful' against LSEG (repairs v2); the UK and euro 3-month rates stop being carried after 2027-01 (six markets leave the book from the February 2027 decision) and the registered replacement is not done; 14 stock markets changed source at 2026-10. |
| S4 | One check can stop a month, and no rule says what is recorded then. | Economic trend passes the same-sign check at 98.62% against a 98% bar. |
| S5 | No options anywhere. The book is futures-style long and short with leverage. | Calls and puts would be new research and need option data we do not have. |
| S6 | Proof is slow. | Planning Sharpe 0.37: the registered checkpoints are 120 and 180 live months. The live record is a health check, not a verdict. |
| S7 | The pages mix the two worlds. | Rule pages name ETFs; the portfolio page reads like advice. |

### 1.3 Plan v0.1 against the two purposes

- Its core was an AI-written view that cannot be back-tested, with evidence cards picked by the writer. Purpose 1 needs
  the opposite: a mechanical monitor that can be replayed, with the write-up built on top of it.
- Its calls were sized like a hedge-fund book (shorts, 10% risk). Purpose 1 is a normal investor shifting plain holdings.
- It tied the dashboard to the book ("rules agree?", country table from the book's readings, the view scored against
  the rules). Purpose 2 wants the strategies independent with their own return record.
- Kept from v0.1: one simple screen per strategy, official monthly and estimated weekly returns, numbers filled from
  data and checked, independent checks before anything is switched on.

## 2. Final design: two tracks that share only the download of free raw data

| | Monitor | Strategies |
|---|---|---|
| For | a normal investor deciding what to hold | the research paper book |
| Tools | plain funds: stocks, sectors, Treasuries, T-bills, gold, commodities. No shorts, futures, options or leverage | futures-style, long and short, leverage |
| Decides from | registered indicators and situations (macro/, new version) | the frozen rules gm-2.0.4-candidate-x1 (gm/) |
| Record | branch monitor-record | branch gm-live-record |
| Pages | Home (today), Situations, Time machine, Track record | Book, Trend, Carry, Value, Economic trend, On watch |

Independence rules (registered): the monitor never reads strategy positions or returns; the strategies never read
monitor states; separate code, ledgers, status branches and pages; no page compares or blends the two records; the
write-up never cites a strategy position.

## 3. The monitor

### 3.1 Board (indicators)

- Registry per indicator: definition, which way is pressure, source, release delay, and a real-time class:
  A = a market price or a number that is never revised; B = first-published values (vintage start recorded; earlier
  months are not scored); C = a model estimate or a revised series without vintages (shown and marked, never used in a
  trigger or in evidence).
- Score = rank of the reading within its own real-time past (10 years minimum), as registered for Macro Compass on
  2026-10-23. Level indicators that drift for decades (CAPE, market value to GDP) get two fixed windows, all past and
  the last 20 years, averaged. Levels quoted by investors (e.g. the 10-year yield above nominal growth) are shown as
  reference lines.
- History repair with free data, so that every group has at least four real-time indicators from 1975: swap the short
  first-published files for long ones (industrial production from 1927, payrolls 1955, unemployment 1960, housing
  starts 1960, headline CPI 1972), use never-revised series (not seasonally adjusted core CPI, year over year), weekly
  claims, and the Philadelphia Fed real-time data set for GDP and money.
- Additions for the user's examples (each registered before any outcome table is computed; cap 70 indicators):
  credit (high-yield and Baa spreads and their speed, the Fed's excess bond premium as class C, loan and business-
  lending funds against Treasuries, bank lending standards), rates (speed of the 10-year rise, real yield, yield
  against nominal growth and against the earnings yield, bond volatility), fuel (oil and gasoline against a year ago,
  fuel share of spending), tech (relative strength, breadth inside tech, share of the market's gains from the largest
  stocks, capital spending and borrowing of the large tech companies from SEC filings, 2009+), global (dollar, China
  and OECD leading indexes, emerging-market currencies).
- Group "Priced in" (addition A; what the market already assumes): Fed path priced (2-year yield minus Fed funds,
  FRED from 1976; Eurodollar and Fed funds futures strips from LSEG, 1981 / 2000); inflation priced (10-year breakeven
  from 2003; before that the 10-year yield minus core inflation, marked as a stand-in); equity risk premium (earnings
  yield minus real yield; forward earnings from LSEG from 1985); credit priced (spreads against their default history);
  option-implied stress (VIX from 1990, VIX against 3-month VIX from 2008, Cboe SKEW from 1990, VVIX from 2007).
- Group "Positioning and flows" (addition B): CFTC futures positioning (financial futures from 1986, by trader type
  from 2006), margin debt (FINRA, monthly, long history), money-fund and fund flows (ICI), household equity share
  (Fed Z.1), new issues (IPO counts from 1975), Treasury supply (auction sizes and bill share), Fed net liquidity
  (2002+), Cboe put/call ratios, calendar pressure (days to monthly and quarterly option expiry; month-end and year-end
  windows), dealer gamma estimate (SqueezeMetrics public file, 2011+, class C: a vendor model).
- Every new indicator is registered (definition, direction, class, start) before any outcome table; cap raised to 85.
- Refresh: market-based tiles every Saturday, releases when published; each tile shows its data date.

### 3.2 Situations (what could go wrong, what could go right)

- A situation = a cause-and-effect story that investors in the library actually tell, turned into a fixed rule:
  1-3 legs (each leg = a few board indicators averaged), the assets it should hit, the horizon, the off-switch, and
  the dated quotes behind it.
- One convention for all, no tuning per situation: ON when every leg's average real-time score is 65 or more, OFF when
  any leg falls below 55.
- Priced-in leg (addition A): each situation names what would show the market has NOT yet priced it (e.g. rate shock:
  the curve still prices cuts; credit squeeze: spreads still near their lows; borrowed-money boom: the sector still
  priced high). Two registered versions per situation, run side by side: with the priced-in leg and without it. The
  version that decides the label is fixed at registration: with the leg where its data start by 1990, else without.
- Sourcing: from the library (12,597 macro claims with quotes, the five playbook cards, the 731 coded rules and their
  data-gap notes, the 733 claims from the X posts), grouped by mechanism, never by searching outcomes. Admitted when at
  least two independent investors state the mechanism and its trigger can be read in real time from 1990 or earlier.
- No picking: every admitted situation stays on the page with its record, whatever the record. Cap 16.
- Draft list (illustration; the registered list is drawn from the library at step 3 and confirmed by the user):

| Situation | Trigger (legs) | Should hit |
|---|---|---|
| Credit squeeze | credit spreads widening fast AND banks lagging or lending standards tightening | tech and small caps down; high-yield bonds down |
| Boom on borrowed money in one sector (the AI example) | the sector's capital spending and borrowing high against its own past* AND the sector leading and priced high AND credit starting to tighten | that sector against the market; tested across all 49 industries (telecom 2000, housing 2006, energy 2014) |
| Rate shock | 10-year yield rising fast AND real yield high or the yield above nominal growth | stocks, long Treasuries, long-duration stocks |
| Fuel shock | oil and gasoline far above a year ago AND fuel share of spending high | consumer and transport stocks against the market; inflation up |
| Tightening into a slowdown | Fed funds 1 point above its 24-month low AND growth weakening | stocks; cyclical against defensive sectors |
| Froth unwinding | valuation and narrow leadership extreme AND breadth turning down | stocks, tech |
| Dollar squeeze | dollar, oil and yields all up | emerging markets, commodities, non-US stocks |
| Inflation flare-up | core inflation speeding up AND commodities and expectations up | long bonds and growth stocks down; energy up |
| Recession onset | unemployment rule, claims rising, curve steepening after an inversion | stocks, small caps; Treasuries up |
| Liquidity drain | Fed net liquidity and money supply shrinking | stocks, speculative tech |
| Market plumbing stress | near-term volatility above 3-month, bond volatility spike | stocks over 1-3 months |
| Washout (opportunity) | stress extreme and breadth collapsed, then the first improvement | stocks up over 12 months |
| Disinflation with easing (opportunity) | inflation falling, Fed cutting, no recession signal | bonds, rate-sensitive sectors |
| Early recovery (opportunity) | unemployment peaking, curve steep, spreads narrowing from high | small caps, cyclical sectors |
| Commodity upcycle (opportunity) | commodity trend up AND near contracts priced above far ones | energy, materials |

  \* needs data from the user (section 5).

### 3.3 History test (written into docs/research/monitor/MONITOR_PROTOCOL.md and checked BEFORE any outcome table)

- Real time only: release delays, first-published or never-revised values, ranks from the past only. Truncation test:
  cutting the data at eight dates must leave every earlier reading unchanged.
- The unit of evidence is the episode (switch-on to switch-off), not the month.
- Targets (fixed list): S&P 500, tech, small caps, banks, consumer discretionary, energy, long Treasuries, high-yield
  bonds, gold, oil, the dollar, non-US developed stocks, emerging-market stocks. Horizons 3, 6 and 12 months. A "hit" =
  a fall (or rise, for opportunities) beyond a line fixed per target in advance from its own real-time past.
- Read-outs per situation: episodes, hits, false alarms, lead time, and misses (falls of the target that no situation
  flagged). Shown against two plain yardsticks: the usual rate, and "the target is below its 10-month average".
- Each situation has ONE main claim (one target, one horizon) fixed at registration; it decides the label. The other
  cells are descriptive.
- Better than chance? Date-shift placebo and resampling by episode; Holm across the situations. Labels: shown /
  undecided / shown not to work (the three-way reading of TESTING_PROTOCOL 7.14), and "too few cases" under 5 episodes.
- 1975-2010 and 2011-2026 shown side by side (neither is a clean test: the indicators were chosen in 2026). Outside
  checks: the same trigger on the UK, Germany, Japan, Canada and Australia where it rests on market prices; the sector
  panel for the borrowed-money situation.
- Trial log of every situation, version and target; nothing dropped after a result.

### 3.4 Time machine (replay)

- A date picker: the board, the situations that were on, their odds and the plain summary AS OF any month-end since
  1975, computed only from data known then (indicators not yet scorable are greyed), with "what happened next" revealed
  on request.
- Fixed stops at the big episodes (the 14 already on the site, plus later ones), and for each big fall of each target:
  which situations were on before the top, which came late, which never came.

### 3.5 Moves and the monitor portfolio

- Each situation carries one pre-set move, fixed at registration from the mechanism and the same size for all (20% of
  the portfolio; all moves together at most 60%): e.g. credit squeeze: tech and small caps into T-bills; rate shock:
  long bonds into T-bills and part of stocks into T-bills; fuel shock: consumer and transport stocks into energy;
  washout: back to the full stock weight.
- Menu: US stocks, the 11 sector funds, small caps, non-US developed, emerging markets, Treasuries (short, 7-10 year,
  20 year+), T-bills, gold, broad commodities. Long only, no leverage, monthly changes, costs by era.
- Monitor portfolio = the baseline (choice 1) plus the active moves. Replayed from 1975; before a fund existed its
  index or an industry stand-in is used and those years are marked as not investable (sector funds start in 1998).
  Recorded live from launch in its own ledger and compared with the baseline only. Macro Compass 5.0.2's tuned rule is
  kept as a frozen comparison line, labelled so.

### 3.6 Write-up

- Monthly (after the month-end data, about the 5th) plus Saturday "what changed" lines made by script.
- Order fixed by rule: situations that are on; situations close to switching on; opportunities; moves; what would
  change the picture. For each: the mechanism in two sentences with its quotes, one chart, the record in one line
  ("on N times since 1975: the target fell in H; usual rate U; false alarms F"), the move.
- Written by Opus inside GitHub in a clean folder from a fixed pack and brief. Every number is filled from data. It
  may not add a call, or a claim without an indicator behind it. Script check, then a separate Opus check; if either
  fails, the page shows the script's plain sentences. Model id logged.
- Forward-view box (addition C), kept visibly apart from the tested part and labelled "judgement, scored live, no
  history": 2-3 scenarios for the next 12-18 months, each with a probability, what the market prices against what the
  scenario expects, what would prove it wrong, and the assets it would hit. Built from the 50 analyst questions of the
  five investor cards (docs/research/fable/CARD_1.4_*.md section 5), answered as probabilities at 4, 13 and 52 weeks.
  Logged in monitor-record before the month starts; Brier scores against the usual rate and against trend
  continuation; checkpoint 200 resolved answers. It never changes a move or the monitor portfolio.
- Later, optional: a "what investors in the library say now" box with dated quotes (needs new transcripts each month).

### 3.7 Live scoring

- Ledger monitor-record, appended every Saturday before the week starts: scores, situation states, the stated odds per
  target and horizon (from the as-of record, shrunk toward the usual rate), moves, portfolio weights.
- Scored as they come due: hits and false alarms per situation; Brier score of the odds against the usual rate
  (TESTING_PROTOCOL 7.10 item 6: checkpoints every 200 resolved forecasts); monitor portfolio against its baseline.

### 3.8 Behaving as expected? (addition D)

- Weekly, for every situation that is on: are its targets moving the way the situation says (relative to the market
  and to their own volatility since the switch-on)? Three states: responding / not yet / going the wrong way (beyond
  one standard deviation of the target since switch-on). Shown on the page and in the write-up.
- Replayed in the history test as a reported line: in past episodes, did "going the wrong way" in the first 4-8 weeks
  mean the episode ended without a hit more often than usual? It does not switch moves off unless that is registered
  later as a new version through the rule-change procedure.

## 4. Strategy record

- Ten lines, each with its own return: the book, the base book, trend, carry, value and economic trend alone (own
  costs, own 10% risk: the definitions of the frozen record), and the four watch-list rules.
- Official monthly returns from the monthly run (4th, fallback 10th), appended to the ledger with the positions.
  Check before a month counts: each line against the frozen record for 2011-01..2026-09. A month that fails a check is
  recorded as "held, not verified" with the reason and corrected by a registered restatement, never skipped silently.
- Weekly estimate every Saturday from free daily prices (share of risk covered shown; carry income left out); the
  official figure replaces it each month, with the gap shown once.
- Health flags (WORKFLOW W5): data missing or stale, signals arriving, live results against the registered bands, each
  rule's own stop conditions.
- Data entries to register with step 1: the UK and euro 3-month rate replacement (deadline 2027-01, TESTING_PROTOCOL
  7.10 item 2) and the gap fill from daily files (tested in repairs v2).
- Pages: one screen each. What it does; the tools it uses ("futures-style, long and short, with leverage; not built
  for funds"); scoreboard (this week*, month so far*, last month, since going live, last 12 months, 2011-26); one
  chart; holdings by market; health flags. Details collapsed. No macro commentary, no fund advice.
- Options: none, and none planned. If wanted later it is a new research line that needs option data.

## 5. Data

1. Free and already fetched (about 840 series): FRED and first-published vintages, Yahoo, Ken French industries, Cboe,
   EIA, AQR, the Fed's bond premium, NY Fed, OECD, Dallas Fed.
2. Free, to add: Philadelphia Fed real-time data; SEC company facts for capital spending and debt of the large tech
   companies (2009+); FINRA margin debt; fund flows; Treasury auctions.
3. From the user, as small one-time LSEG files (the exact list comes after step 2 shows the holes; Bloomberg only if
   LSEG lacks a series): (a) high-yield and investment-grade spreads by rating from 1996, a loan index, default-swap
   indexes, bond volatility; (b) forward earnings and price-to-earnings for the S&P 500 and its sectors; (c) the ISM
   surveys; (d) China credit and surveys, emerging-market bond spreads.
4. WRDS (statistics only, as now): capital spending and borrowing by industry from company accounts (the borrowed-money
   situation, back to the 1970s); bond spreads by sector from TRACE (2002+); the weight of the ten largest stocks.
5. Licensed data stays on the PC. History tables are statistics and allowed today. Showing a licensed indicator on the
   live board, as rank and on/off only and shipped encrypted, needs choice 2.

6. Option data (for groups A and B; what is free, what is paid; checked 2026-12-06):
   - Free now: Cboe index histories (VIX, VIX9D, VIX3M, VVIX, SKEW, put/call ratios); SqueezeMetrics public S&P 500
     DIX and gamma (GEX) chart with a CSV download (vendor model, 2011+); OCC daily volume and open interest totals.
   - Already licensed, to probe in one small file each: LSEG (index option implied volatility and skew, put/call, open
     interest; history depth unknown) and Bloomberg on campus (implied volatility by strike and maturity for indexes,
     roughly 2005+).
   - Ask the UBC library: OptionMetrics IvyDB on WRDS (full US option history from 1996, the academic standard; not in
     the current subscription).
   - Paid, the true "flow" data: Cboe DataShop Open-Close Volume Summary (each day's buy/sell and open/close volume by
     customer, professional, broker-dealer and market maker; Cboe C1 from 2005, other Cboe exchanges from 2018;
     price on request, 50% academic discount with a $500 minimum); options trade data from Massive (Starter $29 to
     Advanced $199 a month; trades from June 2014, quotes from March 2022) or ThetaData ($40-160 a month, 6-14 years);
     SqueezeMetrics full history and API ($720 a month); SpotGamma and similar sell ready-made dealer estimates.
   - Recommendation: start with the free set (enough for the priced-in and stress legs from 1990); ask the library about
     OptionMetrics; buy Cboe Open-Close (C1, from 2005, with the academic discount) only if step 3 shows the free
     dealer-gamma estimate matters.

## 6. Build order

Every step: registration first, Opus builder, independent Opus check, switch on, the user looks.

| Step | What | The user sees |
|---|---|---|
| 0 | Register both tracks (gm/CHANGES.md for the strategy record; MONITOR_PROTOCOL.md and macro/CHANGES.md for the monitor) | nothing yet |
| 1 | Strategy record: ten lines, monthly official and weekly estimated returns, health flags, simple pages, the two data entries | strategy pages with live returns |
| 2 | Monitor board: real-time classes, history repair, new indicators incl. the priced-in (A) and positioning and flows (B) groups, weekly refresh, time machine (no outcome tables, no AI). Runs in parallel with step 1: the two share nothing | the board today and at any past date |
| 3 | Situations with their priced-in legs (A): draft list from the library -> the user strikes or adds -> registered -> history test incl. the behaving-as-expected line (D) -> check | each situation with its full record |
| 4 | Moves, monitor portfolio replay, live ledger and scoring, weekly behaving-as-expected check (D) | what to shift, and how shifting would have done |
| 5 | Monthly write-up, forward-view box (C), Saturday lines | the story on the home page |

The user's part: the choices below now; the situation list at step 3; the LSEG files after step 2 (now also the
priced-in and option probes); the library question on OptionMetrics.
Rough cost: about 4-5M Opus tokens over the five steps (builder plus checker each), then about 0.4M a month for the
write-up, the forward-view box and their check. Everything scheduled runs on free GitHub minutes.

## 7. What to expect

- The history test will most likely show that warnings are right more often than chance, with many false alarms, and
  that some have not worked. Our own earlier tests point that way (1 of 690 investor rules survived as a portfolio
  cut; the tuned rule's edge was not significant; investors' recorded direction calls were about at the usual rate).
  The monitor's worth is to know which risks are high, how such readings ended before, and what they hit. It will not
  call tops.
- Big falls are few (about a dozen 15%+ S&P 500 falls since 1975), so every hit rate comes with a wide band, shown.
- Hindsight cannot be taken out of a design made in 2026. The live record and the checks on other countries are the
  only clean evidence, and the live record builds slowly.

## 8. Choices (defaults first)

1. Baseline for the moves: 60% stocks and 40% bonds | all stocks | the user's own mix.
2. Licensed indicators on the password site as rank and on/off: no, free data only on the site | yes.
3. Monthly write-up: AI with checks | script sentences only.

## 9. User's go (2026-12-06)

"let's use a combination of cboe and LSEG for now, execute the build for the rest."
- Option data = free Cboe index files (fetched in GitHub Actions) + LSEG on the user's PC (small refreshed workbooks).
  No paid feed. OptionMetrics question to the library stays open.
- Follows from it for choice 2: LSEG-derived readings may reach the password site only as fifth-buckets (1-5) and
  on/off flags computed on the PC, never values (same rule as the MSCI masking of 2026-12-03); raw LSEG values never
  leave the PC; the repo is public.
- Choices 1 and 3 stay at their defaults (60/40 baseline; AI write-up with checks).
- Build order as section 6; steps 1 and 2 in parallel; step 3 stops once for the user's situation list.
