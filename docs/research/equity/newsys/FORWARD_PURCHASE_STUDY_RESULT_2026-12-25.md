# Forward purchase study: result (2026-12-25)

Spec `FORWARD_PURCHASE_STUDY_SPEC_v1.md` (sections 1-14), registration A21, trial T007. One run of `eq_wf_v1`
(eq_wf 1.0.3, sha256 6f974c79...ec8a) on WRDS. The report holds counts and pooled statistics only; it is kept as
`study_run/eq_wf_v1_report.txt`. Every figure below is from it. Excess means: return minus the return of stocks of
the same sector and size.

## 0. Times (system registration 17.0)
| What | Time (UTC) |
|---|---|
| Data pull complete on WRDS (783 seconds) | 2026-12-24 07:02 |
| Report job queued on the PC | 2026-12-25 01:54 |
| The result file's own time (the run took about one minute) | 2026-12-25 02:03:12 |
| Commit 1fc91c8736b4 on origin/main: registration v1.4, the two rules that had to be fixed first | 2026-12-25 03:29:28 |
| First staging of the result file by the lead (16,868 bytes, sha256 e3f45ec9e900...8decd8) | 2026-12-25 03:29:43 |
Between the queuing and the commit the lead staged only the runner's one-line status file, twice (registration
17.0 says what it read). The result file was first opened after the commit.

## 1. What was tested
Every 13F filer with a concentrated stock book (5 to 150 stocks, $100 million or more, a filing history) counts as
a picker: no names, no records chosen. 283,808 filer-quarters, 120,719 pass the book test, 81,600 picker quarters.
Their new positions of 1% or more of the book, 2011-12 to 2024-09: 158,733 purchases by 3,395 pickers. Each
purchase is followed for 12 months from two months after the quarter-end, when the filing is public.
Two candidate signals were named before any data was pulled:
- **S-own**: purchases by a specialist (half the book or more in one sector) inside that sector.
- **R-top**: purchases by the third of pickers with the best earlier record.

## 2. The deciding reading (spec section 8)
An edge is shown when the calendar portfolio's mean is above zero with t of 2.0 or more over all months and is
above zero in both halves.
| Signal | Purchases | Excess a year | t | Months | First half | Second half | Reading |
|---|---|---|---|---|---|---|---|
| S-own | 20,898 by 790 specialists | +2.77% | 2.69 | 165 | +1.41% | +4.15% | **edge shown** |
| R-top | 36,415 by 1,047 pickers | +0.82% | 0.89 | 141 | +0.54% | +1.12% | edge not shown |

## 3. Consequence (fixed before the run)
Case A. Starting weights: purchases 40, figures 40, judgment 10, sector drivers 10. The purchases weight sits on
the specialist signal alone, in its count form P1n (registration v1.3). The record signal (P2n) is kept in the
ledger at weight zero. With two candidates at a bar of t 2.0 each, a family with no edge reaches 40 in about one
case in twenty.

## 4. Everything else is described and decides nothing
| Line | Excess a year | t | Halves |
|---|---|---|---|
| All pickers' purchases | +0.99% | 1.96 | +0.12 / +1.88 |
| Non-specialists | +0.73% | 1.67 | -0.07 / +1.54 |
| Specialists outside their sector | +0.66% | 0.52 | +0.20 / +1.12 |
| Specialists at 70% of the book, inside their sector | +3.20% | 2.50 | +2.10 / +4.33 |
| Middle third by earlier record | +0.75% | 1.88 | +0.00 / +1.51 |
| Bottom third by earlier record | +1.31% | 2.37 | +0.05 / +2.58 |
| Specialist in its sector and top third by record | +1.87% | 1.15 | +1.73 / +2.02 |
| Exits of all pickers | +0.62% | 1.40 | -0.12 / +1.36 |
| Exits of specialists in their sector | +1.09% | 1.81 | +0.23 / +1.97 |
| Specialists in their sector minus non-specialists | +2.04% | 2.20 | +1.47 / +2.62 |
| Specialists' purchases minus their exits | +1.68% | 2.74 | +1.18 / +2.19 |
| Top third minus bottom third by record | -0.48% | -0.63 | +0.48 / -1.46 |

- **An earlier record does not help.** The top third by earlier record did no better than the bottom third. This
  agrees with the earlier finding that a manager's edge does not carry from one period to the next.
- **The roster chosen with hindsight**: +6.74% a year (t 4.01; 1,225 purchases of 15 investors). A rule that could
  have been applied at the time (R-top) gives +0.82%. The gap of 5.9 points a year (t 4.3) is what hindsight adds.
  The roster's figure is not a test and never was.
- **The shape of the edge.** The average specialist purchase beat its similar stocks by 2.9 points over 12 months
  (90% interval +1.7 to +4.1), but the middle one lost 2.5 points and only 50.5% beat. The best tenth of the
  purchases carries almost four times the whole sum: the gain is a few large winners. At 24 and 36 months the
  average is +4.9 and +4.6 points.

## 5. By the specialist's home sector (described only; it decides nothing and never picks or drops a desk)
| Home sector | Purchases | Excess a year | t | Halves |
|---|---|---|---|---|
| Health care | 7,182 | +5.21% | 2.17 | +4.05 / +6.39 |
| Information technology | 4,595 | +1.84% | 0.92 | -0.00 / +3.70 |
| Financials | 3,780 | +0.82% | 0.69 | +0.61 / +1.02 |
| Energy | 1,772 | +2.92% | 1.94 | +2.04 / +3.81 |
| Consumer discretionary | 1,350 | +4.12% | 2.61 | +0.39 / +7.84 |
| Real estate (90 months) | 1,344 | +2.27% | 2.00 | +3.01 / +1.52 |
| Utilities (111 months) | 459 | -1.20% | -0.87 | -3.78 / +1.42 |
| Industrials (108 months) | 312 | +3.91% | 1.97 | +3.13 / +4.70 |
Three sectors have too few purchases to print. The pooled result is the starting assumption for a desk, not a
finding about it (registration section 4).

## 6. The study beside the live feed
- Scale agrees. The study has about 3,050 new purchases a quarter and about 2,050 pickers a quarter in 2023; the
  live feed, built from the SEC's own files with other code, has 2,800 to 3,900 and 2,183.
- The two differ in who counts as a specialist. Study (GICS sectors): 17% of picker quarters. Live (sectors read
  from SIC codes): 27% of pickers.
- They differ most in technology. In the study technology specialists make 22% of the specialist purchases; in the
  live feed 42% of the running ones. Technology is also where the study's line is weak (+1.8% a year, t 0.9,
  nothing in the first half). So on the hard-technology desk the live signal leans on a weak part of the result
  (financials and utilities are weaker still). The sector map stays as registered (16.7); a change would be a counted change with a
  referee's note and the user's yes.

## 7. Limits (from the report)
13F shows long US positions at quarter-ends, about 45 days late; purchases inside a quarter are dated to its end.
Similar stocks are matched on sector and size, not on style. Late amendments are not used, and the data has gaps.
One sample, 2011 to 2025, which earlier work has already looked at in other ways. Takeovers, mergers and spin-offs
make some false purchases and exits; these pull every line toward zero. Costs are not taken off.

## In plain terms
Following every stock picker's new purchases earns almost nothing. Following the purchases that sector specialists
make inside their own sector earned about 2.8% a year more than similar stocks, in both halves of the period, so
that signal gets a real weight at the start. A manager's good past record added nothing, and the hand-picked roster
looked far better than any rule that could have been applied at the time. The gain comes from a minority of big
winners, and it is weak in technology (the third weakest of the eight sectors printed), which is where the first desk sits.

Corrected on 2026-12-25, some hours after the first version: that version said "weakest in technology" and "the part of the result with
the least support". Financials (+0.82% a year) and utilities (-1.20%) are weaker than technology (+1.84%). Found by the
referee of registration v1.5. No figure changes.
