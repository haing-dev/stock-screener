# Robustness upgrade: design draft v0.1 (2026-11-30)

**Status: DRAFT for the user's review. Nothing here is registered, built or run.**
Written by the session lead; not yet independently checked. Once approved, each part is registered as a new
numbered sub-section of the testing rules before the run it affects (see "For the record" at the end).

- **Part A** One-off weakness check: who does what, and the instructions to the checking agents
- **Part B** The five next steps, designed
- **Part C** The five known limits and what changes for each
- **Part D** Order of work, cost, and the decisions that are yours

---

## Part A. One-off weakness check

### A1. What it is, and what it is not

- **Purpose:** find the weak points in the workflow as it stands today: assumptions nobody tested, rules that
  contradict each other, checks that could not have caught the error they were meant to catch, and steps where
  the result hung on a judgment call.
- **One time only.** It runs once, hands over one list and ends. It is not added to the workflow as a recurring
  step, and Fable gets no standing role after it.
- **Detect only.** No fixes, no redesign, no new strategies, no new backtests, and no opinion on whether the book
  is good.
- **Scope:** the macro workflow (v2.1) and its testing rules, as written and as carried out up to the
  hidden-years test.
- **Out of scope:** Parts B to D of this draft, the stock project, Macro Compass and the stock screens.

### A2. Who does what

| Role | Model and effort | Job |
|---|---|---|
| Auditor 1 | Fable, max, one run | Method and logic: test design, statistics, rules, and the chain from evidence to conclusion |
| Auditor 2 | Opus, max, one run | Works blind to auditor 1 from the same reading pack. It also covers everything Fable itself wrote (the five playbooks, the thesis notes, the charter and its earlier notes), so Fable never reviews its own work |
| Planter | Opus, high | Before the run, hides ten deliberate weaknesses in the copy the auditors read. The answer key is fingerprinted and stored first |
| Verifier | Opus, high | Afterwards, checks each finding's proof against the real files, scores the planted ones, merges the two lists and writes the two-page plain summary |
| Scripts | none | Build the reading pack, strip out results, record fingerprints |

The session lead (the chat) launches the runs. It does not see the answer key before scoring, does not edit
findings and does not write the summary.

### A3. What the auditors read

- **Phase 1, method with results hidden:**
  - the workflow document and the testing rules;
  - the registration text of every batch, with the result paragraphs removed;
  - the eleven strategy write-ups (the parts on data, sample, costs, tuned settings and "what would prove it wrong");
  - the instructions given to earlier checkers;
  - the list of rule changes made along the way;
  - the list of data sources.
- **Phase 2, the record:** opened only after the phase 1 list is saved and fingerprinted.
  - the earlier checkers' reports;
  - the defects found and when;
  - the trial log;
  - the result reports.
- **Never:** the handoff notes, chat summaries or this draft. They contain the lead's conclusions, and the point
  is that the auditors cannot simply agree with them.

### A4. Instructions to each auditor (draft, word for word)

> **Your task.** You are checking a research workflow for weaknesses. The workflow turned investor interviews
> and research papers into rule-based macro strategies, tested them on history, and ran one final test on years
> kept hidden. Find where its conclusions could be wrong because of something the workflow assumed, skipped or
> could not have detected. You are not asked whether the strategies are good, and you are not asked to fix
> anything.
>
> **This check happens once.** Nobody will ask you again, so report what you find now.
>
> **The conclusions at stake.** The workflow exists to answer four questions:
> 1. Does the combined book have a real edge?
> 2. Does a given strategy or rule add to it, or is it set aside?
> 3. How much should a backtest figure be discounted?
> 4. Do investor interviews yield usable rules?
>
> A weakness matters to the extent that it could change one of these answers.
>
> **What you may read.** Only the folder `pack/phase1`, and later `pack/phase2` when it is handed to you. Do not
> open other files and do not search the web. You are kept away from the team's own conclusions on purpose.
>
> **Phase 1: list the assumptions (results are hidden).**
> 1. List every assumption the answers depend on. An assumption is anything that must be true for a conclusion
>    to hold but was not itself shown. Look in five places: the data; the step from sources to rules; the tests
>    and statistics; how the process was run; how results are read.
> 2. For each one, quote the passage where it enters (file and line), say what breaks if it is false, and grade
>    the evidence the pack gives for it: tested directly, tested indirectly, stated without a test, or not
>    mentioned.
> 3. Look as well for:
>    - rules that contradict each other;
>    - a test that could not fail, or could not catch the error it is meant to catch;
>    - a possible outcome with no consequence written down;
>    - a number with no source;
>    - a check where the checker was told what to find;
>    - a step that grades its own work.
> 4. Score each item. Impact: 3 if one of the four answers would change, 2 if a reported number would change
>    materially, 1 otherwise. Evidence gap: 0 tested directly, 1 tested indirectly, 2 stated without a test,
>    3 not mentioned. Priority = impact x evidence gap.
> 5. Save `phase1.csv`. Phase 2 is handed to you only after that file is saved.
>
> **Phase 2: probe the top twelve (the record is opened).** For the twelve highest-priority items, use the
> record to see whether the weakness actually bit. Did a reviewer ever look at it? Did a defect of that kind
> occur? Does a reported number depend on it? You may recalculate from numbers already printed in the reports
> and run small calculations on invented data. You may not run the strategy code on market data, compute any new
> return figure, or ask for data from the PC.
>
> **Proof.** Every finding needs four things: the quoted passage with file and line; one sentence stating the
> weakness; what it would change; and the cheapest test that would settle it (name the test, do not run it). A
> finding without a quote is not a finding. If you need a fact from outside the pack, write "needs outside
> check" and name the source. Do not supply it from memory.
>
> **Do not** propose fixes or new rules, suggest strategies, or soften a finding because a rule was written down
> in advance. A short list of real weaknesses is worth more than a long list of possible ones.
>
> **Hand over.**
> - `findings.csv`, one row per finding, with these columns: id; type (data / sources to rules / tests /
>   process / reading of results); assumption; passage; what breaks; impact; evidence gap; priority; phase 2
>   result (bit / did not bite / cannot tell); cheapest decisive test; confidence (high / medium / low).
> - `notes.md`, one page at most, on anything in the pack that got in your way.
>
> **Budget.** Stop at about 1.2M tokens (Fable) or 0.9M (Opus). If you are running short, finish the proof for
> what you have instead of adding items. Report the tokens used.

The only difference between the two auditors' instructions is one line: auditor 2 is told that the playbooks,
thesis notes and charter are its own area, and auditor 1 is told to leave them out.

### A5. Planted weaknesses and scoring (fixed before the run)

- **What is planted:** ten deliberate weaknesses of the kinds the auditors are asked to find, for example two
  rules that contradict each other, a test that cannot fail, a number with no source, an outcome with no
  consequence, and a registration dated after its run. The auditors are not told.
- **Caught** means a finding quotes the planted passage or states its substance.
- **Findings on unaltered text** are checked by the verifier: the quote must exist in the real file and say what
  the finding claims. Otherwise the finding is dropped and counted as "not confirmed".
- **The bar:** at least 7 of 10 planted items caught, and no more than a third of findings not confirmed.
- **If the bar is missed,** the report is still delivered, marked "low confidence: a missing finding means
  little". The check is not run again.
- **Overlap:** the share of confirmed findings that both auditors made is reported. If they found mostly the
  same things, little is left to find. If mostly different, a lot is.

### A6. What comes out, and what happens to it

1. **A weakness register:** one table of confirmed findings, ranked by priority, each with its proof and the
   test that would settle it.
2. **A two-page plain summary** by the verifier, with the catch rate and the overlap.
3. **Follow-up tests are separate.** Each is designed and registered on its own, and only on your word.
4. **Parts B and C of this draft are revised once** to cover what the check found.

Rerun rule: only if a run dies before handing over any finding.

### A7. What the check cannot do

- It reads documents and reports. It cannot see an error in vendor data, or in code it was not shown.
- Both auditors are AI from one maker and share blind spots. Two models and planted errors reduce that; they do
  not remove it.

---

## Part B. The five next steps

### B1. Start the live monthly record

**What is recorded at each month-end**
- The positions of the book (the main candidate), the older book (the official benchmark), the book's four
  strategies one by one, and the four watch-list rules at their tested sizes.
- Each entry is written before the first trading day of the new month closes. Results are added later.
- An entry that arrives late is marked late. Nothing is ever backdated or edited: the record only grows, and
  each row carries the fingerprint of the row before it.

**What makes it robust**
- **Two engines.** A second copy of the book's code, written by a different agent from the written rules alone,
  runs every month. A difference beyond a small tolerance raises a flag. This guards against the kind of bug
  that reached late stages before (a doubled market, a mislabelled market).
- **Data repairs chosen blind to returns.**
  - UK and euro short rates follow the rule already registered: a free series of the same definition, which
    must agree with the old one within 0.25 points on the months they share.
  - The same rule is extended to the six countries whose inflation series stopped (Japan, Mexico, South Africa,
    Sweden, Norway, Switzerland).
  - No replacement is ever chosen by looking at results.
- **Monthly checks by script:** every input is fresh, positions are within limits, and the trend strategy still
  moves with a public trend-fund index (if a free source for one can be confirmed).
- **Expected range built from the hidden years.** Results are shown against the range a Sharpe of 0.37 would
  give. The flag already registered, built from the backtest years, stays and is shown beside it. This is a
  change made knowing the hidden-years result, so it goes through the change procedure in C4.
- **Tripwires that trigger a review, never an automatic change:** a fall from the peak of more than 25%, or a
  three-year result in the bottom tenth of what a Sharpe of 0.37 would give.

**Also monthly**
- The open investor forecasts in the forecast ledger are re-scored by script. This stays descriptive.
- You get one page in plain words, with the numbers filled in by script.

**What the profit record can and cannot show**

| Years of live results | Chance the record is positive if the book is as good as the hidden years | If it has no edge |
|---|---|---|
| 1 | 64% | 50% |
| 3 | 74% | 50% |
| 5 | 80% | 50% |
| 10 | 88% | 50% |

So the profit record mainly catches failure. Evidence that builds faster has to come from B2 and B3.

### B2. Build the judgment layer

**What already exists on paper:** each of the five playbooks has ten questions. Answers are probabilities at 4
and 13 weeks (one playbook also at 52), scored against simple baselines, and they never drive a trade. None of
it is built.

**Design**
- One AI analyst per playbook. Each cycle it receives its playbook and one data sheet, the same for all
  analysts, built by script and fingerprinted. It receives nothing else.
- Its answers are logged before the period starts. A script scores them when they resolve.

**What makes it robust**
1. **A control analyst.** The same model answers the same questions from the same data sheet without any
   playbook. A playbook counts as adding something only if its analyst beats the control. Otherwise we would be
   measuring the model, not the investor's method.
2. **Three runs per forecast, averaged.** The same model answers differently from run to run. The number of runs
   is fixed in advance and the spread is recorded.
3. **Questions frozen before the start,** each with a scoring rule a script can apply. Questions that need
   judgment to score (a "policy reversal", a "fat pitch") are logged but kept out of the deciding score.
4. **A power check first,** on invented forecasts: how many resolved forecasts it takes to tell a real edge from
   none. That sets the rhythm (every 4 weeks unless weekly is needed) and the first checkpoint. If no affordable
   rhythm can reach a verdict within two years, the layer runs as a record only and says so from the start.
5. **Three-way labels at checkpoints** (see C3), with the correction for judging several analysts at once.
6. **Model version logged.** A model change starts a new record. This is already registered.
7. **No Fable.** Analysts run on Opus at high effort. The monthly Fable forecast and the quarterly Fable review
   in the old workflow stay switched off.

**Why it matters for proof:** forecasts resolve far more often than monthly profits, so this is where evidence
can build within one to two years.

**Cost:** roughly 0.3M to 0.5M tokens per cycle, to be measured in a dry run before the start.

### B3. Run the book once on the 45 set-aside markets

**The markets,** named and locked away on 11 November and never used by any test:
- 11 commodities: cocoa, lean hogs, feeder cattle, Kansas wheat, soybean meal, soybean oil, aluminium, zinc,
  nickel, lead and gasoil;
- 15 emerging-market currencies;
- 19 emerging-market government bonds.

**Three stages, each closed before the next starts**
1. **Data check.** It reads dates and counts only, never returns. It produces a table showing which market has
   enough clean data for which strategy: at least 120 months, with the identity of every series confirmed.
   Damaged Bloomberg series are replaced from LSEG, as small files for you to refresh. The table is then locked.
2. **Power check** on invented data of the same shape. The pass marks are set from it and written down, with
   the chance of passing at no edge, a modest edge and a good edge. Every possible outcome gets its consequence
   in advance (see C4).
3. **One run,** under the same one-time lock as the hidden-years test. Same rules, same settings, same code;
   only the market list changes. Costs are charged at the higher rate already set for new markets (0.08% per
   trade), and the result is also shown at double that.

**How it is read**
- Three-way: supports, undecided or contradicts.
- These markets share world trends with the 61 main ones, so the evidence is not fully independent. The report
  shows how much the result moves with the main book and shows the independent part separately.
- Nothing is redesigned from it, whatever it shows.

**Honest limit:** value and economic trend need country data that may not exist for many of these markets. The
run may turn out to be mostly trend and carry. The data check will show this before anything is run.

### B4. Get the investors' data before designing any new strategy

**Rule:** no new strategy is written up until its data has passed the same data check and lock, and has a
source that keeps updating.

**Wish list** (every source to be confirmed in the data check)

| Data | The idea it serves | Likely source |
|---|---|---|
| Futures positioning: who is long and who is short | Crowding; "cut when the market stops making sense" | The US regulator's weekly reports (CFTC), free |
| Options positioning and the shape of volatility | Karsan's flow playbook | Exchange statistics from Cboe, free. Full option data is paid and may stay out of reach |
| Commodity inventories | Andurand's supply and demand balances | Weekly US oil data (EIA), exchange warehouse reports and monthly US crop reports, all free |
| Economic data as first published | The growth signal left out of economic trend; Druckenmiller's and Bridgewater's questions | The Fed's archive of first releases (ALFRED), free, already used for the playbook inputs. The reader for the OECD revision files exists in the code, switched off |
| Liquidity measures | Druckenmiller's playbook | Fed and Treasury series, free, already in the playbook inputs |

**How new data is used:** first on the analysts' data sheet (B2), where it can be judged quickly. Only after
that as rules tracked live.

### B5. Test no new ideas on history

- **The rule:** no profit figure on 1975 to 2026 history is computed for a new idea, a changed setting or a
  changed market list. The one exception is the set-aside run in B3.
- **What history may still be used for:**
  - reproducing existing results;
  - building a signal's inputs, such as averages and ranges;
  - descriptive context you ask for, labelled as such and carrying no verdict.
- **Enforced by code, not by promise.** The lock in the engine stays on. Every job declares its type, and a job
  that computes returns for an unregistered rule stops.
- **Where new ideas go:** straight into the live record, each registered with its start date. The best of many
  tracked ideas will look good by luck, so a promotion is judged against the number being tracked (see C2).
- **The cost, stated plainly:** new ideas will take a long time to prove. That is the price of not fooling
  ourselves again.

---

## Part C. The five known limits and what changes

### C1. "The pass isn't proof"

- **A confidence figure replaces the pass stamp.** It is updated at each new piece of evidence: the set-aside
  run, each forecast checkpoint, each live year. Two starting points are always shown, a neutral one and a
  sceptical one, so the figure cannot be tuned.
  - Illustration with the chances already on record: the six pass marks are passed by about 1 book in 4 with a
    modest edge and 1 in 25 with none. On that basis the hidden-years pass moves a 50% starting belief to about
    86%, and a sceptical 25% to about 67%. The exact method is fixed at registration.
- **Evidence that builds faster:** scored forecasts (B2) and unseen markets (B3).
- **Tripwires for failure** (B1), and the table of what live results can show, published up front.
- **Not solved:** the book's own profit record still needs decades to settle the question.

### C2. "History is over-used"

- History is closed for new ideas (B5).
- **The trial log continues into the live record.** Every tracked item is logged when it starts, and promotions
  are judged against the number of items tracked.
- **A house discount.** Until better evidence replaces it, any backtest figure is quoted beside the same figure
  divided by four, which is the shrink we measured here (1.44 to 0.37).
- **Not solved:** the book itself was chosen from that over-used history. Only B3 and the live record can speak
  to that.

### C3. "The tests are weak"

- **Three labels, not two:** shown, undecided, or shown not to work. "Shown not to work" requires that the range
  of the result excludes a useful effect.
- **Every result is printed with its range.**
- **No deciding test without a power check.** If a test has less than an even chance of detecting the effect
  that matters, the run is descriptive and gives no label.
- **Groups first.** Similar items are judged as a basket before they are judged one by one, for example the four
  watch-list rules together.
- **The undecided list is kept** and tracked live. It is not treated as failed.
- **Not solved:** weak evidence stays weak. It is only labelled honestly.

### C4. "Rules were bent when awkward"

1. **Every outcome has a consequence before a deciding run.** A separate agent lists every possible outcome and
   confirms each one has its consequence written down. The hidden-years problem arose because "no approved book"
   had no written path to a final test.
2. **A rule changes only if all four hold:**
   - the change is written before the affected result exists;
   - an independent referee agent, which did not propose it, has reviewed it;
   - the result under the old rule is printed beside the new one;
   - you say yes whenever it changes a deciding verdict, a pass mark or locked data.
3. **The session lead may propose a change but never approve one.**
4. **Every report shows the running count of rule changes.**
5. **Registrations go on a separate record that only grows,** so their fingerprints never change.
- **Not solved:** a rule can still be bent. Each bend becomes visible and slower.

### C5. "AI built it and AI checked it"

- **The one-off weakness check** (Part A).
- **The second engine** on the live record (B1).
- **Outside anchors:** the comparison with a public trend-fund index, and a monthly price check against LSEG
  (one small file on your PC).
- **A hand-worked example for every printed figure,** which the code must reproduce. This targets the unit error
  that reached a report.
- **A defect log:** what the defect was, when it was introduced, when and by whom it was caught, with the catch
  rate reported.
- **Optional:** a person with quant training reads the two-page weakness summary. That is your call.
- **Not solved:** every checker is still AI from one maker.

---

## Part D. Order, cost, and your decisions

### Order of work

1. You review this draft.
2. In parallel: the one-off check (Part A) and the build of the live record (B1). Live evidence only builds with
   calendar time, and B1 needs no new rule beyond the data repairs.
3. Parts B and C are revised once from the check's findings, reviewed independently, then registered.
4. Judgment layer (B2): questions, data sheet, power check, dry run, start.
5. Set-aside markets (B3): data check, power check, registration, one run.
6. Data wish list (B4), as sources are confirmed.

### Rough cost (estimates from earlier runs)

| Item | Tokens | When |
|---|---|---|
| One-off weakness check | 2.5M to 3M | once |
| Live record: build, independent check, second engine | about 2M | once |
| Live record: monthly run | scripts, plus a little for the one-page note | monthly |
| Judgment layer: build and power check | about 1M | once |
| Judgment layer: running | 0.3M to 0.5M | per cycle |
| Set-aside run: data check, power check, build, review | about 1.5M | once |

### Decisions that are yours

1. **Run the one-off check.** It lifts your pause on Fable, and your "high, not max" rule, for this one job.
2. **Switch the monthly run back on,** and accept the recurring cost of the judgment layer.
3. **Open the 45 set-aside markets once.** This cannot be undone.
4. **LSEG refreshes on your PC:** the set-aside files once, and optionally one small cross-check file a month.
5. **The optional human reader.**

---

## For the record (technical)

- **Where this would be registered:** new sub-sections of `docs/research/global_macro/TESTING_PROTOCOL.md`
  section 7 (7.14 onward), each dated and committed before the run it affects, as 7.11 requires, with matching
  entries in `gm/CHANGES.md`.
- **Registered text this draft would change:**
  - 7.10 item 1: the weekly cycle W1 to W6 becomes a monthly book record plus a forecast cycle whose rhythm is
    set by the power check;
  - 7.10 item 5: the performance band from design-era rolling 36-month means is kept and reported, and a band
    from the holdout figure is added;
  - 7.10 item 6: adds the control analyst, three runs per forecast, the power check and the third label;
  - 7.7 verdict words: adds "undecided";
  - WORKFLOW steps M and Q (Fable): stay off.
- **Registered text that stays:** 7.10 item 2 (GB and euro 3-month rates), item 3 (LSEG as a live source),
  item 4 (promotion checkpoints at 120 and 180 live months), and the analyst rule that no forecast touches the
  trade list.
- **Books:** candidate = gm-2.0.4-candidate-x1 (config 77374d7bef); benchmark = BASE gm-1.2.4; engine gm-2.2.1.
  Watch list = card 2 R1, card 3 R2, card 4 R1, card 4 R5 at their B2 sizes.
- **Set-aside list:** `tools/bbgq/untouched_markets.csv` (360 rows for 45 markets), mirrored for LSEG in
  `tools/lseg/lseg_untouched.csv`. No job has computed a return statistic on them: data checks read their
  structure only, and pre-B diagnostic C5-D2 skipped its cocoa and LME line for this reason.
- **Cost for set-aside markets:** 8 bp one way (charter D1; the engine's emerging-market currency class is also
  8 bp).
- **Chances used in C1:** TESTING_PROTOCOL 7.13 item 3 (six criteria, 190 months): 0.042 at true Sharpe 0 and
  0.253 at 0.4.
- **Table in B1:** chance = Φ(0.37 x √years).
- **Existing live plumbing:** `.github/workflows/gm.yml` (schedule paused 2026-11-02), branches `gm-record`
  (one decision month so far, 2026-09) and `gm-status`.
