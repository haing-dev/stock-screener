# New system plan v0.1 (2026-12-23): sector desks, one ledger, weights instead of verdicts

Status: PLAN ONLY, awaiting the user's go. Built so far: the pilot harness of section 2.2. This plan replaces the
recipe-by-recipe workflow (read an investor, write a recipe, pass or fail it). The frozen screens stay live as they are.

## 1. In short

Stop asking "does this investor's recipe pass?". Build one book per sector from many small signals, each kept for
good with a weight that its own record moves. Start where the evidence is: what proven sector specialists buy. Use AI
to read, to score what figures do not show and to forecast business results, never to pick stocks, and only at the
weight it earns on clean data. Scripts, not agents, hold the data, the sealing, the scoring and the portfolio sums.

## 2. What the experiments of 23 December found

### 2.1 Purchases (new cuts of the purchase study of 22 December; pooled figures only)
| Finding | Figure |
|---|---|
| New 1%+ positions of the roster against similar stocks, 12 months | +7.5 points from the quarter-end, +7.1 from the filing date: the 45-day delay costs little |
| Comparison group (investors not picked on their record) | about zero (-0.8) |
| Mean against median | +7.5 against +1.5 (12 months); +16 against -2 (36 months): a few big winners carry it |
| Sector specialists (4 investors with 70%+ of purchases in one sector, 512 purchases) | +13.4 points |
| Generalists (9 investors, 1,966 purchases) | +4.3 points |
| Does an investor's edge carry from one 5-year period to the next? | rank correlation 0.10, -0.07, 0.18 (7 or 8 investors): who was best does not carry over |

Rows 4 to 6 use each investor's main purchase set (pooled: +6.5 points over 2,526 purchases).

Reading: the edge is real in hindsight, sits with specialists and in a few big winners, and survives the filing
delay. What is NOT shown is that the right investors can be picked in advance: the roster was chosen knowing these
years. Published long before our sample: mutual funds concentrated in few industries did better after controls
(Kacperczyk, Sialm and Zheng, Journal of Finance 2005), while funds that merely hold few stocks did not (Sapp and
Yan 2008). Specialists yes; concentration for its own sake no.

### 2.2 AI judgment pilot, hard technology (PILOT_RESULT_2026-12-23.md; registered first, scored blind)
40 companies, filings and figures as known on 30 June 2026, three models, outcomes to 30 November 2026.
| Question | Result |
|---|---|
| Can AI judgment be back-tested on past years? | No. Told to "stand on 31 December 2024" with names only, Opus ranked 2025's winners at 0.75 (85% right). On months after its cut-off: -0.06 (45% right). |
| Is the time after the cut-off clean? | For Opus and Sonnet yes. Fable's name-only probe scored 0.41 there, so by the rule its forecasts are set aside (probably a tilt against speculative companies in a falling market, not memory; the pilot cannot tell). Every model version needs this check before its forecasts count. |
| Are judgment scores stable? | Yes: the same model twice gives 89% identical scores (0.94). |
| Are three models three views? | Hardly: 0.89 to 0.91 between models. |
| Does reading the filing add to figures and the name? | Little for well-known companies: 0.82 between a model's text run and its figures-only run. |
| Stock return forecasts | Wrong way (-0.26, -0.08): they leaned on past winners, which fell most. |
| Business forecasts (sales speeding up, margin up) | Ranked well (0.33 to 0.49, all above chance), but figures-only runs and a one-line rule did about as well. |
| Scores against returns | Nothing left once the past price change is taken out. Plain earnings yield did better than any AI arm. |
| Did the controls hold? | Quotes checked by script: 544 of 544. Sealing and blind scoring worked. One of 15 agents broke the no-shell rule; forecasters found two leaks in the pack builder. |

Reading: AI is a steady scorer and a fair forecaster of business results, so far no better than plain figures, and
not a stock picker. One sector, one falling half-year, 40 companies: no verdict.

### 2.3 Carver's last 30 posts (June 2025 to November 2026; six re-read by the lead)
- "True Backtesting" (27 Nov 2026): never kill an idea and never pick one after seeing results. Keep every rule,
  add its opposite, let a backward-looking robust fit give it a weight (possibly zero). In his post of 23 Nov a
  test with only the rules known to work reached Sharpe 1.02, against 0.91 with the opposites in.
- "AI for systematic traders" (16 Nov 2026): AI for ideas, summaries, finding data, small code and tests. The test
  framework must not be written by AI or run by agents.
- Pooling (3 Jul 2026): estimates shared within a group were the best of his options in 4 of 6 tests; shrink by fixed
  amounts (about half for performance, three quarters for correlations).
- Crossword (5 Jun 2026): signals on one asset overlap (0.29); one signal across assets hardly does (0.05). So
  combine the signals for each stock first, then spread across stocks.
- Diversification (17 Mar 2026): 48 stocks against 3 adds about 0.7 points a year and lifts the bad outcomes; a
  3-stock book needs picking four to nine times better than luck to beat it three times in four.
- Also (from the reader's notes, not re-read by the lead): costs taken off after shrinking; sizing by volatility;
  choosing by the bad outcomes. From his post on funded-trader challenges we take a rule of our own: simulate how
  often a no-skill strategy passes a live review before using that review.
Where he argues against what we did: agents running the tests, pass/fail gates with rising bars, concentrated
copies of a few positions, fitting per investor on short records. This plan takes his side on all four.

## 3. What changes

| Old workflow | New system |
|---|---|
| Unit = an investor's recipe, passed or failed (30 tries, none passed) | Unit = a signal: one number per stock per month, kept for good, with its opposite |
| Verdicts and bars that rise with every try | Weights that start from a fixed rule and move with each signal's record |
| Roster picked with hindsight | Investors chosen by a rule that only looks backward; the hindsight roster kept beside it to measure the difference |
| 20 names, equal weight, re-formed quarterly | 30 to 50 names a desk, sized by signal strength and volatility; purchases held about two years |
| All sectors, generic figures | Desks: hard technology first, banks second; biotech already has one |
| Judgment left out | Judgment scored 1 to 5 from a pack, quotes checked by script, weight earned |
| History used to judge everything | Each signal judged only on data that is clean for it |
| Agents told the rules | Agents boxed in: no tools, sealed files, script checks, decoys, planted defects |

## 4. The system

1. Data (scripts only): SEC filings and figures as filed, public 13F filings, prices; per desk extras (banks: FDIC
   call reports). One pack per company per month, with the names and figures of that day.
2. Signals in four families, every one stored with its opposite:
   - P purchases: a new conviction position of a sector specialist in its own sector; of any stock picker chosen by
     the backward-looking rule; as controls the same for unselected filers, and exits.
   - F figures: each investor's verified criteria as a score (the frozen screens become signals), plus plain value,
     quality and momentum.
   - J judgment: dominance, pricing power, management, cycle; chances for sales and margins; the name-only prior.
     The AI's own stock-return chance is recorded but starts at weight zero.
   - S sector drivers: desk-specific figures (hard technology: stock-building against sales, order trends).
3. Combiner (script): per stock, signals ranked inside the sector and added with family weights. Start: purchases
   40%, figures 40%, judgment 10%, sector drivers 10%. If the study of step 2 shows no edge for purchases chosen
   without hindsight, they start at 10% and figures at 70%. Once a year the weights move by a backward-looking robust
   fit, shrunk by fixed amounts, pooled by sector, costs taken off after shrinking. Nothing is deleted; a signal can
   fall to zero.
4. Portfolio (script): per desk the 30 to 50 strongest names, weight by signal strength over volatility, a cap per
   name, a no-trade band, monthly.
5. Ledger and scoreboard: every forecast sealed by hash before its outcome exists; scored monthly; one live record
   per desk against the sector and its index fund; a page per desk on the private site.

## 5. The agent team

| Seat | Model | Job | What keeps it honest |
|---|---|---|---|
| Pack builder | script | Filings to packs | No AI |
| Judge | Opus | Scores and business chances for every pack; one quoted sentence per score | No tools; quote script; sealed before outcomes; decoy packs |
| Second judge | Sonnet, on a fifth of the packs | Watches for drift of the judge | The same |
| Figures-only shadow and name-only shadow | Sonnet | The same task without the text; without anything | A judge that does not beat the shadows earns no weight; the name-only run is also the memory check |
| Sceptic and auditor | Fable | Bear case on each desk's top 15; hunts leaks and errors in packs, briefs and code | Its forecasts are scored; it must pass the memory check before they count |
| Reader | Sonnet | Statements with quotes from transcripts and calls | Quote script; blind second reader |
| Builder | Opus | Small pieces of signal code and tests | A second build from the written rule; planted defects |
| Checker | the other model | Reviews code and registrations | A check counts only if it finds most of the defects planted in that run |
| Referee and harness | scripts on GitHub | Sealing, scoring, weights, portfolio | Frozen and hashed; changes logged and counted |

Models by purpose, from the pilot: Opus as judge (fast, steady, clean window). Sonnet for volume and shadows.
Fable where a sharp eye matters and volume is small: it found the pack leaks and took about ten times as long; its
business forecasts scored best but are set aside until it passes the memory check. Three models are not three votes (0.9 agreement), so one judge and a sample check is enough.

Reward and punishment that work on a system with no memory: influence. A seat's weight rises and falls with its
scored record by a fixed rule; a seat that does not beat the shadows after 12 months goes to zero. Models are kept
as seats after newer ones arrive: a model frozen today has a clean test period that grows every month.

## 6. How each kind of signal is tested

- Figures and purchases: walk-forward on WRDS, 2010 to 2025, every choice made from earlier data only, the opposite
  signal beside it, no kills. This sets the starting weights.
- AI judgment: never on named companies before the model's cut-off. Only the months after the cut-off (for each
  model version, after it passes the name-only check on those months) and the live ledger.
- Every live review rule is first simulated for how often a no-skill signal would pass it.

## 7. First eight weeks

1. Register the system in one document: ledger, signal list, combiner and portfolio rules, seats, fixed shrinkage.
2. Purchases, the deciding test: one WRDS study over ALL concentrated 13F filers, 2010 to 2025. Investors chosen each
   year by the record of their purchases so far (shrunk, pooled by type); specialists by how concentrated their book
   has been. Reported: all pickers; specialists inside and outside their sector; top against bottom third; the
   hindsight roster against the forward rule; holding periods of 3 to 36 months. Needs one WRDS login.
3. Purchases, live: a feed from public 13F filings (the fund tracker's reader); first list from the filings due in
   mid-February 2027.
4. Hard-technology desk: pack builder repaired (names of the day, no ordering, decoys); monthly packs for the field
   (about 175 companies); judge, sample judge and shadows run without tools from a workflow; the clean-window test
   on the whole field; live from January.
5. Combiner and the desk's paper portfolio, live from the first month-end after step 2 reports.
6. Banks desk: FDIC figures, the bank specialist's verified criteria (this also unlocks the screen that is switched
   off), bank specialists from 13F.
7. Site: a page per desk (signals, portfolio, scoreboard of seats and signals).

## 8. Cost and what is needed

- The pilot cost about 4.5 million tokens for 15 agents, because every agent of the chat carries about 185,000
  tokens of standing context. Run from a workflow without tools, a monthly judgment round for one desk (about 175
  short packs, one judge, a sample judge and the shadows) is roughly 0.6 million tokens; Fable's part is small.
- From the user: a yes to start, and one WRDS login for step 2. LSEG is not needed for any step above.

## 9. Risks, said plainly

- Step 2 may show that following purchases without hindsight earns little. Then purchases start small and the
  desks rest on figures and whatever judgment earns.
- AI judgment may add nothing beyond figures; the pilot leans that way. The shadows are there to show it, and the
  cost is then cut to the sceptic's work.
- Fewer gates is not less discipline: the ledger, the fixed weight rule and the registration replace them.
- Nothing here is proof of an edge. The live desk records are the test.

## Sources
Carver's posts: https://qoppac.blogspot.com/ (True Backtesting 2026-11-27; AI for systematic traders 2026-11-16;
Fitting blunt instrument weights 2026-11-23; Jumping back in the pool(ing) 2026-07-03; The crossword puzzle of
fitting 2026-06-05; the diversification post 2026-03-17). Reader's notes on all 30 posts: the user's drive folder.
Kacperczyk, Sialm and Zheng (2005), Journal of Finance 60(4). Sapp and Yan (2008), Financial Review 43.
