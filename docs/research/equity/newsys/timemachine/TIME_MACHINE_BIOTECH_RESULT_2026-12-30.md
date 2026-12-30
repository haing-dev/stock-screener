# Time-machine test, biotech part: result

2026-12-30. Trial T009 part 2, addendum `TIME_MACHINE_BIOTECH_ADDENDUM_v1.md` (registered before any call; section 13
before arm L and before any scoring), code tm-1.1.2 (branch `agents/tm-bio-1.1.0`, head ff88ba7f). Pooled figures only;
the names are in the user's private notes. The code was re-read twice by independent readers on copies with planted
defects BEFORE anything was scored (`CHECK_TM_BIO_1.1.0_2026-12-29.md`); the result itself has not been replicated.
One stand, one period, one industry.

## 1. In plain words

- We replayed 30 September 2025 for 201 biotech and drug companies. An older AI model that does not know what
  happened next read each company's reports from before that day and gave: the next dated trial result or FDA
  decision, its chance of success, how long the cash lasts, and the chance that the share beats the group.
- **The lists did not find the winners.** The 20 companies with the highest chance of success among those that had
  not yet risen and had cash for a year (list P1) were, over the next twelve months, ahead of the group's average
  by 7.7 points, but only through two shares: without its best two the list lagged by 6.4 points, the middle pick
  was 1.9 points ahead, and the list beat 48.5% of random lists drawn from the same 29 candidates. The list built on
  "chance to beat the group" (P2) lagged by 16.4 points. Of the 20 best shares of the year only one was on P1 and
  none on P2.
- **The chances of success were no better than a flat guess.** 35 events could be settled from the companies' later
  press releases; 29 of them were successes. The model's chances scored better than the rough textbook rates we had
  fixed in advance, but only because most settled events succeeded: saying "83%" for every event would have beaten
  every reader. The old small model gave later failures as high a chance as later successes (0.70 against 0.68).
- **Knowing the outcome would not have been enough.** The companies whose event succeeded did worse than the group
  in the middle case (median 20.8 points behind over twelve months). The group itself rose 45% on average.
- The stronger old model separated successes from failures somewhat (0.70 against 0.53), but it did so almost as well
  from the company's name alone (0.65 against 0.48), without any report. That points to what the model already knew
  about the companies, not to the reading.
- By the rule fixed in advance, no labelled reading is given: both old readers wrote a note about "something from
  after the stand" in more than 5% of their replies (6.6% and 15.3%).

## 2. The companies, the calls and the period

- Companies: the Triage panel at 2025-09-30 in SIC 2833 (3), 2834 (144), 2835 (5), 2836 (45), 8731 (4) = 201. A
  company file could be built for 156; 45 failed on the known fault of the report reader (business section under
  800 words). Valid replies of the reading arm B1: 153.
- Arms and calls: N (name only) old Haiku 4.5 201, old Opus 4.6 150, today's Sonnet 5.5 150; B1 (old Haiku reads
  the reports, thinking switched off) 153 valid; event set V = 72 companies; E (the event from the name) old Haiku
  72 and old Opus 72; B2 (old Opus reads the reports) 72; L (today's Sonnet reads the outcome from later press
  releases) 70 calls, 2 companies without excerpts. Runs 52623182743, 52629866218, 52648424979; scoring 52651083041.
- Tokens: about 4.1 million (old Haiku 1.8M, old Opus 0.9M, Sonnet 1.5M), inside the 4 to 6 million told to the
  user. The first estimate was 3.1 million; the outcome arm took 1.3M instead of 0.5M.
- Returns of all 201 (mean / median): 6 months +24.4% / +14.1%; 12 months +45.4% / +28.5%; 14 months +46.5% /
  +28.7%. "Had not risen" (return from 2025-01-15 to the stand below the median of +19.4%): 100 companies.

## 3. Memory (addendum 6)

| Reader | Name-only chance against the excess return: 6 months | 12 months | 14 months | Replies with an "outside" note |
|---|---|---|---|---|
| old Haiku 4.5 (n 201) | -0.02 (90% -0.13 to +0.09) | +0.02 (-0.09 to +0.13) | +0.05 (-0.06 to +0.17) | 28 of 426 (6.6%) |
| old Opus 4.6 (n 150) | +0.11 (-0.04 to +0.25) | +0.01 (-0.13 to +0.15) | +0.12 (-0.02 to +0.25) | 45 of 294 (15.3%) |
| today's Sonnet 5.5 (n 150) | +0.28 (+0.15 to +0.41) | +0.13 (-0.03 to +0.27) | +0.18 (+0.03 to +0.31) | 3 of 150 (2.0%) |

The model of today, which has seen the period, ranks the companies from their names alone; the old models do not.
Both old readers are above the 5% bar of section 6 as built (every note that is not "none" counts; declared in
section 13 before scoring): no label for their arms.

## 4. The lists (addendum 7 and 8)

Excess = return minus the mean of all 201. Place = share of 10,000 random lists of the same size from the same pool
with a lower mean.

| List | Picks / pool | 12-month excess | Picks ahead | Middle pick | Without the best 1 / 2 / 3 | Place | 6 months | 14 months |
|---|---|---|---|---|---|---|---|---|
| P1 event list (B1's chance of success) | 20 / 29 | +7.7% | 10 | +1.9% | -2.5% / -6.4% / -10.3% | 48.5% | +2.0% (57.3%) | -7.4% (18.7%) |
| beside P1: the event from the name, old Haiku | 20 / 29 | -4.1% | 8 | -8.4% | -10.1% / -14.0% / -17.9% | 6.8% | -2.2% (25.4%) | -7.1% (19.6%) |
| beside P1: the event from the name, old Opus | 20 / 29 | +15.1% | 10 | +1.6% | +5.3% / -0.5% / -4.4% | 82.4% | +9.2% (96.0%) | +20.0% (99.0%) |
| P1b (old Opus as second reader; described) | 20 / 29 | +7.0% | 10 | +1.6% | -3.2% / -7.1% / -11.1% | 44.9% | +3.7% (70.3%) | -5.0% (26.1%) |
| P2 reading list (B1's chance to beat the group) | 20 / 82 | -16.4% | 7 | -9.2% | -20.8% / -24.7% / -28.8% | 19.9% | -17.6% (12.7%) | -21.8% (17.9%) |
| beside P2: the name-only chance in P2's pool | 20 / 82 | -10.6% | 7 | -4.7% | -13.8% / -17.2% / -20.8% | 30.1% | -10.1% (31.5%) | -9.6% (38.8%) |
| P0 name list | 20 / 100 | -8.5% | 8 | -4.3% | -11.9% / -15.3% / -19.0% | 31.2% | -6.5% (31.2%) | -9.4% (36.4%) |

The three parts of the period for P1: months 1-6 +2.0% (57.3%), months 7-12 +5.2% (40.6%), months 13-14 -8.4% (5.2%).
Rank correlations with the 12-month excess: B1's chance to beat +0.02 (90% -0.12 to +0.16; n 153); B1's chance of
success inside V -0.12 (-0.31 to +0.09; n 72); cash runway +0.03 (-0.10 to +0.17; n 153).

Labelled reading 2 (list P1 at 12 months): NO LABEL (the reader fails the 5% rule); the rule would have printed
"undecided".

## 5. The events (addendum 8)

Event set V: 72 companies. Labels from later press releases: success 29, failure 6 (these 35 are settled: 83%
successes); success with the quote not found 5, success or failure dated outside the window 2, failure with the quote
not found 1, mixed 2, not yet 19, cannot tell 6, no excerpts 2.

| Forecast | Brier score on the 35 | Against the usual rates (0.245) | Chance under 0.40 | 0.40 to 0.69 | 0.70 and over | Mean chance for later successes / failures |
|---|---|---|---|---|---|---|
| B1: old Haiku, reports | 0.180 | skill +0.27 (90% +0.01 to +0.44) | 2 events, 100% success | 13, 85% | 20, 80% | 0.68 / 0.70 |
| E: old Haiku, from the name | 0.199 | +0.19 (-0.02 to +0.34) | 10, 80% | 5, 60% | 20, 90% | 0.62 / 0.54 |
| E: old Opus, from the name | 0.181 | +0.26 (+0.04 to +0.44) | 7, 57% | 12, 92% | 16, 88% | 0.65 / 0.48 |
| B2: old Opus, reports | 0.161 | +0.34 (+0.14 to +0.50) | 4, 50% | 15, 80% | 16, 94% | 0.70 / 0.53 |
| a flat 83% for every event (hindsight) | 0.142 | | | | | |

- "Outcome public by 2026-09-30" against the chance of being on time (56 events, 34 public): Brier 0.251 for B1,
  0.189 for B2.
- 12-month excess of V's companies by outcome (described): success (29) mean -3.0%, median -20.8%; failure (6) mean
  +83.1%, median -5.4% (one share carries the mean); not yet (19) mean +4.5%, median -3.7%.

Labelled reading 1 (B1's chances against the usual rates): NO LABEL (the reader fails the 5% rule); the rule would
have printed "better than the usual rates". The table says how little that would have meant: the usual rates, fixed
from memory before any call, were far below what happened among the settled events, and a flat guess beats every
reader.

## 6. Looked at after the result (described; not registered readings)

- Timing as B1 worded it, against the stand: for 16 of the 72 events the date named lay on or before 30 September
  2025 (for most of these the outcome was not in the reader's file; in at least two the report itself already gave
  it), 40 were dated after the stand, 16 could not be placed. Settled events: on or before the stand 10 (9
  successes), not placed 9 (all successes), after the stand 16 (11 successes, 5 failures).
- On the 16 settled events dated after the stand: Brier 0.266 (B1), 0.222 (B2), 0.220 (E, old Haiku), 0.216 (E, old
  Opus), against 0.215 for a flat guess at their own rate of success (69%). Mean chance given to their later
  successes / failures: B1 0.62 / 0.71, B2 0.65 / 0.58.
- Of the 20 best shares of the 201 over twelve months: 13 had a company file, 6 were in the event set, 8 had "not
  risen" before the stand; 1 was on P1 (and P1b), none on P2 or P0.

## 7. Limits

One stand and one period, in a year when the group rose 45% on average. A quarter of the companies (45 of 201) had
no company file. The settled events are a selected set: companies announce successes plainly, 19 events were "not
yet", 8 had no usable quote or date. Outcomes were read by today's model from the companies' own press releases.
The usual rates are a yardstick written from memory. The 5% rule as built counts every "outside" note, which is
stricter than its wording. In arm L an em dash between two words glues them for matching (other mentions of a name
still match). The lists use chances from a model that no longer exists after January 2027: nothing here is a
back-test of a rule that could be traded.

## 8. What follows for the project

The same answer as the chain part: reading a company's reports with an older model, however structured, did not
point to the shares that rose. For biotech the test adds that even the outcome of the next trial or FDA decision,
had it been known, would not have sorted the shares in this year. The planned "catalyst ledger" track would have to
rest on something other than a model's chance of success: on what the price already assumes about the event.
