APPROVED WITH CORRECTIONS

(13 MUST corrections to write into part 3 before the build, 11 SHOULD; no rethink of the design is needed)

# Check of MONITOR_PROTOCOL.md part 3, the view system (monitor-2.0.0)

Independent checker (Opus), 2026-12-10. I did not write part 3. Read: MONITOR_PROTOCOL.md parts 1-3, macro/monitor/registry.py,
macro/monitor/board.py (trend, fed_gate), the cards CARD_1.4_policy_liquidity.md, _regime_debt_cycle.md and
_commodity_balances.md, the published sources named in 3.4 (links in each finding). Readings only were read from
macro/site_data/monitor/board_history.json (sha256 4f6fe7ca..., the pinned board; it is on main, not on branch
monitor-data-2026-12-07), and column names only from situations-inputs menu.csv / targets.csv and
results_2026-12/states_deciding.csv. No return, hit rate, score or outcome of any view was computed or opened.

Verdict in one line: the design is sound, but as written two builders would write different code, the edge is biased by
ties, E2 reads the future, the bond and gold series used for scoring are monthly averages, and about half the table cells
are not in the named sources. All of it is fixable by text before the build.

---

## Job 1. Sources, cell by cell

Legend: CONFIRMED = the source states this item and sign. NOT IN SOURCE = the source gives no such cell.
INTERPRETATION = the source gives the direction, the size or the timing rule is written here.

**V01 All Weather (Bridgewater).** Source found: "The All Weather Story", cover dated January 2012
([pdf](https://www.bridgewater.com/resources/all-weather-story.pdf)). Date 2012-01 CONFIRMED. The four boxes, 25% of risk
each: growth rising = equities, commodities, corporate credit, EM credit; growth falling = nominal bonds, IL bonds;
inflation rising = IL bonds, commodities, EM credit; inflation falling = equities, nominal bonds. The document says the
strategy "was and is passive", and the boxes are moves "relative to expectations". So the box mapping is in the source;
a timing rule on 6-month changes of a pressure score is not (INTERPRETATION, must be said).
- Growth improving US DM EM HY CMD +1: CONFIRMED (equities, commodities; HY stands in for corporate credit).
- Growth T10 T20 -1 and the "reverse" rows: INTERPRETATION (assets of the opposite box). Acceptable if stated.
- Inflation rising CMD +1: CONFIRMED. GOLD +1: NOT IN SOURCE (gold is not listed). US DM T10 T20 -1: INTERPRETATION.
- Inflation falling US DM T10 T20 +1: CONFIRMED (equities, nominal bonds). CMD -1: INTERPRETATION. GOLD -1: NOT IN SOURCE.
- EM is an equity in the growth rows but missing from the inflation rows: inconsistent. CORRECT TO add EM beside US DM.
- "card 2" as a source: WRONG. Card 2 section 1 item 1 says "none of the 183 states growth and inflation regimes or risk
  parity". CORRECT TO remove "card 2".

**V02 Investment clock (Merrill Lynch).** Source found: Greetham and Hartnett, "The Investment Clock", Special Report #1,
10 November 2004 ([copy](https://ks3-cn-beijing.ksyun.com/attachment/114caaf9991619a15e81a0a4b590837f)). Date 2004-11
CONFIRMED. Phases there: growth = OECD output gap (ISM for turning points); inflation = US headline CPI year on year.
Table 4 (real returns 1973-2004): Reflation bonds 9.8, stocks 6.4, cash 3.3, commodities -11.9; Recovery stocks 19.9,
bonds 7.0, cash 2.1, commodities -7.9; Overheat commodities 19.7, stocks 6.0, cash 1.2, bonds 0.2; Stagflation the text
says "Cash is the best asset class" (table: commodities 28.6, cash -0.3, bonds -1.9, stocks -11.7). HY: the text says
high yield behaves like cyclical equity, "outperforming Treasuries in the Recovery and Overheat phases" (shorter sample).
Table 6 (sector minus market, % a year), as read from the fetched copy:

| Sector | Reflation | Recovery | Overheat | Stagflation |
|---|---|---|---|---|
| Consumer Discretionary | 8.9 | 3.8 | -5.8 | -8.9 |
| Telecoms | -10.2 | 3.7 | -0.9 | 0.0 |
| Technology | -4.6 | 3.3 | 4.7 | -12.5 |
| Financials | 11.0 | 1.4 | -1.8 | 1.6 |
| Industrials | -4.5 | -0.4 | 4.3 | 2.1 |
| Basic Materials | 0.5 | -2.4 | -3.6 | 2.1 |
| Consumer Staples | 13.3 | -3.1 | 1.1 | 2.5 |
| Utilities | -4.7 | -3.1 | -3.2 | 6.4 |
| Oil & Gas | -12.8 | -4.4 | 4.2 | 14.7 |
| Pharmaceuticals | 5.6 | -4.5 | 2.9 | 11.6 |

- Reflation: T10 T20 +2 CONFIRMED; CASH +1 and US DM EM -1 CONTRADICT the table (stocks rank second, above cash).
  CORRECT TO US DM EM +1, CASH -1. HY -1 NOT IN SOURCE (drop). CMD -2 CONFIRMED.
  Sectors: FIN STAP HLTH DISC +1 CONFIRMED; ENE IND -1 CONFIRMED; MAT -1 CONTRADICTS (+0.5); TECH, UTIL, COMM -1 missing.
- Recovery: US DM EM +2, T10 T20 +1, CASH -1, CMD -2 CONFIRMED; HY +1 CONFIRMED (text). Sectors: TECH COMM DISC +1
  CONFIRMED; MAT +1 CONTRADICTS (-2.4); STAP UTIL HLTH -1 CONFIRMED; ENE -1 and MAT -1 missing.
- Overheat: CMD +2, US DM EM +1, CASH -1, T10 T20 -2 CONFIRMED. HY: text says +1 against Treasuries (add HY +1).
  Sectors: IND TECH ENE +1 CONFIRMED; MAT +1 CONTRADICTS Table 6 (Basic Materials -3.6; the text says mining stocks do
  well in Overheat, so table and text disagree; the correction follows the table); HLTH +1 missing; FIN -1 weak (-1.8);
  DISC -1 CONFIRMED; STAP -1 CONTRADICTS (+1.1); UTIL MAT -1 missing.
- Stagflation: CASH +2 CONFIRMED (text), CMD +1 CONFIRMED, T10 T20 -1 CONFIRMED, US DM EM -2 CONFIRMED, HY -2 NOT IN
  SOURCE. Sectors: UTIL STAP HLTH ENE +1 CONFIRMED; TECH DISC -1 CONFIRMED; FIN -1 CONTRADICTS (+1.6); IND -1 CONTRADICTS
  (+2.1); MAT +1 missing.
- RE and SMALL: not in the source (0 everywhere, as written).

**V03 Business cycle (Fidelity).** Earliest edition located: Fidelity Leadership Series, January 2017
([pdf](https://www.fidelity.com/webcontent/ap101883-markets_sectors-content/18.09.0/business_cycle/Business_Cycle_Sector_Approach.pdf));
it uses data 1962-2010 for its return exhibits and cites the companion "The Business Cycle Approach to Asset Allocation"
(September 2014). Later editions (2019, 2020, May 2021,
[pdf](https://fidelity.com/bin-public/060_www_fidelity_com/documents/fixed-income/Business_Cycle_Sector_Approach.pdf))
change the grid (telecom becomes communication services; real estate split out). No first-publication date is printed.
CORRECT the date to 2017-01 (edition pinned) unless the builder documents an earlier edition before the build. Phases
there come from a probabilistic model of profits, credit, inventories, jobs and policy; ours are a stand-in.
Sector cells, against the 2017 text (++/+ out, --/- under):
- Early: DISC FIN IND TECH RE +1 CONFIRMED; ENE COMM UTIL -1 CONFIRMED; MAT +1, STAP -1, HLTH -1 NOT IN the 2017 text
  (the 2021 exhibit text extraction suggests materials + and staples/health - early, but it is not column-readable).
  SMALL +1 NOT IN SOURCE (small caps are not mentioned).
- Mid: TECH +1 CONFIRMED; MAT UTIL -1 CONFIRMED; COMM +1 NOT IN the 2017 edition (telecom is not named for mid).
- Late: ENE MAT STAP HLTH UTIL +1 CONFIRMED; DISC TECH -1 CONFIRMED.
- Recession: STAP UTIL HLTH +1 CONFIRMED; COMM +1 missing (telecom + in 2017); IND TECH RE FIN MAT -1 CONFIRMED;
  SMALL -1 NOT IN SOURCE.
Asset cells (companion paper, qualitative only: stocks best early, still ahead mid, weak late, poor in recession; Treasuries
the reverse, best against stocks in recession, worst early; HY grouped with stocks, cash with Treasuries): directions of US
DM EM, HY, T10 T20, CASH CONFIRMED as directions, sizes INTERPRETATION. CMD +1 late and CMD -1 recession NOT IN SOURCE
(commodities are not an asset class in either text). Late T10 T20 -1 NOT IN SOURCE.

**V04 Policy and liquidity (card 1, R1-R4).** Compared with CARD_1.4_policy_liquidity.md section 4 (lines 61-73).
- R1: oil_12m > 0 = WTISPLC 12-month change (version L 12) CONFIRMED; dollar: board DXY / Fed broad before (card:
  TWEXMMTH then DTWEXBGS) = stand-in; FF above 12 months earlier = version "rate FEDFUNDS, L 12" CONFIRMED; gate off =
  version CONFIRMED. Action "long US 2-year note and US 10-year bond": T10 CONFIRMED, T20 NOT IN SOURCE (added).
- R2: FF >= 0.25 above T = 12 months earlier, k = 2: versions CONFIRMED. Warning (a) card = GS5 minus GS2 below zero;
  val(curve) is 10-year minus 3-month: a stand-in for a different spread (inverts at other times). (b) BAA-GS10 above its
  level 6 months earlier = val(baa_speed) > 0 CONFIRMED. (c) M2 12-month growth below its level 24 months earlier
  CONFIRMED. T20 added.
- R3: FF >= 0.25 below 3 months earlier CONFIRMED; spread below its expanding median ~ S(baa) < 50 CONFIRMED (version);
  card reads the S&P 500 PRICE level above its 10-month average; val(trend) is the total-return level (stand-in).
  US +1, T10 -1 CONFIRMED; T20 -1 added.
- R4: core CPI > 5.0 and FF below it CONFIRMED (version 5.0; CPILFENS for CPILFESL); action B (short bonds, short S&P,
  long commodities) CONFIRMED as a version; T20 added.
- Departure not listed: the card's common rule "A position runs from the first month the condition holds until 12 months
  after the last such month, unless stated" applies to R1-R3 (R4 states "no 12-month tail"). V04 drops the tail. CORRECT
  TO add it (V14 R2 keeps the same tail, so the two views are inconsistent as written).
- R5 (not on the menu) and R6 (held back) are left out without saying so: add the note.
- Date "none": CONFIRMED (card section 9: all six rules hindsight).

**V05a Marks.** "Mastering the Market Cycle", published 2 October 2018: 2018-10 CONFIRMED (from the checker's knowledge;
the book is qualitative). The book states the credit-cycle direction (buy credit when the window is shut, be careful when
it is wide open): HY +2 / -2 and US +1 / -1 = direction CONFIRMED, sizes and thirds INTERPRETATION. T10 +1 when tight:
NOT IN SOURCE. SMALL FIN +1 / -1: NOT IN SOURCE (no sector calls). CORRECT TO level A only, T10 dropped.

**V05b Gilchrist and Zakrajsek.** AER 102(4), June 2012: date CONFIRMED. The paper predicts economic activity with the
excess bond premium (a model estimate: class C on the board, so it is not used) and gives no asset or sector table.
Every tilt NOT IN SOURCE; the reading (6-month change of the Baa spread) is not their measure. CORRECT TO date "none",
source "written here, idea from Gilchrist and Zakrajsek 2012".

**V06 Yield curve.** Estrella and Mishkin, FRBNY Current Issues in Economics and Finance 2(7), June 1996
([pdf](https://www.newyorkfed.org/research/current_issues/ci2-7.pdf)): date CONFIRMED; the 10-year minus 3-month spread
(= the board's curve) predicts recessions about four quarters ahead. No asset or sector table: every tilt NOT IN SOURCE.
CORRECT TO date "none" (signal from the paper, tilts written here).

**V07 Valuation.** Campbell and Shiller, "Valuation Ratios and the Long-Run Stock Market Outlook", Journal of Portfolio
Management 24(2), Winter 1998 (doi 10.3905/jpm.24.2.11): date 1998-01 CONFIRMED as the Winter issue. The paper ties the
10-year P/E to 10-YEAR stock returns; the 6-12 month horizon here is a departure (state it). CAPE leg US -1 / +1:
CONFIRMED in direction. ey_gap leg (the "Fed model" gap): NOT IN SOURCE. Real-yield leg (T10 T20, GOLD): NOT IN SOURCE.
Baa leg (HY): NOT IN SOURCE. CORRECT TO split: V07 = CAPE leg only, dated; the other three legs become V13 "Yields and
spreads", date "none" (the number V13 is free in the table).

**V08a Trend (Faber).** "A Quantitative Approach to Tactical Asset Allocation", Journal of Wealth Management, Spring 2007
(SSRN working paper 2006): 2007-03 acceptable (a later date is conservative). Rule: hold an asset while its month-end
level is above its 10-month average, else move that share to T-bills; universe S&P 500, EAFE, US 10-year Treasuries,
GSCI, REITs. US DM T10 CMD +1 / -1: CONFIRMED as "in / out" (the -1 against the median is INTERPRETATION of "out"). EM,
T20, HY, GOLD: the rule applied outside the paper's universe (INTERPRETATION). CASH +1 when more than half are -1: written
here (in the paper cash grows with every asset that is out).

**V08b Industry momentum.** Moskowitz and Grinblatt, Journal of Finance 54(4), August 1999
([record](https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1249-1290.html)): date CONFIRMED. From the checker's
knowledge of the paper (confirm against its text at the build): 20 value-weighted industries, ranked on 6-month returns,
the top 3 bought and bottom 3 sold, held 6 months. The view's 12-month window and 4 / 4 of 12 items INTERPRETATION;
SMALL is not an industry: NOT IN SOURCE. CORRECT TO 6 months, 3 / 3 among the 11 sectors, SMALL no stance.

**V09 Oil and copper (card 5).** CARD_1.4_commodity_balances.md: the card's one forward rule R1 (range break) was later
dropped by its diagnostic (C5-D2, CLAUDE.md 2026-11-28); R2 is held back; on the curve the card says "no quote of his
states a trade on the curve's sign" (section 4); copper appears only as forecast F1. Every V09 tilt (CMD, ENE +2 / -2,
DISC, EM, MAT, IND) NOT IN SOURCE. CORRECT TO source "written here, from card 5's causal model (chain 3)", name without
Andurand, date "none" (already none).

**V10 Dollar cycle.** "written here from the investor library", no table cited: acceptable with date "none"; it is a
written-here view and must be described as such.

**V11 Money and the Fed.** Card 1 C5 ("quantity of liquidity") is marked ASSERTED and called the card's weakest link
(card 1 section 1 item 4); the one money-growth trade in the card is a short of the 2-year (a rates trade). US EM HY
GOLD SMALL tilts NOT IN SOURCE. Date "none" correct; the source cell should say "written here; card 1 calls this chain
its weakest link".

**V12 Crowding.** Fisher and Statman, "Investor Sentiment and Stock Returns", FAJ 56(2), March/April 2000
([record](https://ideas.repec.org/a/taf/ufajxx/v56y2000i2p16-23.html)): date 2000-03 CONFIRMED. Sentiment of individual
investors and of Wall Street strategists is a contrary sign for S&P 500 returns and "can inform tactical asset
allocation"; the paper found no support for a small-cap link. US -1 / +1 CONFIRMED; CASH +1 / -1 INTERPRETATION (the
TAA counterpart); HY, SMALL, TECH NOT IN SOURCE. The reading is wrong for the source: G(flows) holds spx_spec, margin,
hh_equity, netliq, putcall, aaii (netliq and bill_share measure liquidity, not crowding). The paper's small-investor
survey is the AAII survey (checker's knowledge; confirm at build), which is board reading aaii (A, scored from 1997-07).
CORRECT TO S(aaii), level A only, US and CASH.

**V14 Debt cycle rules (card 2).** CARD_1.4_regime_debt_cycle.md section 4 (lines 63-65). R1: bar 0.0 version, no hedge
gate CONFIRMED; real yield with headline CPI (board realyield) instead of CPILFESL = stand-in; action short US 10-year:
T10 CONFIRMED, T20 added. R2: X 1.5, no labour gate, the 10x arithmetic, the tail "until 12 months after the last"
CONFIRMED; US -1 CONFIRMED. List the stand-in and the added T20. Date "none" CONFIRMED.

**V15 Situations.** Against 2.13 (moves table):
- The table mixes the "alone" and "combined" columns. S03 takes T10 from "alone" (combined uses 20 yr+); S01 omits the
  combined column's small caps and tech fund. CORRECT TO the combined column throughout.
- S04 "US -1" is wrong at level A: the move goes from stock funds into the energy fund, so the US stock weight does not
  change. CORRECT TO no level-A tilt for S04.
- S12 is unconditional here (US +1, CASH -1) while in part 2 it only restores stock weight that risk moves took out. Keep,
  but say so.
- S15, S16 absent (dropped by the Galt rule): CONFIRMED. S17 no stance: CONFIRMED.
- "the deciding state file" is not pinned. It exists at docs/research/monitor/results_2026-12/states_deciding.csv
  (values '', 0, 1; sha256 ac87b42e1563f6bfdc8354a7077341a6de33aacde03ea70edfdbc6600a617cce; not on branch situations-inputs as 3.11 says).
- Note: the history test of these situations had run (all "undecided") before part 3 was written; V15 takes all of them
  without selection, so this is recorded, not a defect.

**Summary of job 1.** Of the 16 views, the asset or sector tilts come from the named published source for V01 (boxes),
V02, V03 (after the corrections), V07 (CAPE leg), V08a, V08b and V12 (US leg). They come from our own coded cards for V04
and V14 (with stand-ins), from part 2 for V15, and are written here for V05b, V06, V09, V10, V11 and the V07 non-CAPE legs.
V05a is half and half.

---

## Job 2. Orientation and first months

Checked against registry `dir` and 1.4 ("high score = more pressure"):

| Phrase in 3.3-3.4 | Registry | Verdict |
|---|---|---|
| G(growth) < 50 = strong | growth members sahm +1, payrolls -1, indpro -1, housing -1, claims +1, curve -1, gdp -1 | correct |
| improving if G(growth) at t <= t-6 | lower pressure = better | correct; ties (4% of months: 27 of 617, scores stored as whole numbers) fall to "improving" |
| inflation rising if G(inflation) up | cpi, core_cpi, cpi_speed, expect, stockbond all +1 | direction right, but stockbond (stock-bond correlation) is not inflation; 15 of 617 ties fall to "falling" |
| S(copper_12m) <= 33 = copper strong | dir -1 | correct |
| S(m2) <= 33 = money growing fast | dir -1 | correct |
| S(curve) <= 33 = steepest third | dir -1 | correct |
| S(ey_gap) >= 67 = stocks dear against bonds | dir -1 (low gap = pressure) | correct |
| S(baa) >= 67 wide; S(baa_speed) >= 67 widening | +1, +1 | correct |
| S(cape) >= 80 dear | +1, window two | correct |
| S(realyield) >= 67 high real yield | +1 | correct |
| S(dollar_12m) >= 67 dollar rising | +1 | correct |
| G(flows) >= 67 crowded | 1.4: high = crowded; but netliq (-1) and bill_share (-1) are liquidity and supply readings | mixed meaning (see V12) |
| val(oil_curve) > 0 | % front over second, above zero = tight | correct |
| val(trend) > 0 | % total-return level over its 10-month average (t included, board.py line 697) | correct |
| val(fed_gate) < 1.0 | points above the 24-month low of FEDFUNDS | correct, units points |
| val(realyield) < 0 | points, 10-year minus headline CPI | correct |
| val(core_cpi) > 5.0, FF < val(core_cpi) | % year on year (CPILFENS), FF in % | correct units |
| val(y10_12m) >= 1.5 | points | correct |

No view uses a class L or C reading. All group scores used (growth, inflation, flows; B2: eight groups) average A and B
scores only (1.4). Allowed.

Group composition changes inside the 6-month comparison (pinned board): growth adds gdp 1975-10 and claims 1978-01;
inflation adds expect 1987-12; flows changes 7 times (putcall leaves 2020-01 and returns 2026-10, hh_equity joins 2023-08).
A change in members moves the group score with no change in the economy, so the direction dials can flip on a membership
change. Fix: compare t and t-6 over the members scored at both dates (correction M7).

First month each reading is scored (pinned board; values exist earlier where shown):

| Reading | First scored | Last | Note |
|---|---|---|---|
| G(growth), G(inflation), other groups but flows | 1975-01 (t-6 needs the runner's pre-1975 grid) | 2026-11 | |
| G(flows) | 1997-08 | 2026-11 | |
| oil_12m, curve, baa, baa_speed, trend, core_cpi, realyield, copper_12m, fed_gate, y10_12m | 1975-01 | 2026-11 | |
| dollar_12m | 1983-12 (value 1975) | 2026-11 | |
| m2 | 1991-01 (value 1981-02) | 2026-11 | class B |
| oil_curve | 1994-12 (value 1985-01) | 2024-06 | EIA stopped (2.19) |
| cape, ey_gap | 1975-01 | 2025-02 | multpl refused (2.19) |
| aaii (for corrected V12) | 1997-07 | 2026-11 | |

So, with the val() rule of correction M5 (a val() reading is used only once it is scored), the first month with a stance:
V01-V03 1975-01 (if the runner's grid has the groups at 1974-07); V04 1975-01 for R1 once dollar_12m is scored (1983-12),
R2 with two warnings until 1991-01, R3 and R4 1975-01; V05a, V05b, V06, V07, V13 (new), V14 1975-01; V08a each item's
10th month; V08b 1975-01; V09 copper leg 1975-01, oil leg 1994-12 to 2024-06; V10 1983-12; V11 1991-01; V12 1997-07 (aaii)
or 1997-08 (G(flows) as written); V15 from each situation's first scorable month. The live record of V07 (CAPE, ey_gap) and
V09 (oil leg) is dark until those sources come back; under 3.1 as written the WHOLE view is dark (correction M5).

---

## Job 3. Definitions: places where two builders would differ

1. "FF = the stored Fed funds rate": the board stores no FF reading (fed_gate uses FEDFUNDS inside). Source, unit and
   timing not given.
2. "level 12 months earlier": the month t-12 value, or a value known 12 months earlier? Same answer for monthly averages,
   but must be said.
3. V06 "any of the 11 month-ends before": t-1..t-11 (clear), fine; V14 R2 / card tails "until 12 months after the last":
   must be written as a causal look-back.
4. V08a: 10-month average including t or not (Faber and the board include t); what if fewer than 10 levels exist; CASH
   "more than half of the other items with a stance" (count among items with a V08a stance at t).
5. V08b: ties; minimum number of items; SMALL ranked with sectors or not.
6. V15: which file; grey ('') = off or = no stance; the cut applies per item after summing.
7. "a view has no stance in a month in which a reading it needs is missing": per view or per sub-rule? As written, V07 and
   V09 have no stance at all after 2025-02 / 2024-06, V15 has no stance whenever any one of 14 situations is grey (before
   about 2000, and 2003-2012 for S05), V04 none before 1991 (m2).
8. "not yet scorable (1.4)" for val() readings: does val(m2) need the 10-year scoring rule? Builders will differ.
9. Stance 0 versus no stance: for E1's mean, does a view whose rules are all off (all items 0) count?
10. E1 "the sixteen views": V15 and the split V07/V13 included? B1, B2 excluded (yes by reading, say so).
11. E2: weight normalisation, per level or across levels, which edge (6, 12 or the average), base rates as of when,
    "at least 60 scored start months" counted how, first month E2 differs.
12. B1: one stance or one per horizon; "at least 60 such windows" per item; months where the item has no full window.
13. B2: penalty convention (10 on sum of squares or on mean), standardisation sample, missing group scores, first fit
    month (board_history starts 1975-01; the runner grid earlier), per horizon stances.
14. The median M when items are missing (EM before 1989-07, HY before 1980-02, DM stand-in, gold); with 9 items the median
    IS one item's return, so one item ties with M in every start month.
15. Level B before the sector funds: French industry stand-ins of 2.13 (fine, say so); COMM is telecom before XLC
    (2018-07), a different business mix; XLF's stand-in includes French RlEst, which is also the RE item.
16. "full window" at the sample end and inside: return in every month t+1..t+h.
17. Item to series mapping: menu.csv has us_stocks, non_us, em, tsy_7_10, tsy_20, tbills, gold, commod and the sector
    funds; HY is only in targets.csv (hy); T20 exists twice (menu tsy_20, targets tsy_long). Say which column.
18. Pins: 3.11 pins the board to "branch monitor-data-2026-12-07"; the board file is macro/site_data/monitor/
    board_history.json on main (sha256 4f6fe7ca...), the branch holds the raw store (d28d93a).

All closed by correction M5 (exact text below).

---

## Job 4. Look-ahead

- Views V01-V15: read only board readings as stored for month-end t, plus look-backs (V06, tails). No look-ahead once the
  tails are written as look-backs. The board's own known limit (1.9) carries over: monthly averages of month t (GS10,
  TB3MS, FEDFUNDS, BAA10YM, H.10) are used at the end of t but published 1-3 business days later. In the replay this is a
  small advantage; in the LIVE record it is real look-ahead unless the live window starts when the stance is written
  (correction M8).
- B1: windows "that ended by t" (s + h <= t) are known at t. Sound.
- B2: fitted in December y on windows ended by December y, used for January..December of y + 1. Sound.
- **E2: look-ahead.** 3.6 computes base rates over "all start months of the sample", and E2's weights use "edge of V
  (3.6)". At t this edge would use base rates from windows that end after t (to 2026). That is the future. A 12-month
  window from t-12 ends at t and is known at t (returns month-end to month-end; for French stand-ins in history the
  publication lag does not matter, live uses fund closes). Fix: as-of base rates (correction M3).
- V14 R2 "until 12 months after the last": causal only if read as "on at t when the condition held at t or at any of the
  12 month-ends before". Write it so.
- V06 "any of the 11 month-ends before": causal.
- **Averaged item prices (look-ahead inside the outcome).** T10 and T20 before IEF / TLT (2002-08) are par bonds priced
  from FRED's MONTHLY AVERAGE yields (2.22 runner details), and GOLD before GLD (2004-12) is the Macro Compass file of
  MONTHLY AVERAGES (2.24 S2). A return "from month-end t" of such a series really runs from mid-month t to mid-month t+h:
  half a month of it lies before the stance date, and averaging makes monthly returns autocorrelated (Working's effect).
  A trend view (V08a), B1 and B2 then score better on these items by construction, and the median M moves with them. Fix:
  month-end yields for the par bonds, gold missing before GLD (correction M4). HY before 1985-02 comes from a daily file
  that updates once a month (2.24 S5): stale, a smaller version of the same problem (SHOULD S7).
- Base rates over the whole sample inside the score (3.6): sound for SCORING, because the score compares the view with a
  standing stance over the same months and is not something anyone trades. It must be described that way, and the base
  rate must be computed on the same sample as the score (all, half, clean, live), with ties counted half (correction M2).

---

## Job 5. Statistics

**Is the edge a fair measure, and does a standing stance score exactly zero?** Not as written. Worked example by hand,
level A, a view always +1 on US, four start months. Month 1: R_US above M. Month 2: above. Month 3: R_US equals M (with
an odd number of items the median IS one item's return, so this happens in every month for one item). Month 4: below.
Right calls = 1 + 1 + 0.5 + 0 = 2.5. Base rate as written ("share in which R_i > M") = 2/4 = 0.5, sum over 4 calls = 2.0.
Edge = (2.5 - 2.0) / 4 = +0.125: a standing stance "beats" itself. With ties counted half in the base rate:
(2 + 0.5)/4 = 0.625, sum 2.5, edge = 0. With 9 items and gaps, ties occur in every start month for the median item, so
this bias is not rare. Correction M2 fixes it and states the denominator (start months where the item has a full window
and M exists). With that fix, test (c) of 3.11 holds exactly for a view that has a stance in every month.

The edge counts calls equally: a +2 and a +1 count the same, and a month with 8 calls weighs 8 times a month with 1. Say
so in 3.6 (sizes matter only for E1 and the paper portfolio).

**Bootstrap.** Stationary bootstrap of start months, mean block 24, base rates recomputed in each draw, same draws for all
views: right idea. Mean block 24 covers the 11-month overlap of 12-month windows. It does not cover stances that last
years: CAPE above its 80th percentile, credit in its outer thirds and dollar cycles last 3-10 years, so one regime is one
observation. With block 24, intervals for such views will be too narrow. Add a sensitivity at mean block 60, and let the
larger p decide (SHOULD S2).

**Romano-Wolf.** Not specified enough: studentised or not, centring, one-sided, how "behind" is tested, members without a
score. Exact text in correction M9 (studentised by the bootstrap standard deviation, centred at the observed score,
one-sided max-statistic step-down; "behind" = the same on minus the score; separate families for ahead and behind).

**Clean months and Holm.** Sound as a third family. Two gaps: (a) after job 1, dates must belong only to views whose
source states the tilts (otherwise the "clean" months test tilts written in 2026); (b) the clean p needs a method: the same
bootstrap restricted to clean start months, one-sided, Holm at 5%. Which views can reach 120 clean start months with a
full 12-month window (start month after publication, window ended by 2026-11): V01 (2012-02 on: about 166), V02 (about
252), V07 CAPE (about 312 to the CAPE end, 2025-02), V08a (about 224), V08b (about 315), V12 (about 308; aaii scored from
1997-07). V03 at 2017-01 (about 106) and V05a (about 85) read "too few clean months".

**Placebo by relabelling.** For table views, permuting items is clear. For views whose stance comes from each item's own
data (V08a, V08b, B1, B2), "move the tilt table" has no table to move. Define it as permuting the computed stance vector
(stance'_j(t) = stance_pi(j)(t), the same pi every month). That still tests "own signal on own item" against "another
item's signal": valid. Items without a series that month take no stance. p = (1 + count at or above) / (1 + 1,000)
(SHOULD S4).

**Model confidence set.** Hansen-Lunde-Nason needs a loss per period on a common sample; views call different items in
different months. As written it cannot be computed the same way twice. Drop it or define the loss (SHOULD S5).

**Minimum evidence.** No minimum number of calls or episodes stands behind a label. V04 R4 (core CPI above 5% with FF below)
is on in about two episodes (1970s-early 1980s and 2022); a view with 30 call months in two episodes could be "ahead of
chance" on block-bootstrap p. TESTING_PROTOCOL 7 requires >= 48 on-months and >= 3 episodes for rule layers; the same
logic is needed here (correction M6).

**Power, in plain words.** 1975-2025 holds about 50 separate 12-month windows (about 35 in the first half, 15 in the
second). Slow views change stance only a handful of times. Each item's "beat the median or not" is close to a coin toss.
To be labelled "ahead" in a family of about 18-20 members, a view must be right clearly more often than a standing stance
(on the order of 15-20 points more often, not 3-5) AND in both halves. Expect almost every view to read "undecided".
"Held up after it was published" rests on 10-25 separate windows and will almost never be reached. Write this into 3.7
(SHOULD S1), so that "undecided" is read as "history cannot tell", not as "does not work".

---

## Job 6. Outcomes without a consequence, and picking winners

Missing rows in 3.10:
- E1 (the headline) is behind chance on the replay.
- A view is "too few calls" (after M6) or "too few clean months".
- A view's clean score is negative or its clean p is high ("did not hold up").
- A view is ahead of chance but its placebo p is high.
- The regime census (3.11 step 3) shows a view rarely or never on, or a view dark live (V07, V09 sources stopped).
- B1 scores above E1 or above every view (B1 is not tested but is printed).
- A live view diverges from its replay label before the first live review.
- The views ledger cannot be appended, or its board hash differs from the pinned / weekly board.
- A source of a dated view is found to have an earlier edition after the build.

Picking winners after the fact: 3.10 keeps E1 at equal weights in every case and E2 is decided in advance: good. The page,
however, will show 16-17 replay scores side by side; ordering views by score, or highlighting "ahead" views on the
headline, invites picking by eye. Fix: views in registry order, labels with the hindsight words, no "best view" line
(SHOULD S6).

---

## Job 7. Honesty of the framing

3.1 says "Sixteen views written from investors' stated playbooks and from published tables". After job 1: three views take
their tables from published allocation papers (Bridgewater, Merrill Lynch, Fidelity; the last two are broker and fund
marketing research, not "top systematic investors"); four take a signal from academic papers and most of their tilts are
written here; two come from our own coded cards (stand-ins, hindsight); one from part 2; four or five are written here.
"Nothing is fitted" is true of numbers, but the choice of items, signs and sizes for the written-here cells was made in
December 2026 with the history known. 3.1 should say exactly this (correction M12). "Clean months" is honest only for views
whose source states the tilts (M1 fixes the dates). The label words "written in 2026 with the history known" are right
and should also appear beside every clean score of a view whose phase or reading is a stand-in (V01-V03).

---

## Job 8. Other items that should stop the build

- The view count and names change with the corrections (V07 split into V07 and V13): update "sixteen" in 3.1, 3.4, 3.5.
- E1 counts shared signals more than once (Baa spread in V05a and V13; FF in V04 and V11; real yield in V14 R1 and V13;
  dollar in V04 R1 and V10). Equal weight is still a fair headline, but say it (SHOULD S8).
- 3.8 paper portfolio: the baseline holds only US and T10, so every minus tilt on DM, EM, HY, GOLD, CMD, T20, CASH is
  clipped to zero and only plus tilts act on them. Say so (SHOULD S9).

---

# Corrections

Numbered; MUST = before the build, SHOULD = before the build if possible, else logged as a known limit. Text in quotes or
tables is the exact replacement for the protocol.

## M1 (MUST). Replace these rows of the 3.4 table

| View | Source, date | Level | Rule |
|---|---|---|---|
| V01 Growth and inflation boxes (Bridgewater) | Bridgewater, "The All Weather Story", 2012-01: the four boxes (growth rising: equities, commodities, corporate credit, EM credit; growth falling: nominal and inflation-linked bonds; inflation rising: inflation-linked bonds, commodities, EM credit; inflation falling: equities, nominal bonds). The source holds all four boxes at equal risk without forecasting; the timing rule (the dials of 3.3) and the minus tilts (assets of the opposite box) are written here | A | growth improving: US DM EM HY CMD +1, T10 T20 -1; deteriorating: US DM EM HY CMD -1, T10 T20 +1. Inflation rising: CMD +1, US DM EM T10 T20 -1; falling: US DM EM T10 T20 +1, CMD -1 |
| V02 Investment clock (Merrill Lynch) | Greetham and Hartnett, "The Investment Clock", Merrill Lynch, 2004-11 (Table 4 and its text for asset classes; Table 6 for sectors; phases there from the OECD output gap and US CPI, here from the dials). Asset classes: best +2, second +1, third -1, worst -2 (stocks = US DM EM, bonds = T10 T20; stagflation follows the text, "Cash is the best asset class"); HY +1 where the text says it beats Treasuries. Sectors: +1 where Table 6 is +2.0 points or more, -1 where it is -2.0 or less (Pharmaceuticals = HLTH, Telecoms = COMM, Oil & Gas = ENE, Basic Materials = MAT; RE and SMALL not in the source) | A, B | phase = growth direction x inflation direction. Reflation (deteriorating, falling): T10 T20 +2, US DM EM +1, CASH -1, CMD -2; STAP FIN DISC HLTH +1, ENE COMM UTIL TECH IND -1. Recovery (improving, falling): US DM EM +2, T10 T20 +1, HY +1, CASH -1, CMD -2; DISC COMM TECH +1, HLTH ENE STAP UTIL MAT -1. Overheat (improving, rising): CMD +2, US DM EM +1, HY +1, CASH -1, T10 T20 -2; TECH IND ENE HLTH +1, DISC MAT UTIL -1. Stagflation (deteriorating, rising): CASH +2, CMD +1, T10 T20 -1, US DM EM -2; ENE HLTH UTIL STAP IND MAT +1, TECH DISC -1 |
| V03 Business cycle phases (Fidelity) | Fidelity Leadership Series, "The Business Cycle Approach to Equity Sector Investing", edition of January 2017 (2017-01; the earliest edition located; data 1962-2010), sectors as its text states; asset classes from the companion "The Business Cycle Approach to Asset Allocation" (2014-09), which gives directions only (sizes written here). Phases there from Fidelity's model, here from the dials | A, B | phase = growth level x growth direction. Early (weak, improving): US DM EM +2, HY +1, T10 T20 -1, CASH -2; DISC FIN IND TECH RE +1, ENE COMM UTIL -1. Mid (strong, improving): US DM EM +1, HY +1, CASH -1; TECH +1, MAT UTIL -1. Late (strong, deteriorating): no level-A tilt; ENE MAT STAP HLTH UTIL +1, DISC TECH -1. Recession (weak, deteriorating): T10 T20 +2, CASH +1, US DM EM -2, HY -2; STAP UTIL COMM HLTH +1, IND TECH RE FIN MAT -1 |
| V04 Policy and liquidity (Druckenmiller, Bessent) | card 1 rules R1-R4 (CARD_1.4_policy_liquidity.md), one version each: R1 L 12, rate FF, R4 gate off; R2 T 12, k 2, gate off; R3 spread below its median, no gold; R4 threshold 5.0, action B. Stand-ins: 10-year minus 3-month for 5-year minus 2-year, the board's dollar for TWEXMMTH / DTWEXBGS, the S&P 500 total-return trend for its price trend, CPILFENS for CPILFESL; T20 added beside the card's 2-year and 10-year; R5 (not on the menu) and R6 (held back) left out; none | A | R1 squeeze: val(oil_12m) > 0, val(dollar_12m) > 0 and FF above FF 12 months earlier: T10 T20 +1. R2 tightening into warnings: FF at least 0.25 above FF 12 months earlier and at least two of the warnings that can be read (val(curve) < 0; val(baa_speed) > 0; val(m2) below val(m2) 24 months earlier); with only two readable, both: T10 T20 +1. R3 easing into strength: FF at least 0.25 below FF 3 months earlier, S(baa) < 50 and val(trend) > 0: US +1, T10 T20 -1. R1, R2 and R3 are on at t when their condition held at t or at any of the 12 month-ends before (card 1 section 4: until 12 months after the last such month). R4 behind on inflation: val(core_cpi) > 5.0 and FF < val(core_cpi): T10 T20 -1, US -1, CMD +1 (no tail) |
| V05a Credit cycle, against the crowd (Marks) | Marks, "Mastering the Market Cycle", 2018-10 (direction only; thirds and sizes written here) | A | S(baa) >= 67 (spreads wide): HY +2, US +1. S(baa) <= 33 (tight): HY -2, US -1 |
| V05b Credit cycle, with the direction | written here; idea from Gilchrist and Zakrajsek (American Economic Review, 2012-06), whose measure (the excess bond premium, class C) is not used and who give no asset or sector table; none | A, B | S(baa_speed) >= 67 (widening fast): HY US -1, T10 T20 +1; SMALL FIN DISC IND -1, STAP UTIL HLTH +1. S(baa_speed) <= 33 (narrowing fast): HY US +1, T10 T20 -1; SMALL FIN DISC IND +1, STAP UTIL HLTH -1 |
| V06 Yield curve | written here; signal from Estrella and Mishkin (FRBNY Current Issues 2(7), 1996-06: the 10-year minus 3-month spread warns of recession about four quarters ahead), who give no asset or sector table; none | A, B | val(curve) < 0 at t or at any of the 11 month-ends t-1..t-11: T10 T20 CASH +1, US HY -1; STAP UTIL HLTH +1, SMALL FIN DISC IND -1. Else, if S(curve) <= 33 (steepest third): US HY +1, CASH -1; SMALL FIN DISC IND +1 |
| V07 Valuation (Campbell and Shiller) | Campbell and Shiller, Journal of Portfolio Management 24(2), Winter 1998 (1998-01); their horizon is ten years, ours 6-12 months | A | S(cape) >= 80: US -1; S(cape) <= 20: US +1 |
| V08a Trend, asset classes | Faber, "A Quantitative Approach to Tactical Asset Allocation", Journal of Wealth Management, 2007-03 (his items: US, DM, T10, CMD and REITs; "below" there means out, here -1); the rule is applied here also to EM, T20, HY, GOLD; the CASH line is written here | A | each item but CASH: total-return level at t above the average of its levels at the 10 month-ends t-9..t (t included; all 10 needed): +1, else -1. CASH +1 when more than half of the other items with a V08a stance at t are -1, else 0 |
| V08b Trend, sectors | Moskowitz and Grinblatt, Journal of Finance, 1999-08 (20 industries ranked on 6-month returns, top and bottom three; the build's check confirms these against the paper before any outcome) | B | among the 11 sector items with a 6-month total return to t (at least 8 needed): the 3 highest +1, the 3 lowest -1; a tie at the cut goes to the item earlier in the menu order of 3.2; SMALL no stance |
| V09 Oil and copper | written here, from card 5's causal model (CARD_1.4_commodity_balances.md chain 3: the curve as a gauge of tightness); the card states no trade on the curve's sign, and its one forward rule (R1) was dropped by its diagnostic C5-D2; none | A, B | val(oil_curve) > 0 and val(oil_12m) > 0: CMD +1; ENE +2, DISC -1. val(oil_curve) < 0 and val(oil_12m) < 0: CMD -1; ENE -2, DISC +1. S(copper_12m) <= 33 (copper strong): EM +1; MAT IND +1. S(copper_12m) >= 67: EM -1; MAT IND -1 |
| V10 Dollar cycle | written here (no source table); none | A, B | unchanged |
| V11 Money and the Fed | written here from card 1's chain C5, which card 1 marks ASSERTED and calls its weakest link; none | A, B | unchanged |
| V12 Sentiment, against the crowd | Fisher and Statman, Financial Analysts Journal 56(2), 2000-03 (individual investors' and strategists' sentiment is a contrary sign for the S&P 500; no small-cap link found); AAII is the individual-investor survey (the build's check confirms the paper used it; else a stand-in, noted); CASH is the allocation counterpart (written here) | A | S(aaii) >= 67: US -1, CASH +1. S(aaii) <= 33: US +1, CASH -1 |
| V13 Yields and spreads | written here (the earnings-yield gap, the real yield and the Baa spread are not in Campbell and Shiller); none | A | S(ey_gap) >= 67 (stocks dear against bonds): US -1, T10 +1; S(ey_gap) <= 33: US +1, T10 -1. S(realyield) >= 67: T10 T20 +1; S(realyield) <= 33: T10 T20 -1, GOLD +1. S(baa) >= 67: HY +1; S(baa) <= 33: HY -1 |
| V14 Debt cycle rules (Bridgewater card) | card 2 rules R1-R2 (CARD_1.4_regime_debt_cycle.md): R1 bar 0.0, no hedge gate, headline CPI (the board's realyield) for CPILFESL; R2 X 1.5, no labour gate; T20 added beside the card's 10-year; none | A | R1 not paid to hold: val(realyield) < 0: T10 T20 -1. R2 rates-only repricing: on at t when, at t or at any of the 12 month-ends before, val(y10_12m) >= 1.5 and the S&P 500's 12-month price change in % (board spx level) >= -10 x val(y10_12m): US -1 |
| V15 The situations of part 2 | part 2 (2.2, 2.13 "combined" column), registered 2026-12-07; states from docs/research/monitor/results_2026-12/states_deciding.csv (sha256 as pinned in 3.12 item 12) and, live, the weekly deciding states; none | A, B | every situation with state 1 adds its move; state 0 or grey ('') adds nothing. S01: US -1, CASH +1; SMALL TECH -1. S02: US -1, T10 +1. S03: T20 -1, US -1, CASH +1. S04: no level-A tilt; ENE +1, DISC IND -1. S05: T10 T20 -1, CASH +1, CMD +1. S06: US -1, T10 +1; SMALL -1. S07, S08: US -1, CASH +1; TECH -1. S09: EM DM CMD -1, CASH +1. S10, S11: US -1, CASH +1. S12: US +1, CASH -1 (unconditional here; in part 2 it only restores stock weight). S13: T20 +1, CASH -1. S14: US -1, CMD +1; ENE +1. S17: no stance at this menu. V15 has a stance at a level in a month when at least one situation with a tilt at that level is not grey |

The header of 3.4 reads
"## 3.4 The seventeen views (...)", and "Sixteen" / "sixteen" in 3.1 and 3.5 (E1) become "Seventeen" / "seventeen".

## M2 (MUST). 3.6, base rate and ties. Replace the third bullet of 3.6 with:

"- Base rate of a call on item i with sign s at horizon h in a sample: among the sample's start months in which item i has
  a full window and M exists, the share with R_i > M (s = +) or R_i < M (s = -), plus half the share with R_i = M. Edge =
  (right calls - sum of the calls' base rates) / calls. A call counts the same whatever its size (+1 or +2). A view that
  holds the same stance on the same items in every start month of a sample scores exactly 0 in that sample (worked
  example: always +1 on US, R_US above M, above, equal, below in four months: right 2.5, base rate 0.625, edge 0). The
  base rates use the whole sample on purpose: the score compares a view with a standing stance over the same months; it
  is a yardstick, not something anyone could have traded. They are computed separately for each sample (all, halves,
  clean, live) and inside each bootstrap draw."

## M3 (MUST). 3.5, E2 without look-ahead. Replace the E2 bullet with:

"- **E2 Views weighted by their record so far** (per level): weight w_V(t) = max(0, as-of score of V at t), where the
  as-of score is the average of V's 6-month edge over its calls with start month s and s + 6 <= t and its 12-month edge
  over its calls with s + 12 <= t, base rates (3.6) computed only on start months whose window ended by t. A view needs at
  least 60 start months with a call whose 12-month window ended by t, else w_V(t) = 0. m_i(t) = sum over views with a
  stance at the level and w_V(t) > 0 of w_V(t) x stance / 2, divided by the sum of those w_V(t); same cuts as E1. E2 = E1
  in any month in which fewer than three views have w_V(t) > 0. The first month in which E2 can differ from E1 is printed
  in the census."

## M4 (MUST). 3.2, item series for scoring. Add after the menu list:

"- Series used for scoring (columns of menu.csv and targets.csv on situations-inputs 8a941ade): US us_stocks, DM non_us,
  EM em, T10 tsy_7_10, T20 tsy_20, CASH tbills, GOLD gold, CMD commod, HY targets hy; TECH XLK, FIN XLF, ENE XLE, HLTH
  XLV, DISC XLY, STAP XLP, IND XLI, MAT XLB, UTIL XLU, RE XLRE, COMM XLC, SMALL small. Two changes for part 3 only (part 2's
  results stand): (a) before IEF and TLT, T10 and T20 are par bonds priced from MONTH-END values of the daily
  constant-maturity yields (DGS10 for T10; DGS20 for T20, else DGS30 priced as a 20-year bond, one series in both months
  as 2.24 M2), not from FRED's monthly averages; a month without a month-end yield is missing; (b) GOLD is missing before
  GLD's first full month (2004-12), because the stored stand-in is a monthly average. A return from an averaged price
  starts half a month before the stance date and is autocorrelated, so it would favour trend views. The splice table
  prints both versions."

## M5 (MUST). New section 3.12 "Definitions fixed before the build" (exact text):

"1. S(x) and G(g) are as stored in the pinned board (whole numbers). val(x) is the stored value, used only in months in
   which x is also scored (1.4), so that every reading starts the same way for every builder: dollar_12m from 1983-12, m2
   from 1991-01, oil_curve from 1994-12; cape and ey_gap end 2025-02 and oil_curve 2024-06 (2.19).
2. FF = FRED FEDFUNDS, monthly average, from the pinned raw store; month m's value is read at the end of m, as fed_gate
   does (1.9). "FF k months earlier" = the value of month t - k.
3. The S&P 500's 12-month price change = 100 x (spx(t) / spx(t - 12) - 1), spx = the board's month-end price level
   (1.3 item 8).
4. Sub-rules. Each sentence of a rule in 3.4 is a sub-rule (each R of V04 and V14, each situation of V15, each threshold
   pair of V05a-V13, each phase dial of V01-V03). A sub-rule is read when every reading it needs is available at t (for
   tails: at the months looked back); otherwise it is unread and adds nothing. A view has a stance at a level in a month
   when at least one sub-rule with tilts at that level is read; its stance on each item is then the sum of the tilts of the
   read sub-rules that are on, cut to -2..+2 (0 for items without such a tilt). With no read sub-rule at that level, the
   view has no stance. Unread sub-rules are counted by view and decade and printed. Section 3.1's last sentence is read
   this way.
5. Dials. Growth level: strong if G(growth) < 50, weak if > 50; at exactly 50 the previous month's level holds (unread if
   none). Growth direction: the mean of the growth members' A and B scores that are scored at both t and t - 6 (at least
   two), at t against t - 6: improving if lower, deteriorating if higher, equal = the previous month's direction (unread if
   none). Inflation direction the same with the inflation members (or by S1 if adopted).
6. Look-backs: "at t or at any of the k month-ends before" = months t, t - 1, ..., t - k; a tail of 12 months after the
   last on month is this look-back with k = 12.
7. Full window: item i has a full window at start month t and horizon h when it has a return in each month t + 1 .. t + h.
   M = median of R_i over the level's items with a full window (at least 5 at A, 6 at B, else the start month is not
   scored at that level and horizon).
8. Has a stance versus neutral: E1's mean (3.5) runs over views with a stance at the level at t, including views whose
   stance is 0 on every item. B1 and B2 are not in E1 or E2.
9. B1, per item and horizon: windows (s, s + h) with s + h <= t in which the item and M have full windows; share with
   R_i > M plus half the share with R_i = M; at least 60 such windows. B1 has a 6-month and a 12-month stance; each is
   scored only at its own horizon.
10. B2, per item and horizon: fitted each December y on start months s with s + h <= December of y and all eight group
    scores present (the runner's full grid before 1975); inputs standardised with the fitting sample's mean and standard
    deviation; objective = sum of squared errors + 10 x sum of squared slope coefficients, intercept not penalised; at
    least 120 windows; used for start months January to December of y + 1; a start month with any group score missing has
    no B2 stance. One stance per horizon, scored as B1.
11. Level B before the sector funds uses the French industry stand-ins of 2.13; COMM is telecom before XLC (2018-07), and
    XLF's stand-in includes the French RlEst industry, which is also the RE item: both printed in the splice table.
12. Pinned inputs: board macro/site_data/monitor/board_history.json sha256
    4f6fe7ca4b832062124fddc072787252c272f9890cf7ec2c1d8dbea191732ac3 (monitor-1.0.1); raw store monitor-data
    d28d93a + macro-data 264d0a2 (branch monitor-data-2026-12-07); menu.csv and targets.csv at situations-inputs
    8a941ade55b484788f8f9f555653237fdca6f97c; deciding states docs/research/monitor/results_2026-12/states_deciding.csv
    sha256 ac87b42e1563f6bfdc8354a7077341a6de33aacde03ea70edfdbc6600a617cce; the runner stops if any hash differs."

(Fix in 3.11 step 2: "Inputs pinned: as 3.12 item 12".)

## M6 (MUST). 3.7, minimum evidence for a label. Add as the first bullet of 3.7:

"- A view gets a label at a level only if, in EACH half, it has at least 60 start months with a call at each horizon and at
  least 3 spells (a spell = a run of consecutive start months with the same non-zero stance on the same item; spells are
  counted over all items). Otherwise it reads "too few calls", is shown with its record, is left out of the Romano-Wolf
  family, and is never "ahead" or "behind". The same rule (over the clean months) applies to "held up after it was
  published"."

## M7 (MUST). 3.3, dials. Replace the three bullets of 3.3 with item 5 of 3.12 (M5), adding: "A dial that needs t - 6 is
unread when fewer than two members are scored at both dates."

## M8 (MUST). 3.9, live timing. Add to 3.9:

"- Live stances are computed when the board holds month t's readings (monthly averages of month t are published 1-3
  business days after month-end, 1.9). A live call's windows start at the close of the day its ledger row is appended,
  from daily closes of the menu funds (as 2.13's first-day method), not at month-end t. The replay keeps month-end windows
  and every replay score carries the 1.9 note ("the replay is slightly better informed than a live reader")."

## M9 (MUST). 3.7, Romano-Wolf. Replace the second bullet of 3.7 with:

"- Two families per level (A, B): every view with a label-eligible score at that level (M6) plus B2, E1 and E2. Statistic
  per member: T_V = score_V / sd*_V, sd*_V = standard deviation of the member's bootstrap scores. Bootstrap statistics are
  centred: T*_V = (score*_V - score_V) / sd*_V. Romano-Wolf step-down (Romano and Wolf 2005, one-sided, max statistic
  over the members not yet rejected), adjusted p = (1 + number of draws with max T* at or above T_V) / 10,001, made
  monotone. "Ahead" uses the score; "behind" runs the same procedure on minus the score, as a separate family. A member
  whose score or sd* cannot be computed is left out and printed. The same 10,000 draws serve every member and both
  families."

And replace the clean-months bullet's last sentence with: "...form a third family: one-sided p from the same bootstrap
restricted to clean start months (centred, as above), Holm at 5%: **held up after it was published** if the adjusted p is
below 0.05; **did not hold up** if the clean score is at or below 0; otherwise "undecided after publication". Fewer than 120:
"too few clean months"."

## M10 (MUST). 3.4, dates. Only views whose source states the tilts keep a date: V01 2012-01, V02 2004-11, V03 2017-01,
V05a 2018-10, V07 1998-01, V08a 2007-03, V08b 1999-08, V12 2000-03 (as in M1). V05b, V06, V09, V10, V11, V13, V04, V14, V15:
none. Add to 3.4's note: "A date is kept only where the source itself states the items and signs; a signal taken from a
paper with tilts written here has no clean months."

## M11 (MUST). 3.10, add these rows:

| Outcome | Consequence |
|---|---|
| E1 is behind chance (replay) | shown on the headline with the label and the hindsight words; E1 stays the headline until the first live review |
| A view is "too few calls" or "too few clean months" | shown so with its record; it stays in E1 |
| A view did not hold up after it was published, or is undecided after publication | shown with that label beside its replay label; E1 keeps equal weights |
| A view is ahead of chance and its placebo p is 0.10 or more | both printed side by side with the words "the item choice may not matter"; the label stands |
| The census shows a view rarely on, or a view dark live (a source stopped) | printed; no rule changes; a dark view is shown "no stance: source stopped since <month>" and is left out of E1 while dark |
| B1 scores above E1 or above every view | printed in plain words; nothing changes |
| A live record differs from its replay label before the first live review | printed; nothing changes before the review |
| The views ledger cannot be appended, or its board hash is not the pinned or the weekly board's | no row is written that month; the gap is printed and never filled later |
| An earlier edition of a dated source is found after the build | the date is NOT moved earlier (more clean months would be selection); recorded in TRIAL_LOG |

## M12 (MUST). 3.1, framing. Replace the second and third sentences of the first bullet of 3.1 with:

"Seventeen views are registered: three take their asset and sector tables from published allocation papers (Bridgewater
2012, Merrill Lynch 2004, Fidelity 2017; the timing rule that applies them is ours); four take a signal from an academic
paper (Campbell and Shiller, Faber, Moskowitz and Grinblatt, Fisher and Statman) with the items they name; two (V04, V14)
are our own coded versions of investors' statements from the playbook cards, with stand-ins, all hindsight; one (V15) is
part 2's situations; seven (V05a in its sizes, V05b, V06, V09, V10, V11, V13) are written here. Two baselines and two
combinations are added. Nothing is fitted: every threshold is a convention fixed here (thirds: 33 / 67; halves: 50;
fifths: 20 / 80), but the choice of items, signs and sizes was made in December 2026 with the history known."

## M13 (MUST). V15 and the other changed rows go to the regime census unchanged; the census (3.11 step 3) also prints, per
view: the first month with a stance per level, unread sub-rules by decade, spells per half (M6), and the first month E2
can differ from E1.

---

## SHOULD

- **S1.** 3.3 inflation direction from CPI, as the Investment Clock defines it: "Inflation direction: rising if
  val(cpi_speed) > 0 (12-month CPI inflation above its value 6 months earlier), falling if < 0, equal = the previous
  month's direction." (G(inflation) contains stockbond, which is not inflation.)
- **S2.** 3.7 bootstrap: "Every bootstrap p is also computed with mean block 60 months (same seed); the larger of the two
  p-values decides. Reason: stances that last years make one regime one observation."
- **S3.** Power note, add to 3.7: "Power: 1975-2025 holds about 50 separate 12-month windows (35 in the first half, 15 in
  the second) and slow views change stance a few times. Only a view right on the order of 15-20 points more often than
  a standing stance, in both halves, can be labelled. Most views will read "undecided": history cannot tell, which is not
  the same as "does not work". "Held up after it was published" rests on 10-25 separate windows and will rarely be
  reached."
- **S4.** 3.7 placebo: "The placebo permutes the computed stance vector inside the level (stance'_j(t) = stance_pi(j)(t),
  the same permutation pi in every month), so it applies equally to table views and to V08a, V08b, B1, B2. An item without
  a series that month takes no stance. p = (1 + number of permutations with a score at or above the view's) / 1,001."
- **S5.** 3.7: delete the model-confidence-set bullet (no common loss per month is defined), or define a monthly loss
  before the build.
- **S6.** 3.9 / pages: "Views are listed in registry order on every page; no page orders views by score or names a best
  view."
- **S7.** 3.2: "HY is scored from 1985-02 (the earlier daily VWEHX file updates once a month, 2.24 S5)."
- **S8.** 3.5 E1: "E1 counts a shared reading once per view that uses it (Baa spread in V05a and V13; FF in V04 and V11;
  real yield in V13 and V14; dollar in V04 and V10). Equal weight is kept; the overlap is printed in the census."
- **S9.** 3.8: "Because the baseline holds only US and T10, minus tilts on the other items are clipped to zero; the line
  shows mostly the plus tilts."
- **S10.** 3.1 or 3.11: record that part 2's history test (all situations undecided) was known when part 3 was written;
  V15 takes every situation without selection.
- **S11.** V08a: print its clean score also on the paper's four items (US, DM, T10, CMD) alone.

---

## Sources used

- [The All Weather Story (Bridgewater, January 2012)](https://www.bridgewater.com/resources/all-weather-story.pdf)
- [The Investment Clock (Merrill Lynch, 10 November 2004), copy](https://ks3-cn-beijing.ksyun.com/attachment/114caaf9991619a15e81a0a4b590837f)
- [Fidelity, Business Cycle Approach to Equity Sector Investing, January 2017 edition](https://www.fidelity.com/webcontent/ap101883-markets_sectors-content/18.09.0/business_cycle/Business_Cycle_Sector_Approach.pdf)
- [Fidelity, same title, May 2021 edition](https://fidelity.com/bin-public/060_www_fidelity_com/documents/fixed-income/Business_Cycle_Sector_Approach.pdf)
- [Fidelity, The Business Cycle Approach to Asset Allocation (page)](https://institutional.fidelity.com/app/literature/white-paper/953042/the-business-cycle-approach-to-asset-allocation.html)
- [Estrella and Mishkin 1996](https://www.newyorkfed.org/research/current_issues/ci2-7.pdf)
- [Campbell and Shiller, update record (NBER w8221)](https://www.nber.org/papers/w8221)
- [Faber 2007, strategy summary](https://quantpedia.com/strategies/asset-class-trend-following)
- [Moskowitz and Grinblatt 1999](https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1249-1290.html)
- [Fisher and Statman 2000](https://ideas.repec.org/a/taf/ufajxx/v56y2000i2p16-23.html)

## Plain summary

The view system is a good idea and is registered before any result, but it is not ready to build. About half of the
"from the source" cells are not in the sources (gold in All Weather, several Investment Clock sectors with the wrong sign,
small caps in Fidelity, tilts for papers that give none), so some dates must go and the framing must say which views we
wrote ourselves. Four technical faults would bias the result: a view that never changes would score above zero because of
ties, the weighted combination peeks at the future, the old bond and gold prices are monthly averages that flatter trend
rules, and nothing stops a view with two episodes from being called "ahead". Each has exact replacement text above. Even
when fixed, expect almost every view to read "undecided": fifty years hold only about fifty separate yearly windows.
