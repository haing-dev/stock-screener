# Purchase study: result (pooled figures)

2026-12-22. Registration `V04_REGISTRATION.md` addendum A19 (run record = item 12); trial T005; spec
`PURCHASE_STUDY_SPEC_v1.md`; module `tools/equity/wrds/eq_rev.py` 1.0.1 (code 436bb13779256284...); independent check
`CHECK_EQ_REV_1.0.0.md`.

This repository is public, so this note holds pooled figures and counts only. The report that names investors stays
on the user's PC (`Documents\Screenerdata\runner\results\eq_rev_v1.txt`, 179,897 bytes, sha256
`fe891ef264fd43c8f0d21931a29ddce8cba582c77eb715dcb8a3901ce36e23e1`); the write-up per investor is the private project
doc `claude/equity_purchase_study_2026-12-22.md`. The named list of purchases (`eq_rev_positions`) went to the user's
own computer and is read by nobody else.

## 1. Run

- Pull `eq_rev_pull_v1`: 2026-12-20 20:20 PC time. rev_s34 79,307 rows, rev_fac 302,863, rev_names 87,839; all pulls
  complete (52 s).
- Report `eq_rev_v1`: finished 2026-12-21 19:07 PC time at the fourth attempt (attempts 1-3 were broken off because the
  PC slept; no code error); 7 steps, 520 s; export `eq_rev_positions.csv.gz` (9,639 rows, 106 columns) downloaded to
  the user's PC by the runner.
- Plumbing: 189,025 stock-quarters; at the year-ends 2,771 to 2,950 stocks, 1,420 to 1,477 of them in the registered
  test universe; 50 matched cells (10 sectors) to 2015, 55 from 2016; median cell 51 to 59 stocks to 2015, 28 to 33
  after; at most 1.5% of stocks in a sector-wide group. Outcome figures over the whole stock set: beat 49.6%, top
  fifth 20.0%, bottom fifth 20.0%, mean excess +0.00 (12 and 36 months, and from the filing). Price factor direction
  -1, share factor +1. S1: 142 new-position flags dropped, 0 added against the reading from priced rows. S2: one
  quarter in which a filer number stops beside another (flags counted there 16 / 7); none in which one starts. New
  positions and additions agree with `eq_conv_v2` for the 15 investors in both jobs (additions identical; new positions
  0 to 15 lower, S1).
- Purchases: 9,639 (roster 7,745; control 1,894); 77% with measures at the quarter-end before the purchase quarter;
  72% with a 12-month outcome.

## 2. Roster pooled (16 investors) against the control group (6)

Excess = return minus the mean of the other stocks of the same quarter-end, sector and size fifth, in points. Beat =
share of purchases ahead of the middle matched stock. From the filing = from the month-end two months after the
quarter-end (a 13F is due 45 days after it).

| Set and window | Roster n | beat | mean | median | 90% interval | Control n | beat | mean | 90% interval |
|---|---|---|---|---|---|---|---|---|---|
| Profile sets, 12 months (HEADLINE) | 2,526 | 54.4% | +6.5 (p 0.0005) | +0.6 | +4.5 to +8.5 | 430 | 50.0% | -0.3 (p 0.5612) | -2.5 to +2.0 |
| Profile sets, 36 months | 2,212 | 53.2% | +15.4 | -2.0 | +9.5 to +22.2 | 368 | 46.2% | -6.7 | -11.9 to -1.5 |
| NEW1, the purchase quarter itself | 1,590 | 67.0% | +8.2 | +5.5 | +7.2 to +9.2 | | | | |
| NEW1, 12 months from the quarter-end | 1,562 | 55.1% | +7.5 | +1.5 | +4.9 to +10.3 | | | | |
| NEW1, 12 months from the filing | 1,540 | 54.4% | +7.1 | +0.6 | +4.0 to +10.6 | 320 | 50.3% | -1.0 | -4.2 to +2.1 |
| NEW1, 36 months from the quarter-end | 1,397 | 53.3% | +16.3 | -2.2 | +9.7 to +23.8 | 278 | 43.5% | -8.5 | -14.5 to -2.5 |
| NEW1, 36 months from the filing | 1,374 | 53.1% | +12.7 | -4.7 | +6.8 to +18.9 | 274 | 47.1% | -9.0 | -14.8 to -3.0 |
| NEW1, while held | 1,613 | 53.9% | +15.5 | +0.1 | +10.8 to +20.7 | 355 | 45.1% | -6.8 | -13.1 to -0.3 |
| NEW, 12 months | 4,460 | 51.3% | +4.0 | -1.7 | +2.2 to +5.7 | 1,194 | 50.5% | +1.6 | -0.4 to +3.8 |
| NEW, 36 months | 3,859 | 50.1% | +7.5 | -7.0 | +3.8 to +11.3 | 948 | 46.0% | -4.3 | -8.4 to -0.3 |
| CONV, 12 months | 2,596 | 54.5% | +7.2 | +0.9 | +4.9 to +9.8 | 592 | 46.6% | -2.7 | -4.7 to -0.8 |
| CONV, 36 months | 2,282 | 53.5% | +16.8 | -1.6 | +10.7 to +23.7 | 477 | 41.1% | -11.5 | -15.9 to -6.8 |

Profile sets by purchase years, 12 months: roster 2010-14 +2.6 (52.0% beat, n 921), 2015-19 +6.7 (53.8%, n 799),
2020-24 +10.7 (57.6%, n 806); control +3.2 / -0.9 / -3.5. Roster top fifth / bottom fifth of the matched group
24.5% / 17.2% (control 20.9% / 18.4%).

Equal-investor view: 13 roster investors have a measured headline; mean of their own headlines +6.1 points; 9 above
zero. Two investors and the pool clear the headline bar of 0.0015 (0.025 / 17 looks); three have fewer than 20
purchases with an outcome. Control: 6 measured, mean -0.4, 3 above zero.

## 3. The profile at the time of purchase (T2), pooled

Gap = median place of the purchases against stocks of the same sector and size (0.10 = ten percentile points). On
36 of 37 measures the pooled gap is between -0.03 and +0.06; the largest are margin swings +0.08, analysts +0.06,
capex / sales +0.05, sales growth 3y +0.04, volatility +0.04, 13F holders +0.04, size +0.04. No measure reaches the
weight floor of 0.10 (pooled P weights: none; pooled W weights: capex / sales +0.12 alone), so there is no pooled
score.

Worked minus did not (gap of the purchases that beat their matched stocks minus the gap of those that did not): within
0.03 on every measure over 12 months and within 0.05 over 36 months; the same split over the whole stock set gives
differences of the same size (up to 0.03).

## 4. Style against selection (T5), pooled

| | n | Purchases | Same-profile stocks (style) | Difference (selection), 90% interval |
|---|---|---|---|---|
| Roster, all years, profile from all purchases | 1,237 | +8.0 | -0.0 | +8.1 (+5.3 to +11.0) |
| Roster, check years, profile from the fit years | 437 | +9.3 | +1.2 | +8.1 (+4.1 to +12.2) |
| Control, all years | 287 | +1.9 | +2.6 | -0.7 (-5.3 to +4.4) |
| Control, check years | 63 | +0.7 | +9.1 | -8.4 (-15.9 to +1.1) |

## 5. Look-alike scores (T4), counts

Fit = purchases to 2016-12, check = purchases from 2018-03. Ten roster investors have a fit and a check set. Seven have
a P score (at least two weights), five a W score: 12 look-alike outcome lines = 12 tries under P1.

- Recall lift on the check purchases: 0.91 to 3.10. Five scores of three investors have a lift of at least 2.0 with
  the 90% interval above 1.25 (2.07 to 3.10).
- Look-alike stocks of those five scores, 12 months against matched stocks: -1.3 to +2.5 points, Newey-West t between
  -0.7 and +0.6; dates above zero 39% to 50%. Over all 12 lines: -1.3 to +3.1 points, largest t 1.0.
- **Paper candidates by the registered rule (spec 8.3): two**, both P scores of single investors (look-alike excess
  +0.5, t 0.18, and +2.5, t 0.59; beat share of the look-alike stocks 48.8% and 46.5%). They qualify by the letter of
  the rule; neither look-alike excess can be told from zero. Frozen as run: weights = `weights_from` of eq_rev 1.0.1
  on that investor's purchases to 2016-12; sha256 of the report's weight lines
  `2a8b89b1a2ae1812a9fd0fc2af1018222c0455a9f25caca6829c44bce6bef379` and
  `32c86cc5d92557e0d8df8b7792d8ea3c5a538113ff4951d3780b732dc6f71e8f` (names and weights in the private note). Judged
  on a live record only; no live record is built yet.
- Bar for any reading of the ten investors read so far, after this run: 0.025 / 22 = 0.00114. No look-alike line is
  near it.

## 6. Reading under the registration (spec section 8)

1. Nothing here promotes a screen. Rule v3 picked these investors on their 2011-2025 holdings returns; the check years
   lie inside the selection years.
2. "Ahead of matched stocks on history" (headline bar 0.0015): the pooled roster and two investors.
3. The roster's purchases beat matched stocks and the control group's did not, from the quarter-end and from the
   filing date. The middle purchase is close to its peers (median +0.6 over 12 months, -2.0 over 36): the mean is
   carried by the right tail.
4. The measures at the time of purchase do not carry the gain: same-profile stocks earned about what their peers
   earned, and purchases that worked did not differ on any measure from those that did not.
5. A score can find what some investors buy; the stocks it finds did not beat their peers.

## 7. Limits

- In sample (see 6.1). The gain rises toward 2020-24, the years the roster rule asked most of.
- 13F: US-listed long positions at quarter-ends. A new position of 1% of the book at quarter-end has, on average,
  already run ahead in the purchase quarter (67% beat, +8.2); a position that rose is more likely to reach 1%.
- Matched stocks remove sector and size only.
- Accounts are Compustat figures as restated today, dated by the announcement date (P6).
- The lift's interval resamples single purchases, which come in clusters, so it is on the narrow side.
- The score is a weighted sum of places on 37 measures; it catches combinations only in part.
