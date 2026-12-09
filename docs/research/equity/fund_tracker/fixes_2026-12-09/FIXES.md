# Fund tracker: fixes of 2026-12-09

Follows the second review (`../review_2026-12-08/SECOND_REVIEW.md`). Done on the user's "go": price guards and a
coverage rule, prices from the filings, an after-filing return column.
Code: crash-triage `bccae9c6a`, `5eea08f43`, and for the data job `c9ccf706c`, `4d96966d5` (`pipeline/funds.py`,
`tests/test_funds.py`, `fundsite/web/app.js`, `.github/workflows/funds.yml`).
All numbers below: seven tabs, 20 quarters to 2026-09-30, repo data of 2026-12-09.

## 1. Rules now in force

| # | Rule | What it stops |
|---|---|---|
| 1 | A daily price counts for a quarter end only if it is at most 7 days old. A stock that stopped trading inside the quarter exits at its last close. No one-day move of 20x up or 50x down inside a holding period. | One ticker file holding two companies (Diebold: 0.08 in 2023, 40 in 2024). |
| 2 | A price file must be the security: its quarterly returns are compared with the filings' own prices. Under half of 4+ quarters matching (within 5%) = file dropped. A file reached only by the first six CUSIP characters under another company name must have matched. | Galapagos priced with Gilead's file, CVRx with Johnson & Johnson's, warrants and preferred shares with the common stock's. |
| 3 | A split missing from the price file is applied from the filings (three patterns, each needs 2+ filers agreeing on price and one day in the file that carries the move). | IES Holdings 2:1, Willis Lease 3:1, Mueller Industries. |
| 4 | No usable daily price: the quarter-end price in the filings themselves (13F value / shares), when 2+ filers agree within 3% at both quarter ends. Splits are read from the holders' share counts; unclear counts = no price. Returns outside -95% to +400% are refused. | Holdings dropped because the CUSIP no longer maps to a ticker (Frontier, Super Micro, Warner Bros. Discovery). |
| 5 | Still unpriced = left out of that quarter. A fund is ranked only if 80% or more of its top-20 value is priced in every one of the 20 quarters. Others are named on the page with the failing quarter. | A return resting on half a book. |
| 6 | The newest quarter is used once the ticker files have been refetched after it (under 1% of top-20 value waiting), or 25 days after the quarter end. | Blank or wrong tables in the week after each quarter end. |
| 7 | New column "Bought after filing": the same top 20 bought at the first close after each 13F was filed, held to the first close after the next filing; the sector fund over the same dates. Daily prices only; marked * when they cover under 80% of the top 20 in a quarter. | Reading a quarter-end return as something a follower could have earned. |
| 8 | Price download: one try per vendor call. Out of credits ends a tab's price step at once; three other failures in a row end it. A refused call never marks a ticker "vendor has no data". Daily budget 400 calls (was 450). | A run that retried every due ticker for hours (section 6); a refusal read as "stopped trading" by rule 1. |

## 2. What changed on the page

| Tab | Shown before | Shown now | Number one before | Number one now | Enter | Leave |
|---|---|---|---|---|---|---|
| Biotech | 9 | 11 | Fairmount 33.4 | Fairmount 33.6 | Affinity, Vivo | none |
| Mining & materials | 4 | 3 | L1 Capital 39.6 | Helikon 37.9 | none | SailingStone (coverage) |
| Energy | 0 | 2 | none | Merewether 25.2 | Merewether, Chickasaw | none |
| Financials | 2 | 3 | QVT 27.1 | QVT 26.5 | M3F | none |
| Tech & AI | 9 | 8 | FengHe 62.3 | FengHe 59.7 | none | Keywise (coverage 79%) |
| Special situations | 12 | 6 | Glendon 161.9 | Sessa 24.3 | none | Glendon, Magnetar, King Street, Cevian, Mangrove (coverage); Owl Creek (no longer ahead) |
| Generalists | 22 | 22 | Prescott 137.1 | Tontine 56.7 | Portolan, Cartenna | Prescott, Hill City (coverage) |
| All | 58 | 55 | | | | |

Figures are % a year over 5 years.

- The three false number ones are gone: Glendon 161.9 -> 14.6, Prescott 137.1 -> 11.6, L1 Capital 39.6 -> 26.5 (third).
- Largest corrections the other way: Pentwater -6.4 -> 10.3, TIG -11.6 -> 2.5, Water Island -7.9 -> 2.3 (merger
  funds whose takeover targets had been dropped); Needham 6.8 -> 16.9, Portolan 7.0 -> 16.3 (Super Micro had no
  price); Tontine 42.2 -> 56.7 and M3F 9.8 -> 14.0 (splits missing from the price files).
- Coverage rule: 204 of 233 funds with 20 quarters pass (Biotech 33 of 34, Mining 8 of 9, Energy 20 of 22, Financials
  23 of 24, Tech 61 of 64, Special situations 25 of 42, Generalists 34 of 38). Ahead of their benchmarks but not
  ranked: SailingStone, Keywise, Monarch, Magnetar, Mangrove, Engine, Cevian, Glendon, WindAcre.
- Top-20 value without any price, before -> now: Biotech 3% -> 0.7%, Tech 5% -> 0.9%, Generalists 10% -> 1.4%,
  Financials 12% -> 2.1%, Mining 12% -> 1.8%, Energy 13% -> 1.8%, Special situations 24% -> 6.9%.

Full before / after per fund: `before_after.txt`.

## 3. Found on the way (not in the review)

- Wrong company's price file: 45 CUSIP-to-file matches refused, 0.36% of all top-20 value. Cause: the screener's
  CUSIP list also holds companies' stakes in other companies. Largest: Galapagos -> Gilead, Personalis -> Merck,
  CVRx -> Johnson & Johnson, Intellia -> Caribou, Bausch + Lomb -> Bausch Health, Haleon -> Pfizer; Garrett Motion
  preferred and Valaris warrants -> the common stock.
- Splits missing from the vendor's files: IES Holdings (25 Aug 2026; 78% of Tontine's top 20, last quarter -46.2%
  -> -11.9%), Willis Lease (20 Jul 2026; 36% of M3F's top 20), Mueller Industries (25 Jun 2026).
- A split cannot be read from the price file alone: 1,258 one-day falls in the ticker files sit within 12% of a
  split ratio, and a real fall looks the same. The holders' share counts decide.

## 4. Checks

| Check | Result |
|---|---|
| Tests (`tests/test_funds.py`, synthetic data, run by the workflow before any build) | 13 pass, also on the GitHub runner. Breaking any one rule (stale limit, two-filer rule, coverage floor, jump limit, fit tolerance, the price-download rules) fails at least one test. |
| Filing price against daily price, each CUSIP-quarter once (`acc.py`) | 2 filers agreeing: 99.8% within 5% (4,198 quarters). 3+: 99.8% (30,273). One filer: 96.7% (3,368), 1.9% off by more than 20%: not used. |
| Split read from share counts, against the daily files (47,489 CUSIP-quarters, `splits_score.py`) | No split: right 47,359, called unclear 32. Split: right 49, unclear 41, missed 8 (3:2 splits, or every holder traded). |
| Refused price files (`fitlist.py`) | 45, each checked by name; no correct file among those refused on evidence. |
| Row-by-row explanation of the moves of 4+ points a year (`explain.py`; 25 funds read) | Each traced to rows that had no price, a wrong file or a missing split. Spot checks against known prices: Super Micro Q1 2024 +255%, Wolfspeed Q1 2024 -32%, Turquoise Hill Q1 2022 +83%. |
| After-filing chain recomputed quarter by quarter for one fund (Tontine) | Same result as the function (32.7% a year against SPY 9.6%). |
| Days after a quarter end, simulated on the real data | Nothing refetched: tables stay on the previous quarter. All refetched: move to the new quarter. |
| Page | Renders on all seven tabs and a fund page, no console errors; old data files still render. |
| Workflow output against a local build of the same code and data (final run, 10:12 UTC) | Identical in all seven tabs: same funds, order and figures. |

Outputs: `checks.txt`. Scripts run from `crash-triage/pipeline` (`python3 <script> <book>`).

## 5. Limits

- Unpriced value that remains: holdings that leave every filing inside the quarter (bought out, delisted) and
  holdings only one listed fund owns. Merger-arbitrage funds cannot be ranked this way (Magnetar: over 15% of the
  top 20 unpriced in 12 of 20 quarters, up to 42%). Needs a price source with delisted history.
- Filing prices are price only: a spin-off quarter is understated. 8 of 47,489 checked quarters hide a split the
  share counts do not show (the filing return is then a false loss).
- A CUSIP change breaks the filings' chain for one quarter (WeWork, Q3 2023). Bridging by issuer name would recover
  1.5 to 10% of the unpriced value and was not built.
- A split missing from the price file is repaired only where the filings prove it. Primoris (6 May 2026, exactly
  -50% in a day) is left as the file has it: no holder's count confirms a split.
- After-filing figures use daily prices only and run 45 days later than the quarter-end figures at both ends.
- Not touched: the "consistent" label and rank tags, peer groups, dividends, accumulation counts (review items).
- Tontine is number one of Generalists at 56.7% a year on one stock (IES Holdings, a control stake): right by the
  method, a peer-group question.

## 6. The data job after the push

- The first run after the push ran 2 h 21 min and was stopped by hand. Cause: the price step. A call the price
  vendor refuses (HTTP 429) was retried five times, about 90 seconds a ticker, and not counted against the run's
  budget. The run overlapped the screener's daily price job (same vendor key, 8 calls a minute) and the day's
  credits then ran out (fund job 422 calls, the screener's job up to 380, plan 800). The Special situations tab
  alone took 87 minutes.
- The screener's price job passed its 70-minute limit in that overlap and saved nothing. Re-run by hand without
  vendor calls: closes of 8 Dec for 597 companies, three new crashes and four new slides saved.
- Fix: rule 8. The next two runs took 10 and 6 minutes. The share of tickers marked "no data" that day (14 of 182
  calls) is in the usual range; by ticker they read as delisted shares, warrants and units.
- Open, screener side, not changed: `pipeline/prices.py` `massive_daily` stops with an error when Massive refuses
  the current day (403 before that day's bars exist), after it has saved the earlier days. The job then falls
  back to the vendor for up to 380 tickers, which is what makes the shared credits tight. Its state is written
  only inside the ticker loops.

## In plain terms

The tables no longer rest on broken prices. Three funds that looked like the best in their tab were artefacts of a
bad price file and are gone from the top. Holdings that used to be skipped because their ticker had been retired
are now priced from what the funds themselves reported, and a fund is ranked only when at least 80% of its top 20
has a price in every quarter. A new column shows what someone copying the filings would have earned. What still
cannot be priced is mostly takeover targets in the quarter the deal closes, so merger funds stay off the ranking.
The job that feeds the page now stops asking the price vendor when credits run out, instead of retrying for hours.
