# Macro dashboard and simple strategy pages: plan v0.1

2026-12-04. DESIGN ONLY: nothing registered, built or run. Waits for the user's go.

SUPERSEDED the same day by plan v1.0, docs/research/monitor/MONITOR_AND_STRATEGY_PLAN_v1.0_2026-12-04.md (the user
restated the two purposes: a back-testable situational monitor for a normal investor, and a strategy paper portfolio
that runs and is recorded on its own). Kept for the record.

User's request (2026-12-04): "keep a very simple version of each page for each strategy that still tracks live
weekly/monthly performance ... the main page should be dashboard that gives macroeconomic insights, with clear thesis
and supporting charts with metrics ... and recommendation of what we should long/short ... the purpose of the dashboard
is to give a view and commentary/analysis, separate from alpha generation of each strategy page."

## 1. Site after the change

Navigation: Dashboard (home) | Book | Trend | Carry | Value | Economic trend. The white papers, episodes, technical
record and full position lists stay, one click down on each page. Unchanged: the book's rules (frozen), the spent
holdout, the monthly paper portfolio (gm_live), the Macro Compass site (paused), the stock-screener site (not touched).

## 2. Strategy pages (one layout for Book, Trend, Carry, Value, Economic trend)

```
Trend: buys what has been rising, sells what has been falling, in 61 markets
 This week*  Month so far*  Last month  Since live start  Last 12 months  Test years 2011-26
 (each with the S&P 500 beside it)
 [chart: $100 grown | Live | 1y | 5y | All | S&P and cash beside | live part shaded]
 Holding now: top 5 long, top 5 short (ETF, size, change since last month)
 > How it works   > What we found   > All positions
 * estimate from daily prices; the official figure comes once a month
```

- Numbers: each rule ALONE after its own costs (definition of the frozen record gm/site_data/series.csv); the Book page
  = the whole book after costs; "$100 grown" adds cash, as now.
- Official monthly: the monthly run (4th, fallback 10th) also computes the book's and each rule's return for every new
  month and appends them to the ledger (restatements as now). Gate to register: 2011-01..2026-09 against series.csv,
  correlation >= 0.99 per line (the book passes today at 0.996). Live returns start with October 2026.
- Weekly estimate: a new Saturday job marks the month's positions (rule alone) with free daily returns (gm/daily.py
  sources: Fed H.10 currencies, central-bank yields, Yahoo indexes and futures; ETFs for the 14 stock markets) from the
  trade day (close of the next NYSE day after month-end). The page shows the share of risk covered; carry and roll
  income are left out. When the official month arrives, estimate and official are shown side by side once.

## 3. Dashboard (home)

```
December 2026 | indicators say: <stage>, <inflation>, <stress>     data to <Fri> | note <date>
Thesis: 3-4 sentences, the story now
Our calls (5-8): ETF | long/short | size 1-3 | why (links to its chart) | rules hold (same / opposite / none)
                 | exit if | since | result so far
Evidence: 3-5 cards = one claim + one chart (10 years, its lines, today) + 2-3 numbers (now, 3-month change, rank vs
          history) + the strongest reading against it
What would change our mind: 3-5 triggers with today's distance to each
The whole board: 43 indicator tiles in 6 groups (growth, market health, inflation, market stress, money and rates,
          froth), coloured by their own lines; country table (about 15 economies x growth, inflation, policy,
          currency, stocks, bonds trend) taken from the book's own readings
Rules on watch: the watch-list rules (card 2 R1, card 3 R2 = card 4 R5, card 4 R1), on or off, what they would hold;
          not traded
Record: every past note, its calls and results; the view against the rules in the same ETFs, the S&P 500 and cash;
          forecast hit rate and Brier score; "too early to judge" until the checkpoint
```

- Regime label = the Macro Compass dials (macro/engine.py state_table), shown as a label, not a forecast.
- The country table is the bridge between the story and the rules: the same readings the rules trade on (economic-trend
  themes infl / trade / monetary / risk, trend r12, carry ranks).

## 4. Data and timing

| What | Source | When | Made by |
|---|---|---|---|
| Indicators, charts, colours, country table, watch-list states, "what changed this week" lines | free FRED / Yahoo / OECD (macro/ fetch, gm/ panel) | Saturday | script |
| Weekly marks (strategies and the view) | free daily prices | Saturday | script |
| Official monthly returns, book positions | gm_live | 4th (10th fallback) | script |
| Thesis, claims, calls, triggers, forecasts | the input pack | after the monthly run (about the 5th) | Opus writer, script check, separate Opus checker |

No licensed values (LSEG, Bloomberg, MSCI) anywhere on the site or in the repo.

## 5. Analyst layer (step 3)

- Runs inside GitHub (Claude Code with the CLAUDE_CODE_OAUTH_TOKEN secret; tested 2026-11-01 with Opus) in a clean
  folder: the analyst sees only the input pack and a fixed brief, not the project's research notes. The exact input
  is stored with the output.
- Input pack: the whole board with history to date, the book's positions (by rule, in ETFs), watch-list states, the
  previous notes, calls and results.
- Output (JSON): regime line; thesis; 3-5 claims, each citing indicator ids; 5-8 calls (instrument from the fixed menu,
  direction, size 1-3, horizon 1-6 months, reason citing at least one indicator, the rules' stance, exit trigger as a
  mechanical condition); 3-5 triggers; 3-5 dated forecasts with probabilities, resolvable by rule.
- Checks: every number is a token filled from data (as gm_site/paper.py does now). A script refuses the note if a
  token fails, a call cites nothing, a stated rules' stance is wrong, an instrument is off the menu or sizes break the
  limits. Then a separate Opus checker reads pack and note and flags unsupported claims. One revision; if it still
  fails, the site keeps last month's note marked "late".
- Ledger: append-only branch gm-view-record, written before outcomes (commit time = proof of when each call was made);
  encrypted if choice 3 stays at its default.
- Scoring, frozen before the first call: paper portfolio in ETFs (adjusted closes); entry at the close of the next NYSE
  day after publication; exit at the next close after its trigger (applied by the weekly job) or at the next note;
  scaled so the whole view runs at 10% risk a year like the book (60-day ETF volatility); costs 0.05% per trade, short
  fee 0.5% a year. Compared with the rules translated into the same ETFs by the same method, the S&P 500 and cash.
  Forecasts: Brier score against the base rate. Checkpoint for any judgement: 36 monthly notes; before that "too early".

## 6. Where this could mislead, and what is done about it

1. The view cannot be backtested: the AI knows 2011-2026. Its record starts at launch and needs about 3 years of
   monthly calls before it says anything. Until then it is labelled "commentary, untested".
2. The view never changes the book. The book stays the tested thing; disagreements are shown and both are scored.
3. Stories invite cherry-picking: the indicator set is fixed and shown in full (for and against), the inputs are
   stored, the numbers are checked by code.
4. Macro Compass's lines were set using data through 2026: shown as descriptions, never as proof that they predict.
5. The indicators are US-heavy while the book is global: the country table uses the book's own monthly readings
   (with publication lags).
6. Weekly figures are estimates (no carry or roll income; some markets lack free daily prices; coverage shown).
7. Sector calls are new and untested (the rules hold no sectors): allowed in the view only, and scored.
8. The repo is public: anything stored there is public. Default: store the view's notes and ledger encrypted.

## 7. Build order (each step: register in gm/CHANGES.md, Opus builder, independent Opus check, switch on, user looks)

1. Strategy pages and live monthly / weekly performance.
2. Dashboard data layer and the board, no AI text.
3. Analyst layer: scoring registered before the first call; writer and checker; first note right after the check.

Running cost after step 3: one Opus writer and one Opus checker a month on the user's subscription (rough guess
0.2-0.4M tokens a month); everything else runs on free GitHub minutes (public repo).

## 8. Choices (defaults first)

1. Thesis writer: AI monthly with checks | mechanical sentences only.
2. Call menu: the 61 markets plus the 11 US sector ETFs | the 61 markets only.
3. View records in the public repo: encrypted | plain.
