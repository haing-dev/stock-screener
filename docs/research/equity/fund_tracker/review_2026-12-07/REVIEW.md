# Fund Tracker: review of the logic and the code (2026-12-07)

User's question: "review the whole foundational logic and code base of this fund tracker project. see if a top tier
fund manager would look at collecting other investors' intelligence on their position this way, and what would you
do to improve it".

Scope: crash-triage `pipeline/funds.py` (849 lines), `pipeline/build_fundsite.py`, `fundsite/` (page and Worker),
workflows `funds.yml` / `fundsite.yml`, the seven books' data as built 2026-12-07 17:26-17:30 UTC (crash-triage
dd5fb82e); stock-screener registrations (biotech, resources, sector, generalists), the WRDS candidate modules
(eq_bhf, eq_rhf, eq_shf) and the audit of 2026-12-03 (biotech tab only).
Method: full code read; five check scripts in this folder on the live public data (`output.txt` = their output;
run with `CRASH_TRIAGE=<crash-triage clone> FUNDS_BOOK=<book> python3 <script>`). Public data only.
NOTHING on the site or in the code was changed. No strategy was tested here; every number below describes the
page as it stands.

## 1. Verdict

Would a top manager gather intelligence on other investors' positions this way? No. They do read each other's
filings, but not like this.

- The tracker is a careful copy of the retail method (HedgeFollow): rank funds on the past 5 years of a copied
  top-20, then list what the winners bought. It was registered as "descriptive ranking, not evidence for any
  strategy", yet the page presents ranks and "funds buying" counts as if they were intelligence.
- A top manager would not rank on trailing return (it does not repeat), would not count buyers (crowding is a risk,
  not a signal), would not wait for the 13F when faster filings exist, and would not trust any of it before a test.
- The current build also has data errors that the 3 December audit could not see, because the six newer tabs were
  added after it: the number-one fund in two tabs is number one because of a price error, and more than half of the
  shown funds are ranked with part of their portfolio missing.

What is worth keeping: the biotech tab (clean prices, specialists whose 13F is their book), the concentrated
positions table with "also owned by", the filing mechanics, the daily automation.

## 2. What is sound

- Method is written down, registered before the first run, and matches HedgeFollow and WRDS on biotech (median gap
  0.03 to 1.0 point a quarter).
- Weights from the previous quarter end (no hindsight inside a quarter); options left out; restated filings replace
  the original; CUSIP changes and share classes merged; splits handled; "x of n have filed" during filing weeks.
- Specialists judged against their own sector, not only the S&P 500.
- Limits are stated in the registration (45 days late, long positions only, no shorts, cash or options).
- Biotech prices come from the screener's own checked price files: 96% of top-20 position-quarters priced.

## 3. Foundational logic: where it departs from how a top manager works

| | What a top manager does | What the tracker does | Gap |
|---|---|---|---|
| 1 Purpose | Three separate jobs: a lead list to research; reading the shareholder list of a company already being studied; a crowding and exit-risk map of the own book | One leaderboard | The page answers "who did best", which is none of the three |
| 2 Whom to follow | A short hand-picked list, chosen on how they invest: specialist, concentrated, slow, the 13F is the main book | Whoever had the best copied top-20 return in the last 20 quarters and beat the sector fund in 3 of 5 years | Chosen on the outcome. Tech and generalist candidates were also picked on WRDS for having beaten the market in the same years, so they pass by construction |
| 3 Does past rank mean anything | Assumes it does not until shown | Rank tags (1st to 5th) on every table | The project's own scorecard (2026-11-18): rank in one 5-year block against the next +0.14 and -0.05; "what repeats is being extreme, which is risk-taking, not skill" |
| 4 What counts as a signal | A new, large position for that fund; a large add into weakness; an exit by a long-term holder. Many funds in one name = crowding, a risk | "Accumulated": any stock where 2+ funds raised their share count by more than 0.5%, sorted by number of funds | 42% of the buyer entries on today's tables are positions under 1% of the fund's book; 14% are "adds" where the weight in the portfolio fell (section 4.5) |
| 5 Market buy or deal | Separates buying in the market from taking part in an offering or an IPO of a private holding | No distinction | Biotech today: at least 8 of the 33 universe names on the list had an IPO or a priced offering in the quarter |
| 6 Speed | 13D / 13G (5 business days for activist and passive holders, 45 days after the quarter for institutions) and Form 4 (2 business days, also for funds above 10%) first; the 13F is the slow backstop | 13F only: 6 to 19 weeks old when read | In biotech the large specialists are often above 5% or 10% of a company: their biggest bets are visible within days, and the tracker does not read those filings |
| 7 Is the 13F the fund | Checks: long-only or hedged, turnover, how much of the firm the 13F covers | Same method for every filer | Shown funds range from 0% to 46% of the book gone by the next 13F; one is 68% credit funds, one has 3 positions, one is 69% a company its manager controls (4.4) |
| 8 Evidence | Tests on past filings, from the day after filing, before relying on it | None. The tables have never been tested | The sister system does better: crash-triage's own "top performer owners" (fit.py) ranks point in time, by conviction-weighted hit rate shrunk toward the average, and was tested on a later period |
| 9 Use | Feeds the manager's own research on the company | Stand-alone site | Not connected to the triage pages, where the same repo already holds each company's financings and specialist owners |

Published research points the same way but is mixed: managers' few highest-conviction positions carry the
outperformance and the rest of the book does not (Cohen, Polk and Silli, "Best Ideas": about 2.8 to 4.5 points a
year); positions that funds ask the SEC to keep confidential while they build them do better for up to 12 months
(Agarwal, Jiang, Tang and Yang, Journal of Finance 2013). Other work finds hedge funds' best ideas no better than
the rest. That is why the claim needs its own test here (section 5, part 4).

## 4. Data and code findings (checked on the live data)

### 4.1 Wrong number one in two tabs: stale prices
`close_on()` (funds.py line 404) returns the last close on or before a date with no age limit, and `_series()`
(line 394) reads the price vendor's file as it comes. Where the vendor joins two different securities under one
ticker with a long gap, the gap is read as a return.

| Ticker | Gap in the file | Read as | Effect |
|---|---|---|---|
| DBD (Diebold Nixdorf, old shares to new shares after bankruptcy) | 2023-07-28 to 2024-07-26, $0.08 to $43.68 | +55,725% in Q3 2024 | Glendon Capital: +4,804% that quarter, 161.9% a year, shown number 1 of Special situations. Without the row: 21.5% a year |
| SLSR | 2022-07-12 to 2025-02-24, $0.10 to $3.59 | +3,290% in Q1 2025 | L1 Capital: 39.6% a year, shown number 1 of Mining & materials. Without the row: 26.3%, third |
| CCC (ticker reused) | 2021-09-20 to 2025-10-24 | -66% in Q4 2025, 0% before | Shannon River (Tech 7th) 27.0 -> 27.4%; PointState (Generalists 15th) 18.0 -> 18.6% |

57 top-20 rows use a start price more than 7 days old. The screener's own price loader (`common.closes`) has a
guard against such jumps; the fund tracker's loader for other tickers has none. The file for CCC also holds single
days at -99% and +7,967%.

### 4.2 Funds ranked with part of the portfolio missing
A holding without a price is dropped and the rest re-weighted (`fund_returns`, line 534). There is no minimum.

| Tab | Top-20 position-quarters without a price | Shown funds with a quarter under 80% priced |
|---|---|---|
| Biotech | 3.7% | 2 of 9 |
| Tech & AI | 7.7% | 5 of 9 |
| Mining & materials | 13.1% | 2 of 4 |
| Energy | 13.1% | (none shown) |
| Generalists | 15.4% | 14 of 25 |
| Financials | 17.9% | 0 of 2 |
| Special situations | 31.1% | 10 of 12 |

33 of the 61 shown funds have at least one quarter with under 80% of the top-20 value priced; 20 are under 90% in
the median quarter. Examples: Glendon's largest position (Frontier, 53% of its top 20) has no price; Magnetar's
return is one stock (CoreWeave, 72% of the priced top 20; without that quarter's position its 5 years are -8.8% a
year); King Street's lowest quarter is 16% priced.

Why prices are missing (`why_unpriced.py`):
- Retired CUSIPs. The CUSIP is mapped to a ticker with today's OpenFIGI answer (`security`, line 352). A company
  that was bought, merged, renamed or re-domiciled no longer maps, so its whole history drops out: Marathon Oil,
  Magellan, EnLink, Pioneer, Activision, VMware, US Steel, Kellanova, Juniper, and also Exxon Mobil (41
  fund-quarters in the Energy tab; the name fallback fails because the SEC list now says "ExxonMobil Holdings
  Corp"). Takeover targets are dropped exactly when they pay off; for merger and distressed funds they are the
  portfolio.
- Still loading. 6% of position-quarters in Generalists and Financials, 4% in Special situations and 2% in Tech
  have a ticker but no price fetched yet (one shared daily budget). The tabs are ranked and published anyway.
- No vendor series (delisted tickers).

### 4.3 Price return only
Stocks and benchmarks are price-only. That is fair in biotech. In Energy it works against pipeline and
partnership funds, whose holdings pay far more than XLE. The Energy tab shows no fund: three candidates beat both
XLE and SPY over 5 years (26.4%, 22.3%, 19.4% a year against 18.7%) and fail only "ahead in 3 of 5 years" at 2
of 5. With Exxon and every acquired company unpriced and distributions left out, that empty tab cannot be trusted.
The "3 of 5" rule is also close to a coin flip: a fund with no skill passes it half the time, and a fund with the
best 5-year number can fail it (Atreides in Tech: 28% a year, not shown).

### 4.4 Peer groups are not clean
- Financials number 1 (QVT): 55% of the 13F is Roivant, a drug company.
- Tech number 3 (Peconic): 5 positions, 96% in three infrastructure contractors.
- Generalists number 1 (Tontine): 69% in one company that Tontine controls (IES Holdings).
- Special situations number 7 (King Street): 68% in credit funds (HYG, BKLN, USHY). Number 9 (Cevian): 3 positions.
- Mining number 2 (Helikon): holds a drug developer, an airport operator and a betting company among its largest.
- 7 of the 61 shown funds have one position at 40% or more of the top 20 in the median quarter.
- Special situations as a whole: for activist, distressed and merger funds the 13F long list is a small and
  hedged part of the book. A copied top-20 return is not their record.

### 4.5 The accumulation table counts funds, not conviction
`build()` lines 791-805: a fund is a "buyer" when its share count rose by more than 0.5%; rows are sorted by number
of buyers. On today's tables (387 buyer entries): 162 (42%) are positions under 1% of the fund's book; 54 (14%) are
"adds" where the position's weight in the portfolio fell. Special situations lists stocks "bought by 3 funds" where
each holds 0.0% of its book. Generalists lists IES Holdings with Tontine at 68.5%. "New holdings" amendments
(positions disclosed late after confidential treatment) are ignored (lines 198-201).

### 4.6 Code and operations
- No tests for funds.py in crash-triage (the WRDS modules have smoke tests; the public pipeline that produces the
  page has none). No build check: a fund at 162% a year or a quarter at +4,804% is published without a warning.
  `funds.yml` starts the site deploy even when a book failed (`if: always()`).
- One 849-line file; configuration through an environment variable and module globals (`LAST_Q`); rows as
  positional lists (`r[3]` = value, `r[4]` = shares); identity, prices, returns and tables in one pass.
- Identity relies on today's mapping and an exact-name fallback; no dated security list.
- The password protects nothing: every `funds.json` is committed to the public repository.
- Candidate lists and removal lists come from WRDS screens and name filers in the public repositories. CLAUDE.md
  (2026-12-03) says reports that name filers stay off the repo. Low risk (names only, no figures), but it is
  inconsistent; a public-data screen would end the question (part 6).

## 5. What I would do, in order

Part 1. Make today's page correct (fixes, no new idea)
1. Price guards: a price more than 7 days old is not a price (a security that stopped trading keeps its last close
   for the END of that quarter only); vendor files are cut at any gap over 30 days and at one-day moves of 10 times
   that no split explains; a position-quarter above +400% is held for review.
2. Coverage rule: a fund is ranked only when at least 90% of its top-20 value is priced in every quarter;
   otherwise "cannot be ranked from public data". A tab is published only when its prices have loaded.
3. Dated security list: keep each CUSIP-to-ticker answer with its date; map retired CUSIPs through the SEC's
   quarterly list of 13(f) securities and the issuer's company number; take prices of delisted stocks from a
   source that keeps them.
4. Dividends in, for stocks and benchmarks.
5. Build gate and tests: the site keeps the last good file when a check fails; a small set of frozen filings and
   prices with known answers; one "data health" line on the page.
6. Peer rules: at least 8 positions, largest position at most 40%, funds and ETFs under 20% of the 13F. Special
   situations loses its rank and becomes a holdings and activist-filing page.

Part 2. Change what is measured and who is followed
7. Entry by how a fund invests, not by its past return: specialist (decided filing by filing from public data, as
   `holdings.py` already does for biotech), concentrated, slow (little of the book gone by the next 13F), the 13F is
   the main book. Every fund that passes is listed; young funds carry a "short record" flag instead of being cut.
8. A skill profile in place of the rank: on each fund's new positions and on its five largest, the hit rate and
   average gain against the sector from the day after the 13F was filed, at 6 and 12 months, pulled toward the
   average fund when cases are few (as fit.py does), first half against second half, with the number of cases.
9. Accumulation rebuilt on conviction: a buy counts when it is a new position of 2% of the book or more, or an add
   of 1 point of the book or more from shares bought (not from price). Rows ordered by conviction. Flags: came
   through an offering or IPO at $X (data/raises), fund holds 5% or 10% of the company, share of the company held
   by tracked funds, days of trading volume to exit. A mirror table: exits and deep cuts by slow holders.

Part 3. Add the faster filings (free, SEC)
10. 13D / 13G and Form 4 of the tracked funds as a feed between 13Fs.
11. Late-disclosed positions (13F "new holdings" amendments), flagged.
12. Holder under pressure: a fund whose 13F value shrinks far more than prices explain; a supply warning on its names.

Part 4. Test once, then label
13. Register before any number and run once on WRDS, where the history with delisted stocks is clean (statistics
    only): at each past filing date, using only filings available then, (a) conviction buys of all specialists,
    (b) the same for funds with the best profile known at that date, (c) the present "bought by 2+ shown funds",
    each against the sector fund and against random stocks of the same sector and size, 6 and 12 months from the
    day after filing. The page then says "shown", "undecided" or "shown not to work".

Part 5. Put it where decisions are made
14. A specialist-ownership panel on each company page of the triage (who holds it, since when, cost zone, who took
    the last offering, tracked share of the company, exits) and an alert: conviction buy by a specialist in a
    company that passes the user's own screen. The leaderboard becomes a secondary page.
15. For managers who are in the transcript library: their stated criteria beside their positions.

Part 6. Engineering
16. Split funds.py into collect / identity / prices / returns / signals with named fields and a config file per
    tab; read the SEC's bulk 13F data sets so the candidate screens and holder counts come from public data (no
    WRDS-derived lists in public, no PC in the loop).
17. Make the repository private or drop the password.

## 6. What stays out of reach
Short positions, swaps and what an option position means; private holdings; trading inside the quarter; prime
broker crowding data; why a fund owns something (letters, 13D text and interviews are the public substitute).

## 7. In plain terms
The tracker is a tidy list of who did well lately and what they hold. That is what public websites offer, and it
is not how the best investors use this information. They pick a few specialists for how they invest, watch only
their big new bets, read the faster filings, treat "many funds own it" as a danger sign, and check on history
whether following any of it has paid. Today's page also has plain errors outside biotech: two tabs show the wrong
number one, and most ranked funds have holes in their numbers. Fix the errors first, then change what the page
measures, then test it once before trusting it.

Sources outside the repositories:
- Cohen, Polk, Silli, "Best Ideas": https://personal.lse.ac.uk/polk/research/BestIdeas.pdf
- Agarwal, Jiang, Tang, Yang, "Uncovering Hedge Fund Skill from the Portfolio Holdings They Hide" (Journal of
  Finance 2013): https://business.columbia.edu/faculty/research/uncovering-hedge-fund-skill-portfolio-holdings-they-hide
- SEC fact sheet on Schedule 13D / 13G deadlines (2023 amendments): https://www.sec.gov/files/33-11253-fact-sheet.pdf
- Bloomberg, "Hedge Funds' Best Ideas No Better Than the Rest of Their Ideas" (2020-05-04), title only (not read):
  https://www.bloomberg.com/news/articles/2020-05-04/hedge-funds-best-ideas-no-better-than-the-rest-of-their-ideas
