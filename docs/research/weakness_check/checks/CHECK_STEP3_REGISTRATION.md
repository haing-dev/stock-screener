# CHECK_STEP3_REGISTRATION: independent check of the step 3 registration (situations history test)

Checker: separate Opus 5.5 agent (effort as set by the caller), 2026-12-07. Read-only except this file. No outcome,
return, hit rate or forecast score was computed on real data; every simulation below uses synthetic data only. The
forecast ledger was opened only to count rows by `who` and to hash the file (no hit, no outcome column read).

Scope: docs/research/monitor/MONITOR_PROTOCOL.md part 2 (2.0-2.21; registration c93244e, code + 2.21 370e191),
macro/CHANGES.md monitor-1.1.0, docs/research/monitor/TRIAL_LOG.md, SITUATIONS_DRAFT_2026-12-06.md + situations_draft.json,
plan v1.1 (3.2-3.8), TESTING_PROTOCOL 7.14, forecasts/SCORING_RULES.md, macro/monitor/situations/{spec,engine,portfolio}.py,
tools/fcast/galt_admit.py (+ scorecard.boot_ci), tools/wrdsq/lib/mon_s17.py, tools/wrdsq/build_mon_s17_inputs.py,
tools/wrdsq/jobs/mon_s17_{pull,v1,port}_v1.json, tests/monitor_situations_smoke.py.

## Verdict: APPROVED WITH CORRECTIONS

The registration is faithful to the user's three answers, the order of work keeps selection on 1975-2010 and never
re-selects on 2011+, and the engine code matches the text on every rule spot-checked. Six items must be fixed (as
registered text, before the affected step runs; all are before any outcome, so they are corrections, not rule changes
after a result, and do not count in the 2.18 rule-change count). None needs the user's decision: each keeps the user's
answer and only removes a defect.

## Must-fix (block running the named step)

**M1. The runner is not built, and its independent check is placed after the outcomes (blocks step 3 of 2.1).**
2.21 last item and build_mon_s17_inputs.py:12 say the runner that wires the real board and target series into the
engine is "the next build step". Not yet written: the target splices of 2.5 (SPY/French, XLK/French Chips+Hardw+Softw,
TLT/par bond from GS20, VWEHX, gold history, WTI, EFA/French, ...), the menu series and first-day series of 2.13 (daily
ETFs, French daily industries, DGS2/10/30 par bonds), the "other cells" loop (3/6/12 m per listed target), the yardstick
read-outs, the misses table wiring, the foreign scores of 2.10 (y10_speed, y10_12m, realyield, vol for five countries:
no code exists), the Macro Compass 5.0.2 frozen line, the MONTHLY_CSV of the S17 builder, and mon_s17.portfolio()
(mon_s17.py:617-622 is a stub that prints one line). 2.1 places the independent check at step 8, after steps 3-7, and
2.20 covers only the code that exists. Fix: register that the runner (all items above) is written and checked by a
separate agent BEFORE 2.1 step 3, with (a) a truncation test of every target and menu series (cutting at 8 dates leaves
earlier values unchanged), (b) a printed splice table (series, segment, first month) and the 120-window line start per
target, as trigger-only facts, (c) a hand-worked k = 1 month for one switch, (d) mon_s17_port_v1 written and dry-run on
the synthetic panel. Until then no step from 3 on runs.

**M2. S17's move test uses month-end execution; 2.12/2.13 make one-trading-day-late execution decisive (blocks step 5).**
mon_s17.py:346 "month-end execution here", move_series/move_portfolio (379-420) read the state at t and earn the whole
month t+1. 2.21 calls this a "clarification ... no rule above changed", but 2.12 item 2 says the move test uses "the
timing ... of 2.13", and 2.13 says "Timing (decisive, one trading day late)". S17 would then enter one Holm family
(2.12 item 3) under a more favourable timing than S01-S16. The reason given ("no daily industry returns are shipped")
is not a data limit: Kenneth French publishes 49_Industry_Portfolios_Daily (free, from 1926), which 2.13 already names
("French daily market and industries"). Fix: ship the first trading day's return of the 49 industries and of the
market and of the baseline legs with the public inputs and apply the same k = 1 formula as portfolio.run_portfolio
(k = 0 and one-month delay printed beside); or, if this is not done, re-register it explicitly as a departure in the
2.15 text (not as a clarification) with k = 0 printed for all S01-S16 beside their k = 1 figures. Preferred: the first.

**M3. Galt's input rows are not pinned (blocks step 1).** T00 lists "macro-vault ledger.csv" with no hash, no commit
and no row count; 2.14 freezes the scoring rules but not the coded rows. The rows can still be re-coded, re-extracted
or re-filtered (e.g. pools, resolvable flags) between registration and scoring, which is the one way this rule could
be gamed. Facts at this check: macro-vault a09a036, pipeline/forecasts/ledger.csv sha256
355d5debe1272a24ee584c376af14d9295a195680d77572f223ece24509a3aab, 2,102 rows, 239 with who = "John Galt" (the
registration text says "MT228, 188 dated forecasts"; the ledger column `source_id` must be used if only MT228 rows are
meant; galt_admit.py:27 filters by `who` only). Fix: record in 2.14 / T00 the macro-vault commit, the ledger hash and
the Galt row count (and whether the filter is `who` or `who` + MT228), plus the hashes of tools/fcast/score.py,
scorecard.py and galt_admit.py; galt_admit.py prints the ledger hash and stops if it differs. Any change of the coded
rows before the run then needs the rule-change procedure.

**M4. "Shown not to work" uses a percentile bootstrap that collapses with few hits (blocks step 4).** engine.boot_d
(engine.py:196-213) resamples 0/1 hits; with 0 hits (or few) the interval is zero-width, so the upper end falls below
+0.10 for outcomes that are weak evidence. Exact counts from the engine's own function (usual rate 0.25): the label
fires at 0 of 5 hits, 0 of 8, 0-1 of 10, 0-2 of 12, 0-2 of 15. Probability of "shown not to work" when the claim
truly beats chance by exactly the 10-point threshold (hit rate 0.35): n = 5: 0.12; n = 10: 0.09; n = 12: 0.15; n = 15:
0.06 (nominal for an upper end of a 90% interval: 0.05). At no edge (hit rate 0.25): 0.24 / 0.24 / 0.39 / 0.24. In the
design half this label bars a move for good (2.12 item 7, rule-change procedure only), so the error matters. Fix:
"shown not to work" = the one-sided 95% exact (Clopper-Pearson) upper bound of the hit rate, usual rate held fixed,
minus the usual rate is below +0.10 (usual 0.25: 0 of 5 gives an upper bound of 0.45 -> does not fire; 0 of 8 gives 0.31
-> fires; 0 of 10 gives 0.26 -> fires; 1 of 10 gives 0.39 -> does not; 1 of 15 gives 0.28 -> fires). Keep the episode bootstrap for the reported interval
and for "shown". Same change in mon_s17.label (cluster form: use the year-cluster bootstrap but require at least 10
counted episodes before the label can read "shown not to work"), and the same for 2.12 item 8 on live episodes.

**M5. The Galt admission interval is anti-conservative at the record lengths he can have now (blocks step 1).**
The registered decisive interval is the ledger's circular block bootstrap over start months, blocks of 12 (SCORING_RULES
5). When the resolved rows span 13-24 months (his posts run Jul 2025 - Nov 2026, most horizons 12 months), the
bootstrap draws one or two 12-month blocks that overlap almost the whole record, so the interval is far too narrow.
Simulation on synthetic rows (galt_admit.decide unchanged; 40-180 rows; true edge exactly 0: hit probability = base
rate 0.5 plus a common month shock, sd 0.25, AR(1) across months rho 0 or 0.8; 400 records per cell), share wrongly
"counted" (nominal 0.05):

| months spanned | 13 | 15 | 18 | 24 | 36 | 60 |
|---|---|---|---|---|---|---|
| rho 0 | 0.21 | 0.15 | 0.12 | 0.19 | 0.12 | 0.09 |
| rho 0.8 | 0.35 | 0.32 | 0.22 | 0.23 | 0.13 | 0.15 |

So under the rule as written, a forecaster with no edge would be "counted" roughly one time in five, not one in twenty.
That is not "decide quantitatively whether he is right" (answer 2). Fix (keeps the answer): counted only if, in
addition, (4) the resolved rows' start months span at least 36 months, and (5) the decisive interval is the 95%
one-sided bound (2.5th percentile above 0 instead of the 5th); record the simulated false-admission rate of the final
rule (rerun of the simulation described here: synthetic rows, galt_admit.decide unchanged) in 2.14 beside the rule. Consequence
for now: Galt will almost surely read "not counted (record too short)" at step 1 and S15/S16 are dropped, with the
quarterly re-score route of 2.14 kept. This was foreseeable from the dates before any score, which 2.14 should say.

**M6. Gaps in the 2.17 consequence table (blocks step 4; TESTING_PROTOCOL 7.14 item 6a).** Full list in the last
section; the rows with no written consequence are: G1 the Galt run cannot be done as registered (cache refresh fails,
ledger hash differs, script error); G2 a situation has >= 5 counted episodes by the trigger facts but fewer than 5 with a
hit line (definition mismatch, S2 below); G3 placebo cannot be formed (no offset) for a situation with >= 5 episodes; G4
S12 selected while no risk move is selected (S12 is then inert in the monitor portfolio); G5 S17 result arrives after
the 60-day "p = 1" entry and the selection was committed; G6 S17 selected and mon_s17_port_v1 fails or cannot run; G7
bridge check < 70%: does live S17's MOVE act, or only its state show?; G8 zero situations selected: the code's OOS
reading of an identical portfolio is "shown not to work" (portfolio.paired_sr_test returns ci (0, 0) for identical
series, oos_reading -> hi < 0.05), which contradicts "the page says no move passed"; it must read "not applicable";
G9 a late-admitted S15/S16 (2.14 routes) passes its own family: does it join the monitor portfolio, from when, and is the
portfolio's 2011-2026 OOS line recomputed or frozen?; G10 Holm-adjusted p exactly 0.05 / ties (code: strict < 0.05,
state it). Fix: add these rows to 2.17 with a consequence each, and fix the G8 code path.

## Should-fix (before the step that uses them; none blocks the registration)

S1. CRSP universe (mon_s17.py:32): the filter lacks `usincflg = 'Y'` (and issuertype), so non-US-incorporated common
stocks (old share code 12) enter; 2.15 registers share codes 10 and 11. The equity jobs already add usincflg
(tools/equity/wrds/eq_recall.py:709). Add it in mon_s17_pull_v1 before the pull.
S2. "Counted design-half episodes" has two definitions: engine.trigger_facts (engine.py:396) counts complete windows only;
engine.evaluate counts complete windows WITH a hit line (needs 120 completed windows of the target: gold, from its
history file start + ~11 years; non-US/EM later). Family membership (2.12 item 3, 2.8) must use one of them; the line
start is a target-only fact and can be printed with the trigger facts. Use "complete window and a line" in both.
S3. Placebo: an offset with no counted episode counts as below the actual D (2.21; engine.py:229, mon_s17.py:313). This
leans toward significance. Rare (a circular shift keeps the episodes), but the neutral rule is to drop such offsets from
numerator and denominator. Also the placebo closes grey gaps and counts re-triggers within the half only, while the
actual path counts across the half start (engine.py:258 vs 218-227); state it as a known approximation.
S4. Bridge check (mon_s17.py:529-553) ranks the top-10 Compustat series against their full history from the 1960s, but
the live SEC series is ranked only against its own readings from FY2009 (scorable after 120 readings, about 2020), with
current SIC and float-based top 10. Add a second bridge line that mimics the live ranking (readings from 2010 only,
compare 2020-2025) and state which one sets the 70% flag.
S5. Smoke test strength: line 166 is tautological (`... or wt4["us_stocks"] >= -1e-12`); line 288 accepts a NaN placebo;
no S17 planted-effect check; no hand-worked k = 1 month; no check that select() + oos_reading handle zero selected. Add.
S6. Compustat backfill (firms added with earlier years filled in, mainly before ~1980) is not point in time and is not in
2.19 (only restatements are). The CRSP-at-fiscal-year-end filter limits but does not remove it. Record it; print the
share of firm-years whose Compustat record was added later where WRDS gives it, or at least the count by decade.
S7. Expected power should be written into 2.19 (it says "power was not simulated"). From this check (synthetic):
labels - see the power section; move test - with 10 episodes of 6 months ON (14% of months), a stock mean 2 points per
month lower while ON passes Holm's first step (0.05/14) in 41% of samples and raw 0.05 in 94%; 1 point lower: 3% and
38%; with 6 episodes, 2 points: 4% and 75%. Under no effect the raw rejection rate is 0.05-0.06 (calibrated). So the most
likely selected sets are empty or one to two situations, and "zero selected" is a probable outcome, not a corner case.
S8. Deciding versions grey for most of the design half (known before outcome, should be stated plainly): S04 (vix),
S08 (skew + vix), S10 (skew) and S11 (aaii, main leg) are scorable only from about 1997-2000 (data 1987-1990 plus 120
readings). Their design half is 10-13 years; with 6-12 month claims they will likely be "too few cases", i.e. no move
from history, only by the live rule. Print with the trigger facts; nothing to change.
S9. Quarterly S17 version (reported only): CAPXY year-to-date differencing and the 4-quarter sum do not check that
quarters are consecutive (mon_s17.py:499-500); a missing quarter mixes two quarters. Drop gaps.
S10. 2.15 says the jobs "read US data 1963-2025 only"; the pull starts funda 1959 and msf 1960 (mon_s17.py:451, 471).
Align text or code (no seal issue: the equity seal is non-US and 2026).
S11. French "Average Firm Size" timing: build_mon_s17_inputs.py:115 makes weights from size x number of firms in month
t and mon_s17.move_series uses them with returns of t+1. If French dates the size at the end of t-1 (used for month t
returns), use the t+1 row. Confirm from the file header and state it.
S12. portfolio.run_portfolio (k = 1, lines 122-132) charges the first-day leg on the previous TARGET weights, not the
drifted weights held at the close; small, but state it or use w_drift.

## Notes (no change needed)

N1. Faithfulness. Answer 1: S17 added via WRDS with statistics-only jobs, live SEC source, switch and bridge stated; cap
17. Answer 2: Galt counted only by a quantitative rule fixed before scoring (subject to M3, M5). Answer 3: move decided
only on 1975-2010 by return per unit of risk (paired block bootstrap, one-sided, Holm 5%, >= 5 episodes, label not
"shown not to work"), 2011+ only reported, too-few-cases get the live rule, every situation stays on the page. Faithful.
N2. Look-ahead in the engine: none found. Lines use windows complete by m (engine.py:110-122, truncation check in the
smoke test); states read at t act from t+1 (portfolio.py:102); design-half windows crossing 2010-12 are dropped
(engine.py:181); S17 annual values usable from fiscal year end + 6 months and for at most 12 months; SICH, else CRSP
SICCD at the fiscal year end, else header SIC (marked, a look-ahead source, its share printed); P/B from July t.
N3. Nothing left to choose after results, except what M1 lists (runner details), M2 (S17 timing) and the gaps of M6.
N4. Galt's per-speaker result was not visible to the registrant: SCORECARD_2026-11-12 "Per speaker" has no Galt row
(grep), so the rule was not written in sight of his record (as far as the repo shows).
N5. WRDS policy: mon_s17_v1 prints counts, rates, intervals, p-values, episode counts by decade and by industry (counts
only), bridge shares; no company, date or industry-month row. Acceptable. Live switch stated (2.15).
N6. Holm across ten "S&P 500 falls" claims treats correlated claims as separate (2.19 says so); Holm stays valid under
dependence (conservative).
N7. Code matches text on: 65/55 states with grey, left-censoring, re-trigger rule, 25th/75th percentile lines with 120
windows, usual rate eligibility, placebo offsets h+12..N-h-12 and p formula, seed 20261207, Holm, label precedence of
2.21, move sizes 20% x min(1, 3/n), S12 stock cap, fallbacks, era costs (gold/commodities double), paired stationary
bootstrap block 12 with the centred one-sided p, OOS reading thresholds, selection rule. S17 re-implementation equals the
engine on states, counted switch-ons, windows and lines (smoke test lines 215-227).

## Power and code-behaviour checks on synthetic data (criteria 3 and 6)

Labels (engine.evaluate unchanged; synthetic target N(0.8%, 4.5%) monthly, two-leg score paths with planted ON spells
spaced > h, h = 12, design half; a planted 25% fall in the two months after a switch-on with probability pi; 150
samples per cell). "Shown" at Holm's first step = placebo p < 0.05/14 and interval above 0; at the last step = p < 0.05.

| counted episodes | planted pi | mean D | shown, Holm first step (p < 0.0036) | shown, Holm last step (p < 0.05) | shown not to work |
|---|---|---|---|---|---|
| 5 | 0 (null) | 0.00 | 0.00 | 0.03 | 0.25 |
| 5 | 0.15 | 0.09 | 0.01 | 0.05 | 0.11 |
| 5 | 0.35 | 0.22 | 0.04 | 0.17 | 0.04 |
| 5 | 0.60 | 0.44 | 0.18 | 0.53 | 0.00 |
| 8 | 0 (null) | 0.01 | 0.00 | 0.07 | 0.15 |
| 8 | 0.15 | 0.07 | 0.01 | 0.09 | 0.09 |
| 8 | 0.35 | 0.23 | 0.11 | 0.35 | 0.01 |
| 8 | 0.60 | 0.39 | 0.30 | 0.73 | 0.00 |
| 12 | 0 (null) | 0.00 | 0.00 | 0.01 | 0.23 |
| 12 | 0.15 | 0.10 | 0.01 | 0.09 | 0.06 |
| 12 | 0.35 | 0.21 | 0.14 | 0.35 | 0.01 |
| 12 | 0.60 | 0.34 | 0.41 | 0.77 | 0.00 |

Reading: (a) under no effect "shown" is rare (0-7% before Holm, 0% at Holm's first step): the false-positive side is
safe; (b) an effect that matters (hit rate 20-40 points above the usual quarter) is "shown" in only 10-40% of samples at
Holm's first step and 35-77% at its last step: with 5-15 episodes most real effects will read "undecided"; (c) "shown
not to work" fires in 15-25% of no-effect samples (fine) but also in 6-11% of samples whose true gain is at the
10-point threshold (nominal 5%), which is M4; (d) the placebo cannot go below 1/(1 + offsets) = 0.0027 at h = 12 on
the full design half, so a situation scorable only from about 2000 cannot pass Holm's first step at all (2.8 says so).
Code behaviour: an injected effect is found and a null is not, at roughly the rates the rules imply.

S17 (mon_s17.build + half_stats unchanged; 6 synthetic industries; legs AR(1); planted relative fall after switch-on):
planted (a 30-point relative fall over months 2-4 after 60% of switch-ons; 5 samples, about 10 counted episodes each):
placebo p < 0.05 and year-cluster interval above 0 in 4 of 5; null (5 samples, about 9 episodes): 0 of 5, no "shown not
to work". Small sample (the pooled placebo takes about a minute per sample on 6 industries), so this is a behaviour check,
not a rate. The pooled placebo over 49 industries will take of the order of an hour on WRDS per half and version: fine
for the job budget but worth a timing line.

Move test (portfolio.paired_sr_test unchanged): raw rejection at 0.05 with no effect 0.06 (10 episodes) and 0.05 (6):
calibrated. Power as in S7.

Galt (galt_admit.decide unchanged): see M5.

Smoke test: see the last section.

## 2.17: every outcome class and its written consequence

| # | Step | Outcome class | Written consequence | Status |
|---|---|---|---|---|
| 1 | Galt | counted | S15, S16 admitted and tested in the main family | covered |
| 2 | Galt | not counted: < 20 rows / < 6 months / no interval / interval not above 0 | S15, S16 dropped before the history test; near-miss list; 2.14 routes | covered |
| 3 | Galt | run impossible as registered (cache refresh fails, ledger hash differs, script error) | none | GAP G1 |
| 4 | Galt | later re-score counted, or new second investor, after selection | own family, move on 1975-2010 | partly: portfolio entry and OOS line not stated (G9) |
| 5 | Board re-check | fails / passes | waits / proceeds | covered |
| 6 | Trigger facts | < 5 counted design episodes; never scorable in a half | too few cases / not scorable; no move; live rule | covered |
| 7 | Trigger facts vs read-out | >= 5 by trigger facts but < 5 with a hit line | none (two definitions) | GAP G2 |
| 8 | Labels (each situation, design half) | shown; undecided | eligible if the move test passes | covered |
| 9 | Labels | shown not to work | no move, rule-change only | covered (but see M4) |
| 10 | Labels | shown and shown-not-to-work both hold | shown, with a note (2.21) | covered |
| 11 | Labels | placebo not computable with >= 5 episodes | none (code: p NaN -> Holm 1) | GAP G3 |
| 12 | Labels (second half), any | reported; non-selected marked "no move" | covered |
| 13 | Move test | Holm p < 0.05, label ok, >= 5 episodes | selected | covered |
| 14 | Move test | otherwise (incl. move never on in 1975-2010: p = 1) | no move; live rule unless shown not to work | covered |
| 15 | S12 | selected with >= 1 risk move selected | acts in the combined portfolio | covered (implicit) |
| 16 | S12 | selected with no risk move selected | none (inert) | GAP G4 |
| 17 | S17 job | succeeds | joins the family | covered |
| 18 | S17 job | fails, < 60 days / >= 60 days | step 6 waits / p = 1 | covered |
| 19 | S17 job | result after the 60-day p = 1 selection | none | GAP G5 |
| 20 | S17 | selected | mon_s17_port_v1 builds the portfolio | covered, but the job is a stub (M1) |
| 21 | S17 | selected and port job fails | none | GAP G6 |
| 22 | S17 | not selected / too few cases | no move; record shown | covered |
| 23 | Bridge | >= 70% / < 70% | normal / flag "live source not validated", still shown | partly: whether the live move acts is not stated (G7) |
| 24 | Selection | zero selected | monitor portfolio = baseline; page says no move passed | covered in text; code reads "shown not to work" (G8) |
| 25 | Selection | one or more selected | monitor portfolio built; 1975-2010 labelled in-sample | covered |
| 26 | Holm | p exactly 0.05 / ties | not stated (code: strict <) | GAP G10 (minor) |
| 27 | OOS | portfolio shown / undecided / shown not to work | reported; moves stay; change only by procedure | covered |
| 28 | OOS | a selected situation shown not to work on 2011+ | flagged; move stays | covered |
| 29 | OOS | a selected situation too few / not scorable on 2011+ | not stated | minor gap (report as such) |
| 30 | Live rule | January review passes / fails; selected one later "shown not to work" live | 2.12 items 7-8 | covered (in 2.12, not in the table: add a pointer) |
| 31 | Outside checks, behaving line | any | reported only | covered |

Combination classes checked: Galt {counted, not} x each situation's design label {too few, not scorable, shown,
undecided, shown not to work} x {selected, not} x S17 {selected, not, late, failed} x {zero selected, >= 1}. Every
combination maps to rows 1-31; the combinations without a consequence are exactly those involving G1-G10.

## Run of the tests (criterion 8)

`python3 tests/run_tests.py` at 370e191 (after `git pull --rebase`, tree clean): **ALL TESTS PASSED**, including
`SITUATIONS SMOKE OK`. The smoke test's weak spots are listed in S5.
