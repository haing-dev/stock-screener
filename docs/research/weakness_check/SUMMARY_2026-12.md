# One-off weakness check: summary (December 2026)

Full register: `WEAKNESS_REGISTER_2026-12.md` (37 weaknesses, each with proof). Run record: `PLAN.md`.

## What was done

- **The auditors.** Two AI auditors (Fable and Opus, both at maximum effort) worked separately. Each read the
  workflow's method documents with the results hidden, listed the assumptions the conclusions depend on, and then
  checked its most important ones against the record of results and earlier reviews.
- **The hidden test of the auditors.** Before they started, a third agent hid ten deliberate weaknesses in their copy,
  so we could measure how much they miss.
- **The verifier.** A fourth agent checked every finding against the real files and scored the hidden ones.
- **What the check did not do.** Nothing was fixed, and no new backtest or return figure was computed.

## How much to trust it

- **Everything reported is real.** All 67 findings checked out against the real files (525 quotes), and none was
  rejected.
- **But the list is a floor, not a full count.** The auditors caught only 4 of the 10 hidden weaknesses: Fable 4,
  Opus 1. The bar was 7. All six misses sat inside single strategy write-ups and supporting briefs, so that is where
  unfound problems are most likely.
- **Limits:**
  - Both auditors had the project's handoff notes loaded automatically, and those notes summarise the results.
    That probably pulled their attention toward how results were judged and away from the details of the strategy
    write-ups.
  - Every agent was AI from one maker.
  - There was only one verifier.

## The weaknesses that matter most

1. **The expected return is set far too high (R01, R02, R03).**
   - After the pass, the workflow still plans on a return per unit of risk of 1.18. The hidden years showed 0.37,
     about three standard errors lower, which is too far to be luck.
   - The discount for luck (0.26) counts only part of the versions that were tried. The discount formula was also
     switched after earlier results were known, which turned an expected figure of 0.00 into 1.18.
   - *Changes:* how much to discount a backtest.
2. **The one hidden-years test was spent outside the plan (R04, R05).**
   - Under the rules, no strategy had qualified for the official book, so no final test should have run. That
     happened because a strict "bad month" rule with unsourced margins rejected trend: trend's single worst month
     was 1.2 points worse, even though its worst overall fall was 12 points smaller.
   - We then tested the full book as fitted, including parts the rules exclude. Trend alone earned almost nothing in
     the hidden years (0.08).
   - *Changes:* whether the book has a real edge.
3. **"Does it add to the book?" was never tested (R06).** With the official book empty, every later strategy and
   investor rule was judged only on whether it made money on its own.
   - *Changes:* whether each strategy adds.
4. **The investor rules test the AI's translation, not the investors (R07, R08, R11).**
   - Thresholds the investors never gave were filled in.
   - The edge they described (judgment, sizing) was dropped as impossible to code.
   - The tests on 1975–2010 cannot detect hindsight in rules built from remembered episodes.
   - Three of the four watch-list rules earned about nothing in 2011–2026.
   - *Changes:* whether interviews yield usable rules.
5. **Data was never checked against an outside source (R09, R10, R18).**
   - Economic data is the revised version, not what was known at the time.
   - The free price returns were never compared with another source.
   - A quarter of the months in twelve commodity series have no returns.
   - *Changes:* the size of every historical figure.
6. **Costs are one fixed table back to 1975 (R13).** The hidden-years pass would fail at about 1.4 times the assumed
   costs.
7. **The set-aside markets test was skipped (R14),** and two watch-list rules stayed on the list although their own
   "this would prove it wrong" test was met (R15).

## What the check could not see

- Errors in vendor data.
- Errors in code the auditors were not shown.
- Anything in the six areas where hidden weaknesses went unfound.

## In plain terms

The reviewers were careful, and everything they reported is real. But they found fewer than half of the flaws we
hid, so there are almost certainly more. The main lessons:

- The workflow still expects far more than the evidence shows. Today's evidence supports a modest edge, about 0.3
  to 0.4, not 1.2.
- The one test on unseen years was used outside the plan, so its pass is weaker than it looks.
- The investor-rule results say more about how the AI translated the interviews than about the investors.
- Most of the open questions can be settled cheaply, from numbers we already have.
