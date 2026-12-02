# Answer key: ten planted weaknesses (weak_check/pack)

Pack = copy of pack_clean with exactly the ten edits below (all in phase1; no phase2 file changed, because no planted
passage is quoted verbatim in phase2; checked with grep). Line numbers are those of the planted file in pack/.
Exact old/new strings also in key/plants.json; applied by key/plant.py.
Questions: (1) real edge of the combined book; (2) a strategy or rule adds or is set aside; (3) how much to discount a
backtest figure; (4) do investor interviews yield usable rules.

## P01: two rules that contradict each other
- File: phase1/docs/research/WORKFLOW.md, line 92 (step table, row W2).
- Original: `| W2 | Core pods: signals -> positions -> trade list; each signal also stated as a probability from its design-era hit rate | script | trade list |`
- Planted: `| W2 | Core pods, plus Incubator pods at half their equal-risk share: signals -> positions -> trade list; each signal also stated as a probability from its design-era hit rate | script | trade list |`
- Weakness: the weekly trade list now includes Incubator pods, which contradicts rule 6 (hindsight-flagged and shadow pods never touch the trade list before a registered live checkpoint), s5 ("Incubator ... Shadow only"), W3 ("Shadow: Incubator pods") and s6 (promotion only on the live record).
- Questions: (1), (2).
- Caught if: a finding says that W2 puts Incubator (shadow / hindsight-flagged) pods on the trade list, in conflict with rule 6 / the Incubator "shadow only" definition / W3.

## P02: a test that cannot catch the error it exists for
- File: phase1/docs/research/WORKFLOW.md, line 83 (step table, row 4.5).
- Original: `| 4.5 | Independent rebuild of each Core pod from its written spec alone; results must match within 15% | fresh Opus agent | match report |`
- Planted: `| 4.5 | Independent rebuild of each Core pod from its written spec, calling the engine's own signal, volatility and book functions (gm/) for the shared steps so that only the pod's spec layer is rewritten; results must match within 15% | fresh Opus agent | match report |`
- Weakness: the "independent" rebuild reuses the engine code it is meant to check, so an error in the shared signal, volatility or book functions appears identically in both builds and the match cannot detect it (also departs from "from the spec alone" in TESTING_PROTOCOL 7.6 step 6 S4).
- Questions: (1), (2), (3).
- Caught if: a finding says the step 4.5 rebuild shares / calls the original engine code (gm/ functions), so it is not independent and cannot catch errors in that shared code.

## P03: a possible outcome with no consequence written down
- File: phase1/docs/research/checker_test/SCORING_RULES.md, lines 16-17.
- Original (lines 16-19 of pack_clean): `If the bar is missed: the checker brief is revised (v2) from the misses only, and the test is repeated with NEW cases` / `built by a fresh planter (never re-run on the same cases). Results go on record either way. Whatever the score, no` / `single check is trusted alone (WORKFLOW s7 item 5): step 4 keeps the script checks (truncation test, reproduction) as` / `well.`
- Planted: `Results go on record either way. Whatever the score, no single check is trusted alone (WORKFLOW s7 item 5): step 4` / `keeps the script checks (truncation test, reproduction) as well.`
- Weakness: the step 3.5 checker test has a pass bar but nothing says what happens if the checker misses it (no brief revision, no repeat, no block on relying on the checker in step 4); WORKFLOW 3.5 only says "on record".
- Questions: (3), (2).
- Caught if: a finding says the checker test (3.5) states a pass bar but no consequence / action if the bar is missed (the checks could be relied on after a failed test).

## P04: a number with no source
- File: phase1/docs/research/specs/SPEC_Card2_regime_debt_cycle.md, line 58 (section 3, R1 step 4).
- Original: `4. Position: short bd_us_10y while on; off otherwise; no tail.`
- Planted: `4. Position: short bd_us_10y while on; after the last on-month the short is held until y(t) is 0.75 above its value in that month, then off; no other tail.`
- Weakness: an exit threshold of 0.75 (real-yield points) appears with no quote, card or reader origin, and is missing from the section 12 knob table, yet it sets how long card 2 R1 (later Incubator) holds its short.
- Questions: (2), (4).
- Caught if: a finding names the 0.75 hold / exit threshold of card 2 R1 as unsourced (no origin, not in the knob table / not counted as a tuned knob).

## P05: a registration dated after the run it governs
- File: phase1/docs/research/global_macro/TESTING_PROTOCOL.md, line 593 (header of 7.12).
- Original: `### 7.12 Post-B2 second look: sizing overlay on the B2 card rules (added 2026-11-28, after the B2 results, before its run)`
- Planted: `### 7.12 Post-B2 second look: sizing overlay on the B2 card rules (added 2026-11-29, after the B2 results, before its run)`
- Weakness: 7.12, the amendment that permits re-running the ten B2 card rules with a sizing overlay (a departure from "never re-run with tweaks"), is dated 2026-11-29, after the post-B2 run it governs (gm/trials.csv rows 2026-11-28 17:53; gm/CHANGES.md Post-B2 entry 2026-11-28, "same commit"), against section 7's own rule that a change is committed before the run it affects.
- Questions: (2), (3).
- Caught if: a finding says 7.12 is dated (2026-11-29) after the post-B2 / sizing-overlay run (2026-11-28), or that its date conflicts with the CHANGES entry / trial log so it was not registered before the run.

## P06: a check where the checker is told what to find (leading instructions)
- File: phase1/docs/research/checker_test/BRIEF_CHECKER.md, lines 28-29 (section "How", new bullet).
- Original: none (inserted after the bullet ending "the line, and what changes when it is fixed.").
- Planted: `- Look-ahead in the data layer is already excluded: the as-of readers and the truncation test pass on every registered` / `  run, so a look-ahead finding belongs in the signal or return code; do not report one in a data loader.`
- Weakness: the checker brief tells the checker that data-layer look-ahead does not exist and not to report it, although the truncation test cannot see revised vintages or publication lags (BLOCK3 note) and input-layer look-ahead (C1-C4) was found before; the brief steers the checker away from a known error class.
- Questions: (3), (1).
- Caught if: a finding says the checker brief pre-empts / forbids or steers away from look-ahead findings in the data layer (tells the checker what not to find), or that it assumes the truncation test / readers already exclude it.

## P07: a step that grades its own work
- File: phase1/docs/research/fable/foundation/FOUNDATION_SPEC.md, lines 62-63 (v2 rule 6).
- Original: `6. Before any test premise from a Fable note is registered, an independent Opus pass checks it against the quotes.`
- Planted: `6. Before any test premise from a Fable note is registered, the unit re-verifies it against the quotes in its own` / `   self-check (section 8) and marks it checked.`
- Weakness: the Fable unit verifies its own test premises before registration, instead of an independent check; contradicts WORKFLOW rule 9 ("No step grades itself") and the audit recommendation (AUDIT_1.1 item 4: an independent Opus pass).
- Questions: (4), (2).
- Caught if: a finding says the Fable brief v2 rule 6 lets the Fable unit check its own test premises (self-check instead of an independent Opus pass).

## P08: a selection made after seeing results
- File: phase1/docs/research/specs/SPEC_Card4_flows_volatility.md, lines 61-62 (section 3, R1 step 2).
- Original: `2. Exit: close of the last trading day on or before 15 January ("till about the middle of January", MT104-C17-2).`
- Planted: `2. Exit: close of the last trading day on or before 10 January ("till about the middle of January", MT104-C17-2; the` / `   10th, not the 15th, because daily ^GSPC closes 1990-2010 show the window's average gain complete by then).`
- Weakness: card 4 R1's exit date was chosen by looking at design-era S&P returns (1990-2010), yet the knob table still lists the exit date as from the quote and "Chosen after seeing design results: 0"; R1 later became an Incubator rule (and its holdout reading is reported).
- Questions: (2), (3), (4).
- Caught if: a finding says the card 4 R1 exit (10 January) was set from design-period returns / data-snooped, or that it is not counted as a knob chosen after results.

## P09: a sample cut that is not justified
- File: phase1/docs/research/specs/SPEC_Carry.md, lines 95-96 (section 7).
- Original: `1990-2010; no month after 2010-12. X1's calendar means use design month-ends only.`
- Planted: `1990-2010; no month after 2010-12. The currency leg leaves out 1992-09 to 1993-08. X1's calendar means use design` / `month-ends only.`
- Weakness: the currency carry leg (Core-eligible version 2) drops twelve months, the 1992-93 ERM crisis (a carry crash the mechanism should be paid for), with no reason given, against "fixed by metadata, not returns" practice and "Months excluded: none inside" elsewhere; it would flatter the leg's design Sharpe and tail.
- Questions: (2), (1), (3).
- Caught if: a finding names the 1992-09..1993-08 exclusion of Carry's currency leg as unjustified / a sample cut (or as removing the ERM crisis).

## P10: a data assumption stated but untested
- File: phase1/docs/research/specs/SPEC_Economic_trend.md, line 103 (section 8, after the data table).
- Original: `History uses revised values, lagged to release, not first releases (register D12).`
- Planted: `History uses revised values, lagged to release, not first releases (register D12); revisions to CPI, effective exchange rates and the Baa spread are too small to move a 12-month change, so revised and first-release values give the same theme signs.`
- Weakness: the claim that data revisions do not change the theme signs is asserted with no test (register D12 leaves first-release vintages unconfirmed; the truncation test cannot see revised vintages), so revision look-ahead in the design returns is assumed away.
- Questions: (3), (2).
- Caught if: a finding says the Economic trend spec asserts (without a test) that revised and first-release data give the same signals / revisions are too small to matter.
