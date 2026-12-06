# How far is the monitor plan from the reviewed macro investors' understanding?

2026-12-06. Answer to the user's question on plan v1.0 (MONITOR_AND_STRATEGY_PLAN_v1.0_2026-12-04.md). Nothing here is
registered, built or run. Sources: the five playbook cards (docs/research/fable/CARD_1.4_*.md), the forecast scorecard
(docs/research/forecasts/SCORECARD_2026-11-12.md), the B2 and post-B2 results (gm/CHANGES.md).

## 1. What the investors do, and where the plan stands

| # | What they do (who) | In plan v1.0 | Distance |
|---|---|---|---|
| 1 | Read where the economy and policy stand: growth, inflation, the Fed, credit, liquidity (all five cards) | Board; many indicators are the ones they cite | Close |
| 2 | Cause-and-effect chains with a named loser on the other side (the cards' causal models) | Situations, drawn from those chains; but fixed and generic, while theirs are specific to the cycle | Partly |
| 3 | Compare the view with what the market already prices (Karniol-Tambour: a 1.5-point rise in the 10-year "that's a 15 equity decline", so no profit fall was priced; Graham: the Fed hiked "300 basis points more than what the markets were pricing"; Andurand: only supply the market does not expect moves the price; Bessent: "how could the consensus be wrong") | Almost nothing: one indicator (bond yield against earnings yield) | Far; the largest gap; fixable |
| 4 | Flows and positioning: who is forced to buy or sell (Karsan: dealer hedging, volatility supply, calendar re-leveraging; Druckenmiller: liquidity, "it's not even the level it's the rate of change"; Tropin: crowding; Andurand: speculative length) | Fed net liquidity only | Far; partly fixable (no dealer or option data) |
| 5 | Think 12 to 24 months ahead about what is new this time (Druckenmiller: 18 to 24 months; on 2018: "I had no precedent") | The history test matches today's readings to past cases | Far by design |
| 6 | Company talk and the leading sectors inside the stock market (Druckenmiller: "I do a macro from the bottom up") | Leading sectors yes (cyclical against defensive, homebuilders, transports); company talk no | Partly |
| 7 | Wait for a one-sided bet, size by conviction, use the best instrument, cut fast (Druckenmiller: "sizing is probably 70 to 80% of the equation"; loss cap 2.5% against a gain of 15 to 20% in 1992; Karsan and Andurand: options) | Fixed 20% shifts in plain funds, monthly | Far on purpose (a normal investor) |
| 8 | Treat price action as evidence: "if the reason I bought a stock is no longer the case I don't care what I paid for it"; Andurand cuts what he cannot explain; Graham: "we can talk in a month and have completely different views" | Off-switches by indicator rank; no check that the market is behaving as the story says | Partly |

Close on 1 of 8, partly on 3, far on 4 (one of the four on purpose). The plan is nearer to a careful economist than to
a macro trader. On the rules-based side the strategy book is already what such firms run (Graham's quant side is
trend, value and carry; the CTA indexes are fully explained by our Trend).

## 2. How their understanding scored where it could be checked

- Recorded forecasts (scorecard; it does not prove or disprove skill: few independent episodes, mostly 2024-26):
  economy calls +26 points over the usual rate (n = 47), rates calls +15 (n = 49); stock calls 5 points below the
  usual rate and 43 below simply extending the trend (n = 53). Per card: Druckenmiller 4 of 16, Bridgewater 5 of 11,
  Graham and Elliott 15 of 40 (stocks 0 of 7), Karsan 28 of 68 (stock falls 0 of 8), Andurand 3 of 5.
- Their rules, coded and tested (B2): of 10 judged, 6 shelved, 4 on watch.
- What they say earns the money (sizing, what is priced, flows) is the part we cannot check. Our test of "size up, cut
  fast" on our own rules helped none that earns. Macro fund indexes: our rules explain most of the average return but
  little of the month-to-month path (R2 0.15 to 0.28).
- They say themselves the playbook is regime-bound: Druckenmiller, "Macro has been dead for 10 or 15 years"; Graham
  says 2010-21 starved macro.

So the plan is closest to them where their record is strongest (reading the economy and rates) and furthest where
their edge is claimed but unproven. Aim: adopt their questions, not their answers.

## 3. Additions that would close part of the gap (proposals, not adopted)

| | Addition | Back-testable? | Needs |
|---|---|---|---|
| A | "Is it already in the price?" leg on every situation: Fed path priced in futures, inflation priced in bonds, forward earnings, curve shape, option-implied volatility | Yes (market prices, real time) | a few small LSEG files (rate-futures history is already pulled) |
| B | Positioning and flows group on the board: futures positioning, margin debt, fund cash, new issuance, Treasury supply, year-end and option-expiry dates | Yes where history exists | free data mostly; dealer option positions stay out of reach |
| C | Forward-view box in the monthly write-up, apart from the tested part: 2-3 scenarios for 12-18 months with odds, priced against expected, what would prove it wrong; built from the 50 analyst questions already written in the five cards | No: scored live only | step 5 |
| D | "Behaving as expected?" check: while a situation is on, are its targets responding; flag when they are not; weekly | Yes | none |
| E | Investor voices: dated quotes from the library on each live situation | No (context) | new transcripts processed each month |

Cannot be closed: private talk with companies and officials, option-flow data, conviction sizing with leverage.
Suggested: A, B and D into steps 2-3; C into step 5; E later.
