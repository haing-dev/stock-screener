# Top biotech investors page: independent audit (2026-12-03)

Scope: crash-triage `pipeline/funds.py` (f008246a) and `web/app.js`, data of 2026-12-03 04:52 UTC (9 ranked funds +
2 honorary). Method: full code read; four check scripts in this folder (run from the crash-triage root: a1 price
identity / stale series / coverage, a2 split rule and CUSIP changes, a3 corrected cost engine, a4 filer errors,
post-quarter prices, accumulation identity, benchmarks); raw SEC filings read for the cases named below.
NOTHING on the page was changed by this audit. Public data only.

## Verdict
- RANKING (5-year return): logic sound, matches HedgeFollow's manager-weighted method and WRDS (median gap per
  quarter 0.03-1.0 pt on 4 funds). Order of the 9 funds is robust to every issue found.
- ESTIMATED COST / P&L: NOT reliable as built. Differs from HedgeFollow's method and has two bugs.
- ACCUMULATED THIS QUARTER: top row (Damora) and the Wave row are false; rest holds.

## HedgeFollow's average buy price (their page) vs ours
HedgeFollow: each quarter's buys AND sells priced at "a weighted average of the stock's price during the quarter",
rolled into a cost basis; current quarter topped up from Form 4 prices and 13D/13G dates; adjusted again later.
Ours: buys priced at the QUARTER-END 13F price (value / shares); sales leave the average unchanged; no Form 4 /
13D / 13G. So ours is not HedgeFollow's logic on the price used.
Does their logic make sense: yes as a neutral guess (trade date unknown -> quarter average is unbiased; the
quarter-end price is pushed around by whatever happened late in the quarter). Limits that no method removes: stakes
bought before the first 13F (venture stakes, pre-2013 holdings), financings at a discount, warrants / pre-funded
warrants, filer errors. An individual position's cost can be off by 20-30% or more; read it as a range.
Effect of the price choice alone (corrected engine): fund-level P&L moves up to ~20 points (Commodore 69% at
quarter-end prices vs 91% at quarter averages; Tri Locum 20% vs 30%; others within ~10).

## Findings (by effect on the page)
1. SPLIT RULE MISFIRES (cost). Rule: share count x>=1.9 or <=0.55 with value within 60% = split. 239 triggers
   on the 11 funds; price series confirm 9 real splits, 136 are ordinary buys after a fall / sales after a rise,
   94 have no series. A false trigger halves the cost when the fund doubled down and DOUBLES it when the fund sold
   half. Examples: Sofinnova Natera $19 shown, $9 right; Fairmount Enliven $41 vs $20. Fund P&L: Sofinnova 62%
   shown vs ~42%; Baker Bros 103% vs ~90%.
2. CUSIP CHANGE = "SOLD + NEW" (cost and accumulation). A new CUSIP for the same company (redomicile, rename,
   reverse split) resets the cost and shows as a new position. 89 cases. Latest quarter: Damora (36322Q206 ->
   G2646Y104; Fairmount holds 8,713,000 shares before and after) shown as "4 funds, all new", really 1 (Sofinnova);
   Wave Life Sciences shown as 2 new, really 0. Avoro Ascendis cost $267 shown, ~$100 right (Avoro P&L 76% vs ~100%).
3. QUARTER-END PRICE TAKEN FROM THE 13F. Integral Health's Q3 2026 filing is internally inconsistent for 12
   positions (29% of its portfolio; e.g. Vera: value = 1.0M shares x price, shares field 1.5M). Page shows Insmed
   quarter-end $80.61 / +112% since; market says $114.14 / +50%. Fix: market price series first, 13F price only as
   fallback.
4. FIRST FILING USED, AMENDMENTS IGNORED. Octagon's Q1 2025 13F (0001839435-25-000004) has CUSIPs shifted against
   names; restated the next day (-25-000005, 13F-HR/A RESTATEMENT). Return effect small by luck (quarter 10.9% vs
   11.2%), but every Octagon cost was reset twice. A Q2 2025 amendment (-25-000008) is also ignored.
5. FILER ERRORS IN WEIGHTS. SilverArc Q1 2022: Athira value $26.96M with 10,000 shares (x200 the market price;
   position was $1.0M two quarters before). As filed it is 17.5% of the top 20 and Athira fell 77% next quarter:
   SilverArc's Q2 2022 = -13.4%; with the share count trusted ~+0.2%, i.e. 5-year 18.5%/yr -> ~21.9%/yr (rank
   unchanged). Which field is wrong cannot be proven. 9 such rows outside the Octagon filing.
6. MISSING PRICES. Holdings without a price are dropped and weights rescaled. Median coverage 95-100%, but
   SilverArc 72-81% and Tri Locum 79-85% in four early quarters each (mostly acquired / delisted names).
7. REUSED TICKERS. AKTS, ATTO, CAMP map to an older company's price file that ended years ago: counted as a 0%
   return (Octagon Q3 2026, 2.9% weight) and no market price for the tables. Old Biohaven (2022) carries the new
   company's when-issued price (+11% instead of ~0%, Fairmount Q4 2022, 6% weight).
8. BENCHMARKS are price-only (SPY 474.96 on 2021-12-31), like the stocks: consistent. With dividends the S&P is
   ~1.3 pt/yr higher: Integral Health (12.5% vs 12.2%) is a borderline pass.
9. LABEL. Honorary "Since First 13F" for Duquesne covers Q1 2021 on (23 quarters), not since 2013.
10. FILING WEEKS (latent). Accumulation loops over all ranked funds, including ones still on the previous quarter:
    in February the table would mix two quarters. Fix: only funds that have filed the newest quarter + "x of 9 filed".
11. P&L uses 13F shares at quarter end x today's price: holdings up to 4.5 months old; a split after the quarter
    end would break "since" / P&L (none now).

## Proposed fixes (not applied)
A. Cost engine: company identity instead of CUSIP; splits from the price series (heuristic only without a series,
   tolerance 10%); buys AND sells at the quarter's average close (HedgeFollow), quarter-end price when the stock
   traded < 20 days in the quarter; show "cost from" date and a flag when the position predates the first 13F.
B. Filings: latest RESTATEMENT amendment replaces the original; per-row check of 13F price against the market
   price; rows off by > 15% flagged on the fund page (weights stay as filed, as HedgeFollow does).
C. Tables: quarter-end price / since from the market series; accumulation by company, funds on the newest
   quarter only.
D. Price mapping: a universe price file that ended before the quarter start is not a match (use the ticker feed).
E. Labels: "Since Q1 2021"; coverage shown per fund.

## Fixes applied (2026-12-03, user's go; crash-triage commit after f008246a)
A done: positions by company (price key; CUSIP changes and share classes merged); split factor per quarter = 13F price /
  split-adjusted market close snapped to a whole ratio (one-off outliers between agreeing neighbours = reporting error,
  flagged '!'); cost on today's share basis; buys at the quarter's average close (13F quarter-end price before Oct 2020,
  when daily prices start); sales leave the average; '*' = held at the fund's first 13F.
B done: latest 13F-HR/A RESTATEMENT replaces the original (cover page amendmentType, cached); filing re-downloaded when
  the chosen accession changes. NEW HOLDINGS amendments still ignored. Weights stay as filed.
C done: quarter-end price = market close (13F price only without a series); accumulation and concentration by
  company, funds on the newest quarter only, "x of 9 have filed" shown while the quarter is incomplete.
D done: universe price file that ended > 10 days before the quarter -> ticker feed instead (AKTS, ATTO, CAMP).
E done: honorary record labelled "since <quarter>"; 'Holdings Priced' column. Item 5 (SilverArc Athira) and 8
  (price-only benchmarks) left as is (as filed / like for like).
Test build on 2026-12-03 data: P&L Sofinnova 62 -> 42%, Avoro 76 -> 123%, Commodore 65 -> 94%, Baker 103 -> 95%;
  Damora no longer "4 new" (1); Wave gone; ranks unchanged (Octagon 14.0 -> 13.9 %/yr after the reused-ticker fix).
