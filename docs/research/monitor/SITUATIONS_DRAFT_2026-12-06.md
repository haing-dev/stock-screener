# Situation list: draft for the user's review (step 3, plan v1.1)

2026-12-06. DRAFT. Nothing here is registered, built or tested. The user strikes or adds situations before anything
is run; the confirmed list is then registered in MONITOR_PROTOCOL.md part 2 before any outcome table (plan 3.3).
Machine-readable specs: `situations_draft.json`. Quote check: `situations_quote_check.txt` (129 claim ids, all verbatim in
their source chunk). Board: monitor-1.0.0 (macro/monitor/registry.py, 85 indicators).

**Blind to results.** No return, hit rate, outcome or chart of what followed any reading was computed or looked up for
this draft. Situations were grouped by what investors in the library say causes what. Recorded limits: the project
notes loaded into every session (CLAUDE.md) and the README of docs/research/hf_macro carry summaries of earlier tests
(for example which Macro Compass cuts and card rules were kept or shelved); this draft did not use them, but its author
had seen them. All library recordings are from 2015 or later, so no situation is documented before 2011 (rule 5 of the
macro book does not apply to the monitor, but the dating is shown).

## 1. One-page summary

Legs: each leg is the average real-time score of the board indicators listed; ON when every leg is 65 or more, OFF when
any leg falls below 55. '(mirror)' = 100 minus the registered score (the low side of the indicator). 'Priced-in' = the
extra leg showing the market has not priced it; 'decides' = the label is read from the version with that leg (its data
start by 1990). Independent = investors from different firms whose quoted words state the mechanism (hosts, research
analysts and economists not counted). 'On from' = first month every main leg has a real-time score.

| # | Situation | Kind | Legs (board ids) | Priced-in leg | Main claim | Pre-set move (20%) | Indep. investors | On from |
|---|---|---|---|---|---|---|---|---|
| S01 | Credit squeeze | risk | baa + baa_speed + quality; banks + lending | credit_priced (decides) | S&P 500: fall, 6 months | out of small caps and the tech fund (the rest from US stocks if they hold less) into T-bills | 4: Druckenmiller; Bessent; Carver; Galt | 1963-03 |
| S02 | Tightening into a slowdown | risk | fed_gate; housing + indpro | fed_priced_1y (mirror) + fed_priced_2y (mirror) (decides) | S&P 500: fall, 12 months | from US stocks into 7-10 year Treasuries | 2: Druckenmiller; Tropin/Woodridge | 1966-06 |
| S03 | Rate shock | risk | y10_speed + y10_12m; realyield + y10_ngdp | erp (decides) | S&P 500: fall, 6 months | 10% of the portfolio from 20-year-plus Treasuries and 10% from US stocks into T-bills | 5: Karniol-Tambour; Tropin; Karsan; Eisman; Galt | 1963-06 |
| S04 | Fuel shock | risk | oil_12m + oil_6m; oil_real | vix (decides) | consumer discretionary: fall, 6 months | from the consumer discretionary and industrials funds (the rest from US stocks) into the energy fund | 4: Kaminski; Andurand; Dunne*; Druckenmiller; Galt | 1960-06 |
| S05 | Inflation flare-up: bonds stop hedging | risk | core_cpi + cpi_speed + expect | infl_priced (decides) | long Treasuries: fall, 12 months | out of 7-10 year and 20-year-plus Treasuries: 10% into T-bills, 10% into broad commodities | 5: Kaminski; Baltas; Calderini; Karsan; Git | 1961-06 |
| S06 | Recession onset | risk | sahm + claims + payrolls; curve | credit_priced + vix (decides) | S&P 500: fall, 6 months | from small caps and US stocks into 7-10 year Treasuries | 5: Gerstner; Roche; Druckenmiller; Tropin; Galt | 1965-11 |
| S07 | Liquidity drain | risk | m2 | erp (decides) | S&P 500: fall, 12 months | from US stocks (the tech fund first) into T-bills | 4: Dalio; Citrone; Druckenmiller; Rzepczynski | 1991-01 |
| S08 | Froth narrowing | risk | cape; leadership; breadth + breakdowns | skew + vix (decides) | S&P 500: fall, 12 months | out of the tech fund (the rest from US stocks) into T-bills | 4: Druckenmiller; Eisman; Marks; Galt | 1960-11 |
| S09 | Dollar squeeze | risk | dollar_12m + dollar_break; y10_12m | em_fx (mirror) (decides) | S&P 500: fall, 12 months | from emerging-market stocks, non-US developed stocks and broad commodities (in that order) into T-bills | 3: Prince; Druckenmiller; Galt | 1983-12 |
| S10 | Fragile calm | risk | vol (mirror) + vix | skew (decides) | S&P 500: fall, 12 months | from US stocks into T-bills | 3: Singer; McCann; Brennan | 1960-05 |
| S11 | Crowded long | risk | aaii | erp (decides) | S&P 500: fall, 3 months | from US stocks into T-bills | 2: Citrone; Karsan | 1997-08 |
| S12 | Washout (opportunity) | opportunity | drawdown + vol + breakdowns; aaii (mirror) + vix (mirror) | erp (mirror) (decides) | S&P 500: rise, 12 months | from T-bills (then short Treasuries) back into US stocks, up to the baseline stock weight | 4: Gerstner; Druckenmiller; Marks; Nations | 1997-08 |
| S13 | Fed turns to easing in a weak economy (opportunity) | opportunity | fed_priced_1y + fed_priced_2y; sahm + claims | y10_12m (decides) | long Treasuries: rise, 12 months | from T-bills (then US stocks) into 20-year-plus Treasuries | 3: Dunne; Dalio*; Citrone; Druckenmiller | 1971-05 |
| S14 | Tight commodity supply (opportunity) | opportunity | oil_curve; oil_12m + copper_12m (mirror) | energy_rel (mirror) (decides) | oil: rise, 12 months | from US stocks into the energy fund (10%) and broad commodities (10%) | 2: Andurand; Tropin*; Rzepczynski | 1994-12 |
| S15 | Gold tailwind (opportunity) | opportunity | realyield (mirror); dollar_12m (mirror) | infl_priced (decides) | gold: rise, 12 months | from T-bills (then 7-10 year Treasuries) into gold | 2: Calderini*; Bessent; Galt | 1983-12 |
| S16 | Leading industries roll over | risk | cyc_def + homebuilders + banks; staples_disc | erp (decides) | S&P 500: fall, 12 months | from the consumer discretionary, financials and industrials funds into the consumer staples, health care and utilities funds | 2: Druckenmiller; Galt | 1960-05 |

Indep. investors: number of firms whose quoted words state the mechanism, then the speakers by firm (a slash joins
people of one firm; * = that firm's support is in the extractor's claim text only, not counted).

16 situations admitted (cap 16): 12 risks, 4 opportunities. 12 near misses (section 4).

### 1.1 Overlaps to know before striking

Shared indicators in the main legs (the same reading can switch on two situations):

- S01 and S16: banks
- S03 and S09: y10_12m
- S03 and S15: realyield
- S04 and S14: oil_12m
- S06 and S13: claims, sahm
- S08 and S12: breakdowns
- S09 and S15: dollar_12m
- S10 and S12: vix, vol
- S11 and S12: aaii

Shared priced-in readings (the same 'not priced' reading appears in several situations): erp in S03, S07, S11, S16 and,
mirrored, S12; vix in S04, S06, S08 and as a main leg in S10 (mirrored in S12); credit_priced in S01 and S06; skew in
S08 and S10; infl_priced in S05 and S15. Further cross-links (a main leg of one is the priced-in leg of another):
S02/S13 (fed_priced_1y, fed_priced_2y); S03/S13 (y10_12m); S04/S10 (vix); S04/S12 (vix); S06/S10 (vix); S06/S12 (vix); S08/S10 (vix); S08/S12 (vix); S09/S13 (y10_12m).

Close in spirit though not sharing ids: S02 (Fed still tightening + economic releases weakening) and S16 (cyclical
industries lagging in the stock market) both come from Druckenmiller's reading of 'the leading parts of the economy'.
S04 (fuel shock) and S14 (tight commodity supply) both fire on oil rising; S09 (dollar squeeze) is Druckenmiller's
three-part 'oil, dollar, rates' rule without the oil part, which sits in S04.

Ten of the sixteen main claims are 'S&P 500 falls' (at 3, 6 or 12 months). They are not independent tests: in a big
fall several will be on together. The Holm adjustment across situations (plan 3.3) treats them as separate claims.

### 1.2 The user's three examples against the library

- **AI / tech capital spending on borrowed money, with credit tightening**: the mechanism is in the library (Galt,
  Rzepczynski, Karsan, Dunne relaying Marks; against: Eisman, Jensen), but its defining trigger (big tech's capital
  spending and borrowing) has real-time data only from 2009, so it is a near miss (section 4). Its price and credit
  parts are covered by S08 (froth narrowing) and S01 (credit squeeze).
- **Rates at a level that causes a drawdown**: supported as a mechanism (S03, five independent investors), but no
  common level: Eisman calls 4.5% on the 10-year a 'Rubicon', others name 5.25-5.5% or 6-7%. S03 uses the speed of
  the rise and the yield against inflation and against nominal growth (the investors' reference line, yield above
  growth), ranked against its own past, not a fixed level.
- **Fuel costs**: supported (S04). The fuel share of consumer spending is class C (revised data) and cannot be a leg;
  S04 reads oil against a year and half a year ago and oil after inflation. Gasoline is not a board indicator.

### 1.3 Draft rules the protocol (part 2) must settle before any test

1. Mirror scores (100 minus the score) are used in 9 legs (main and priced-in); part 2 must allow them, or the opportunity situations
   cannot be written in the 65/55 convention.
2. A leg whose indicators start at different dates: this draft averages the indicators that have a score that month
   (so S01's bank leg is bank stocks alone until the loan-officer survey is scored in 2000). The alternative is to
   start each situation only when all its indicators are scored, which moves several 'on from' dates to 1990-2000.
3. Two wishes in the plan's illustration cannot be written as 65/55 legs: 'curve steepening after an inversion' (S06
   reads 'curve low against its past') and 'then the first improvement' (S12 ends when stress or fear eases).
4. Several indicators have no data in the store yet (claims, core_cpi, the RTDSM part of y10_ngdp, the stand-in part
   of infl_priced). 'On from' dates use the data in the store as of 2026-11-01; for an indicator with no data in the store at
   all (claims, core_cpi) the registered start plus 10 years is used, marked as an estimate in the json.
5. Galt is a pseudonymous X account (posts 2025-26, one read by Sonnet, cross-check pending, MT228). He is counted as
   an independent investor. Without him these situations fall below two independent investors whose quoted words
   state the mechanism: S15 (1), S16 (1) (count without Galt in brackets).

## 2. Specs

### S01 Credit squeeze (risk)

**Mechanism.** Lenders and bond buyers start charging more and banks lend less, so borrowers who relied on easy credit cut spending and some fail. Credit markets usually turn before stocks do, so a fast rise in spreads with banks lagging is read as trouble ahead for stocks, small companies and junk bonds.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Credit spreads widening: baa (Corporate bond spread (Baa minus 10-year); class A; data from 1953-04; scored from 1963-03); baa_speed (Corporate bond spread, 6-month change; class A; data from 1953-04; scored from 1963-09); quality (Lowest against highest grade (Baa minus Aaa); class A; data from 1953-04; scored from 1963-03).
2. Banks lagging or tightening: banks (Bank stocks against the market, 6 months; class A; data from 1926-07; scored from 1960-05); lending (Banks tightening business-loan standards; class A; data from 1990-04; scored from 2000-05).

**Priced-in leg.** Spreads still small for the risk in the market (credit still priced as safe): credit_priced (Credit's pay per unit of market risk; class A; data from 1953-04; scored from 1963-03). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 6 months of switch-on. Chosen from MT152-C02-3, MT228-C127-2. **Other targets** (descriptive): small caps (fall), high-yield bonds (fall), banks (fall), tech (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio out of small caps and the tech fund (the rest from US stocks if they hold less) into T-bills. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: high-yield bonds against 7-10 year Treasuries down; small caps against the S&P 500 down; banks against the S&P 500 down (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 4 firms (John Galt, Rob Carver, Scott Bessent, Stanley Druckenmiller); 4 firms with the mechanism in their quoted words (Duquesne Family Office; Key Square (later US Treasury); independent trader (ex-Man AHL); pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT152-C02-3 | support | Stanley Druckenmiller (Duquesne Family Office) | 2020-01-06 | "the other thing we've looked at historically is credit tends to lead the economy" | quote |
| MT064-C23-4 | support | Rob Carver (independent trader (ex-Man AHL)) | 2025-03-18 | "the equity markets for a long time thought everything was fine yeah um and it was in the the the bond markets and the debt in the you know the CDs markets" | quote |
| MT228-C127-2 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "The market simply cannot work for very long once it loses the fins. That was one of the final checkboxes for me. The last one would be deterioration in credit spreads outside of the AI complex." | quote |
| MT141-C04-X2 | support | Scott Bessent (Key Square (later US Treasury)) | 2024-11-04 | "89 and 90 were fantastic years to be short financials so it was the end of this financial engineering through" | quote |
| MT046-C03-6 | support | Stanley Druckenmiller (Duquesne Family Office) | 2023-06-07 | "treasuries yielding one or two percent and now they're carrying them at five so so their balance sheets are impaired but if we get in a recession then the real losses comes" | quote |
| MT193-C05-5 | priced | Alan Dunne (Archive Capital; podcast co-host) | 2024-05-28 | "the risk of recession seems to been totally removed from market" | quote |
| MT101-C09-3 | priced | Mark Rzepczynski [alias: alias table, uncertain entry] (former CTA CIO; podcast co-host) | 2024-11-23 | "credit spreads are extreme extremely tight" | quote |

**Dating.** First recorded in the library: 2020-01-06. Recorded before 2011: none. Earlier cases recounted: Carver recounts 2007-08 (credit warned before stocks); Bessent recounts 1989-90 (short financials at the end of the junk-bond and S&L boom).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1963-03; with the priced-in leg from 1963-03 (store as of 2026-11-01).

**Notes.** lending (loan officer survey) starts 1990-04 and is scored from 2000; before that the bank leg is the bank-stock indicator alone.

### S02 Tightening into a slowdown (risk)

**Mechanism.** The Fed keeps raising rates until something breaks, while the parts of the economy that lead (housing, factories) are already turning down. Something then breaks, the Fed reverses, and stocks fall while Treasuries rally.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Fed still tightening: fed_gate (Fed funds above its 2-year low; class A; data from 1954-07; scored from 1966-06).
2. Leading parts of the economy weakening: housing (Housing starts, 6-month change; class B; data from 1960-07; scored from 1971-03); indpro (Industrial production vs a year ago; class B; data from 1927-01; scored from 1959-12).

**Priced-in leg.** Bond market still prices no cuts (1- and 2-year yields at or above Fed funds): fed_priced_1y (Fed path priced, 1 year; class A; data from 1954-07; scored from 1964-06; mirrored); fed_priced_2y (Fed path priced, 2 years; class A; data from 1976-06; scored from 1986-05; mirrored). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg. Licensed versions (never the main leg): rate_path_fut (L: rate path priced in Eurodollar/SOFR futures (LSEG); version only).

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 12 months of switch-on. Chosen from MT152-C03-3, MT208-C03-X2. **Other targets** (descriptive): long Treasuries (rise), small caps (fall), banks (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from US stocks into 7-10 year Treasuries. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: S&P 500 down; 7-10 year Treasuries against T-bills up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 2 firms (Katie Woodridge, Ken Tropin, Stanley Druckenmiller); 2 firms with the mechanism in their quoted words (Duquesne Family Office; Graham Capital).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT152-C03-3 | support | Stanley Druckenmiller (Duquesne Family Office) | 2020-01-06 | "we're going to continue to hike until something either starts to break or financial conditions tighten" | quote |
| MT148-C11-2 | support | Stanley Druckenmiller (Duquesne Family Office) | 2022-06-10 | "I put 350% 10-year equivalent of the fund into um Treasuries betting that Greenspan, who has a tightening directive, will reverse" | quote |
| MT153-C08-3 | support | Stanley Druckenmiller (Duquesne Family Office) | 2018-11-13 | "until the bombs go off in the development markets you would think the tightening will continue" | quote |
| MT066-C03-1 | support | Ken Tropin (Graham Capital) | 2022-10-12 | "I think we want to err on the side of getting it comfortably down to Target it's going to be uh painful from for the economy Powell's conceded that" | claim text only: Credibility camp view: the Fed must over-tighten to re-anchor expectations, implying a recession whose timing and length are the open questions. |
| MT067-C06-2 | support | Katie Woodridge (Graham Capital) | 2025-01-07 | "we're seeing those central banks having to tighten into recessions" | quote |
| MT208-C03-X2 | support | Luke Gromen (FFTT research (not counted)) | 2023-04-08 | "if they tighten before they deliver enough um they'll blow up they'll blow up markets they'll blow up the system" | quote |
| MT148-C11-2 | priced | Stanley Druckenmiller (Duquesne Family Office) | 2022-06-10 | "I put 350% 10-year equivalent of the fund into um Treasuries betting that Greenspan, who has a tightening directive, will reverse" | quote |

**Dating.** First recorded in the library: 2018-11-13. Recorded before 2011: none. Earlier cases recounted: Druckenmiller recounts 2000 (long Treasuries while Greenspan still had a tightening directive).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1966-06; with the priced-in leg from 1966-06 (store as of 2026-11-01).

**Notes.** Overlaps S16 in spirit (Druckenmiller reads 'leading parts' from stock-market industries); here the second leg uses economic releases so the two are not the same rule. Gromen is a research analyst (not counted as an investor). Tropin and Woodridge are both Graham Capital (one firm).

### S03 Rate shock (risk)

**Mechanism.** When long-term yields jump, every future dollar of profit is worth less today, so stock prices must fall even if profits do not. The damage is larger when yields are already high against inflation and growth and when stocks keep rising as if nothing happened.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. 10-year yield rising fast: y10_speed (10-year yield, 3-month change; class A; data from 1953-04; scored from 1963-06); y10_12m (10-year yield, 12-month change; class A; data from 1953-04; scored from 1964-03).
2. Yield high against inflation and growth: realyield (Real 10-year yield; class A; data from 1953-04; scored from 1963-03); y10_ngdp (10-year yield against growth in money terms; class B; data from 1965-11 (RTDSM) / 1991-10 (ALFRED); scored from 2003-01).

**Priced-in leg.** Stocks still offer little extra return over the real yield (the rise is not priced into stocks): erp (Extra return offered by stocks; class A; data from 1953-04; scored from 1963-03). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg. Licensed versions (never the main leg): fwd_erp (L: forward earnings yield against the real yield (LSEG); version only).

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 6 months of switch-on. Chosen from MT147-C04-4, MT031-C04-3. **Other targets** (descriptive): tech (fall), long Treasuries (fall), small caps (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 10% of the portfolio from 20-year-plus Treasuries and 10% from US stocks into T-bills. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: 20-year-plus Treasuries down; S&P 500 down; tech against the S&P 500 down (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 5 firms (Cem Karsan, John Galt, Karen Karniol-Tambour, Ken Tropin, Steve Eisman); 5 firms with the mechanism in their quoted words (Bridgewater; Graham Capital; Kai Volatility; Neuberger Berman; pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT147-C04-4 | support | Karen Karniol-Tambour (Bridgewater) | 2022-06-10 | "if interest rates rose one and a half percent on a 10-year bond and maybe you have a 10-year stream of earnings that's a 15 equity decline" | quote |
| MT031-C04-3 | support | Cem Karsan (Kai Volatility) | 2025-12-23 | "as interest rates go higher, multiple contraction is an issue for equities." | quote |
| MT228-C038-3 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "higher long rates are a major headwind that lowering FF rate won’t help, private credit is a canary in the" | quote |
| MT214-C07-4 | support | Ken Tropin [alias: extra merge (this draft)] (Graham Capital) | 2025-06-17 | "to me, that the canary in the room to watch is, is the bond market." | quote |
| MT217-C02-7 | support | Steve Eisman (Neuberger Berman) | 2026-05-15 | "The 10-year yield is now flirting with 4 and 1/2%, which in the past has been a Rubicon for markets." | quote |
| MT161-C03-1 | support | Jason Trennert (Strategas research (not counted)) | 2026-08-17 | "that's kind of the worst sign when when stocks are going straight up, and they don't care at the same time long-term interest rates are going up, and the stock market seems impervious." | quote |
| MT147-C05-1 | priced | Karen Karniol-Tambour (Bridgewater) | 2022-06-10 | "equities have basically fallen in line with the fact that rates have risen that's it that's all that happens" | quote |
| MT161-C03-1 | priced | Jason Trennert (Strategas research (not counted)) | 2026-08-17 | "that's kind of the worst sign when when stocks are going straight up, and they don't care at the same time long-term interest rates are going up, and the stock market seems impervious." | quote |

**Dating.** First recorded in the library: 2022-06-10. Recorded before 2011: none. Earlier cases recounted: none before 2011 in the quotes.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1963-06; with the priced-in leg from 1963-06 (store as of 2026-11-01).

**Notes.** The user's example 'rates at a level that causes a drawdown': the library gives no common level (Eisman 4.5% 'Rubicon', MT217-C02-7; others name 5.25-5.5% or 6-7%), so the leg uses ranks plus the investor-quoted reference line 'yield above nominal growth' (y10_ngdp, reference 0). y10_ngdp's long real-time history needs the RTDSM fetch; until then the leg reads realyield alone before 1993. Trennert is a research strategist (not counted).

### S04 Fuel shock (risk)

**Mechanism.** A sharp rise in oil acts like a tax on households and firms: they spend less on everything else and prices rise at the same time. Very large oil gains have tended to end both the oil run and the stock rally.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Oil far above a year and half a year ago: oil_12m (Oil vs a year ago; class A; data from 1946-01; scored from 1960-12); oil_6m (Oil, 6-month change; class A; data from 1946-01; scored from 1960-06).
2. Oil expensive after inflation: oil_real (Oil price after inflation; class A; data from 1946-01; scored from 1959-12).

**Priced-in leg.** Stock market still calm (implied volatility low) despite the oil move: vix (Implied stock volatility (VIX); class A; data from 1990-01; scored from 1999-12). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): consumer discretionary to fall beyond its pre-set line within 6 months of switch-on. Chosen from MT083-C18-1. **Other targets** (descriptive): S&P 500 (fall), long Treasuries (fall), energy (rise), oil (fall at 12 months, Galt).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from the consumer discretionary and industrials funds (the rest from US stocks) into the energy fund. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: consumer discretionary against the S&P 500 down; energy against the S&P 500 up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 5 firms (Alan Dunne, John Galt, Katie Kaminski, Pierre Andurand, Stanley Druckenmiller); 4 firms with the mechanism in their quoted words (AlphaSimplex; Andurand Capital; Duquesne Family Office; pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT228-C139-2 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "It has already advanced over 100% y/y which is well above the 90% necessary. It is very late in the game, and the oil bulls are risking a lot for a little imo now." | quote |
| MT228-C122-4 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "$USO is crossing the 90% y/y threshold that has historically led to oil becoming its own worst enemy, along with a major contributing factor to the end of s bull cycle." | quote |
| MT083-C18-1 | support | Katie Kaminski (AlphaSimplex) | 2026-04-06 | "oil shocks cause a weak in consumer, they also cause inflation shocks." | quote |
| MT011-C05-2 | support | Alan Dunne [alias: alias table] (Archive Capital; podcast co-host) | 2026-05-10 | "conflict like that which pushes up oil prices is what economists call an adverse supply shock" | claim text only: An oil-price spike from Middle East conflict is an adverse supply shock (aggregate supply shifts left), producing stagflationary pressure that hurts both bonds and equities. |
| MT125-C11-5 | support | Pierre Andurand (Andurand Capital) | 2022-09-26 | "much higher interest rates and still high energy Pisces and the worries about the war and and all that you know makes people want to spend less" | quote |
| MT151-C12-1 | support | Stanley Druckenmiller [alias: alias table] (Duquesne Family Office) | 2024-11-06 | "the dollar is up interest rates are up and oil is up three death nails for markets if you look at history" | quote |
| MT182-C07-2 | priced | Mark Rzepczynski (former CTA CIO; podcast co-host) | 2026-05-04 | "there's not been the proper discounting of this this large event." | quote |

**Dating.** First recorded in the library: 2022-09-26. Recorded before 2011: none. Earlier cases recounted: none before 2011 in the quotes.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1960-06; with the priced-in leg from 1999-12 (store as of 2026-11-01).

**Notes.** The user's example 'fuel costs': the fuel share of consumer spending (fuel_share) is class C (revised national accounts), so it cannot be a leg; it is shown beside the situation only.

### S05 Inflation flare-up: bonds stop hedging (risk)

**Mechanism.** When inflation speeds up, the fixed payments of long bonds lose value and bonds fall together with stocks instead of protecting them. Long Treasuries are the first loser.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Core inflation speeding up: core_cpi (Core consumer prices vs a year ago; class A; data from 1957-01; scored from 1967-01 (estimate: no data in the store yet)); cpi_speed (Is inflation speeding up; class A; data from 1913-01; scored from 1961-06); expect (Households' expected inflation; class A; data from 1978-01; scored from 1987-12).

**Priced-in leg.** Bond market still prices low inflation (breakeven, or before 2003 the yield minus core inflation): infl_priced (Inflation priced in bonds; class A; data from 1958-01 (stand-in) / 2003-01; scored from 2012-12). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): long Treasuries to fall beyond its pre-set line within 12 months of switch-on. Chosen from MT024-C06-1, MT021-C06-1. **Other targets** (descriptive): S&P 500 (fall), tech (fall), energy (rise), gold (rise).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio out of 7-10 year and 20-year-plus Treasuries: 10% into T-bills, 10% into broad commodities. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: 20-year-plus Treasuries down; stocks and long Treasuries moving together (correlation since switch-on) up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 5 firms (Cem Karsan, Katie Kaminski, Nick Baltas, Pablo Calderini, Yoav Git); 5 firms with the mechanism in their quoted words (AlphaSimplex; Goldman Sachs systematic strategies; Graham Capital; Kai Volatility; systematic manager (Safi)).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT021-C06-1 | support | Katie Kaminski [alias: alias table] (AlphaSimplex) | 2024-08-24 | "stock Bond correlation goes positive when bonds experience inflation" | quote |
| MT113-C04-X1 | support | Pablo Calderini (Graham Capital) | 2025-01-07 | "High inflation usually drives correlation up" | quote |
| MT024-C06-1 | support | Yoav Git (systematic manager (Safi)) | 2026-01-24 | "once you start looking at rising inflation, bonds start to underperform. They don't they no longer give you CPI plus, they start giving you CPI minus" | quote |
| MT150-C04-3 | support | Cem Karsan [alias: alias table] (Kai Volatility) | 2025-05-12 | "it wasn't a time when the 10-year bond kind of came down and helped with poor equity performance because inflation was sticky" | quote |
| MT216-C10-1 | support | Nick Baltas (Goldman Sachs systematic strategies) | 2025-02-14 | "positive correlation is more when they both go down primarily driven by inflation shocks" | quote |
| MT086-C08-3 | support | Katie Kaminski [alias: alias table] (AlphaSimplex) | 2024-10-23 | "a core driver can be um inflation and we've seen that so if you think about bonds from the perspective of of they are basically fixed on long-term cash flows" | quote |
| MT211-C13-3 | priced | Mark Rzepczynski [alias: alias table, uncertain entry] (former CTA CIO; podcast co-host) | 2025-12-17 | "if you look at expectations in fiveyear 5year forward prices it looks like they're fairly well anchored at around 2 and a.5%" | quote |
| MT068-C08-1 | priced | Greg Jensen (Bridgewater) | 2025-11-26 | "we think the fed is very comfortable above two and a half and probably we're in the three range as a base right now" | claim text only: Base case: US inflation about 3% for the next couple of years with Fed tolerant above 2.5%, versus breakeven near 2.25-2.5%. |

**Dating.** First recorded in the library: 2024-08-24. Recorded before 2011: none. Earlier cases recounted: Several speakers refer to 1968-82 and 2022 as the cases; none recorded before 2011.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1961-06; with the priced-in leg from 2012-12 (store as of 2026-11-01).

**Notes.** core_cpi has no data in the store yet (new fetch); the leg reads cpi_speed and expect until it arrives. infl_priced's stand-in (from 1958) is ranked in its own segment; the store currently holds the breakeven segment only (from 2003).

### S06 Recession onset (risk)

**Mechanism.** Once unemployment starts rising off its low, a recession is usually already under way, and job losses cut spending further. A yield curve that was flat or inverted shows policy was tight going in; profits and stocks fall.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Job market turning: sahm (Unemployment rise off its low (Sahm rule); class B; data from 1960-03; scored from 1971-05); claims (First-time jobless claims vs a year ago; class A; data from 1967-01; scored from 1977-01 (estimate: no data in the store yet)); payrolls (Payroll jobs, 6-month change; class B; data from 1955-05; scored from 1965-11).
2. Curve flat or inverted: curve (Yield curve (10-year minus 3-month); class A; data from 1953-04; scored from 1963-03).

**Priced-in leg.** Markets still price almost no recession (credit spreads small for the risk, implied volatility low): credit_priced (Credit's pay per unit of market risk; class A; data from 1953-04; scored from 1963-03); vix (Implied stock volatility (VIX); class A; data from 1990-01; scored from 1999-12). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 6 months of switch-on. Chosen from MT048-C06-3. **Other targets** (descriptive): small caps (fall), high-yield bonds (fall), long Treasuries (rise).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from small caps and US stocks into 7-10 year Treasuries. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: S&P 500 down; small caps against the S&P 500 down; 7-10 year Treasuries against T-bills up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 5 firms (Brad Gerstner, Cullen Roche, John Galt, Ken Tropin, Stanley Druckenmiller); 5 firms with the mechanism in their quoted words (Altimeter; Discipline Funds; Duquesne Family Office; Graham Capital; pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT048-C06-3 | support | Brad Gerstner (Altimeter) | 2024-08-09 | "a recession is almost always underway if the three-month average unemployment rate Rises by half a percentage point from its low of the past year" | quote |
| MT149-C02-7 | support | Stanley Druckenmiller (Duquesne Family Office) | 2023-05-10 | "I look also at the inverted yield curve the timing has always said sort of third to probably fourth quarter of this year to first quarter of 24" | quote |
| MT098-C18-2 | support | Cullen Roche (Discipline Funds) | 2022-10-22 | "the 10 year yield lower than the two year today, the marketplace is basically saying we are not as worried about inflation as the Federal Reserve is" | quote |
| MT089-C08-1 | support | Ken Tropin (Graham Capital) | 2025-02-14 | "I think the yield curve should steepen more it's it's already steepened some it was as you know it was inverted as much as two1 were 100 basis points inverted now it's about 60" | quote |
| MT228-C073-2 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "housing prices are about to go negative, a pretty rare event over the last 45 or so years as you can see, and one that has been accompanied by recession each time." | quote |
| MT193-C05-5 | priced | Alan Dunne (Archive Capital; podcast co-host) | 2024-05-28 | "the risk of recession seems to been totally removed from market" | quote |
| MT147-C05-2 | priced | Karen Karniol-Tambour (Bridgewater) | 2022-06-10 | "the market is not expecting a very significant slowdown or a very significant change in the path of earnings for companies" | quote |
| MT152-C05-1 | caveat | Stanley Druckenmiller (Duquesne Family Office) | 2020-01-06 | "most recessions were preceded by a very low unemployment rate" | quote |

**Dating.** First recorded in the library: 2020-01-06. Recorded before 2011: none. Earlier cases recounted: none before 2011 in the quotes (Galt cites 45 years of house-price history).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1965-11; with the priced-in leg from 1965-11 (store as of 2026-11-01).

**Notes.** Galt's house-price signal has no board indicator (home prices are not on the board). claims has no data in the store yet (new fetch). The plan's 'curve steepening after an inversion' cannot be written in the 65/55 convention; the leg reads 'curve low against its past'.

### S07 Liquidity drain (risk)

**Mechanism.** When money growth slows sharply or the central bank shrinks its balance sheet, there is less money chasing assets and more bonds to absorb. Asset prices that rose on easy money fall back.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Money growth falling: m2 (Money supply growth; class B; data from 1980-01; scored from 1991-01).

**Priced-in leg.** Stocks still offer little extra return over the real yield (proposed; no quote names it): erp (Extra return offered by stocks; class A; data from 1953-04; scored from 1963-03). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 12 months of switch-on. Chosen from MT153-C12-2, MT139-C03-2. **Other targets** (descriptive): tech (fall), small caps (fall), emerging-market stocks (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from US stocks (the tech fund first) into T-bills. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: S&P 500 down; tech against the S&P 500 down (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 4 firms (Mark Rzepczynski, Ray Dalio, Rob Citrone, Stanley Druckenmiller); 4 firms with the mechanism in their quoted words (Bridgewater; Discovery Capital; Duquesne Family Office; former CTA CIO; podcast co-host).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT153-C12-2 | support | Stanley Druckenmiller (Duquesne Family Office) | 2018-11-13 | "everything for me has never been about earnings it's never been about politics it's always about liquidity" | quote |
| MT152-C04-3 | support | Stanley Druckenmiller (Duquesne Family Office) | 2020-01-06 | "m-2 growth has gone from about seven and a half percent to four percent over the last couple years it doesn't take a genius to figure out why liquidity is tightening" | quote |
| MT139-C03-2 | support | Rob Citrone (Discovery Capital) | 2022-07-11 | "as we take three trillion out it has to have a significant impact on asset prices in my view" | quote |
| MT008-C11-2 | support | Mark Rzepczynski [alias: alias table, uncertain entry] (former CTA CIO; podcast co-host) | 2026-02-23 | "he's going to reduce the amount of uh of of treasuries on the Fed balance sheet that's reducing overall liquidity that's going to cause a major deleveraging" | quote |
| MT058-C14-2 | support | Ray Dalio (Bridgewater) | 2023-11-02 | "rather than a buyer of the bonds they've turned into essentially a seller of those bonds" | quote |
| MT149-C03-2 | caveat | Stanley Druckenmiller (Duquesne Family Office) | 2023-05-10 | "the most rapid shrinkage in the money supply we've ever had but it's not that simple because the money supply grew in the high 30s around 40 percent" | quote |

**Dating.** First recorded in the library: 2018-11-13. Recorded before 2011: none. Earlier cases recounted: none before 2011 in the quotes.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1991-01; with the priced-in leg from 1991-01 (store as of 2026-11-01).

**Notes.** Fed net liquidity (netliq) starts 2002 and cannot be a leg; M2 as first published is class B from 1980 (scored from 1991). Druckenmiller himself doubts M2 in 2023 ('it's not that simple').

### S08 Froth narrowing (risk)

**Mechanism.** Late in a boom prices run far ahead of earnings and the gains come from fewer and fewer stocks while most industries stop rising. Bear markets have started from narrow leadership; when the leaders crack, the index follows.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Valuation extreme: cape (Price against 10 years of earnings (CAPE); class A; data from 1881-01; scored from 1959-12).
2. Leadership narrow: leadership (Narrow leadership; class A; data from 1926-07; scored from 1960-11).
3. Breadth turning down: breadth (Industries in an uptrend; class A; data from 1926-07; scored from 1960-09); breakdowns (Industries in a bear market; class A; data from 1926-07; scored from 1960-11).

**Priced-in leg.** Crash protection cheap and implied volatility low (markets carefree): skew (Price of crash protection (SKEW); class A; data from 1990-01; scored from 1999-12); vix (Implied stock volatility (VIX); class A; data from 1990-01; scored from 1999-12). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 12 months of switch-on. Chosen from MT151-C03-4, MT228-C127-1. **Other targets** (descriptive): tech (fall), small caps (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio out of the tech fund (the rest from US stocks) into T-bills. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: tech against the S&P 500 down; S&P 500 down (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 4 firms (Howard Marks, John Galt, Stanley Druckenmiller, Steve Eisman); 4 firms with the mechanism in their quoted words (Duquesne Family Office; Neuberger Berman; Oaktree; pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT151-C03-4 | support | Stanley Druckenmiller [alias: alias table] (Duquesne Family Office) | 2024-11-06 | "we've never had a bare Market start without the leadership narrowing" | quote |
| MT046-C06-X1 | support | Stanley Druckenmiller (Duquesne Family Office) | 2023-06-07 | "our Market's up I think you said 12 but it's like seven socks and everything else is not even up" | quote |
| MT228-C127-1 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "Breadth is terrible, historically bad, if you looked at new highs vs new lows yesterday in the NYSE or the Nasdaq you see that we havent seen anything like that since late December of 1999." | quote |
| MT228-C108-3 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "Exhibit 13: Adjusted CAPE (cyclically adjusted PE) Ratio At A Record 42x" | quote |
| MT217-C02-2 | support | Steve Eisman (Neuberger Berman) | 2026-05-15 | "The semiconductor sector is now over 18% of the S&P. It was 14% at the start of 2026." | quote |
| MT078-C03-3 | support | Howard Marks (Oaktree) | 2024-06-12 | "when the market is crazy high or crazy low I think we can uh make a profitable uh forecast" | quote |
| MT078-C09-5 | priced | Howard Marks (Oaktree) | 2024-06-12 | "the markets were acting in a Carefree nonrisk conscious manner which to me is the most dangerous thing" | quote |
| MT092-C02-8 | priced | Ken Tropin (Graham Capital) | 2025-08-11 | "if you look at the VIX, it's telling us, right, that risk is perceived of to be low, which I I'm not sure I agree with" | quote |
| MT161-C08-1 | caveat | Chris Verrone (Strategas research (not counted)) | 2026-08-17 | "So, I I think you kind of have to give these the benefit of the doubt on until they you know, attempt to rally, don't make new highs, and fail. And we haven't seen that yet." | quote |

**Dating.** First recorded in the library: 2023-06-07. Recorded before 2011: none. Earlier cases recounted: Galt and Sohn use 1999-2000 as the template; Druckenmiller recounts losing on early dot-com shorts in March 1999 (MT046-C05-5, not quoted here).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1960-11; with the priced-in leg from 1999-12 (store as of 2026-11-01).

**Notes.** cap_vs_equal (largest against typical stock) starts 2003 and is shown beside only. Verrone (research strategist, not counted) warns a leadership group is not finished until a rally fails.

### S09 Dollar squeeze (risk)

**Mechanism.** A rising dollar together with rising long-term yields tightens money for everyone who borrows in dollars and cuts the value of US firms' foreign sales. Earnings fall about a year later; commodities, emerging markets and stocks are hit.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Dollar rising: dollar_12m (Dollar vs a year ago; class A; data from 1973-01; scored from 1983-12); dollar_break (Dollar breaking out; class A; data from 1973-01; scored from 1983-12).
2. Long yields rising: y10_12m (10-year yield, 12-month change; class A; data from 1953-04; scored from 1964-03).

**Priced-in leg.** Emerging-market currencies still firm (proposed; no quote names it): em_fx (Emerging-market currencies vs a year ago; class A; data from 1971-01; scored from 1981-12; mirrored). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 12 months of switch-on. Chosen from MT151-C12-1, MT151-C12-2. **Other targets** (descriptive): emerging-market stocks (fall), non-US developed stocks (fall), gold (fall), oil (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from emerging-market stocks, non-US developed stocks and broad commodities (in that order) into T-bills. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: emerging-market stocks against the S&P 500 down; the dollar up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 3 firms (Bob Prince, John Galt, Stanley Druckenmiller); 3 firms with the mechanism in their quoted words (Bridgewater; Duquesne Family Office; pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT151-C12-1 | support | Stanley Druckenmiller [alias: alias table] (Duquesne Family Office) | 2024-11-06 | "the dollar is up interest rates are up and oil is up three death nails for markets if you look at history" | quote |
| MT151-C12-2 | support | Stanley Druckenmiller [alias: alias table] (Duquesne Family Office) | 2024-11-06 | "it's 50% I think currency 25% oil and 25% interest rates and it looks one year forward and it predicts earnings" | quote |
| MT228-C090-4 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "Long rates up yet again along with the $DXY." | quote |
| MT228-C047-1 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "We are dangerously close to the $TLT breaking below its multi-year low from Oct 2023. On the $DXY line in the sand is 100.65. As any technician can see, a breakout in the USD (supported by higher rates) could run" | quote |
| MT228-C140-5 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "Rare earths aint rare. That’s why these stocks all suck. Wait until the $DXY hits 108-110 and then consider gold, silver, PgMs, copper, and uranium." | quote |
| MT049-C06-2 | support | Bob Prince (Bridgewater) | 2025-03-20 | "when the dollar was super strong like they were doing layoffs and they were getting hurt because the Japanese could undercut them because of the dollar" | quote |
| MT208-C19-1 | support | Luke Gromen (FFTT research (not counted)) | 2023-04-08 | "if a dollar goes up this whole thing is going to implode" | quote |

**Dating.** First recorded in the library: 2023-04-08. Recorded before 2011: none. Earlier cases recounted: Druckenmiller recounts 2000 (oil, dollar and rates all up; Ed Hyman's model).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1983-12; with the priced-in leg from 1983-12 (store as of 2026-11-01).

**Notes.** Druckenmiller's rule has three parts (dollar, oil, rates); the oil part is S04's leg, so this situation keeps dollar and rates and the overlap is flagged. Gromen is a research analyst (not counted).

### S10 Fragile calm (risk)

**Mechanism.** Long calm makes investors borrow more and hold bigger positions because measured risk looks small, and protection becomes cheap. The calm stores up risk, so the next shock produces a larger fall.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Markets unusually calm: vol (Stock market swings; class A; data from 1926-07; scored from 1960-05; mirrored); vix (Implied stock volatility (VIX); class A; data from 1990-01; scored from 1999-12).

**Priced-in leg.** Crash protection cheap (SKEW low): skew (Price of crash protection (SKEW); class A; data from 1990-01; scored from 1999-12). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 12 months of switch-on. Chosen from MT122-C07-2, MT067-C05-3. **Other targets** (descriptive): small caps (fall), high-yield bonds (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from US stocks into T-bills. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: S&P 500 down (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 3 firms (Chris McCann, Paul Singer, Rich Brennan); 3 firms with the mechanism in their quoted words (Elliott; Graham Capital; trend-following trader).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT063-C12-2 | support | Rich Brennan (trend-following trader) | 2024-12-07 | "these stable periods encourage risk-taking behaviors as investors extrapolate calm into the future" | quote |
| MT067-C05-3 | support | Chris McCann (Graham Capital) | 2025-01-07 | "tail risks tend to be higher because people have higher position sizes to offset the fact that volatility is low" | quote |
| MT122-C07-2 | support | Paul Singer (Elliott) | 2025-02-26 | "the long period of time um since the last major Market event has led people into thinking that they'll always be bailed out that there'll never be another uh bare Market" | quote |
| MT002-C07-1 | support | unidentified panelist (unidentified volatility specialist (not counted)) | 2024-12-27 | "the more of all compression you have I think 2017 that was the lowest realized and implied volatility in history in 120 years history by 30% uh because of the amount of B selling" | quote |
| MT063-C12-3 | priced | Rich Brennan (trend-following trader) | 2024-12-07 | "stability reduces a perceived need for protection driving down the cost of insurance like instruments such as options" | quote |
| MT092-C04-2 | caveat | Ken Tropin (Graham Capital) | 2025-08-11 | "there becomes an inflection point where the market gets spooked and it's very very hard to predict when that happens" | quote |

**Dating.** First recorded in the library: 2024-12-07. Recorded before 2011: none. Earlier cases recounted: the volatility panelist recounts 2017 (record-low volatility before the 2018 break).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1960-05; with the priced-in leg from 1999-12 (store as of 2026-11-01).

**Notes.** Every supporter says the timing cannot be known (Tropin: 'very very hard to predict when'); expect many long false alarms. Graham's McCann and Tropin count as one firm.

### S11 Crowded long (risk)

**Mechanism.** When almost everyone is already fully invested and bullish, there are few buyers left and many potential sellers. Odds of a fall rise; when the crowd is short the odds favour a rise.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Investors very bullish: aaii (Individual investors' mood; class A; data from 1987-07; scored from 1997-08).

**Priced-in leg.** Stocks still offer little extra return over the real yield (proposed; Karsan's 'record valuations' is claim text): erp (Extra return offered by stocks; class A; data from 1953-04; scored from 1963-03). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 3 months of switch-on. Chosen from MT016-C02-3. **Other targets** (descriptive): small caps (fall), tech (fall).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from US stocks into T-bills. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: S&P 500 down (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 2 firms (Cem Karsan, Rob Citrone); 2 firms with the mechanism in their quoted words (Discovery Capital; Kai Volatility).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT016-C02-3 | support | Cem Karsan (Kai Volatility) | 2026-07-04 | "if the world is long, the odds are are much higher, right, that it will go down. And if the world is short, the odds are much higher that it will go up." | quote |
| MT031-C02-2 | support | Cem Karsan (Kai Volatility) | 2025-12-23 | "cash positioning is uh for for uh your average investor is at the lowest ever. Um below 3%. And margin uh for investing is also at record highs." | quote |
| MT138-C01-4 | support | Rob Citrone (Discovery Capital) | 2025-05-20 | "global investors are so long corporate America in every kind of asset you can think of" | quote |
| MT031-C02-1 | caveat | Cem Karsan (Kai Volatility) | 2025-12-23 | "what tends to not be as quick moving is actual positioning, cash positioning. It tends to move a little slower." | quote |
| MT069-C04-1 | disagree | Stanley Druckenmiller [alias: alias table] (Duquesne Family Office) | 2026-02-27 | "Soros used to say the crowd's right 80% of the time." | quote |

**Dating.** First recorded in the library: 2025-05-20. Recorded before 2011: none. Earlier cases recounted: none before 2011 in the quotes.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1997-08; with the priced-in leg from 1997-08 (store as of 2026-11-01).

**Notes.** The only positioning indicator scored by 1990 is the AAII survey; Karsan says surveys move fast and real cash and margin positions matter more (MT031-C02-1), and margin debt (1997) and futures positions (1995; 1986 after the new fetch) start later. Druckenmiller disagrees: 'the crowd's right 80% of the time'.

### S12 Washout (opportunity) (opportunity)

**Mechanism.** After a deep fall, frightened investors sell at the worst moment and stop buying. Buying when fear is highest has paid over the following year.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Deep stress: drawdown (S&P 500 below its 12-month high; class A; data from 1926-07; scored from 1960-11); vol (Stock market swings; class A; data from 1926-07; scored from 1960-05); breakdowns (Industries in a bear market; class A; data from 1926-07; scored from 1960-11).
2. Fear high: aaii (Individual investors' mood; class A; data from 1987-07; scored from 1997-08; mirrored); vix (Implied stock volatility (VIX); class A; data from 1990-01; scored from 1999-12; mirrored).

**Priced-in leg.** Stocks offer a large extra return over the real yield (the recovery is not priced): erp (Extra return offered by stocks; class A; data from 1953-04; scored from 1963-03; mirrored). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to rise beyond its pre-set line within 12 months of switch-on. Chosen from MT152-C13-2, MT094-C06-2. **Other targets** (descriptive): small caps (rise), high-yield bonds (rise).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from T-bills (then short Treasuries) back into US stocks, up to the baseline stock weight. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: S&P 500 up; small caps against the S&P 500 up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 4 firms (Brad Gerstner, Howard Marks, Scott Nations, Stanley Druckenmiller); 4 firms with the mechanism in their quoted words (Altimeter; Duquesne Family Office; Oaktree; options trader (NationsShares)).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT152-C13-2 | support | Stanley Druckenmiller (Duquesne Family Office) | 2020-01-06 | "I've never made a buy at a low that I didn't just feel terrible and scared to death making it" | quote |
| MT094-C06-2 | support | Brad Gerstner (Altimeter) | 2025-04-04 | "the best opportunities to buy something are when people are a little fearful" | quote |
| MT077-C05-1 | support | Scott Nations (options trader (NationsShares)) | 2023-04-15 | "the biggest net mutual fund, equity mutual fund outflows in decades happened in February and March of 2009, which was the absolute bottom of the market." | quote |
| MT078-C08-2 | support | Howard Marks (Oaktree) | 2024-06-12 | "we were very steady buyers in the 15 weeks following the bankruptcy of Leman Brothers 650 million a week on average for 15 weeks that's $10 billion" | quote |
| MT077-C05-1 | priced | Scott Nations (options trader (NationsShares)) | 2023-04-15 | "the biggest net mutual fund, equity mutual fund outflows in decades happened in February and March of 2009, which was the absolute bottom of the market." | quote |

**Dating.** First recorded in the library: 2020-01-06. Recorded before 2011: none. Earlier cases recounted: Nations recounts March 2009 (record fund outflows at the bottom); Marks recounts buying after Lehman in 2008.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1997-08; with the priced-in leg from 1997-08 (store as of 2026-11-01).

**Notes.** 'Then the first improvement' (plan draft) cannot be written in the 65/55 convention; the off-switch ends the episode when stress or fear eases.

### S13 Fed turns to easing in a weak economy (opportunity) (opportunity)

**Mechanism.** When the economy weakens and the market starts pricing rate cuts, short and long yields fall as the Fed eases. Treasuries rise while risky assets are under pressure.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Cuts priced: fed_priced_1y (Fed path priced, 1 year; class A; data from 1954-07; scored from 1964-06); fed_priced_2y (Fed path priced, 2 years; class A; data from 1976-06; scored from 1986-05).
2. Job market turning: sahm (Unemployment rise off its low (Sahm rule); class B; data from 1960-03; scored from 1971-05); claims (First-time jobless claims vs a year ago; class A; data from 1967-01; scored from 1977-01 (estimate: no data in the store yet)).

**Priced-in leg.** Long yields still above a year ago (the bond rally has not happened yet; proposed, no quote): y10_12m (10-year yield, 12-month change; class A; data from 1953-04; scored from 1964-03). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): long Treasuries to rise beyond its pre-set line within 12 months of switch-on. Chosen from MT152-C07-6, MT008-C06-2. **Other targets** (descriptive): S&P 500 (rise later; Citrone, Dalio) / fall (Gerstner 2001), gold (rise).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from T-bills (then US stocks) into 20-year-plus Treasuries. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: 20-year-plus Treasuries up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 4 firms (Alan Dunne, Ray Dalio, Rob Citrone, Stanley Druckenmiller); 3 firms with the mechanism in their quoted words (Archive Capital; podcast co-host; Discovery Capital; Duquesne Family Office).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT152-C07-6 | support | Stanley Druckenmiller (Duquesne Family Office) | 2020-01-06 | "I always made it in Treasuries because" | claim text only: In bear markets he made his money in Treasuries (e.g. the 2-year, 6.04% to 1.5-2% in 2000-01), because yields fall dramatically when the Fed eases. |
| MT148-C11-2 | support | Stanley Druckenmiller (Duquesne Family Office) | 2022-06-10 | "I put 350% 10-year equivalent of the fund into um Treasuries betting that Greenspan, who has a tightening directive, will reverse" | quote |
| MT008-C06-2 | support | Alan Dunne (Archive Capital; podcast co-host) | 2026-02-23 | "the Fed cuts rate aggressively and bonds rally while equities go down and bonds do diversify" | quote |
| MT139-C02-1 | support | Rob Citrone (Discovery Capital) | 2022-07-11 | "the fed came in and just eased liquidity massively it was an interesting time to buy obviously and we could see that and feel that that's why things recovered very quickly" | quote |
| MT058-C04-1 | support | Ray Dalio (Bridgewater) | 2023-11-02 | "August 1982 um was the exact bottom in the stock market the Dow was at 777" | claim text only: Dalio correctly called the 1982 EM debt default but wrongly predicted a depression; policy easing made Aug 1982 the exact equity bottom, so being right on events does not mean being right on market direction. |
| MT048-C08-2 | disagree | Brad Gerstner (Altimeter) | 2024-08-09 | "they were late the game by the time they started cutting rates in the beginning of 2001 it was clear they were behind that the economy was cascading into a recession and the NASDAQ was down over 20%" | quote |

**Dating.** First recorded in the library: 2020-01-06. Recorded before 2011: none. Earlier cases recounted: Druckenmiller recounts 2000-01 (2-year yield 6.04% to 1.5-2%); Citrone recounts 1987; Dalio recounts August 1982.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1971-05; with the priced-in leg from 1971-05 (store as of 2026-11-01).

**Notes.** Shares the job-market leg (sahm, claims) with S06. Gerstner's 2001 case disagrees for stocks, not for bonds.

### S14 Tight commodity supply (opportunity) (opportunity)

**Mechanism.** When inventories run low the nearest futures contract trades above later ones, and buyers who must have the physical commodity pay almost any price. Prices keep rising until demand is destroyed or new supply arrives, which takes years after under-investment.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Near contract above the next (tight now): oil_curve (Nearest oil contract against the next; class A; data from 1983-04; scored from 1994-12).
2. Commodity prices rising: oil_12m (Oil vs a year ago; class A; data from 1946-01; scored from 1960-12); copper_12m (Copper vs a year ago; class A; data from 1960-01; scored from 1971-01; mirrored).

**Priced-in leg.** Energy stocks have not yet run with the commodity: energy_rel (Energy stocks against the market, 6 months; class A; data from 1926-07; scored from 1960-05; mirrored). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): oil to rise beyond its pre-set line within 12 months of switch-on. Chosen from MT123-C02-5, MT187-C03-2. **Other targets** (descriptive): energy (rise), broad commodities (rise).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from US stocks into the energy fund (10%) and broad commodities (10%). (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: oil up; energy against the S&P 500 up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 3 firms (Ken Tropin, Mark Rzepczynski, Pierre Andurand); 2 firms with the mechanism in their quoted words (Andurand Capital; former CTA CIO; podcast co-host).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT124-C02-2 | support | Pierre Andurand (Andurand Capital) | 2022-03-18 | "backwardation means the front end the first contracts are much higher than the back contracts and and it means that the market is very tight physically" | quote |
| MT123-C02-5 | support | Pierre Andurand (Andurand Capital) | 2024-05-16 | "at first you eat into current inventories until you run out of inventories and then the price can go anywhere" | quote |
| MT187-C03-2 | support | Mark Rzepczynski (former CTA CIO; podcast co-host) | 2026-08-23 | "When inventory goes very low, uh then there's a a decrease in what we call the buffer stock." | quote |
| MT066-C05-4 | support | Ken Tropin (Graham Capital) | 2022-10-12 | "one of the reasons I'm concerned about inflation being around for uh you know a longer period Than People expect is our energy policies are green" | claim text only: Underinvestment in conventional energy during the green transition plus OPEC supply cuts keeps energy (crude in the 90s) and headline inflation high, especially in Europe. |
| MT228-C019-1 | priced | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "Continues to get increasingly backwardated. Keep your on the entire curve, not just front month, that isnt the story as far as how the equities will trade." | quote |
| MT228-C018-3 | disagree | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "It signals temporary market tightness but frequently marks price peaks, as it incentivizes increased supply or demand adjustments, leading to corrections." | quote |

**Dating.** First recorded in the library: 2022-03-18. Recorded before 2011: none. Earlier cases recounted: none before 2011 in the quotes (Andurand's 2014 interview, MT115, is identified only as probable).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1994-12; with the priced-in leg from 1994-12 (store as of 2026-11-01).

**Notes.** Galt reads the same signal the other way: severe backwardation 'frequently marks price peaks' (MT228-C018-3). Shares oil_12m with S04 (fuel shock): when oil is tight both can be on, with opposite moves for energy (S04 buys energy too) but opposite views on consumers.

### S15 Gold tailwind (opportunity) (opportunity)

**Mechanism.** Gold pays no interest, so it gains when real yields fall and the dollar weakens, and suffers when both rise. Low or falling real yields with a weak dollar favour gold.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Real yield low: realyield (Real 10-year yield; class A; data from 1953-04; scored from 1963-03; mirrored).
2. Dollar weak: dollar_12m (Dollar vs a year ago; class A; data from 1973-01; scored from 1983-12; mirrored).

**Priced-in leg.** Bond market prices little inflation (breakevens low): infl_priced (Inflation priced in bonds; class A; data from 1958-01 (stand-in) / 2003-01; scored from 2012-12). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): gold to rise beyond its pre-set line within 12 months of switch-on. Chosen from MT228-C080-1, MT203-C08-2. **Other targets** (descriptive): the dollar (fall), emerging-market stocks (rise).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from T-bills (then 7-10 year Treasuries) into gold. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: gold up (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 3 firms (John Galt, Pablo Calderini, Scott Bessent); 2 firms with the mechanism in their quoted words (Key Square (later US Treasury); pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT203-C08-2 | support | Scott Bessent (Key Square (later US Treasury)) | 2024-11-12 | "real rates started going up in the US nominal rates started going up which is normally e even in an uptrend for gold is a signal that you're going to get a 5 10 could be 15% pullback" | quote |
| MT228-C080-1 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "2026 is the complete opposite, you have USD strength and long rates breaking out to new highs around the world. Why on God’s green earth should that be bullish for metals or gold in particular?" | quote |
| MT113-C07-4 | support | Pablo Calderini (Graham Capital) | 2025-01-07 | "we like gold I mean that's the one that we have the most conviction" | claim text only: Long gold, highest conviction: real rates are elevated and will come down, breakevens are too low, and the US debt ceiling negotiation is usually gold-bullish. |
| MT113-C07-4 | priced | Pablo Calderini (Graham Capital) | 2025-01-07 | "we like gold I mean that's the one that we have the most conviction" | claim text only: Long gold, highest conviction: real rates are elevated and will come down, breakevens are too low, and the US debt ceiling negotiation is usually gold-bullish. |
| MT095-C03-1 | caveat | Mark Rzepczynski (former CTA CIO; podcast co-host) | 2025-10-18 | "you expect if real rates are higher gold price should should go down. Okay that works sometimes but not always." | quote |

**Dating.** First recorded in the library: 2024-11-12. Recorded before 2011: none. Earlier cases recounted: none before 2011 in the quotes.

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1983-12; with the priced-in leg from 2012-12 (store as of 2026-11-01).

**Notes.** Bessent states the usual rule (rising real rates normally bring a gold pullback) while describing a year when gold rose anyway on central-bank buying, which no board indicator measures. The priced-in leg uses infl_priced, whose stand-in segment (from 1958) is not yet in the store, so today it scores only from 2012. Gold could not be owned in the US before 1975, so the history starts in 1975.

### S16 Leading industries roll over (risk)

**Mechanism.** Cyclical industries (home builders, banks, transports, retailers) sense the economy first; when several of them weaken together while defensive stocks lead, the stock market is saying the economy is turning. The signal leads by six months to a year.

**Legs** (ON when every leg averages 65 or more; OFF when any leg falls below 55):

1. Cyclicals lagging: cyc_def (Cyclical against defensive stocks; class A; data from 1926-07; scored from 1960-05); homebuilders (Home builders against the market, below their 2-year peak; class A; data from 1926-07; scored from 1961-11); banks (Bank stocks against the market, 6 months; class A; data from 1926-07; scored from 1960-05).
2. Defensives leading: staples_disc (Staples against discretionary stocks; class A; data from 1926-07; scored from 1960-05).

**Priced-in leg.** Stocks still offer little extra return over the real yield (no slowdown priced): erp (Extra return offered by stocks; class A; data from 1953-04; scored from 1963-03). Starts by 1990: yes, so the label is decided by the version WITH the priced-in leg.

**Main claim** (decides the label): S&P 500 to fall beyond its pre-set line within 12 months of switch-on. Chosen from MT148-C04-3, MT152-C02-1. **Other targets** (descriptive): banks (fall), consumer discretionary (fall), small caps (fall), long Treasuries (rise).

**Off-switch.** OFF when any leg's average real-time score falls below 55; the episode ends that month-end. Switches ON again only when every leg is 65 or more.

**Pre-set move.** Move 20% of the portfolio from the consumer discretionary, financials and industrials funds into the consumer staples, health care and utilities funds. (20% of the portfolio; all moves together at most 60% (plan 3.5).)

**Behaving as expected (3.8)**: consumer discretionary against the S&P 500 down; banks against the S&P 500 down (relative to the market and the target's own swings since switch-on).

**Who states it.** Investors from 2 firms (John Galt, Stanley Druckenmiller); 2 firms with the mechanism in their quoted words (Duquesne Family Office; pseudonymous trader, X account @AtlasShrug1).

| Claim id | Use | Speaker (firm) | Recorded | Verbatim quote | Mechanism in |
|---|---|---|---|---|---|
| MT152-C02-1 | support | Stanley Druckenmiller (Duquesne Family Office) | 2020-01-06 | "these cyclical elements of the economy particularly the front end sickles have show a completely different picture than the defensive parts" | quote |
| MT148-C03-2 | support | Stanley Druckenmiller (Duquesne Family Office) | 2022-06-10 | "if the leading industries are turning up or turning down, that's a signal. And that's worked beautifully historically." | quote |
| MT148-C04-X1 | support | Stanley Druckenmiller (Duquesne Family Office) | 2022-06-10 | "if if it was just trucks, fine, but it's not just trucks. It's housing. It's retail. It's all over the place" | quote |
| MT148-C04-3 | support | Stanley Druckenmiller (Duquesne Family Office) | 2022-06-10 | "A lot of these things have longer lead times, like 6 months to a year." | quote |
| MT228-C127-2 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "The market simply cannot work for very long once it loses the fins. That was one of the final checkboxes for me. The last one would be deterioration in credit spreads outside of the AI complex." | quote |
| MT228-C147-2 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "Look at the $XLP today. God help us all. That is no bueno. And we havent even gotten the USD face ripper yet. That will be goodnight Irene." | quote |
| MT228-C060-6 | support | John Galt (pseudonymous trader, X account @AtlasShrug1) | 2026-11-09 | "Mortgage rates are over 6.5% again…you’ll only understand the meaning associated with the fact that the.$XHB and $ITB peaked in Nov 2024 in hindsight…" | quote |
| MT147-C05-2 | priced | Karen Karniol-Tambour (Bridgewater) | 2022-06-10 | "the market is not expecting a very significant slowdown or a very significant change in the path of earnings for companies" | quote |

**Dating.** First recorded in the library: 2020-01-06. Recorded before 2011: none. Earlier cases recounted: Druckenmiller says the set 'predicted the last four recessions' (claim text of MT152-C02-1).

**Real time.** All main-leg indicators class A/B with data from 1990 or earlier: yes. Can switch on from 1960-05; with the priced-in leg from 1963-03 (store as of 2026-11-01).

**Notes.** Shares banks with S01's bank leg. Galt (pseudonymous X account) and Druckenmiller are the two independent sources; Galt's homebuilder signal is stated as a dated call, not as a general rule.

## 3. How the list was drawn

1. All 13,330 claims (12,597 from the 227 macro transcripts + 733 from the MT228 X posts) on branch macro-vault were
   searched by cause-and-effect wording for each candidate mechanism (from the five playbook cards' causal models, the
   plan's illustration, the hf_macro hypothesis and data-gap notes, and what the searches turned up), never by any
   market result. Speakers were mapped with pipeline/speaker_aliases.json plus 12 caption merges (listed in the check file).
2. A mechanism was admitted when investors from at least two different firms state it in their quoted words, not only
   in the extractor's paraphrase (Graham Capital and Bridgewater
   each count once; podcast hosts, research analysts, economists and policymakers are listed but not counted) and every
   indicator in its main legs is class A or B with data from 1990 or earlier. Class C and licensed (L) readings appear
   only as priced-in versions.
3. Main claims, targets and horizons were taken from what the quotes say would be hit; where a quote gives no horizon
   the draft uses 12 months for slow mechanisms (policy, valuation, liquidity, supply) and 6 or 3 months for fast ones
   (credit, rate jumps, sentiment). These horizon choices are the author's, from the words, and are open to the user.
4. Moves follow the plan 3.5 examples: one 20% shift per situation inside the long-only menu, chosen from the mechanism.

## 4. Near misses (not admitted)

| Mechanism | Why not admitted | Who states it | What would admit it |
|---|---|---|---|
| Boom on borrowed money in one sector (the AI / tech example) | Mechanism supported (>= 2 independent investors), but the defining trigger is not readable before 2009: big tech's capital spending and borrowing (tech_capex, tech_debt) are class B from 2009, tech forward valuation is licensed (L). The price and credit parts already sit in S08 (froth narrowing) and S01 (credit squeeze). | Galt (many posts on circular financing and debt for AI build-out), Rzepczynski (AI data-centre debt 'should be equity financed'; credit at an extreme), Karsan (hyperscalers borrow on an implied government backstop), Dunne relaying Howard Marks; Trennert (strategist) says the plans need bond and equity issuance. Against: Eisman (capex 'out of cash flow', so an equity loss, not a leverage loss), Jensen (vendor financing is not bubble-style demand). (MT228-C145-7, MT211-C10-2, MT016-C09-3, MT211-C09-5, MT161-C06-3, MT081-C05-2, MT068-C05-1) | A sector capital-spending and borrowing series with real-time history before 1990 (for example aggregate industry capex and debt from first filings; FRED information-processing investment has vintages only in ALFRED), registered as class A/B; or the user accepts S08 + S01 as the stand-in. |
| Deficits push up long yields (term premium) | Stated by several (Tropin, Dalio, Galt, Karsan, Seibert) but the board has no deficit, supply or term-premium indicator with history by 1990 (bill_share starts 2001). | Tropin, Dalio, Galt, Karsan, Seibert (MT090-C04-2, MT058-C14-2, MT228-C109-2, MT207-C02-2) | A registered deficit or Treasury-supply indicator with history by 1990 (e.g. Treasury Bulletin bill share, CBO deficit as first published). |
| Most hawkish central bank, strongest currency | Tropin and Calderini (one firm, Graham) plus Git (rate gradients create currency trends) and Dunne; but the board has no rate-gap indicator (US against foreign short rates), and the dollar is a target, not a trigger, here. | Tropin, Calderini (Graham, one firm), Git, Dunne (MT090-C07-1, MT029-C08-1, MT155-C16-1) | A registered indicator of US minus foreign 2-year or 3-month rate changes. |
| Easing into strength (melt-up) | One independent investor: Druckenmiller (1998, 2024). The host (Niels) asks a similar question but is not counted. | Druckenmiller (MT153-C07-5, MT151-C01-5) | A second independent investor stating it. |
| Early recovery (small caps and cyclicals after a recession) | No two investors in the library state it; Druckenmiller mentions copper coming out of a hard landing only. | Druckenmiller (MT149-C04-5) | New transcripts. |
| Disinflation with easing (bonds and rate-sensitive sectors) | The library talks about falling inflation making bonds a hedge again (Calderini, Rosenberg), not about falling inflation as a trigger for a move; Karsan says the long end sells off when the Fed eases into falling inflation. | Calderini, Rosenberg; against: Karsan (MT133-C04-2, MT156-C05-1, MT206-C08-2) | Two investors stating a trigger-to-effect rule. |
| Calendar re-leveraging (year-end and month-end windows) | The flow mechanism is Karsan's alone; Hirsch's seasonal patterns give no mechanism. Calendar is on the board (class A) but cannot be scored as a rank. | Karsan; Hirsch (almanac editor, pattern only) (MT206-C04-3, MT102-C03-X1) | A second investor stating the flow mechanism; and a registered calendar-leg rule (the 65/55 convention does not apply). |
| Dealer hedging pins the index (volatility supply) | Karsan, Baltas, Dunne state it, but the inputs (dealer gamma, option supply) are not on the board before 2011 (gex class C from 2011; put/call from 2006). | Karsan, Baltas, Dunne (MT167-C08-2, MT183-C03-X2) | Option-position data with history (OCC, OptionMetrics). |
| Currency collapse, then buy that country's stocks / peg breaks | Druckenmiller and Bessent (1992, Japan 2012) state it, but the board has no per-country currency and stock indicators. | Druckenmiller, Bessent (MT151-C09-2, MT141-C06-1) | Country-level indicators on the board. |
| Carry-trade unwind (yen funding) | Galt and Kaminski describe forced selling when the yen carry trade unwinds; no board indicator for carry positions or the yen. | Galt, Kaminski (MT228-C112-5, MT021-C14-X5) | A registered yen or carry-position indicator. |
| Private-credit stress | Eisman (BDC stress gauge) and Galt ('private credit is a canary'); no board indicator (listed BDC baskets start 2004-2013). | Eisman, Galt (MT217-C03-X1, MT228-C038-3) | A private-credit indicator with history (not available by 1990). |
| New-issue supply ends bull markets (IPOs) | Clearly stated by Galt only (Karsan's refinancing wall is a different mechanism). The ipo indicator is registered from 1960 but has no data in the store yet. | Galt (MT228-C046-1, MT126-C05-6) | A second independent investor; the ipo fetch. |

## 5. In plain words

This is a list of 16 'if this, then that' stories that at least two different investors in the transcript library
tell, each turned into a fixed rule built only from board readings whose data start by 1990 (a few can first switch
on in the 1990s, because each reading needs 10 years of its own history before it is scored): 12 warnings (credit
tightening, the Fed tightening into a slowdown, a jump in bond yields, an oil shock, inflation hurting bonds, a
recession starting, money drying up, a narrow and expensive market, a strong dollar, long calm, everyone bullish,
cyclical stocks cracking) and 4 opportunities (buying after a panic, bonds when the Fed turns to cutting, tight
commodity supply, gold when real yields and the dollar are low). Each has one test claim, one ready-made 20% portfolio
shift and the investors' own words, checked word for word. Nothing has been tested and no past results were looked
at. Your AI-borrowing example is not on the list because the data needed to spot it only exist from 2009; its price
and credit parts are covered by two other situations. Strike or add before anything is tested.
