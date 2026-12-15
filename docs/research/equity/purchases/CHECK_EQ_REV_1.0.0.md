# Check of eq_rev 1.0.0 (purchase study), independent reviewer, 2026-12-15

**Verdict: APPROVED WITH CORRECTIONS** (two MUST-FIX items, both small; nothing blocks `pull()`; fix M1-M2 before
`report()` runs on real data).

Checked: `tools/equity/wrds/eq_rev.py` (sha256 c5c367ae..., seal code hash b49d9d3b...) against
`purchases/PURCHASE_STUDY_SPEC_v1.md` (sha256 fe049f9d...), V04_REGISTRATION R2, A4 and A19, `eq_conv.py`, the copied
engine parts (only their use was checked; the smoke test proves the copies identical), the two job files, the
seal-exempt entry and `tests/eq_rev_smoke.py` (runs, ends REV SMOKE OK, ~45 s). Probes are in the private scratch
folder `rev_check/` (setup.py, p1_measures.py, p2_t3_bounds.py, p4_books.py, p6_fix.py and their outputs).

## MUST-FIX

**M1. Count of looks leaves out the control pool (rule breach of spec 8.2).** `eq_rev.py:1712`. The bar is
`0.025 / (10 + ntr + tr)`; spec 8.2 says the look-alike lines of "P and W per checkable investor, the two pools" are
tries. The control pool's tries `tc` are printed but not added, so the printed bar is too lenient by up to two tries.
Fix: use `10 + ntr + tr + tc` in both places on that line (and in its wording). Add a smoke assertion that the
printed denominator equals 10 + the three printed counts.

**M2. Matched-group fallback is not "the other stocks of its sector" (spec 4; wrong groups when hit).**
`eq_rev.py:924` (`add_groups`). Groups are a partition: a stock whose cell has fewer than 11 stocks gets the label
"t|sector", but stocks of the same sector whose cell is big keep their cell label. So the fallback group is the
UNION OF THE SMALL CELLS ONLY, not the sector. Probe p4 (sector of 52 B stocks, cells 10/10/11/10/11): groups =
{fifths 1+2+4: 30 stocks, fifth 3: 11, fifth 5: 11}, i.e. a 30-stock group spanning non-adjacent size fifths. It
happens whenever a sector has 51-54 stocks at a quarter-end (cells differ by at most one, so N <= 50 gives the whole
sector correctly and N >= 55 gives proper cells); plausible for telecom before 2018. It changes x, pl, beat,
winner/loser, the c_/r_ places, the placebo draws and T5 for those stock-quarters. Fix (tested in p6_fix.py: N = 40,
52, 54 -> one sector group; 55, 80 -> five cells):
```python
n = E.groupby("cell").permno.transform("size")
small = (n < MIN_GROUP + 1).groupby(sd).transform("any")
E["grp"] = E.cell.where(~small, sd)
```
and state in the spec/registration that "a small cell" sends the whole sector-date to one group (the only partition
that matches "other stocks of its sector"). Add a smoke case with a 52-stock sector.

## SHOULD-FIX

**S1. A one-quarter price gap makes a held stock a "new position" and closes its spell.** `eq_rev.py:995-1023`
(`books`). "Held at the quarter-end before" and "filed" are read from the PRICED rows (`g`, after the inner merge
with `rev_fac` and `px > 0`). Probe p4/probe 7: a stock held every quarter whose CRSP quarter-end price is missing
once (halt, a quarter off N/A/Q, missing `mthprc`) is flagged new (and NEW1, with an outcome) the quarter after, and
its first spell is marked closed. eq_conv has the same behaviour, so this is faithful to the registered code but not
to spec 3 ("not held at the quarter-end before"). Fix: build `held_raw = set(zip(m.inv, qi_of(m.ym), m.permno))` and
`filed = set(zip(h.inv, qi_of(h.ym)))` from the 13F rows BEFORE the price merge; `new = havep & (inv, permno, qi-1)
not in held_raw`; `closed = (inv, x_qi+1) in filed and (inv, permno, x_qi+1) not in held_raw`. Log it as a
departure from eq_conv and print the number of events it changes (count only).

**S2. No guard for an investor whose set of filer numbers changes while it holds stocks.** `eq_rev.py:982`.
Shares are summed over filer numbers. Probe p4/probe 4 (two filers reporting the same book until 2018-12): shares
halve when one stops (no false flag, but additions in that quarter are hidden). The reverse (a second filer STARTS
while the first continues) doubles the shares of every overlapping stock and flags them all as additions (and as
conviction purchases when in the top five). The current list (Horizon Kinetics two filers to 2018-12, Duquesne
sequential with a gap) looks safe only if both Horizon numbers file from 2009-12; that is not checked. Fix: print
per investor the quarters where the set of filing numbers changes and the count of new/addition flags in those
quarters (counts only); if any start-of-filer quarter exists, compute additions per filer number and OR them.

**S3. A family with no measure present still counts in the score's family average.** `eq_rev.py:1309-1310`
(`score_rows`). `sc = tot / nfam` divides by every family with a nonzero weight even when the stock has none of
that family's measures. Probe 10: two stocks with the same places, the second without analyst data, score 0.12 and
0.08. This systematically moves stocks without I/B/E/S coverage (small, recent listings) away from the top fifth
when attention weights are positive and toward it when negative, inside a cell. The spec says "average over
families"; it does not say an empty family adds zero. Fix: `sc = tot / nfam_present` with `nfam_present` = number of
weighted families with at least one measure present for that stock; keep the "half of the weighted measures" rule.
The existing smoke expectations are unchanged by this (every family there has a measure present); add a case with a
whole weighted family missing. It is a spec wording choice, so record it in the registration either way.

**S4. "While held" beat is not the spec's beat, and winner / loser are missing.** `eq_rev.py:1134` and
`:1207-1208`. Beat is `own > median(others)`; spec 6 defines beat as place above 0.5. For an even number of other
stocks a stock between the two middle values counts as beat by the median rule but has place exactly 0.5. Spec 7 T3
also lists winner and loser shares for "while held"; the code prints "-". Fix: in the loop compute
`ph = ((oth < own).sum() + 0.5 * (oth == own).sum() + 0.5) / (len(oth) + 1)`, store it, and let `outcome_line` use
`pl = d.ph` for name "h" (beat = ph > 0.5, winner > 0.8, loser < 0.2).

## NOTES

**N1. `rev` and, when `rc_ibes2u` is unreadable, `fep` put I/B/E/S adjusted estimates against the price on the
basis of the LAST CRSP factor up to 2025-12** (copied `ibes_revision`, `eq_rev.py:853-864`). The I/B/E/S adjusted
basis is the pull date (2026); a stock that split in 2026 is off by its split ratio. No look-ahead in returns; a few
stocks' places are wrong. Print the count of stock-quarters whose permno has a 2026 split if this matters.

**N2. `nown` is missing at t = 2025-12** (`rc_s34sec` ends at rdate 2025-06, eq_recall SEC_YEARS). No purchase uses
t = 2025-12 (last q = 2025-12, tm = 2025-09), so no event is affected; the part-1 coverage line for nown is a little
low.

**N3. Report size.** Mock: part 1 26.6k characters, parts 2/3 26.7k/34.3k; a full investor block is ~10.5k (fixed
line count), so four full blocks plus T1 lines are ~45k, under the 60,000 cap with ~25% room. Do not raise BLOCK.

**N4. Runtime.** `build()` runs six times in eq_rev_v1 (five parts + positions). On the mock a build is ~5 s; on
195,000 stock-quarters and the full I/B/E/S and s34sec merges expect minutes each. Within the 3-hour watchdog; the
merges are the same as in eq_recall, which ran on WRDS.

**N5. Interval of the recall lift resamples purchases, not quarters** (as the spec says, `recall_of`). Purchases of
one quarter cluster, so the interval is too narrow; the spec's limit section covers p-values only. Consider saying
so next to the lift line.

**N6. Open spells broken by a missing filing end at the last quarter the position was reported**
(`eq_rev.py:1116`); spec 6 says "to the investor's last filing". The code's reading is the sensible one; write it
into the spec. Likewise `still_held_at_last_filing` in `positions()` is true for gap-broken spells; the label
should read "spell not closed".

**N7. `p03` docstring says t-11..t-1; the code (and spec "last twelve months") includes t** (`price_panel`). Only
the docstring is off.

**N8. T1 "first weight" is the median of the new positions' weights; for an investor with one new position it is
that holding's weight.** No company or identifier is printed, so output rules hold; worth knowing for the masked
public summary.

**N9. `price_direction` covers the price factor; `books()` assumes the share factor has the same direction (larger
in the past), which matches the stated CRSP fact and eq_conv.** A one-line check (AAPL 2020-06 vs 2020-09 share
factor ratio = 4 in `rev_fac`) printed by `report()` part 1 would make it explicit.

## What I verified and found correct

- Books against R2/A4 and eq_conv: summing over filer numbers, CUSIP -> permno at the quarter-end, weights over
  priced CRSP common lines incl. foreign, new = held now, not before, filed before; first filing and first filing
  after a gap give no new position (probe 5); addition >= 20% split-adjusted with the real factor direction;
  conviction a (rank <= 5) and b (bought value >= 1% of the book); spells and `closed`; x_qi -> yyyymm.
- Merge keys unique: E per (permno, t), g per (inv, permno, qi), events per (inv, permno, q) (probe p1).
- 37 measures: 27 of them recomputed by hand from the raw mock inputs for 5 stocks x 3 dates, 405 values, 0
  mismatches (probe p1: ey, sp, bp, roe, sg, ag, lev, gm, opm, fcfy, c01, ep, b01, mom, p02, vol, p03, r36, nown, n1,
  e04, size, fep, dy, s01, dopm, g02). As-of rules: quarterly rdq + 1 day else +45, stale 270 days; annual +90, stale
  550; estimates within 35 days before t; 13F holder count at t - 3; prices up to t. The smoke test's cut at 2016-12
  confirms no measure, place, cell or book flag moves.
- Places: percentile inside sector-date, group median with >= 5, r = p - median.
- Outcome windows: own months t+1..t+H via Rets.CL (leading zero column handled), filing start = months q+3..q+14,
  look-alike start = t+3; windows end by 2025-12. T3 NEW1 12-month line recomputed by hand for one investor: n 180,
  beat 92.8%, mean +21.0, median +17.6 = the printed line exactly (probe p2).
- Time split: fit purchases q <= 2016-12 with 12-month outcomes ending <= 2017-12; check purchases from 2018-03 with
  measures from 2017-12; look-alike outcome dates 2017-12..2024-09 (12 m) and ..2022-09 (36 m), first outcome month
  2018-04, last 2025-12; no shared month (probe p2).
- T5 benchmark: x12L at tm covers exactly the purchase's x12 months at q (200 purchases, difference 0; probe p2).
- Weights P/W and floors (0.72/sqrt(n)), D floor x sqrt(2), score family structure (apart from S3), look-alike top
  fifth with small-cell fallback by scored count, recall/base/lift and interval, sector-weighted look-alike outcome
  with NW lags 3 / 11, candidate rule (W if it qualifies, else P), pooled weights (>= 4 / 3 investors, |mean| >=
  0.10), pooled T5 with each investor's own profile.
- Placebo p: (1 + draws with mean >= observed) / 2001, one random OTHER member of the matched group per event,
  seed 20261210; quarter bootstrap keeps a quarter's purchases together.
- Seal: every input cut at 2025-12-31 on load; accounts announced after the seal dropped by `avail`; no month after
  2025-12 read; job files pass seal_check with the registered hash and export list.
- Output: report text holds counts, shares, medians, means, intervals and p-values; no company, ticker, CUSIP or
  permno (smoke test plus my reading of every `out()` call); `positions()` prints counts only.
- dtype robustness after the CSV round trip: gvkey via keynorm on both sides, cusip8, sectors as strings with ".0"
  stripped, numeric permno/yyyymm; empty investors handled ("no 13F holding matched").

## Gaps in the smoke test (add with the fixes)

The smoke test does not cover: the sector fallback with mixed cell sizes (M2), the count line (M1), a held stock
with a missing quarter-end price (S1), a second filer number starting mid-sample (S2), a stock missing a whole
weighted family (S3), the while-held place (S4), hand-checked measure values (probe p1 could be folded in), and the
report-size margin.

## Probes run (all in the private scratch folder rev_check/)

| Probe | Result |
|---|---|
| p1 measures by hand, 405 values | 0 mismatches; merge keys unique |
| p2 T3 NEW1 12-month line by hand | identical to the printed line |
| p2 fit / check / look-alike date bounds | as spec; no shared outcome month |
| p2 T5 window alignment | identical months (diff 0) |
| p2 report sizes | max part 34k on the mock; full block ~10.5k |
| p4 two concurrent filers (probe 4) | no false flags on exit; additions hidden; start case would flag (S2) |
| p4 missing filing quarter (probe 5) | correct: no new after the gap, spell open |
| p4 missing price one quarter (probe 7) | false new + NEW1 + spell closed (S1) |
| p4 sector of 52 stocks (probe 6) | 30-stock union of small cells (M2) |
| p4 score with a family missing (probe 10) | 0.12 vs 0.08 for the same places (S3) |
| p6 proposed M2 fix | whole sector for N <= 54, cells for N >= 55 |

Note on this check: the session was restarted part way; the scratch folder had been cleared, so the probe scripts
were rewritten and re-run (same results as before the restart for p1); nothing else was missing.

## In plain words

The code mostly does what the study's rules say, and I found no peeking at future data: every measure I
recomputed by hand matched, and the fit and check years share no month. Two things need fixing before the real run.
The line that counts how many tries were made leaves out the comparison group. And in a sector with 51 to 54 stocks,
some stocks get compared against an odd mix of small and large companies instead of the whole sector. Four smaller
fixes would make the results cleaner: stop a stock that briefly lacks a price from looking newly bought, guard
against a second fund number appearing, stop penalising stocks that analysts don't cover, and measure "beat while
held" the same way as everywhere else.
