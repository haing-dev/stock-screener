# Proposal: the yearly weight rule (OPEN-W) and the reading rule (OPEN-R)

Lead's proposal, 2026-12-25 (UTC), for an independent referee. Nothing here is adopted until the referee's note
exists.

## 0. Where things stand, said plainly
- Registration 16.10: OPEN-W and OPEN-R "are to be closed before the forward purchase study's report is read".
- The study's data pull was complete on 2026-12-24 07:02 UTC (61 + 60 data sets, "ALL PULLS COMPLETE").
- The study's report job `eq_wf_v1` was QUEUED on the user's PC on 2026-12-25 01:54 UTC, before this proposal was
  written, because the PC is awake now and a sleeping PC kills a run. The job writes one file on the PC
  (`runner\results\eq_wf_v1.txt`). **Nobody has read that file.** The lead will not stage it until the text the
  referee approves is committed on origin/main; the commit time and the file's time will both be in the record.
- No live month exists. No ledger exists. The only numbers of the live system seen so far are the counts of one
  rehearsal scan (registration 16.1).
- Simulation for this proposal: `sim/open_wr_sim.py`, output `sim/open_wr_sim_output.txt`, invented data only.

## 1. One device used by both rules: size thirds and the size-matched line
At each scan the desk's companies are put into three size thirds by market value (ties: the larger SEC company
number goes down). For any list of holdings with weights, its **size-matched line** for the month is the return of
this mix: in each third, the equal-weight return of all the desk's companies of that third, weighted by the share of
the list's weight that sits in that third. A list's **excess** is its return minus its size-matched line. So an
excess never rewards a list for simply holding larger or smaller companies. This is how the lean of the count
signals to large companies (16.6) is kept apart from skill, in both rules.

## 2. OPEN-W: the yearly weight rule
What section 8 demands: ledger data only; pooled across desks; performance estimates shrunk by half and correlations
by three quarters toward the pooled value; costs off after shrinking; no signal deleted; a measure and margin for
judgment against its shadows; simulated on no-skill data.

W1. When. Each January from 2028, after the December scan's returns are in the ledger, if the ledger then holds at
least 12 months with returns; else the next January. It sets the four family weights for the scans from February to
the next update. It always starts again from the STARTING weights of section 5 and the whole record, never from last
year's weights.

W2. What is measured: each family's plain book. At a scan, a family's plain book is the N companies of the desk with
the highest family score (N as in section 7; ties: the larger company first), at equal weight, held to the next
scan. Its monthly figure is its excess (section 1) before costs. Its cost is 0.10% of the value traded each way. A
month in which the family has no spread on a desk gives no figure for that desk.

W3. Judgment against its shadows. Measure: the judgment family's monthly figure is the excess of its plain book
MINUS the excess of the better shadow's plain book (the shadow, figures-only or name-only, whose own mean excess
over the record is higher). Margin: zero after the same costs. A judge that only matches its better shadow has a
figure of zero and earns no weight from the rule.

W4. Pooling. For each family and month: the mean of its figure over the desks that have one. T is the number of
months with a figure for at least two families.

W5. The numbers. For each family f with at least 12 monthly figures:
- q_f = yearly mean of the monthly figures divided by their yearly standard deviation.
- Shrunk by half toward the pooled value: q'_f = (q_f + mean of q over the families) / 2.
- Costs off after shrinking: u_f = q'_f minus (yearly mean cost divided by the same yearly standard deviation).
- Correlations of the monthly figures, each shrunk by three quarters toward the mean of all pairs:
  c'_fg = c_fg / 4 + 3/4 of the mean. D_f = 1 minus the mean of c'_fg over the other families.
- z_f = (u_f minus the mean of u) times the square root of (T / 12).
- G_f = 1 + 0.3 z_f, held between 0.6 and 1.4.
- Weight: starting weight times D_f times G_f, rescaled to 100 points; a family below 5 points is set to 5 and the
  others are rescaled; whole points (largest remainders).
A family with fewer than 12 monthly figures keeps its starting weight and stands outside the calculation; the
others share the rest.

W6. What the rule never does. It moves only the four family weights. Inside a family the weighted signals keep equal
shares. It deletes nothing, and it changes no signal's status: the yearly note prints the same plain-book figures
for every signal, weighted or recorded, as a record only. A change of status is a registered change (section 12).

W7. On no-skill data (simulation, 4,000 runs, slope 0.3): a family that starts at 40 points stays between 33 and 49
in 90% of years, at every length of record from 1 to 15 years; it leaves the band of a quarter around its start in 2
to 4% of years. A family that starts at 10 points stays between 7.6 and 13.8; its band of a quarter is only 2.5
points wide each way and is left in about 17% of years. A family truly better by a yearly information ratio of 0.5
goes from 40 to 43, 44, 45, 47, 48 points after 1, 3, 5, 10, 15 years; truly worse by 0.5: 39, 38, 37, 35, 34. The
rule is slow on purpose: over ten years a difference of 0.5 is still only about one and a half standard errors.
Slopes 0.2 and 0.4 were simulated beside it (a 40-point family leaves its band in under 1% and in 8 to 11% of
years); 0.3 is proposed as the largest of the three that keeps that no-skill figure under 5%.

## 3. OPEN-R: the reading rule
R1. When. Each January, for every desk with at least 12 live months (section 11: no label before). The reading
covers the desk's whole live record to the December scan.

R2. Comparison A, against chance. At each scan the real combined scores are dealt out again at random among the
desk's companies of the same size third, 1,000 times; each deal is followed by the same portfolio rule (section 7)
as its own book through the record. The book's place is the share of the 1,000 random books with a lower total
return over the record, on returns BEFORE costs (a random book trades more than a real one, so costs would flatter
the real book).

R3. Comparison B, against the figures-only shadow. The monthly difference between the book's excess and the
shadow's excess (section 1), after costs. Its t is the mean divided by its standard error, with one lag of
autocorrelation allowed for.

R4. Labels.
| Place (A) | t (B) | Label |
|---|---|---|
| 0.95 or higher | 2.0 or higher | ahead |
| 0.95 or higher | below 2.0 | ahead of chance; figures alone did as well |
| 0.05 or lower | -2.0 or lower | behind |
| anything else | | undecided |
So when the two comparisons disagree the desk is never called ahead: beating chance without beating the
figures-only shadow says the purchases, judgment and sector drivers added nothing that can be shown. Both numbers
are printed at every reading whatever the label.

R5. What a label does. Nothing by itself: it changes no weight and stops nothing. Only the yearly weight rule moves
weights. A desk called behind at two readings in a row gets a written review by the sceptic seat; any change that
follows is a registered change.

R6. How often a no-skill book passes (simulation, 4,000 runs, book and shadow correlated 0.3 to 0.8): called ahead
at one or more of its first ten yearly readings in 2.4 to 4.2% of runs (0.5 to 1.0% at the first reading), called
behind in about 2.6%. A book that beats chance by 0.5 only because its figures do: ahead in 6.8% by the tenth
reading. Real skill of 0.5 against chance and 0.3 against the shadow: ahead in 21% by the tenth reading; 0.7 and
0.5: 43%; 1.0 and 0.7: 68%. One desk's record is a weak instrument, and with three desks the chance that at least
one is called ahead by luck within ten years is about three times the single figure.

## 4. What is not proposed
No rule that promotes or demotes a signal. No use of the forward study's figures in either rule. No weight change
from a label. No separate rule per desk.

## 5. Questions for the referee
1. Does queuing the report before these rules are registered break 16.10 or section 12, given that the file has not
   been read? If it does, say what follows (count, wording).
2. Does W meet every demand of section 8? In particular the reading of "the pooled value" for performance (the mean
   over the families) and for correlations (the mean of all pairs), and "pool across desks" as a mean over desks.
3. Is the judgment measure right (difference to the better shadow, margin zero), or does it punish or favour the
   judge in a way the registration does not intend?
4. Is anything in W or R built two ways from this text? Ties, months without spread, a desk that starts mid-year, a
   family that cannot be computed, a shadow that does not exist yet, fewer than three size thirds' worth of companies.
5. The constants: slope 0.3, limits 0.6 and 1.4, floor 5 points, bars 0.95 / 0.05 and 2.0 / -2.0. Re-run or extend
   the simulation as you see fit and say whether the stated rates hold.
6. Does R keep the size lean apart from skill, and does W?
7. Anything that should be settled before the report is read and is not in this proposal.
