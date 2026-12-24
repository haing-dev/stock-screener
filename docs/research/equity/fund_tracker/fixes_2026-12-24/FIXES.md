# Fund tracker: fixes of 2026-12-24 (rest of the two reviews)

Follows `../review_2026-12-07/REVIEW.md`, `../review_2026-12-08/SECOND_REVIEW.md` and `../fixes_2026-12-09/FIXES.md`.
User's word (2026-12-20): "please fix whatever is needed after your review", Fund Tracker chosen over the Agios doc.
Code: crash-triage `9d143a2bf` (`pipeline/funds.py`, `pipeline/prices.py`, `fundsite/web/app.js`, `tests/test_funds.py`
(22 tests), `tests/test_prices.py` (3), `.github/workflows/prices.yml`). Numbers: seven tabs, quarters to 2026-09-30,
repo data of 2026-12-24.

## 1. What changed

| # | Review item | Now |
|---|---|---|
| 1 | Rank tags and the word "consistent" (2nd review, change 3) | Gone. Funds that pass the filter are ordered by 5-year return, no rank. Each has **luck odds**: the share of simulated no-skill funds with the fund's own quarterly swings around the sector fund that pass the same filter (200,000 draws, fixed seed; logs: 20 quarterly excess returns, normal, mean 0). Each tab says how many funds are ahead and how many luck alone would give. |
| 2 | Peer rules (1st review, 1.6) | A fund is listed only if, as medians over the 20 quarters, it holds at least 8 positions, its largest is at most 40% of the top 20, and under 20% of its 13F is in funds and ETFs (physical metal trusts count as holdings in Mining). Funds ahead but failing are named with the reason. |
| 3 | Special situations loses its rank (1st review, 1.6) | Holdings page: every fund with a 13F of $250M+ listed by 13F value (47), no copied-return table, no return tiles on fund pages. |
| 4 | Accumulation counts funds, not conviction (1st review, 4.5 and 9) | **Conviction buys**: a new position of 2%+ of the book, or shares bought worth 1%+ of the book at the quarter-end price (a weight that rose with the price does not count); ordered by share of the book bought; funds and ETFs left out. Flags: a priced share sale by the company in the quarter (biotech universe), each fund's and all listed funds' share of the company (cover-page shares nearest the quarter end, biotech universe). **Large sales**: 2%+ sold out, or shares worth 1%+ sold. |
| 5 | NEW HOLDINGS amendments ignored (1st review, 4.5 and 11) | Read and stored with the period ("late"). They count in what the fund held (returns, holdings, buys, marked "late"), not in the after-filing basket (they were not public on the filing date). A later restatement replaces them. |
| 6 | Ticker lookup drops single-venue US listings (2nd review, 3.4) | `US_EXCH` = every US venue in OpenFIGI's exchange-code list (UB, UX, UD, UC, UM, ... ; not UG/UH/UK/UY/UZ, which are other countries); composite first, then the main exchanges. Top-20 CUSIPs that the old retry left without a ticker get one second look (flag `x`). |
| 7 | Build gate (1st review, 1.5) | `check_out()` before a book's file is written: every listed fund passes the filter, finite figures, no portfolio quarter above +500% or below -99%, benchmarks complete, no NaN. A failure keeps the last good file on the site and marks the run failed. |
| 8 | Data health line (1st review, 1.5) | Under each tab's title: prices to, 13F filings checked, returns to which quarter, share of the listed funds' newest top 20 priced, prices still loading. |
| 9 | Screener price job (reported 2026-12-09) | `prices.py`: a day Massive refuses (HTTP 403 before its bars exist) stops the Massive step quietly instead of raising; the companies already updated are marked done; state saved after the step and at the end. Runs of 30-50 minutes on 15, 16, 22, 23 December were this fallback. |

## 2. Effect on the page (local build of the new code on the repo data, 2026-12-24)

| Tab | Listed before -> now | Ahead of both benchmarks / funds with a 5-year record | Luck alone would give | Set apart by peer rules |
|---|---|---|---|---|
| Biotech | 11 -> 11 | 11 / 32 | 6.3 | none |
| Mining & materials | 3 -> 3 | 4 / 9 | 3.7 | none (one fund fails coverage) |
| Energy | 2 -> 2 | 2 / 22 | 9.0 | none |
| Financials | 3 -> 2 | 3 / 24 | 5.1 | QVT (one position 62% of the top 20) |
| Tech & AI | 8 -> 7 | 9 / 64 | 26.2 | Peconic (56%) |
| Special situations | 6 ranked -> 47 listed, not ranked | | | |
| Generalists | 22 -> 21 | 24 / 38 | 15.6 | Tontine (58%) |

- Luck odds per fund: about 41% wherever the sector fund was level with or ahead of SPY over the 5 years (Tech,
  Energy, Mining, Generalists): there the filter passes 4 in 10 funds with no skill. 13-22% in Biotech (XBI trailed
  SPY by about 7.5 points a year). The candidates were chosen on WRDS for beating the market in the same years, so
  "ahead" counts are inflated by selection; the luck figure assumes normal tails (real books have fatter ones).
- Only Biotech and Generalists have more funds ahead than luck alone would give; Energy and Tech have far fewer
  (most candidates trailed their sector fund).
- Conviction tables: Biotech 24 stocks bought, 59 sold (table shows 25); Generalists 92 / 83; Special 150 / 138.
  Example: Korsana (KRSA) new at 18.3% of Fairmount's book; listed funds own 25% of the company.

## 3. Checks

| Check | Result |
|---|---|
| Tests (synthetic, run by funds.yml / prices.yml before any build or download) | 22 + 3 pass. Breaking any new rule fails at least one test (peer thresholds, buy and sale thresholds, the ETF exclusion, the luck formula, the venue list, the after-filing basket, the restatement reset, the shares window, the one-time second lookup). The price-job test fails on the old code. |
| Luck odds against a plain 20-quarter simulation | Within 1.5 points at three swing/gap settings. |
| Peer scan of all funds (`peer_scan.py`) | 3 listed funds fail (QVT, Peconic, Tontine); 6 more in the ranked tabs that were not listed. |
| Shares of the company | First version took the latest cover page before the quarter end: Korsana read 243% (pre-IPO count). Now the cover page nearest the quarter end (-120 / +75 days) and nothing above 100%: 25%. |
| Page | All seven tabs and a fund page render with no script errors, with the new data and with the data on the site before the run. |

## 4. Not done (and why)

- **Dividends**: the second review moved them to the step that changes the price vendor (with delisted history). Turning
  on dividend-adjusted closes for ticker files only would mix bases (the screener's own files and SPY/XBI stay price only).
- **Non-US holder notices** (Canada 10% early warning, Australia 5% substantial holder), **13D/13G and Form 4 feed**,
  **N-PORT**: new data sources, not fixes; Canada's SEDAR+ and SEDI have no open interface.
- **Registered WRDS test** of the tables (1st review, part 4): needs the WRDS login (failing since 2026-12-15).
- **Entry by how a fund invests and a skill profile** (part 2, items 7-8), **specialist panel on triage pages** (part 5),
  **split funds.py / SEC bulk 13F sets** (part 6): redesign, not fixes.
- **Password hides nothing**: every funds.json is in the public repository. The data are public SEC filings; making the
  repository private is the user's call (GitHub Actions minutes become limited on private repositories).
- Pershing Square's newest 13F on file is Q1 2026 (listed with that date in Special situations).

## In plain terms

The tables no longer pretend to rank skill. Funds that pass the filter are listed in order of return with a number
that says how often pure luck would pass the same test; in most tabs it is about 4 in 10, so being listed says little
on its own. Three funds whose record rests on one stock are set aside and named. The special-situations tab now shows
what those funds hold, buy and sell instead of a return league they were never comparable on. The "what they bought"
table now counts real buying in size, not any small add, and flags positions disclosed late and buys made in a company
offering. A book with a broken figure can no longer reach the site. The screener's daily price job no longer falls back
to the slow price source when the bulk source is not ready yet.
