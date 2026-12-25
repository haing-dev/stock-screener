# Referee's note: closing OPEN-W (yearly weight rule) and OPEN-R (reading rule)

Independent referee, 2026-12-25 (UTC). I read the brief, the registration (v1.3), the study's spec, the change log
and the earlier referee's note first, wrote down what sections 7, 8, 11, 12 and 16 demand of the two rules, and
read the lead's proposal and simulation last. I worked only in /tmp/wr_referee. I wrote none of those files.

What I could not check from this folder, and take as stated by the lead: that the study's result file has not been
staged, opened or read by anyone who had a hand in these rules; the time the report job was queued. For my own
part: I have seen no figure of the forward purchase study.

Input hashes (sha256, first 12): proposal 5254620d318d, registration 30bef180fea8, study spec 57d374610dad,
change log 6e21b20d1aa0, earlier referee's note db696dbcda38, lead's simulation 572f8872638a and its output
16b28bb3873f. My own scripts and their outputs are in /tmp/wr_referee/scratch (list at the end of section 4).

## Verdict

**APPROVED WITH CORRECTIONS.** Both open items may be closed now, with the text at the end of this note and not
with the proposal's own wording. The frame of the proposal stands: one weight rule that tilts the four family
weights around their starting values, two deciding comparisons that must agree before a desk is called ahead or
behind, labels that move nothing. Eleven corrections. Two of them change a device, not only its wording (M2, M3).

- **M1. Timing on the record.** Queuing the report before the rules were registered breaks neither 16.10 nor
  section 12, which both say "read". The count stays 1. But "not read" cannot be proved, so the text and the row
  say what happened, on whose word it rests and which times are kept.
- **M2. Size groups of 8, not size thirds.** Thirds do not keep the lean to the largest companies apart from
  skill. In my simulation a book with no skill whose purchase count leans to the ten largest companies, in years
  when those ten run, is called ahead in 14 to 28% of ten-year records with thirds and in 1 to 3% with groups of 8.
- **M3. Random books keep one fixed random number per company.** A fresh deal at every scan, as proposed, makes
  random books that do not behave like the real book: they trade four to five times as much and, through the
  keep rule, pile up the companies of the best-scored size groups. In my runs with giants and fine groups a
  no-skill book then stands in the bottom twentieth at 8 to 14% of the later readings. Fixed numbers do not.
- **M4. The seed is fixed by rule and the random books are sealed at each scan.** As proposed, nothing stops a
  second draw after the returns are known.
- **M5. Two things are both called "the figures-only shadow".** Section 7's shadow book (the portfolio rule run on
  the figures family) and section 9's shadow judge (a Sonnet seat) are named apart: "figures book" and "shadow
  judges".
- **M6. The judgment measure is made exact, and its lean is said.** Which months count, how "better" is chosen,
  what "the same costs" means for a difference, which series the correlations use. Choosing the better shadow
  judge after the fact costs a no-skill judge about half a point of ten. That is acceptable and must be written
  down; "margin zero" alone hides it.
- **M7. The weight calculation is made determinate.** Which returns an update reads and from which scan its
  weights hold; a count of months per family in place of one T; pairs with too few common months; one family or
  none in the calculation; how "the others share the rest"; the floor; ties in the rounding; one set of weights
  for all desks; section 5's pass-on rules applied afterwards.
- **M8. The t of comparison B.** The text said "one lag", the lead's code used the plain t. With one lag and 12
  months a difference with no drift passes 2.0 in 5.3% of runs, not 3.5%. Registered form: the larger of the two
  standard errors (3.3%).
- **M9. Labels on both sides, and a review that can see a failing figures family.** A fourth label mirrors
  "ahead of chance". The sceptic's review is set off by two readings in a row in the bottom twentieth of the
  random books, whatever comparison B says. As proposed, a desk whose figures family fails for ten years would be
  reviewed in under 5% of cases, because the book and the figures book then fail together.
- **M10. The stated rates are replaced by rates that hold.** Section 4 lists which of the proposal's figures
  fail under which condition. The registered text carries the corrected ones, with the conditions.
- **M11. Small edits that go with it.** Title to v1.4; the two rows of section 13 marked closed; three needs
  handed to OPEN-L (the size group of every company at every scan, the seed rule, the hash of the random books).

## 1. Timing: the report was queued before the rules were registered

**The texts.** Section 12 counts the closing of an open item "after the forward purchase study's report has been
read where the item touches purchases". 16.10: "They are to be closed before the forward purchase study's report
is read. If the report is read first, closing them is a counted change and needs a referee's note." Both say
"read". Neither says "queued", "run" or "exists".

**Ruling.** Queuing the job, and the file coming into being, do not break 16.10 or section 12. If the file is
unread when the approved text is committed, closing the two items is not a change after a result. The running
count stays 1. No user's yes is needed. She should be told, in one plain sentence, that the report was already
running when the rules were written.

**What is lost.** For v1.3 the earlier referee asked for a commit "before the study's report exists or is read",
and 16.9 could say "existed". "Exists" can be checked against a file's time. "Read" cannot. From here on the
claim rests on the lead's word plus three times. That is weaker evidence than the system has had so far, and the
record has to say so instead of using the old formula. Both rules touch purchases: the simulation was run for a
start at 40 and at 10, the floor of 5 and the limits matter differently for the two, and the size device exists
because of the purchase count. A lead who knew which start the study gives could lean a constant. I have no sign
that this happened. The proposal's constants do not favour either start in any way I can find.

**What the record must say** (it is in 17.0 and in the CHANGES row below):
1. The job was queued on 2026-12-25 01:54 UTC, before the rules were written, and why.
2. The result file may have existed when sections 17 and 18 were committed.
3. It had not been staged, opened or read by the lead or any agent; no figure was known to the lead or the
   referee. This rests on the lead's statement.
4. Kept as the only checks: the commit's time, the file's own time, the time and sha256 at its first staging.
   They go into the study's result note.
5. Until the commit, nothing that can carry a line of the report is staged: not the result file, not the
   runner's status file or log. If the status file has been staged since 01:54 UTC, the row says so and says
   what it showed.
   Added after this note was first handed over (REFEREE_ADDENDUM.md): the lead reports that the status file was
   staged twice after the queuing and read "running eq_wf_v1 since 2026-12-24 19:01" and "idle, last check
   2026-12-24 19:20". That is a state line, not a line of the report. The ruling stands. 17.0 and the row below
   now say it; from here to the commit no file of the runner is staged at all.

**If it goes wrong.** If any line of the report reaches the lead or an agent before the commit: the closing
counts (2), the row says what was seen, this note serves as the referee's note only if the text below is pasted
unchanged, and the user's yes is needed, because a reading rule would then be set with the outcome in reach.

**My corrections do not count either.** They are made before the report is read, by someone who has not seen it.

## 2. OPEN-W against section 8

| Demand of section 8 | Proposal | Ruling |
|---|---|---|
| ledger data only | W2, W4 | Met, once the ledger keeps each company's size group at each scan (M11). Plain books are recomputed from family scores and returns that the ledger holds. |
| pool across desks | W4: mean over desks, month by month | Met. See below. |
| performance shrunk by half toward the pooled value | W5 | Met. See below. |
| correlations shrunk by three quarters toward the pooled value | W5 | Met. |
| costs off after shrinking | W5 | Met. |
| never delete a signal | W6, floor of 5 | Met, and more: no status changes at all. |
| judgment against its shadows: measure and margin | W3 | Met in substance, not in the wording (M5, M6). |
| simulated on no-skill data | W7 | Met for the four-family arithmetic. Not met for W3, for whole points and for families that stand outside: the lead's code does none of these. I ran them (section 4). |
| first update January 2028; nothing promoted or demoted outside the rule | W1, W6 | Met. |

**"Pool across desks" as a mean over desks.** Fair. The other reading (one set of weights per desk, each shrunk
toward the all-desk value) needs several desks with long records, which do not exist, and it would let a desk's
own noise move its own weights. One pooled series and one set of weights for all desks is the more careful
reading. The text must say that the weights hold for every desk, also for one that starts later (M7).

**"The pooled value" as the mean over families, and as the mean of all pairs.** Fair, and the only reading under
which the shrinking does anything: with one pooled series per family there is no per-desk estimate left to
shrink toward a cross-desk value. Said plainly so that nobody is misled: because the rule then takes each
family's distance from the family mean, shrinking by half is the same as halving the slope. The real size of the
response is set by the slope 0.3, of which the registration says nothing. What the half does do is fix the weight
of costs against performance: costs are not halved, so a known cost counts twice as much as an estimated gain.

**"Costs off after shrinking".** Fair. One thing follows that the proposal does not say: z multiplies the whole
distance, costs included, by the square root of the years. A family whose plain book simply costs more loses
weight every year with no evidence about its performance (section 4, row "costly family"). The direction is
right, since costs are known. The text says it.

**The judgment measure (the lead's question 3).** A difference to the better shadow judge with margin zero is
the right intention. My runs: a judge that copies a truly good figures-only shadow judge earns nothing under
"better of the two" (10.5 points after ten years, against 10.5 for a judge with no yardstick and no skill), and
earns weight under an average of the two (12.1). So an average, which would remove the lean, fails the purpose.
The lean of "better of the two" is small and steady: a no-skill judgment family ends at about 9.5 to 10.1 points
where it would otherwise end at 10.1 to 10.7; in the first year its weight is below 10 in 51% of runs and above
in 26%. It punishes the judge a little. The registration's tone about judgment allows that. It has to be written.

**Is the rule fully determined by the proposal's text?** No. Each gap is closed in section 17 below.
- Ties: plain-book ties had one rule (larger company first); equal market values had none; equal remainders in
  the rounding had none.
- Missing months: "T is the number of months with a figure for at least two families" is used for every family,
  whatever its own months. A family with 12 months and one with 60 would both be scaled by the same T. Replaced
  by each family's own count; pairs need 12 common months.
- A family that cannot be computed: has no plain book, so no figure; with fewer than 12 figures it stands
  outside. "The others share the rest" is spelled out. With one family in the calculation nothing moves.
- A missing shadow judge: no judgment figure for that desk and month.
- One desk or several: the mean over the desks that have a figure.
- A desk that starts mid-year: adds its months from its first one; takes the weights in force.
- "After the December scan's returns are in the ledger": could mean the return that ends at the December scan
  or the one that starts there. Fixed: returns that end at or before the December scan; weights from the January
  scan.
- Traded value of a plain book: now defined.
- Section 5's pass-on: the rule gives family weights; "cannot be computed" and "empty" then apply scan by scan.

## 3. OPEN-R against sections 7, 11 and 16.6

**No label in the first 12 months (section 11).** Met (R1). Made exact: 12 monthly returns that end at or before
the December scan.

**The two deciding comparisons (section 7).** Comparison A is section 7's "1,000 books built by the same rule
from random scores". Dealing the real scores out inside size groups is a fair completion of "random scores":
16.6 asks the reading rule to say how the size lean is kept out, and this is where it has to happen. It is not a
change of section 7. Comparison B is section 7's "shadow built by the same rule from figures only". Two findings
changed the device (M2, M3); they are in section 4.

**What holds when they disagree.** The proposal's table is complete: any pair of results gets exactly one label,
and a desk is called ahead or behind only when both comparisons say so. Accepted. Two defects. The second label
reads "figures alone did as well" also when the figures book did significantly better (in my run with truly good
figures and noise beside them the book stood in the top twentieth of the random books at 20 to 55% of readings,
and its t against the figures book was at or below -2.0 at some reading in 29% of records). And the table names
the upper disagreement but not the lower one. Both fixed (M9).

**What a label does.** Nothing, and only the weight rule moves weights. Accepted. It is the main reason the
rates below are tolerable.

**The size lean (16.6).** Not met by thirds; see 4.5 (b). Met by groups
of 8 to the extent a simulation can show. The registered text says what is left: a lean inside a group of 8.

**Anything left that can be built two ways?** In the proposal: the size of each third when the desk is not a
multiple of three, and "the larger SEC company number goes down"; whether a random book keeps its number from
scan to scan; whether the 1,000 books are the same books at every reading; the seed; "total return"; the t
("one lag allowed for" has several forms); the label when the book and the figures book are the same book; which
"shadow". In the text below: nothing that I can find. Two things are left to OPEN-L by name: the exact form of
the seed, and how a company without a return in the Triage files is treated (as the book treats it).

## 4. The numbers

### 4.1 Does the lead's code simulate the rule as written?

I re-ran sim/open_wr_sim.py: the output is identical to the file given, line for line.

| Part of the text | In the code? |
|---|---|
| W5 arithmetic (q, half, costs, three quarters, z, G, floor) | Yes. My own function, written from the text to register, gives the same weights as the lead's function rounded to whole points, on 500 random cases in which every family has every month. |
| whole points by largest remainders | No. The code leaves fractions. |
| W3, judgment minus the better shadow | No. Judgment is a fourth series like the others. |
| families with fewer than 12 months; T | No. Every family has every month. |
| R2, random books: real scores dealt inside size thirds, each run through the portfolio rule | No. 1,000 independent normal series that share nothing with the book. This assumes what has to be shown: that a no-skill book is one more draw from the random books. |
| R3, the t "with one lag", "after costs" | No. Plain t, no costs. |
| the size-matched line | No. |

So W7 is a fair simulation of the arithmetic, and R6 is a simulation of two independent tests, not of the rule.

### 4.2 The weight rule: the stated rates and my probes

4,000 runs each, whole points, slope 0.3 (scratch/ref_w.py, ref_w2.py).

| Statement in W7 | Holds? |
|---|---|
| a 40-point family stays between 33 and 49 in 90% of years, at every length of record | Yes: 33-49 after one year, 34-48 later. |
| it leaves the band of a quarter in 2 to 4% of years | Yes for independent months: 1.8 to 3.1% in whole points (2.4 to 4.0% in fractions). |
| a 10-point family: 7.6 to 13.8; band left in about 17% | Yes: 7 to 14 in whole points; 16.5 to 19.4%. |
| +0.5 a year: 43, 44, 45, 47, 48 after 1, 3, 5, 10, 15 years | Yes: 42.7, 44.2, 45.1, 46.9, 48.2. |
| slope 0.3 is the largest of the three that keeps the 40-point figure under 5% | Yes on independent months. Not when months run in streaks (next table). |

| Probe | Result for a family that starts at 40 (band of a quarter left, share of years) |
|---|---|
| fat tails (Student t, 3 degrees of freedom) | 1.5 to 3.1%. Holds. |
| volatility that wanders | 1.7 to 2.9%. Holds. |
| families correlated 0.85 / not at all | 0.0 to 0.1% / 1.9 to 3.7%. Holds. |
| monthly figures autocorrelated 0.2 | 4.9 to 7.9%. **Fails the 5% the slope was chosen by**, in the first three years. |
| autocorrelated 0.4 | 10.5 to 15.3%. Fails. |
| fat tails, 0.2 and wandering volatility together | 4.5 to 6.9%; for a 10-point purchases family 25 to 28% (against 17%). |
| record of 12 months | 3.1%. Holds. |
| start 10/70/10/10 | purchases 7-14; a quarter left in 16.5 to 19.4%; moved by 5 points or more in 2 to 3%. As stated. |
| costly family (its plain book costs 0.50 a year in the units of q, the others 0.05), no skill anywhere | 40 falls to 37, 35, 33, 30, 28 after 1, 3, 5, 10, 15 years; 10 falls to 9, 8, 8, 7, 6. Not in W7. |
| judgment against the better shadow judge, no skill anywhere | mean 9.5 after one year, 10.0 after ten; without a yardstick 10.1 and 10.5. Not in W7. |
| judgment with 12 months, the others with 60 or 120 | judgment 7-14, the others unchanged. Works with a count per family. |
| families outside the calculation | keep their start exactly; the rest behave as above. |

One more number that W7 leaves out and a reader should have: with no skill anywhere, a 40-point family stands 5
points or more from 40 in about a third of all years (32 to 35%), and that never dies down with a longer record.
This is by construction: z is a distance in standard errors, so chance moves the weights as much after fifteen
years as after one. It costs nothing in expectation and one rebalance a year. It is a property to know, not a fault.

### 4.3 The reading rule: comparison B alone

40,000 runs, a monthly difference with no drift (scratch/ref_r2.py, ref_r3.py). Share with t at or above 2.0:

| Form of the t | first reading (12 months) | tenth reading | at one or more of ten readings |
|---|---|---|---|
| plain (the lead's code) | 3.5% | 2.4% | 10.7% |
| one lag (the proposal's text) | 5.3% | 2.6% | 13.1% |
| larger of the two standard errors (registered below) | 3.3% | 2.3% | 10.2% |
| registered form, months autocorrelated 0.2 | 6.0% | 4.1% | 16.9% |
| registered form, 0.4 | 10.1% | 6.7% | 25.0% |
| registered form, fat tails / wandering volatility | 2.9% / 3.4% | 2.1% / 2.2% | 9.4% / 9.9% |

Comparison B alone, looked at once a year for ten years, passes about 1 no-skill record in 10. That is the
ceiling for the label "ahead" whenever comparison A does not bind.

### 4.4 The reading rule: the labels on the lead's kind of data

The lead's set-up (independent series), with the registered t. 4,000 runs, 1,000 random books.

| Case | "ahead" at reading 1 | at one or more of ten | "behind" at one or more of ten |
|---|---|---|---|
| no skill; book and figures book correlated 0.0 / 0.3 / 0.6 / 0.8 / 0.95 | 1.2 / 0.9 / 0.6 / 0.4 / 0.2% | 5.3 / 4.2 / 2.8 / 2.0 / 1.3% | 5.5 / 4.1 / 3.0 / 2.4 / 1.6% |
| no skill, fat tails (0.6) | 0.4% | 2.4% | 2.1% |
| no skill, months autocorrelated 0.2 (0.6) | 1.4% | 6.2% | 6.5% |
| figures truly good (0.5 / 1.0 / 1.5 a year against chance), nothing added | 1.2 / 2.0 / 2.9% | 6.6 / 8.6 / 9.9% | under 1% |
| skill 0.5 against chance and 0.3 against the figures book | 1.8% | 19.9% | 0.3% |
| skill 0.7 and 0.5 / 1.0 and 0.7 | 3.2 / 5.8% | 40.4 / 66.0% | 0.1% |

Against R6: "2.4 to 4.2% (0.5 to 1.0% at the first reading)" reproduces with the lead's plain t and holds for
correlations of 0.3 to 0.8. With the t as the proposal's own text had it, it is 2.3 to 4.8% and 0.5 to 1.2%.
It **fails** in three conditions: a book little like its figures book (5.3% at correlation zero); months that
run in streaks (6.2%); and, most important, figures that are truly good with nothing added, where comparison A
passes almost always and the rate climbs to the 10% of comparison B alone. The proposal gives 6.8% for this case
at one strength of the figures; that is not the top. "Behind in about 2.6%" holds at 0.6. The power figures hold
(21, 43, 68% against my 20, 40, 66%). "About three times the single figure for three desks" holds.

### 4.5 The reading rule as written, on an invented desk

This is the simulation the proposal lacks (scratch/ref_r.py, ref_r_b.py, ref_r_c.py, ref_r_e.py). A desk of 169
companies, ten years. Four family scores with their own persistence, the purchases score in count form with 43%
zeros; the combiner; the portfolio rule of section 7 with the keep rule, the weights by score over volatility
and the 5% cap; the figures book by the same rule; 200 random books of each kind (not 1,000, to keep the run
short: a place moves in steps of 0.005); the size-matched line; costs; yearly readings. Returns never depend on a
score unless a row says so. 250 to 400 runs a row, so a rate of 5% carries about one point of sampling error
either way and small differences mean nothing.

**(a) The proposal as written (thirds, a fresh deal at every scan).**

| World (no skill) | place 0.95 or higher at a reading | "ahead" at one or more of ten | B alone, same |
|---|---|---|---|
| plain: equal volatility, normal returns | 6 to 8% | 5.0% | 14.5% |
| unequal volatility, fat tails | 5 to 6% | 4.0% | 9.2% |
| a style that moves prices with no drift; the figures lean on it | 8.5 to 11% | 2.2% | 10.0% |
| same, start 10/70/10/10 | 10.5 to 14% | 2.5% | 13.8% |
| a size effect with no drift; purchases lean to size (rank correlation 0.6) | 3.5 to 5.5% | 5.0% | 13.2% |
| a steady size premium across the desk; purchases lean to size | 5 to 6% | 3.8% | 16.2% (33.5% without the size-matched line) |
| companies with lasting drifts of their own | 5 to 6.5% | 5.2% | 13.2% |
| figures truly good (about 4.7% a year), the rest noise, start 40/40/10/10 | 20 to 55% | 3.0% | 5.5% (t at or below -2.0: 29%) |
| same, start 10/70/10/10 | 26 to 76% | 7.5% | 10.8% |

The rows of (a) use the proposal's one-lag t; the tables of (b) and (c) use the registered t, except the two
runs of (b) that come from this first form.

Read: where the scores lean on nothing that moved prices, the lead's assumption holds and "ahead" comes out at 4
to 5%. Where the figures lean on a style, the book stands in a tail of the random books about twice as often as 1
in 20 by the luck of that style alone, in both tails. Comparison B then does the work, and "ahead" stays at 2 to
5%. So "ahead of chance" by itself is a weak statement, and the label that carries it is printed far more often
than "one in twenty" suggests: 16 to 21% of no-skill records at one or more of ten readings in the plain worlds,
28 to 34% with a style.

**(b) The lean to the largest companies.** Worlds in which the ten largest companies earn more than the rest and
the purchase count leans to size. No skill anywhere.

| World | Device | book minus figures book, a year | B alone at one or more of ten | "ahead" at one or more of ten |
|---|---|---|---|---|
| ten largest +0.8% a month, lean 0.6 | thirds | +0.7% | 17 to 21% | about 7% (two runs) |
| ten largest +2% a month, lean 0.8 | thirds | +1.9 to +2.2% | 36 to 45% | 14 to 28% (three runs of 250) |
| same | groups of 8 | -0.05 to +0.03% | 9 to 11% | 1 to 3% |

A premium of 2% a month for ten companies over ten years is strong on purpose. The point is the direction and
that it does not fade: with thirds the excess of the book over the figures book is the giants' premium, not
skill, and both comparisons read it as skill. The rehearsal already showed nine desk companies with twenty or
more specialist buyers. On a technology desk this is the main case, not a corner. Thirds do take out a smooth
size effect (the row "steady size premium" above: 33.5% falls to 16.2%). They cannot take out what happens
inside the large third, which on this desk runs from the giants to companies a hundredth of their size.

**(c) Fresh deal against fixed numbers.** Random books that are dealt again at every scan trade 1.0 to 1.5 times
the book's value a month, against 0.2 to 0.3 for the real book. Worse, the keep rule turns the fresh deals into
a ratchet: every company of a well-scored size group gets a top score sooner or later, enters, and stays because
any score from its own group keeps it inside rank 2N. In three sample records with groups of about 8 the re-dealt
books held 6.4 to 8.7 of the ten largest companies on average, the real book 5.3 to 6.4, books with a fixed deal
5.0 to 6.8. In the worlds with giants and groups of 8 that puts the no-skill book at or below 0.05 at 8 to 14% of
the later readings (24 to 31% at one or more of ten). With thirds the ratchet is weaker and stayed inside the
noise. Books that keep one fixed random number per company do not have it:

| World, groups of 8, fixed numbers (no skill) | place 0.95 or higher / 0.05 or lower at a reading | "ahead" / "behind" at one or more of ten |
|---|---|---|
| plain, sizes wandering so that companies change group | 4 to 7% / 3 to 4% | 3.3% / 3.7% |
| ten largest +2% a month, lean 0.8, sizes wandering | 4 to 7% / 2 to 5% | 1.2% / 1.6% |
| ten largest move together with no drift (4% a month), lean 0.8 | 3 to 4% / 4 to 7% | 1.6% / 3.2% |
| a style with no drift; the figures lean on it | 8 to 10% / 7 to 10% | 2.0% / 2.4% |
| companies with lasting drifts of their own | 2 to 8% / 4 to 8% | 4.8% / 3.2% |
| style, size effect, giants' common return and own drifts together, none with a drift; lean 0.7 | 8 to 9% / 7 to 12% | 0.8% / 1.6% |
| figures truly good, the rest noise, start 10/70/10/10 | 32 to 78% / 0 to 4% | 6.8% / 0.4% |

In these worlds the place is 0.05 or lower at two readings in a row, within ten years, in 7 to 19% of no-skill
records (7 to 11% where the scores lean on nothing that moved prices, 16 to 19% with a style).

**(d) Power.** Purchases truly skilled inside size neighbours (the book earns about 2.5% a year more than its
figures book): called ahead at one or more of ten readings in 30% of records with groups of 8, in 35% with
thirds. Purchases skilled along their whole score, size lean included (about 2% a year more): 17 to 19% with
groups of 8. The finer groups cost a little power and remove the false reading. That is the trade 16.6 asks for.

### 4.6 Which stated rate fails under which condition (short list)

- W7 "2 to 4%": fails with monthly figures autocorrelated 0.2 or more (5 to 8%; 0.4: 11 to 15%). Holds with fat
  tails, wandering volatility, any correlation between families, a 12-month record, whole points.
- W7 says nothing on a costly family (steady loss of weight with no evidence) or on the judge's yardstick (half a
  point of ten). Both now stated.
- R6 "2.4 to 4.2%": holds only where the scores lean on nothing that moved prices and the book is 0.3 to 0.8
  alike with its figures book. Up to 5 to 6% at the edges, up to 10% when the figures are truly good and nothing
  is added, 14 to 28% under thirds when the purchase count leans to giants that run.
- R6 "first reading 0.5 to 1.0%": 0.2 to 1.2%, and up to 2.9% with truly good figures.
- The proposal's own t ("one lag") was oversized at 12 months: 5.3% for B alone against 3.5% in the lead's code.
- The power figures and the three-desk remark hold.

My scripts (sha256, first 12, in /tmp/wr_referee/scratch): ref_w.py 446a7db4f5c9; ref_w_output.txt c2f60648135b;
ref_w2.py 0e202502adbb; ref_w2_output.txt 495ffa743c00; ref_r2.py e36d3c1e77c9; ref_r2_output.txt c0bda31e9619;
ref_r3.py 17cf9f7a6802; ref_r3_output.txt 8289a79920b4; ref_r.py 703c892c018a; ref_r_b.py 123026ca762d;
ref_r_c.py f0d841e28a43; ref_r_e.py 5c17d9c71a4c. All are seeded. They should be kept beside this note.
Outputs of the desk simulation, one file a world: out_r_*.txt (first form: thirds, fresh deal), outb_r_*.txt
(same with a size flag I tried and dropped), outc21_r_*.txt (21 size groups), oute3_*.txt and oute8_*.txt (second
form: thirds or groups of 8, fresh deal beside fixed numbers, the registered t, sizes that wander). One run is
not used: oute8_small.txt (a desk of 42 companies), because the 5% cap of section 7 cannot hold there (section 6).

## 5. The design

**The weight rule.** Sound for a rule that is meant to be slow. Starting again every year from the starting
weights and the whole record is its best property: no compounding, no path. I looked for a simpler form that
uses no outcome. Fixed weights for good would be simpler and is not allowed by section 8. A tilt by the size of
the difference instead of its size in standard errors would let chance moves die down with time, but it responds
least when the evidence is strongest. I leave the proposal's form.

The constants, plainly:
- Slope 0.3: chosen by a stated criterion on no-skill data (the largest of 0.2, 0.3, 0.4 that keeps a 40-point
  family inside a quarter of its start in 95% of years). The criterion is arbitrary but it was written before any
  outcome and uses none. Not tuned to a wish. It was applied to the 40-point start only; a 10-point family leaves
  the same relative band in one year in six, because a quarter of 10 is 2.5 points. It fails mildly under streaky
  months. I do not lower it; the text carries both facts.
- Limits 0.6 and 1.4: no criterion given. They bind beyond about three times the usual chance move, which on
  no-skill data almost never happens, and for one family truly better by 0.5 only after some 50 years. A safety
  stop. Harmless.
- Floor 5: no criterion given. It is what "never delete" means in points. It binds rarely: in my no-skill runs a
  10-point family touched 5 only at the far end of its range.
- 12 months: section 11's number. Half and three quarters: section 8's.

**The reading rule.** Requiring both comparisons is right, and my runs show why from both sides: A alone is
fooled by a style, B alone by one test repeated every year. The bars 0.95 / 0.05 and 2.0 / -2.0 are conventions
(2.0 is also the study's bar); they were not derived from a criterion, and none is needed as long as the text
states the rates honestly and a label moves nothing. I do not raise them. If a label ever came to move a weight
or a decision, 10% in ten years would be too loose and the bars would have to be set again by a criterion; the
text says that a label moves nothing, and a change to that is a registered change.

Two devices were not sound for their purpose and are replaced (M2, M3). Neither replacement uses an outcome.
Groups of 8: small enough that companies of a group are neighbours in size, large enough that a group's scores
can be handed out in 40,320 orders. I did not try other sizes and did not search for the best one; 8 is a
judgment, written before any return exists. What it costs: skill that consists of leaning to large companies is
no longer counted. That is the demand of 16.6. Fixed numbers: random books that are more settled than the real
book (they trade less). If companies have lasting drifts of their own, such books spread wider than the real
one, which makes both tails of comparison A slightly harder to reach. That errs on the careful side.

## 6. What else must be settled before the report is read

1. **Commit first.** Sections 17 and 18, the CHANGES row and the small edits, on origin/main, before any file
   that can carry a line of the report is staged. Then record the three times and the hash (17.0).
2. **Code choices of the purchase feed that settle which purchases count.** By section 12 such a choice is
   "counted" once the report has been read. The earlier referee's note lists feed items as still open (items
   11.5 and 11.6 of the feed's spec, seven name mismatches "to be looked at"). I cannot see their state from this
   folder. Any of them that settles which purchases count and can be decided today should be logged in
   CHANGES.md before the report is read; each one decided later counts.
3. **Nothing else.** OPEN-L, OPEN-F, OPEN-S, OPEN-V and OPEN-M do not touch purchases in the sense of section 12
   (OPEN-M is a printed line; OPEN-L gets three needs from this note but no rule). OPEN-B is a later desk. The
   study's own reading rule is fixed in its section 8 and amendments 1 to 4.
4. **Tell the user** in plain words: the two rules are registered; the report was already running when they were
   written and had not been read; the count is still 1.

Can wait until before the first live month:
- The builder's tests for sections 17 and 18 should include a planted second draw of the random books, a planted
  fresh deal at every scan, and thirds in place of groups of 8, since those are the three ways the build can
  drift back to the proposal.
- A finding outside the two rules, met while simulating a small desk. Section 7 says "5% cap a name ... no cash".
  With fewer than 20 names that cannot be done (N names at 5% make less than the whole book), and N is below 20 on
  any desk of fewer than about 80 companies. The first desk (169 companies, N = 40) is not touched. It has to be
  settled with OPEN-B before a small desk starts; sections 17 and 18 work on any desk size.

## The text to register

### (a) SYSTEM_REGISTRATION_v1.md: two new sections

```
## 17. Size groups, and the yearly weight rule (v1.4, 2026-12-25; closes OPEN-W)

Referee's note: REFEREE_OPEN_W_R.md (approved with corrections M1 to M11). Running count of changes after a
result: 1, unchanged.

17.0 Timing, said plainly. Sections 17 and 18 close OPEN-W and OPEN-R before any live month exists and before the
forward purchase study's report was read (16.10). The report job was queued on the user's PC on 2026-12-25 01:54
UTC, before these sections were written, because the PC was awake then. So the result file may already have
existed when this text was committed. Between the queuing and the commit the lead staged one file of the runner,
twice: its one-line status file, runner_status.txt. At about 02:02 UTC it read "running eq_wf_v1 since 2026-12-24
19:01" and at about 02:20 UTC it read "idle, last check 2026-12-24 19:20" (the PC's own clock). That was its
whole content. It says that the job had started and that the runner was idle again. It does not say whether the
job succeeded, and it holds no line and no figure of the report. No other file of the runner was staged between
the queuing and the commit: not the result file, not the log, not a listing of the results folder. From the
referee's ruling on this point to the commit, no file of the runner was staged at all, the status file included.
Neither the lead nor any agent had opened or read the result file, and no figure of the study was known to the
lead or to the referee. That rests on the lead's word. What can be checked are times: the time of the commit that
first holds this text, the result file's own time, and the time and sha256 of the file at its first staging. They
are written into the study's result note. Closed this way, the two items are not a change after a result. Had any
line of the report been read first, the closing would count and would need the user's yes.

17.1 Size groups. At each scan the desk's companies are put in order of market value, largest first (equal
values: the lower SEC company number first). The market value is the one the desk rule of section 2 reads at that
scan. They are cut into groups of 8 from the top: the 8 largest, the next 8, and so on. If 1 to 3 companies are
left at the end, they join the last group of 8. If 4 to 7 are left, they are a group. A desk with fewer than 8
companies is one group. A group holds from its scan to the next. The ledger keeps every company's group at every
scan (OPEN-L).

17.2 Size-matched line and excess. A list is a set of desk companies with weights that add to 1 at a scan (the
book, a plain book, the figures book, a random book). Its size-matched line for the month after the scan: for
each size group, the share of the list's weight in that group times the equal-weight mean return of all the
desk's companies of that group (the list's own companies included); these are added over the groups. Excess =
the list's return minus its size-matched line. Returns are those of section 7. A company without a return for
the month in those files is treated, in a list and in its group, as the book of section 7 treats it (OPEN-L).
This is how the lean of the count signals to large companies (16.6) is kept apart from skill, in this section and
in section 18: a list is never rewarded for holding larger or smaller companies than the desk. Limit: a lean
inside a group of 8 is not taken out. Reason for groups of 8 and not thirds: on a desk where the ten largest
companies stand far above the rest, a third still mixes them with companies a hundredth of their size (referee's
simulation: thirds read the giants' return as skill, groups of 8 do not).

17.3 When. Once a year, in January, first in January 2028 (section 8). The update reads every monthly return in
the ledger that ends at or before the December month-end scan. Its weights hold from the January month-end scan
to the December month-end scan of that year, for every desk, also for a desk that starts in that time. Every
update starts again from the starting weights of section 5 and the whole record. It never starts from last
year's weights. What it gives are family weights. Section 5's rules for a signal that cannot be computed, or is
empty at a scan, then apply to them scan by scan, as they did to the starting weights.

17.4 Plain book. For a family on a desk at a scan: the N companies with the highest family score (the
standardised score of section 6; N as in section 7), at equal weight, held to the next scan. Equal scores: the
larger company first, then the lower SEC company number. A family that has no spread on the desk at that scan, or
cannot be computed there, has no plain book for that month. The family's figure for the desk and month is its
plain book's excess (17.2), before costs. Its cost for the month is 0.10% of the value traded, buys and sells
both counted: 0.001 times the sum over companies of the absolute change in weight from the plain book set at the
scan before to the one set at this scan. A first plain book, or one after a month without one, trades its whole
value once.

17.5 Judgment against its shadow judges. The shadow judges are the two seats of section 9: figures only, and name
only. They are not the figures book of 18.3. A shadow judge's plain book is built by 17.4 from that shadow's own
outputs for the judge's four scores and two business chances, put through section 6 as the judge's are.
- Measure. The judgment family's figure for a desk and month is the excess of its own plain book minus the excess
  of the yardstick's plain book. Its cost is its plain book's cost minus the yardstick's plain book's cost. A
  desk and month count only when the judgment family and both shadow judges have a plain book.
- Yardstick. The shadow judge whose pooled monthly excess (17.6) has the higher mean over those months. Equal
  means: figures only. It is chosen again at every update, over the whole record.
- Margin. Zero. A judge that only matches its better shadow judge has a figure of zero.
- Said plainly. Choosing the better shadow judge after the fact leans against the judge. On no-skill data it
  costs a judgment family that starts at 10 points about half a point on average. That is meant: the judge has
  to beat what either cheap reading gives. A judge that copies a truly good shadow judge earns nothing.

17.6 Pooling across desks. For each family and month, the pooled figure is the mean of the desks' figures over
the desks that have one. The pooled cost and the pooled excess of a plain book are formed the same way. A month
in which no desk has a figure for a family is a month without a figure for it. With one desk the pooled figure
is that desk's. A desk that starts in the middle of a year adds its months from its first one.

17.7 The numbers. n_f is the number of months for which family f has a pooled figure. A family with n_f of 12 or
more is in the calculation. A family with fewer stands outside it and keeps its starting weight. For each family
in the calculation, over its own months:
- s_f = the standard deviation of its monthly figures (divisor n_f - 1) times the square root of 12.
- q_f = 12 times the mean of its monthly figures, divided by s_f.
- Shrunk by half toward the pooled value: q'_f = (q_f + Q) / 2. Q is the mean of q over the families in the
  calculation.
- Costs off after shrinking: u_f = q'_f - (12 times the mean of its monthly costs) / s_f.
- Correlations. For two families in the calculation, c_fg is the correlation of their plain books' pooled
  monthly excesses over the months in which both have one (for judgment: its own plain book's excess, not the
  difference of 17.5). A pair with fewer than 12 such months has no estimate. C is the mean of the estimated
  pairs. Shrunk by three quarters toward the pooled value: c'_fg = c_fg / 4 + 3 C / 4; a pair with no estimate
  takes C. D_f = 1 - the mean of c'_fg over the other families in the calculation. If no pair has an estimate,
  every D_f is 1.
- z_f = (u_f - U) times the square root of (n_f / 12). U is the mean of u over the families in the calculation.
- G_f = 1 + 0.3 z_f, but not below 0.6 and not above 1.4.
- Raw weight = starting weight times D_f times G_f.
The families in the calculation share the points that the families outside it leave (100 minus the starting
weights of those outside), in proportion to their raw weights. Floor: a family in the calculation that is below 5
points is set to 5 and stays at 5; the other families in the calculation are scaled so that all four weights add
to 100 again; this is repeated until none is below 5. Whole points: every weight is rounded down, and the points
then missing from 100 are given, one each, to the largest remainders (equal remainders: in the order P, F, J, S).
With one family in the calculation, or none, every weight is its starting weight.
The constants of this rule: half, three quarters (section 8); slope 0.3; limits 0.6 and 1.4; floor 5 points; at
least 12 months; groups of 8; cost 0.10% each way.

17.8 What the rule never does. It moves the four family weights and nothing else. Inside a family the weighted
signals keep equal shares (section 5). It deletes no signal and changes no signal's status. No family goes below
5 points. The yearly note prints, as a record only, the plain-book figure of every signal, weighted or recorded.
A change of status is a registered change (section 12). Nothing is demoted or promoted by any rule outside this
one (section 8).

17.9 On no-skill data (simulations on invented data; the lead's sim/open_wr_sim.py and the referee's ref_w.py and
ref_w2.py; 4,000 runs each).
- A family that starts at 40 points stays between 33 and 49 in 90% of years, at every length of record from 1 to
  15 years. It stands 5 points or more from 40 in about a third of years. It leaves the band from 30 to 50 in 2
  to 3% of years. Chance moves the weights as much after fifteen years as after one: the rule measures a
  difference in standard errors, on purpose.
- A family that starts at 10 points stays between 7 and 14. It moves by 5 points or more in 2 to 3% of years.
- These hold with fat tails, with volatility that wanders, and whatever the correlation between families. They
  do not hold when a family's monthly figures run in streaks: with an autocorrelation of 0.2 the 40-point family
  leaves the band from 30 to 50 in 5 to 8% of years, with 0.4 in 11 to 15%.
- Costs are known, not estimated, and count every year. A no-skill family whose plain book costs 0.45 a year more
  than the others, in the units of q, goes from 40 points to 37, 35, 33, 30, 28 after 1, 3, 5, 10, 15 years.
- A no-skill judgment family ends about half a point below where it would otherwise stand (17.5).
- A family truly better by 0.5 a year in the units of q goes from 40 to 43, 44, 45, 47, 48 points after 1, 3, 5,
  10, 15 years; truly worse by 0.5: 39, 38, 37, 35, 34. The rule is slow on purpose.
- The slope 0.3 was chosen as the largest of 0.2, 0.3 and 0.4 that keeps the 40-point family between 30 and 50
  in 95% of no-skill years with independent months.
```

```
## 18. Reading the live record (v1.4, 2026-12-25; closes OPEN-R)

18.1 When. Each January, for every desk whose ledger holds at least 12 monthly returns that end at or before the
December month-end scan. No label before that (section 11). A reading covers the desk's whole live record to the
December scan. A desk's readings are numbered from 1.

18.2 Comparison A: against chance. This completes "1,000 books built by the same rule from random scores" of
section 7.
- Random book k (k = 1 to 1,000) gives every company of the desk one random number between 0 and 1. It is drawn
  once, when the company first appears on the desk, and kept for good, also if the company leaves and comes back.
  The seed is fixed by rule from the desk's id, k and the company's SEC number (exact form with OPEN-L). A number
  is never drawn again.
- At each scan, inside each size group (17.1), book k hands the group's real combined scores out again: the
  highest score of the group to the group's company with the highest number in book k, the second highest to the
  second, and so on (equal scores are handed out in any order; they are equal).
- On these scores book k follows the portfolio rule of section 7 from the desk's first scan: its own holdings,
  the keep-and-fill rule, the companies' own volatility, the cap, section 6's tie rule.
- The manifest of every scan carries the sha256 of the 1,000 random books' weights at that scan.
- Place = the share of the 1,000 random books whose total return over the record is lower than the book's. Total
  return is the product of (1 + monthly return). Returns before costs, for the book and the random books alike:
  the random books do not trade as the book does.
- Reason for fixed numbers and not a fresh deal at every scan: freshly dealt books trade four to five times as
  much as the book and, through the keep rule, pile up the companies of the best-scored size groups; a no-skill
  book then stands low among them too often (referee's simulation).

18.3 Comparison B: against the figures book. The figures book is section 7's "shadow built by the same rule from
figures only": the portfolio rule of section 7 run on the standardised figures family score alone, from the
desk's first scan. It is not the figures-only shadow judge of section 9.
- For each month t of the record: d_t = (the book's excess minus the book's cost) minus (the figures book's
  excess minus the figures book's cost). Excess by 17.2. Cost: 0.10% of traded value each way, as in section 7's
  net line, for both.
- T = the number of months. m = the mean of d. e_t = d_t - m. g0 = the sum of e_t squared, divided by T. g1 =
  the sum of e_t times e_(t-1) over months 2 to T, divided by T. v = the larger of g0 times T / (T - 1) and
  g0 + g1. t = m divided by the square root of (v / T).
- If v is zero (the book was the figures book in every month), B has no reading and counts as t = 0. A month in
  which there is no figures book has no d.

18.4 Labels.
| Place (A) | t (B) | Label |
|---|---|---|
| 0.95 or higher | 2.0 or higher | ahead |
| 0.95 or higher | below 2.0 | ahead of chance, not ahead of figures alone |
| 0.05 or lower | -2.0 or lower | behind |
| 0.05 or lower | above -2.0 | behind chance, not behind figures alone |
| anything else | | undecided |
When the two comparisons disagree, a desk is never called ahead and never called behind. Beating chance without
beating the figures book says that purchases, judgment and sector drivers added nothing that can be shown. The
place, the t and the number of the reading are printed at every reading, whatever the label.

18.5 What a label does. Nothing by itself: it changes no weight and stops nothing. Only the rule of section 17
moves weights. A desk whose place is 0.05 or lower at two readings in a row gets a written review by the sceptic
seat, whatever its t. Any change that follows is a registered change (section 12).

18.6 The lean to large companies (16.6). It is kept apart from skill in three places: the random books hand
scores out inside size groups of 8, so every random book has the book's own spread over sizes; comparison B and
section 17 work on excess over the size-matched line (17.2); and the manifest prints the rank correlation of P1n
with market value at every scan (OPEN-M). What is left: a lean inside a group of 8. What is given up: a book
that is right to lean to large companies gets no credit for it.

18.7 On no-skill data (simulations on invented data; the lead's sim/open_wr_sim.py and the referee's ref_r2.py,
ref_r3.py, ref_r.py, ref_r_e.py).
- Where the scores lean on nothing that moved prices, a no-skill book is called ahead at one or more of its
  first ten yearly readings in 1 to 5% of records (fewer, the more alike the book and its figures book are), and
  at its first reading in 0 to 2%. It is called behind as often.
- Comparison B alone, read once a year for ten years, passes about 1 no-skill record in 10 (about 3% at the
  first reading). That is the ceiling for "ahead" where comparison A does not bind: when the figures are truly
  good and the other families add nothing, a book is called ahead in 7 to 10% of records.
- When the monthly differences run in streaks (autocorrelation 0.2): ahead in about 6%; B alone in 17%.
- Comparison A alone is weaker than "one in twenty" sounds. Where the scores lean on nothing, a no-skill book
  stands at 0.95 or higher at one or more of ten readings in 14 to 18% of records. Where the figures lean on a
  style that moved prices, in about 26%, and as often at 0.05 or lower. The two labels that rest on A alone say
  no more than that.
- The sceptic's review (18.5) comes within ten years for 7 to 19% of no-skill desks.
- When the ten largest companies run and the purchase count leans to them, a no-skill book is called ahead in 1
  to 3% of records. With size thirds in place of groups of 8 it was 14 to 28%.
- Power. A book truly better by 0.5 a year against chance and by 0.3 against its figures book (each in units of
  its yearly standard deviation) is called ahead at one or more of ten readings in about 20% of records; 0.7 and
  0.5: 40%; 1.0 and 0.7: 66%. One desk's record is a weak instrument.
- With three desks, the chance that at least one is called ahead by luck within ten years is about three times
  the single figure.

18.8 After the forward purchase study's report has been read, a change to section 17 or 18 is a counted change:
a referee's note first, and the user's yes where it changes a reading (section 12). If a label is ever to move a
weight or a decision, the bars of 18.4 are set again by a stated rate on no-skill data first.
```

### (b) CHANGES.md: one row (the header's running count stays 1)

```
| 2026-12-25 | 1 | SYSTEM_REGISTRATION v1.3 -> v1.4: OPEN-W closed (section 17: size groups of 8, the size-matched line, the yearly weight rule) and OPEN-R closed (section 18: the two deciding comparisons, labels, what a label does, the lean to large companies). Closed before any live month and before the forward purchase study's report was read, so NOT a change after a result: the count stays 1. SAID PLAINLY: the study's report job was queued on the user's PC on 2026-12-25 01:54 UTC, before these rules were written, so the result file may have existed when they were committed. STAGED between the queuing and the commit: one file of the runner, twice, its one-line status file runner_status.txt, which read "running eq_wf_v1 since 2026-12-24 19:01" at about 02:02 UTC and "idle, last check 2026-12-24 19:20" at about 02:20 UTC (PC clock); it does not say whether the job succeeded and holds no line or figure of the report. NOT STAGED before the commit: the result file, the runner's log, a listing of the results folder, or any other file of the runner; from the referee's ruling on this point to the commit, no file of the runner at all. The result file had not been opened or read by the lead or any agent, and no figure of it was known to the lead or the referee; that rests on the lead's word; the commit's time, the file's time and the file's sha256 at its first staging are in the study's result note. SEEN: nothing beyond the two status lines above and what the row of 2026-12-24 (count 1) lists. Simulations on invented data only | REFEREE_OPEN_W_R.md, approved with corrections M1-M11 (the referee replaced size thirds by size groups of 8 and the fresh deal at every scan by fixed random numbers), and REFEREE_ADDENDUM.md (the status file); not counted | not needed (open items closed before the study's report was read and before any live month); told |
```

### (c) Small edits that go with it (M11)

- Title: "v1.3 (2026-12-24)" becomes "v1.4 (2026-12-25)".
- Section 13, row OPEN-W, "Closed by": `closed in v1.4: section 17`. Row OPEN-R: `closed in v1.4: section 18`.
- Section 13, row OPEN-L, "What": add `; the size group of every company at every scan (17.1), the seed rule and the hash of the random books (18.2)`.

## In plain terms

Two rules had to be written down before anyone looks at the study's result: how the weights of the four signal
families may shift each year, and how a desk's live record is read. Both are approved, with repairs. The weight
rule only nudges the weights around their starting values, slowly, and can never switch a family off. The reading
rule calls a desk "ahead" only when its portfolio beats both a thousand random portfolios and a portfolio built
from the plain figures alone; even so, a portfolio with no skill will be called ahead by luck in a few records
out of a hundred over ten years, up to about one in ten in the worst case, which is why the label changes
nothing by itself. The lead's way of telling skill apart from "it simply held the giant companies" did not work
in my tests, so companies are now compared with their nearest neighbours in size, eight at a time, and the
random portfolios are built so that they behave like the real one. The study's report was already running when
these rules were written; it had not been read, the record says so in plain words, and the count of changes
made after a result stays at one.
