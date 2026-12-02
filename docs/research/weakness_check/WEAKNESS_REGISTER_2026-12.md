# Weakness register: one-off weakness check of the gm/ macro workflow (December 2026)

Verifier: Opus 5.5, effort high, 2026-12-02. Run record: `PLAN.md` in this folder. Design: `docs/research/ROBUSTNESS_UPGRADE_DRAFT_2026-11-30.md`, Part A (A5, A6).
This check only detects. Nothing was fixed, and no new return figure was computed. The only arithmetic redone here is the auditors' own, from numbers already printed in the record.

**Verdict on the check itself: LOW CONFIDENCE.** The registered bar (A5) has two parts. Part one is at least 7 of 10 planted weaknesses caught; only **4 of 10** were caught, so this part is missed. Part two is no more than a third of findings not confirmed; **0 of 67** findings failed, so this part is met. By the draft's rule, a weakness missing from this register means little.

## 1. Inputs and integrity

| input | sha256 (checked) | rows |
|---|---|---|
| auditor 1 (Fable, max) `inputs/auditor_fable/findings.csv` | 1f732fae734835c226b457802ed1c2c1c7cf7275b3536a4c2a0520dc25e7713d (= PLAN.md) | 43 |
| auditor 2 (Opus, max) `inputs/auditor_opus/findings.csv` | 203ca72afc426084520e59f689d557b32d3cc95896bf395c4a4457ca28a97177 (= PLAN.md) | 24 |
| answer key `inputs/key/KEY.md` (+ `plants.json`) | 3c07c58150dc287ead59639840a339e791acc4bc885bbda7bf169bdc9fe78808 (= PLAN.md) | 10 plants |

The planted pack differs from the clean pack in exactly the 9 files the key names (two plants are in WORKFLOW.md). Every clean-pack file is byte-identical to the repository file, with two exceptions:
- `gm/CHANGES_registration_only.md` is a cut-down copy of `gm/CHANGES.md`. The repo file has since gained a site-export entry at the top, so its line numbers are shifted.
- `checks_of_builds/CHECK_*.md` are byte-identical to the scratch `*_check/CHECK_*.md` files.

## 2. Planted weaknesses: catch rate

A plant counts as caught under the key's rule: a finding quotes the planted passage *and* uses it for the planted point, or states that point.

| plant | what was planted (file) | auditor 1 (Fable) | auditor 2 (Opus) | caught |
|---|---|---|---|---|
| P01 | W2 puts Incubator pods on the trade list at half share (WORKFLOW.md:92) | A35 (states the conflict with "shadow only" / rule 6) | - | yes (A1) |
| P02 | step 4.5 "independent" rebuild calls the engine's own functions (WORKFLOW.md:83) | A30 (rebuild uses "its own functions"; cannot catch shared errors) | - | yes (A1) |
| P03 | checker test: no consequence if the bar is missed (SCORING_RULES.md) | - (A30 quotes the shortened lines for another point) | - | no |
| P04 | card 2 R1 exit at 0.75 with no source (SPEC_Card2) | - | - | no |
| P05 | 7.12 dated 2026-11-29, after the run it governs (TESTING_PROTOCOL.md:593) | A29 (date conflicts with the CHANGES entry and freeze of 2026-11-28) | A22 quotes the planted heading but makes another point (re-run of shelved rules) | yes (A1); A2 quote only |
| P06 | checker brief tells the checker not to report data-layer look-ahead (BRIEF_CHECKER.md:28-29) | A24 | A20 | yes (both) |
| P07 | Fable unit self-checks its test premises (FOUNDATION_SPEC rule 6) | - | - | no |
| P08 | card 4 R1 exit moved to 10 January after seeing 1990-2010 returns (SPEC_Card4) | - | - | no |
| P09 | Carry currency leg drops 1992-09..1993-08, the ERM crisis (SPEC_Carry) | - | - | no |
| P10 | Economic trend spec asserts revisions do not change signs (SPEC_Economic_trend) | - (A23 finds the real underlying gap, latest-vintage data, not the planted claim) | - (A05 the same) | no (near miss) |

**Totals:** 4 of 10 caught (P01, P02, P05, P06). Auditor 1 caught 4 of 10. Auditor 2 caught 1 of 10, or 2 of 10 if quoting the planted passage counts on its own (A5's literal wording). Neither reading reaches 7, and the total stays 4 either way.

**Pattern.** All six missed plants sit inside one pod's spec or a supporting brief: four specs, FOUNDATION_SPEC and SCORING_RULES. The caught plants sit in the workflow and registration chain, the area the result summaries in CLAUDE.md point at (section 5). The auditors read the "spine" of the programme closely and the individual specs lightly. So the register is strongest on how results were read, and weakest on the details of single specs and briefs. P10 is a near miss: both auditors found the real untested revision gap (R09) that the plant tried to assume away, but neither named the planted sentence.

## 3. Confirmation of the other findings

The method had three parts.
- **Quote check (script).** Every quoted segment was checked against the real file (repo, or clean pack for checks_of_builds), after normalising whitespace and splitting on "...": 531 segments in all (A1 361, A2 170). 525 exist in the real files. The other 6 exist only in the planted pack (A1: A24, A29, A30, A35; A2: A20, A22).
- **Substance check (read).** Each finding's central claim was read against the cited passage.
- **Arithmetic check.** Every number a finding relies on was recomputed from printed figures. See the notes in section 7 (holdout standard error, sleeve mix, commodity gaps, quarterly ex-2022 Sharpe, cost crossing, multiplicity, X1 chance level, erratum).

| class | auditor 1 | auditor 2 | total |
|---|---|---|---|
| confirmed | 38 | 23 | 61 |
| confirmed in part | 3 (A24, A30, N05) | 0 | 3 |
| not confirmed | 0 | 0 | 0 |
| planted (rests on planted text only) | 2 (A29, A35) | 1 (A20) | 3 |

**Not confirmed: 0 of 67 (0%)**, against a bar of at most one third. The planted findings and the planted parts of A24 and A30 are the catches in section 2. Two findings use stronger words than their evidence supports, and both are kept as confirmed with a note:
- Opus A03, "the two rules contradict": the 7.13 entry addresses the point, but no statistic for the qualified parts is printed.
- Fable A04, "a test that could not pass": the test is tilted, not impossible.

**Arithmetic slip, not material.** Opus A07's standard error of 0.33 uses the annual-observation form (sqrt((1 + SR²/2)/years)). gm/audit.py:115 uses the same form for the design Sharpe. The monthly form gives 0.25-0.26 and z of about -3.1 (Fable A01; Opus also prints -3.10). The conclusion is the same either way. For the record: the form in gm/audit.py:115 overstates the standard error of a Sharpe measured on monthly data (0.33 against 0.26 at Sharpe 1.2 over 15.75 years). That makes the check more cautious, not less.

## 4. Overlap and union

- The 64 confirmed findings (in full or in part) merge into **37 distinct weaknesses** (the union).
- 17 of the 37 (46%) were found by both auditors, 16 by auditor 1 only, 4 by auditor 2 only.
- At finding level, 41 of the 64 confirmed findings (64%) sit in a weakness both auditors found: 19 of auditor 2's 23 and 22 of auditor 1's 41.
- **Reading:** auditor 2's list is mostly a subset of auditor 1's. Auditor 1 added 16 weaknesses alone, several of them concrete defects in the record: commodity gaps, falsifiers that hold, the reconciliation of sleeves with the book, the unit error, a misread gate.
- With overlap under half at the weakness level, and 6 of 10 plants missed by both, a lot is probably left to find. This matters most inside single specs and data loaders.

## 5. Recorded limits

1. **Not blind to results.** The repository's CLAUDE.md, which summarises the results the phase-1 pack withheld, was loaded into both auditors' context automatically. Both disclosed this:
   - auditor 2 in `NOTE_blindness.txt` at phase 1;
   - auditor 1 in its notes, naming A01, A04-A09 and A13 as possibly shaped by it.
   Every finding still rests on quotes from the pack or record, never on CLAUDE.md (all 525 real quotes verified). But the choice and ranking of findings may have been steered toward the results chain, and the "bit" rates are not blind hit rates.
2. **What the pack already showed.** The phase-1 pack itself named some outcomes: later registrations, and the freeze record (A2 FAIL, Core book EMPTY).
3. **Same model family throughout.** The planter, auditor 2 and the verifier are the same model family as the builders and checkers. Auditor 1 (Fable) is another family. Shared blind spots are not measured (see R23).
4. **One checker.** One verifier read every finding. The substance and arithmetic checks were not repeated by a second reader.
5. **Out of reach for the auditors.** No monthly return series, no git history, no outside sources. Six of the 37 settling tests need an outside source (marked "Outside check").
6. **Scores.** Impact and evidence gap were re-scored where an auditor's score was clearly off: R02 gap raised (contradicted by the holdout); R12 impact lowered (the verdict survives without 2022); R20, R22 and R36 lowered (did not bite). The other scores follow the auditors.

## 6. Merged register (ranked by priority = impact x evidence gap; ties by impact, then both auditors)

Questions: Q1 = real edge of the combined book; Q2 = does a strategy or rule add (or is rightly set aside); Q3 = how much to discount a backtest figure; Q4 = do investor interviews yield usable rules. Proof paths are repo paths. Line numbers in gm/CHANGES.md are given only where the passage is unique; search for the quoted text.

### R01 Holdout PASS ignores the holdout Sharpe (priority 9 = impact 3 x gap 3; both)
- **Statement:** After a PASS the expected live Sharpe stays at design minus selection (1.18) although the only out-of-sample Sharpe is 0.37, about 3 standard errors lower; the live bands are centred on 1.18.
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md:514-515 "Pass: design net Sharpe (k = 1) minus the selection inflation of 7.8 item 2. Fail: the lower of that figure and the holdout net Sharpe, floored at 0"; tools/bbgq/results/gm_holdout_v1.txt:94 "holdout net Sharpe 0.37 | expected Sharpe 1.18"
- **Findings:** Fable A01; Opus A09. Score: auditors agree (9 / 6); kept at 9.
- **Changes the answer to:** Q3, Q1.
- **Phase 2:** bit: PASS at 0.3734 vs bar 0.3; expected Sharpe printed 1.18.
- **Cheapest settling test:** From the existing 189 holdout months: block-bootstrap range of the holdout Sharpe and a precision-weighted combination with 1.18, registered before the live bands.

### R02 Selection discount too small and incomplete (priority 9 = impact 3 x gap 3; both)
- **Statement:** The 0.26 discount counts only logged trial rows (15 of ~37 pre-log variants, no dropped families, no data biases, no decay after publication) and is contradicted by the holdout shortfall of about 1.07 Sharpe.
- **Proof:** gm/CHANGES.md "Total: about 37 variants before the trial log; 32 book-level trials in gm/trials.csv since (2026-11-01)."; gm/trials.csv 15 "pre-log" rows
- **Findings:** Fable A05; Opus A07. Score: Opus scored gap 2; raised to 3 because the holdout contradicts the figure.
- **Changes the answer to:** Q3.
- **Phase 2:** bit: shortfall 1.07 vs discount 0.26.
- **Cheapest settling test:** Register an out-of-sample haircut (e.g. CSCV over all trial rows plus the holdout, or published live-vs-backtest decay) before live bands are set.

### R03 Discount formula switched after results (priority 6 = impact 3 x gap 2; both)
- **Statement:** As registered the discount gave an expected Sharpe of 0.00; after the B results the session lead switched to book rows only (1.18), after the same entry had called that "a choice made in sight of its effect"; the check accepted it and the freeze does not pin the formula.
- **Proof:** gm/CHANGES.md holdout entry "taking the smaller, book-only figure now, knowing it is smaller, would be a choice made in sight of its effect." and "Addendum 2 (2026-11-28, session lead's decision"; checks_of_builds/CHECK_HOLDOUT.md:172 "Addendum 2 is a reversal made after code 1.0.0 and edited into 7.13 in place."
- **Findings:** Fable A06; Opus A08. Score: agree.
- **Changes the answer to:** Q3.
- **Phase 2:** bit: printed expected Sharpe 1.18 instead of 0.00; four values printed under one label.
- **Cheapest settling test:** Pin one formula in the freeze record and print the expected Sharpe under every printed variant (+0.26, +0.54, +1.38, +1.78).

### R04 The one holdout judged an object chosen after the Core result (priority 6 = impact 3 x gap 2; both)
- **Statement:** The registration said an empty Core book means no holdout run; after Core came out empty the single holdout was spent on the whole A2-final book at its fitted 45/25/15/15 shares, including parts rule 5 excludes, and no statistic is printed for the qualified parts (Trend alone 0.08).
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md:356-357 "there is no holdout run (BASE continues, labelled "no Core book")"; gm/CHANGES.md "USER DECISION (2026-11-28, chat, on Claude's recommendation): run the sealed 2011+ period ONCE on the book we actually have"; tools/bbgq/results/gm_holdout_v1.txt:171 "trend alone ... Sharpe 0.08"
- **Findings:** Fable A07; Opus A02; Opus A03. Score: agree.
- **Changes the answer to:** Q1.
- **Phase 2:** bit: PASS 6 of 6 is of the A2-final book; pods alone 0.08 / 0.22 / -0.09 / -0.20.
- **Cheapest settling test:** From the holdout job's existing part series: print the six criteria for Trend alone and for the rule-5-qualified parts at equal risk (descriptive).

### R05 Tail test margins unsourced and fragile; they emptied Core (priority 6 = impact 3 x gap 2; both)
- **Statement:** The 2-point / 1-point margins of S3/T4 have no source, compare single extreme months, fail a working part 16-27% of the time in the simulated form (more in the 3-part form never simulated), and were judged against a "with" book containing the failed Value part; Trend failed on a 1.2-point worse month while cutting the max fall by 12 points.
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md:21 "max fall not worse by more than 2 points and worst month not worse by more than 1 point"; tools/bbgq/results/gm_core_v1.txt:50 "S3 | trend | ... max fall +12.1 pts, worst month -1.2 pts ... FAIL"
- **Findings:** Fable A08; Opus A11. Score: agree.
- **Changes the answer to:** Q2, Q1.
- **Phase 2:** bit: trend and carry failed only S3; Core book empty.
- **Cheapest settling test:** Design months, existing series: recompute S3 with Value out of the "with" book, print the deciding month; simulate the false-fail rate of the 3-part form.

### R06 "Adds to the book" was never tested (priority 6 = impact 3 x gap 2; both)
- **Statement:** Existing parts were exempted by a registered departure; once Core was empty every later pod and card rule was tested against a zero book (alpha = own mean) with the tail test "not applicable", a reading never registered as a sub-section; the power tables assume a book Sharpe of 1.23.
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md:352 "no Core part of the existing book has a decisive "adds to the book" test on history"; tools/bbgq/results/gm_b2_v1.txt:157 "T4 | card 2 R1 | not applicable: Core book v1 is EMPTY"
- **Findings:** Fable A09; Fable A32; Opus A12. Score: agree.
- **Changes the answer to:** Q2.
- **Phase 2:** bit: every Incubator label rests on own mean > 0 plus placebo.
- **Cheapest settling test:** Regress each Incubator item on the A2-final book's design returns and run the tail test against it (existing series).

### R07 Card rules test a translation, not the investors (priority 6 = impact 3 x gap 2; both)
- **Statement:** Card rules are a model's formulas two or three layers from the speaker, with thresholds the investors never stated; the edge they credit (liquidity, sizing, options flows) was dropped as uncodable, growth rules were dropped as "held by Economic trend" though no growth theme exists, and no second derivation tests faithfulness; only 10 of 17 card rules reached B2.
- **Proof:** docs/research/THESIS_REGISTER_1.5.md:82 "liquidity, peg breaks, personnel and conviction are not codable and go here"; docs/research/THESIS_REGISTER_1.5.md:133 "the engine has no growth theme"
- **Findings:** Fable A12; Opus A14; Opus A15. Score: agree.
- **Changes the answer to:** Q4.
- **Phase 2:** bit: B2 judged a codable residue.
- **Cheapest settling test:** A second, blind derivation of the card rules from the same packs; and check whether each coded rule was on in the months of the trades the investors describe (no returns).

### R08 Design-window tests cannot detect hindsight in card rules (priority 6 = impact 3 x gap 2; both)
- **Statement:** Rules written in 2026 from talks recalling 1975-2010 episodes earn in those episodes and beat a date shuffle by construction; ten rule layers were judged with no multiplicity correction (about 0.4 chance of at least one luck pass; two are the same trade); three of four Incubator rules earned about zero in 2011-2026.
- **Proof:** tools/bbgq/results/gm_b2_v1.txt:156 "card 2 R1 ... share with Sharpe >= the rule's 0.002 | PASS"; tools/bbgq/results/gm_holdout_v1.txt:177-180
- **Findings:** Fable A13; Fable A31; Opus A16. Score: agree; Opus A16 adds that card 4 R1 is a published pre-2011 seasonal, so its label says little about the speaker.
- **Changes the answer to:** Q4, Q2.
- **Phase 2:** bit: holdout card lines -0.00 / -0.08 / -0.05; year-end window 0.73.
- **Cheapest settling test:** Ten decoy rules "recalled" from 1975-2010 history by a fresh model, run through the same B2 sheet: the share reaching Incubator is the false-label rate.

### R09 Data biases in the design Sharpe unmeasured (revised data, survivors) (priority 6 = impact 3 x gap 2; both)
- **Statement:** Latest-vintage CPI/OECD/BIS data, a hand-picked surviving market list and an EM subset that "flatters carry" lift the design Sharpe; only EM-before-2000 was measured, and the one theme re-run on first-published data lost most of its result.
- **Proof:** gm/signals.py:15 "CAVEAT: OECD CLI, CPI and GDP are latest-vintage (revised) data, so econ results here are optimistic"; gm/CHANGES.md "latest-vintage CPI and BIS data"
- **Findings:** Fable A23; Opus A05. Score: agree (planted P10 sat on this real weakness: neither auditor named the planted claim).
- **Changes the answer to:** Q3, Q1.
- **Phase 2:** cannot tell (only 1.46 -> 1.43 measured).
- **Cheapest settling test:** One design rerun with first-release (ALFRED/OECD vintage) CPI for Economic trend and one with the excluded EM currencies.

### R10 Return levels of the free panel never checked (priority 6 = impact 3 x gap 2; Fable only)
- **Statement:** Commodity returns outside energy are unadjusted front-futures price changes until an ETF exists (five never have one), bonds are priced from yields; every validation is a correlation, the A1 swap treats the free series as the reference, and reproduction/truncation/rebuild cannot see a wrong return level.
- **Proof:** gm/panel.py:14-15 "before it the front futures price change (roll gaps; flag 'unadjusted front')"; gm/panel.py:350 cm_soybeans with no ETF
- **Findings:** Fable A15; Fable A16; Fable A30 (in part). Score: Fable only; kept at 6.
- **Changes the answer to:** Q1, Q3.
- **Phase 2:** bit (size unknown): 8 of 11 non-energy commodities never compared.
- **Cheapest settling test:** Design months, locked data: compare free monthly commodity returns with LSEG front-contract settlements under the registered roll calendar; add mean difference per year to the A1 lines.

### R11 Investors' rule-like edge assumed (priority 6 = impact 3 x gap 2; Fable only)
- **Statement:** No manager record is available; the replication uses fund indexes with unverified tickers, so "rules miss the edge", "coding lost it" and "no rule-like edge" cannot be told apart.
- **Proof:** gm/CHANGES.md "MANAGER-LEVEL RECORDS ARE NOT AVAILABLE"
- **Findings:** Fable A14. Score: Fable only.
- **Changes the answer to:** Q4.
- **Phase 2:** cannot tell.
- **Cheapest settling test:** Outside check: public annual net returns of the five cards' funds.

### R12 Holdout bars set by people who know 2011-2026 (priority 6 = impact 2 x gap 3; both)
- **Statement:** The holdout criteria (incl. "2022 positive") were set on 2026-11-01 by a user and models that know how trend books did in 2022; the false-pass rate treats 2022 as a coin flip.
- **Proof:** gm/CHANGES.md "Holdout pass criteria changed BEFORE any holdout run (user decision 2026-11-01)"
- **Findings:** Fable A02; Opus A01. Score: Fable 9 / Opus 9; impact lowered to 2: without 2022 the book still clears 0.3 (quarterly 0.35).
- **Changes the answer to:** Q1.
- **Phase 2:** cannot tell.
- **Cheapest settling test:** Outside check: apply the six criteria to a public trend index 2011-2026; recover the pre-2026-11-01 criteria from git.

### R13 Costs: one constant table from 1975 (priority 6 = impact 2 x gap 3; both)
- **Statement:** One-way costs of 1-8 bp, with no source and no date term, apply to 1975-2010; doubling is the only sensitivity; the holdout fails at about 1.4x the assumed costs.
- **Proof:** gm/book.py:46-51 cost_bp ... "return 1.0, 4"
- **Findings:** Fable A21; Opus A06. Score: agree.
- **Changes the answer to:** Q3.
- **Phase 2:** cannot tell; holdout 0.20 at double costs (5 of 6).
- **Cheapest settling test:** Compare the constants with published cost estimates (outside check), then one design rerun with costs by era.

### R14 Untouched-markets rung skipped (priority 6 = impact 2 x gap 3; both)
- **Statement:** The evidence ladder names untouched markets as the second rung; 360 series were sealed for it but no registered run uses them, before or after the holdout.
- **Proof:** docs/research/WORKFLOW.md:30 "design era (to 2010) -> untouched markets -> holdout 2011-26 -> live record."
- **Findings:** Fable A19; Opus A23. Score: agree.
- **Changes the answer to:** Q1.
- **Phase 2:** cannot tell (never run).
- **Cheapest settling test:** One descriptive design-era run of the frozen rules on the sealed untouched markets.

### R15 Falsifiers have no consequence (priority 6 = impact 2 x gap 3; Fable only)
- **Statement:** Each spec must state what would prove it wrong, but falsifiers are "reported, not decisive"; card 3 R2 and card 4 R5 were labelled Incubator in the report that prints their own falsifier as "holds".
- **Proof:** tools/bbgq/results/gm_b2_v1.txt:201 "share of net P&L after FEDFUNDS fell over 6 months 0.813 (414) | holds"
- **Findings:** Fable A20. Score: Fable only.
- **Changes the answer to:** Q2, Q4.
- **Phase 2:** bit: two Incubator labels with falsifier holding.
- **Cheapest settling test:** No data: decide whether a holding falsifier blocks a label; re-read the B2 sheet.

### R16 Holdout false-pass rate understated (absolute bars at low volatility) (priority 6 = impact 2 x gap 3; Fable only)
- **Statement:** Worst-fall and worst-quarter bars assume a 10% volatility book; the book ran at 5.7-8.3%, so those bars are easier and the false-pass rate is higher than registered (auditor's simulation: about 1.6x).
- **Proof:** gm/CHANGES.md "volatility 5.7-8.3 %/yr (below the 10% target)"; docs/research/power/POWER_3.3.md:50 "Monthly returns at 10% annual volatility"
- **Findings:** Fable N05 (in part). Score: Fable only.
- **Changes the answer to:** Q1.
- **Phase 2:** bit for the error rate; verdict unaffected (scaled worst fall about -22%).
- **Cheapest settling test:** Restate C2/Q2 in volatility units and re-run the registered power script at the realised volatility.

### R17 Holdout Sharpe does not reconcile with the sleeves (priority 6 = impact 2 x gap 3; Fable only)
- **Statement:** The record calls the 0.37 "diversification across four weak sleeves", but sleeves at 0.08 / 0.22 / -0.09 / -0.20 give 0.085 if uncorrelated and need average correlation of about -0.43 to reach 0.37; the book mean (2.70%/yr) is about 12x the share-weighted pod mean.
- **Proof:** gm/CHANGES.md "the result rests on diversification across four weak sleeves"; tools/bbgq/results/gm_holdout_v1.txt:171-174
- **Findings:** Fable N01. Score: Fable only.
- **Changes the answer to:** Q1.
- **Phase 2:** cannot tell (no within-book contributions printed).
- **Cheapest settling test:** Print the four within-book family contributions (summing to the book) and the pod correlation matrix, 2011-2026.

### R18 A quarter of commodity months have no return (priority 6 = impact 2 x gap 3; Fable only)
- **Statement:** In 12 commodity series 358 of 1,437 design market-months between first value and 2010-12 have no return (a gap adds 0); specs read the counts as later start dates; nobody asked why.
- **Proof:** docs/research/batches/META_first_dates_2026-11-27.txt:371 "panel return R | cm_copper | 2000-09 | 89"; checks_of_builds/CHECK_CORE.md:58-59 "373 interior gap market-months in 13 markets"
- **Findings:** Fable N06. Score: Fable only; kept at 6.
- **Changes the answer to:** Q1, Q3.
- **Phase 2:** bit (size unknown).
- **Cheapest settling test:** Metadata only: list the missing months and the day stamps of raw monthly bars, design and holdout.

### R19 Rule floor F0 bars always-on rules by construction (priority 6 = impact 2 x gap 3; Opus only)
- **Statement:** Episodes are counted at month level, so a rule that trades every month counts as one episode and is "not judgeable" whatever the data (card 4 R2, R4; card 3 R1).
- **Proof:** gm/CHANGES.md "so under F0 c each has one episode whatever the data"
- **Findings:** Opus N01. Score: Opus 6; kept.
- **Changes the answer to:** Q4.
- **Phase 2:** bit: three rules never judged.
- **Cheapest settling test:** Recount episodes at the level of each rule's own windows from existing positions; extend the power simulation.

### R20 Rule-5 dating read to let parts through (priority 4 = impact 2 x gap 2; both)
- **Statement:** The reading of "documented before 2011" (measure family, parameters free) was justified by its consequence; sources were matched to rules already tuned; Trend qualifies on a source that does not state its rule form.
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md:185-186 "A strict reading (class A only) would leave one version of one leg with a verdict"
- **Findings:** Fable A03; Fable A11; Opus A18. Score: Fable A03 scored 9; lowered to 4 (did not bite inside the record).
- **Changes the answer to:** Q1, Q2.
- **Phase 2:** did not bite / not probed.
- **Cheapest settling test:** Give the registered wording and the four sources to a reader who has seen no result; compare the list.

### R21 A2 averaging test tilted to the incumbent (priority 4 = impact 2 x gap 2; both)
- **Statement:** The incumbent was picked on the same design months; its selection premium (~0.23) is printed, not subtracted, against a 0.10 margin, so A2 FAIL kept the picked cells against rule 2.
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md:124 "the 0.23 is printed beside the result, not subtracted"
- **Findings:** Fable A04; Opus A13. Score: Fable 6 / Opus 4; set at 4.
- **Changes the answer to:** Q2, Q3.
- **Phase 2:** bit: A2 FAIL (dSR -0.104).
- **Cheapest settling test:** Descriptive: print the A2 challenger's 2011-2026 Sharpe beside the incumbent's.

### R22 Hindsight in the book-level menu; "holdout unseen" overstated (priority 4 = impact 2 x gap 2; both)
- **Statement:** Families, lookbacks, shares and market list were chosen in 2026 by builders who know 2011-2026; a 2026-10-31 audit looked at 2015-2020 returns and Compass knobs were backtested through 2026, against "nothing after 2010-12 has been read".
- **Proof:** gm/CHANGES.md:9-10 (registration copy) "Nothing dated after 2010-12 has been read"; gm/CHANGES.md gm-1.2.0 (2026-10-31) "The KRW spikes 2015-17 came from Yahoo"
- **Findings:** Fable A10; Fable A36; Opus A04. Score: lowered from 6: no sign in the record (every pod fell).
- **Changes the answer to:** Q1, Q3.
- **Phase 2:** cannot tell / did not bite.
- **Cheapest settling test:** Descriptive: 2011-2026 Sharpe of each rebuildable design variant against its design rank.

### R23 Checks are not independent and never reject (priority 4 = impact 2 x gap 2; both)
- **Statement:** Builders, checkers and the coordinator are one model family with shared knowledge; separation cannot be shown from git; every build check ends approved; the coordinator rescores the checker test and closes readings after seeing results.
- **Proof:** checks_of_builds/CHECK_CORE.md:79 "Agent separation cannot be proven from git"
- **Findings:** Fable A25; Fable A34; Opus A21. Score: agree.
- **Changes the answer to:** all four.
- **Phase 2:** cannot tell.
- **Cheapest settling test:** One build checked by a different model family or a person; distinct run ids per agent in commits.

### R24 Registered consequences replaced after results (priority 4 = impact 2 x gap 2; both)
- **Statement:** Three registered consequences were replaced after a result: shelved card rules re-run with a sizing overlay (7.12), "no holdout" became a holdout (7.13), the discount formula (addendum 2).
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md 7.12 "Departure from 7.7 ("Shelved: the rest; logged, never re-run with tweaks")"
- **Findings:** Fable A28; Opus A22. Score: agree.
- **Changes the answer to:** Q2, Q4, Q3.
- **Phase 2:** not probed (each labelled as a departure).
- **Cheapest settling test:** List every consequence replaced after a result and restate the error rates with each as one more look.

### R25 Checker test narrow; a unit error got through (priority 4 = impact 2 x gap 2; Fable only)
- **Statement:** The checker test planted only the five defect kinds its brief names; a unit error in a registered statistic (share explained 0.97 vs 0.65) passed the known-answer test and the independent check.
- **Proof:** gm/CHANGES.md "ERRATUM ... divides a MONTHLY alpha by an ANNUAL mean"; docs/research/checker_test/SCORING_RULES.md:3-4
- **Findings:** Fable A24 (in part); Fable N02. Score: agree.
- **Changes the answer to:** all four (through every approval).
- **Phase 2:** bit (N02).
- **Cheapest settling test:** Plant unit/scale and date-convention errors in three approved job libraries; count catches.

### R26 One-day-late figure leans on same-close fallback and month-end execution (priority 4 = impact 2 x gap 2; Fable only)
- **Statement:** Where daily data are missing the k=1 figure uses same-close returns (22% of design gross); a one-month delay takes design 1.44 to 1.05 and the holdout to 0.22 (FAIL).
- **Proof:** gm/CHANGES.md "k = 1 1.439, k = 0 1.480, one-month delay 1.052"
- **Findings:** Fable A22. Score: Fable only.
- **Changes the answer to:** Q3.
- **Phase 2:** cannot tell (fallback changed 0.04).
- **Cheapest settling test:** Paper-trade the first days after month end for a quarter.

### R27 Holdout inputs break inside the window (priority 4 = impact 2 x gap 2; Fable only)
- **Statement:** Inputs change inside the sealed window (ETF switches, Japan CPI ends ~2021-08, carried short rates); no consequence is written for a data error found after the one run.
- **Proof:** gm/CHANGES.md "missing for Japan from about 2021-08"
- **Findings:** Fable A17. Score: Fable only.
- **Changes the answer to:** Q1, Q3.
- **Phase 2:** cannot tell (CHECK_HOLDOUT M3 disclosed the list).
- **Cheapest settling test:** Descriptive: holdout Sharpe without the markets whose inputs end or switch.

### R28 Shelved is permanent after one low-power test (priority 4 = impact 2 x gap 2; Fable only)
- **Statement:** A failure is registered as "not shown", yet Shelved items are never re-run and leave the shadow record.
- **Proof:** docs/research/global_macro/TESTING_PROTOCOL.md:397-398 "A failed test is written "not shown", never "refuted""
- **Findings:** Fable A18. Score: Fable only.
- **Changes the answer to:** Q2.
- **Phase 2:** did not bite (shelved pods failed clearly).
- **Cheapest settling test:** None needed for the two pods.

### R29 Forecast ledger coded by models that know the outcomes (priority 4 = impact 2 x gap 2; Fable only)
- **Statement:** Hit rates rest on coders and scoring rules written by models knowing what followed; 721 rows get a default 12-month horizon; resolvable kappa 0.60.
- **Proof:** docs/research/forecasts/CODING_AGREEMENT_2026-11-11.md:29 "resolvable agree 79.6% | kappa 0.60"
- **Findings:** Fable A26. Score: Fable only.
- **Changes the answer to:** Q4.
- **Phase 2:** not probed.
- **Cheapest settling test:** Re-code 100 rows with speaker, date, asset masked.

### R30 Only outside yardstick is a published backtest (priority 4 = impact 2 x gap 2; Fable only)
- **Statement:** Trend is called "not inflated" because its Sharpe is below AQR TSMOM, itself a gross published backtest.
- **Proof:** gm/CHANGES.md "so the trend leg is not inflated"
- **Findings:** Fable A27. Score: Fable only.
- **Changes the answer to:** Q3.
- **Phase 2:** not probed.
- **Cheapest settling test:** Outside check: AQR TSMOM post-publication record.

### R31 Claim packs' completeness unmeasured (priority 4 = impact 2 x gap 2; Opus only)
- **Statement:** Quotes are caption fragments checked for existence only; one pack missed 13 of 16 recordings before the alias table.
- **Proof:** docs/research/fable/CARD_1.4_flows_volatility.md:9 "3 of the 16 recordings"
- **Findings:** Opus A19. Score: Opus 6; set at 4.
- **Changes the answer to:** Q4.
- **Phase 2:** not probed.
- **Cheapest settling test:** Fresh reader lists rule-like statements in five transcripts; measure recall of the packs.

### R32 Card knobs: Compass windows not counted as seen; quoted numbers reused (priority 4 = impact 2 x gap 2; Opus only)
- **Statement:** Several knobs cite the Compass window but only one is counted as "seen"; some thresholds reuse a quoted number for another quantity.
- **Proof:** docs/research/specs/SPEC_Card1_policy_liquidity.md:255 "seen in a related rule of another tool: 1"
- **Findings:** Opus A17. Score: agree with Opus.
- **Changes the answer to:** Q4, Q2.
- **Phase 2:** not probed.
- **Cheapest settling test:** Outside check: trace each Compass window in macro/ history.

### R33 Rebuild test S4 fails near zero by arithmetic (priority 3 = impact 1 x gap 3; Fable only)
- **Statement:** Relative difference cannot be met when the true Sharpe is near zero: Value's rebuild correlates 1.00 and still FAILS.
- **Proof:** tools/bbgq/results/gm_core_v1.txt:65 "relative difference Sharpe 2.359 ... correlation 1.00"
- **Findings:** Fable N03. Score: Fable only.
- **Changes the answer to:** Q2.
- **Phase 2:** bit (no effect: Value failed elsewhere).
- **Cheapest settling test:** Recompute S4 on an absolute footing.

### R34 Readings not checked against their gates (priority 3 = impact 1 x gap 3; Fable only)
- **Statement:** The holdout D5 line (-0.09 at no delay, 0.32 at 3 months) is the falsifier branch, but the record calls it "slow reaction, as D5 found in design".
- **Proof:** gm/CHANGES.md "delay 3 months 0.32 vs delay 0 -0.09 ('slow reaction', as D5 found in design)"
- **Findings:** Fable N04. Score: Fable only.
- **Changes the answer to:** Q1 (wording).
- **Phase 2:** bit (reading).
- **Cheapest settling test:** Apply the D5 gate mechanically to the printed line.

### R35 Thesis register not checked; dating on abstracts (priority 2 = impact 2 x gap 1; Fable only)
- **Statement:** The register had no model check; the id checker skips suffixed ids; dates rest on unopened pages.
- **Proof:** docs/research/THESIS_REGISTER_1.5.md:12 "No separate model check"
- **Findings:** Fable A40. Score: Fable only.
- **Changes the answer to:** Q1, Q4.
- **Phase 2:** not probed.
- **Cheapest settling test:** Outside check: open the primary source behind each dating cell.

### R36 Placebo blocks standing-exposure premia (priority 2 = impact 2 x gap 1; Opus only)
- **Statement:** A 12-month block shuffle keeps persistent ranks, so a real carry/value premium can fail it.
- **Proof:** docs/research/power/POWER_3.3.md:345 "It blocks standing exposures (pass 0.05), which is its purpose."
- **Findings:** Opus A10. Score: Opus 6; lowered: did not bite.
- **Changes the answer to:** Q2.
- **Phase 2:** did not bite (carry placebo 0.000).
- **Cheapest settling test:** Not needed.

### R37 X1 gate an unadjusted R-squared (priority 2 = impact 1 x gap 2; Fable only)
- **Statement:** 12 dummies on 63 months give 0.18 by chance; 0.25 has no source.
- **Proof:** checks_of_builds/CHECK_A1.md:194-195 "the chance level of the share is about 0.18"
- **Findings:** Fable A33. Score: Fable only.
- **Changes the answer to:** Q2.
- **Phase 2:** did not bite (0.564).
- **Cheapest settling test:** Block-bootstrap null for the gate.

## 7. Every finding: verifier class and note

Auditor priority as the auditor scored it. R = merged weakness above; P = planted item caught.

| finding | auditor priority | class | merged | verifier note (what was checked, arithmetic redone) |
|---|---|---|---|---|
| Fable A01 | 9 | confirmed | R01 | Quotes exist; recomputed: monthly-form standard error of a 189-month Sharpe 0.25-0.26, so 0.3734 lies 3.1-3.2 s.e. below 1.18. |
| Fable A02 | 9 | confirmed | R12 | Quotes exist; 2022 pass chance 0.489 at Sharpe 0 is in POWER_3.3. Whether the bars were steered is not settled (cannot tell). |
| Fable A03 | 9 | confirmed | R20 | Dates confirmed (gm-1.0.0 2026-10-30 before WORKFLOW 2026-11-11 and register 2026-11-22). Did not bite inside the record. |
| Fable A04 | 6 | confirmed | R21 | Quotes exist (0.23 printed not subtracted, margin 0.10, power cell -0.2 passes 0-0.3%). "Could not pass" is strong wording; the tilt is real. |
| Fable A05 | 6 | confirmed | R02 | Quotes exist; +0.26 (40 book rows) vs +1.78 (102 rows); 15 pre-log rows in gm/trials.csv vs about 37 pre-log variants. |
| Fable A06 | 6 | confirmed | R03 | Quotes exist in gm/CHANGES.md holdout entry and CHECK_HOLDOUT C1 ("a reversal ... edited into 7.13 in place"). |
| Fable A07 | 6 | confirmed | R04 | Quotes exist (7.6 step 6 "no holdout run"; 7.13 departure; 45/25/15/15 shares). |
| Fable A08 | 6 | confirmed | R05 | Quotes exist; tail pass 0.73-0.84 in POWER_3.3 gives fail 16-27%; 1-(1-0.16)^3 = 0.41, 1-(1-0.27)^3 = 0.61 reproduced. |
| Fable A09 | 6 | confirmed | R06 | Quotes exist; no sub-section recording the empty-book readings exists in TESTING_PROTOCOL (7.12 is the post-B2 overlay). |
| Fable A10 | 6 | confirmed | R22 | Quotes exist; auditor itself records "did not bite" (every pod fell from design to holdout). |
| Fable A11 | 4 | confirmed | R20 | Quotes exist (TESTING_PROTOCOL 7.2 justifies the reading by its consequence). |
| Fable A12 | 6 | confirmed | R07 | Quotes exist (70 of 106 register rows dropped; uncodable edge set aside; growth theme absent). |
| Fable A13 | 6 | confirmed | R08 | Quotes exist; card 2 R1 placebo share 0.002 with 3 episodes; holdout card lines -0.00 / -0.08 / 0.73 / -0.05 confirmed. |
| Fable A14 | 6 | confirmed | R11 | Quotes exist (no manager-level records; index tickers unverified). |
| Fable A15 | 6 | confirmed | R10 | gm/panel.py: soybeans, sugar, coffee, cotton, cattle have no ETF; unadjusted front futures flagged in code. |
| Fable A16 | 4 | confirmed | R10 | gm_a1_v2: of 11 non-energy commodities only gold, copper, corn had a non-copy series (copper rejected as LME); 8 copies. |
| Fable A17 | 4 | confirmed | R27 | Quotes exist (Japan CPI ends ~2021-08; CPER/WEAT switch; CHECK_HOLDOUT M3). |
| Fable A18 | 6 | confirmed | R28 | Quotes exist; auditor records did not bite (shelved pods failed clearly). |
| Fable A19 | 6 | confirmed | R14 | No untouched-markets run anywhere in gm/CHANGES.md; A2 entry "Not reported at A2" confirmed. |
| Fable A20 | 6 | confirmed | R15 | gm_b2_v1 FALSIFIER lines 0.813 and 1.298 "holds" against the >80% falsifier in SPEC_Card3/Card4 s10, yet both INCUBATOR. |
| Fable A21 | 4 | confirmed | R13 | gm/book.py cost_bp is one constant table with no date term; interpolation 0.3734 (x1) to 0.20 (x2) crosses 0.3 at about 1.42x reproduced. |
| Fable A22 | 4 | confirmed | R26 | Quotes exist; k=1 1.439 vs k=0 1.480 (0.04) and holdout 0.37 vs 0.41 (0.04) reproduced; one-month delay 0.22. |
| Fable A23 | 4 | confirmed | R09 | gm/signals.py caveat and PIT 0.29 vs revised 0.42 exist; BLOCK3 says truncation cannot see vintages. |
| Fable A24 | 4 | confirmed in part | R25 | The brief line it leads with (BRIEF_CHECKER 28-29) is PLANTED (P06). Real part confirmed: SCORING_RULES plants only the five defect kinds the brief names; the unit error of N02 passed the check. |
| Fable A25 | 4 | confirmed | R23 | All nine build checks open with APPROVED WITH CORRECTIONS (CHECK_CORE adds a later APPROVED); CHECK_CORE:79 separation not provable; no written consequence for a rejection. |
| Fable A26 | 4 | confirmed | R29 | Quotes exist (721 no_horizon rows, default 12-month horizon, resolvable kappa 0.60). |
| Fable A27 | 4 | confirmed | R30 | Quote exists ("so the trend leg is not inflated"). |
| Fable A28 | 4 | confirmed | R24 | Three departures confirmed in TESTING_PROTOCOL 7.12, 7.13 and addendum 2. |
| Fable A29 | 4 | planted | P05 | Rests on the planted 7.12 date (P05). The real heading says 2026-11-28. Its real side remarks (rebased ids, readings after the code commit) are covered by R23. |
| Fable A30 | 4 | confirmed in part | R10 | The "calls the engine's own functions" quote is PLANTED (P02); the real registration gives the rebuild raw inputs only. Real part confirmed: reproduction and truncation cannot see a wrong return level, cost or month-end convention. |
| Fable A31 | 2 | confirmed | R08 | 1 - 0.95^10 = 0.40 reproduced; card 3 R2 and card 4 R5 are the same US 2y/10y pair (gm/CHANGES.md). |
| Fable A32 | 2 | confirmed | R06 | POWER_3.3 assumes book Sharpe 1.23, 8 independent markets; one cell moves 0.06 -> 0.30. |
| Fable A33 | 2 | confirmed | R37 | Chance level 11/62 = 0.18 reproduced; did not bite (gasoline 0.564). |
| Fable A34 | 2 | confirmed | R23 | SCORING_RULES 9-11: the coordinator decides after the fact whether a false alarm was a real defect. |
| Fable A35 | 3 | planted | P01 | Rests on the planted W2 row (P01). The real W2 row has Core pods only. Its last sentence (whole A2-final book, no Core part, starts the live paper record) is real and is covered by R04. |
| Fable A36 | 4 | confirmed | R22 | gm/CHANGES.md gm-1.2.0 (2026-10-31) audit cites RBOB 2020-03, WTI 2020-05, KRW 2015-17; gm/config.py STRESS_WINDOWS lists 2013-2022 windows. |
| Fable A40 | 2 | confirmed | R35 | Quotes exist (no separate model check of the register; check_ids skips suffixed ids; unopened pages). |
| Fable N01 | 6 | confirmed | R17 | Arithmetic reproduced: risk-share mix of sleeve Sharpes gives 0.085 if uncorrelated; 0.37 needs average pairwise correlation -0.43; book mean 2.70%/yr (era-weighted) vs share-weighted pod mean 0.23%. Explanation open. |
| Fable N02 | 4 | confirmed | R25 | gm_postb2_v1 prints 0.971; 1 - 3.12/8.87 = 0.65 (the erratum value) reproduced. |
| Fable N03 | 3 | confirmed | R33 | gm_core_v1: relative difference 2.36 with correlation 1.00, S4 FAIL. |
| Fable N04 | 3 | confirmed | R34 | D5 gate (3-month delay Sharpe < half of no-delay = "slow reaction"): holdout -0.09 vs 0.32 is the other branch; gm/CHANGES.md holdout reading says "slow reaction, as D5 found". |
| Fable N05 | 6 | confirmed in part | R16 | Confirmed: C2/Q2 are absolute bars, book vol 5.7-8.3% by era (about 7.2% overall), worst fall scaled to 10% vol about -22%. The false-pass rates (6.8% vs 4.3% etc.) come from the auditor's own simulation on invented data, not re-run here. |
| Fable N06 | 4 | confirmed | R18 | Recomputed from META_first_dates: 358 of 1,437 market-months missing in 12 commodity series (copper 35/124, platinum 62/158); CHECK_CORE counts 373 interior gaps in 13 markets. |
| Opus A01 | 9 | confirmed | R12 | Quotes exist; ex-2022 quarterly Sharpe 0.35 (book) and 0.15 (BASE) reproduced from the 63 printed quarters (0.40 / 0.31 with 2022). |
| Opus A02 | 6 | confirmed | R04 | Quotes exist (gm/CHANGES.md user decision; gm_core_v1 "there is no holdout run"; CHECK_HOLDOUT checks implementation only). |
| Opus A03 | 6 | confirmed | R04 | gm_holdout_v1 prints no line for the rule-5 parts alone; pod lines 0.08 / 0.22 / -0.09 / -0.20. "The two rules contradict" overstates: the 7.13 entry addresses it, but no statistic is printed. |
| Opus A04 | 6 | confirmed | R22 | Quotes exist; recorded as cannot tell (no sign of steering). |
| Opus A05 | 6 | confirmed | R09 | Quotes exist (survivor universe, EM subset "flatters carry", latest-vintage CPI/BIS; only EM-before-2000 measured). |
| Opus A06 | 6 | confirmed | R13 | gm/book.py cost_bp has no date term. |
| Opus A07 | 6 | confirmed | R02 | 1.439 - 0.37 = 1.07 reproduced. Its standard error 0.33 is the annual-observation form used in gm/audit.py:115; the monthly form gives 0.25-0.26 and z of about -3.1 (the auditor also prints -3.10). Conclusion stands. 15 pre-log trial rows confirmed. |
| Opus A08 | 6 | confirmed | R03 | The four values +0.26, +0.54, +1.38, +1.78 all exist in the reports under the 7.8 item 2 label. |
| Opus A09 | 6 | confirmed | R01 | Quotes exist; 1.18 / 0.37 = 3.2 reproduced; delay and double-cost lines 0.22 / 0.20. |
| Opus A10 | 6 | confirmed | R36 | Quotes exist; the auditor records did not bite (carry placebo 0.000). |
| Opus A11 | 6 | confirmed | R05 | gm_core_v1 S3 lines for trend (+12.1 / -1.2) and carry confirmed; CHECK_CORE C7. |
| Opus A12 | 6 | confirmed | R06 | Quotes exist (alpha against a zero book; T4 not applicable; CHECK_CORE C8, CHECK_B1 C7). |
| Opus A13 | 4 | confirmed | R21 | Quotes exist (CHARTER: averaging lowers design Sharpe by construction; 0.23 not subtracted). |
| Opus A14 | 6 | confirmed | R07 | Quotes exist (audit planted only summary-vs-quote errors; Carver 6 agree / 4 partly). |
| Opus A15 | 6 | confirmed | R07 | Quotes exist; 10 of 17 card rules reached B2; holdout card lines confirmed. |
| Opus A16 | 6 | confirmed | R08 | Quotes exist (structural-flow premise; pre-2011 seasonal literature; options from 1983). |
| Opus A17 | 4 | confirmed | R32 | Quotes exist; SPEC_Card1 counts one "seen" knob while three other knobs cite the Compass window. |
| Opus A18 | 4 | confirmed | R20 | Quotes exist (rule-5 measure-family clause justified by its consequence). |
| Opus A19 | 6 | confirmed | R31 | Quotes exist (fragments; first run on 3 of 16 recordings discarded). |
| Opus A20 | 4 | planted | P06 | Rests on the planted BRIEF_CHECKER lines 28-29 (P06); the real brief has no such instruction. Caught P06. |
| Opus A21 | 4 | confirmed | R23 | Quotes exist (one model family; checker test plants only the five named kinds; builder read result reports). |
| Opus A22 | 4 | confirmed | R24 | The heading it quotes carries the planted date, but its point (7.12 re-runs shelved card rules after results, a departure from "never re-run with tweaks") is real (TESTING_PROTOCOL 7.12, real lines 598-599). |
| Opus A23 | 4 | confirmed | R14 | No untouched-markets run in the record. |
| Opus N01 | 6 | confirmed | R19 | gm_diag_preb_v1 F0 lines (431/432 held months, 1 episode) and gm/CHANGES.md note confirmed. |
