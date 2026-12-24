# Forward purchase study: specification v1 (written 2026-12-24, before any code, pull or outcome)

Step 2 of NEW_SYSTEM_PLAN_v0.1 (user's go 2026-12-24: "pls proceed"). Registered as addendum A21 of
V04_REGISTRATION.md and trial T007. Module `eq_wf`, WRDS jobs `eq_wf_pull_v1` and `eq_wf_v1`.

## 1. Question
The purchase study of 22 December (A19) found that new 1%+ positions of the roster beat similar stocks by about 7
points a year from the filing date. The roster was chosen knowing those years, so that figure cannot be used. This
study asks what is left when the investors are chosen by rules that look only backward:
(a) do the new conviction purchases of ALL concentrated stock pickers beat similar stocks;
(b) do those of sector specialists inside their own sector;
(c) do those of pickers whose earlier purchases did well.
It sets the starting weight of the purchases family in the new system by the rule of section 8. It promotes nothing
and gives no label to any investor or screen.

## 2. Data
As A19 (eq_rev 1.1.0), unchanged: 13F holdings `tfn.s34` in their first filed version, quarter-ends 2009-12 to
2025-12; CRSP monthly returns with delisting returns; the stock set, sectors (GICS as of the date), size groups and
"similar stocks" of eq_rev. CRSP ends 2025-12. Where this spec is silent, eq_rev's definition holds; every departure
is listed in the "as built" note before the run.

## 3. Pickers (by structure only)
A manager-quarter (manager m, quarter-end q) is in the set when:
- m's filing for q holds between 5 and 150 stocks of the eq_rev stock set, worth $100 million or more together
  ("the book"; weights are shares of this book);
- m also filed for the quarter-end before q (so 'new' is defined);
- at least 8 earlier quarter-ends of m pass the count and value test (they need not be consecutive).
No list of names, no record and no outcome enters this set. The 16 roster investors are marked only for line 5.5.

## 4. Purchases and exits
- NEW1 (as A19): a stock with a weight of 1% or more of the book at q that m did not hold at the quarter-end before.
- Exit (the opposite signal): a stock with a weight of 1% or more at the quarter-end before q that m does not hold at q.
- Start of following: 2 months after the quarter-end (A19's "from the filing"; eq_rev `OUTC["12f"] = (2, 12)`).
  Horizons from that start: 3, 6, 12, 24 and 36 months. The 12-month one is "the outcome".
- Excess: the stock's return over the window minus that of its similar stocks, by eq_rev's own function, unchanged.
- A purchase counts in a line only when its window ends by 2025-12.

## 5. Groups (each fixed from data dated before the purchase is public)
5.1 All: every NEW1 purchase of a picker.
5.2 Specialists. Home sector of m at q = the sector with the largest mean share of m's book over the 8 most recent
    earlier quarter-ends of m that pass the test of section 3 (q itself is not used). m is a specialist at q when
    that mean share is 50% or more. S-own = purchases of specialists in their home sector; S-other = their other
    purchases; G = purchases of non-specialists. The same with 70% is reported as a second line (S70-own).
5.3 Record. For m at q: the earlier NEW1 purchases of m whose 12-month window from the filing start had ENDED by
    quarter-end q, that is purchase quarter-ends p with p + 14 months <= q. n = their number, r = their mean excess.
    m has a record at q when n >= 8. Shrunk record s = (n * r + 20 * g) / (n + 20), where g is the mean excess of all
    purchases of all pickers of m's class (specialist or not, as of q) whose window had ended by q. Pickers with a
    record at q are ranked on s into thirds: R-top, R-mid, R-bottom. Their NEW1 purchases at q fall in that group.
5.4 S-own and R-top together (described only).
5.5 Hindsight roster: NEW1 purchases of roster managers' manager-quarters that are in the picker set, same quarters.
5.6 Exits of All, of specialists in their home sector, and of R-top (the opposite signals).
Purchase quarter-ends: 2011-12 to 2024-09 for 5.1, 5.2 and 5.5; 2013-12 to 2024-09 for 5.3, 5.4 and the R-top exits.

## 6. Statistics
For every group:
- Event table: purchases, pickers, quarters; mean and median excess; share that beat their similar stocks; the mean
  at 3, 6, 12, 24 and 36 months with the number of purchases behind each; the mean with every quarter weighted
  equally; the share of the summed excess that comes from the best tenth of purchases; the same for the two halves
  (purchase quarter-ends to 2018-12, from 2019-03). Interval: 90%, by resampling purchase quarters 2,000 times.
- Calendar portfolio (THE DECIDING FIGURE): each month, the equal-weight mean, over all purchases of the group that
  are within their 12 months of following, of (stock return minus similar-stock return in that month). Mean times 12,
  t-value with Newey-West errors (6 lags, eq_rev `nw_se`), number of months, mean number of positions; months with
  fewer than 20 positions are left out and counted. The same for the two halves of the months.
- Differences as calendar portfolios: S-own minus G; R-top minus R-bottom; purchases minus exits for All, S-own, R-top.
- Line "tacit fitting": hindsight roster minus R-top, and minus All, as calendar portfolios.
Nothing else is computed. No measure of a purchased company, no look-alike, no screen.

## 7. What may be printed
Counts and pooled statistics only. No manager name or number, no company, no single purchase. A line with fewer than
30 purchases or fewer than 10 pickers prints "too few". The report stays on the user's PC; the public repository
gets the pooled result note.

## 8. Reading and consequence (fixed now)
Two candidate signals: S-own (5.2, 50%) and R-top (5.3). For each, "an edge is shown" when its calendar portfolio's
mean is above zero with t >= 2.0 over all months AND its mean is above zero in both halves.
- If an edge is shown for at least one: the purchases family starts at 40% (figures 40%, judgment 10%, sector
  drivers 10%); the candidate signals with an edge shown share it equally; the other is kept in the ledger at zero.
- If for neither: purchases start at 10% (shared equally by the two), figures at 70%, judgment 10%, drivers 10%.
- All (5.1), the 70% line, the combination, the roster, the exits and every difference are described and decide
  nothing. Opposite signals are recorded in the ledger from the first live month whatever this study shows.
- With two candidates and a bar of t 2.0 each, a family with no edge reaches 40% in about one case in twenty. After
  the start the yearly weight rule of the system registration takes over; this study is not repeated on new rules.
- Whatever the result, a second look with other thresholds (50%, 8, 20, thirds, 1%, 150) is a new registration and
  a counted change.

## 9. Order of work
Spec and A21 committed -> builder (code, a synthetic-data test that fails on look-ahead, job files, seal entry) ->
independent check on a copy with planted defects (the check counts only if it finds at least 2 of 3) -> corrections
-> "as built" note -> pull job -> report job (refuses to run while pulls are incomplete) -> pooled result note.

## 10. Known limits (before running)
13F shows long US positions at quarter-ends, 45 days late; purchases inside the quarter are dated to its end.
Similar stocks are matched on sector and size only. Managers that stopped filing are in the data (no survivor
filter), but s34 has gaps and late amendments are not used. The roster line is a comparison, not a test. One sample,
2011 to 2025, which the roster study and the scans have already looked at in other ways.

## 11. Amendment 1 (2026-12-24, after the independent check of the code, before any pull or outcome)
The check (CHECK_EQ_WF_2026-12-24.md) found that section 8 could be read two ways (its finding S5) and that the two
candidate signals are not independent (N1). Fixed now, with no data pulled and no figure seen:
- "Both halves" in section 8 means the two halves of the calendar months that the line keeps: the earlier half
  (rounded up) and the rest, as section 6 says for the calendar portfolio. The event-table halves (purchase
  quarter-ends to 2018-12, from 2019-03) are description only.
- A candidate signal has a reading only if its calendar line keeps at least 60 months. With fewer, no edge is shown.
- Each picker's record is shrunk toward the mean of its own class, so the top third by record leans to specialists
  when specialists did well. If an edge is shown for both candidates, that is one finding, not two. The weight rule
  of section 8 is unchanged.
- Added to the limits of section 10: a stock taken over between two quarter-ends counts as an exit whose following
  months carry the sector's return; mergers, spin-offs and gaps in the 13F data make some false purchases and exits.
  Both pull every line toward zero, the exit lines most.
Nothing else in sections 1 to 10 changes. Changes after a result: 0.

## 12. Amendment 2 (2026-12-24, after the checker's re-read, before any pull or outcome)
The re-read found that the signal the new system would weight was not the signal this study tests (its finding G2).
Two things are fixed here; the system registration (v1.1) carries the rest.
- Added to section 6, described only, deciding nothing: the S-own line split by home sector (one event line and one
  calendar line per GICS sector, the too-few rule as everywhere). The desks were chosen before this study (hard
  technology, then banks); these lines show where the pooled figure comes from.
- The live purchase signals of the system registration take the form this study tests: value 1 for the 12 months
  from the filing start, then 0. A 24-month form is recorded beside them at weight zero.
What the study cannot show is said plainly: its sectors are GICS, its stocks the 3,000 largest, its filings Thomson's
copy of 13F; the live signal uses the screens' SIC-based sectors, a desk's companies and the SEC's own 13F files. A
pooled edge over all sectors is taken as the starting assumption for each desk, not as a finding about that desk.
Changes after a result: 0.

## 13. Amendment 3 (2026-12-24, after the checker's final pass on the code, before any pull or outcome)
The final pass found that the too-few rule of section 7 could be undone by subtraction in the sector split of
section 12 (its finding X1): when one sector line is hidden, its number of purchases and its mean follow from the
S-own line and the printed sectors. Fixed here for the report's sector block:
- Hidden set: the sectors that are too few and have at least one purchase. While the hidden sectors pooled have
  fewer than 30 purchases or fewer than 10 pickers, the printed sector with the fewest purchases is hidden as well.
- Every hidden sector prints "too few" on its event line and on its calendar line, with no counts; a sector with no
  purchase prints the same.
The same holds for publication of the whole lines: All = S-own + S-other + G, and the three thirds make up the
pickers with a record. If one of those lines ever printed "too few", none of its sibling lines may be published.
The checker's confirmation of the corrected code (finding X2) adds two cases of the same kind, handled by this rule
until the module is next changed: (a) the two half lines under an event line: when exactly one half prints "too
few", the other half is not set against the whole line, not quoted and not published; (b) nested lines (S-own and
S70-own; R-top and its part that is also S-own): they are never set against each other, because what is left is no
registered line. A new version of the module prints both halves as "too few" in case (a).
The system registration is at v1.2 from the same pass (live form of the purchase signals, written before the pull).
Changes after a result: 0.

## 14. Amendment 4 (2026-12-24, after the first rehearsal of the live feed, before this study's report exists)
Section 12 says the live purchase signals take "value 1 for the 12 months from the filing start, then 0". That
stays true of each purchase. What changes is how a company is valued (system registration v1.3, section 16): by
the number of different pickers of the group with a running purchase of it, ranked across the desk. The yes/no
form is recorded beside it at weight zero. Reason: this study's unit is the purchase, and on the first desk a
purchase is not rare (counts of the rehearsal; no return and no figure of this study had been seen).
Nothing in sections 1 to 13 changes. The reading rule of section 8 is unchanged: where it gives a weight to a
candidate signal, the weight sits on that signal's count form. This study does not test whether more buyers is
better than fewer; no line is added for it.
Changes after a result of this study: 0. In the system's log this change is counted (1): it was made after the
live signal's spread had been seen.
