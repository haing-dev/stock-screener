# Equity pod shop: registration with plan v0.4 (2026-11-20)

Registered before any engine, data pull beyond test files, holdings job or test run exists. It amends
`STAGE0_REGISTRATION.md` (tier rule, section 7) and the samples of plan v0.3 8.2. The commit that adds this file
is the registration. Later changes are appended as dated addenda, never edited in place.

## R1. Roster rule v2
An investor is on the roster when all three hold.
1. Record, one of: (a) `rank_share` >= 0.60 on 2011-25 in `scorecard_check/league_table_2026-11-18.csv` with at
   least five years of record (the top 40% of all measured managers; the bar is set at the lowest record among
   the 21 the user accepted on 20 Nov, Li Lu at 0.61, and is fixed from here on); (b) rank 1-50 in
   `hf_leaderboard/top50_hf_5y_2021-2025.csv`.
2. Material: at least one long document in which the investor explains the method in their own words.
3. Screenability. At registration: grade A or B (incl. B?) in `hf_leaderboard/roster_screenability_2026-11-20.csv`.
   Measured gate, applied when the investor's claims are extracted: share of stated selection criteria that a
   script can compute from the field dictionary >= 0.5, counted by the spec writer and recounted blind by the
   checker (the lower count decides), and the computable criteria alone select between 10 and 300 US stocks on
   the last quarter-end. Fail = off the roster, to the analyst notes; logged here.

Roster at registration (21):
A: Joel Greenblatt, Terry Smith, Dev Kantesaria, Chris Hohn, Glenn Greenberg, Val Zlatev, Derek Pilecki.
B: Bill Nygren and Alex Fitch (one entry), Murray Stahl, Pat Dorsey, Chris Davis, Joseph Shaposhnik, Alex
Sacerdote, David Einhorn, Stan Druckenmiller, Todd Kantor, Bob Robotti, Fred Martin.
B?: Brad Gerstner, Chris Bloomstran, Li Lu.
Open places: 9. A place is filled only by an investor who passes 1-3; each addition is an addendum with the date,
the record line and the documents. No investor is added after the first B1 slot is given.
Control group: the 10 control investors drawn at Stage 0, unchanged. They pass through the same pipeline; rule 3
is measured for them but does not remove them.

## R2. Conviction purchase
Data: `tfn.s34` first versions, quarter-ends 2009-12 to 2025-12, roster and control investors (and all filers for
the "follow the best managers" pod of `STAGE0_REGISTRATION.md` section 10). Weight = value of the holding over the
value of all reported holdings matched to a common stock. New position = held now, not at the previous
quarter-end. Addition = shares up by at least 20% split-adjusted.
Version a: a new position or addition after which the stock is among the five largest weights.
Version b: a new position or addition whose bought value (change in shares times the quarter-end price) is at
least 1% of the portfolio.
Both versions are computed; every use averages them. Known on the filing date (45 days after quarter-end where
the date is missing). The job is seal-exempt and logged (`SEAL_LOG.md`), code hash in
`tools/equity/seal_exempt.json` before it runs; strategy writers receive only aggregates over at least 20
purchases, with odd calendar years setting a threshold and even years checking it.

## R3. Samples
- Main test period: US, 2010-01 to 2025-12 (192 months). Eras 2010-14, 2015-19, 2020-25.
- Universe at each month-end: US-listed primary common shares, the 1,500 largest by market value, price at least
  $5, median daily dollar volume of the last three months at least $2m; banks, insurers, real estate and biotech
  are outside generic pods (sector pods only).
- Side check: US 2001-01 to 2009-12 on WRDS, reported lines only, only for measures whose inputs exist.
- Outside the US (developed markets), 2010-01 to 2025-12: sealed until the freeze, then run once per pod.
- 2026-01 to the month before a pod goes live: run once at the freeze, reported.
- Live: from the go-live month; append-only ledger.
- Access: portfolio, signal and factor returns of 2010-2025 are computed only by the test desk's scripts in runs
  written to the trial log before they start. Levels of company measures are open to every desk.

## R4. Portfolio rule
Monthly formation at month-end data, trade at the next day's close. 12 tranches, each formed once and held 12
months; at each monthly review a holding whose rank has left the top two tenths of the pod's score inside its
sector is sold early. Equal weight inside a tranche; cap 2.5% of the book per stock; a pod selecting fewer than 15
names holds the remainder in the sector-matched universe. Costs: half the quoted spread where available, else 10
basis points per side for the 500 largest and 25 for the rest; doubled in test 3. Nominal account $10m; a
position may not exceed 5% of median daily dollar volume. Missing measure = sector median score; a stock missing
more than half of a pod's measures is not ranked. Open spec choices are versions, equal-weight averaged; no
version is picked.

## R5. Tests and classes
Added return = monthly return of the pod minus its fitted exposure to reference book v1 and to the
sector-matched universe (regression intercept plus residual).
1. Alpha > 0: p-value from the whole-month bootstrap (10,000 draws, blocks of 6 months); Holm at 0.025 per batch.
2. Eras: in each era the point estimate of the added return >= minus one Newey-West standard error of that era.
3. Added return > 0 at doubled costs.
4. Placebo: 1,000 random portfolios with the pod's names per sector, its average holding period, the same
   costs; the pod's added return above their 95th percentile.
5. Tail: worst fall of (reference book + pod at equal risk) not worse than the reference book's by more than 2
   points; worst month not worse by more than 1 point.
Same-period checks: A outside the US, added return > 0, once after the freeze; B added return above the 90th
percentile of the control pods' added returns (all control pods and versions pooled; needs at least 20, else
reported only and the class is capped at Incubator); C with source investors' conviction holdings removed in the
quarters held, the added return keeps its sign and at least half its size.
Classes: Passed on history = tests 1-5 and checks B, C (A added at the freeze; a fail of A moves the pod to
Incubator). Sleeve = fails test 1 but lowers the tail of the book by test 5's measure and passes 3. Exclusion =
an avoid rule whose excluded stocks have an added return below zero by tests 1-3 with the sign reversed.
Incubator = one descriptive run with test 4 passed. Shelved = the rest. Core is given by the live rule only.

## R6. Budget and slots
Batch 0: plumbing, no verdicts. Batch A: reference-book hygiene, targets named in an addendum before it runs.
B1 and B2: at most 4 pods each. A slot is given by script on: number of independent roster investors behind the
pod, a stated reason why the edge persists, measured screenability, power (pass rate of tests 1-2 at an added
information ratio of 0.5 on 192 months at least 50%), distance from the reference book and from pods already
chosen (rank correlation of scores below 0.7). Every other pod: one descriptive run. No re-run after a result
except a logged bug fix checked by a second implementation.

## R7. Reference book v1
Groups and sources (all published before 2011): value = earnings yield (EBIT over enterprise value) and book to
price (Basu 1977; Fama and French 1992); momentum = return of months t-12 to t-2 (Jegadeesh and Titman 1993);
quality = return on equity (Haugen and Baker 1996), accruals (Sloan 1996), the nine-point score of Piotroski
(2000); expectations = change in the FY1 consensus over three months scaled by price (Chan, Jegadeesh and
Lakonishok 1996), slow form: held under the R4 rule. Each measure is ranked inside the GICS sector; a group score
is the mean of its measures' ranks; the book score is the mean of the four group scores. Long book: top tenth,
under R4. Exact field formulas: field dictionary v1.0, registered in an addendum before Batch 0 and before any
return is computed. Gross profitability (2013) and any other post-2010 measure can only enter as a
hindsight-flagged pod.

## R8. What is not registered yet
The pods themselves (charters, specs, versions), Batch A targets, the field dictionary v1.0, the data lock, the
"follow the best managers" pod's place in B1 (it competes under R6), the non-US universe rule.

## Addendum A1 (2026-11-21): universe completeness check
Job `eq_univ_check_v1` (module `tools/equity/wrds/eq_univ.py`, seal-exempt entry `universe_check`, code sha256
46e6bcdc..., input sha256 6eddb7ed...). Input: 43,678 8-digit CUSIPs of US common shares found in LSEG (Datastream dead
and research lists, Workspace screens of test file 2). Reads CRSP names and December price and shares 2009-2025 (levels,
no returns). Output: share of CRSP common shares found per year, for all, the 1,500 largest and the 1,500 largest priced
at $5 or more, and for companies leaving CRSP each year; names of at most 10 large companies not found. Pass rule for
the universe (set before the run): at least 99% of the 1,500 largest priced at $5 or more found in every year 2010-2025;
otherwise the missing ones are added from a further source before the data files are built.

## Addendum A2 (2026-11-21): universe check, result of v1 and version 1.1
Result of `eq_univ_check_v1` (`eq_univ_check_v1_report.txt`): 83-87% of the 1,500 largest priced at $5 or more found
per year; 59-77% of companies leaving. The A1 rule (99%) is NOT met. Cause found in the LSEG files, not yet measured:
the CUSIP key misses (a) companies not incorporated in the US (their LSEG identifier carries no CUSIP: Accenture,
Medtronic, Royal Bank of Canada) and (b) companies whose CUSIP changed after CRSP ends in 2025-12 (Exxon Mobil,
Honeywell, DuPont); all six are in the LSEG lists. So v1 measured the key, not the list.
Logged bug-fix rerun `eq_univ_check_v2` (module version 1.1.0, code sha256 8c28d777..., input sha256 53a82235...):
keys in steps (CUSIP; + current ticker for companies still listed at 2025-12; + normalised name), split by CRSP's
US-incorporation flag. Same data read (CRSP names, December price and shares; no returns). The 99% rule is applied to
the US-incorporated part with all three keys; the part not incorporated in the US is reported, and which of those
companies belong to the universe (R3 says "US-listed primary common shares") is settled in an addendum before the
data files are built. The name key is loose (first four words after dropping legal suffixes), so a pass on names alone
is a lower bar than a CUSIP match and is reported separately.

## Addendum A3 (2026-11-21): universe = US companies; third check run
User decision (20 Nov, after briefly considering UK / Europe): US companies only. Universe rule added to R3: a
company is in when its primary listing is on a US exchange (NYSE, NYSE American, Nasdaq) as LSEG shows it, wherever
it is incorporated (Accenture, Medtronic in); foreign companies whose primary listing is abroad are out (Royal Bank of
Canada, Unilever, ASML), as are depositary receipts. Check A (outside the US) is unchanged: sealed, pulled only before
the freeze.
`eq_univ_check_v3`: same code as v2 (sha256 8c28d777...), input extended with Datastream dead lists DEADUS11 (T-V)
and DEADUS12 (W-Z) from universe file 2 (input sha256 a18f916a...; 47,700 CUSIPs, 86,680 names). Rule as in A2.

## Addendum A4 (2026-11-21): universe check v3 result; universe rule; conviction holdings job
1. `eq_univ_check_v3` (report `eq_univ_check_v3_report.txt`): US-incorporated 1,500 largest priced >= $5 found with
   all three keys 99.3% to 100.0% in every year 2009-2025 (CUSIP alone 98.3-99.5%); US-incorporated companies leaving
   CRSP with a peak in the 1,500: 97-100% found. Rule A2 MET. Still missing (10 in 2009, 0 in 2024): mostly renamed
   or acquired companies (Yahoo, Dr Pepper Snapple, J.C. Penney, Legg Mason); added by hand to the candidate list if
   their data come back by ISIN.
2. Universe (user, 2026-11-21: "RBC, ASML" must not be in): candidates = Datastream equity lines with type EQ,
   Datastream geography United States, primary line, alive at some point 2010-2025. This keeps US-run companies
   incorporated abroad whose primary listing is in the US (Accenture, Medtronic, Spotify show geography United
   States) and drops foreign companies with a US second listing or receipt (Royal Bank of Canada: Canada; ASML:
   Netherlands; UBS: Switzerland; Shopify: Canada). 26,932 candidates (25,620 with ISIN). The monthly rule of R3
   (1,500 largest, $5, $2m volume) selects from them; stage A0 (size file) narrows the set first.
3. Conviction holdings job `eq_conv_v1` (module `tools/equity/wrds/eq_conv.py`, seal-exempt entry
   `conviction_holdings`, code sha256 d9320b04...): R2 as registered, for 21 roster and 8 control investors with 13F
   ids known (20 investors); name search printed for the other 9 (ids enter v2's input; not used in v1). Panel stays
   on WRDS; counts only come back.
4. Control group overlap: David Einhorn and Joseph Shaposhnik are in the Stage 0 control group AND on the roster. They
   stay on the roster; the control group is 8 until two replacements are drawn by the Stage 0 rule (open).

## Addendum A5 (2026-11-21): size selection, monthly files, conviction job v2
1. Size file (LSEG_size_v1, year-end company market value 2009-2025; no block failed): TR.CompanyMarketCap is a
   COMPANY figure, repeated on every line of a company (share classes, preferred and depositary lines, old debt
   lines). Selection: drop lines whose name marks preferred, depositary, debt, fund, unit, warrant or right; group the
   rest by company name; a company is selected when it is among the 2,500 largest companies at any year-end 2009-2025
   (the 1,500th company is $0.9bn at 2009 and $3.3bn at 2025; the 2,500 cut leaves room for moves within a year). All
   its remaining lines go to the monthly files: 5,065 companies, 5,537 lines. 1,312 candidates without an ISIN are not
   in the size file (mostly old dead lines); the WRDS check found US coverage of 99.3-100% without them.
2. Monthly files (3 workbooks): close, security shares, company market value, monthly volume, one-month total return,
   2009-12 .. 2026-10. Security market value = close x security shares; when a company has several common lines the
   R3 rule ranks each line on its own (as CRSP does). The $2m volume rule of R3 uses the average daily dollar value of
   the last three months from monthly volume / trading days (a stand-in for the median, recorded here before any use);
   a check block in part 1 tests whether monthly TR.Volume is the month's total.
3. `eq_conv_v1` had a bug (quarter filter `mod(yyyymm, 3) = 0` kept only years divisible by 3: 24 quarters). v1's
   counts are void. `eq_conv_v2` (code ad0dde91...): filter fixed; 13F ids from v1's name search added: Greenblatt
   (Gotham 10969, 12775), Pilecki (Gator 8799), Nygren / Fitch (Harris Associates 43485, the whole firm), Stahl
   (Horizon Kinetics / Kinetics 44850, 49373), Davis (Davis Selected 78320), Van Den Berg (Century Management 15095).
   No 13F found: Shaposhnik, Carlisle; Elfenbein's hits (CrossingBridge, AdvisorShares) are other people's firms.

## Addendum A6 (2026-11-21): conviction holdings v2 result (counts only; report eq_conv_v2_report.txt)
26 of 29 investors have 13F holdings; 65 quarters (2009-12..2025-12); panel `eq_conv_panel` on WRDS (132,980 rows).
Conviction purchases (version a / b / either) range from 17 (Li Lu, 31 quarters) to about 760 (Kantor). Points for the
holdings module (step 6), not changes to R2:
- Greenblatt's 13F (Gotham) is a quantitative book of about 910 names with 6% in the top five: "conviction" in R2's
  sense does not describe it; his pod is built from his stated rules, and his 13F is reported but not used for
  revealed thresholds.
- Firm-wide filings mix several managers (Harris Associates = Nygren / Fitch plus others; Davis Selected; Horizon
  Kinetics 279 names): revealed thresholds from them are flagged "firm, not person".
- Chanos files longs only (he is known for shorts): control use only, as registered.
- No 13F: Shaposhnik, Carlisle, Elfenbein.

## Addendum A7 (2026-11-21): monthly data checks; liquidity stand-in; company data files
1. Monthly files read (`LSEG_monthly_v1_2026-11-21.md`): 5,436 lines, 99% filled, total return aligned with prices.
2. Liquidity in R3: monthly TR.Volume is one day's volume. The rule "median daily dollar volume of the last three
   months >= $2m" is applied as "median of the last three month-end daily dollar volumes >= $2m" (zeros missing) until
   daily volume is pulled; both are reported once daily data exist. Fixed before any return is computed.
3. Accounts are pulled once per company on its primary line (the selected line with the largest median security
   value; 371 of 5,065 companies have more than one common line). Universe ranking stays per line (R3).
4. Company data files (stage B; builder `docs/data_requests/build_lseg_company_data.py`): quarterly accounts as first
   reported (about 80 quarters, 49 items, period end and announcement date), annual first-reported accounts (27 years,
   19 items), monthly consensus 2009-12..2026-10, quarterly actual EPS with report date, GICS (today), monthly short
   interest from 2010. 12 workbooks.

## Addendum A8 (2026-11-22): field dictionary v1.0 part 1; engine spec choices; Batch 0 (first counted run)
Registered before any return of 2010-2025 is computed (user's go 2026-11-21: engine and reference book on WRDS while
the LSEG files wait).
1. **Field dictionary v1.0, part 1** = `FIELD_DICTIONARY_v1.0.md`: exact formulas of the seven reference-book
   measures (V01, V06, P01, Q03, Q08, B05, E01), market value, liquidity and sector, each in its LSEG and WRDS form.
   Part 2 (the other measures) is registered with the pod specs. No change to part 1 after this entry (= book v2).
2. **Spec choices left open by R3, R4 and R7** (fixed here; the same in the LSEG run):
   a. Universe order: the 1,500 largest US-incorporated common lines (CRSP `usincflg` = Y; LSEG GEOGN = US) by line
      market value, then price >= $5 and liquidity >= $2m (WRDS: median of the last three monthly medians of daily
      dollar volume; LSEG: A7 stand-in). Generic books exclude GICS groups 4010, 4030, 4040, sector 60 and
      sub-industry 35201010 (biotech); a member without a GICS sector is not ranked.
   b. Long book = top tenth of all ranked stocks by book score (not per sector). Monthly review: a holding whose
      inside-sector book percentile is below 0.8, or that is no longer ranked, is sold; its proceeds sit in the
      equal-weight universe of its sector (the sector basket) until the tranche ends. Cap 2.5% of the book per stock
      at formation; the excess goes to the sector basket.
   c. Trade timing: monthly data, so formation and trades at the month-end close (R4's next-day close needs daily
      data; the difference is reported when the daily engine exists).
   d. Costs: 10 bp per side for the 500 largest, 25 bp for the rest; basket trades 10 bp. Gross and net both reported.
   e. Formations from 2009-01 (ramp-up: 1/12 of capital per month for the first 12, the rest in cash at the
      risk-free rate); book returns 2010-01..2025-12.
   f. Benchmarks: the sector-matched universe (the book's sector weights at the start of each month times the
      equal-weight sector universe returns) and the equal-weight universe.
3. **Batch 0** (plumbing; no verdict; nothing is adopted or changed because of its numbers). Run T001
   (`TRIAL_LOG.md`): `eq_ref_pull_v1` then `eq_ref_v1` on WRDS, code c8705b6f... (eq_ref 1.0.1; seal-exempt job 6
   `reference_book`). Prints: universe and coverage by year; rank correlations of the measures; published-form checks
   of each measure (sign, NW t, correlation with the matching Fama-French factor); the reference book's statistics
   (net, gross, against the two benchmarks, by era and by calendar year incl. 2020-21 = stress M4), turnover, costs,
   names, cap and liquidity checks. Series stay on WRDS (`ref_series`, `ref_spreads`).
4. **Known differences of the WRDS form** (reported, not fixed): Compustat values are not first-reported; I/B/E/S
   prices put on the current share basis via CRSP factors; history of GICS (LSEG: today's GICS). The LSEG run of the
   same engine (after the stage-B files) is the registered primary; Batch 0 compares the two.
5. Still open: the second implementation by a separate agent (plan step 5) before Batch A; the daily engine.

## Addendum A9 (2026-11-22): say-do tables (desk 1 gate; descriptive, no return)
What the roster's and control's conviction purchases (R2, `eq_conv_panel`, versions a and b) looked like at the end of
the quarter BEFORE the purchase quarter: inside-sector percentile (all industries, universe members per R3) of 13
measures: the seven book measures (FIELD_DICTIONARY_v1.0 part 1), market value, and five descriptive measures (gross
margin, operating margin, sales growth and asset growth on four quarters, net debt to assets; WRDS form). Per investor
(masked ids M01.., ordered by SHA-256 of the name; key = the frozen list, referee only) and pooled roster / control:
median percentile for version a, version b, their average, share in the top 30%, odd-year and even-year medians;
cells with fewer than 20 purchases are blank. Job `eq_saydo_v1` = eq_ref 1.1.0 `saydo()` (code c6021bb1...; run()
unchanged). Levels only; no portfolio, signal or stock return is computed, so it is not a trial (fence 7). Use: the
say-do table per investor (stated criteria against revealed purchases) and the "revealed by purchases" threshold tags
of the strategy writers (odd years set, even years check). Not used to choose investors or pods.

## Addendum A10 (2026-11-22): plan v0.5: judged on three uses; fidelity gates; scorecard W / R / C; investor form
Source: the user's feedback of 22 Nov (`EQUITY_POD_SHOP_PLAN_v0.5.md`). Registered AFTER Batch 0 (T001: portfolio
returns of the reference book and of its seven measures) and the say-do tables (A9) were seen, and BEFORE any recipe,
pod, first flag, hit rate or concentrated portfolio exists. R1-R7 and A1-A9 stay in force except where stated.

1. **Uses and product.** The tools are judged on three uses: spotting individual winners early (block W), controlling
   risk (block R), constructing portfolios (block C). The product is a private dashboard. The scorecard below replaces
   "added return over the reference book" as the only verdict; R5's tests 1-4 are C1, test 5 is R3.
2. **Definitions.**
   a. Eligible set of a pod at month-end t: the R3 universe members that pass price and liquidity and have a GICS
      sector; a generic pod leaves out the industries of A8 2a; a sector pod takes its sector's members.
   b. Pass set: the eligible stocks the recipe's entry criteria select at t. With several versions every statistic is
      computed per version and averaged.
   c. First flag: a stock in the pass set at t that was in it at none of the 12 month-ends before. A further first
      flag of the same stock within 36 months of a counted one is not counted. Pass sets from 2009-01; first flags
      counted from 2010-01.
   d. Forward return over H months: total return from the close of t to the close of t+H. A stock that leaves the
      data earlier takes its last (delisting) return, then the equal-weight return of the eligible stocks of its
      sector to t+H. H = 36 is decisive (formation months 2010-01..2022-12); H = 12 and 60 are reported.
   e. Outcome, ranked among the eligible stocks of the same sector and month: winner = top fifth, big winner = top
      tenth, loser = bottom fifth, big loser = bottom tenth. Absolute marks: permanent loss = forward return
      <= -50%; double = >= +100%.
   f. Net hit rate = share of counted first flags that are winners minus the share that are losers.
   g. Matched placebo: for each counted first flag one stock drawn at random from the eligible stocks of the same
      month, sector and size third (thirds of market value inside sector and month), the flagged stock excluded;
      5,000 sets, seed fixed in the code. One-sided p = (1 + number of sets at least as extreme) / 5,001.
      Factor-matched placebo: the cell also matches the fifth of the reference-book score inside sector and month; a
      cell with fewer than 5 other stocks drops the size third.
   h. Eras by formation month: 2010-14, 2015-19, 2020-22.
   i. Early flag: the stock's return over the 36 months to t was not in the top fifth of its sector and month (less
      than 36 months of history counts as early). The early placebo draws from early stocks only.
   j. Thesis date of a pod: the earliest document date of a verified rule in the buy part of its recipe.
3. **W (winners early).**
   W1, decisive: net hit rate at H = 36 above the matched placebo, Holm at 0.025 across the pods of a batch; in each
   era with at least 30 counted first flags the net hit rate is not below that era's placebo mean by more than one
   placebo standard deviation; at least 100 counted first flags (fewer: reported only).
   W2, label "beyond the reference book": the same against the factor-matched placebo, p <= 0.05.
   Label "finds them early": the same on early flags against the early placebo, p <= 0.05.
   Reported: H = 12 and 60; share of the 36-month excess over the sector earned in months 13-36 for winners caught;
   business winners (top fifth inside sector and month of the change in four-quarter operating profit from t to
   t+36 months over total assets at t), their net hit rate, and the share of business winners that were price
   winners; W1 on the flags after the thesis date where there are at least 30.
4. **R (risk).**
   R1: big-loser share of counted first flags below the matched placebo's, one-sided p <= 0.05. Permanent-loss share
   reported against the placebo.
   R2 (avoid rules; replaces R5's Exclusion test): on the first flags of the avoid rule (same definition, at least
   100): (a) net hit rate below the matched placebo, Holm at 0.025 across the avoid rules of a batch; (b) loser
   share at least 1.5 times the winner share; (c) big-winner share not above the placebo mean.
   R3 = R5 test 5, unchanged, on the broad form.
   Reported: the investor form under its stated sell rule against never selling and against R4's rank rule.
5. **C (construction).**
   Broad form = all passers under R4 and A8 2b-2f. C1 = R5 tests 1-4 on it.
   Investor form:
   a. N = the number of holdings the investor states (a range: its midpoint); else the median over quarters of the
      effective number of names (1 / sum of squared weights) from `eq_prof`, rounded; bounds 8 and 50. Stated and
      revealed N differing by more than a factor of two: two versions. Revealed N above 50 and none stated: the broad
      form is the investor form. Filers flagged quantitative book or firm-wide (A6): stated N only.
   b. Weights, two versions averaged: equal at purchase; and the revealed profile (median weight by rank over
      quarters, cut at N, rescaled to 1) given in the order of the recipe's ranking. Ranking = the investor's stated
      ranking; else the mean inside-sector percentile of the computable buy criteria.
   c. Reviews at quarter-ends, trades at that month-end close. Entry needs the whole recipe. A holding is sold when a
      stated sell rule fires, when it has failed the keep criteria at four quarter-ends in a row, or when it leaves
      the data. Keep criteria = entry criteria without the price rule unless the investor states a sale on price.
      Proceeds buy the best-ranked passer not held; with none, they sit in the equal-weight eligible universe.
   d. No rebalancing; at a review a position above the cap is cut to it and the excess spread over the others in
      proportion. Cap = the stated maximum position; else the 90th percentile over quarters of the investor's largest
      weight (`eq_prof`); else 2.5 / N. Costs as A8 2d. Start 2010-01 from the 2009-12 pass set.
   C2: 1,000 portfolios by rule c-d (equal weight at purchase) in which every purchase is drawn at random from the
   passers not held. "Concentration sound at N": at least 60% of the draws end 2025-12 ahead of the broad form's
   sector-matched universe (A8 2f) after costs, and at most 10% have a worst fall more than 15 points deeper than
   it. "The ranking helps": the ranked run ends above the 95th percentile of the draws. Reported: the curve at
   N = 5, 10, 20, 40 and all passers (median, 10th and 90th percentile of annual return and of the worst fall). N is
   set by rule a before the run, never from the curve.
6. **Classes** (replace R5's; a pod carries every label it earns).
   Winner list = W1, with check B (the pod's net hit rate minus its placebo mean above the 90th percentile of the
   control pods'; R5's rule of at least 20) and check C (first flags left out when a source investor of the pod held
   the stock at a weight of at least 1% at any quarter-end from 12 months before to 36 months after the flag; the
   excess over the placebo keeps its sign and at least half its size).
   Portfolio = C1, R3 and R5's checks B and C (= "Passed on history").
   Risk rule = R2: shown as a red flag for every company; an exclusion inside its own pod.
   Full pass = Winner list + Portfolio + R1.
   Tail sleeve = R5's Sleeve. Incubator = one descriptive run in which W1's placebo or test 4 is passed at 0.05
   unadjusted. Shelved = the rest. Core by the live rule only. Check A at the freeze: as R5 for Portfolio; for a
   Winner list the net hit rate outside the US above its placebo mean; a fail moves the pod to Incubator.
   Test families: W1 across the pods of a batch, test 1 across the pods of a batch, R2 across the avoid rules of a
   batch, each Holm at 0.025. The chance of at least one false label per batch is therefore up to 7.5% (was 2.5%).
7. **Budget** (amends R6). B1 and B2: at most 4 pods each; a slot is ONE logged run that prints W, R1, C1, C2 and
   R3 for all registered versions and both forms. At most 8 avoid rules per batch: those stated by the most roster
   investors (ties: the earlier thesis date). Added slot conditions: the pod's source investors passed gates G1-G8 of
   plan v0.5 (a pod none of whose source investors passed or could be measured on recall: one descriptive run); the
   number of counted first flags, known from levels before any return, is at least 100. Power note fixed here: under
   the placebo the standard deviation of the net hit rate is about sqrt(0.4 / n), so the strictest Holm level needs
   about 16 points at n = 100, 11 at 200, 8 at 400, 5 at 1,000.
8. **Reading** (desk 1; before a recipe is written).
   Material bar: M1 at least 3 documents of 5,000 words or more in the investor's own words; M2 a primary written
   source (letter, manual, book) or a document graded explicit 3 in the inventory; M3 a verified buy rule from
   quotes, and for price, avoid, sell and size a verified rule, a verified statement that none applies, or "none
   stated" (then from the 13F or a convention, tagged). A file below the bar is "thin": material is collected; the
   investor stays on the roster (R1 unchanged).
   Tags per claim: kind (rule / threshold / example / anecdote / principle / view / mistake), part (buy / price /
   avoid / sell / size / other), scope (all holdings / sector / period / one company), date said, period meant,
   computable (yes / by proxy / no), strength (always / usually / sometimes).
   Verification: a different model tags blind all claims tagged rule or threshold, a random 30% of the rest and 10
   planted items (5 anecdotes dressed as rules, 5 altered thresholds). Pass: agreement on rule-like or not >= 90%,
   on part >= 85%, on computable >= 85%, at least 9 of 10 planted items caught. A claim is a rule only if both
   readers say so; disputes go to a third reading on the quote alone. A file that fails is extracted again.
   Held-out document (investors with at least 3 documents of 5,000 words or more): the one with the smallest
   SHA-256 of investor name plus document id; the card writer never sees it or its claims. Pass: at least 70% of
   its verified rule-like claims match a rule on the card (same part and measure; a number within 20%, or the same
   direction where there is no number), and no open contradiction in the buy, price or sell part (closed = a dated
   change of view or a different scope, recorded on the card). After the test the document is merged. A fail =
   "file not complete": more material, then a new held-out draw.
9. **Recall and the kill criterion.**
   Purchases: the investor's conviction purchases (R2, either version) 2010-2025 whose stock was in the R3 universe
   at the quarter-end before the purchase quarter; for a filer flagged quantitative book, all new positions.
   Recall = share that passed the recipe's entry criteria at that quarter-end. Base rate = pass rate of the eligible
   stocks of the same quarter-end, sector and size third, weighted as the purchases. Lift = recall / base rate; 90%
   interval by bootstrap of quarters (2,000 draws). Decisive form of the recipe: thresholds tagged quote or
   convention only; thresholds revealed by purchases are measured on even-year purchases only and reported.
   Baselines: the same recipe on the pooled control investors' purchases; the reference-book screen (top fifth of
   the book score inside the sector) on this investor's purchases. A cross table of all recipes against all
   investors is reported.
   Pass: lift >= 2.0 with the interval's lower end above 1.25; recall >= 25%; lift above both baselines. Fewer than
   20 purchases in the universe: not measurable.
   Feedback to the recipe writer: recall, base rate, lift and, per criterion, the share of purchases it rejects
   (never names). One revision round per investor; every change cites a quote; old and new results are both logged.
   Kill criterion: after the pilot (Greenblatt, Terry Smith, Zlatev; a pilot investor who is not measurable or whose
   file stays thin is replaced by the next grade-A investor with a ready file, in the order Kantesaria, Hohn,
   Greenberg, Pilecki), the premise stands if at least 2 of the 3 pass. Otherwise no further recipe is written and
   the work switches to the analyst layer on the reference book and the owner panel.
10. **Names review** (when the reference-book LSEG inputs are loaded). Per pilot recipe the current pass list is
    shown beside the investor's latest 13F. Pass: at least 5 of the investor's 10 largest holdings in the universe
    meet the recipe's non-price criteria at the latest quarter-end. Read by the referee and the user, never by the
    recipe writer; a fail uses the same single revision round. It reads levels of current names: not a trial.
11. **Analyst layer and live placebo** (live only; fence 4 unchanged). Per new first flag of a registered pod, and
    per company the user adds: a dated memo with the investor's checklist answered from quoted sources, three
    scenarios, probabilities of winner / loser / permanent loss at H = 36, kill criteria as observable conditions,
    3 to 5 forecasts resolving within 12 months, a grade A / B / C. Append-only. Brier score by script against the
    base rates and against the pod's historical rates. Checkpoint at 200 resolved forecasts: the grade ranks
    candidates on the dashboard only if its Brier score beats the base rate. With every live first flag the script
    records 20 matched random names (2g); live hit rates are compared with theirs.
12. **Construction profile** (seal-exempt job 7 `construction_profile`, module `tools/equity/wrds/eq_prof.py`
    1.0.0, code sha256 10724979..., job `eq_prof_v1`). Reads only the stored panel `eq_conv_panel` (weights, new and
    add flags; no price, no return, no company data). Per roster and control investor: number of names, names of at
    least 1%, effective number of names, largest / top-5 / top-10 weight, 90th percentile of the largest weight,
    starting weight of new positions of at least 1%, holding time of such positions (Kaplan-Meier median and share
    still held after 1, 3 and 5 years; positions already held in the first filing left out), share of the book new
    per year, additions as a share of buys. One line of aggregates per investor comes back. Not a trial.
13. **T002** (to be written in `TRIAL_LOG.md` before it runs): the reference book's own scorecard (W1, early split,
    R1, C2 curve on its pass set = the top tenth by book score), as the bar every pod is shown against and as the
    plumbing test of the scorecard code. No verdict. Implementation choices are fixed in an addendum before the run.
14. **Not registered yet:** the recipes, pods and avoid rules; the analyst memo template; the dashboard; the
    scorecard code and its implementation choices; the non-US universe rule.

## Addendum A11 (2026-11-22): Terry Smith removed; pilot place; LSEG sector and consensus rules
1. **Roster.** Terry Smith is removed from the roster at the user's request (22 Nov: she does not like his style). His
   2021-25 record (scorecard 5.8% a year, 7.2 points behind the market) was known when this was decided, so the
   removal is logged as a choice made with sight of returns. His 13F stays in `eq_conv_panel` and in the frozen input
   of `eq_prof` (reported only; not used for any pod, threshold or check). His place stays open until the user picks a
   replacement; the candidate list is `ROSTER_2026-11-22.md`. A replacement enters only by R1 (record, material,
   screenability), each by a dated addendum. Roster: 20 investors, 10 open places.
2. **Pilot.** Kantesaria takes Smith's pilot place (A10 item 9, first in the order, file ready). Zlatev's file is
   unchanged (2 interviews, 23,100 words; the folder holds no newer Zlatev transcript): his reading waits for one
   more document of 5,000 words or more. Hohn, Greenberg and Pilecki, next in the A10 order, are not ready either.
3. **Sector of companies without a GICS code** (fixed before any LSEG return is computed): P01 gives today's GICS. For
   a company with no GICS code, the sector is the GICS sector most frequent among companies with a GICS code that share
   its Datastream GICS industry (GGISN, piece P19); else the one most frequent for its Datastream industry (INDM); else
   for its ICB industry (ICBIN); else for its SIC code (WC07021, first two digits). A mapping cell needs at least 5
   companies and a most frequent sector held by at least 60% of them; failing that, the next level is used; failing
   all, the company is not ranked and counted in the report. The excluded industries of A8 2a are applied to the
   assigned code at the deepest level it reaches; a company assigned only a sector is excluded when its sector is 60
   or its Datastream industry names a bank, an insurer, a real estate company or biotechnology. Both the share of
   universe members assigned this way and the result without them are reported.
4. **FY1 consensus at a month-end** (LSEG form of E01): the latest FY1 EPS mean dated on or before the month-end and
   at most 60 days before it; dates after 2026-12-31 are dropped as errors.

## Addendum A12 (2026-11-22): roster rule v3 (record)
Source: the user, 22 Nov: managers must be among the top investors over 2011-25 and also beat the market
consistently over the last five years. Registered BEFORE the record check below has run. It is decided with sight of
the scorecard (2026-11-18) and the leaderboard (2026-11-19), so it is a choice made knowing recent results; logged
as such. Replaces R1.1 (record); R1.2 (material) and R1.3 (screenability) stay.
1. **Measure.** 13F copy portfolio: at each quarter-end 2010-12..2025-09, all CRSP-matched holdings of the filer
   (first-version 13F), weighted by value at that quarter-end, earn their total return (CRSP msf_v2 mthret,
   delisting returns included) over the next quarter. Several filers of one investor: value-weighted. Investors
   whose registered record is a fund (R1, scorecard: Greenblatt, Pilecki, Nygren/Fitch, Stahl, Davis, Shaposhnik):
   the fund's monthly return (class TNA-weighted, after fees) decides; the 13F view is reported. Market = SPY total
   return over the same months. Data end 2025-12 (the 2026 months stay sealed).
2. **(a) Long record:** over 2011-01..2025-12, or from the first quarter of the investor's last unbroken run of
   eligible quarters if later (at least 20 quarters; under 40 flagged "short record"), the chained return ranks at
   or above 0.60 among all 13F filers eligible in every quarter of the same window (eligible = at least 5
   CRSP-matched holdings and 13F value at least $100m). Fund records are ranked against the same filers.
3. **(b) Recent:** 2021-01..2025-12 annualised return above SPY's, and above SPY in at least 3 of the 5 calendar
   years 2021-2025.
4. **Pass = (a) and (b).** Applies to every roster member and every candidate; a member who fails leaves the roster
   (logged), a candidate who passes may enter after R1.2-R1.3. The old route "leaderboard top 50" is dropped.
5. **Job:** seal-exempt job 8 `record_check`, module tools/equity/wrds/eq_rec.py 1.0.0 (code d91c44c9...), jobs
   eq_rec_pull_v1 then eq_rec_v1; prints per listed investor only. Listed: the 20 roster members, Terry Smith
   (reference), candidates Harnisch (Peconic), Singer (Elliott), Sosin (CAS), August (Mangrove), Hussman.
6. **Limits (reported with the result):** copying quarter-end weights ignores trades inside the quarter and shorts;
   fund returns are after fees while 13F returns are before; Hussman's fund hedges, his 13F shows only the long book;
   the 0.60 and "3 of 5" lines are noisy (one year can decide).
7. **Amendment after the v1 output (2026-11-22, eq_rec 1.0.1, job eq_rec_v2).** v1 (report `eq_rec_v1_report.txt`)
   applied the peer filter (at least 5 holdings) to the investor's own quarters too, which cut the windows of
   concentrated investors (CAS to 1 quarter; Valley Forge, TCI and Dorsey to 2017 onward). Changed AFTER seeing v1:
   an investor's own quarter needs at least 1 CRSP-matched holding with a return and 13F value at least $100m; the
   peer group (at least 5 holdings) is unchanged. Mangrove's filer (13534) was not found by name in v1; its number is
   now listed. Both reports are kept; v2 decides. Fund records with missing months (Shaposhnik's fund, Greenblatt's
   fund before 2012-10) are unchanged.
8. **Margin and user picks (2026-11-23, user, after seeing v2).** (b) is relaxed: the 2021-25 annualised return may
   trail SPY by up to 1 point a year; "ahead in at least 3 of 5 calendar years" stays. This brings back Kantesaria
   (-0.2) and Li Lu (-0.0). The user also keeps Hohn (2 of 5 years), Sosin (2021-25 10.2%) and Pilecki (fund record
   includes years before his tenure) by her own choice, outside the rule; logged as user picks. Roster: 15. The same
   rule with the margin is run over every 13F filer (eq_rec 1.1.0 `scan`, job eq_rec_scan_v1) to fill open places;
   listed are filers with 13F value at least $500m and 5-200 CRSP holdings at 2025-09. A listed filer still needs
   R1.2 (material) and R1.3 (screenability) before it joins.

## Addendum A13 (2026-11-27): pilot reading of Kantesaria; first blind check failed; spec v1.1
1. **Material (G1).** Record `pilot/G1_MATERIAL_2026-11-27.md`: Kantesaria passes M1 and M2 (5 documents, K065
   explicit 3); held-out document K174 by the A10 hash rule. Sosin passes M1 but fails M2 (highest grade 2, no
   written source; one 2026 document has an unnamed guest and is not counted). Only Kantesaria is ready; the kill
   criterion still needs 3 pilot investors (replacements in the A10 order as files become ready).
2. **Extraction v1 and the first blind check (G3).** Spec `pilot/CLAIM_SPEC_v1.md`; five Sonnet readers (one per
   document, private folders) gave 423 claims, all quotes found verbatim by `pilot/tools/check_quotes.py`. Set by
   `make_verify_set.py` (seed 20261127): 201 rule-like + 30% of the rest + 10 planted = 276 items; key committed
   (ce25e60, sha256 af5505c6...) before the verifier (Opus) tagged blind. Result `pilot/verify/SCORE_v1.md`: FAIL
   (rule-like 85.7% vs 90; part 87.2%; computable 76.7% vs 85; planted 8 of 10 vs 9). Cause read from the
   disagreements: the first reader tagged general beliefs as rules (32 of 38 disputes go rule -> not rule) and
   tagged process facts (team size, watch list) as computable; two planted "anecdotes" were an example with a
   frequency and a research habit, which the verifier read as rules.
3. **Changes made AFTER seeing the v1 disagreements (logged as such).** Spec v1.1 (`pilot/CLAIM_SPEC_v1.1.md`):
   definitions of rule vs principle, threshold (a typical range counts; firmness goes to strength), anecdote,
   computable (company or stock measures only; portfolio rules are `no`), and `value` = every number describing his
   practice. Plants v1.1: anecdotes only, thresholds with a stated value only, every number altered. Scoring v1.1 is
   stricter for altered thresholds (caught only if the verifier gives a value with none of the altered numbers);
   the bars are unchanged. v1 rescored under the v1.1 rule: 5 of 10 (still FAIL; the v1 file keeps its v1 score).
4. **Re-extraction (registered consequence "a file that fails is extracted again").** Fresh Sonnet readers with spec
   v1.1, no sight of the v1 claims; a fresh Opus verifier with a new seed (20261128) and no sight of v1 tags. If
   v1.1 fails too, the reading of this file stops and the result is reported; no third spec version for this file
   without the user.
5. **Result v1.1 (2026-11-27): FAIL** (`pilot/verify_v1.1/SCORE_v1.1.md`; key 1e2ad468... committed 088aca3 before
   the tags). Rule-like 85.5% (bar 90), part 87.9%, computable 82.6% (bar 85), planted 10 of 10. 38 of 41 disputes
   are first reader "rule" vs verifier "principle" (advice phrased "you should" or a self-description with no named
   decision); computable splits are mostly no/yes vs proxy. Per item 4 the reading of this file stops here; the
   next step is the user's choice. Nothing downstream (card, recipe, recall) has been built.
6. **User decision after v1.1 (2026-11-27).** The user chose to keep agreed rules: the 90% / 85% agreement bars are
   reported, not stops, for this file (the planted test, 10 of 10, stays decisive). A claim is a rule only if both
   readers call it rule-like, or a third reader on the quote alone does where they split (the A10 rule). Where the two
   readers split on computable, the weaker tag is used (no < proxy < yes). Claims the first reader did not tag
   rule-like cannot become rules. Logged as a change of the A10 gate, made after seeing both results.
7. **Card and held-out test (2026-11-27).** Card v1 (`pilot/card/CARD_v1.md`, Opus, four documents, 72 rules: buy 21,
   price 9, avoid 14, sell 7, size 5, process 16; 4 open internal contradictions, C3 entry discount, C7 idea counts,
   C9 sizing, C14 healthcare breadth). Held-out test (`pilot/heldout/heldout_result.json`, fresh Opus): 6 of 8 K174
   rules matched (75%, bar 70%) but 3 OPEN contradictions in the buy part, all from the FICO case: he bought on a
   2018 pricing change and on a growth change others had missed, while card rules RB10 and RB6 require a long record
   ("not a sudden change", "not a predicted step change"). Result: FAIL = "file not complete" (A10): more material,
   then a new held-out draw. K174 is not merged yet. The finding itself is kept: the card overstates "long record";
   he also buys an inflection in pricing or growth at a business that already dominates.
8. **User direction 2026-11-27: "keep going with the investors with readily available materials, don't stop".**
   Read as: (a) Kantesaria continues past the held-out FAIL to card v1.1 (K174 merged; the FICO cases recorded as a
   scope rule: an inflection in pricing or growth at an already dominant business) and on to recipe and recall; every
   later result carries the label "held-out failed". (b) Every roster investor with own-words documents of 5,000+
   words in the library is read now through the same gates, without waiting for the material bar; a file below the
   bar carries the label "thin" and cannot be classed above Incubator until it reaches the bar. Batch 2 (sources in
   `pilot/batch2/docs.json`): Hohn 2 documents (one file was a duplicate of the same talk and is dropped), Stahl 3,
   Druckenmiller 6, Sosin 3 (the 2026 unnamed-guest file stays out), Zlatev 2, Pilecki 2, Nygren/Fitch 2 (TIP524 only
   quotes Nygren and is dropped), Li Lu 2. Held-out documents by the A10 hash rule (name + batch id) where there are 3
   or more: Stahl STA2, Druckenmiller DRU2, Sosin SOS1. Gate G3 per A13 item 6 (agreement reported; planted decisive;
   agreed rules + third reading). Spec v1.1 wording made investor-neutral ("his fund does X"; no change of meaning).
9. **Planted items when a file is short (2026-11-27, before any batch-2 verifier tags were read).** If a file has fewer
   than 5 anecdotes outside the sample (or fewer than 5 thresholds with a stated value), as many as exist are planted;
   the bar "9 of 10" becomes "all but one". Hohn's set has 6 plants (1 anecdote + 5 thresholds).
10. **Scorer fix after seeing the Nygren result (2026-11-27, logged as such).** The altered-threshold check read only
    digits, so a verifier who copied the true number in words ("seven year", "about four", "about half") counted as a
    miss. Nygren scored 6 of 10 (FAIL); three of the four misses were this defect (the verifier gave the true value in
    words). score_verify now reads number words too. Rescored with the fixed scorer (files SCORE_scorer1.2.md, the
    first scores kept): Zlatev 10/10, Pilecki 10/10, Hohn 6/6 (was 5/6), Stahl 6/7, Li Lu 5/5, Nygren 9/10 (pass),
    Kantesaria v1.1 10/10. No file moves from pass to fail. Nygren's remaining miss (V101, an anecdote read as a rule)
    stands.
11. **Second scorer fix after seeing Druckenmiller (2026-11-27, logged as such).** The number-word reader of item 10
    read "two or three hundred" as 2, 3 and 100, and 100 was one of the altered numbers, so a true value counted as a
    miss (Druckenmiller 8 of 10). It now reads "three hundred" as 300. Rescored all (SCORE_scorer1.3.md): Zlatev 10/10,
    Pilecki 10/10, Hohn 6/6, Stahl 6/7, Li Lu 5/5, Nygren 9/10, Druckenmiller 9/10, Sosin 6/6, Kantesaria 10/10: every
    file passes the planted test. The remaining misses are anecdotes read as rules (Stahl 1, Nygren V101,
    Druckenmiller V120 "I'm just not playing anything as aggressively as I used to", arguably a sizing rule).
12. **Stahl held-out test (2026-11-27).** `pilot/batch2/STA/heldout/heldout_result.json`: 4 of 13 STA2 rules matched
    (31%, bar 70%), 0 open contradictions -> FAIL ("file not complete"). The card (2 documents) had no size rule, no
    general sell trigger and no private-company rule; STA2 states all three. Per item 8 the card continues as v1.1 with
    STA2 merged, labelled "held-out failed"; the file is also thin (no written source).
13. **Recall test spec (2026-11-27, before any recall number).** `pilot/RECALL_SPEC_v1.md`: seal-exempt job 9 `recall`
    (eq_recall.py), Kantesaria recipe v1 decisive form as entry; inputs, base-rate cells, bootstrap (2,000 quarters,
    seed 20261127), pass rule and baselines as A10 item 9; 10-year Treasury from the WRDS FRB tables; a fiscal year is
    known 90 days after its datadate (Compustat as restated, A8 difference). Code to be registered in
    tools/equity/seal_exempt.json before the job is queued.
14. **Sosin held-out test (2026-11-27).** 4 of 9 SOS1 rules matched (44%, bar 70%) and 2 open contradictions in the
    sell part -> FAIL. Per item 8 the card continues as v1.1 with SOS1 merged, labelled "held-out failed"; also thin
    (no written source, A13 item 1).
15. **Druckenmiller held-out test (2026-11-27).** 17 of 26 DRU2 rules matched (65%, bar 70%) and 3 open contradictions
    in the buy part (countercyclical buying of loss-making cyclicals; bonds not owned in a recession when inflation is
    above 5%; shorting a post-bubble rally) -> FAIL. Card v1.1 with DRU2 merged, labelled "held-out failed"; thin (no
    written source). His record is mostly currencies and bonds (DRU6-C002): the 13F covers only his equity longs.
16. **Recall code registered (2026-11-27, before any WRDS run).** eq_recall-1.0.0, code sha256 20d8ca89bbd0...a6d19d5,
    seal-exempt job 9 `recall` (lock 004bef34...). Smoke test with synthetic data only. Choices made in the code where
    RECALL_SPEC_v1 was silent (fixed here, before any result): eligible set = R3 universe with a GICS sector after the
    house exclusions; decisive result = mean of R2 versions a and b ("either version" reported); bootstrap over quarters
    with a counted purchase, same draws for both versions, 5th-95th percentile; size thirds by company market value,
    the purchased stock counts in its own cell; S03 = standard deviation of the 9 yearly growth rates (all years
    present); growth with a base <= 0 is missing; annual data older than 550 days at t is missing; missing
    acquisitions = none and missing share pay = 0 in the decisive form (stricter readings reported); P2/P3 on
    month-end split-adjusted closes, at least 9 of 12 months; Treasury value within 40 days; full form = 108 versions
    averaged, version-sets with no passer in their cells left out (count printed); B12 not implemented (portfolio
    check, not an entry rule); reference-book score recomputed with eq_ref code; the job stops without GICS history or
    the Treasury series. The per-criterion universe column is withheld from the recipe writer (A10 item 9 feedback).
17. **Independent code review and eq_recall 1.0.1 (2026-11-27, before run() was ever executed).** A fresh Opus review
    found no blocker (pull() and run() both safe as written) and 1 should-fix + 7 notes. Fixed in 1.0.1 (code
    710545c3...; pull() identical, so the queued eq_recall_pull_v1 runs with 1.0.0): stop when the 10-year Treasury
    is missing at any evaluation quarter-end (it would have failed P1 for every stock silently); last CRSP split
    factor from the untruncated price file for the revision measure (as eq_ref); the AAPL check prints only the
    direction; a decisive result resting on one R2 version is flagged. The 20-purchase floor applies per R2 version.
    Not changed (notes): full-form bootstrap draw dropping, per-criterion shares under decisive missing-data rules,
    pull connection rollback. Review: pilot/RECALL_CODE_REVIEW_2026-11-27.md.
18. **Pull fix eq_recall 1.0.2 (2026-11-27).** eq_recall_pull_v1 (ran with 1.0.1; report pilot/recall/
    eq_recall_pull_v1_report.txt) stored rc_funda (340,638 rows) and rc_fqx (1,011,232) but stopped at the Treasury
    step: the first FRB table found, frb_all_old.rates_daily, is not readable by this account. 1.0.2 tries every
    candidate table in order (plus frb.rates_daily / rates_monthly) and uses the first readable one; run() unchanged.
    Rerun as eq_recall_pull_v1b (stored data sets are reused, only rc_t10 is pulled).
19. **Treasury source eq_recall 1.0.3 (2026-11-27).** eq_recall_pull_v1b (ran with 1.0.2; report
    pilot/recall/eq_recall_pull_v1b_report.txt) found only two candidate tables (frb_all_old.rates_daily /
    rates_monthly), neither readable by this account; frb.rates_daily was not tried because the listing showed it
    without a 10-year column. RECALL_SPEC_v1 said the job stops when WRDS has no such table. Changed (logged as a spec
    change; no recall number exists yet): when no WRDS FRB table is readable, the job uses the same series from its
    public source, the Federal Reserve H.15 10-year constant-maturity yield (FRED DGS10, identical to frb tcmnom_y10),
    last daily value of each month 2008-06 .. 2025-12, embedded in the module (from branch macro-data
    research/DGS10.csv, 2026-11-01 download; 211 month-ends, none missing). Public data, not WRDS data. The pull also
    prints the FRB tables it saw (names and 10-year-like column names, metadata only). run() unchanged. Rerun as
    eq_recall_pull_v1c (only rc_t10 is pulled).
20. **Recall result Kantesaria v1 (2026-11-27).** eq_recall_v1 (eq_recall 1.0.3; report pilot/recall/
    eq_recall_v1_report.txt; note pilot/recall/RECALL_KANTESARIA_v1.md): RECALL GATE FAIL. Decisive form = version b
    only (version a 18 purchases, not measurable): recall 10.3% (3 of 29), base 1.2%, lift 8.30, 90% interval 0.00 to
    17.57; control baseline 0.56, reference-book baseline 0.55. Largest rejector: the price trigger P2|P3 (59% of
    purchases; P2 alone 100%). No rule changed. Next as registered: one revision round (writer sees recall, base rate,
    lift and per-criterion rejection shares only; every change cites a quote); both results logged.
21. **Recall code eq_recall 1.1.0 registered (2026-11-28, before any 1.1.0 run): the other recipes.** Code sha256
    db3651587e32...bbb276 (seal_exempt job 9 `recall`; 1.0.3 moved to code_history). Statistics unchanged
    (RECALL_SPEC_v1: purchases at the quarter-end before, cells quarter x sector x size third, 2,000 quarter draws, seed
    20261127 for every investor, gate, two baselines, per-criterion shares, masked cross table). run() evaluates in
    order: kantesaria_v1 (unchanged; its sections and stored numbers equal 1.0.3's on the smoke mock, checked against
    1.0.3 read from git), kantesaria_v2 (RECIPE_v2.md, the registered revision round; label "revision after seeing
    recall v1: same 29 purchases, not independent evidence" + held-out failed + covers 7 of 22), druckenmiller_v1,
    stahl_v1, hohn_v1, zlatev_v1, pilecki_v1, nygren_v1, lilu_v1, then one summary table; sosin_v1 is written but
    reported "not in eq_conv_panel (13F filer 21801 to be added by an eq_conv input change); not measured" (eq_conv
    unchanged). Labels from READING_STATUS_2026-11-27 on every section block; firm-wide 13F filers flagged (A6: Stahl /
    Horizon Kinetics, Nygren / Harris Associates). Stored: rc_pass_<recipe>, rc_recall_summary_v11 (v1's sets kept).
    - **New pulls (job eq_recall_pull_v2; WRDS subscription tables only; resumable, stored sets reused):** rc_fqx2
      (comp.fundq cshfdq, ppentq, dvpsxq), rc_funda2 (comp.funda seq, mib, txt, pi), rc_ibes2 (ibes.statsum_epsus
      fpi 0 / 1 / 2 with fpedats, meanest, numest), rc_idx (tfn.s34 first versions, shares of the managers whose
      tfn.s34names name contains VANGUARD GROUP, BLACKROCK, STATE STREET or BARCLAYS GLOBAL INV, summed per quarter-end
      and CUSIP, 2009-06 .. 2025-06; the names found are printed).
    - **NOT IMPLEMENTED rule:** a decisive criterion whose data is not on WRDS, or that cannot be evaluated with prices
      up to t, is left out; the decisive entry is evaluated without it and every line block carries "decisive minus
      <ids>". List: pilecki_v1 minus B4 (December sleeve, chosen at the November month-end, after t). No other decisive
      criterion is left out. Full forms implemented for every recipe except druckenmiller_v1 (the recipe does not say
      whether its eleven grid lines combine one at a time or crossed).
    - **Eligible set:** the house set of 1.0.3 (A8 2a exclusions out) unless the recipe states that the house
      exclusions do not apply to it: pilecki_v1 (section 0) and nygren_v1 (section 3) use all industries. Stahl's
      recipe leaves sector 60 to registration: house set (sector 60 out). Druckenmiller ("only if the pilot universe
      requires it") and Li Lu ("no industry is excluded" refers to his rules): house set. Size-third cells are made on
      each recipe's own set (house cells = 1.0.3's).
    - **Choices where the recipe text left a point open (fixed here):** percentiles of the new recipes = (rank - 1) /
      (n - 1) with average ties inside the group the recipe names, over its eligible set at t, missing measures not
      ranked; "below / above the median" = percentile < / > 0.5. P02 momentum 6-1 = months t-5 .. t-1 (the v0.1
      "t-6 .. t-2" in v1.0 indexing), at least 4 of 5. Price-window rules (PIL A2, LIL B2) need 9 of the 12 month-ends
      and the close at t (as P03); a low equal to an earlier one counts as set. DRU: 3-year revenue growth with a
      base <= 0 missing, a negative end value = -100% (as 1.0.0's growth rule). STA: C04 = cshfdq x ajexq against 12
      quarters before; O05 = 13F shares at the last quarter-end before t over CRSP shares then, line level, none found
      = missing (fails); B04 net debt as 1.0.3's B01 net debt (missing parts = 0 if any present). HOH: Q01 per fiscal
      year with R34 = seq + mib (mib missing = 0), debt and cash missing = 0, equity missing = missing, tax rate
      txt / pi (missing when pi <= 0), the denominator averaged over the year; S04* needs 10 consecutive years. ZLA:
      gross margin = (saleq - cogsq) TTM; price / FY2 on the I/B/E/S share basis as E01. PIL: 2023 structure for
      names coded 45102020 (Financials if today's code is 40201060) and pre-2016 group 4040 (today's group if today in
      sector 40, else not financial), today's code = the last comp.co_hgic spell; group size = eligible financials in
      the group at t; the value score is ranked again inside the comparison group; dividends per share missing = 0,
      intangibles missing = tangible book missing. NYG: NTM EPS = FY1 and FY2 means weighted by the share of FY1
      still ahead at t (LSEG's NTM definition; both needed); I/B/E/S long-term growth read as percent; r = max(8%,
      10-year Treasury) because the 7-year is not loaded (the recipe's flag is printed); dividend yield = dividends
      per share of the last 4 quarters on the latest quarter's share basis over the price at t put on that basis with
      the CRSP factor; A2 missing = excluded (missing fails); B1 ranks among stocks with the measure. LIL: Q02 with
      cash and short-term debt missing = 0; A2 median over the last 20 fiscal quarters incl. the latest, >= 12 present;
      "highest fifth" = percentile > 0.8 (as A1's reversed < 0.2); full-form B2 "within 12 months" read literally
      (always met when the measure exists). KAN v2: A5 needs both 3-year windows present (missing = fails, as v1);
      strict variant on both windows; full form crossed (1,296 versions, as v1's 108). Full forms with a selling or
      size-only line count its versions with the decisive entry (Stahl 32 -> 4 entry rules, Nygren 10 books, Li Lu
      10 versions).
22. **eq_recall 1.1.1 (2026-11-28): fixes after the independent review of 1.1.0, made after the review
    (pilot/RECALL_CODE_REVIEW_1.1.0_2026-11-28.md: no blocker, 4 should-fix, 12 notes) and before any 1.1.x result
    (no 1.1.x run() has executed; eq_recall_pull_v2 may have stored rc_fqx2, rc_funda2, rc_ibes2, rc_idx, which stay
    reusable). Registered here before the code; the code hash is in tools/equity/seal_exempt.json and SEAL_LOG.**
    - **S1 share basis.** Zlatev P1 (price / FY2 EPS) and Nygren P4 / G2-G4 (price / V) and Sosin's forward yield use
      the unadjusted I/B/E/S summary ibes.statsumu_epsus (new data set rc_ibes2u: fpi 1 and 2, same fields and date
      rule as rc_ibes2) and the CRSP price at t as traded (no factor); both are then on the basis of the statistic date
      (at most 35 days before t). rc_ibes2 (adjusted) stays for long-term growth, E04 (FY2 / FY1, basis-free) and the
      FY1 estimate count. If statsumu_epsus is not readable by the account, the pull step prints so and stores a
      marker; run() then uses the 1.1.0 method and labels Zlatev P1 and Nygren P4 "provisional (split basis)" on
      every line block instead of stopping. New job eq_recall_pull_v2b (pulls only what is missing).
    - **S2 reference-book baseline.** For recipes on their own set (universe 'all': pilecki_v1, nygren_v1, lilu_v1)
      the reference-book score is computed on that set (rank_panel's code with the house exclusions off, inside-sector
      percentile). Every recipe prints the share of its counted purchases without a reference score; where it is above
      50%, gate condition c5 is printed "not informative" and the gate is decided on the other four conditions,
      labelled so (kantesaria_v1's printed layout is unchanged unless this happens).
    - **S3 Pilecki fallback.** Rows of an industry group with fewer than 10 eligible financials at t are ranked among
      all eligible financials (sector 40) at t, as the recipe says (1.1.0 ranked them only among themselves); the
      number of fallback stock-quarters is printed.
    - **S4.** The Sosin line no longer prints the 13F filer number (21801 stays in the frozen input and in A13 item
      21).
    - **N1 Li Lu's set.** lilu_v1's decisive result is on his recipe's own set (section 0: "No industry is excluded";
      banks and insurers are in the set and fail by construction where B1 is missing), replacing A13 item 21's house
      set; the house-set result is reported as a second line ("decisive on the house set (reported)").
    - **N2.** RECALL_SPEC_v1.md gets one dated line: the insurance house exclusion does not apply where a registered
      recipe says so.
    - **N5.** The run prints the median over quarter-ends of the number of index managers found (rc_idx nmgr, the
      largest count over CUSIPs at each quarter-end).
    - Not changed (notes N3, N4, N6-N12 read and kept as registered).
23. **Recall results v2 and output fix eq_recall 1.1.2 (2026-11-28).** eq_recall_v2 (1.1.1; report pilot/recall/
    eq_recall_v2_report.txt; note pilot/recall/RECALL_RESULTS_v2.md) ran all recipes; kantesaria_v1 reproduces
    eq_recall_v1 exactly. Seen: kantesaria_v2 PASS (not independent), nygren_v1 PASS (thin, firm-wide 13F);
    druckenmiller_v1, stahl_v1, hohn_v1, zlatev_v1, pilecki_v1 FAIL. The runner cut the report at 60,000 characters
    inside the lilu_v1 block: lilu_v1 and the summary table were NOT seen. 1.1.2 changes output only: run_part(load,
    save, out, part=k) runs the same computation for PARTS[k] (1 = kantesaria_v1, kantesaria_v2, druckenmiller_v1,
    stahl_v1; 2 = the rest) as two job steps; numbers must equal eq_recall_v2 (smoke test: run_part(1) + run_part(2)
    = run()). Job eq_recall_v2b. PILOT FOR THE KILL CRITERION (registered here, before any revision result): the three
    investors with full material, Kantesaria, Druckenmiller, Stahl. Each failing recipe gets its one revision round
    (A10 item 9: writer sees recall, base, lift and per-criterion rejection shares only; every change cites a quote);
    if fewer than 2 of the 3 pilot investors pass after their round, no more recipes are written. Thin investors
    (two documents) cannot be classed above Incubator whatever their recall.
24. **eq_recall 1.2.0 registered (2026-11-28, before the code and before any v2-recipe recall number): the five
    revision-round recipes** (A10 item 9; recipes pilot/batch2/{DRU,STA,HOH,ZLA,PIL}/recipe/RECIPE_v2.md, written after
    the v1 recall feedback). druckenmiller_v2, stahl_v2, hohn_v2, zlatev_v2, pilecki_v2 are added beside the v1 functions,
    which stay byte-for-byte unchanged with numbers identical to 1.1.2 (checked on the smoke mock against 1.1.2 read from
    git). Statistics unchanged (RECALL_SPEC_v1, seed 20261127). Every v2 block carries "revision after seeing recall v1:
    same purchases, not independent evidence" plus its v1 labels. TARGETS: each v2 right after its v1; PARTS[3] = the
    five v2 recipes; job eq_recall_v3 = run_part part=3 only (v1 results are logged, not rerun).
    - **New pulls (job eq_recall_pull_v3; WRDS subscription tables only; resumable):** rc_s34sec_<year> 2009-2025 =
      the CUSIPs present in tfn.s34 (first versions, fdate = rdate, any filer, shares > 0) at each 13F quarter-end
      (stahl_v2 C3: "matched in the 13F security list"); rc_msf0 = crsp.msf_v2 2004-01 .. 2006-12, same fields and
      share filter as ref_msf (pilecki_v2's own-history ranks need 60 month-ends before t; used ONLY there).
    - **druckenmiller_v2:** decisive = ((GR3 >= 0.20 OR E04 >= 0.20) AND P02 > 0) OR (sector 10/15/20/25 AND IND_NI <
      0); IND_NI = sum of net income TTM (quarterly niq TTM) over the eligible stocks of the GICS industry at t, at least
      3 present; E04 = adjusted FY2 / FY1 - 1 (FY1 <= 0 missing); a missing measure fails only its own side of an OR.
      House set (as v1). Full form NOT implemented: as in v1, the recipe does not say how its 11 grid lines combine.
    - **stahl_v2:** decisive = B1 AND B2 AND (B3 OR B4) with C04s = (cshoq x ajexq) now / 12 consecutive fiscal
      quarters before (R39 split-adjusted) in B2 and B3; O05 = 0 when the stock's CUSIP (CRSP names at the 13F
      quarter-end before t) is in rc_s34sec at that quarter-end and no index-manager holding is found, missing when not
      in the list. **Universe: the recipe's own set with the house exclusions off** (its A0: "the generic exclusions
      are house rules ... not his"), as pilecki/nygren/lilu; the house-set result is a reported second line.
      Full form: B3g x B4g at 0.33 / 0.50 (4 entry rules; P1 and Z2g change ranking and size only).
      Diagnostic printed: decisive passes and counted purchases that pass, split into B3 passed with O05 = 0, B3 passed
      with O05 > 0, and B4 only.
    - **hohn_v2:** decisive = A1 v2 (sector 25 at the date excluded except industry group 2540) AND A2 AND (B1 v2 OR
      B1i) AND P1. B1 v2 = median of the 10 yearly Q01 values > 15%, all 10 consecutive fiscal years present; a year
      with Q01 denominator <= 0 counts as +infinity if EBIT > 0, -infinity if EBIT <= 0; Q01 missing otherwise counts
      as -infinity (at or below 15%); the median of 10 is the mean of the 5th and 6th values, and +inf with -inf in
      those places gives 0 (fails). House set (as v1). Full form: + B2 (S02), B4 (S03), A3 (v1 codes + group 2540), P1g
      0 / 1 / 2 (3 versions). Diagnostic: passes (decisive, and counted purchases) in group 2540 while in sector 25.
    - **zlatev_v2:** decisive = B1 (groups 4520, 4530) AND B3a AND B4a (< 2) AND B4b AND P1 AND A1. B3a = gross margin
      TTM >= the median among eligible stocks with the margin in the same GICS sub-industry at t; fewer than 5 such
      stocks: industry; still fewer: all B1 stocks. P1 = price / year-3 EPS <= 20, year-3 = FY2 x (FY2 / FY1) (FY2
      alone if FY1 <= 0 or missing; <= 0 fails), on the unadjusted I/B/E/S basis against the CRSP price as traded
      (1.1.1 S1). House set (as v1). Full form: B1-g {v1 industries, groups 4520+4530} x B3a-g {1/2, 1/3} x B4a-g
      {1, 2, 3} x P1-g {FY2, year-3} x {15, 20} + B3b + A2 = 48 versions; the B3a fallback set is that version's B1
      set. Diagnostic: passes that need the year-3 leg (pass, but price / FY2 > 20 or FY2 <= 0).
    - **pilecki_v2:** decisive = A1 AND A2 AND B1 v2 (ROE rank in the comparison group > 0.30; ROE missing fails) AND
      B2 AND B3 AND P1 v2 (group leg (g) >= 0.70 as 1.1.1, OR own-history leg (h) >= 0.70). (h): for V02 and V07, the
      share of the stock's own month-end values at t-60 .. t-1 that are <= its value at t, each past value as known
      then (CRSP company value at that month-end; quarterly accounts by the 1.0.3 as-of rule; link and line as at that
      month), at least 48 of 60 present; a negative value at t ranks 0; 4010 / 4030 = mean of the two ranks (both
      needed), 4020 = the V02 rank; (h) missing = group leg only. Computed for eligible rows in sector 40 or
      sub-industry 45102020. Own set (as v1). B4 (December sleeve) NOT IMPLEMENTED as in v1 ("decisive minus B4").
      Full form: B1 rank > 0.30 / > 0.5 (2 versions). Diagnostic: passes that come only through (h), and how many of
      those have (g) < 0.5.
25. **Review fixes eq_recall 1.2.1 (2026-11-28).** Independent review of 1.2.0 (pilot/RECALL_CODE_REVIEW_1.2.0_2026-11-28.md):
    no blocker; fixed before any v2 result: S1 zlatev_v2 year-3 EPS fails when FY2 <= 0 (FY1 > 0 with FY2 < 0 gave a
    positive year-3 value, against the recipe's "year-3 EPS <= 0 fails"); S2 stahl_v2 O05 = 0 only for a stock in the 13F
    security list with no matched index-manager holding (a held stock with CRSP shares missing at t-3 stays missing);
    S3 zlatev_v2 carries the split-basis label if the unadjusted I/B/E/S table is unreadable. pull() unchanged, so
    eq_recall_pull_v3 is valid under either version. Code eea7ef1b.... Run job eq_recall_v3 (run_part part=3).
26. **Recall v3 result and kill criterion (2026-11-28).** eq_recall_v3 (1.2.1; report pilot/recall/eq_recall_v3_report.txt;
    note pilot/recall/RECALL_RESULTS_v3.md): druckenmiller_v2, stahl_v2, hohn_v2, zlatev_v2, pilecki_v2 all FAIL; every
    lift fell from v1 (recall and base rate rose together); control lifts 0.92-1.10. Kill criterion (A10 item 9, pilot A13
    item 23): 1 of 3 pilot investors pass after their round (Kantesaria v2, not independent) -> MET: no more recipes are
    written; no further revision rounds. What stays: the two recipes that passed (kantesaria_v2, not independent;
    nygren_v1, thin and firm-wide) may go on only as Incubator-labelled paper screens (live record decides); the
    reference book, the scorecard and the 13F conviction-purchase records continue; investor work becomes analyst-led.

## Addendum A14 (2026-11-28): history scorecard v1 (T002-T004)
Registered before any first flag, hit rate or paper-portfolio return of these pods exists; after T001 (the book's
returns), the say-do tables and the recall results (A13 items 20-26), so the two screens are chosen with sight of their
recall results (that is why they are labelled). Plan v0.5 section 7 and A10 items 2-7 and 13 stay in force; below is
every choice they left open, fixed here. Code: seal-exempt job 10 `history_scorecard` (registered name; `scorecard` is
Stage 0's job), module tools/equity/wrds/eq_score.py 1.0.0, code sha256 120556a738b4...c481fdc795, input sha256
44f3d0129399...4046a61d5d5, job `eq_score_v1` (four steps). TRIAL_LOG T002, T003, T004.
1. **Pods, pass sets, eligible sets.** T002 = reference book v1: pass set at each month-end 2009-01 .. 2025-11 = the top
   tenth of all ranked stocks by book score (A8 2b), recomputed with eq_ref 1.1.0's code (copied) from the stored ref_*
   sets; eligible = A10 2a house set (R3 universe, price, liquidity, GICS sector, A8 2a industries out). T003 =
   kantesaria_v2 and T004 = nygren_v1 paper screens: pass set = the decisive flag `dec` of the stored rc_pass_<recipe>
   (eq_recall 1.1.1 / 1.1.2 runs, quarter-ends 2009-12 .. 2025-09); eligible = that panel's rows (the recipe's own set:
   house for kantesaria_v2, all industries for nygren_v1); size cells = the stored cell (quarter-end x sector x size
   third). Labels: T003 "Incubator paper screen: recall passed after revision, not independent (kantesaria_v2)" +
   "held-out failed"; T004 "Incubator paper screen: thin, 13F firm-wide (nygren_v1)".
2. **First flags.** Monthly pass sets: in none of the 12 month-ends before; quarterly pass sets: in none of the 4
   quarter-ends before (not eligible there = outside). Counted from 2010-01 (T002) and 2010-12 (screens: the first
   quarter-end with 4 stored quarter-ends before it; 2010-03 .. 2010-09 are not counted). A flag earlier than 36 months
   after a counted flag of the same stock is not counted (exactly 36 months later is).
3. **Outcomes.** Total return of months t+1 .. t+H from CRSP msf_v2 mthret (delisting returns included); a month without
   the stock's own return takes the equal-weight return of that month of the pod-set eligible stocks of its GICS sector
   at t (eligible at the month-end before). Ranked inside sector and month among the pod's eligible stocks at t (average
   rank / n): winner > 0.8, big winner > 0.9, loser <= 0.2, big loser <= 0.1; permanent loss <= -50%, double >= +100%.
   Seal limits: H = 36 flags to 2022-12, H = 12 to 2024-12, H = 60 to 2020-12.
4. **Placebo.** 5,000 sets; per flag one other stock drawn at random from its cell; a cell with no other stock falls
   back to sector x month, then month (counts printed). Seeds 20261128 (W1), +2 (W2), +3 (early), +12 / +60 (H). One-
   sided p = (1 + sets >= pod) / 5,001. W1's era rule as A10 item 3 (eras of flag months 2010-14, 2015-19, 2020-22; an
   era with >= 30 flags fails when its net hit rate is below its placebo mean by more than one placebo sd); this
   replaces the shorter "not below the placebo mean" of the build brief. W2 cell = cell x reference-book fifth (inside-
   sector book percentile on the pod's set, eq_ref's rank; ceil(5p); no book score = its own group); fewer than 5 other
   stocks: size third dropped. Early: 36-month past own return (months t-35 .. t, all 36 present, else early) not above
   the 0.8 percentile inside sector and month; the early placebo draws early stocks only.
5. **Batches and Holm.** W1 and C1 test 1 are each Holm at 0.025 across the pods of a batch (A10 item 6): batch T002
   alone (level 0.025; reported, no verdict); batch "screens" = T003 + T004 (0.0125, then 0.025). The summary step
   applies Holm to the stored p-values. W2, early, R1 labels at 0.05 unadjusted (A10). W1 needs >= 100 counted flags.
6. **Reported W lines.** H = 12 and 60 against the same placebo rule. Time to recognition: for winners caught at H = 36,
   excess_h = return_h minus the sector's compounded equal-weight return over the same months; share earned after month
   12 = sum(excess_36 - excess_12) / sum(excess_36) over winners with excess_36 > 0 (median per flag also printed).
   Business winners: (TTM oiadp at t+36 minus TTM oiadp at t) / total assets at t, each as known at the month-end
   (eq_ref as-of rule, at most 270 days old); Compustat as restated, NOT first-reported (A8 item 4; printed so); top /
   bottom fifth inside sector and month; printed: shares, business net hit, share of business winners that were price
   winners (and the same among all eligible stocks). Thesis dates (earliest document cited by a decisive buy rule):
   kantesaria_v2 2021-10-22 (K065) -> flags from 2021-12; nygren_v1 2025-06-21 (NYG1) -> no flag with an outcome.
   W1 on post-thesis flags only with >= 30.
7. **Checks.** Check B: not applicable (screens are not investor-specific; the book has no source investor); printed so.
   Check C on W (A10 item 6, which decides over the brief's "held at t"): flags dropped when the source investor (13F
   14460 for kantesaria_v2; 43485 for nygren_v1, firm-wide) held the stock at >= 1% at any 13F quarter-end from t-12 to
   t+36; the excess over the placebo (same draws, remaining flags) keeps its sign and at least half its size. Check C on
   C1 (R5's form): pass names removed at the quarter-ends where the source investor held them at >= 1%; added return
   keeps sign and half.
8. **R.** R1: big-loser share below the placebo, one-sided p = (1 + sets <= pod) / 5,001 <= 0.05; permanent-loss share
   reported the same way. R2: not applicable (no avoid-rule pod). R3 = R5 test 5 on the broad form: T001's book
   (ref_series, net) plus the pod at equal risk (weights proportional to 1 / full-period volatility, monthly), worst fall
   not worse than the book's by more than 2 points, worst month by more than 1 point; the broad form against its
   sector-matched universe is also printed. T002: pointer to T001.
9. **C1 broad form** (the stored pass panels are quarterly, so A10's "under R4" monthly tranches cannot be run; this
   form replaces it for these screens): at each quarter-end the passers at min(1/n, 2.5%) each, the rest in the names'
   sector baskets in proportion to names per sector (no passer: the equal-weight eligible universe), bought at the
   month-end close, drifting to the next quarter-end; costs as A8 2d (10 bp per side for the 500 largest lines of the
   pod's set at t, else 25; baskets 10). Sector-matched universe as A8 2f. 2010-01 .. 2025-12. Added return = intercept
   + residual of the OLS of the pod's net return on T001's book and the sector-matched universe. Test 1: centred
   stationary bootstrap of whole months (gm/stats alpha_boot form with two regressors; mean block 6; 10,000; seed
   20261128; p = share with alpha_b - alpha >= alpha). Test 2: per era 2010-14 / 2015-19 / 2020-25 the mean added return
   >= minus one NW se (6 lags). Test 3: intercept at doubled costs > 0. Test 4: 1,000 random portfolios: each pass name
   is replaced at the start of its spell by a random eligible stock of its sector, kept while the name stays in the
   pass set and the substitute stays eligible in that sector (else redrawn); same weights and costs; pod intercept above
   their 95th percentile. T002: pointer to T001, nothing recomputed.
10. **C2 investor form** (from each recipe's decisive SIZE and SELL parts; brief item 6). kantesaria_v2: N 10, 1/N at
    entry funded from the filler first, then pro rata from the holdings; empty slots in the value-weighted eligible
    universe (Z3); no rebalancing; cap 32% (eq_prof_v1 90th percentile of the largest weight; the recipe states none),
    excess spread pro rata (A10 5d); sells S1 (stored f_B2, f_B6, f_A1-A4 false), S2 (f_A5 false), S3 (when N are held,
    the lowest-quality holding is swapped for the highest-quality passer not held if its quality is higher; at most 3 new
    names in any 12 months after the first formation; quality missing = 0), S4 (no sale on price); ranking K1. nygren_v1:
    N 50, 2% at entry, empty slots in cash (FF risk-free rate), S1 PV >= 0.90, S3 trim above 4% with the proceeds in
    cash; S2 (EPS shortfall re-test) NOT IMPLEMENTED (needs the consensus of a tracked fiscal year; printed); ranking
    ascending PV, tie higher V10 + g; held names are not re-screened. K1 and PV are recomputed with eq_recall 1.2.1's
    formulas (copied) from the stored rc_* sets; the agreement of the recomputed decisive flags (B3, B5, B6, P1; P4, B2)
    with the stored ones is printed. A holding that is not eligible at a review is kept (no rule can be read) unless it
    leaves the data (no CRSP return in the review month), when it is sold to the filler. A10 5b's revealed-profile weight
    version and 5c's four-failing-quarters keep rule are not run where the recipe states its own size and sell parts
    (both do). C2 draws: 1,000; every purchase drawn at random from the passers not held; sell rules unchanged (S3's
    trigger and sold name as the recipe, the bought name random). "Concentration sound at N": >= 60% of draws end
    2025-12 above the broad form's sector-matched universe and <= 10% have a worst fall more than 15 points deeper than
    it. "The ranking helps": the ranked run's end wealth above the draws' 95th percentile. Curve N = 5, 10, 20, 40 (1,000
    draws each, entry 1/N; cap 32% kantesaria_v2, 2/N nygren_v1, 2.5/N T002); "all" = the broad form (screens) or T001
    (book). T002 curve (A10 item 13): quarterly reviews on the month-end pass set, sold when the inside-sector book
    percentile is below 0.8 or the stock is not ranked (A8 2b), empty slots in the equal-weight eligible universe,
    against T001's sector-matched universe. Printed with the plan's warning that C2 is not extra evidence of skill.
11. **Classes.** T002: no verdict, no class (the bar). Screens: Winner list and Portfolio need check B, which cannot be
    run (fewer than 20 control pods: R5 caps the class at Incubator); plan v0.5 section 7: no class above Incubator on
    history. Incubator = W1 placebo p <= 0.05 unadjusted or C1 test 4 passed (A10 item 6); otherwise Shelved. Labels
    earned (W1, beyond the reference book, finds them early, R1) are printed beside the class. Counted as one
    descriptive run each (no B slot: the kill criterion is met, A13 item 26).
12. **Data and seal.** No new pull: reads ref_* (msf 2007-2025, dv, link, fq, gics, ibes, names, ff, series = T001),
    rc_pass_kantesaria_v2, rc_pass_nygren_v1, rc_funda, rc_fqx, rc_fqx2, rc_t10, rc_ibes2, rc_ibes2u, eq_conv_panel.
    Every input is cut at 2025-12-31 right after loading (yyyymm / ym <= 202512; datadate, statpers, date <= 2025-12-31;
    quarters known after 2025-12-31 dropped); the count of dropped rows is printed. Stores hs_res_<pod>, hs_flags_<pod>,
    hs_series_<pod>, hs_summary on WRDS. Output: counts, shares, rates, p-values, intervals only; one job step per pod
    (runner limit 60,000 characters per step).
13. **Limits (printed with the result).** Compustat as restated; quarterly rebalancing instead of R4's monthly tranches;
    kantesaria_v2 was revised after seeing recall on the same purchases; nygren_v1's 13F is firm-wide and its file thin;
    S2 not implemented; check C uses 13F quarter-end holdings without the filing lag (a robustness cut, not a signal).
    The second implementation of the engine and scorecard (plan step 5c) has not been done; a bug found by it is a
    logged rerun under R6.
13a. **(A14) Review fixes eq_score 1.0.1 (2026-11-28, after the independent review SCORE_CODE_REVIEW_1.0.0_2026-11-28.md,
    before any result).** S1: "beyond the reference book" (W2) is its own label (p <= 0.05, >= 100 flags, era rule), not
    conditional on W1, as A10. S3: Kantesaria's "at most 3 new names in any 12 months" counts refills of slots emptied by
    S1/S2 as well as S3 swaps (the recipe's reading; was unregistered); printed in the C2 line. S4: Holm sorts a
    missing p-value last. S2: the A10 item 4 reported line (stated sell rule vs never selling vs the R4 rank rule) is NOT
    RUN in v1 and printed as such. Notes N1-N13 of the review stand as limits. Code 4dc86983...; job eq_score_v1 unchanged.
13b. **(A14) Bug fix eq_score 1.0.2 after eq_score_v1 (2026-11-28; found by reading the v1 report, logged as a fix after
    seeing results).** The era rule (no era with >= 30 flags more than one placebo sd below the era placebo mean) never
    failed: the test compared a numpy boolean with `is False`, so an era below was printed "fewer than 30 flags: not
    judged" and counted as passing (seen in v1: T002 era 2015-19, T003 era 2010-14). Fix: plain bool; smoke test added.
    Nothing else changes; seeds and data identical. Rerun all four steps as eq_score_v1b; both reports kept
    (scorecard_v1/eq_score_v1_report.txt and _v1b_report.txt); v1b is the result. Code 3124cf2f....

## Addendum A15 (2026-12-02): the last five years as a fresh start (descriptive slice of T003 and T004)

User request 2026-12-02: "from the real-time perspective in the past 5 years if we had followed the current set up,
what's the result in simple terms", for the Kantesaria and Nygren/Fitch screens. Registered before the run.

1. **What it is.** A descriptive slice of the two screens already run on 2010-2025 (T003, T004; A14). No new trial,
   no test slot, no verdict, no class change: both stay Incubator. Logged in TRIAL_LOG as a note to T003/T004.
2. **Not an out-of-sample test.** Both recipes were written in 2026-11 from words dated 2021-2025 (Kantesaria's thesis
   date 2021-10; Nygren/Fitch 2025-06) and Kantesaria v2 was revised after its recall result on purchases to 2025.
   The data at each review date is as known then (registered lags; Compustat as restated, A8 difference), the recipe is
   not. Printed with the result.
3. **Window.** Formation at the 2020-12 close, 20 quarterly reviews 2020-12 .. 2025-09, months 2021-01 .. 2025-12
   (60). Fresh start: nothing is carried from before 2020-12.
4. **Portfolios** (same rules, costs and code as A14): broad form (all passers, equal weight, 2.5% cap, rest in the
   names' sector baskets) and investor form (Kantesaria N = 10, Nygren/Fitch N = 50, ranked run with the recipe's
   sell and size rules). Printed per calendar year and for the five years (end value of 100, return a year, worst
   fall, worst month) beside: the sector-matched universe, the reference book (T001), the eligible universe
   value-weighted and equal weight, the Fama-French market (mktrf + rf). Differences to the sector-matched universe
   and the value-weighted universe: mean a year, NW standard error, years and months ahead.
5. **Luck checks.** Broad form against 1,000 random portfolios (A14 test 4 construction, seed 20261128 + 15): share
   the screen is ahead of. Investor form against 1,000 draws from the passers (A14 C2 construction, seed + 16).
6. **New names.** First flags (A10 2c, look-back and spacing on the full panel) dated 2020-12 .. 2022-12 with a
   36-month outcome and 2020-12 .. 2024-12 with a 12-month outcome: winners, losers, net hit against the matched
   placebo (5,000 sets, seeds 20261128 + 36 / + 12), mean and median return minus the sector's, big winners, big
   losers, lost half or more. Fewer than 30 flags: not computed.
7. **Plumbing check.** The broad form's months from the stored full run (hs_series) printed beside the fresh start;
   they must agree after the first quarter.
8. **Code.** eq_score 1.1.0: function `recent(load, out, pod)` added; `run_pod` and `summary` unchanged. Code
   ba97568f...; input block unchanged (44f3d012...). Job `eq_score_v2` (two steps: T003, T004). Smoke test extended
   (planted screen ahead of the random portfolios; fresh start = stored run after the first quarter). Reads only stored
   data sets, cut at 2025-12-31 on load; stores nothing; prints counts, rates and returns of portfolios only. Self-
   reviewed, no independent code review (small descriptive addition; the plumbing check in item 7 is the cross-check).

## Addendum A16 (2026-12-08): the whole record re-read without a chosen window (corrections to A15's reading)

User request 2026-12-08: "correct all the fallacies and weakness before proceeding with other investors materials".
The five-year replay (A15) was read with five weaknesses named in its own note (hindsight in the rules, best stretch,
thin margin over the market, thin margin over the plain quant portfolio, survivors only). This addendum registers the
re-reading that can be done on the stored runs; the rule changes for future investors are in
CORRECTIONS_2026-12-08.md (written the same day, before the run). Registered before the run.

1. **What it is.** A descriptive re-reading of T003 and T004 (already run; A14). No new trial, no test slot, no
   verdict, no class change: both stay Incubator. Nothing in the recipes or the engine changes.
2. **Whole period, every year.** Calendar-year returns 2010-2025 and whole-period end value, return a year, worst
   fall, worst month and Sharpe for: broad form (the STORED registered run hs_series, not recomputed), investor form
   (the C2 ranked run recomputed from the stored pass panel; same code), sector-matched universe, reference book
   (T001), eligible universe value-weighted and equal weight, Fama-French market. Years ahead of each benchmark.
3. **No chosen window.** All 133 rolling 60-month windows 2010-01 .. 2025-12: share in which each form ends ahead of
   the market, the sector-matched universe and the reference book; median, worst and best gap a year; the place of the
   last window (2021-2025, the one A15 showed) among them. Windows overlap (about 3 separate ones): descriptive.
4. **Selection window.** Roster rule v3 (A12 b) chose investors on 2021-2025. Mean excess a year (Newey-West s.e.)
   over each benchmark for 2010-01 .. 2020-12 against 2021-01 .. 2025-12, and for the months after the recipe's
   thesis date (T003: after 2021-12; T004: after 2025-06).
5. **Style.** Regression of each form's monthly return over the risk-free rate on the six Fama-French factors
   (market, size, value, profitability, investment, momentum; ff.fivefactors_monthly as pulled for T001): alpha a year
   with Newey-West t (6 lags), betas, R squared; whole period and the two halves of item 4; also for the form minus
   its sector-matched universe.
6. **Survivors.** No computation: the note states every p-value of T003/T004 beside a Bonferroni bar for the nine
   investors read (0.025 / 9 = 0.0028), since two of nine reached a return test.
7. **Not run (and why).** kantesaria v1 (the recipe before the revision): never run on returns; running it now, with
   v2's result known, would be a second look at the same history. The live record carries v2 only.
8. **Code.** eq_score 1.2.0: `audit(load, out, pod)` and `ols_nw` added; `run_pod`, `summary`, `recent` unchanged.
   Code 3610d2ff...; input block unchanged. Job `eq_score_v3` (two steps: T003, T004). Smoke test extended (16 years, 133
   windows, broad form equal to the stored run, OLS on a known line, planted screen ahead in every window). Reads only
   stored data sets cut at 2025-12-31; stores nothing; prints portfolio-level returns, shares and regression
   coefficients and one JSON line of the same numbers for the site. Self-reviewed; no independent code review.

## Addendum A17 (2026-12-10): batch 3: investors beyond the first nine, under protocol P1-P8
Written before any batch-3 document was read by a reader agent. Protocol = `CORRECTIONS_2026-12-08.md` section 3.
1. **User direction 2026-12-09**: "now do the same for other investors with readily available materials". Read as:
   investors beyond the first nine whose documents are already in the library are taken through the same gates
   (A10 as amended by A13 items 6 and 9-11) to a frozen paper screen on the site, as far as each gate allows. This
   overrides the stop rule of A13 item 26 (logged as M7). If the user meant the seven investors already read, nothing
   here stops that; it is a different task.
2. **Entry rule** (all four): (a) ran money (inventory); (b) at least 3 own-words documents of 5,000+ words on
   stock picking in the library, so that P3 and P5 can be applied; (c) graded rule-based in the screenability read of
   2026-11-20 (grade A, B, B? or "rule-like method"), the user's rule of that day; (d) buys mainly companies the
   test universe can hold (US, 1,500 largest). The record rules of the roster (R1, A12) are NOT applied: the user's
   wording makes material the test, P2 lets history only reject, and choosing on record is the selection R3 names.
   **Entered (8):** Joel Greenblatt (5 lectures of 2005 + 1 later interview), Francois Rochon (4), Tobias Carlisle
   (16 group discussions), Chris Bloomstran (6), Chris Davis (4), Joseph Shaposhnik (3), Andrew Brenton (3), Mohnish
   Pabrai (4). **Not entered:** Gayner, Vinall, Begg, Sundheim (graded judgement-led on 2026-11-20); Haley, Cassel
   (small and micro caps: outside the universe; they need a registered small-company universe first); Sacerdote,
   Dorsey, Einhorn, Greenberg, Robotti, Singer, August (fewer than 3 long documents).
3. **Order** = readiness of the texts, nothing else. The PC library cannot be reached on 2026-12-10. Greenblatt's five
   lectures are also in the research store (branch `research` 5b1ebca, transcripts 059-063, the same talks) and start
   now; the other seven start when the library can be read. Sources and hashes: `pilot/batch3/docs.json`.
4. **P3, the cut date T** (same rule for every batch-3 investor): the held-out set is the latest own-words document
   of 5,000+ words; the writing set is every earlier one; T = the date said of the latest writing document. Card and
   recipe writers get the writing set's claims only. Test months after T (to 2025-12) are "after the rules were
   stated"; months up to T are backcast; both are reported apart (P7). Where a document gives only a year, T is that
   year's last day. Greenblatt: writing set GRE1-GRE5 (Columbia class, 2005; research ids 059-063), T = 2005-12-31, held-out =
   GRE6 = library document 306 (a later interview, 8,268 words; read when the library is reachable). Every test month 2010-2025 is
   after T; that does not make the test independent of how he was chosen (he is in the library because he is known).
5. **Gates.** G2 extraction: one Sonnet reader per document, spec v1.1, quotes script-checked. G3: blind Opus
   verifier; the planted test decides (A13 items 6, 9-11: 9 of 10, or all but one when fewer plants exist);
   agreement is reported; rules = both readers, or a third reading of the quote alone. G4: card from the writing set.
   **G5 is a gate (P5):** at least 70% of the held-out document's rules matched and no open contradiction in the
   buy, price or sell part; a fail ends the recipe for that investor (the card stays for analyst use). G6: recipe in
   five parts + a blind second writer. G8 recall where the investor has 20+ counted conviction purchases in the 13F
   panel per R2 version (else "not measurable", carried as a label); pass rule as A10 item 9; one revision at most,
   with feedback from odd-year purchases only and the verdict on even years (P4). A recipe that fails recall twice
   is not called the investor's screen; whether it is still run as "a screen from his stated rules" is stated on
   the result, never decided by a return.
6. **History and counting.** One logged scorecard run per recipe (A14 tests, A16 report format = P7). Accounts:
   Compustat as restated with the 90-day lag, limit printed (P6). P1: the bar for any history p-value is 0.025
   divided by the number of investors read to date; an investor counts from the moment its first reader starts
   (Greenblatt = the tenth). P2: no class above "paper screen" on history; the A14 Shelved rule stands. P8: an
   accepted recipe is frozen with its hash and joins `screens/` and the site; its record starts at the next
   quarter-end formation.
7. **Limits known at the start.** Auto-captions without punctuation or speaker labels (the lectures have students
   and guests: only passages clearly Greenblatt's are extracted). CLAUDE.md is loaded into every agent, so writers
   can see earlier results of other screens (the limit recorded in the weakness check). Greenblatt's 13F (Gotham)
   is a diversified quant book: recall on "conviction purchases" may not be measurable in its usual sense.
8. **Own-words documents, made precise before any of them was read (2026-12-10).** A document counts for entry and
   for the cut-date rule only when the investor is the one investor in it (the inventory lists the investors of each
   document): panels and group stock discussions are not counted, because caption text has no speaker labels and
   the quote check cannot tell whose words a passage is. Effect: Tobias Carlisle is set aside (his 16 documents are
   three-investor "Mastermind" stock pitches; he is also a control investor of the recall test and has no 13F);
   seven investors remain. Dates said are from the library manifest (copy of 2026-11-27). Splits by item 4
   (`pilot/batch3/docs.json`): Greenblatt GRE1-5 (2005) | GRE6 2024-10-24; Rochon 2022-11-12, 2024-04-25,
   2025-03-27 | 2026-03-19 (T 2025-03-27); Bloomstran 2023-04-29, 2023-09-16, 2024-04-20, 2025-04-26 | 2026-04-25
   (T 2025-04-26; four of the five are about valuing Berkshire Hathaway); Davis 2024-01-11, 2026-05-19 | 2026-06-05
   (T 2026-05-19, after the test years: backcast only); Shaposhnik 2023-02-09, 2024-04-11 | 2025-06-19
   (T 2024-04-11); Brenton 2023-12-07, 2024-11-07 | 2025-11-20 (T 2024-11-07); Pabrai 2023-05-06, 2025-05-03 |
   2026-05-02 (T 2025-05-03). Whether Brenton (Canadian mid caps) and Pabrai (Turkey, India, coal) buy mainly
   companies the test universe can hold is read from their own documents at the card stage; if not, the recipe
   stops there with that reason.
9. **Greenblatt, gates G2-G3 (2026-12-10).** Five Sonnet readers: 357 claims (51, 139, 53, 66, 48), every quote
   verbatim. Verification set seed 20261210: 222 items (152 rule-like, 60 of the rest, 10 planted); key sha256
   9aa37cc7... committed (6afc685) before the blind Opus tags. Score (`pilot/batch3/GRE/verify/SCORE.md`): planted
   10 of 10 (decisive, A13 item 6); rule-like agreement 90.6%; part 71.7% and computable 73.6% (below the 85%
   reporting bars: class lectures mix valuation, process and assignment advice, and the two readers split them
   differently). Third reading of 20 disputes: 11 rule, 9 not. Verified rules: 151 of 357 claims (price 63, process
   36, buy 32, avoid 11, size 7, other 2; computable yes 37, proxy 50, no 64). Card writer started on GRE1-GRE5 only.
10. **Greenblatt, gate G4 card (2026-12-10).** `pilot/batch3/GRE/card/CARD_v1.md` (Opus, writing set GRE1-GRE5 only;
   check `CHECK_v1.md`): 64 rules (buy 15, price 23, avoid 6, sell 0, size 4, process 16); 242 claim ids cited, all
   exist; 150 of the 151 verified rules cited (GRE4-C007 noted by the caller). One open contradiction (momentum /
   five-year losers), in none of buy, price or sell as he practises them. No sell rule is stated: the recipe's sell
   part will be tagged 13F or convention. TWO FORMS, fixed here before the held-out document is read: (a) his own
   practice (value estimate, 50-60% of worth, five to eight positions) is judgement on normalized earnings and is
   NOT a screen; (b) the ranked formula he states for people who cannot value companies (rank on pre-tax return on
   tangible capital + rank on EBIT / enterprise value, largest 1,000 companies, financials left out, about 30
   stocks, each held about a year, trailing earnings) IS computable as stated. The recipe (G6) is form (b) with the
   20% return-on-capital line and the 6% bond floor as stated numbers; form (a) is listed under "not captured".
   Recall (G8) reads Gotham's 13F, which is a 900-name quantitative book: per A6 it is not used for thresholds, and
   the recall verdict is reported with that limit. NEXT GATE G5 needs the held-out document GRE6, which is only on
   the PC (bridge not connected on 2026-12-10).
11. **Davis, gates G2-G4 (2026-12-10).** The two writing documents are in the research store (same videos as the
   library documents; staged and hashed before reading, c16b201). Two Sonnet readers: 172 claims (59, 113), every
   quote verbatim. Verification set seed 20261211: 82 items (35 rule-like, 41 of the rest, 6 planted by A13 item 9);
   key sha256 b249fa9d... committed (7b53a7e) before the blind Opus tags. Score: planted 6 of 6 (decisive); rule-like
   agreement 89.5% (bar 90), part 84.2%, computable 85.5%. Third reading of 8 disputes: 4 rule. Verified rules: 33
   of 172 claims (process 18, buy 5, size 5, price 3, avoid 1, other 1; computable yes 1, proxy 6, no 26). Card
   `pilot/batch3/DAV/card/CARD_v1.md` (Opus; label THIN): 22 rules (buy 4, price 3, avoid 1, sell 0, size 4, process
   10); three open contradictions, one in price and one in sell. One selection rule carries a number (price to
   earnings at most 14 or 15). NEXT: held-out document DAV3 (PC only), gate G5; then the measured screenability
   count (R1.3: at least half of the selection criteria computable, and they alone select 10 to 300 stocks) by the
   recipe writer and a blind checker. No recipe is written before both.
12. **Texts not reachable on 2026-12-10.** The PC bridge was not connected during the whole session. Waiting on the
   PC: held-out documents GRE6 and DAV3; all documents of Rochon, Bloomstran, Shaposhnik, Brenton, Pabrai; every
   WRDS step (recall, scorecard). The Drive connector is not used for transcripts (CLAUDE.md rule).
13. **Texts fetched and read (2026-12-10, PC connected 02:53 UTC).** 20 library documents fetched and hashed
   (9b851ed) before reading; 20 Sonnet readers (every quote verbatim); blind Opus checks per investor with keys
   committed first (187d89a, 9fa741a); third readings; cards (Opus); held-out tests (Opus). Numbers in
   `pilot/batch3/OUT_OF_SCOPE.md`. Held-out gate (P5, 70%): Greenblatt 47%, Davis 30%, Rochon 68%, Shaposhnik 56%,
   Brenton 69%, Bloomstran 57% = all six FAIL; no recipe was written for anyone. Brenton's planted test read 8 of 10:
   one altered-number plant had its number outside the quote the verifier sees (cannot be caught by construction);
   noted, not re-scored, since the batch is withdrawn.
14. **SCOPE CORRECTION BY THE USER (2026-12-10): A17 IS WITHDRAWN.** User: "please don't do monish pabrai", then "we
   only agreed to do top performing investors (those with materials)". The entry rule of item 2 (record rules not
   applied) was this file's own reading of her direction and was wrong. In scope are only investors on the roster by
   the record rule (A12, roster of 15) who have materials. None of the seven batch-3 investors is on it. Consequences:
   (a) batch 3 stops here: no recipe, no recall, no back-test, no screen, nothing on the site; the files stay as a
   record marked out of scope; (b) the site text returns to nine investors read (the seven were never part of the
   roster and no test was run on them); (c) item 10's recipe form for Greenblatt is void; (d) roster investors not
   yet read: Greenberg, Robotti, Sacerdote, Singer (about one long document each), August (two short articles),
   Harnisch (nothing). One document cannot be split into a writing set and a held-out document, so P3 and P5 cannot
   be applied to them until more material is in the library. No reading is started without the user's word.

## Addendum A18 (2026-12-10): Robert Vinall added on the user's word

1. **User direction.** After the look-up `NEAR_ROSTER_WITH_MATERIAL_2026-12-10.md` the user wrote "do rob vinall".
   Vinall (RV Capital) joins the roster (16). Record: he passes rule v3 with the 1-point margin in the scan of all
   filers (eq_rec_scan_v1: long rank 0.98, 2021-25 14.1% a year against 14.3%, ahead in 3 of 5 years). He was set
   aside on 2026-11-20 as judgement-led; that grading is not a bar here, the measured gate R1.3 decides at the
   recipe step.
2. **Documents (fixed before reading).** Six own-words documents on stock picking in the library: VIN1 investor
   meeting 2017-01-28, VIN2 talk 2017-06-14, VIN3 investor conference 2018-01-27, VIN4 interview 2019-04-05, VIN5
   interview 2019-04-12, VIN6 interview 2026-09-20. Left out: library documents 429 and 431 (panels with fund
   allocators) and 428 (on starting a fund, not on stock picking). Two of the six are just under 5,000 words (4,508
   and 4,860); four are above, so the material bar of three is met. Hashes in `pilot/batch4/docs.json`.
3. **Split (P3).** Held out: VIN6, the latest. The card is written from VIN1-VIN5 only; cut date T = 2019-04-12. His
   rules are therefore dated 2017-2019: back-test years 2020-2025 come after they were stated, 2010-2019 are a look
   back. Any report prints the two parts apart.
4. **Gates.** As registered (A10, A13 items 6 and 9, P1-P8): claims by one Sonnet reader per document with quotes
   script-checked; blind Opus check with planted items (key committed before the tags; a planted number that is not
   in the quote shown to the verifier is void, as noted in A17 item 13); third reading of disputes; card; held-out
   test as a GATE (70% of held-out rules matched, no open contradiction in buy, price or sell; fail = no recipe);
   then recipe with a blind second writer, R1.3 count, recall, back-test in the A16 format, freeze.
5. **Counting (P1).** Investors read = ten (the nine of the pilot and Vinall): bar 0.025 / 10 = 0.0025. The seven
   read under the withdrawn A17 are outside the roster and produced no test; with them the bar would be
   0.025 / 17 = 0.0015. Any back-test report prints both bars.
6. **Known limits before reading.** His US filing holds about 13 names and starts in 2019, and much of his fund is
   outside the US: the recall test may have too few counted purchases to be judged, and part of what he buys is
   outside the test universe (largest US companies). Captions have no punctuation.
7. **Vinall, gates G2-G5 (2026-12-10).** Six Sonnet readers: 508 claims (170, 67, 73, 35, 69, 94), every quote
   verbatim (three readers were re-run after a wrong folder path in their briefs; they had read nothing). Blind Opus
   check, seed 20261220, key c9de0c51... committed (006b853) before the tags: planted 9 of 10 (decisive; all five
   planted numbers are inside their quotes); rule-like agreement 79.4% (bar 90, reported), part 80.7%, computable
   83.9%. Third reading of 64 disputes: 29 rule. Verified rules: 173 in the writing set (process 74, buy 51, avoid
   15, sell 15, price 8, size 8, other 2; computable yes 4, proxy 61, no 108) and 27 in the held-out document. Card
   v1 (`pilot/batch4/VIN/card/CARD_v1.md`, Opus, VIN1-VIN5): 58 rules (buy 14, price 6, avoid 9, sell 6, size 6,
   process 17), three open contradictions inside the writing set (company size, selling on price, visit length).
   **Held-out test (`VIN/heldout/heldout_result.json`, fresh Opus): 22 of 27 VIN6 rules matched (81%, bar 70%):
   buy 8 of 8, avoid 2 of 2, process 10 of 11, price 2 of 6. Two OPEN contradictions: buy (2026: companies that
   need not be huge winners, against the card's long growth runway) and price (2026: valuation is the reason "above
   any other" for his China holdings, against price given less weight than quality and people). Gate G5 as
   registered = coverage AND no open contradiction in buy, price or sell -> FAIL. No recipe is written (P5).**
   Notes for the record, no rule changed: (a) the four price misses are one idea the earlier talks do not state, a
   target of 15% a year from cash paid out plus earnings growth; (b) with the latest document held out (P3), a
   change of view in that document can never be recorded on a card written from the earlier ones, so the
   no-open-contradiction half of the gate fails whenever an investor's view moved; whether to keep that half is the
   user's call; (c) the card states almost no numbers (no valuation multiple, no floors for growth, returns or
   ownership), so the screenability count R1.3 would be the next obstacle in any case.

## Addendum A19 (2026-12-10): purchase study (working backwards from the track record)

1. **Request (user, 2026-12-10).** "since starting with their transcripts doesn't work too well, maybe you can start
   exploring their portfolio history, which new position they bought, at what time, and how does the screening
   metrics look like at the time, that turns out to be successful. basically trying to reverse engineer based on
   their track record, whilst using the transcripts as context". Scope = the roster of 16 (A12, A18). The registered
   control group (R1; six with a 13F filer) appears as a comparison group only: it is not read, not screened and not
   added to the roster. Nobody else is entered.
2. **What it is.** An exploratory, descriptive study of 13F purchases: what was bought, what the stock's measures
   were at the quarter-end before the purchase quarter, how the purchase did against matched stocks, and whether a
   score fitted on the earlier purchases finds the later ones. It adopts no screen and labels nothing "shown"; P2
   holds (history can only reject; promotion from the live record only). Definitions = the spec
   `purchases/PURCHASE_STUDY_SPEC_v1.md` (SHA-256 fe049f9d28375ca4...), fixed BEFORE any outcome was computed. Module
   `tools/equity/wrds/eq_rev.py` 1.0.0 (code b49d9d3bd32a554c..., input e1fa79cedd121e5b...), seal-exempt job 13
   `purchase_study`; jobs `eq_rev_pull_v<n>` (pulls only) and `eq_rev_v<n>` (five report parts, the user's own file
   and its export). Trial log T005.
3. **Definitions in short (the spec decides).**
   - Books: `tfn.s34` first versions 2009-12 .. 2025-12, summed per investor over its filer numbers; weights over
     holdings matched to a CRSP common line. Purchases: NEW1 (new position of at least 1% of the book; the primary
     set), NEW (all new positions), CONV (conviction purchases R2, as `eq_conv`). Profile set per investor by a fixed
     rule (NEW1, else CONV, else NEW, 40 purchases with measures).
   - Stock set: the 3,000 largest US-incorporated common lines, price at least $1, ALL industries (wider than R3 and
     without the house exclusions, on purpose: several roster investors buy small companies and financials); R3 is
     flagged. Matched stocks = same quarter-end, GICS sector and size fifth.
   - 37 measures at the quarter-end before the purchase quarter, as places inside the sector and against the
     matched stocks. Engine functions copied unchanged from `eq_recall` 1.2.1, `eq_ref` 1.1.0 and `eq_score` 1.2.0
     (the smoke test checks that the copies are identical).
   - Outcomes: total return over 12 and 36 months from the purchase quarter-end and from the filing date (two months
     later), and while held; excess over the mean of the matched stocks; beat, winner and loser by the place inside
     the matched group. Nothing after 2025-12.
   - Tables per investor: T1 activity, T2 profile and winners against losers, T3 outcomes (p-value against 2,000
     matched random draws, 90% interval from resampling purchase quarters), T4 look-alike score (weights from
     purchases to 2016-12; recall and look-alike outcomes on 2018-2024; 2017 left out so that no outcome month is
     shared), T5 style and selection. Roster pooled and control pooled.
4. **Reading rules (spec section 8), fixed before the run.** (a) Nothing here can promote a screen: rule v3 picked
   these investors on 2011-2025 holdings returns, and the check years lie inside those years. (b) Headline = mean
   12-month excess of the profile set: 16 investors and the roster pool = 17 looks, bar 0.0015. (c) Each look-alike
   outcome line is a try under P1; the job prints the count and the bar with the ten investors read so far. (d) A
   look-alike score becomes a paper candidate only with recall lift at least 2.0 (90% interval above 1.25) AND a
   positive 12-month excess of the look-alikes, both in the check years; it is then frozen and judged on the live
   record only. (e) No weight, threshold or measure is changed after the outcome tables are seen; a later change is
   a new version, logged and counted.
5. **Where this departs from the protocol, stated.** P3 and P5 govern recipes written from documents: no recipe is
   written here, and the look-alike score is fitted to holdings, not to the investor's words, so it carries no claim
   of fidelity to what the investor says. P4's odd / even split is replaced by the time split of item 3. P6: Compustat
   figures are as restated today, dated by the announcement date; the limit is printed on every report. P7 applies to
   the back-test of any later candidate, not to this description. The stop rule of A13 item 26 (no more recipes;
   investor work analyst-led) stays in force for recipes from transcripts; this study is the data-led route the user
   asked for in their place (M7 noted: continuing is the user's word).
6. **Data and seal.** New stored sets: `rev_s34` (13F first versions of the 24 listed filer numbers), `rev_fac`
   (CRSP quarter-end price and share factor of every common line), `rev_names` (CRSP names and tickers, for the
   user's own file). Reused: the `ref_*` and `rc_*` sets of `eq_ref` and `eq_recall`. Every input is cut at
   2025-12-31 on load; US only; no 2026 month.
7. **Output.** Reports hold counts, shares, medians, means, intervals and p-values per investor and pooled: no
   company, no identifier, no row. Reports that name investors stay on the PC and in the private project doc; the
   public repo gets the code, this registration and pooled or masked summaries. **The user's own file:** one row
   per purchase with company name, measures and outcomes is stored on WRDS (`eq_rev_positions`) and copied by an
   `export` step to the user's PC (`Documents\Screenerdata\data`), where a local job writes a workbook to
   `G:\My Drive\Screener project\Investor purchases`. Claude never reads these rows. For this, `seal_check.py` now
   allows an `export` step in a seal-exempt job for the data sets the job's entry lists (`export_names`); lock id in
   SEAL_LOG.
8. **Checks before the first report run.** `tests/eq_rev_smoke.py` (copies identical; hand-checked draws, window
   returns, score, look-alikes, recall; books on an invented market incl. a share split with the real CRSP factor
   direction, two filers, a filing gap, a foreign line; measures and book flags unchanged when every input is cut
   at an earlier date; planted effects found: a skilled buyer, a random buyer, a quality premium, style against
   selection; no identifier in the text). An independent review by a separate agent comes before `report()` runs on
   real data; `pull()` may run before it (it stores holdings and prints counts).
9. **Known limits** (spec section 10): 13F shows US-listed long positions at quarter-ends, 45 days late; firm-wide
   filers; few purchases for concentrated investors; late filers have no fit years; matched stocks remove sector
   and size, not style; purchases of one investor are not independent.
10. **Transcripts as context, written first (2026-12-10, before any report run).**
    `purchases/SAID_PROFILE_v1.md` (+ `said_profile_v1.csv`): for the ten roster investors with a card, the measures
    their own words point to and the direction, with the recipe or card line (54 lines). It is set beside the
    measured profiles when the result is read; it enters no number of the study. The six investors without a card
    (Harnisch, Singer, August, Robotti, Greenberg, Sacerdote) have only their purchases.
11. **Independent check and `eq_rev` 1.0.1 (2026-12-15, before `report()` ran on any real data).** Check by a
    separate agent (Opus, high effort; `purchases/CHECK_EQ_REV_1.0.0.md`): APPROVED WITH CORRECTIONS, two must-fix,
    four should-fix, nine notes; no look-ahead found (405 measure values recomputed by hand from the raw mock inputs,
    0 mismatches; one T3 line recomputed independently, identical; fit, check and look-alike dates share no outcome
    month). Version 1.0.1: code 436bb13779256284..., input unchanged (e1fa79cedd121e5b...), lock id d87f18b3b5fcc6cf...
    The spec text is unchanged (SHA-256 fe049f9d...); where 1.0.1 makes a reading of it exact, this item is the
    record. No outcome of any investor had been computed when these were fixed.
    - **M1 (count of looks).** The bar printed in part 1 adds the control pool's look-alike lines to the tries
      (spec 8.2: "the two pools"); 1.0.0 left them out.
    - **M2 (matched stocks, spec 4).** The groups are a partition, so "the other stocks of its sector at that date"
      needs every stock of that sector and date in one group. Reading now coded: when ANY cell of a sector at a
      date has fewer than 10 other stocks, the whole sector at that date is one matched group. (1.0.0 put only the
      small cells together; it differs only for sectors of 51 to 54 stocks, where the five cells straddle the limit.)
    - **S1 (new position and spell, spec 3).** "Not held at the quarter-end before" and "filed the quarter before"
      are read from the 13F rows themselves, before a CRSP quarter-end price is required: the stock counts as held
      the quarter before when that 13F lists a CUSIP that CRSP has ever given the share line; a quarter counts as
      filed when the investor has any 13F row in it. A spell is closed only when the investor files the next quarter
      and that 13F does not list the stock. Departure from `eq_conv` 1.1.0 (which reads both from priced rows, so a
      holding without a price for one quarter came back as a new position); the job prints how many flags differ.
    - **S2 (filer numbers).** In a quarter in which one of an investor's filer numbers reports that did not report
      the quarter before, while the investor did report, no new position and no addition is counted (a change in
      reporting cannot be told from a purchase; the same reason as for a first filing). Quarters in which a number
      stops beside another are printed with their flags, which stay counted (shares can only fall there, so
      additions may be understated). With the frozen list this should touch Horizon Kinetics alone (second number
      to 2018-12); the job prints the quarters and counts.
    - **S3 (score with a whole family missing, spec 7 T4): NOT changed, reading recorded.** A weighted family with
      no measure present for a stock counts as the peer median (zero) and stays in the divisor, as the registered
      code of 2026-12-10 says. The check proposed averaging over the families present instead. Reason for keeping:
      that reading spreads the scores of stocks with missing data more widely, so more of them end among the
      look-alikes; the registered one puts fewer there (unknown counts as average). The job now prints, for every
      score, the share of scored stock-quarters and of look-alikes with such a family.
    - **S4 (while held, spec 6 and 7 T3).** Beat, winner and loser while held use the place inside the matched group
      of q over the holding window, (rank - 0.5) / stocks in the group, as every other window (1.0.0 used "above the
      median of the others" and printed no winner or loser share).
    - **Smaller points.** N5: the T4 heading says that the lift's interval resamples single purchases, which come
      in clusters, so it is on the narrow side (the gate itself is unchanged). N6 (spec 6): an open spell ends at
      the last quarter-end at which the position is reported; when reports break off (a missing filing, or a
      quarter without a price), that is earlier than the investor's last filing, and the user's file now says
      "reports break off" instead of "still held". N7: a docstring. N9: the direction of the CRSP share factor is
      read from the data (the same known split as for the price factor) instead of assumed. Also: a 13F row without
      a CUSIP matches no share line.
    - **Accepted as limits (not changed).** N1: the estimate-revision measure (and the forward earnings yield only
      if the unadjusted estimates table were unreadable) sets I/B/E/S estimates on the share basis of the pull date
      against prices on the 2025-12 basis: for a stock that split in 2026 the measure is off by the split ratio (a
      copied engine function, the same in `eq_recall` and `eq_score`). N2: the 13F holder count is missing at
      2025-12; no purchase uses that date. N3: a report part is about 45,000 characters at most (cap 60,000); four
      investors per part stays. N8: for an investor with one new position the T1 "first weight" is that holding's
      weight (no name is printed).
    - **Tests.** `tests/eq_rev_smoke.py` now holds the six cases of the check (count line; sectors of 8 to 80
      stocks; a price gap; a filer number starting and stopping; a whole family missing; the place while held
      recomputed from the returns) and the share-factor direction both ways; ends REV SMOKE OK.
    - **Run order.** `eq_rev_pull_v1` was queued on 2026-12-15 under 1.0.0 (`pull()` is identical in 1.0.1; it
      stores holdings and prints counts). `eq_rev_v1` (the report) runs 1.0.1. No `report()` ran under 1.0.0.

12. **Run record (2026-12-22).** Pooled figures: `purchases/PURCHASE_STUDY_RESULT_2026-12-22.md`. This repository is
    public, so the report that names investors stays on the user's PC (`runner\results\eq_rev_v1.txt`, 179,897
    bytes, sha256 fe891ef264fd43c8...ce36e23e1) and the write-up per investor is a private project doc
    (`claude/equity_purchase_study_2026-12-22.md`).
    - **Runs.** `eq_rev_pull_v1` ran 2026-12-20 20:20 PC time after the user's WRDS login (the runner had made 157
      failed logins from 15 to 20 December): rev_s34 79,307 rows, rev_fac 302,863, rev_names 87,839, all pulls
      complete. `eq_rev_v1` (eq_rev 1.0.1, seal check PASS, lock d87f18b3b5fcc6cf...) finished 2026-12-21 19:07 PC
      time at the fourth attempt; attempts 1-3 were broken off because the PC slept (no code error; the report on
      record is the fourth attempt's, complete in one run). Seven steps, 520 s. `eq_rev_positions` (9,639
      rows, 106 columns) was exported to the user's PC by the runner and is read by nobody else.
    - **Plumbing.** 189,025 stock-quarters; outcome figures over the whole stock set: beat 49.6%, top and bottom
      fifth 20.0%, mean excess +0.00. S1: 142 new-position flags dropped, 0 added. S2: one stop quarter (flags
      counted 16 / 7), no start quarter. Additions identical to `eq_conv_v2` for the 15 investors in both jobs; new
      positions 0 to 15 lower (S1).
    - **Headline (spec 8.2).** Roster pool: mean 12-month excess of the profile sets +6.5 points (n 2,526, p 0.0005,
      90% interval +4.5 to +8.5; beat 54.4%, median +0.6). Control pool: -0.3 (n 430, p 0.5612, -2.5 to +2.0). 13 of
      16 roster investors have a measured headline (mean +6.1, 9 above zero); two of them and the pool clear the bar
      of 0.0015; three have fewer than 20 purchases with an outcome. From the filing date (NEW1): roster +7.1, control
      -1.0. By purchase years: roster +2.6 / +6.7 / +10.7, control +3.2 / -0.9 / -3.5.
    - **Profile and style (T2, T5).** Pooled gaps against same-size sector peers are within -0.03 to +0.08 on every
      measure and none reaches the weight floor; "worked minus did not" is within 0.03 on every measure (12 months).
      Purchases +8.0 = same-profile stocks -0.0 + selection +8.1 (+5.3 to +11.0); in the check years +9.3 = +1.2 +
      8.1 (+4.1 to +12.2).
    - **Look-alike scores (T4).** 12 outcome lines of 7 investors = 12 tries under P1. Lift on the check purchases
      0.91 to 3.10; look-alike 12-month excess -1.3 to +3.1 points, largest Newey-West t 1.0.
    - **Paper candidates (spec 8.3): two**, both P scores (look-alike excess +0.5, t 0.18, and +2.5, t 0.59). Frozen
      as run (weights = `weights_from` of eq_rev 1.0.1 on the investor's purchases to 2016-12; sha256 of the report's
      weight lines 2a8b89b1a2ae1812...bce6bef379 and 32c86cc5d92557e0...dc6f71e8f; names in the private note). Judged
      on a live record only; no live record is built, and none is started without the user's word.
    - **Count (P1).** After this run the bar for any reading of the ten investors read so far is 0.025 / 22 =
      0.00114 (printed by the job). No look-alike line is near it.
    - **Reading (spec 8).** No screen is promoted, no class changes, T005 has no verdict. The roster's purchases were
      ahead of matched stocks on history and the control group's were not; the measures at the time of purchase do
      not carry that gain.
    - **User's file.** Local PC job `rev_workbook_v1` (queued 2026-12-22) builds the named workbook in
      `G:\My Drive\Screener project\Investor purchases` from the exported file; counts only come back.

## Addendum A20 (2026-12-22): verified criteria (said and done) and the screens built from them

1. **User request (2026-12-22)**: compare what the investors say in their transcripts (philosophy, type of
   business) with their purchase records, keep what is verified, and build a screen for future stocks from it.
   Spec: `verified/VERIFIED_CRITERIA_SPEC_v1.md` (written and pushed before any reading of this step); reader brief
   `verified/BRIEF_SAID_v1.md`; trial T006.
2. **Departures, on the user's word**: the stop rule (A13 item 26, M7) is overridden again; for the screens of this
   step the held-out gate (P5) is replaced by the check against the purchase record. P1, P2, P6, P8 stand; P3 is
   kept as a date tag ("early" = said on or before 2016-12-31; the study's check years start 2018-03).
3. **Said side**: every roster investor with a document and a measured profile (at least 20 profile-set purchases
   with measures in `eq_rev_v1`). Sources: the pilot's cards and verified claims, and the folder "Investor Materials
   2026-12 - Transcripts" (311 written documents and further transcripts collected by the user after 2026-12-10).
   Readers get documents and the measure dictionary and nothing about purchases; exact quotes are script-checked; a
   second reader checks every mapping.
4. **Did side**: `eq_rev_v1` table T2 per investor, and one more descriptive WRDS step `eq_ind_v1` (industry shares
   of the purchases, quartiles of raw values and places; no return; statistics only).
   *Code record (2026-12-22, before the job ran)*: the step is the function `industries` of `eq_rev` 1.1.0 (code
   sha256 dcee55a9cf8c62f73a6e89f8dae939a29544a4b1a203b4770b5f7c0f5e4408a6; input block unchanged e1fa79cedd12...;
   1.0.1 was 436bb137...), job `eq_ind_v1` (five steps, `industries(load, save, out, part=1..5)`; seal entry
   `purchase_study`, new name pattern `eq_ind_v<n>`, no export). `pull()`, `report()` and `positions()` are unchanged:
   on the smoke-test data the 971 printed lines of the report are identical before and after apart from the version in
   the five part headers. It reads the stored sets only, prints shares of purchases by GICS sector, industry group
   and industry (cells of 3 or more purchases; early = purchases to 2016-12, late = from 2018-03) and the quartiles
   of the purchases' raw values and places per measure, pooled and per roster investor with 20 or more purchases;
   no return, no company, no row. Test: `tests/eq_rev_smoke.py` section 6b.
5. **Verdict rule** (spec section 6): verified = his purchases sit at least 0.05 on the stated side against stocks of
   the same sector and size, or at least 0.10 on the stated side of the sector middle, and do not reverse in the
   check years; against = the mirror image; class A = said early and confirmed in the check years.
6. **Screen rule** (spec section 7): at least three verified criteria with an explicit or direct mapping and a
   public-data form; each criterion = on the stated side of the sector middle among the 3,000 largest companies of
   the public panel; list ordered by the match score; paper portfolio = the first 20, equal weight, quarterly, first
   formation 2026-12-31; frozen by hash at deployment.
7. **No return is computed.** Paper screens, judged live only; the page states that in the purchase study stocks
   that looked like these investors' purchases did not beat their peers. Every screen put live adds one try (P1).
8. **Public and private**: method, code and criteria in plain words are in this repository; statements with quotes,
   verdict tables with the study's figures and industry tables are private.

9. **Run record, part 1 (2026-12-22; pooled counts only, this repository is public).**
   - *Said side.* Eleven reader runs (one model, the brief `verified/BRIEF_SAID_v1.md`, no knowledge of purchases) on
     121 documents of nine investors: 1,476 statements, every quote found in its document by script; 371 statements
     mapped to a measure. Second reader (a stronger model, the brief `verified/BRIEF_SECOND_v1.md`, three runs split
     by investor, no knowledge of purchases): keep 274, change 80, drop 17. Applied by the rule fixed before it ran:
     67 changes touch only the mapping kind or the status (the weaker holds), 5 take the second reader's measure
     (the quote names the figure), 8 mappings removed, 17 drops removed; 346 mapped statements remain. Reading of the
     rule, stated here: a "change" whose measure and direction equal the first reader's leaves the mapping in place.
     For the investors with a card the rows of `purchases/said_profile_v1.csv` were used as they stand.
   - *Did side.* `eq_ind_v1` ran on WRDS on 2026-12-22 (eq_rev 1.1.0, 5 steps, 423 s; statistics only). Its report
     names investors and stays private (sha256 98dcf0dc16c3167e...ed59c0f6).
   - *Verdicts* (spec section 6, on the report's printed two-decimal figures): 104 criteria of 13 investors: 52
     verified (13 class A, 39 class B), 17 against, 17 not shown, 14 not measured, 3 said both ways, 1 mixed. Of the
     52 verified, 36 have an explicit or direct mapping and a public-data form.
   - *Sector statements*: two stated fields confirmed (at least four fifths of the purchases inside); no stated
     exclusion could be confirmed, in one case because the tables do not print small cells.
   - *Screens* (spec section 7: at least three verified criteria with an explicit or direct mapping and a public
     form): four investors, and a fifth whose field the public data does not cover (defined, not switched on).
     Criteria frozen by hash in `screens/data/verified.json`: `v_nyg` c8bd7fa7c8475fbf...; `v_rob` b835983bbbfdfde3...; `v_zla` 98cb1cf58584e72d...; `v_kan` aa5cb42a375cdd58...; `v_pil` 3caed69d4a66fb9a.... Engine `screens/ver.py` (ver-live-1.0.0),
     screens-1.2.0; public tables `tools/equity/verified/make_spec.py`, `sectors.py`, page texts `make_text.py`.
     Closed here, before any run on real data: a sector needs 10 companies with the figure for a place to exist; the
     stock set is the 3,000 largest companies with a known industry code; eleven broad sectors from SIC ranges
     (`ver.BROAD`); public forms of the measures as listed at the top of `screens/ver.py`.
   - *Rehearsal before switching on*: workflow `screens_dry.yml` runs every screen on the real data and prints counts
     only (figures available, rule passes, list length); it computes no return and builds no site. Whether a screen
     is switched on depends on that plumbing check alone; the replay of the last two years is first seen on the site
     after switching on, as for the earlier screen, and decides nothing.
   - *Counting (P1)*: each screen switched on adds one try to the 22 counted after `eq_rev_v1`.

10. **Run record, part 2 (2026-12-22): rehearsal, code check, switch-on.**
   - *Rehearsal 1* (`screens_dry.yml`, run 51148018575, counts only): the site's data holds 1,756 companies above the
     floors with a known industry (42 financial, 21 property), so "the 3,000 largest" is in practice the whole panel
     above the floors; the page texts say so. Companies meeting every rule: 39, 89, 7 and 17 for the four screens.
   - *Independent code check* (`verified/CHECK_VER_CODE_2026-12-22.md`): APPROVED WITH CORRECTIONS, no must-fix but
     the universe wording. Applied before switch-on: the frozen hash is required for every spec of the file and now
     also covers the engine version and the sector map; the test pins the criteria hashes and the hashes of
     `screens/ver.py`, `kan.py`, `base.py`; return on capital needs a net plant figure (as in the study); a company
     without a debt tag is counted as having none and says so; a sealed formation records that the first 20 are held;
     list changes are reported over the held 20; one bad spec is skipped and reported and cannot stop the other
     screens; texts for loss years, ten-year figures, the universe.
   - Criteria hashes after these corrections (the criteria themselves unchanged): `v_nyg` 63e72fdf825c8995...; `v_rob` 313e149e6aad1e50...; `v_zla` 64cb0f5c1200cd09...; `v_kan` 2c986cd373b522f2...; `v_pil` f91df4ad7b482c5e....
   - *Rehearsal 2* (run 51150000707, corrected code, with the replay of the eight past quarter-ends in counts only,
     4.6 minutes): companies meeting every rule 38, 83, 7 and 17; the paper portfolio holds 20, 20, 7 to 9 and 14 to
     20 names at the past quarter-ends; the frozen Kantesaria screen's counts are identical to its last live run.
     No return was printed or read.
   - *Switched on* 2026-12-22: `v_nyg`, `v_rob`, `v_zla`, `v_kan` (screens-1.2.0, ver-live-1.0.0), first formation
     2026-12-31. `v_pil` stays defined and off. Tries counted under P1: 22 + 4 = 26. Public result note
     `verified/VERIFIED_CRITERIA_RESULT_2026-12-22.md`; the per-investor tables are private.
   - *First live run* (screens.yml 51153544770, 2026-12-22 19:52 UTC, 4 minutes): all four screens and the frozen one
     ran; one snapshot sealed per screen (scan 2026-11-30), no formation yet (the first is the list of 2026-12-31);
     site deployed. The page code was rendered for every screen and view against a stub page with invented companies
     (no error, no empty field). Full test suite: everything passes but one known unrelated check of this container
     (`gm_sources_smoke` T6, local holidays).
   - *Descriptive, first seen after switching on, decides nothing*: the re-run of the eight quarter-end lists
     2024-12-31 to 2026-11-30 (accounts as filed, equal weight, before costs; the criteria were fixed with these
     years in view): `v_nyg` +42.3%, `v_rob` +23.4%, `v_zla` +61.8% (7 to 9 names), `v_kan` +42.2%, against all
     companies of the set +27.8% and SPY +27.3%; the frozen `kan` +14.8% against +24.6%.
11. **Version 2 of the reading (registered 2026-12-23 before its documents were read; user's word "continue").**
    Scope, method and consequences: `verified/VERIFIED_CRITERIA_SPEC_v1.md` section 10. In short: the 21 library
    documents behind the earlier rule tables (Hohn, Stahl, Druckenmiller, Sosin, Kantesaria, two Zlatev interviews)
    are read afresh under the same brief, and every file version 1 left unread for Pilecki, Nygren and Fitch, and
    Robotti; same second reader, same verdict rule on the same purchase tables, same screen rule; a screen whose
    criteria change becomes version 2 and replaces version 1 before the first formation; every new or changed screen
    adds one try; no return decides anything.
    **11a. Public forms fixed before the verdicts (2026-12-23).** The first readers of version 2 finished (227
    documents, 1,960 statements, every quote found by the script, 594 statements mapped to a measure). Before any
    second-reader answer was applied and before the reconciliation of version 2 was run, the public form of every
    measure the live engine does not compute yet was fixed in the specification (section 10a: sg, opm, gm, roe, lev,
    ag, acc, sp, dgm, dy; mom and p02 only if the panel carries the months; pio not built), following the purchase
    study's definitions. A form is built only when a screen needs it; the sixteen existing forms and the hashes of
    screens whose criteria do not change stay as they are. One clarification was given to the second readers in the
    task text, not in the brief: a statement about why he shorts a stock is not a statement about what he buys.
12. **Run record of version 2 (2026-12-23).**
   - *Reading.* 17 blind reader runs (Sonnet) on 227 documents: the 206 files version 1 had left unread for Pilecki
     (48), Nygren and Fitch (151) and Robotti (7), and the 21 library interviews of Hohn (2), Stahl (3), Druckenmiller
     (6), Sosin (3), Kantesaria (5) and Zlatev (2), cleaned of line anchors. 1,960 statements, every quote found by
     the script (0 not found, 0 over 40 words); 594 mapped to a measure. One reader reported that it might have
     skimmed parts of two long transcripts and read them again without a gap (9 more statements, none mapped).
     Six blind second-reader runs (Opus) on all 594: keep 456, change 94, drop 44; by the application rule 539 mapped
     statements remain. Both versions together: 348 documents, 3,436 statements, 965 mapped, 885 after the second
     reader. No WRDS run, no return.
   - *Verdicts by the unchanged rule* (pooled; the per-investor tables are private): 128 criteria (104 in version
     1): verified 59 (52), of which class A 14 (13); against 25 (17); not shown 24 (17); not measured 14 (14); said
     both ways 5 (3); mixed 1 (1). Verified with a clear mapping and a public form: 40 (36). Stated sector
     exclusions confirmed: 7, all of one investor (0); stated fields confirmed 2 (2).
   - *Consequences, as fixed in item 11.* `v_nyg` version 2: size left out (said both ways: one statement of 2024 on
     the very largest companies stands against the rule "only big businesses"), 6 criteria. `v_rob` version 2: a
     smaller company added (one statement in a talk version 1 had not read; verified), 6 criteria. `v_kan` version 2:
     a high operating margin and sales growth of the last year added (interviews read afresh; verified), 10
     criteria. `v_hoh` NEW: return on capital, loss years (both from the earlier rule table), size (fresh reading),
     and his stated industry exclusions, each confirmed. `v_zla` unchanged, same hash. `v_pil` version 2 (cheap on
     book value added, 4 criteria), still off. No screen: Greenberg 2, Stahl 2, Sacerdote 1, Druckenmiller 1, Sosin 0.
     Nothing was chosen: the lists follow from the reconciliation script, whose version-1 tables it reproduces
     exactly when run on the version-1 inputs.
   - *Code.* `screens/ver.py` ver-live-1.1.0: the forms of `sg` and `opm` as registered in item 11a; rule name in
     the hash unchanged (ver-live-1.0.0). On 114 sample cases the existing figures are identical before and after.
     `screens/run.py` screens-1.2.1: a screen whose rules change keeps the snapshots and formations of the earlier
     rules in the ledger under their own name; no comparison across the change; a replay quarter is live record
     only when the ledger holds its list under the current rules. `tests/screens_smoke.py` pins the new hashes
     (PIN_SPEC), the replaced ones (PIN_V1) and the code.
   - *Hashes.* `v_nyg` v2 4951ba171b7bbfae... (v1 63e72fdf825c8995...); `v_rob` v2 d0cba572701eda93... (v1 313e149e6aad1e50...);
     `v_zla` v1 64cb0f5c1200cd09... (unchanged); `v_kan` v2 ffceda220b5c0863... (v1 2c986cd373b522f2...); `v_hoh` v1
     4955c0af980760b4...; `v_pil` v2 d6ebbf9f756eb6a8... (v1 f91df4ad7b482c5e...). Version 1 ran on the site on 2026-12-22 and
     2026-12-23 (one snapshot each, scan 2026-11-30) and formed no list.
   - *Rehearsal 1* (`screens_dry.yml` run 51250973391, commit 6ba1677, counts only): 1,756 companies; meeting every
     rule: `v_nyg` 63, `v_rob` 49, `v_zla` 7, `v_kan` 11, `v_hoh` 235, `v_pil` 3; frozen `kan` 14. Every rule that
     did not change passes the same number of companies as in the version-1 rehearsal, up to one day's data.
   - *Independent code check* (`verified/CHECK_VER_CODE_V2_2026-12-23.md`, Opus, on a separate copy): APPROVED WITH
     CORRECTIONS. Must-fix: the industry codes and the page text of the Hohn exclusion disagreed (telephone
     carriers, health plans, brokers, truck bodies, power producers); a rule title claimed more than the rule.
     Applied, with seven smaller items, before any run on the site; the hash of `v_hoh` in the line above is the
     corrected one (the rehearsed first one was 4b92e43ab17f6104...). Each corrected exclusion was checked again
     against the private industry table by the rule of spec section 6.
   - *Rehearsal 2* (run 51252642884, commit 6542538, counts only): the same counts, `v_hoh` 238 (1,568 companies
     outside his excluded industries). No return was printed or read in either rehearsal.
   - *Counting (P1).* Three changed screens on the site and one new one: 26 + 4 = 30 tries.
   - *Known and left as it is.* The field of `v_pil` (not on the site) includes health plans (SIC 6324), which the
     sector map classes as health care: to be corrected before that screen is ever switched on. A file named as the
     Q1 2025 letter of one investor holds the Q3 2025 letter; two files hold only a page blurb; two commentaries have
     broken text and gave no quote.
   - *On the site* 2026-12-23 05:14 UTC (`screens.yml` run 51253629649, started by hand, 4 minutes): `v_nyg` v2 63
     companies meet every rule, `v_rob` v2 49, `v_zla` 7, `v_kan` v2 11, `v_hoh` 238, the frozen `kan` 14. The ledger
     keeps the one version-1 snapshot of each changed screen under "earlier rules" and holds one snapshot of the new
     rules (scan 2026-11-30); no formation yet (the first is the list of 2026-12-31); site deployed. The page code
     was rendered for every says-and-does screen and view against a stub page with invented companies (no error, no
     empty field). Full test suite: everything passes but the known unrelated check of this container
     (`gm_sources_smoke` T6, local holidays).

## A21. Forward purchase study (2026-12-24; registered before any code, pull or outcome)

User 2026-12-24 ("pls proceed") = her go for NEW_SYSTEM_PLAN_v0.1. Step 2 of that plan is one WRDS study over all
concentrated 13F filers, 2010-2025, with investors chosen by rules that look only backward.

1. Specification: docs/research/equity/newsys/FORWARD_PURCHASE_STUDY_SPEC_v1.md (pickers by structure; NEW1 purchases
   and exits; groups All, specialists in and outside their home sector, thirds by shrunk earlier record, the
   hindsight roster as a comparison; event tables and calendar portfolios against similar stocks; what may be
   printed; reading and consequence; order of work; limits). Trial T007.
2. It is a registered descriptive job in the sense of gate G8 (it reads US 2011+ under the seal's exempt list); the
   exempt entry `forward_purchase_study` (module `eq_wf`) is written with the code hash after the independent check
   and before the first run.
3. It decides one thing by the rule of its section 8: the starting weight of the purchases family in the new system
   (40% or 10%). It promotes no screen, changes no class, and no figure of it is a try under P1 (no screen, no
   recipe). Two candidate signals are read (specialists in their home sector; the top third by earlier record).
4. The data sets of A19 on WRDS are reused where they fit; new pulls are named `wf_*`.
5. The run record (as built, hashes, run dates, result) is added below as item 6 when it exists.
6. Run record, part 1 (2026-12-24, before any pull).
   (a) As built: newsys/FORWARD_PURCHASE_STUDY_AS_BUILT.md. Module tools/equity/wrds/eq_wf.py, VERSION eq_wf-1.0.3,
       code 6f974c7907300b5130688355925fc4f7f805cd0e79fa231d30c2bcf11750ec8a (no frozen input block). It imports eq_rev 1.1.0
       (code dcee55a9cf8c62f7..., input e1fa79cedd12...) and calls its functions unchanged. Jobs
       tools/wrdsq/jobs/eq_wf_pull_v1.json and eq_wf_v1.json. Test tests/eq_wf_smoke.py (1,847 checks; 39 of 39
       copies with a planted fault fail it), part of tests/run_tests.py.
   (b) Spec amendments 1 to 3 (sections 11 to 13), each written before any pull: halves of the kept months and at
       least 60 months for a reading; S-own by home sector (described) and the tested 12-month form for the live
       signals; hidden lines that cannot be worked out by subtraction.
   (c) Seal: tools/equity/seal_check.py amended before any run: `imports_exempt` (an exempt module may import another
       exempt module whose code hash and input hash its entry pins; no chains) and Z5 (a second copy, a directory or
       a compiled file of the same name is refused). Every earlier job keeps its line (75 PASS, 5 REFUSED before and
       after); the two eq_wf jobs PASS. Exempt entry `forward_purchase_study`. Lock id 1a2b8ff8ea59fc41... (was
       b39d650578591a70...). SEAL_LOG entry of 2026-12-24.
   (d) Independent check: newsys/CHECK_EQ_WF_2026-12-24.md. Builder: Opus. Checker: Fable at effort high, on a copy
       in which the lead had planted three defects the builder's test could not see, without being told: 3 of 3
       found (bar: 2). Four passes: 1.0.0 approved with corrections; 1.0.1 approved to run on two conditions; 1.0.2
       pull approved, report not yet; 1.0.3 report approved. At every pass the checker rebuilt timing, groups and
       calendar months on its own: 0 mismatches. Open and not blocking: X2 (half lines and nested lines, handled by
       spec section 13 until the next version of the module).
   (e) The runner's copy of eq_rev.py was read back on 2026-12-24: sha256 8dcf46f3e187..., identical to the
       repository's file. To do at deployment: write eq_wf.py to the runner's lib folder, read it back and compare,
       and list that folder once (names only) for a copy, folder or compiled file that would shadow a module.
   (f) Order of the run: `eq_wf_pull_v1`, then `v1b` and `v1c` (resumable, 6,000 seconds each, about four hours in
       all); the pull's row counts are read; then `eq_wf_v1` (the report, one run).
   (g) Not queued on 2026-12-24: the user's PC was off the bridge. The result is added as item 7.
6a. Run record, part 2 (2026-12-25 UTC; times in UTC, the PC's clock is seven hours behind).
   (a) Deployed and queued on 2026-12-24 06:43: eq_wf.py on the runner's lib folder, read back identical (sha256
       6f974c79...ec8a); that folder holds no folder, second copy or compiled file named eq_wf or eq_rev;
       `eq_wf_pull_v1`, `v1b`, `v1c` queued.
   (b) The pull ran on WRDS on 2026-12-24 from 06:46 to 07:01 and took 783 seconds, not hours: 61 sets `wf_m`
       (2,786 to 7,998 manager rows a quarter-end, 2009-12 to 2024-12) and 60 sets `wf_h` (148,763 to 427,488 holding
       rows, 2009-12 to 2024-09), "ALL PULLS COMPLETE"; `v1b` and `v1c` each confirmed it. The lead read the pull's
       result only on 2026-12-25 01:52, after the PC had been off the bridge for 18 hours. The estimate of "about
       four hours" in (f) was wrong, and so was the lead's message of 24 December that the pull had been stopped one
       hour into four.
   (c) Before the report the two lib files were read back again: identical (eq_wf 6f974c79..., eq_rev 8dcf46f3...).
       The job file passes the seal check (lock 1a2b8ff8...).
   (d) `eq_wf_v1` queued 2026-12-25 01:54, read back identical; the runner started it at 02:01. Its result file is
       not read before OPEN-W and OPEN-R of the system registration are registered (its 16.10); the proposal for
       both (newsys/PROPOSAL_OPEN_W_R_2026-12-25.md, section 0) says so, and so does the referee's brief.
7. Result (2026-12-25; newsys/FORWARD_PURCHASE_STUDY_RESULT_2026-12-25.md; report kept as
   newsys/study_run/eq_wf_v1_report.txt, counts and pooled statistics only, sha256 e3f45ec9e900...8decd8).
   (a) One run of `eq_wf_v1`: started 2026-12-25 02:01 UTC, result file dated 02:03:12 UTC, 66 seconds on WRDS, eq_wf
       1.0.3 (the report prints its own sha256 6f974c79...ec8a), eq_rev 1.1.0 imported, every input cut at 2025-12-31.
   (b) Read by the lead at 03:29:43 UTC, after commit 1fc91c8736b4 (03:29:28 UTC) had put the system registration
       v1.4 on origin/main (its 17.0 has the full account of what was staged before).
   (c) Sample: 283,808 filer-quarters, 120,719 pass the book test, 81,600 picker quarters, 158,733 new 1% purchases
       by 3,395 pickers over 52 purchase quarter-ends, 149,770 exits.
   (d) Deciding reading (spec section 8). S-own: +2.77% a year, t 2.69, 165 months, halves +1.41 / +4.15: EDGE
       SHOWN. R-top: +0.82% a year, t 0.89, 141 months, halves +0.54 / +1.12: edge not shown. CASE A: purchases
       start at 40 (all on the specialist signal), figures 40, judgment 10, sector drivers 10.
   (e) Described, deciding nothing: all pickers +0.99% (t 1.96); non-specialists +0.73%; the bottom third by
       earlier record +1.31% against the top third's +0.82%; the hindsight roster +6.74% (t 4.01), 5.9 points a year
       above the rule that could have been applied at the time; specialists' purchases minus their exits +1.68%
       (t 2.74); by home sector the technology line is +1.84% (t 0.92).
   (f) No second look with other thresholds was made, and none may be without a new registration (spec section 8).

## A22. Ten screens: a wider record rule, new investors, the comparison with 13F filings, a Claude artifact (2026-12-29; registered before any reading, pull, list or comparison figure)

User 2026-12-29: "try to make 10 screens, expand the return ranking a bit to include more investors with materials,
give me list before execution / i want output to be an claude artifact"; the list was given; then "ok run it".

1. **Record rule v4** (widens A12). (a) unchanged: 13F holdings return 2011-25 (or the manager's own record of at
   least 20 quarters) in the top 40% of managers over the same quarters. (b) 2021-25 at most 2 points a year behind
   SPY (was 1) and ahead of it in at least 2 of the 5 calendar years (was 3). The 13F view counts where the fund
   record is hedged or is not the manager's own book. Decided WITH SIGHT of the records in `eq_rec_v2_report.txt`
   (they are the reason for the change): Einhorn 0.86 / +3.5 / 2 of 5; Bloomstran 0.64 / +2.8 / 2 of 5; Greenblatt
   (13F view) 0.76 / -1.2 / 2 of 5, his hedged funds rank 0.09; Davis (13F view) 0.76 / -0.7 / 2 of 5; Hohn now
   passes by rule. The rule decides who is READ. It shows nothing about a screen.
2. **Order of entry.** Seventh screen: Pilecki (on the roster; item 5). New investors, in this order: Einhorn,
   Bloomstran, Greenblatt. Reserves, taken in order only while fewer than ten screens run: Greenberg and Stahl (each
   two verified criteria; only if documents are added to the library), Davis, Spier and Begg (first one WRDS record
   check under rule v4), Russo, Baker. Pabrai and Terry Smith stay out (the user's word). Work stops at ten running
   screens or at the end of this list.
3. **Method for a new investor = A20, unchanged**: BRIEF_SAID_v1 and BRIEF_SECOND_v1 as they are (readers blind to
   purchases; a second reader of another model; every quote found in its document by script); the purchase profile
   = table T2 of `eq_rev` for his profile set (PURCHASE_STUDY_SPEC_v1 section 3; at least 20 purchases with
   measures, else nothing is verified); the verdict rule of VERIFIED_CRITERIA_SPEC_v1 as written; a sector rule
   only by the 80% / 5% bars of the industry table; three verified criteria of kind explicit or direct with a public
   form in `screens/ver.py` = a screen; fewer = no screen. Documents: every library document in his own words
   (inventory ids), read whole. Each new screen is one try under P1.
4. **WRDS step.** `eq_rev` 1.2.0 = 1.1.0 plus a third group, "added", for the managers of item 2. For that group it
   prints table T2 and the industry table per investor, and nothing else: NO outcome table, NO return of their
   purchases (not needed for a verdict; P2). The added group is never pooled with the roster or the control group,
   and no figure of A19 is recomputed or changed. Seal entry and job names are logged in SEAL_LOG before the pull.
5. **Pilecki's screen.** The four criteria of `v_pil` version 2 are frozen (hash in `screens/data/verified.json`).
   Before it runs: its field leaves out health plans (SIC 6324), as the note of 2026-12-23 required, and the site's
   data gets banks, insurers and other financial companies from public sources (SEC company facts as filed, the
   Triage price source), under the same floors ($5 a share, $2m traded a day). Places are ranked inside the
   financial sector; a missing figure fails. One try. No other screen's universe changes.
6. **First paper list.** A screen forms its first list at the first quarter-end scan after its rules are frozen and
   it runs: 2027-03-31 for a screen that starts after the lists of 2026-12-31 are sealed.
7. **Comparison with the investor's own 13F filings (descriptive; nothing here can promote, change or drop a
   screen).** From the SEC's public 13F-HR filings of each investor who has a screen, per quarter the panel holds:
   his holdings and their weights; changes against the quarter before (new, shares added by at least 20%, cut,
   sold out); new positions of at least 1% of the book. Each such purchase of quarter q is marked pass or fail on his
   screen as it stood at the quarter-end scan BEFORE q, with the rules it failed. Catch rate = share of those
   purchases (inside the screen's universe) that passed, pooled over the quarters the panel holds, printed with its
   counts beside the share of all eligible companies that passed at the same scans (chance); no rate is printed
   under 20 purchases. Each company that passes today is marked held or not held in his latest filing. Three paper
   lists per screen, equal weight, before costs, returns from the panel: S = the screen's registered list;
   B = his new 1%+ purchases of the latest filing, from the first scan on or after the filing day to the same scan
   after the next filing; O = the companies of S that he holds, on S's dates. Each B and each O list is a try under
   P1. Limits, to be printed with it: filings are 45 days late and show US-listed long positions only; Harris
   Associates and Davis file for the whole firm; Gotham's filing is a book of about 900 names.
8. **Output.** The user asked for a Claude artifact. The runner seals the site's payload plus the comparison to a
   public key (RSA-OAEP wrapping AES-256-GCM); only a Claude session that holds the private key opens it and
   publishes it to her private artifact. The public repository and its branches hold ciphertext and counts only.
   The password site keeps running unchanged.
9. **Rule 24.6 of the desk system.** Until part 1 of the hard-technology desk's first scan is sealed, the feed
   leaves out (a) every return of `v_zla`'s lists and of Zlatev's B and O lists for periods that end after
   2026-12-31, and (b) each single company's return after 2026-12-31 where the company is in that desk's field.
10. **Not done, on purpose:** no back-test of a new screen (P2); no claim of an edge. Tries under P1 stand at 30
    before this addendum.
11. Run record: appended below as the steps are done.
    - 2026-12-29 (a), the feed, part 1 (item 8): built as `screens/feed.py` (feed-1.0.0) on branch
      `agents/screens-feed-1.0.0` (60 checks; 26 of 26 planted faults caught by its own tests; not yet re-read by a
      second reader, not merged). Rehearsal run 52616501907 (`screens_feed_dry.yml`, scan 2026-11-30): six screens
      in the feed, the hold of item 9 in force with 0 values held (no period after 2026-12-31 exists yet), sealed
      1,922,519 bytes, key id f1f3dd879934e7dd. Lead's rulings on the hold: levels at the scan (price, market
      value, price against the 12-month high) stay; list aggregates of the other screens stay unheld; single
      companies of Zlatev's field stay held.
    - 2026-12-29 (b), the artifact (item 8): first version made 21:32 UTC from that rehearsal feed, private to
      the user: overview, and for each running screen its picks, criteria and track record. Page code
      `screens/artifact/` (the site's own views + a shell without the password form); no data in the repo. The
      view of the filings (item 7) is not in it yet.
    - 2026-12-29 (c), the WRDS step (item 4), FORM BUILT: not "eq_rev 1.2.0" but a NEW module `eq_reva` that
      imports `eq_rev` 1.1.0 unchanged, because the hash of `eq_rev.py` is pinned by the forward study's seal
      entry. Same tables (T2 profile + industries), named investors only, no outcome or return, never pooled.
      In building (branch `agents/eq-reva-1.0.0`).
    - 2026-12-29 (d), the WRDS step, checked and run: `eq_reva` 1.0.0 (whole file sha256 67ad8ff3...42b1) was
      re-read by a second reader (Sonnet) on a copy with three planted defects it was not told about: 3 of 3 found;
      no real finding changes a figure (note `purchases/CHECK_EQ_REVA_1.0.0.md`; correction round 1 for the
      operational points and the test's gaps is open). Merged (d727577a), put on the PC runner (file compared by
      sha256), pull `eq_reva_pull_v1` 22:10 UTC (50 stored sets present, the new set 86,883 rows), report
      `eq_reva_v1` 22:20 UTC for Einhorn, Bloomstran and Greenblatt: each has more than 20 purchases with measures
      in his profile set, so the verdict rule can be applied to each. DEPARTURE from item 4's "and nothing else":
      the report also prints, per investor, one line of counts (needed for the floor of 20), table T2's two header
      lines as `eq_rev` prints them (profile set; sectors and sizes) and the limits; no outcome, no return.
      Greenblatt's filer number is the one the record rule read (one number; the earlier conviction report
      `eq_conv_v2` had used two). The reports stay private.
    - 2026-12-29 (e), the comparison with the filings (item 7): built (`screens/filings.py`, filings-1.0.0, on the
      feed's branch), rehearsed (run 52619980495: six screens, seven quarters judged per investor) and re-read by a
      second reader (Sonnet) on a copy with three planted defects: 3 of 3 found, and real faults beside them in the
      two extra paper lists (survivorship in list B, list O cut by the wrong portfolio rule, amendments used before
      they were public) and in the feed test's planted-fault run (note `screens_feed/CHECK_FEED_1.0.0_2026-12-29.md`).
      Correction round 1 is open (`screens_feed/build_briefs/CORRECTIONS_1_2026-12-29.md`); the branch is not merged.
      The artifact (version of 22:10 UTC) shows the parts the reader found right (passers held, new positions and
      their marks, the latest quarter's changes, counts) and leaves lists B and O out. Under 20 purchases the page
      prints the two counts and no rate. Tries under P1 for these lists: one B list per investor and one O list per
      screen, counted from their first live period (a B list from the first filing filed after 2026-12-29, an O
      list from the first live S list); earlier periods are replay.
    - 2026-12-30 (f), an addition the user asked for ("which of these companies are in the holdings of top
      investors today, and how much of their portfolio"): `screens/holders.py` (holders-0.1.0, written by the lead;
      not yet re-read: point 22 of correction round 1) reads the newest 13F of each roster investor (the 15 of the
      roster of 2026-11-23 and the three admitted by rule v4; `screens/data/top_filers.json`) and lists, for every
      company of the panel, the holders and the weights against each filed book. Rehearsal 52677689773: 17 of 18
      books read (one filer name is shared by two filers and is left unread), 572 companies held by at least one.
      Descriptive only: no return, no list, no try under P1. The artifact (version of 04:26 UTC) shows it as "Held
      by" on every screen and as a table on the overview, marked as a first version.
    - 2026-12-30 (g), the artifact's page rebuilt to the user's dashboard house rules (her message of 30 Dec with
      the rules file; private project doc `claude/dashboard_house_rules_2026-12-30.md`; applied as written in
      `screens_feed/ARTIFACT_HOUSE_RULES_2026-12-30.md`). The page code is now the artifact's own, in four parts
      (`screens/artifact/`: page, data, engine, app); the site's views are no longer reused and the site is
      unchanged. No figure of the feed changed and none was added: the counts the page derives (groups of holders,
      distinct passers, the replay's whole period) are recomputed by `screens/artifact/check.js`, which also sets
      the purchases counted and the holders' weights against the feed's own lines (failed 0 on the build and on an
      invented payload). Descriptive only; no try under P1. Artifact version 1798616468-c701, private to the user.
    - 2026-12-30 (h), reading round 3 (items 2 and 3): Einhorn, Bloomstran and Greenblatt read by A20 as written:
      17 library documents (3, 6, 8), six blind Sonnet readers, 331 statements, every quote found by the script; 97
      statements mapped to a measure; three blind Opus second readers (keep 71, change 13, drop 13), 83 mapped
      statements stand. Verdicts by the fixed rule on table T2 of `eq_reva_v1` (profile sets NEW1, CONV, CONV; 125,
      65 and 101 purchases with measures): 19 criteria with one direction: 15 verified, 2 against, 2 not shown. No
      sector reaches the 80% bar: no sector rule. BY THE SCREEN RULE: Bloomstran 6 criteria of kind explicit or direct
      with a public form (ep +, bp +, sp +, roe +, lev -, c04q -; all class B, his documents are from 2023 on) = a
      screen, `v_blo`; Greenblatt 7 (ey + A, fcfy + B, ep + B, roe + A, roc + A, lev - A, c04q - A) = a screen,
      `v_grb`; Einhorn 1 = NO SCREEN. The public forms of roe, lev and sp are those fixed on 2026-12-23 in
      VERIFIED_CRITERIA_SPEC_v1 section 10a, before this reading. Private tables: project doc
      `claude/equity_verified_criteria_a22_2026-12-30.md`. Each new screen is one try under P1 when it is switched on.
      With these two, eight screens run; the reserves of item 2 (Greenberg and Stahl need new documents; Davis, Spier
      and Begg a WRDS record check; Russo, Baker) and Pilecki's panel (item 5) are what is left on the way to ten.
    - 2026-12-30 (i), the feed, the comparison and the holders block corrected, checked and LIVE (items 7 to 9):
      correction round 1 (22 points, Opus; rehearsal 52711352415); second independent re-read (Sonnet, a private copy
      with three planted defects: 3 of 3 found; real findings in `screens_feed/CHECK_FEED_1.0.1_2026-12-30.md`, the
      gravest: a company whose industry code is missing was counted as outside the held field, so its return was not
      held); correction round 2 (10 points; rehearsal 52717614385); the lead read round 2 and ran nine faults of its
      own (eight caught; the ninth, a replay quarter without members and without a period end, is right in the code
      and has no check yet). Merged 200817a4 (feed-1.0.2, filings-1.0.2, holders-0.1.2); live run 52719722156: every
      step succeeded, the feed is on branch `screens-feed`. The filer rule for two filers of one name now reads
      Greenblatt's firm: 18 of 18 roster investors have a book. Ruling kept (reader's F8): a list is held only when
      every member is in the held field or cannot be decided. The artifact is rebuilt from the live feed without the
      "not confirmed" marks, with the holdings of each latest filing (marked on the screen of the filing's own
      quarter-end) and the paper lists B and O (replay and live told apart).
    - 2026-12-30 (j), the WRDS module (item 4): `eq_reva` correction round 1 (1.0.1), re-read by a second reader on
      a copy with three planted defects: 2 OF 3 FOUND (missed: a printed line computed over all purchases instead of
      those with measures; the invented data could not show it); correction round 2 (1.0.2): the invented data now
      holds purchases without measures, every planted fault is caught by a behaviour check and not by the code-hash
      pin (63 of 63), the lead's own four faults are caught. No figure of T2 or of the industry block changes (432
      of 432 lines equal between 1.0.0 and 1.0.2 on the invented data). Merged 144c4e04 (whole-file sha256
      205911c4...8f58; seal entry and lock rewritten by the tools). NOT yet on the PC runner (the PC was not
      reachable): its lib file is still 1.0.0, the version of the runs of 2026-12-29; a run of 1.0.2 takes fresh
      job names. Note `purchases/CHECK_EQ_REVA_1.0.1_2026-12-30.md`.
    - 2026-12-30 (k), TWO SCREENS SWITCHED ON (items 2, 3, 6): `v_blo` and `v_grb` with the criteria of entry (h).
      The forms roe, lev and sp of spec section 10a are built in a new module `screens/verx.py` that re-uses the
      engine's own code; `screens/ver.py` is unchanged, because the desk system pins it (the first build changed it
      and would have stopped every desk scan: found by the first independent check). Two independent checks on
      copies with planted defects (3 of 3 found each time), two correction rounds, the lead's three last faults
      caught; note `verified/CHECK_SCREENS_A22_2026-12-30.md`. Rehearsals 52712889513, 52720934318 (screens),
      52722237220 (feed with eight screens). Merged 1aae3d85; live run 52728072907: every step succeeded; pass all
      rules `v_blo` 61 and `v_grb` 65 of 1,756 eligible (1,471 and 1,151 with every figure). TRIES UNDER P1: 32.
      FIRST FORMATION 2026-12-31 for both (item 6, first clause: frozen and running before the lists of 2026-12-31
      are sealed); the user had been told 2027-03-31 on 29 Dec, when the work was expected to end later: said to her
      in the report of 30 Dec. The replay of the past quarter-ends is computed and shown as for the earlier
      says-and-does screens; it decided nothing (the criteria followed from the rule before any replay existed).
      Einhorn: no screen. Eight screens run. The comparison with the filings, pooled over the seven investors with
      a screen: 53 new positions of 1% or more in seven quarters, 33 inside a stock set, 5 passed the investor's
      screen at the quarter-end before. Descriptive; nothing here promotes, changes or drops a screen.
    - 2026-12-31 (l), PILECKI'S SCREEN SWITCHED ON (item 5; brief, design and both correction rounds:
      `docs/research/equity/verified/BRIEF_V_PIL_PANEL_2026-12-31.md`). *The field*: health plans (SIC 6324) are out
      of rule PIL; the hash of a says-and-does screen covers its field, so by spec section 10 the screen is
      `v_pil` VERSION 3, frozen 2026-12-31, with the four criteria and sides of version 2 unchanged (ep +, bp +,
      c04q -, p03 -); the hashes of versions 1 and 2 stay on record under "earlier"; no other screen's hash moved.
      The words of item 5 "(hash in verified.json)" are read as the four criteria: said here as a departure in
      form, not in substance. *The data*: the Triage panel leaves out the companies of its config's excluded
      industries, but their SEC facts and price bars are in the Triage cache; `screens/fin.py` (fin-1.1.0) builds
      their panel records for each scan day with the panel's own code (called), from the facts filed by that day
      and the bars of that day: no request, the same floors, for `v_pil` only. LEAD'S RULING (2026-12-31, before
      any list was read): only companies inside the screen's field are added; blank-check companies and other
      vehicles of SIC 6700-6799 are not "financial companies" (four such companies, three of them blank-check
      companies, had passed the floors in the first rehearsal; counts only were seen). Places are ranked inside ver's broad sector "Financials" by ver's own code, unchanged;
      a missing figure fails. A guard stops the screen for a scan day when no row could be built or more than
      max(5, 5%) of the candidates could not be read, so a list from a crippled set is never sealed. *The first
      list* (item 6): `run.py` 1.4.0 gives a screen that is new to a ledger which already holds sealed lists its
      first list at the next quarter-end; keys already in the ledger and a ledger without lists take the old path.
      `v_pil` entered the live ledger today, before any list of 2026-12-31 was sealed: ITS FIRST LIST IS
      2026-12-31, with the eight others. *Checks*: Opus builder; three independent Sonnet re-reads on snapshots
      with planted defects (three, three and two: all found; no fault found in the builder's code; the lead's and
      the readers' own planted faults showed test gaps, closed in two correction rounds: `screens_fin_smoke` 55 of
      55 planted faults caught, holders 57 of 57, filings 77 of 77). `screens/ver.py` unchanged (sha256
      12554130...), registry check 0 differences, nothing under desks/, triage/, qs/. Rehearsals 52931237940,
      52932414014, 52933203320, 52938510498 (screens) and 52933899380, 52939521243, 52944621498 (feed): the eight
      running screens equal to the live status of the same scan day by universe, eligible and pass; on a copy of
      the real ledger their entries are identical with main's code and the new code. No return of the new screen
      was printed or read by the lead, the builders or the readers; its replay is computed and shown as for the
      earlier says-and-does screens and decided nothing. *Live*: merge 31e6049a started run 52947189691 (success):
      scan 2026-11-30, `v_pil` universe 2,099, eligible 2,071, pass 30; 355 companies inside the field, 315 of
      them added (banks and lending 209, brokers, exchanges and asset managers 40, insurance 66; the panel itself
      holds 74 companies of these groups);
      missing figure inside the field: profit yield 0, book to price 2, share count 27, from the high 0; could
      not be read 0; the eight other screens unchanged by every count; cold build of 9 scan days 42 s.
      *Descriptive blocks*: holders-0.2.1 and filings-1.0.4 know the added companies (773 companies in the holders
      block, 67 from the financial rows). *Counting (P1)*: one try: 33. NINE SCREENS RUN. The artifact was
      rebuilt from the live feed of 10:29 UTC (version 1798713025-7e30; `check.js` 7,248 checks, failed 0).
      Open: test gaps of the descriptive blocks (two scan days with different rows; rows without a market value;
      a third screen in the comparison test; the old-code comparison is skipped in a shallow clone); the full
      test suite was not run (single smoke tests only).

## A23. Twelve strategies: the financials panel, the "Large and Discounted" recipe on LSEG estimates, the next investors; what the funds added in the quarter (2026-12-30; registered before any reading, pull, list or figure of this work)

User 2026-12-30, about 14:30 UTC, after the report of the night (her items 5, 6, 7; items 1 to 4 concern the page
and are in item 5 here): "expand the list of investors (rank by return) to get the next investor with both materials
and good return profile, to include up to 12 screening strategies / Pilecki should be doable / point me to the lseg
file you neeed".

1. **Target: twelve running strategies** (A22 item 2 said ten). Eight run (`kan`, `v_kan`, `v_nyg`, `v_rob`,
   `v_zla`, `v_hoh`, `v_blo`, `v_grb`). Ninth: `v_pil` by A22 item 5, unchanged (public financials panel; no LSEG
   data: its four criteria need net profit, book value, the share count and the price, all in SEC filings).
   Tenth: `nyg`, the Nygren and Fitch recipe of November ("Large and Discounted"), switched on by item 3. Her item 7
   is READ as the file the page names for that screen; said to her as a reading she can reverse. Eleventh and
   twelfth: new investors by item 2. Work stops at twelve running strategies or at the end of the list of item 2.
2. **Next investors: record rule v4 and method A20 unchanged** (A22 items 1, 3, 4; the purchase profile from
   `eq_reva` 1.0.2 under fresh job names). Order = the 2021-25 return against SPY in `eq_rec_v2` or the note of
   2026-12-10, among investors with at least three long documents in their own words in the library on 2026-12-30
   (counted from the file names of the library folders on her PC; a document shared with other speakers is not
   counted):
   (a) Baker (Atreides; rank 0.99 since 2020, 0.7 points behind, ahead in 3 of 5 years; four documents);
   (b) Davis (13F view, 0.76 / -0.7 / 2 of 5, admitted by A22 item 1; six documents; whole-firm filing);
   (c) Spier and (d) Begg (six and three documents): not measured under the rule, so ONE WRDS record check under
       rule v4 comes first (her login), as A22 item 2 said;
   (e) every other library investor with three such documents, a 13F filer and no record check yet: named from a
       count of the library by investor, measured in the same record job, then taken in the same order;
   (f) only if documents are added to the library: Russo (0.93 / +1.8 / 3 of 5, the best record here, but one long
       document of his own), Greenberg and Stahl (two verified criteria each), Einhorn (one).
   A tie in the return is broken by the years ahead, then the long rank. Li Lu and Vinall stay out (too few
   purchases for a profile, found 2026-12-23). Pabrai and Terry Smith stay out (the user's word). Each new screen
   is one try under P1 (32 before this addendum). Three verified criteria of kind explicit or direct with a public
   form = a screen; fewer = no screen; a new form goes into `screens/verx.py`, never into `screens/ver.py`.
3. **`nyg` on LSEG estimates.** The recipe is `nygren_v1` as registered (B1, B2, P4, A1, A2, A3; RECIPE_v1), not
   changed. From public data: B1 (one of the 250 largest by sales, profit or equity), A2, the dividend yield, the
   price, the 10-year yield. From LSEG, for the B1 companies of the quarter-end (about 350) and four fields: the mean
   EPS estimate of the first and of the second fiscal year, the long-term growth mean, the end of the first fiscal
   year (the same I/B/E/S consensus the back-test used, as LSEG Workspace delivers it; the formulas carry the
   quarter-end as their date, so a refresh on a later day reads the same values; if dated values cannot be had,
   the day of the refresh is recorded and the first list moves by item 6). The values stay on her PC (licence
   statement of 2026-11-25): a local job computes each company's marks and its place by price over value, and only
   marks and places leave the PC, sealed to the feed's key. She refreshes the file each quarter; a quarter without
   a refresh has no list. One try under P1 when it first runs. No request file goes to her before condition C1.
4. **What a fund added in the quarter (holders step, next version; descriptive, like A22 item 7).** For each of the
   investors of `top_filers.json` and each company of the latest filing: added = the position's weight times
   (shares now less shares in the filing of the quarter before) over shares now; a new position = its whole
   weight; a cut is negative; a change that looks like a share split (the rule of `screens/filings.py`) is marked
   and shown as no change; no earlier filing read = no figure, marked. Shown beside the weight with its quarter.
   Nothing here can promote, change or drop a screen.
5. **The page (her items 1 to 4; descriptive).** Tabs: Picks, Criteria, Track Record. Picks lists every company of
   the stock set that misses at most two rules, grouped by the rules missed, with two column groups that fold: the
   criteria, and the funds of the holders block ranked by conviction (the largest share of a filed book in any one
   listed company first). The score column of the says-and-does screens is not shown. Track Record is one table:
   each screen's replay by calendar year (the quarters of A20's replay compounded; about two years of prices are on
   file, so the third year back is empty and marked). The replay decides nothing (P2). The back-test pages of
   `kan`, the filings tab and the held-by tab are no longer shown; their data stays in the feed.
6. **First paper list.** A22 item 6 holds: 2026-12-31 for a strategy that is frozen and running before the lists of
   2026-12-31 are sealed, else 2027-03-31.
7. **Rule 24.6.** Unchanged (A22 item 9 and the feed's hold): a list whose every member is in the hard-technology
   desk's field or undecided is held back; this can touch a screen read from Baker.
8. Run record: appended below as the steps are done.
    - 2026-12-30 (a), the page (item 5): built by the lead to the owner's house rules; `screens/artifact/check.js`
      on an invented payload (1,408 checks) and on the build from the live feed of run 52728072907 (5,532 checks),
      failed 0; twelve planted faults in a copy, twelve caught; seen in the viewer in light and dark (picks of two
      screens with the groups folded and scrolled, a company opened, the track record). Artifact version
      1798643074-a14b. Counts of the build (picks = pass / miss one / miss two): `kan` 15 / 80 / 162, `v_nyg` 59 /
      249 / 299, `v_rob` 50 / 186 / 330, `v_kan` 11 / 41 / 90, `v_hoh` 237 / 405 / 534, `v_blo` 61 / 231 / 311,
      `v_grb` 65 / 252 / 263. What the funds added in the quarter is not in the feed yet (item 4): marked in red on
      the page. The page code has had no independent re-read.
    - 2026-12-30 (b), the two copies to her PC (16:33 UTC, the bridge was back): `eq_reva.py` 1.0.2 in the WRDS
      runner's lib (read back, sha256 205911c4...8f58, before 67ad8ff3...) and the private tables of reading round
      3 in her drive folder "Investor verified criteria" (read back, same hash as the sandbox copy).
9. **The funds of the matrix (her fourth round, 2026-12-30 about 16:20 UTC; registered before the job).** User: "i
   want the matrix to just rank the stocks based on who are the top performing fund holding it, so i should the
   matrix crowded at top rows / [the total and group rows] should not have any % holding because it doesn't make
   sense to aggregate it / the top funds should be top 25 funds by last 4 years performance (you should rank it
   manager weighted like this website https://hedgefollow.com/top-hedge-funds.php)". That site ranks a fund by the
   three-year annualised return of its 20 largest holdings at the manager's weights (its page "How does HedgeFollow
   rank hedge funds", read 2026-12-30).
   (i) MEASURE: the same on four years = `mw20` of `eq_rec`'s pull (the 20 largest CRSP-matched holdings of a
   quarter-end at the manager's weights, held for the next quarter, delisting returns in), chained over the 16
   quarters 2022-01..2025-12 and annualised. CRSP ends 2025-12, so 2026 is not in; redone when CRSP adds a year.
   (ii) UNIVERSE: every 13F filer with those 16 quarters unbroken, each with at least 5 CRSP holdings and $100m
   (the bars of `eq_rec`), and a 13F value of at least $500m at 2025-09. No other filter; the user may strike a
   name. (iii) THE 25 HIGHEST become the investors of `screens/data/top_filers.json`, in that order (names and
   order in the repository; the figures stay private: project doc and her drive). (iv) JOB: a report over the pull
   already saved on WRDS (no new SQL), under a seal-exempt job name of its own; its report names filers and is
   private. (v) DESCRIPTIVE: the list decides only whose holdings the matrix shows. It admits nobody to a screen
   (record rule v4 unchanged) and the screens' own investors keep their filings block. Item 4 then covers these 25.
   (vi) THE PAGE (replaces the sentence on conviction in item 5): the funds stand in order of that performance, the
   best first; in the default order the rows of each group are ranked by who holds them (the first fund's
   companies first, its largest position on top, then the next fund's; a company no fund holds keeps its place
   after them); total and group rows carry no share of a fund. (vii) UNTIL THE JOB HAS RUN the page shows the 18
   investors on file in the order of their 2022-25 return of the whole 13F book (the calendar-year lines of
   `eq_rec_v2`; the S&P 500 fund's years from public figures, so to about 0.2 points), marked in red.
    - 2026-12-30 (c), the page of item 9 (vi) and (vii): built by the lead; `check.js` on an invented payload
      (1,455 checks) and on the build from the live feed of run 52728072907 with the private ranking file (5,709
      checks), failed 0; eight planted faults in a copy, eight caught; seen in the viewer (the first screen, the
      criteria folded, a group folded). Artifact version 1798648299-9f51. A preview of (iii) from the scan of
      2026-11-22 (whole book, and only filers that pass record rule v3) was shown to her in chat as a preview, not
      as the list.
10. **Who is left out of the ranking of item 9, and the Summary tab (her fifth round, 2026-12-30 about 16:40 UTC;
    registered before the job).** User: "this ranking needs to remove quant fund, private equity, systematic macro
    fund / also now make me a summary tab of stocks in all the screeners with most high conviction top investors
    holding them (and recently buying more)".
    (i) LEFT OUT of item 9's ranking, whatever the return: a quantitative or systematic fund (stocks chosen by a
    model), a private-equity or venture firm (its 13F is the stakes in companies it backed), a systematic macro or
    managed-futures fund. The job lists the first 50 by item 9's measure; each is classed from the firm's own
    description (its site or its Form ADV brochure), one line of reason each in the private note; a doubtful one is
    kept and named to her; her word overrules. The first 25 left are the list. Discretionary macro, activists and
    the investing arm of a holding company are not among the three kinds and stay.
    (ii) HIGH CONVICTION = a fund holds the stock at 2% of its filed book or more (the bar the biotech desk's design
    of 2026-12 already used for a "high conviction owner").
    (iii) THE SUMMARY TAB, descriptive: one row a company that passes every rule of at least one running screen,
    ranked by the number of the funds of item 9 that hold it with high conviction, then by the number of them that
    added to it or opened it in the latest quarter (item 4), then by the largest share any of them holds; the
    matrix of item 9 (vi) beside it; a row opens into the company's standing in every screen. It promotes, changes
    or drops nothing and forms no list of its own.
    (iv) THE FEED'S FORM for item 4: a fifth figure in each holding of the holders block = the part of the fund's
    book added in the latest quarter (null where no earlier filing was read, 0 for no change, negative for a
    cut); the page shows it only when positive, in the owner's form `20% (+5% Q3/26)`.
    - 2026-12-30 (d), the page of item 10: built by the lead; `check.js` on an invented payload (1,849 checks) and
      on the build from the live feed of run 52728072907 (6,350 checks), failed 0; thirteen planted faults in
      copies: eleven caught, two were not faults (they changed no result); seen in the viewer (the summary, a
      stock opened). Artifact version 1798649152-bb40: 370 companies, 32 held with high conviction by one of the
      17 funds on file (the one quantitative fund on file left out by (i)). The additions and the top 25 are not
      in yet: both marked in red.
    - 2026-12-30 (e), her sixth round on the page (descriptive; nothing registered changes): the Summary shows the
      screens a stock passes as tags and filters by a tag; the screens carry one-word short names on the page (the
      feed's labels and the site are unchanged). `check.js`: invented payload 1,934 checks, the live build 6,495,
      failed 0; fifteen planted faults in copies, fifteen caught after the invented data was sharpened (four had
      first passed unseen on it). Artifact version 1798651450-4c35.
    - 2026-12-31 (f), her words "please run the top 25 fund + added in quarter screen now" (items 4, 9 and 10 run;
      counts only here, the figures and names with reasons are private: project doc
      `claude/top_funds_ranking_2026-12-31.md`). ITEM 9: module `tools/equity/wrds/eq_top.py` 1.0.0 (seal-exempt job
      `top_funds`, sha256 6680bb98...3673; Opus builder; Sonnet re-read on a snapshot with three planted defects:
      all three found, no fault in the module, eight test gaps closed, 26 of 26 planted faults caught); job
      `eq_top_v1` ran on WRDS 2026-12-31 04:12 UTC over the saved pull: 12,336 filers in the pull, 3,874 with the 16
      quarters unbroken, 2,525 of them at $500m or more at 2025-09 = the universe; the S&P 500 fund over the window
      11.0% a year; the first 50 listed. ITEM 10 (i): among the first 28, three left out (one venture firm, one
      private-equity firm, one firm whose 13F is mostly index-tracking funds: read as "systematic", a judgement call
      named to her), two kept though doubtful (crossover biotech investors, named to her); the first 25 left are
      `screens/data/top_filers.json` in rank order. DEPARTURE, stated: the classing rests on a firm's own words
      (its release, site or Form ADV text) for a part of the first 30 only; the rest is from general knowledge and
      marked so in the private note (a sub-agent's web search returned titles only); none of those marked provisional
      is a borderline case as far as known. One of the 25 has filed an empty 13F since August 2026 (its fund moved to
      another manager): it stays in the list by the rule and shows no column; her word can strike it. The SEC names
      of all 25 were resolved by the SEC's own search (rehearsal runs 52903135861 and 52904630729); one needed a
      correction of the name reader (filings-1.0.3: HTML entities in names; Opus, Sonnet re-read with two planted
      defects, both found). ITEM 4 and 10 (iv): holders-0.2.0 and feed-1.0.3 (Opus builder; rehearsal 52898681307;
      Sonnet re-read with three planted defects: all found, no fault in the code, test gaps closed: 86 checks, 52 of
      52 planted faults caught). Rehearsal 52904630729 on main + the correction: 25 of 25 funds with a book and
      with the book of the quarter before; 706 companies of the panel held by at least one; of 956 holdings 276
      added, 275 cut, 228 unchanged, 145 new, 32 marked as a split, none without a figure. All merged with
      `[skip actions]`: the live feed follows at its next scheduled run. THE PAGE: payload of that rehearsal, page
      code unchanged; `check.js` invented payload 1,934 checks, the build 6,495, failed 0; seen in the viewer
      (Summary, Picks). 372 companies pass at least one screen, 29 of them held with high conviction by one of the
      25; both red marks ("Top 25 Funds", "Added in the Quarter") are gone. Artifact version 1798693410-349e. The
      screens' short names on the page were changed the same day to plain descriptive ones at her word (c32b9db3).
      Not done: the full test suite (single smoke tests only); two small test gaps of filings-1.0.3 stay open.
    - 2026-12-31 (g), her words "run it pls, also where is the lseg file" (about 15:45 UTC, the PC on): ITEM 3, THE
      REQUEST FILE. Builder `docs/data_requests/build_lseg_nyg.py` (uses the proven forms of
      `build_lseg_equity_probe.py`; no company name in it). Companies: the 400 largest by each of sales, profit and
      equity among the panel companies of the scan of 2026-11-30 (sizes from the sealed feed) = 587; the recipe's
      250 largest of each = 390 at that scan. DEPARTURES, stated: (i) the panel of 2026-12-31 is not on file yet,
      so the list is a superset from the November scan and B1 is applied when the local job runs; (ii) companies
      the site's data does not hold (real-estate trusts and a few other kinds) are not in it; (iii) 523 companies
      are asked by the ISIN of her LSEG company list (`LSEG\02_size\companies_v1.csv`, matched by name), 64 by
      exchange code in two rows each (not found by name, or registered outside the US); an identity sheet (ticker,
      name, exchange) lets a wrong match be seen and dropped; (iv) the form that carries one date was never tried
      on her PC, so each block is there twice: that form and the monthly form that worked in November (three
      month-ends, the last 2026-12-31). The workbook: 21 formulas in 7 blocks of 125 companies, about 14,000
      values. C1: `tools/bbgq/seal_coverage.py` 1.3.0 on the workbook and the list: "may be given out" (after
      company names ending in "Corp" were written out and the sheets renamed; its lists were not touched). Three
      files in `G:\My Drive\Screener project\LSEG\12_large_and_discounted` (workbook, company list, README),
      read back with equal sha256. Not built: the local reader job and the engine's hook (after her first
      refresh; she has had no LSEG access since 2026-12-20).
    - 2026-12-31 (h), ITEM 2: THE PURCHASE PROFILES AND THE RECORD JOB (written BEFORE the record job is queued).
      Purchase profiles of (a) Baker and (b) Davis: jobs `eq_reva_pull_v2` and `eq_reva_v2` (`eq_reva` 1.0.2 as on
      the PC, lib files read back with the registered hashes; both pass `seal_check.py`); the pull was put on the
      runner 15:55 UTC. THE COUNT OF ITEM 2 (e), DEPARTURE stated: counted from the library's own manifest
      (`Processed Transcripts\_system\manifest.json`: 2,276 documents with speakers and word counts, last
      addition 2026-11-19), not from the file names alone, plus the December folder of investor materials by file
      name (344 files; every investor there already has a record check). Rule: the investor is the only speaker
      beside the host and the document has 5,000 words or more. 41 people outside the folder of company executives' interviews have
      three or more such documents. Of them: six are decided or measured already (on the roster, admitted, or in
      the record job of November); one is out by the user's word; one is (c), and (d) has his three under two
      spellings of his name; 23 have no 13F
      book of their own to measure (three investors the inventory of November found no filer for, one venture
      capitalist, one commodity trader, four managers of systematic futures funds, 14 authors, strategists,
      executives and others); six are LEFT OUT BY THE LEAD'S READING, which her word can reverse: the 13F is
      not the investor's own stock book (four with grade C in the frozen inventory: a credit firm, a multi-asset
      firm, a multi-manager firm, a systematic macro firm; two not in the inventory and of the same kind: a macro
      fund whose founder left it for public office in 2025, and a multi-asset firm). That leaves FOUR for (e), fixed here before any figure: Rochon
      (five documents), Kolchinsky (five), Brenton (three), Paulson (three). THE RECORD JOB: `eq_rec` 1.1.0, code
      unchanged; six entries are added to its frozen input list (group "added", each with its 13F manager
      numbers: Spier and Begg, Rochon and Brenton from `inventory/frozen_investors.csv`; Kolchinsky and Paulson
      from the leaderboard reports of November in `hf_leaderboard/`); job `eq_rec_v3` = `report(load, out)` over
      the stored pull of November, so the 31 earlier lines must come out as in `eq_rec_v2`. The report's own
      result column is rule v3; rule v4 (A22 item 1) is read from its printed figures: rank share 0.60 or more,
      2021-25 at most 2.0 points a year behind, ahead in 2 of the 5 years or more; a printed gap of exactly -2.0
      is not decided by the print. The pin of `eq_rec`'s input list in the seal entry of `eq_top` follows the
      new list. An investor admitted here still needs a purchase profile (`eq_reva`'s own list and seal entry)
      before the reading.
    - 2026-12-31 (i), ITEM 2, THE JOBS RAN (per-investor figures are private: project doc
      `claude/next_investors_record_check_2026-12-31.md`, her drive folder "Next investors"). BEFORE THE JOB the
      list change was re-read (Sonnet, on a copy with three planted defects it was not told about: a wrong number
      in an added entry, an earlier entry altered, a seventh entry outside the fixed list): all three found, no
      other defect. Its own two planted faults showed a TEST GAP that stays open: no automatic check ties the
      frozen list to the inventory or to the list before (the smoke test and the seal check pass on a wrong
      number). On the PC: `eq_rec.py` with the list of 37 (read back, sha256 cf9e0cfe...c969). On WRDS, 16:03 to
      16:27 UTC: `eq_reva_pull_v2` (every stored set present, 9 of 9 filer numbers with rows, ALL PULLS COMPLETE);
      `eq_reva_v2` (profiles of Baker and Davis, both with a profile set); `eq_rec_v3` (the 31 earlier lines
      identical to `eq_rec_v2`, six new lines); then, for the two the record admitted, `eq_reva_v3` (the list of
      `eq_reva` 1.0.2 already held them; no change). RULE v4 ON THE SIX: Spier and Begg are admitted; none of the
      four of (e) is (two fail both parts, one fails (a) only, one fails (b) only); no printed gap is at the 2.0
      mark. PROFILES: Begg has a profile set; Spier's is below 20 purchases ("nothing can be verified"), so he
      stays out like Li Lu and Vinall (item 2). READING ROUND 4 = Baker, Davis, Begg, in the registered order;
      the list of item 2 ends there unless documents are added to the library ((f), and two more investors with
      two long documents each, named in the private note). Tries under P1 unchanged (33).
    - 2027-01-01 (j), NIGHT 2 DID NOT READ; A CORRECTION TO ITEM 2 (a) (written before any document of round 4 is
      read). (1) THE PC WAS NOT REACHABLE at 08:00 UTC (two tries): the documents are in the library on the PC and
      the sandbox holds only two of them, so no reader was started; no partial reading (item 2 and A22 item 3:
      every library document, read whole). (2) BAKER: item 2 (a) says "four documents". That count was wrong. The
      library's own manifest (2,276 documents, the source run record (h) used) holds ONE document in which he is
      the only speaker beside the host (12,777 words) and one episode he shares with three other speakers; the
      note of 2026-12-10 already said "two documents only". The count of 30 Dec most likely took the same two
      recordings from both stores (the library and the older transcript store). By item 2's own condition (at
      least three long documents in his own words; a document shared with other speakers is not counted) he is
      NOT among (a) to (e): he belongs to (f), read only if documents are added to the library. He is not read;
      his purchase profile of `eq_reva_v2` stays unused; no verdict, no try. Her word can reverse this, or two more
      long documents of his own in the library bring him in by the rule. (3) READING ROUND 4 = DAVIS, THEN BEGG.
      Davis: the six documents of item 2 (b) in his own words (four of 5,000 words or more) and four documents in
      which other investors speak too (panels and clips; only his words count, as in round 3; by the verdict rule
      a repeated clip cannot lift a criterion: one statement is enough for one, and a later date cannot make a
      criterion early). Begg: his three. Thirteen library files, about 204,000 words, five reader parts. The list
      of files is fixed from the manifest before any is read (`said_work/v4/prep_v4.py`). (4) PREPARED, nothing
      read: the work folder of round 4 with the two briefs unchanged (sha256 8399c9ba... and f3d7c44f..., equal to
      the repository's), the quote checker and the second readers' scripts of round 3 with the folder name
      changed, table T2 of `eq_reva_v2` and `eq_reva_v3` parsed for the verdict script (Davis 60 and Begg 54
      purchases with measures, as entry (i) says). Tries under P1 unchanged (33). With Baker out, the two new
      investors of item 1 can only be Davis and Begg: twelve strategies need a screen from both.
    - 2027-01-01 (k), READING ROUND 4 DONE: DAVIS -> `v_dav`; BEGG: NO SCREEN (her "keep going now" of 1 Jan, about
      15:10 UTC: the PC was on, so the reading ran then and not in the night). Documents: the 13 library files of
      entry (j), staged by name (204,152 words, five reader parts). Readers: five blind Sonnet readers, 233
      statements (Davis 149, Begg 84), every quote found by the script; 47 mapped to a measure (37 and 10). Two
      blind Opus second readers: keep 29, change 7 (5 of kind or status only, 2 with the mapping removed), drop 11;
      mapped after them 34 (25 and 9). Verdict rule of VERIFIED_CRITERIA_SPEC_v1 section 6 on table T2 of
      `eq_reva_v2` (Davis) and `eq_reva_v3` (Begg) by `reconcile.py`, unchanged. Davis: FIVE criteria verified of
      kind explicit or direct with a public form (ep +, roe +, gr3 +, c04q -, p03 -; all class B) = a screen; one
      more is verified only as an interpretation (kind proxy) and is not a rule. Begg: none of that kind = no
      screen. Private tables: project doc `claude/equity_verified_criteria_a23_2027-01-01.md` and her drive folder
      "Investor verified criteria" (read back, same hash). THE SCREEN: `v_dav` version 1, frozen 2027-01-01, served
      by `screens/verx.py` with the forms as they stand (`screens/ver.py` byte-identical, registry-check 0
      differences, no other screen's hash moved), sha256 fe4a6372...79ec. Built by an Opus builder on a branch
      (table entry and texts through the tools, filer entry, short name, tests, nine planted faults for the new
      entry); the lead corrected one sentence of the page text. CHECK on a private copy with three lead-planted
      defects (the screen on another investor's filer entry; the texts of two rules swapped; the short name under
      a misspelt key: all three had passed every test): a Sonnet checker found 3 of 3 and no defect of the real
      change; of its own two planted faults the tests caught one and missed one (a wrong filer name on the right
      entry). Two checks were added to the smoke test (a short name for every running screen; a screen on its own
      investor's filer entry), each with its planted fault (54 of 54 caught); they were added by the lead and not
      re-read. Still not covered: a wrong filer NAME on the right entry; that each rule's text belongs to its rule
      (a pin of the whole text only). Rehearsal `screens_feed_dry.yml` 53159456151 on the branch (ten screens; no
      other screen's ledger entry differs); merge f045256f; LIVE RUN 53160773770 (2027-01-01 15:51 UTC): ten
      screens, `v_dav` 71 of 1,756 eligible companies pass; the comparison with the filings in the rehearsal
      (descriptive): 7 quarters judged, 6 purchases counted, 4 inside the stock set. ONE TRY under P1 (34). FIRST
      FORMATION 2026-12-31 (item 6, first clause: the ledger holds no sealed list yet). Rule 24.6: the feed holds
      back no replay quarter of `v_dav`. No history decided anything: the criteria followed from the rule before
      any replay existed. THE LIST OF ITEM 2 IS AT ITS END: ten screens run and `nyg` (item 3) waits on the LSEG
      refresh, eleven in all; there is no twelfth without new documents in the library (Baker: entry (j); Spier:
      no profile; (e): none admitted; (f) as written). The artifact was rebuilt from the live feed (version
      1798818952-1836: ten screens, 429 companies pass at least one; `check.js` 8,005 checks, failed 0; the
      Summary tab seen in the viewer). Usage by the agents' counters: about 1.37M tokens (five readers 0.83M, two
      second readers 0.24M, builder 0.18M, checker 0.12M) plus the lead's turn (told 1.4 to 2.1M).
