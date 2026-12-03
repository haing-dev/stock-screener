# The two screens followed for five years, 2021-2025 (A15), and a debrief of the system (2026-12-02)

User request 2026-12-02: does this structure give an advantage in screening and allocating stocks, at least for the
Kantesaria and Nygren/Fitch screens, "from the real-time perspective in the past 5 years if we had followed the
current set up"; plus a simple debrief of the what, why, how and result.

Job `eq_score_v2` (eq_score 1.1.0, function `recent`; registration V04_REGISTRATION A15, written before the run;
report `eq_score_v2_report.txt`). Descriptive slice of T003 and T004: no new trial, no verdict, classes unchanged
(both Incubator). Plumbing check passed: the fresh start equals the stored 2010-2025 run month by month after the
first quarter (largest gap 0.0000).

## 1. Debrief

**What.** A system that turns what top investors say into written stock-picking rules, checks the rules against what
the investors actually bought, and tests whether the rules find winners, avoid losers and build a better portfolio
than plain alternatives. End product: a private dashboard of candidates and paper portfolios.

**Why it is built this way.**
1. Start from people with a record: a copy of their reported holdings beat most funds over 2011-25 and the S&P 500
   in the last five years, and they explain themselves in terms that can be computed.
2. Words are not evidence: every rule traces to an exact quote; every number in a screen is tagged with its source
   (quote, his purchases, our convention).
3. Fidelity before returns: does the screen pick the stocks the investor bought, the quarter before he bought them?
4. Beat the dull alternatives: same-sector stocks, a plain quant portfolio (cheap, rising, profitable, improving
   estimates), random picks.
5. Guard against fooling ourselves: rules written before each run, one run per test, data as known at the time,
   history earns at most "worth watching"; only a live record promotes.

**How (chain of agents, each checked by the next).** Two independent readers extract claims with quotes (script
checks the quotes word for word) -> blind verifier (planted errors must be caught) -> card writer with one document
hidden (does the card predict the hidden document?) -> recipe writer plus a second blind writer (buy, price, avoid,
sell, size) -> recall test on WRDS (does the screen pick his own purchases at least twice as often as chance?) ->
kill rule fixed in advance (2 of 3 pilot investors must pass) -> scorecard on WRDS (winners, risk, portfolio) ->
live paper record. Code: one agent builds, another reviews. WRDS data stays on WRDS; only statistics come back.

**Result of the build (before this replay).**
- 9 investors read. The hidden-document test failed for all 4 with enough material.
- Screens capture 25-60% of each investor's buy rules; the uncomputable parts are the ones they call decisive.
- Recall: 2 of 9 pass (Kantesaria after one revision, Nygren/Fitch). Five failed even after revision. Kill rule
  fired: no more recipes.
- Scorecard 2010-2025: neither screen passes a decisive test. Kantesaria's added 2.9% a year (bar missed narrowly;
  lagged 2010-14). Nygren/Fitch's added 0.6% a year and fell harder than comparable stocks (worst fall -40% against
  -31%).

## 2. The five-year replay

Set-up: start with nothing at the end of 2020, apply each screen every quarter with the data known then, hold the
result, pay the registered trading costs, to the end of 2025.

### What 100 became (2021-01 to 2025-12)
| | End value | A year | Worst fall |
|---|---|---|---|
| **Kantesaria screen, all passers** (about 33 stocks) | **214** | 16.4% | -21.8% |
| **Kantesaria screen, 10 stocks** (his sizing) | **285** | 23.3% | -38.0% |
| Same-sector stocks (Kantesaria's sectors) | 145 | 7.7% | -31.1% |
| **Nygren/Fitch screen, all passers** (about 76 stocks) | **216** | 16.7% | -16.1% |
| **Nygren/Fitch screen, 50 stocks** (his sizing) | **217** | 16.8% | -15.4% |
| Same-sector stocks (Nygren/Fitch's sectors) | 157 | 9.5% | -21.2% |
| Plain quant portfolio (reference book) | 195 | 14.3% | -22.1% |
| US market (all stocks, value-weighted) | 185 | 13.1% | -24.8% |

### Year by year
| | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Kantesaria screen, all passers | 28.3% | -11.9% | 41.4% | 25.1% | 7.0% |
| Kantesaria screen, 10 stocks | 30.4% | -24.3% | 75.6% | 31.3% | 25.0% |
| Nygren/Fitch screen, all passers | 36.1% | 0.5% | 15.8% | 16.9% | 16.8% |
| Plain quant portfolio | 26.8% | -13.8% | 24.0% | 24.6% | 15.6% |
| US market | 23.9% | -19.9% | 26.7% | 25.0% | 17.6% |

### Against luck and against peers
| | Kantesaria screen | Nygren/Fitch screen |
|---|---|---|
| Ahead of same-sector stocks, a year | 8.0% (s.e. 2.1%); 5 of 5 years | 6.5% (s.e. 3.2%); 3 of 5 years |
| Ahead of the market, a year (market = the 1,500 eligible stocks, value-weighted) | 4.0% (s.e. 3.4%); 3 of 5 years | 4.0% (s.e. 4.9%); 3 of 5 years |
| Ahead of 1,000 random same-sector portfolios | 100% of them (random: 120-174) | 100% of them (random: 137-180) |
| Investor form: ranked picks vs random picks from the list | ahead of 100% | ahead of 62% (no better than random) |
| New names flagged 2021-22, three years on: winners / losers (chance about 20% / 20%) | 33% / 13% of 54 (p 0.021) | 29% / 9% of 128 (p 0.007) |
| New names 2021-24, one year on: winners / losers | 29% / 11% of 85 (p 0.008) | 29% / 13% of 192 (p 0.004) |
| Lost half or more within three years | 9.3% | 1.6% |

## 3. Reading

In these five years both screens would have paid: each turned 100 into about 215 against 185 for the market and
145-157 for comparable stocks, and each beat every one of 1,000 random portfolios drawn from the same sectors.
Both also flagged more later winners than losers.

It is not proof of an edge:
1. **Not truly real time.** Both recipes were written in November 2026 from words spoken in 2021-2025, and
   Kantesaria's was revised after we saw which of his purchases the first version missed. The data at each date is
   as known then; the rules are not.
2. **The window is the best part of the record.** Over 2010-2025 Kantesaria's screen added 2.9% a year, nearly all
   of it after 2020 (it lagged in 2010-14); Nygren/Fitch's added 0.6% a year. Five years is one market regime.
3. **Against the market the margin is inside the noise** (4.0% a year with a standard error of 3.4-4.9%).
   Nygren/Fitch's lead comes from 2021-22; it trailed the market in 2023 and 2024. Kantesaria's lead comes from
   2021-23; it matched the market in 2024 and trailed it in 2025 (7% against 18%).
4. **Against the plain quant portfolio the margin is thin** (214-216 against 195).
5. **Seven of nine investors' recipes failed** before this stage. The structure's proven value so far is that it
   kills weak ideas cheaply and scores the survivors honestly, not that it reliably produces winners.
6. Accounts are the restated versions with a reporting lag, not first-reported figures; the 10-stock form carries
   a -38% fall.

Status: both screens stay Incubator paper screens; the live record from here is the real test.

## Plain-terms summary
If we had run these two screens from the start of 2021, 100 would have become about 215 by the end of 2025, against
185 in the market and about 150 in similar stocks, and far more than random picking would explain. That is
encouraging but not proof: the screens were written this year with hindsight, the five years were their best
stretch, and over the full sixteen years the advantage is small (Kantesaria) or absent (Nygren/Fitch).
