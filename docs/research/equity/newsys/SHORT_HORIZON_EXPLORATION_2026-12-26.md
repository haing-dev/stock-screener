# Shorter-horizon strategies (3 to 6 months): exploration

26 December 2026. Written by the lead. **Exploration only: nothing here is registered, built or run.** It answers the
user's question of the same day: the list's record needs a year or more, so is there a shorter-term strategy to set
up beside it, for technology, biotech and infrastructure?

## 1. The answer in one paragraph

Yes, but not as a faster stock list. What can be known in months is whether we **foresee events**: next quarter's
sales and margins, a trial result, an FDA decision, a monthly industry figure. Each is a dated yes-or-no question a
script can score, and there are hundreds of them a quarter, so skill shows after two quarters instead of two years.
The plain "react to news" strategies no longer pay in liquid stocks, and markets now publish their own odds for many
of these events. So the design is a **forecast ledger for the three sectors, scored against the market's odds where
a market exists**, with a small paper book that acts only where our odds differ from the market's. Three tracks are
proposed; the first costs almost nothing because the registered system already produces its forecasts.

## 2. Why a shorter horizon can be judged sooner

How soon a strategy can be judged depends on how many separate, scoreable calls it makes, not on how long it holds.

| | Calls that settle per quarter | First batch settles | A first reading |
|---|---|---|---|
| The desk's 40-name list (registered) | 3 monthly returns, all moving together | February 2027 | January 2028 |
| Track 1: results board | about 280 (164 companies, sales and margin) | end of March 2027 | end of June 2027 (about 560) |
| Track 2: biotech catalyst ledger | to be counted; likely 40 to 80 | about 3 months after its start | 2 to 3 quarters after its start |
| Track 3: chain board | about 90 (30 dated questions a month) | 1 month after its start | mid-2027 |

With 280 yes-or-no outcomes a hit rate is known to about 3 points either way. One quarter shows whether the
forecasts beat the usual rate; two or three show whether they beat a plain rule and the market's odds.

## 3. What the evidence says (looked up on 26 December 2026)

1. **Reacting to published results no longer pays in liquid stocks.** Drift after earnings has been absent in
   large stocks since about 2006 (Martineau, "Rest in Peace Post-Earnings Announcement Drift", 2022); later papers
   find a remainder only with new text measures or in the smallest stocks. Following a company's customers ("customer
   momentum") earned about 1.2% a month in the original sample; weighted by company size it earned nothing significant
   in the recent sample, and the factor lost money in 2005-2018.
2. **AI forecasters are now about as good as the best human forecasters on general questions** with horizons of 7 to
   180 days. ForecastBench put superforecasters at a Brier score of 0.096 against 0.121 for the public, projected
   parity for the best models in late 2026, and has since reported several systems that cannot be told apart from
   superforecasters. That is skill at forecasting, not proof of an edge over prices.
3. **There is no reliable published proof that an AI foresees company results better than analysts.** The best-known
   paper (Kim, Muhn and Nikolaev, 2024) was withdrawn after a co-author found inconsistencies. Our own pilot
   (23 December) found the judge's business forecasts ranked results well (0.33 to 0.49) but no better than a
   figures-only run.
4. **Markets now quote odds for exactly these events.** Polymarket has listed "will X beat quarterly earnings"
   markets since September 2025, and a 2026 paper finds their prices more accurate than analysts. Kalshi started
   markets on trial outcomes and FDA decisions in July 2026. Many are thinly traded. They give us what the project
   has lacked: a free measure of what is already expected.
5. **Biotech prices move before results.** In a 1990s sample, shares of products that went on to succeed in Phase III
   rose 27% in the 120 days before the announcement and those that failed fell 4%. So the price path before an event
   carries information, and the odds are where specialists earn.
6. **Lead data is public and monthly.** Every company listed in Taiwan must publish its monthly sales by the 10th of
   the next month (AI server makers reported October 2026 sales up 46% to 137% on the year). ERCOT publishes its
   queue of large electricity users monthly (445.8 GW requested by 2033, as of April 2026). The EIA publishes planned
   and added generators monthly (form 860M).
7. **Count of biotech events.** ClinicalTrials.gov lists 412 Phase 3 and 756 Phase 2 (combined phases included)
   industry trials worldwide that are still running and reach their primary completion date between January and June 2027. Only a part belongs to
   US-listed small and mid-sized companies; that part has to be counted before anything is promised.
8. **Our own record.** The one test that passed its bar is specialists' new purchases, pooled over sectors (+2.8% a
   year over similar stocks). The crash triage's warnings held on its own sample (Avoid: 59 points behind the biotech
   index over 12 months). AI stock-return calls pointed the wrong way in the pilot. The macro views' replay left
   every view undecided.

## 4. Three candidate tracks

Each is its own track with its own registration, written before its first forecast. None changes the registered
desk system, its frozen texts or its weights. Scripts settle and score every question; AI only reads and gives odds.

### Track 1: results board (technology first, an infrastructure list second)

- **What it foresees:** for each company, whether next quarter's sales growth speeds up and whether its operating
  margin rises. Horizon 1 to 3 months.
- **What exists:** everything. The judge, the figures-only shadow and the name-only shadow already give these two
  chances for each company (the judge and the figures shadow where there is a full pack), renewed when its pack
  changes, and registration 22.17 already fixes how they are settled. They are printed only in the yearly note.
- **What is new:** a quarterly scoreboard of the same records (hit rate and Brier score for each seat against the
  usual rate and against each other; the return-based chance stays out until its time). One row in the change log,
  because the records move nothing.
- **Second step:** for the companies that have an earnings market, one more question, "beats the estimate", scored
  against the market's price on the same day. And the same board for a list of power, grid and data-centre builders
  with one more question: does the order backlog grow.
- **AI cost:** none for the board; about 0.1 to 0.4M tokens a quarter for the second step.
- **When we know:** first scores at the end of March 2027, a reading at the end of June.
- **Main risk:** the pilot's answer repeats: the AI ranks results no better than plain figures. That would be known
  by June, and it would be worth knowing before a year of judgment rounds is paid for.

### Track 2: biotech catalyst ledger

- **What it foresees:** for each dated trial result and FDA decision of a US-listed company, the chance of success.
  Horizon 1 to 6 months.
- **Data, all free:** ClinicalTrials.gov (trial designs and completion dates), company filings (decision dates,
  topline announcements), FDA approvals, the crash triage's universe and prices.
- **Benchmarks:** the usual success rate for that phase and field; Kalshi's price where a market exists; the share
  price's own run-up.
- **Paper rules, fixed in advance:** a run-up book (enter 60 trading days before the window, leave 3 days before, no
  result risk) and an odds book (hold through the event only when our odds beat the benchmark by 15 points).
- **What exists:** the crash triage, the biotech desk design of November (its odds ledger is this track), the fund
  tracker's specialist purchases, 431 healthcare transcripts.
- **Build:** the largest of the three: an event calendar that knows what was known on each day, then the forecast
  round. About three build rounds with checks.
- **AI cost:** about 0.4 to 0.5M tokens a month (a pack of 10 to 15 thousand tokens for each event, two seats).
- **When we know:** two to three quarters after the start.
- **Main risks:** dates slip and many are vague ("first half"), so a share of questions will not settle on time;
  small companies' events are the hardest to trade.

### Track 3: chain board (AI hardware and power build-out)

- **What it foresees:** monthly and quarterly industry figures, as dated yes-or-no questions at 4 and 13 weeks:
  Taiwan monthly sales by group (foundry, server makers, cooling, test), large users connected in Texas, generators
  added, data-centre construction, capital spending plans of the largest buyers.
- **Use:** a monthly read on the site of where the build-out stands, and a scripted input to Track 1 (a company's
  suppliers and customers report before it does).
- **What exists:** the forecast machine built for the macro questions (a frozen questions file, one dated sheet, AI
  analysts without tools, script scoring) can be reused with a second questions file. That is a build, not a switch.
- **Build:** medium: data fetchers for four or five public sources and a questions file with a script for each.
- **AI cost:** about 0.1 to 0.3M tokens a month.
- **When we know:** mid-2027.
- **Main risk:** these figures are watched closely, so foreseeing them may already be in prices. The board is
  useful as a read even then; the paper book would show whether it pays.

## 5. What I would not set up

- A plain "buy after good results" or "follow the customer" strategy in liquid stocks: the evidence is that it stopped
  paying (section 3, point 1).
- AI calls on share prices over 3 to 6 months: wrong-way in our pilot, and not testable on the past.
- Timing sector funds from macro views: our own replay left every view undecided, and ten sector funds move together.

## 6. Default order

1. **Track 1's scoreboard now.** It needs no new AI call and gives the first hard number on foresight by the end of
   March. By June it shows whether the AI judge foresees results better than plain figures do. It is a record only:
   by the registration it moves no weight.
2. **Track 2 next**, started after the first judgment round is in (10 January), so that the first scan keeps its
   builders. First step: count the datable events of US-listed companies for February to July, then register.
3. **Track 3 after that**, starting with the Taiwan and Texas series.
4. A paper book for each track from its first forecast, recorded but labelled "not yet read" until the forecasts
   themselves have been scored twice.

Nothing above starts without the user's word. The first scan (sealed before 29 January) keeps priority.

## 7. Open points

- Whether the earnings and FDA markets can be read by script from a runner (public endpoints, rate limits) and how
  many of our companies they cover. Thin markets are weak benchmarks.
- An estimate of what analysts expect is still missing for most companies (no LSEG access at present); company
  guidance from filings is the free stand-in.
- The infrastructure list needs a rule by industry code before it is used.
- The user's Opus and Sonnet allowance: January already carries about 6.3M tokens of judgment runs.

## Sources

- Martineau, Rest in Peace Post-Earnings Announcement Drift: https://cfr.ivo-welch.info/published/papers/martineau2021rest.pdf
- UCLA Anderson Review on the later debate: https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again
- Customer momentum after 2005: https://arxiv.org/pdf/2301.11394
- ForecastBench: https://arxiv.org/pdf/2409.19839 ; https://forecastingresearch.substack.com/p/ai-llm-forecasting-model-forecastbench-benchmark ; https://forecastingresearch.substack.com/p/ai-models-have-likely-reached-parity
- Kim, Muhn, Nikolaev (withdrawn): https://arxiv.org/abs/2407.17866v3
- Polymarket earnings markets: https://www.theblock.co/post/370819/polymarket-adds-company-earnings-forecasts ; paper: https://www.hhs.se/contentassets/fa9e2f0927584e4c8ba7b098a98ccf2a/financial_prediction_markets.pdf
- Kalshi trial and FDA markets: https://news.kalshi.com/p/kalshi-biotech-prediction-markets
- Biotech prices before announcements: https://pubmed.ncbi.nlm.nih.gov/10736971/
- Taiwan monthly sales: https://www.culpium.com/p/how-to-use-taiwan-monthly-data-to ; https://fourweekmba.com/ai-taiwans-ai-server-makers-post-october-sales-up-to-137/
- ERCOT monthly (April 2026): https://www.ercot.com/files/docs/2026/05/13/ERCOT-Monthly-April-2026-FINAL.pdf
- EIA form 860M: https://www.eia.gov/electricity/data/eia860m
- ClinicalTrials.gov, queried 26 December 2026 (industry sponsor, still running, primary completion 2027-01-01 to 2027-06-30).
- Our own record: REHEARSALS_2026-12-26.md, PILOT_RESULT_2026-12-23.md, FORWARD_PURCHASE_STUDY_RESULT_2026-12-25.md, SYSTEM_REGISTRATION_v1.md 22.17.

## In plain terms

A stock list takes years to judge because it gives one noisy number a month. Forecasts of events give hundreds of
clear right-or-wrong answers a quarter, so we can know by mid-2027 whether we see the next three to six months better
than the market does. The cheapest first step is to score the forecasts the system already makes; the richest new
field is biotech events; the chain board gives a monthly picture of the AI and power build-out. Seeing ahead only
pays where it differs from what the market already expects, so every forecast is scored against the market's own
odds wherever those exist.
