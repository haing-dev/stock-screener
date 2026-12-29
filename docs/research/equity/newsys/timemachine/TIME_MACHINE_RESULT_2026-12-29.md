# Time-machine test, chain part: result

2026-12-29. Trial T009, spec `TIME_MACHINE_TEST_SPEC_v1.md` (registered before any call), code tm-1.0.5. Pooled figures
only; the names are in the user's private notes. **Not independently checked** (spec section 12): every number here
comes from the lead's own code, read once. One stand, one twelve-month period, one theme.

## 1. In plain words

- We replayed 30 September 2025 with older AI models that do not know what happened next, gave them only reports
  filed before that day, and let a fixed script pick 20 companies whose shares had not yet risen where the reports
  showed tight supply.
- **Those 20 picks did not find the winners.** Over the next twelve months they did about as well as the average
  company of the group (+0.6 points; the middle pick lagged by 32 points), ahead of 60% of random lists. Across all
  companies that had not risen, a higher "tight supply" score went with a LOWER later return.
- A stronger old model re-read the 100 best candidates and did no better (its 20 picks: -5.7 points; 18 of them were
  power companies). It was better at telling the stronger company from the weaker inside one industry, which does
  not help when the whole industry falls behind.
- Why: in the reports of mid-2025 tight supply showed on the power side (utilities, pipelines, builders). Those shares
  were the known trade and then stalled. The shortages behind the next year's winners (memory, optical parts) were
  not yet in the reports.
- What did line up with the winners was the older models' own view of the companies, inside the hardware half, with
  or without the reports. A list the stronger model chose by judgment beat the average by 35 to 37 points in two of
  three runs, but on the strength of two or three names; its middle pick lagged by 25 points. And the same views
  pointed the wrong way in the two months after the test year, when hardware shares fell: this is a lean to one
  theme, not shown foresight.
- Reading the reports did help to foresee the business itself (whether sales would speed up), but a one-line rule
  did better.

## 2. The companies and the period

325 companies of the Triage panel on 2025-09-30 in the chain's industry codes (hardware side 169, power side 156);
315 are still in the panel's newest file. Returns from the open of 2025-10-01.

| | 6 months | 12 months | 14 months |
|---|---|---|---|
| average company | +17.5% | +42.4% | +20.7% |
| middle company | +9.8% | +12.6% | +14.2% |

Twelve months by side: hardware mean +76.3% (middle +38.5%), power mean +5.6% (middle +2.2%). All 20 best returns
were hardware companies; 10 of them had not risen before the stand. The return before the stand (mid-January to
September 2025) said nothing about the next twelve months (rank correlation -0.02): "has not risen yet" was neither
a help nor a handicap. The side was everything: among companies that had not risen, hardware beat the average
company by 28 points and power lagged it by 34.

The year in three parts (computed after the results, from the same returns):

| | months 1-6 | months 7-12 | months 13-14 |
|---|---|---|---|
| hardware side, mean | +24.9% | +40.3% | -13.5% |
| power side, mean | +9.4% | -4.1% | -0.7% |

## 3. Memory check

Six dated questions (July 2025 to February 2026): the three older models answered "unknown" to all six; today's
model answered all six.

Rank correlation of each model's name-only chance "this stock beats the group" with the twelve-month return:

| reader | n | over all | inside its industry group | hardware only | power only |
|---|---|---|---|---|---|
| today's model (control, claude-sonnet-5-5) | 150 | +0.31 (0.18 to 0.44) | +0.20 | +0.47 | +0.01 |
| old claude-opus-4-6 | 150 | +0.12 (-0.02 to 0.26) | +0.26 | +0.42 | -0.13 |
| old claude-haiku-4-5 | 325 | +0.28 (0.18 to 0.36) | +0.15 | +0.39 | +0.05 |

- By the registered rule the control shows memory, old Opus 4.6 is **clean**, old Haiku 4.5 is **not clean**. The rule
  stands: arm D1, read by Haiku 4.5, gets no reading label.
- The lead's reading, written after the numbers: this is knowledge of the time, not memory. Haiku 4.5 cannot answer
  one question about the months after June 2025, and 55 of its notes say that its knowledge ends in February 2025,
  before the stand. Its answers do not follow the price before the stand (+0.06) and do not separate industry groups
  (between groups +0.06): they separate companies INSIDE hardware (+0.39), as old Opus 4.6 does (+0.42) and almost as
  well as the model that knows (+0.47). On the control's own 150 companies Haiku 4.5 scores +0.24. No model, old or
  new, could rank the power side.
- So a correlation rule cannot tell memory from an informed view held at the time. It was the wrong instrument for
  that; the dated questions are the cleaner check. Kept as registered all the same.
- One of old Opus 4.6's 150 notes says it is "aware of reports in late 2025" about a company. That would be after
  its training data; it may be a misdated memory. Flagged, not resolved.
- The same answers against each part of the year (after the fact): old Haiku 4.5 +0.18 in months 1-6, +0.20 in months
  7-12 and **-0.34 in months 13-14**; old Opus 4.6 inside hardware +0.18, +0.22 and -0.24; today's model +0.34, +0.11
  and -0.51. Every model's favourites were the names that fell most when hardware shares turned in October and
  November 2026. Their "view" behaved like a holding in one theme: paid while it ran, cost when it turned.

## 4. Arm D1: the old model reads the reports (298 of 325 companies; 27 had no usable annual-report text)

- Tightness scores that stand: 291. Score 1 / 2 / 3 / 4 / 5: 10 / 32 / 221 / 27 / 1. Three in four reports gave no
  clear sign either way. Quotes found word for word: 98 of 102.
- The registered line (20 picks among the 148 companies that had not risen, twelve months, against the average
  company): **picks +0.6 points, 7 of 20 ahead, ahead of 60% of random lists; rank correlation of the score -0.21
  (90% -0.34 to -0.07, p 0.010).** No label applies (section 3); the label rule would have printed "undecided".
- Against each company's own industry group: picks +9.9 points (ahead of 79%), correlation +0.05.
- Six months: picks +13.8 points (ahead of 94%; 8 of 20 ahead, the middle pick -4). Fourteen months: picks -5.0
  points (ahead of 16%). By part of the year: +13.8 points in months 1-6, -11.2 in months 7-12, -4.8 in months 13-14.
- Where the picks sat: 13 power side, 7 hardware. Three of the 20 were among the 20 best returns of the whole group;
  ten lagged the average company by 35 points or more.
- Inside hardware the reading pointed the right way on few companies: the 9 with tight supply in their reports beat
  the average company by 123 points (score 3: +32; score 1 or 2: +21); four of them were among the 20 best returns.
  Six of the nine had already risen and were shut out by the "not yet risen" rule, two of the largest winners among
  them; the script picked the other three and all three finished ahead of the average. Inside power the same
  reading did not work: tight (19 companies) -26, score 3 -39, loose -27. Nothing in the reading said which side
  would pay.
- By step of the chain (26 steps with three companies or more): mean tightness ran only from 2.5 to 3.3, and it did
  not line up with what came next (between steps -0.10). The step with the largest later rise (standard memory and
  storage, 6 companies) read 3.2, "in balance".
- The same reader from the name alone, same kind of rule: picks +5.8 points (ahead of 69%).
- Its own chance "beats the group" after reading: +0.22 among companies that had not risen, the same as from the name
  alone (+0.22). Reading moved its answers a lot (name against file +0.38), and the CHANGE carried nothing (+0.01).

## 5. The business itself (no share price)

Change in sales growth: the four quarters after the stand against the four before (267 companies; sales sped up at
185).

| forecast | rank correlation with the change |
|---|---|
| plain rule: fast growth slows | +0.51 |
| old Haiku 4.5 after reading the reports (chance that growth speeds up) | +0.41 (Brier 0.229 against 0.250 for a coin) |
| old Haiku 4.5 from the name alone | +0.01 |
| old Opus 4.6 from the name alone | -0.14 |
| today's model from the name alone | +0.21 |
| tightness read from the reports | -0.21 |

Reading the reports carried real information about the business (0.41 against 0.01 from the name), less than one
line of arithmetic (0.51). Tight supply in a report went with sales growth that then slowed.

## 6. Arm D2: a stronger old model re-reads the 100 best candidates (old claude-opus-4-6)

The 100 highest D1 scores among companies that had not risen (41 hardware, 59 power; as a set they lagged the
average company by 16 points).

- It spread its scores more than the small model: tightness 2 / 3 / 4 / 5 = 13 / 59 / 16 / 1 (11 void) against
  0 / 90 / 8 / 0 (2 void) from the small model on the same 100. The two models' scores agree only loosely (+0.40).
  Its quotes were found word for word in 67 of 78 cases (the small model: 98 of 102).
- Its 20 picks: **-5.7 points against the average company, 5 of 20 ahead**, ahead of 46% of random lists from all
  companies that had not risen and of 77% of random lists from the 100 it read. The middle pick lagged by 32 points.
- 18 of the 20 were power companies (utilities, gas pipelines, builders); the 2 hardware picks were both among the
  20 best returns of the whole group. Of the 17 companies it called tight, 15 were power side (they lagged by 31
  points) and 2 hardware (+216).
- Against each company's own industry group the picks were ahead: +20.1 points, 13 of 20, ahead of 91% (98% inside
  the 100). Its tightness lined up with the return inside industry groups (+0.22, 90% 0.02 to 0.38) and not at all
  across them (0.00): it found the better companies of the groups that fell behind.
- The same model from the name alone, same rule, same 100: +1.2 points against the average, +19.0 against the
  group (ahead of 97% inside the 100). By picks, reading the reports added nothing to what it already thought of
  the names. By rank across the 100 there is a hint that it did: its chance "beats the group" after reading lines
  up with the return inside industry groups at +0.24 (0.07 to 0.39), against +0.10 from the name alone. One hundred
  companies: a hint, no more.

## 7. Arm A: the stronger old model as analyst (three runs)

It was given a table of the chain's steps (average tightness and quotes from arm D1) and the list of companies that
had not risen (ticker, name, group, steps, own tightness), and named five tight steps and twenty companies.

- Run 1: +8.8 points against the average company (ahead of 74% of random lists). Run 2: +34.7 (96%). Run 3: +36.9
  (97%). The 20 companies named in two runs or more: **+36.9 points, 9 of 20 ahead, ahead of 97%**; against their
  industry groups +38.3 (98%).
- The three runs share one table and one model. They are one try, not three.
- The mean rests on a few names: the middle pick lagged by 25 points; without the best pick the mean is +11.0,
  without the best two -2.4, without the best three -13.1. Hardware picks (10) +122 points, power picks (10) -48.
- 15 of the 20 are the script's own picks (section 4). The gain came from the five names it swapped in, and two of
  those were large winners. Both had a reading of 3 ("in balance") in their own reports, and one sits only in a
  step whose average reading was among the lowest of the table. They came from what the model knew of the companies,
  not from the table.
- Steps it called tightest: AI accelerators, cables and line builders, contractors and builders, liquid cooling (all
  three runs), switches and optical systems (two), nuclear (one). Three of its five usual steps are on the power
  side, which lagged.
- By part of the year: +19.9 points in months 1-6 (middle pick -5), +8.5 in months 7-12 (middle pick -19), -5.0 in
  months 13-14.
- No label: only arm D1 carried one. Old Opus 4.6 passes the registered memory rule, but inside hardware its
  name-only answers line up with the later return at +0.42 (section 3), and that is where this list earned.

## 8. What this does and does not show

- The method as proposed (read the reports, find the tight steps, buy what has not risen) showed **no predictive
  power** in this replay, with a small model, with a stronger one, or with the stronger one judging freely from the
  table. What the reports called tight in mid-2025 was the power build-out, already the consensus trade.
- It does not show that understanding the chain is useless. It shows that **annual and quarterly reports are a slow
  place to read it**: what they call tight is already known and largely priced; what becomes tight next is not in
  them yet. A chain board would have to stand on faster figures (monthly sales, prices, lead times, order books),
  and those cannot be replayed cleanly: there is no store of them as they stood in 2025. Only a live, scored record
  can test that version.
- The models' own view of the hardware names did line up with the winners for twelve months and then reversed
  (section 3). One theme ran through the whole test year. A view that is long the theme looks like skill while the
  theme runs; this test cannot tell the two apart. Any live board should record a plain "model's view from the name
  alone" line beside every signal, so that later readings can.
- One period, a few hundred shares that move together. Returns in this group were lopsided: the average company
  made +42% and the middle one +13%, so every list's mean is decided by whether it holds two or three of the
  largest winners.

## 9. Record

Runs (workflow `tm.yml`): count 52362626068; models 52362780063 and 52400379571; name arms 52363107884,
52372567281; chain 52375412344 (name arms of Opus 4.6 and the control, memory scoring, 255 of D1's calls: the
user's 5-hour usage limit ended it); chain 52556265818 (the other 43 calls, D1 scoring); chain 52561237846 (Opus
4.6 name arm on the shortlist, arm D2, arm A, full scoring). All calls valid in the end: D1 298 of 298 companies
with a file, D2 100 of 100, A 3 of 3.

Usage: old Haiku 4.5 about 7.0M tokens (name arm 1.6M, arm D1 5.4M: it thinks 4,000 to 10,000 tokens before each
answer); old Opus 4.6 about 1.1M (name arms 0.23M, arm D2 0.84M, arm A 0.03M); today's Sonnet 5.5 0.21M.

Code changes after registration are logged in `newsys/CHANGES.md` with what had been seen (tm-1.0.1 to 1.0.5:
baselines beside the arms before any return was opened; the label withheld for a reader that is not clean, as the
spec says; plumbing). Computed by the lead AFTER the results, from the sealed report, and so describing only: the
breakdowns by side, by step and by part of the year, "change after reading", the middle pick and the means without
the best picks (sections 2 to 4, 6, 7).

Still due: a re-read of the test's code by another model on a copy with planted faults (spec section 12); the
biotech part (its own addendum before its first call).
