# Time-machine test, chain part: result

2026-12-29. Trial T009, spec `TIME_MACHINE_TEST_SPEC_v1.md` (registered before any call), code tm-1.0.5. Pooled figures
only; the names are in the user's private notes. **Not independently checked** (spec section 12): every number here
comes from the lead's own code, read once. One stand, one twelve-month period, one theme.

## 1. In plain words

- We replayed 30 September 2025 with older AI models that do not know what happened next, gave them only reports
  filed before that day, and let a fixed script pick 20 companies whose shares had not yet risen where the reports
  showed tight supply.
- **Those 20 picks did not find the winners.** Over the next twelve months they did about as well as the average
  company of the group (+0.6 points; the middle pick lagged by 28 points), ahead of 60% of random lists. Across all
  companies that had not risen, a higher "tight supply" score went with a LOWER later return.
- Why: in the reports of mid-2025 tight supply showed on the power side (utilities, builders, grid equipment). Those
  shares had already risen and then stalled. The shortages behind the next year's winners (memory, optical parts)
  were not yet in the reports.
- What did line up with the winners was the older models' general view of the companies, from the name alone,
  inside the hardware half. Reading the reports changed that view a lot and added nothing to it.
- Reading the reports did help to foresee the business itself (whether sales would speed up), but a one-line rule
  did better.

## 2. The companies and the period

325 companies of the Triage panel on 2025-09-30 in the chain's industry codes (hardware side 169, power side 156);
315 are still in the panel's newest file. Returns from the open of 2025-10-01.

| | 6 months | 12 months | 14 months |
|---|---|---|---|
| average company | +26.3% | +42.4% | +20.7% |
| middle company | | +12.6% | +14.2% |

Twelve months by side: hardware mean +76.3% (middle +38.5%), power mean +5.6% (middle +2.2%). All 20 best returns
were hardware companies; 10 of them had not risen before the stand. The return before the stand (mid-January to
September 2025) said nothing about the next twelve months (rank correlation -0.02): "has not risen yet" was neither
a help nor a handicap. The side was everything: among companies that had not risen, hardware beat the average
company by 28 points and power lagged it by 34.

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
- All three models lose most of this in the 14-month window (+0.11 to +0.14): the favoured names fell in
  October and November 2026.

## 4. Arm D1: the old model reads the reports (298 of 325 companies; 27 had no usable annual-report text)

- Tightness scores that stand: 291. Score 1 / 2 / 3 / 4 / 5: 10 / 32 / 221 / 27 / 1. Three in four reports gave no
  clear sign either way. Quotes found word for word: 98 of 102.
- The registered line (20 picks among the 148 companies that had not risen, twelve months, against the average
  company): **picks +0.6 points, 7 of 20 ahead, ahead of 60% of random lists; rank correlation of the score -0.21
  (90% -0.34 to -0.07, p 0.010).** No label applies (section 3); the label rule would have printed "undecided".
- Against each company's own industry group: picks +9.9 points (ahead of 79%), correlation +0.05.
- Six months: picks +13.8 points (ahead of 94%), correlation -0.02. Fourteen months: picks -5.0 points (ahead of 16%).
- Where the picks sat: 13 power side, 7 hardware. Three of the 20 were among the 20 best returns of the whole group;
  ten lagged the average company by 35 points or more.
- Inside hardware the reading pointed the right way on few companies: the 9 with tight supply in their reports beat
  the average company by 123 points (score 3: +32; score 1 or 2: +21). Inside power it did not: tight -26, score 3
  -39, loose -27.
- By step of the chain (steps with five companies or more): mean tightness ran only from 2.5 to 3.3, and it did not
  line up with what came next (between steps -0.10). The step with the largest later rise (standard memory and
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
| old Opus 4.6 from the name alone | -0.16 |
| today's model from the name alone | +0.21 |
| tightness read from the reports | -0.21 |

Reading the reports carried real information about the business (0.41 against 0.01 from the name), less than one
line of arithmetic (0.51). Tight supply in a report went with sales growth that then slowed.

## 6. What this does and does not show

- It does not show that understanding the chain is useless. It shows that **annual and quarterly reports are a slow
  place to read it**: what they call tight is already known and largely priced; what becomes tight next is not in
  them yet. A chain board would have to stand on faster figures (monthly sales, prices, lead times, order books),
  and those cannot be replayed cleanly: there is no store of them as they stood in 2025. Only a live, scored record
  can test that version.
- The 2025-26 winners inside hardware were companies an informed reader already favoured in mid-2025. That is
  knowable at the time, and it is also one period in which one theme kept running; in the two months after the
  window much of it reversed.
- One period, a few hundred shares that move together, a small model reading openings of sections. A stronger
  reader (arm D2) and a table-level reading (arm A) are in section 7.

## 7. Arms D2 and A (old claude-opus-4-6)

Running when this note was written; results are added below when read.

## 8. Record

Runs (workflow `tm.yml`): count 52362626068; models 52362780063 and 52400379571; name arms 52363107884,
52372567281; chain 52375412344 (name arms of Opus 4.6 and the control, memory scoring, 255 of D1's calls: the
user's 5-hour usage limit ended it); chain 52556265818 (the other 43 calls, D1 scoring). Usage: name arms about
2.1M tokens (Haiku 4.5 thinks about 4,000 tokens before each answer), arm D1 about 5.4M Haiku 4.5 tokens. Code
changes after registration are logged in `newsys/CHANGES.md` with what had been seen (tm-1.0.1 to 1.0.5: baselines
beside the arms before any return was opened; the label withheld for a reader that is not clean, as the spec says;
plumbing). The breakdowns by side, by step and "change after reading" in sections 3 and 4 were computed by the lead
AFTER the results, from the sealed report: they describe and were not registered.
