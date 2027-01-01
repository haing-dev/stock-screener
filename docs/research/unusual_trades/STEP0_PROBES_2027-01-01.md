# Unusual trades, plan v1, step 0: what the sources give (2027-01-01)

Reading aid. Nothing here is a signal, a test or a result; the test itself is not registered yet (round 1 starts
with its registration). Plan and sources: private project doc `claude/unusual_trades_feasibility_2026-12-31.md`.

## What was run
| Probe | How | Where the answer is |
|---|---|---|
| Free public files | `tools/unusual/probe_sources.py` through `ut_probe.yml` (by hand), run 53089829017 | branch `ut-probe`, `status.md` |
| WRDS tables | job `ut_meta_v1` (metadata only), 2027-01-01 04:35 UTC | `runner\results\ut_meta_v1.txt` on the PC |
| LSEG | two probe workbooks built by `docs/data_requests/build_lseg_unusual_probe.py` (A deals, 31 formulas; B stocks, 14 formulas); C1 passed (`seal_coverage-1.3.0`: "may be given out") | `G:\My Drive\Screener project\LSEG\13_unusual_trades`, waiting for her refresh |

## What each family of plan v1 can use
| Family | Source | History found | Note |
|---|---|---|---|
| Outcomes (takeovers, jumps) | CRSP daily (`crsp.dsf_v2`), `crsp.stkdelists` (reason types) | 1925-12 to 2025-12; 29,833 delistings | SEC form index gives the filing days of merger forms (425: 1,263 in 2010Q3, 3,036 in 2021Q3); LSEG's deal list (announcement days) waits for the refresh |
| A stock tape | CRSP daily; the published informed-trading series (five measures a stock-day, by CRSP permno) | series 1993 to 2024, 22.35M stock-days, one 1.16 GB zip | WRDS compute nodes cannot download (tested): the file must reach WRDS through the PC |
| B insiders | SEC insider-transactions data sets (Forms 3/4/5, quarterly) | 2006Q1 on (171,549 share transactions in 2006Q1; 74,002 in 2021Q3) | the newest quarter was not yet under the same file name; Form 144 (notice of an intended sale) is in the index in numbers only since it went electronic (17,948 in 2026Q3 against 71 in 2021Q3) |
| C short sellers | Compustat short interest `comp.sec_shortint` (twice a month) | 2006-07 to 2026-12, 5.47M rows | FINRA daily short-sale volume: the two big reporting facilities answer back to 2009-09; the one consolidated file answers for 2018-08, not for 2015-06 |
| D bonds | `trace.trace_enhanced` | 2002-07 to 2026-05, 479M trades | |
| E options, free | OCC volume query by stock: quantity by account type (customer, firm, market maker), call or put, exchange, day | ONLY ABOUT THE LAST TWO YEARS (a day in 2026-01 answers; 2024-12 and older are refused) | the price vendor's free plan: contract lists for any day, daily bars of a contract (volume, trade count; no open interest) for about two years (2025-02 answers, 2021 is refused) |
| F 13D | SEC form index | every quarter | the form's name changed at the end of 2024 (the old name counts 908 in 2010Q3 and 0 in 2026Q3): both names are needed |

## What follows for the plan
1. Families A, B, C, D and F have the full history the plan asked for (thresholds on 2010 to 2017, one test on 2018 to
   2025). Family A's published series ends 2024; short interest starts 2006-07; FINRA's daily files 2009-09.
2. Family E (options) has NO free history before 2025. Without paid data the option family can be tested on about the
   last two years only (OCC's customer / firm / market-maker split is the closest free thing to the case that started
   this track). A history needs LSEG (per contract, expired contracts included) or a paid feed.
3. LSEG's codes for single-stock options do not pass condition C1 as it stands (they are outside its allow-list, which
   protects the macro book's set-aside markets). They are held back until the check is extended by its own registered
   change (builder, independent re-read, pins). Nothing was built to slip past the check. The dates of the deal
   screens sit in cells of sheet Params (a date is not an instrument) and the probe's source ids are `U-01`..`U-10`
   because the check reads bare numbers and letter-digit ids as possible instrument codes.
4. WRDS jobs cannot fetch public files (compute nodes have no route out): public inputs reach WRDS as constants in a
   lib file (small ones) or through a copy step on the PC (the 1.16 GB series).

## Incident (2027-01-01, about 04:34 to 04:36 UTC)
The first run of the probe (53088784195) wrote a client error into `status.md` on the public branch `ut-probe`, and
the error quoted the first eight characters of the private SEC header (the secret ends in a line end, which the HTTP
client refuses). No e-mail address and no key was in it. The branch was replaced at 04:36 UTC (one clean commit);
the earlier commit is no longer on any branch. The probe now joins the header's words, keeps only the KIND of an error
for any request that carries the header, and masks every word of the header in everything it prints (tested with a
made-up value before the second run).

## The LSEG answer (she refreshed both probe files on 2027-01-01 04:28 UTC; read on the PC at 15:15 UTC)
Reader: `tools/bbgq/jobs/ut_lseg_probe_v1.py` on the PC's local runner (metadata only: counts, headers, messages).
File A, 31 formulas: all answered, 18 with values; 13 names tried gave none (five rumour-date names, a second spelling
of two dates that exist under another name, the target's ticker under two names, its CUSIP, RIC and ISIN as deal
fields, and RIC / ticker as instrument fields of a deal). File B, 14 formulas: 4 with values, 5 with headers only, 5
refused.

| Asked | Answer |
|---|---|
| Deals screen, one month (September 2021), $100m or more | works, through `RDP.Data` and through the old `TR` alike: 575 deals, the day announced on every row |
| The same without a value floor, one week | 1,355 deals in five days: a year without a floor would pass the screen's row limit |
| Filter: target nation US | works (191 of the 575), both forms tried give the same rows |
| Filter: public target | works (140 of the 575), all three forms tried give the same rows |
| Filter: completed deals | works (459) |
| Fields that returned values | deal number, day announced, target, target's organisation number (478 of 575), acquiror, value, rank day, status, nations, public status of both sides, share owned after the deal, form, target's industry, day last updated, value with net debt, day effective (459), day withdrawn (36), target's SEDOL (161), share sought (408), attitude (575), price offered per share (97) |
| Fields that do NOT exist under the names tried | a rumour date (five names), target's ticker, CUSIP, RIC, ISIN as deal fields; RIC and ticker as instrument fields of a deal |
| The targets' organisation numbers used as instruments | works: name for 346 of the first 400, ISIN 114, CUSIP 43, last day listed 45 |
| Implied volatility fields asked on the stock itself | the fields exist (headers come back) but hold NO value on a stock, live or bought: they belong to LSEG's volatility instrument of a stock, which condition C1 does not pass yet |
| Put/call ratio and option open interest on the stock | no value |
| Short interest history through Datastream by a Workspace code in brackets | refused for every company (invalid code) |
| Short interest through the Workspace field with a past date | returned a dated figure: a history can be asked that way |
| Insider transactions of a company that was bought, by ISIN | works: one company 318 rows (2018 to 2022); ten companies in one formula 10,852 rows (2019 to 2025) |

What follows: (1) the DEAL LIST is the part of LSEG this track needs first, and it can be pulled: four request files
of 2010 to 2026 (US target, public target, $100m or more, every status; two screen blocks and one identifier block a
year; builder `docs/data_requests/build_lseg_unusual_deals.py`, 51 formulas, C1 passed) are in her folder
`LSEG\13_unusual_trades` since 2027-01-01 15:21 UTC. (2) There is no rumour date: "the market knew" can only be read
from prices and volumes before the day announced. (3) Insiders and short interest can come from the free sources with
full history (SEC data sets, Compustat on WRDS); LSEG is a second source. (4) Options on LSEG need the volatility
instrument or the contract codes, so they wait for the extension of C1 (round 1).
