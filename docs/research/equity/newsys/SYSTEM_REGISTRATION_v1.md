# Desks: system registration v1.7 (2026-12-25)

Step 1 of NEW_SYSTEM_PLAN_v0.1 (user's go 2026-12-24). It fixes the rules of the new system before anything is
built on them. v1 was written first and then read by the independent checker of the forward purchase study
(CHECK_EQ_WF_2026-12-24.md, findings G1 to G10); v1.1 answers them, and v1.2 answers the four points of the
checker's final pass (section 15). No signal, weight, portfolio or study result existed at any of the three
versions; the study's data pull had not started.

## 0. Standing
- New equity work follows this file, not the recipe-by-recipe workflow (plans v0.3 to v0.5, gates of A10).
- Everything registered so far stays as history: A1 to A21, P1 to P8, the trial log, the seal.
- The six live screens and their sealed record are NOT touched: same rules, same hashes, first formation 2026-12-31,
  read on their live record only.
- Nothing here claims an edge. The desk records are the test.

## 1. Words
Desk: one sector's universe, signals, portfolio and record. Signal: one number per company per month-end scan.
Opposite: the same signal with its sign turned, recorded beside it. Family: P purchases, F figures, J judgment,
S sector drivers. Seat: one fixed job done by one model or script. Ledger: the append-only record.

## 2. Desks
- Hard technology (first): companies of the Triage panel at the scan with a SIC code in rule ZLA of
  tools/equity/verified/sectors.py, price $5 or more, $2m or more traded a day, market value known (175 on
  2026-06-30).
- Banks (second): universe and data fixed in an addendum at plan step 6 (OPEN-B).
- Biotech keeps its own desk in the crash-triage repository and is not in this ledger.

## 3. Ledger
Branch `desk-record`, append-only, never force-pushed, sealed like `screens-record` (the repository is public:
everything that names a company is encrypted with the site password; counts stay readable). Per scan: signal values,
seat outputs, family scores, combined score, portfolio weights, and at the next scan the returns. Each run writes a
manifest with the sha256 of every file, of the code and of the registry. A correction is a new dated row marked
'restated'; the old row stays. File layout and sealing code: OPEN-L.

## 4. Signal registry
`desks/registry.json`, append-only. Entry: id, family, desks, kind (level or event), plain definition, code file and
function with sha256, date added, id of its opposite, status 'weighted' or 'recorded' (weight zero). No entry is
deleted or edited. A changed definition is a new id; the old one keeps being computed beside it for 12 months.
Starting entries:
- P (event signals): P1 purchases of specialists in their home sector, P2 purchases of the top third by earlier
  record, in the form the forward purchase study tests: value 1 for the 12 months from the filing start, then 0.
  Recorded beside them at weight zero: their opposites (exits), the same two with 24 months, and P0 (all pickers).
  The live form is fixed in section 4a. It is the nearest public-data form of what the study tests (GICS sectors,
  the 3,000 largest stocks, Thomson's copy of 13F, all sectors pooled); the pooled result is the starting assumption
  for a desk, not a finding about it.
- F (level signals): one composite each for value, quality and momentum, from forms that screens/ver.py already has;
  the list is fixed in the registry before the first live month and no new form is written for the start (OPEN-F).
  The live screens' match scores are 'recorded', not weighted: they are near-copies of these ideas, and the sealed
  screens keep their own separate record.
- J (level signals): the judge's four scores (dominance, pricing power, management, cycle), its two business
  chances (sales growth speeds up, margin up), the name-only prior. The judge's stock-return chance is 'recorded'.
- S: desk-specific figures, defined at plan step 4 (OPEN-S).

## 4a. Purchase signals: the live form (fixed in v1.2, before any pull of the study)
Everything comes from the SEC's own files and the live panel. Nothing comes from WRDS: no list of pickers, no
record, no figure.
- Filing: a manager's first 13F-HR for quarter-end q. Amendments are not used (the study's source holds first
  versions).
- Stock of the book: a row of shares (not an option, not a principal amount) in the common stock of a company that
  files 10-K reports with the SEC and has a SIC code. Funds, trusts and depositary receipts are left out; a
  company's share classes are added up. Stated difference: the study's set is the 3,000 largest such stocks on the
  three main exchanges at $1 or more; the live set has no size rank.
- Picker at q: the book holds 5 to 150 companies worth $100 million or more together, at the values the filing
  reports; the manager also filed for the quarter-end before; at least 8 earlier quarter-ends pass the count and
  value test. This is counted on the SEC's 13F history, so it can be computed from the first live month. Values are
  read in dollars: a filing made before 3 January 2023 reports thousands of dollars and is multiplied by 1,000; a
  book that would differ about a thousandfold from the same manager's neighbouring quarters is flagged and left
  out, not guessed.
- NEW1: a company at 1% or more of the book at q that the manager did not hold at the quarter-end before. Exit: a
  company at 1% or more at the quarter-end before that the manager does not hold at q.
- Sector: one of the eleven sectors that screens/ver.py reads from a company's SIC code. Home sector and the 50%
  test as in section 5.2 of the study's spec (the 8 most recent earlier passing quarter-ends; q itself is not used).
- P1 for a desk company: a NEW1 purchase of that company by a picker whose home sector is the company's own sector.
  The test is per purchase, as in the study. A desk has no sector of its own.
- Timing: the signal is 1 from the month-end scan two months after q (the first scan after the 45-day filing
  deadline) to the scan 13 months after q: 12 monthly holding periods, the study's months q+3 to q+14. A filing
  that becomes public only after that first scan starts at the first scan after it is public and ends at the same
  scan as the others; it is not extended. The real filing date never starts a signal earlier.
- P2: a picker's record is built from public data only. It holds the picker's NEW1 purchases whose whole 12-month
  window lies inside the live panel's price files and has ended; excess = the stock's return over the window minus
  the equal-weighted return of the panel's companies of the same sector and size third over the same months; a
  stock whose price file stops inside the window counts to its last price and at that peer return afterwards; a
  purchase with no price file is left out (a tilt toward survivors, to be said beside every use). From there
  section 5.3 of the spec as written: at least 8 ended windows, shrinking by 20 toward the pooled mean of the
  picker's class, thirds among the pickers that have a record at the scan. P2 can be computed at a scan once at
  least 30 pickers have a record. No record, list or figure is taken from WRDS, and nothing is filled in from the
  study. Said plainly: with price files of about two rolling years, P2 may not be computable for a long time, or
  ever; if the study shows an edge for P2 alone, figures stay at 80 for all of that time (section 5).

## 5. Family weights at the start
By section 8 of FORWARD_PURCHASE_STUDY_SPEC_v1: purchases 40, figures 40, judgment 10, sector drivers 10; or
purchases 10, figures 70, judgment 10, drivers 10. Inside a family the 'weighted' signals share its weight equally.
Two cases are kept apart:
- A weighted signal that CANNOT BE COMPUTED at a scan, because its inputs do not exist yet (P2 until 30 pickers
  have a record; a judgment score before the judge's first run), passes its weight to the family's other weighted
  signals that can be computed; a family with none passes its weight to figures. The scan's manifest says so.
- A signal that can be computed and is EMPTY at a scan (no live purchase among the desk's companies) passes nothing
  on: by section 6 its family has no spread and adds nothing that month, and the other weights stay as they are.
So at the start: an edge shown for P1 alone or for both puts the purchases weight on P1; an edge shown for P2 alone
leaves figures at 80 until P2 can be computed; no edge shown puts the 10 on P1.
Weights are shares of influence: every family score is brought to the same spread before it is weighted (section 6).

## 6. Combiner (script)
Per desk and scan:
- Level signal: ranked among the desk's companies that have a value; r in 0..1 becomes x = 2r - 1; missing is 0.
- Event signal: x is the signal's value (1 while it runs, 0 otherwise; one company with several events counts once).
- Family score = mean of x over the family's weighted signals that can be computed.
- Each family score is standardised across the desk's companies (its mean taken off, divided by its standard
  deviation, cut at -3 and +3). A family with no spread at that scan adds nothing; its weight is not passed on.
- Combined score = sum over families of weight times standardised family score. Ties: the larger company first.
- What this does with a rare event, meant and said here so that it is no surprise: when few of a desk's companies
  have a live purchase, each of them stands near the cut on the purchases family (1 company in 175: +3; 18 in 175:
  +2.95; 35 in 175: +2.0). At a weight of 40 a live purchase then adds about 1.2 to the combined score, as much as
  the best possible figures score and far more than a usual one, so nearly every company with a live purchase is
  in the book while its signal runs. At a weight of 10 it adds 0.3, a nudge. That difference is what the rule of
  section 5 decides, and the cut at 3 is what bounds it.

## 7. Paper portfolio (script)
- Size N = 40 names (a quarter of the desk, rounded, when it has fewer than 160 companies). First scan: the N best
  on the combined score. Each later scan: a held name stays while its rank is 2N or better; the freed places go to
  the best-ranked names not held, until the book has N names again.
- Weight in proportion to max(combined, 0.05) divided by volatility (standard deviation of the last 12 monthly
  returns, at least 6, else the desk's median; floor at half the desk's median); 5% cap a name, the excess shared out
  pro rata; no cash. Returns open to open from the Triage return files, as the screens use. The reported net line
  charges 0.10% of traded value each way.
- Comparisons. Deciding: the book's place among 1,000 books built by the same rule from random scores (same desk,
  same months), and the book against its shadow built by the same rule from figures only. Reported: the desk's
  companies at equal weight and the sector's index funds. What holds when the two deciding comparisons disagree is
  part of the reading rule (OPEN-R).

## 8. Yearly weight rule
The starting weights hold until the first update in January 2028. The rule is registered BEFORE the desk's first
live month (OPEN-W). It must use ledger data only, pool across desks, shrink by fixed amounts (performance estimates
by half, correlations by three quarters, toward the pooled value), take costs off after shrinking, never delete a
signal, say how a judgment signal is compared with its shadows (measure and margin), and be simulated on no-skill
data before it is adopted. Nothing is demoted or promoted by any rule outside it.

## 9. Seats and what keeps them honest
| Seat | Who | Control |
|---|---|---|
| Packs, sealing, scoring, weights, portfolio | scripts in workflows | hashed in the manifest; no agent runs them |
| Judge | Opus, one call per pack, no tools | quote found word for word by script or the score is void; sealed before the next scan |
| Second judge | Sonnet, a fifth of the packs | same; watches for drift |
| Shadows | Sonnet: figures only; name only | monthly; the yardstick for the judge and the memory check |
| Sceptic and auditor | Fable, effort high | bear case and three dated yes/no forecasts on each desk's top 15, scored by script; quarterly audit of packs, briefs and code for leaks |
| Builder | Opus | builds from a written rule |
| Checker | a model other than the builder's | works on a copy with planted defects; the check counts only if it finds at least 2 of 3 |
- Decoys: in every judge run 5% of packs (at least 4) carry another desk company's figures under the true name. Once
  at least 20 decoy packs have been judged (pooled over runs), a judge whose scores follow the name and not the pack
  (rank correlation with its true-company scores more than 0.2 above that with the donor's) is flagged, and its
  scores are treated as a name-only signal.
- Memory check: a model version's forecasts on a past window count only if its name-only probe on that window covers
  at least 150 companies and the 90% interval of the rank correlation includes zero and lies inside -0.30..+0.30.
- A seat's model is not swapped silently: a new model is a new seat; the old one keeps running beside it for
  12 months (its clean test period grows every month).

## 10. What history may be used for
P and F: walk-forward studies on WRDS in the manner of A21 (every choice from earlier data, the opposite beside it,
no kills). J: only months after the model's cut-off, and the live ledger. S: as F when history exists. No back-test
of the combined book is called a test. A replay of P and F may be shown, labelled as description.

## 11. Reading the live record
No label in the first 12 live months. The reading rule is registered BEFORE the desk's first live month, with a
simulation of how often a no-skill book would pass it (OPEN-R).

## 12. Changes
Log: docs/research/equity/newsys/CHANGES.md, running count from 0. A change to a weight, a portfolio rule or a
registered definition after a result has been seen needs a referee's note by an independent agent first, and the
user's yes when it changes a reading or locked data. Closing an open item of section 13 after a live month of that
desk exists, or after the forward purchase study's report has been read where the item touches purchases, counts as
such a change. Code that carries out a rule already written here (how a filing is fetched, how a row is matched to
a company) is not an open item; where such code has to settle which purchases count, the choice and its reason are
logged in CHANGES.md, and after the study's report has been read it is counted.

## 13. Open items
| Id | What | Closed by |
|---|---|---|
| OPEN-L | ledger file layout and sealing code; the size group of every company at every scan (17.1), the seed rule and the hash of the random books (18.2) | closed in v1.6: section 24 |
| OPEN-F | the three figure composites from existing forms | closed in v1.5: section 20 |
| OPEN-S | sector-driver signals of the hard-technology desk | closed in v1.5: section 21 |
| OPEN-W | yearly weight rule | closed in v1.4: section 17 |
| OPEN-R | rule for reading the live record, with what holds when the two deciding comparisons of section 7 disagree, and how the lean of P1n to large companies is kept apart from skill (16.6) | closed in v1.4: section 18 |
| OPEN-P | closed in v1.2: the live form of P1 and P2 is section 4a; no list leaves WRDS | closed |
| OPEN-B | banks desk: universe, data, signals | plan step 6 |
| OPEN-V | check that 12 monthly returns exist for the desk's companies in the Triage files | closed in v1.6: section 24 |
| OPEN-M | manifest line: rank correlation of P1n with market value across the desk at every scan (16.6) | closed in v1.6: section 24 |

## 14. Changes from v1 (same day, before any result; checker's findings in brackets)
- Combiner: event signals enter by their value, not by a rank among the few companies that have one; family scores
  are standardised, so weights are shares of influence [G1, G8].
- Purchase signals take the tested form (12 months, then 0); the 24-month form is recorded only; the live form and
  what the study cannot show about a desk are written out; what happens to P2's weight at the start is spelt out;
  OPEN-P added [G2].
- The weight rule and the reading rule are due before the first live month, not after a year; closing an open item
  late is a counted change [G3]. The stand-alone rule that demoted a judgment signal after 12 months is dropped [G4].
- Deciding comparison = books from random scores and the figures-only shadow; the equal-weight desk is reported [G5].
- N is the size of the book; the keep-and-fill rule is written out [G6].
- Minimum numbers for the memory check and the decoys [G7].
- The live screens' scores are recorded, not weighted [G10]. G9 (wording of the study's "one finding"): no change
  to weights; the result note will say it.

## 15. Changes from v1.1 (same day, after the checker's final pass, before any pull or result)
- Section 4a added: the live form of P1 (which rows make the book, the $100 million test, sectors, the per-purchase
  home-sector test, timing by scans) and of P2 (record from public data only, when it can be computed). The route
  that foresaw a list of picker numbers leaving WRDS is dropped; OPEN-P is closed [final pass, point 4].
- Section 5: 'cannot be computed' (weight passes on) and 'empty at a scan' (nothing passes on) are kept apart.
- Section 6: what the standardised score does with a rare purchase is stated, with the numbers, as meant.
- Section 7 and OPEN-R: the rule for a disagreement of the two deciding comparisons belongs to the reading rule.
- Section 12: code that carries out a written rule is not an open item; a choice in it that settles which purchases
  count is logged, and counted once the study's report has been read.
- After the checker's confirmation of the code (same day, before any pull): the unit of the filing's values and how
  long P2 may stay out are written into section 4a.

## 16. Changes from v1.2 (v1.3, 2026-12-24): how a company's purchase signal is valued

Referee's note: REFEREE_V1.3.md (approved with corrections M1 to M6). Running count of changes after a result: 1.

16.1 What had been seen. The first complete rehearsal of the live feed on real SEC data (feed-1.2.0, run
51565539146, scan 2026-11-30), as counts only. A copy of its status is kept as
docs/research/equity/newsys/REHEARSAL_STATUS_2026-11-30.md (sha256 a0f12badd141b5f93734469f79651d82c118f21c4c383b4ed89b1f796a6bdf72).
On the hard-technology desk (169 companies) a P1 purchase runs for 96 companies and a P0 purchase for 143. Distinct
pickers behind the running P1 purchases: none 73 companies, one 30, two to four 26, five to nine 18, ten to
nineteen 13, twenty or more 9. Not seen: any return, any picker's record, any figure of the forward purchase study,
any name of a company or manager. The study's report did not exist. This is a change to a registered definition
after a result (the spread of the registered signal over the first desk) had been seen. It is counted. It did not
need the user's yes: no reading rule and no locked data change. She is told.

16.2 Section 4, purchases. A purchase runs as before: 12 monthly scans, by section 4a. Nothing in section 4a
changes except the one sentence of 16.3.
- P1n: for a company at a scan, the number of different pickers that have at least one running P1 purchase of it.
  A picker is one SEC filer number. A picker with two running purchases of the same company counts once. A purchase
  counts for all its 12 scans, whether or not the picker has sold since. Whether a purchase is a P1 purchase is
  tested once, at its own quarter-end, as section 4a says.
- P2n: the same for P2 purchases.
- Kind: count. This is a third kind beside level and event.
- P1n and P2n are the weighted purchase signals. Wherever section 5 of this file or section 8 of the study's spec
  puts a weight on P1 or P2, the weight sits on P1n or P2n. "Cannot be computed" holds for P2n as it did for P2.
- Recorded at weight zero, for good: P1 and P2 as yes/no (ids unchanged); P0 and its count P0n; the exits X1, X2,
  X0 and their counts X1n, X2n, X0n; the 24-month forms with their counts; buyers minus sellers N1 = P1n - X1n and
  N0 = P0n - X0n. Opposites: of P1n it is X1n, of P2n it is X2n, of P0n it is X0n. When a score is needed for a
  recorded count or difference, it is ranked by the rule of 16.4.

16.3 Section 4a, P2 (one sentence made exact). A purchase is a P2 purchase when its picker is in the top third at
the purchase's quarter-end, with the records as they stand then (section 5.3 of the study's spec). That is fixed
then. It does not move while the signal runs.

16.4 Section 6, new line. Count signal:
- Every company of the desk at the scan has a value. A company with no running purchase has the value 0. That
  includes a company that the feed found in no book. Zero is a value, not "missing".
- Rank the n companies of the desk from the lowest count (rank 1) to the highest (rank n). Companies with the same
  count all get the mean of the ranks they cover. r = (rank - 1) / (n - 1). x = 2r - 1.
- The rank is never taken among the companies that have a purchase only.
- If all counts are equal, every x is 0 and the signal has no spread. All counts zero is the "empty at a scan" case
  of section 5. A desk of one company has no spread.
- From there section 6 as written: family score, standardising over the desk's companies, the cut at -3 and +3;
  a family with no spread adds nothing and passes nothing on.
- When no company has more than one picker, this gives exactly the yes/no score of v1.2.

16.5 Section 6, the paragraph on a rare event. It stays as history. It holds only where few companies have a live
purchase. On the first desk the event is not rare. At the rehearsal scan the yes/no value would have stood at +0.87
(96 companies) and -1.15 (73 companies). The count form stands at about -1.03 with no picker, +0.07 with one,
+0.4 to +0.9 with two to four, +1.15 with five to nine, +1.5 with ten to nineteen, +1.7 with twenty or more
(highest +1.8). At a weight of 40 that is -0.41 with no picker, +0.03 with one and up to about +0.7 for the
most-bought companies. At a weight of 10 it is a quarter of that. So at 40 the purchases family does not put every
bought company in the book. It lifts the companies many specialists bought and lowers those none bought; one buyer
alone adds almost nothing. That is meant, and said here so that it is no surprise.

16.6 Limits, said plainly.
- The purchase is the study's unit: a company bought by five pickers enters the study's portfolio five times. So
  the count is nearer to the tested form than yes/no. But the study does not test whether more buyers is better
  than fewer. None of its lines is split by the number of buyers. Only this ledger can show it: P1 and P1n are
  recorded side by side.
- The study measures each purchase against stocks of the same sector and size. The desk rank does not. Large and
  popular companies collect more purchases, so P1n leans to them. The manifest of every scan prints the rank
  correlation between P1n and market value across the desk. The reading rule (OPEN-R) must say how this lean is
  kept apart from skill.
- Ranks flatten the top: thirty buyers count little more than twenty. The study's portfolio does not flatten.
- The count is of pickers, not purchases. A picker that buys, sells and buys again counts once here and twice in
  the study.
- One scan of one desk was seen.

16.7 Not changed, though the counts show what they mean. Sectors (SIC-based), the 50% test and the home sector
stay as section 4a has them. At 2026-09-30 information technology is the home sector of 1,333 of 2,183 pickers and
of 290 of 591 specialists. Of 2,691 running P1 purchases in the panel, 1,124 are in information technology and 854
in health care; in six sectors P1 hardly exists. So on this desk P1 is the purchase signal of funds that hold half
their stock book in technology. The study's lines by sector decide nothing and move neither this form nor the
desk, whatever they show.

16.8 Sections 5, 7 and 8: no rule changes. The study's reading rule (its section 8) is unchanged: it sets the
weight of the family, not the form.

16.9 This section, its row in CHANGES.md and amendment 4 of the study's spec were committed before the forward
purchase study's report existed. After the report has been read, any further change to the form of a purchase
signal needs a new referee's note and the user's yes.

16.10 Lead's line, added with the referee's point on open items (not part of the referee's text). OPEN-W (yearly
weight rule) and OPEN-R (reading rule) touch purchases in the sense of section 12. They are to be closed before the
forward purchase study's report is read. If the report is read first, closing them is a counted change and needs a
referee's note. New open item OPEN-M: the manifest line of 16.6 (rank correlation of P1n with market value across
the desk at every scan), built with the combiner in plan step 5.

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

## 19. The start, as the study's report gives it (2026-12-25; a record, not a change)
The forward purchase study's report was read on 2026-12-25 at 03:29:43 UTC, after sections 17 and 18 were on
origin/main (FORWARD_PURCHASE_STUDY_RESULT_2026-12-25.md, section 0). Its section 8 reading is case A: an edge is
shown for purchases of specialists in their home sector (+2.77% a year over similar stocks, t 2.69, both halves
positive) and not for purchases of the top third by earlier record (+0.82%, t 0.89). By section 5 and 16.8 the
starting weights are: purchases 40, all on P1n; figures 40; judgment 10; sector drivers 10. P2n is recorded at
weight zero. From this reading on, a change to a registered definition that touches purchases is a counted change
with a referee's note first, and the user's yes where it changes a reading (section 12, 16.9, 18.8).

## 20. Figure composites (v1.5, 2026-12-25; closes OPEN-F)

Referee's note: REFEREE_V1.5.md (approved with corrections M1 to M16). Running count of changes after a result: 1,
unchanged.

20.1 Source. The forms are those of screens/ver.py at engine ver-live-1.1.0 (MEAS, account_measures, value_of). They
are computed for the desk's companies at the scan as the live screens compute them: accounts as filed before the scan
day, market value and price of the scan. No form is written for the desk.

20.2 F1, value. Four forms. High is good for each. ey: operating earnings against the whole value of the company.
fcfy: free cash flow against market value. ep: net profit against market value. bp: book value against market value.

20.3 F2, quality. Seven forms. High is good for three: roc (return on capital), fcfm (free cash flow against sales),
opm (operating margin). Low is good for four: s01 (loss years in the last ten), s02 (swings of the operating margin
over ten years), b01 (net debt against a year's cash earnings), c04q (share count against three years ago).

20.4 F3, momentum. One form. High is good. p03: the price against its 12-month high. It is the only momentum form the
engine has. The 12-month price change is in the panel, but it is not a form of the engine, and section 4 allows no
new form at the start. Said plainly: a third of the figures weight rests on this one price ratio.

20.5 A form's x. The form is ranked among the desk's companies that have a value for it at the scan, the lowest value
first. Equal values get the mean of the ranks they cover. r = (rank - 1) / (n - 1). x = 2r - 1. Where low is good,
the sign of x is turned. With fewer than two values, or with all values equal, every x is 0.

20.6 A composite's value. It is the mean of x over those forms of the composite that the company has. The company
must have at least half of the forms: 2 of 4 for F1, 4 of 7 for F2, 1 of 1 for F3. Otherwise it has no value. The
composite is then a level signal of section 6: it is ranked again among the companies that have a value, and a
company without a value gets 0 there.

20.7 Equal values. For every level signal of sections 20 to 22, equal values get the mean of the ranks they cover, as
16.4 says for counts. Section 6 did not say.

20.8 Status. F1, F2 and F3 are weighted. They share the figures weight equally (section 5). The opposite of each is
recorded. Recorded at weight zero, each with its opposite: F4 growth (gr3, sg, g02, dopm; high is good; at least 2 of
the 4), F5 size (size; high), F6 capital spending against sales (c01; high). So each of the engine's 18 forms sits in
exactly one entry. The live screens' match scores stay recorded (section 4).

20.9 Registry. This section is the list that section 4 asks for. It must be on origin/main before the scan day of
the desk's first scan (24.6). The entries themselves go into desks/registry.json, with the sha256 of screens/ver.py,
before part 1 of that scan is sealed (24.7). A changed list of forms, a changed direction or a changed form of the
engine is a new id (section 4).

20.10 What had been seen when this was written.
- The judgment pilot set plain figures of the 40 largest desk companies against the stock's return from 30 June to
  30 November 2026. The rank correlations were: net profit against market value +0.57; the price against its
  12-month high -0.44; the 12-month price change -0.76; price to sales -0.34; gross margin +0.15; size +0.06. A
  return on capital, in the pilot's own form and not the engine's, had +0.22.
- The replay of the live screens, seen at their first run on 2026-12-22. It covers the eight quarter-end lists from
  2024-12-31 to 2026-11-30, at equal weight, before costs, with the criteria as they stood that day. The lists
  returned: v_zla +61.8%, v_nyg +42.3%, v_kan +42.2%, v_rob +23.4%, the older recipe screen kan +14.8%. All
  companies of the screens' set returned +27.8% and SPY +27.3%. The screen v_zla picks inside the field of rule ZLA,
  which is this desk's own field. Its list held 7 to 9 companies. Its five criteria are forms of the engine: fcfm
  high, dopm high, b01 low, c04q low, size high. The screens' criteria had been fixed with these years in view. The
  record gives no return of the field itself over those lists. So it does not say how much of the +61.8% is the
  sector and how much is the choice inside it. The plan that named this desk as the first is of 2026-12-23.
- The reference book on WRDS, 2010 to 2025, whole market: book to price had the wrong sign.
- The counts of 20.11.
Not seen: any of the three composites set against a return.

20.11 Cover at the two scans counted (2026-06-30 and 2026-11-30; counts only). F1: 175 of 175 and 164 of 164
companies. F2: 168 and 159. F3: 175 and 164.

20.12 Said plainly. The lists were not picked on those results. Every form of the engine went to the idea it
belongs to, at equal weight. The results seen speak for some forms and against others.
- For. Three of the seven forms of F2 are criteria of the screen v_zla, with the same direction: fcfm, b01 and
  c04q. Its list had done far better than all companies in the replay. The three are in F2 because they are quality
  forms, like the four others. Together they carry about 6 of the 100 points. The least plain of them is c04q. It is
  also the criterion that most of the screens share. It carries about 2 points.
- Left out. The two other criteria of v_zla, dopm and size, are recorded at weight zero (F4, F5). So is the
  screen's own match score (section 4). So are the growth forms and capital spending, which the screen v_kan uses.
- Against. The price against its high stayed in F3 with "high is good". The pilot's figure for it was -0.44, and
  the screens that use it ask for a low value. Book to price stayed in F1, though the reference book had it with
  the wrong sign.
The forms of screens/ver.py were written for these screens. So any composite made from them shares forms with a
screen. A neutral person bound by section 4 would have made the same lists.

20.13 Limits. ey has no value where market value plus net debt is zero or less. b01 has no value where cash earnings
are zero or less, so a loss maker is not ranked on its debt. A company with four to six quality forms is averaged
over fewer forms than a company with all seven.

## 21. Sector drivers of the hard-technology desk (v1.5, 2026-12-25; closes OPEN-S)

21.1 Source and cut. Balance-sheet lines come from the SEC's company-facts file of each desk company, fetched at the
run. Only entries filed before the scan day count. Where the same line for the same date was filed more than once
before the scan day, the entry filed last counts. Only values in US dollars are read. Quarter sales are read as the
pack's quarterly table reads them (22.3).

21.2 Dates. q is the company's newest quarter-end with quarter sales that lies no more than 200 days before the scan
day. y is the quarter-end with quarter sales nearest to 365 days before q. It must lie within 10 days of that. A
balance-sheet value "at q" or "at y" is the value dated within 6 days of that quarter-end. A company without q or y
has no value.

21.3 S1, stocks of goods against sales. Weighted. LOW is good: stocks of goods falling against sales. The opposite is
recorded. The line is the first of these tags that has a value at q: InventoryNet, InventoryGross (us-gaap),
Inventories, CurrentInventories (ifrs-full). The same tag is read at y. S1 = (stocks at q / sales of the quarter
ending at q) divided by (stocks at y / sales of the quarter ending at y). All four numbers must be above zero.

21.4 S2, order book against sales. Weighted. HIGH is good: orders growing against sales. The opposite is recorded.
B is the first of these five forms that is above zero at q and at y:
1. RevenueRemainingPerformanceObligation (orders still to deliver);
2. ContractWithCustomerLiability;
3. ContractWithCustomerLiabilityCurrent plus ContractWithCustomerLiabilityNoncurrent;
4. DeferredRevenue;
5. DeferredRevenueCurrent plus DeferredRevenueNoncurrent.
In forms 3 and 5 the current part must be on file at the date. A non-current part that is not on file at that date
counts as zero. The same form is used at both dates. S2 = (B at q / sales of the quarter ending at q) divided by
(B at y / sales of the quarter ending at y). Both sales must be above zero. The ledger keeps which form each company
used.

21.5 Recorded at weight zero, each with its opposite.
- S3, gross margin: gross profit over sales for the quarter ending at q, minus the same for the quarter ending at y.
  Tag GrossProfit (us-gaap or ifrs-full). High is good.
- S4, capital spending against sales: capital spending of the four quarters ending at q over the sales of the same
  four quarters, divided by the same for the four quarters ending at y. The first of these tags with a value:
  PaymentsToAcquirePropertyPlantAndEquipment, PaymentsToAcquireProductiveAssets (us-gaap),
  PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities (ifrs-full). Low is good.
- S5, receivables against sales: as S1, with the first of AccountsReceivableNetCurrent, ReceivablesNetCurrent
  (us-gaap), TradeAndOtherCurrentReceivables, CurrentTradeReceivables (ifrs-full). Low is good.

21.6 Signals. S1 to S5 are level signals of section 6. A company without a value gets 0 there. S1 and S2 share the
sector drivers' weight equally (section 5).

21.7 When an S signal cannot be computed. At a scan where the company-facts files of fewer than 90% of the desk's
companies could be read, or where fewer than a quarter of the desk's companies have a value for the signal, the
signal cannot be computed. Section 5 then applies: its weight passes to the other weighted S signal, and with none
to figures. The manifest says so.

21.8 Cover at the two scans counted (counts only). S1: 161 of 175 and 157 of 164 companies. S2: at most 129 and 122
(orders still to deliver 62 and 59, deferred revenue 67 and 63). The count for S2 did not test that sales exist at
both dates.

21.9 What had been seen. Counts only: no figure of any company's stocks of goods, orders or deferred revenue. The
plan of 23 December named "stock-building against sales, order trends" for this desk. It was written with the
pilot's result and the replay of 20.10 known. Neither holds anything on stocks of goods or orders. The exact forms
and the two directions are fixed here. They are starting beliefs, not findings.

21.10 Limits, said plainly. Orders still to deliver are not the whole order book: many companies leave out contracts
of a year or less. Deferred revenue is money taken before delivery, mostly for service contracts. It is a weaker
stand-in, and the two are ranked together. Both signals set one quarter against the same quarter a year earlier, so
one odd quarter moves them. A value stays until the company files again, and it falls away 200 days after q. No
history is used now. A walk-forward study of S1 and S2 on WRDS may be registered later (section 10).

## 22. Judgment in detail (v1.5, 2026-12-25)

22.1 Standing. This section fills what sections 4 and 9 left open for the judgment family. It was written before any
judge ran from a workflow and before any decoy or shadow output existed.

22.2 Packs (script). For each desk company and scan a script builds up to three packs from the SEC's files: full,
figures and name. Only filings and facts filed before the scan day are used, for the reports and for the accounts
alike. A pack holds no price, no market value, no return, no rank against other companies and no scan day. A pack's
identity is the sha256 of its text.

22.3 The parts of a pack.
- Header: the company's name as the SEC had it on the scan day (from the SEC's list of earlier names with their
  dates), its ticker in the panel at the scan, its industry group.
- Three lines. "Newest quarter in the accounts: ends D." Then "Sales chance: asked." or "Sales chance: not asked."
  Then "Margin chance: asked. The same quarter a year earlier ended D2." or "Margin chance: not asked."
- Figures as filed, under the headings 'Annual', 'Quarterly' and 'Other'. Annual: four fiscal years with sales,
  growth and operating margin. Quarterly: the last six quarters with quarter end, sales, growth on a year earlier
  and operating margin. Sales are the line the accounts use for the latest fiscal year. Quarter sales are
  three-month figures, or a cumulative figure minus the cumulative figure with the same start that ends a quarter
  earlier. Other: one line with gross margin (gross profit over sales for the last four quarters), return on
  capital, three-year sales growth, share count change, net debt to cash earnings and free cash flow margin (the
  engine's roc, gr3, c04q, b01 and fcfm). All of it comes from the accounts.
- Report excerpts, under the heading 'Report excerpts'. From the newest 10-K filed in the 460 days before the scan
  day: the opening of the business section (1,300 words), a competition excerpt (500), the opening of the risk
  factors (300), the opening of management's discussion (1,000). From the newest 10-Q filed after that 10-K: the
  opening of management's discussion (900). Each excerpt's heading names the form and the end of its period.
- Plain characters. When a pack is built, a fixed table turns typographic quotation marks, apostrophes, dashes and
  spaces into plain ones. The same table is applied to a quote when it is checked (22.10).
The full pack holds all four parts. The figures pack holds the header, the three lines and the figures. The name
pack holds the header and the three lines.

22.4 Companies without a full pack. There is no full pack and no figures pack when there is no such 10-K, when there
are no accounts, or when the business section found has fewer than 800 words. The company still has a name pack. Its
two chance lines then say "not asked". Without accounts its first line says "Newest quarter in the accounts: none."

22.5 When the chances are asked. The sales chance is asked when two things hold. The newest quarter of the table has
a growth figure. And it ends on or after the period end of every report excerpted, where a difference of up to 6
days counts as the same day. A report newer than the table would give the answer away. The margin chance is asked
when the same holds and the table has an operating margin for the quarter that ended three quarters before the
newest one (274 days earlier, within 10 days). The three packs of a company carry the same three lines.

22.6 What can change a pack. A filing by the company. A change of its ticker in the panel, of its name in the SEC's
record or of its SEC industry code. A correction in the SEC's own files. A new version of the pack builder: its
sha256 is in the manifest, and the change is logged in CHANGES.md. Nothing else. Passing time alone can end a pack
(the 460 days of 22.3). For a 10-K filed very late it can also empty the 'Other' line, because the engine drops
accounts whose year end is more than 640 days back.

22.7 Seats, models and texts. Judge: claude-opus-5-5. Second judge: claude-sonnet-5-5. Figures-only shadow and
name-only shadow: claude-sonnet-5-5. One call per company and seat: the brief, then the pack. {TODAY} in the brief
is the scan day of the round. Brief desks/briefs/judge_v1.md serves the judge, the second judge, the figures-only
shadow and the decoys. Brief desks/briefs/name_v1.md serves the name-only shadow. System text
desks/briefs/system_v1.txt serves every seat. Effort medium for every seat. The three texts are those of annex A of
the referee's note, frozen by 22.21.

22.8 Runs. A run is made by the Claude command line tool with an empty tool list, no servers, a new empty folder and
a new home, as macro/forecasts/ai.py does it. The tool's version is written into the manifest.

22.9 A valid run. Its start record lists no tools and no servers. It has exactly one assistant turn and no tool use.
It has no error. Its main model is the seat's model. The reply is exactly one JSON object; one code fence around the
object is allowed and nothing else. The object has the keys of the brief; other keys are not read. The four scores
are whole numbers from 1 to 5. p_beat, and each business chance the pack asks for, is a number from 0.02 to 0.98. A
business chance the pack does not ask for is not read. An output whose `outside` is not "none" is used like any
other; the manifest counts them. An invalid run is made again at most twice in the same round. A start record that
lists a tool or a server, or a main model other than the seat's, stops the round.

22.10 Quotes. They are checked for runs on a full pack: judge, second judge and decoys. A score counts only if its
quote is one stretch of 4 to 30 words found word for word under 'Report excerpts' of that pack. Runs of white space
count as one space, and the table of 22.3 is applied. Nothing else is changed. Otherwise that score is void. The
run's other scores and its chances stand. For a run on a figures pack or a name pack no quote is read. Said plainly:
the check shows that the words were copied from the report. It does not show that they support the score.

22.11 Rounds. There is one round for each month-end scan day of the desk (24.1). A round only makes seat outputs
and puts them into the store (22.23). It is not the run of 24.7. It comes before that run, and it may take several
workflow runs (22.22). Calls are made in this order of seats: judge, name-only shadow, figures-only shadow, second
judge, decoys. Inside a seat the companies come in the order of sha256("order|" + scan + "|" + SEC number). That
order does not know size. The round closes when the run that makes part 1 of the scan first starts (24.7), and at
the latest at the end of the tenth day after the scan day (UTC). After the close the round makes no more calls. An
output whose run ended after the close is not used for that scan. It can be in use from the next scan on (22.13).
The run that makes part 1 reads the outputs as they stood at the close. A later try of that run reads the same
outputs. So a scan that is sealed late (24.7, 24.8) still takes only replies made in its first ten days. The
reason: a figure can be computed again from the files of the scan day, and a model's reply cannot. Where this
section counts scans or rounds, it counts the panel's month-end scan days by the calendar, whether a scan was made
or not (24.9).

22.12 Second judge. Of the full packs judged afresh in a round, the second judge gets those for which
sha256("second|" + scan + "|" + SEC number), read as a number, is divisible by 5.

22.13 Carrying. Every output is kept with its seat, its company, the sha256 of its pack and the scan of its round.
At scan t the output in use for a seat and a company is found in this order.
1. The newest valid output of that seat for the company's pack as it is at t, if it was made at t or at one of the
   five scans before t. The seat is the same when model, brief and system text are the same; the brief is compared
   before {TODAY} is filled in.
2. Otherwise the newest valid output of that seat for an earlier pack of the company, if it was made at one of the
   three scans before t.
3. Otherwise none.
The round of scan t calls a seat for every company that has a pack for that seat and no output by line 1. So an
output is used for at most six scans, and an output for an earlier pack stands in for at most three. This is what
"monthly" in section 9 means for the shadows: a value at every monthly scan, from a fresh call whenever the pack has
changed or six scans have passed. A fixed model given the same pack again adds only noise.

22.14 Signals. J1 to J4: the judge's scores for dominance, pricing, management and cycle. J5 and J6: the judge's
p_accel and p_margin. J7, the name-only prior: the name-only shadow's p_beat. All seven are weighted level signals.
High is good. The opposite of each is recorded. A company has a value for J1 to J4 when the judge's output in use
(22.13) has that score and the score is not void. It has a value for J5 or J6 when that output has the chance. It
has a value for J7 when the name-only shadow's output in use has p_beat. Recorded at weight zero: the judge's
p_beat; every output of the second judge; every output of the two shadows other than J7. A decoy's output is never a
signal and is never carried.

22.15 When a J signal can be computed. Two things must hold at the scan. First, at least 80% of the desk's companies
that have a full pack have a value for the signal (for J7: 80% of the desk's companies). Second, in each half of the
desk by market value at least half of the companies have a value. The halves follow the order of 17.1; the larger
half takes the odd company. Otherwise the signal cannot be computed at that scan, and section 5 applies: its weight
passes to the family's other weighted signals that can be computed, and a family with none passes it to figures. The
manifest prints, for each J signal, the number of companies with a value in each half and in each industry group.

22.16 The shadows' outputs. The figures-only shadow gives an output for every company with a figures pack. The
name-only shadow gives an output for every desk company. Its four scores and two business chances count as outputs
of the seat only for companies that have a full pack at that scan. Its p_beat counts for every desk company. So the
three plain books of 17.5 are built over the same companies. This fills what 17.5 calls "that shadow's own outputs".
It does not change the rule of 17.5.

22.17 Outcomes, by script. An output is scored once, however many scans it was in use.
- p_accel and p_margin are scored when the quarter after the pack's newest quarter is in accounts filed before a
  later scan day. Sales chance: yes when that quarter's growth on a year earlier is higher than the growth the pack
  showed for its newest quarter. Margin chance: yes when that quarter's operating margin is higher than the operating
  margin of the same quarter a year earlier, both as filed by then. If the quarter is not on file seven scans after
  the output's scan, the chance is unresolved, and it is counted as such.
- p_beat. The window is the six months that start at the output's scan day and at the five month-end scan days
  after it (24.1): as a rule twelve periods, which must join as 24.2 says. A company's return for the window is the
  product of (1 + period return) over the periods, minus 1. A period without a return of the company's own is
  filled as 24.3 says, with the size groups that 17.1 gives on the output's scan day, kept for the whole window.
  The outcome is yes when the stock's return is above the median of the desk's companies of that scan day. It is
  scored in the yearly note, and never before the scan at which the sixth month ends is sealed or can no longer be
  made (24.6, 24.7, 24.9). The note says how many outcomes rest on a filled period. The judge's p_beat is recorded
  only.
- For each seat the yearly note prints the rank correlation of each chance with its outcome, and the Brier score
  (the mean squared miss of the chances) beside that of a constant at the rate that happened. These records move
  nothing.

22.18 Drift watch. At each round the status prints the rank correlation of the four-score total between judge and
second judge over the packs both have judged in the last six rounds, scores as replied. With fewer than 20 such
packs nothing is printed. Below 0.6 it is flagged. A flag moves nothing by itself.

22.19 Decoys. This makes the sentence of section 9 exact.
- What a decoy is. One extra call to the judge. The file is the donor's full pack with one change: the header is the
  true company's. Figures and report excerpts are the donor's. The quote rule of 22.10 applies to it.
- How many. In every round: 5% of the full packs judged afresh in the round, rounded up, and at least 4. Fewer only
  when fewer than twice that many companies are eligible.
- Which. Eligible are the desk's companies with a full pack at the scan and a judge's output in use after the
  round's judge calls. They are put in the order of sha256("decoy|" + scan + "|" + SEC number). With k decoys, the
  first k are the true companies and the next k are the donors, paired in that order.
- Reading. A reading is made when the seat's valid decoy outputs, pooled over rounds, first number 20, 40 and 80,
  and then at every further 40. a is the rank correlation, over the decoys, of the decoy's four-score total with the
  judge's total for the true company's own pack. b is the same with the judge's total for the donor's own pack.
  Totals are of scores as replied, from the outputs in use at the decoy's scan. The 90% interval of a minus b comes
  from 2,000 resamples of the decoys, with a seed fixed in the code. The judge is flagged when a minus b is more
  than 0.2 and the lower end of the interval is above zero. Between readings nothing is read. Each reading prints
  a, b, the interval and the number of decoys.
- What a flag does. Nothing by itself. It moves no weight and changes no status: sections 8 and 17.8 allow no
  demotion outside the yearly rule. "Treated as a name-only signal" in section 9 means three things. From that scan
  on, and until a later reading is not flagged, the manifest and every note print "follows the name on decoys"
  beside J1 to J4. The sceptic seat reviews the texts, the packs and the decoy outputs at its next quarterly audit.
  And 17.5 already measures the judge against the name-only shadow with a margin of zero, so a judge that only
  follows the name earns nothing in the yearly rule. Any change that follows a flag is a registered change (section
  12).
- If more than a quarter of the decoy calls behind a reading ended invalid, the status says that the decoy does not
  work as built.
- Why the whole pack. A decoy with the donor's figures and no report text was tried on invented scores (referee's
  decoy_sim.py). Such a file says nothing on dominance or management, so a careful judge leans on the name, which
  the brief allows. Take a judge that reads its own packs and stands half way on such a decoy. Read as section 9
  stood, it was flagged in 23% of looks at 20 decoys, 16% at 40 and 8% at 80. Read every month, it was flagged in
  38% of records within three years. Where the name told more than six lines of figures do, it was flagged in half
  of all looks. With the donor's whole pack and the reading above, the same judge is flagged in 2% of records within
  three years, and in 6% where the name tells much. A judge that follows the name is flagged at the first reading. One that leans
  three quarters on the name is flagged within a year in 97% of records. One that stands half way on its own packs
  too is flagged in about one record in ten: the reading catches only a clear lean to the name.
- Limits, said plainly. The simulation is on invented scores. No decoy has been judged. How a real model weighs a
  name against a file that describes another company is not known. A reading without a flag shows that the judge
  scores the file in front of it when file and name clash. It does not show that its scores on true packs add
  anything to the name. Only 17.5 measures that.

22.20 Memory check. As section 9 has it. It is first applied in T008 (section 23), for each model used there.

22.21 Technical rehearsal, and freezing the texts.
- Before the first scored run a rehearsal checks that replies are valid and that quotes are found. Stand
  2026-06-30. It takes the first 12 companies with a full pack in the order of sha256("rehearsal|" + SEC number):
  the judge and the second judge on their full packs, both shadows on the same 12, and 2 decoys drawn among the 12
  by 22.19. That is 50 calls.
- One more call asks the judge's model what day it is, with the system text and no brief. The reply shows whether
  the tool tells the model the real date. It is printed, and T008's report repeats it.
- It prints counts only: valid runs, the reason of each invalid run, quotes found, tokens per call by seat. Scores
  and chances of valid replies are not printed. No outcome is read.
- The wording of a text may be corrected for a fault of form found there. Each correction is logged in CHANGES.md
  with the fault. A correction that changes what a score or a chance means is not a fault of form. It needs a
  referee's note.
- Then the three texts are frozen by sha256 in the registry and in CHANGES.md. That is done before T008 runs and
  before the first live round. After that a changed brief, system text, model or effort is a new seat (section 9).
- Until the texts are frozen no J signal can be computed (section 5).

22.22 Cost guard. At most 3 calls at a time. At most 400 calls in one workflow run. A round that stops goes on at the
next start; outputs are kept per pack. The first live round has about 500 calls, so it takes two workflow runs.

22.23 Sealing. Outputs name companies and the repository is public. So no output is ever written in clear (section
3, 24.10).
- The store. Every output is put, as it is made, into a store on a branch of its own, sealed with the site password
  and append-only. Each output is kept with the hashes of its pack, brief and system text, its model, the tool's
  version and the time its run ended. Decoy outputs stay in the store, and the decoy reading is made from it. So do
  the outputs of the rehearsal and of T008: nothing of them enters the ledger. All of these are made from filings
  and accounts. No return is read for them, so the rule of 24.6 is kept.
- The ledger. The run that makes part 1 of a scan (24.7) takes from the store the outputs in use at that scan
  (22.13) and seals them in part 1, as 24.11 says. Beside what 24.11 lists, part 1 seals two things that these
  sections ask for: with every seat output the hash of its system text and the tool's version, and the form of S2
  that each company used (21.4).
- The manifest. Beside the lines of 24.13, the clear manifest of part 1 carries the lines that section 22 names.
  For each J signal: the number of companies with a value in each size half and in each industry group (22.15).
  The number of outputs whose `outside` is not "none" (22.9). The sha256 of the pack builder and the tool's version
  (22.6, 22.8). The commit of the store that the run read, and the time the round closed (22.11). The decoy label
  of 22.19 while it is on. These are counts, hashes, times and two short texts. None names a company or holds a
  score.

22.24 What had been seen when this was written. The judgment pilot of 23 December on the 40 largest desk companies,
30 June to 30 November 2026. The judges' return chances ran with the 12-month price change (+0.17 to +0.43) and
against the later return. Their four scores ran against the 12-month price change (-0.41 to -0.55); their link with
the return (+0.30 to +0.47) was about zero once the price change was taken out. Their business chances ranked what
happened (+0.33 to +0.51); the figures-only runs did about as well. Quotes were found in 544 of 544 cases. No judge
has run from a workflow. No decoy has been judged. The results listed in 20.10 had been seen as well. None of them
is a result of a judge. Three of the forms the screen v_zla uses (fcfm, b01, c04q) are among the six figures of the
pack's 'Other' line, which the pilot's packs already had.

22.25 Said plainly: the price line. The pilot's packs had a line of five ranks inside the desk, all built on price
or market value. It is dropped, and it was dropped with the pilot's result known. The reasons that stand without the
pilot: a pack must change only when the company files, or outputs could not be carried; and the figures family
already holds the price ideas with 40 points. The whole line went, the rank that had done best in the pilot's
window with those that had done worst.

22.26 Limits, said plainly.
- Packs lean to larger companies. Of the 42 largest desk companies 2 had no pack in the pilot. Of the other 133
  about 27 have none. A company without a pack stands in the middle on J1 to J6.
- A company may tell its results in a press release before its 10-Q is filed. The judge cannot know that. Its
  business chance is then about a quarter the market already knows.
- The judge and the figures-only shadow are different models. A difference between them mixes two things: the
  report text and the model.
- A round may close up to 10 days after the scan day, and the book is counted from the scan. Nothing from after the
  scan day can enter: packs are cut at the scan day and the models have no tools. But nobody could have traded on
  those outputs at the scan.
- J7 is one model's chance from a name. Sections 4 and 9 fixed it, and gave the seat to Sonnet, on 24 December, with
  the pilot's name-only results known (after the models' cut-off: Sonnet +0.13, Opus -0.06). The judge's own return
  chance was set to "recorded" the same day, with its wrong-way result known.
- The pilot found the judge no better than figures alone. Nothing here says otherwise. Judgment starts at 10 points
  (section 19).

## 23. The clean-window test, T008 (v1.5, 2026-12-25; a description)

23.1 Standing. T008 describes. It gives no label. It changes no weight, no status, no text and no model: judgment
starts at 10 points whatever it shows (section 19). Its row is written into the trial log before its first call.

23.2 Stand and window. The stand is the panel's scan day 2026-06-30, with the companies that the desk rule of
section 2 gives on that day (175). It is not a scan of the desk in the sense of section 24: the desk's first scan is
that of 24.8, and nothing of T008 enters the ledger. Packs as known then, built as 22.2 to 22.6 say. {TODAY} is
2026-06-30. The rule of 24.5 on models is a rule for scans. Here the memory check does that work (23.6). The window
is the six months that start at the scan days from 2026-06-30 to 2026-11-30 (24.1). Its returns run from the entry
day after 2026-06-30 to the entry day after 2026-12-31. That is six months, as the brief asks and as 22.17 scores
p_beat.

23.3 Seats. Those of 22.7, and one more: a name-only run by the judge's model, as the memory probe for that model.
Second judge by 22.12. Decoys by 22.19, but 20 of them, so that a first reading exists. Calls in the order of 22.11.
Every call is made after the texts are frozen. Outputs of the rehearsal are not used.

23.4 Order of work. The rehearsal (22.21). The texts are frozen. The scoring code is committed and its sha256
printed. The calls are made. The outputs are put into the store (22.23) and the sha256 of the sealed set is
printed. Then the scoring run reads outcomes. It waits for two things. The return periods of 23.5 must be on file.
And the desk's scan of 2026-12-31 must be out of the way: its part 1 is sealed, or the day 2027-01-31 has come
without it and the scan is never made (24.7, 24.9). The reason is 24.6. The window's last period ends on the entry
day after 2026-12-31, and nobody who settles that scan's code may read or add up such a return before the scan is
sealed. The scoring run is made once. A repeat after a fault is logged.

23.5 Returns and excess. T008 reads returns as 22.17 does for p_beat, with the stand in place of the output's scan
day. The periods are the twelve that start at the panel's scan days from 2026-06-30 up to, and not including,
2026-12-31. They must join as 24.2 says. A period without a return of the company's own is filled as 24.3 says,
with the size groups of the stand (17.1) for the whole window. The report prints how many companies have a filled
period. A company's excess is its return minus the mean return of the companies of its size group. This is T008's
own plain form. It is not the line of 17.2: that line is formed month by month for a list, with the size groups of
each scan, and T008 has one stand and reads the companies one by one.

23.6 Memory check, for each model (section 9). The rank correlation of the model's name-only p_beat with the
companies' return over the window, with a 90% interval from 2,000 resamples of companies. The model's forecasts on
this window count only if the interval includes zero, lies inside -0.30 to +0.30, and at least 150 companies are
covered. The lines of a model that fails are printed under the heading "set aside". Also printed, as description:
each name-only run's p_accel and p_margin against what happened.

23.7 What the report prints. Each line has its number of companies and, where it is a correlation or a difference, a
90% interval from 2,000 resamples of companies.
a. Runs, by seat: calls, valid at the first try, valid after a repeat, invalid by reason. Quotes found. Outputs
   whose `outside` is not "none". The share of scores equal to 3 and of chances equal to 0.5. Tokens and minutes.
   What the date probe of 22.21 found.
b. Agreement: the rank correlation of the four-score total, judge against second judge, and judge against the
   figures-only shadow.
c. Business chances, for every seat: how many were asked and resolved, the rate that happened, the rank correlation
   with what happened, the Brier score beside that of a constant at that rate. Then the judge minus the figures-only
   shadow.
d. Stock returns, over the companies with a full pack and a return. The J family score (22.14 put through section 6
   at the stand) against the excess: the rank correlation, and the same after the three figure composites (section
   20, at the stand) are taken out by a straight-line fit on ranks. Each shadow's score (the form of 17.5) against
   the excess. The judge's p_beat against "return above the median".
e. Plain books (17.4, 40 names, formed at the stand and held to the end): the mean excess of the J family's book and
   of each shadow's book, each with its place among 1,000 random books of 40 of the desk's companies that have a
   return.
f. Decoys: the first reading of 22.19.
Lines c and d are also shown apart for the 40 companies of the pilot and for the others.

23.8 What leaves the runner. Aggregates only. No line is printed for fewer than 20 companies. Nothing names a
company.

23.9 The report opens with these sentences, word for word. "This is a description, not a test. It covers one
half-year, in which the sector fell. The companies' returns moved together, so the intervals are too narrow as a
guide to other periods. The briefs grew out of a pilot on 40 of these companies and on five of these six months;
those 40 are shown apart. The report prints about 60 numbers with an interval; by chance alone about one in ten of
such intervals leaves zero out. A difference between the judge and the figures-only shadow mixes the report text
with the model. A memory check that passes shows no sign of memory in one chance; it does not prove that there is
none. A memory check that fails does not prove memory: a lean to steady companies in a falling market fails it too.
Nothing here moves a weight."

23.10 After the report has been read. A change to section 20, 21 or 22, or to a frozen text, is then a change after
a result (section 12): a referee's note first, and it is counted. The report shows how the J signals stood against
returns in the window and, through the taking out, something of the figure composites.

23.11 Cost. About 690 calls: 146 judge, 20 decoys, 29 second judge, 146 figures only, 175 name only twice. Two
workflow runs under the guard of 22.22. The lead's estimate is 2.0 million tokens. That holds if the models spend
almost nothing on their own reasoning. The referee's arithmetic gives 2.3 to 3.0 million. The rehearsal prints
tokens per call, and the estimate is restated from that before T008 runs.

## 24. The ledger, months and returns, the random books' numbers (v1.6, 2026-12-25; closes OPEN-L, OPEN-V, OPEN-M)

Referee's note: REFEREE_V1.6.md with REFEREE_V1.6_ADDENDUM.md (approved with corrections M1 to M13). Running
count of changes after a result: 1, unchanged.

24.0 Standing. Written before any live month of any desk. The forward purchase study's report had been read
(section 19). The three items closed here do not touch purchases in the sense of section 12: every rule below
treats all lists alike and changes no signal, weight or portfolio rule. No rule below replaces a definition
registered before: each completes what sections 3, 7, 17 and 18 left open. One case is said plainly. Section 7
takes returns from the Triage return files, and 24.3 does not seal those files' stand-in of -30% as a return.
The files replace that stand-in themselves, and 24.14 follows them; 24.3 settles only what the ledger holds in
between.
What was known of the returns of the desk's companies when this section was written, as the lead reports it:
- Prices are public. The Triage files hold period returns of the panel's companies, the desk's among them, from
  2024-11-15 on.
- The judgment pilot of 2026-12-23 (PILOT_RESULT_2026-12-23.md, pilot/SCORES.md) was scored on the runner
  against the returns of desk companies from 2026-06-30 to 2026-11-30. Its script added those returns up. The
  lead read the aggregates that left the runner: the median return of the 40 largest desk companies (-15.8%)
  and of the whole desk of 175 (-25.4%); the rank correlations of the AI forecasts and of some plain figures
  (earnings yield, 12-month price change, price against its high, price to sales, size) with those returns;
  the top third minus the bottom third by forecast. No single company's return was printed or read.
- The screens' re-run of 2026-12-22 gave the lead the return of the list of the one screen that picks from the
  desk's field (v_zla, 7 to 9 companies) over its eight quarter-end lists from 2024-12-31 to 2026-11-30: +61.8%,
  against +27.8% for all companies.
- The cover check of 2026-12-25 (runs 51724337213 and 51725796803) printed counts only: for how many periods a
  return is on file, and how many desk companies have accounts and forms. It printed no return.
Never computed before this section was written: a combined score, a size group, a book, a random book. Not read
by the lead or by any agent: a return of the desk's companies for a period that ended after 2026-11-30. All of
this rests on the lead's word. The referee has not seen the pilot's files. The project's standing notes
(CLAUDE.md) are loaded into every agent, the referee included, and the referee was told to leave them aside.
They name the pilot, give some of its rank correlations for the AI forecasts, and say that its months were a
falling market in which past winners fell. The two medians reached the referee with the lead's correction,
after the rules below were written; only the sentences on aggregates in 24.6 were added then.
So the lead knew that the desk had fallen by about a quarter in five months, and how the AI forecasts and some
plain figures had ranked those returns. The referee finds no rule below that could turn that to any list's
gain. The one rule that puts a number in a return's place (24.3) was set by the referee in place of the lead's
proposal. It gives a company without a return no part in any list's excess, whichever way prices moved. The
other rules define, date, store and hash. The pilot is older than this registration (v1 is of 2026-12-24).
Closing the three items changes nothing that was registered, and no live month exists: it is not a counted
change (section 12), and the count stays 1.
This section holds for a scan only if it is on origin/main before that scan day (24.6).

24.1 Scans and months. A desk's scans are the panel's month-end scan days. The panel also has a scan on the 15th;
a desk makes no scan there. The month of a scan runs from that scan to the next month-end scan. It is named by
the scan that starts it, and it ends at the next scan. Its return runs from the entry day after its first scan
to the entry day after its second. The entry day is the first trading day after a scan day; prices are those of
the open (section 7). So a month's return is known one trading day after the scan at which it ends. Where
sections 17 and 18 speak of returns that end at or before the December scan, they mean the months that end at
scans up to the December scan.

24.2 A company's return for a month. The panel holds one return file per scan day, the 15th included: the
return from the entry day after that scan day to the entry day after the panel's next scan day, with splits,
dividends and exits as the Triage files hold them (section 7). A month is made of the periods that start at its
first scan and before its second, in order; as a rule there are two. They must join: each period ends on the day
the next one starts, and the last ends on the entry day after the month's second scan. If they do not, the
month's returns are not sealed until the Triage files are put right, and the case is logged in CHANGES.md. A
company's return for the month is the product of (1 + period return) over the month's periods, minus 1.

24.3 A period without a return (completes 17.2).
- A company has a return of its own for a period when the period's Triage file holds one for it. A return at the
  last price of a company that left the exchange is a return of its own. The stand-in of -30% that the Triage
  files give a company that left the exchange while its last price is not yet known (marked 'haircut') is not.
- A company of the desk without a return of its own for a period is given the equal-weight mean of the own
  returns, for that period, of the other companies of its size group. The size group is that of the month's
  first scan (17.1). If no other company of the group has one, it is given the mean over all the desk's
  companies that have one. This is the fill.
- The fill is the company's return for that period wherever a return is used: in the book, in every other list,
  in its size group's mean, in the desk's equal-weight line. So a company without a return adds nothing to any
  list's excess for that period, whatever the market did.
- Not zero. A zero would give every holder of such a company a piece of cash for the period. A list that holds
  such companies more often than the lists it is set against would then gain in falling markets and lose in
  rising ones, with no skill in it (24.18).
- Kept beside it. For every filled period the ledger keeps what the file held: nothing, or the stand-in. Each
  reading (18.1) prints the place and the t once more with every filled period counted as a return of zero. That
  line is a record only.
- Said plainly. For a company that left the exchange for cash, zero is what a holder who did nothing had for the
  rest of the month; the fill puts the proceeds with its size neighbours, as 4a does in a picker's record. A
  company that drops out of the panel in the middle of a month without leaving the exchange has no return of its
  own for the second period; if it went on falling, neither a fill nor a zero sees that. This flatters whichever
  list holds such companies. No rule gives back a return that is not on file; the manifest counts them (24.13).

24.4 Volatility (completes section 7; closes OPEN-V). At a scan, a company's volatility of its own is the
standard deviation (divisor: the number of returns minus 1) of its monthly returns over the twelve months that
ended at the twelve month-end scans before this one. The month that ends at this scan is not used: its return is
known only at the next day's open. A month counts only if the company has a return of its own in each of its
periods (24.3); a filled period makes no monthly return. With 6 or more such months the company has a volatility
of its own. With fewer it takes the desk's median: the median of the own volatilities of the desk's companies at
that scan. The floor is half that median (section 7). The manifest prints how many companies have 12, 6 to 11,
and fewer than 6 such months. OPEN-V is closed by the cover check of 2026-12-25 (counts only): of the desk's 175
companies at 2026-06-30, 170 had a return in all 24 periods of the year before and 172 in at least half; of the
164 at 2026-11-30, 161 and 164. Section 7's rule can be carried out.

24.5 What a scan may read. Part 1 of a scan (24.10) is computed from what was known on its scan day: the panel
of that scan day; accounts and filings filed before the scan day; purchases by the feed's rules for that scan;
returns of months that ended at earlier scans. It reads no return that ended after the scan day. The judge and
the shadow judges work on packs built under this rule, and only models whose knowledge ends before the scan day
run for it. The run is made later, when the panel of the scan day exists.

24.6 Registered before, carried out after. Every definition that gives a number of a scan is on origin/main
before the scan day. A signal or family whose definition is not there by then cannot be computed at that scan
(section 5). Without the figures family there is no scan. Code that carries a registered definition out may be
finished after the scan day. Each choice in such code that settles a number is logged in CHANGES.md, with the
scan day it belongs to, before the scan is sealed; the manifest carries the sha256 of CHANGES.md as it stood at
sealing. From a scan day until that scan is sealed, nobody who writes, checks or settles its code reads or adds
up a return of a desk company that ended after that scan day. An aggregate over desk companies counts as such a
return: a median, the return of a list drawn from the desk, a rank correlation with their returns. It counts
whichever part of the project made it (a pilot's scoring, a screen that picks from the desk's field). Those
scripts run as scheduled; what they show for that time is not opened by anyone named here until the scan is
sealed. Tests use invented data.

24.7 Sealing a scan. A part is sealed when it is on the branch desk-record on origin.
- One run. Part 1 is made by one run of code that was committed before the run and has passed the check of
  section 9. The first run that ends without an error is the scan. A run is repeated only when it failed or when
  a registered check failed; the cause is logged in CHANGES.md and the manifest lists every earlier try. No run
  is repeated because of what a scan shows.
- Order. Part 1 is committed to the ledger before the run reads any return that ended after the scan day. Part 2
  of the same folder (the month that ended at that scan day) is a later commit.
- Time limit. Part 1 is sealed before the next month-end scan day. After that the scan is not made (24.9).
- Sealed late. The manifest gives the time of sealing. A scan sealed more than 10 days after its scan day is
  marked 'sealed late'. Each reading says how many months of the record began at a scan sealed late, and prints
  the place and the t once more without those months. That line is a record only.

24.8 The first scan. The hard-technology desk's first scan is 2026-12-31 and its first month is January 2027,
if 24.6 holds for that scan day and part 1 is sealed within the time limit of 24.7: before Friday 2027-01-29,
00:00 UTC, the next month-end scan day (24.19). If not, the desk starts with the first month-end scan for which
both hold. Corrected on 2026-12-25, before any scan: this paragraph first said "before 2027-01-31". That is the
last day of the calendar month, a Sunday, and not a scan day; the rule of 24.7 was meant and holds. Said
plainly: the code for the first scan is finished in January, so that scan is sealed late, when part of
January's prices are public. What keeps it honest is 24.5 to 24.7: every definition was registered before the
scan day; the scan reads nothing later than the scan day; it is made by one run; those who finish the code do
not look at the desk's January returns; the scan is marked, and every reading shows the record with and without
it.

24.9 A scan that is not made. A scan whose part 1 is not sealed in time (24.7) is never made later. For the
month that starts at that scan day the desk stays as the last scan that was made left it: the same companies,
the same size groups (17.1), and every list with the weights set at that scan. The weights are not let drift,
and no trade is counted. The twelve scans of a purchase signal are counted by the calendar, made or not (4a).
The month's returns are sealed as for any month (24.12), and a manifest in the folder of the scan that was not
made says that there is no scan. The next scan that is made starts from the lists of the last scan that was
made. If the panel itself has no scan for a month-end, there is no scan day: the month before runs on to the
next month-end scan the panel has.

24.10 The ledger (completes section 3). Branch desk-record: append-only, never force-pushed. One folder per desk
and month-end scan day. A folder has two parts, each with its manifest. Part 1, the scan: what was computed for
that scan day (24.11). Part 2, the month that ended at that scan day: its returns (24.12); the folder of a
desk's first scan has none. A part is written once. Nothing in it is changed or removed afterwards. A correction
is a new part beside the old one, named with the day it was written and marked 'restated' (24.14). A run refuses
to push when any path already in the branch would change.
- Sealed and clear. Everything that names a company or could single one out is sealed with the site password, as
  the screens' record is: company numbers, values, scores, weights, returns. Clear files hold only what 24.13
  lists.
- A change of the site password never changes the record. The sealed files are written again under the new
  password beside the old ones; the script checks that every content is the same; the manifest of that commit
  pairs each old file with its new one.

24.11 Part 1 seals, for every company of the desk at the scan: its SEC number; its market value and size group
(17.1); its volatility as used, the number of months behind it, and whether it is its own, the desk's median or
the floor (24.4); the value and the x of every registry signal, weighted or recorded; every family score before
and after it is standardised; the combined score. It seals the weights of the book, of the figures book (18.3),
of every family's plain book and of every shadow judge's plain book (17.4, 17.5); the text of the 1,000 random
books (24.16); the seat outputs used at the scan, with the hashes of their packs, briefs and models; the feed's
signal values for the desk's companies.

24.12 Part 2 seals, for the month that ended at the folder's scan day:
- for every company of the desk at the month's first scan: each period's return as the Triage file holds it and
  how the file marks it; whether the period was filled, and the fill; the month's return (24.2, 24.3);
- for the book, the figures book, every family's plain book and every shadow judge's plain book: the return, the
  size-matched line, the excess (17.2), the traded value and the cost (24.17);
- for each of the 1,000 random books: the return, before costs (18.2);
- the desk's companies at equal weight, and section 7's index funds as far as their returns are on file.

24.13 Manifests are clear. They hold hashes, counts, days and the lines named here. They hold no company, no
ticker, no score, no weight of a company and no return.
- Every manifest: the sha256 of every file of its part as stored; of every code file that ran; of
  desks/registry.json; of CHANGES.md (24.6); of the manifest written before it for the same desk, so that the
  chain can be checked without the password; the scan day, the time of sealing and the workflow run.
- Part 1 also: the sha256 of the panel file, of every return file read and of the feed's tables (24.5); counts
  of companies, of size groups, of companies with each family score, of names in each list; the three counts of
  24.4; the four family weights in force and what section 5 passed on; which signals could not be computed or
  were empty; the earlier tries (24.7); 'sealed late' or not; the sha256 of the random books' text (24.16); and
  the rank correlation of P1n with market value across the desk's companies at the scan (ranks with ties at the
  mean rank; 'none' when P1n has no spread). This closes OPEN-M.
- Part 2 also: the first and last day of each period; the sha256 of every return file read; counts of periods
  without a return of the company's own (none on file; stand-in) and of fills; of period returns above +100% or
  below -50%; and, over all months sealed before, of own returns that differ now from a sealed one (24.14).

24.14 Restated returns; a fault in a scan. At every run the script reads again, for every month already sealed
whose Triage files are still there, the period returns those files hold now.
- Where a period that was filled now has a return of its own, the month is restated: a new part 2 with that
  return, marked 'restated'; its manifest names the part it stands for. No entry in CHANGES.md is needed.
- Where a return of a company's own differs from the sealed one, nothing is restated by itself. The manifest
  counts such periods. A restatement then needs an entry in CHANGES.md that gives the cause (a split the file
  lacked, a wrong price), written before the restated part.
- A restatement changes returns only: never a signal, a score, a weight or a list.
- The yearly rule (17) and the readings (18) use, for each month, the part 2 written last. A reading says how
  many months were restated.
- Part 1 is never restated. A fault found in a sealed scan is logged in CHANGES.md and put right from the next
  scan on. The scan stands as it was sealed. Each reading names the months that began at a scan with a logged
  fault and prints the place and the t once more without them. That line is a record only.

24.15 The random books' numbers (completes 18.2). The number of company c in random book k of a desk is a whole
number: the first 16 hexadecimal digits of the sha256 of the text "desk-random-book|" + desk id + "|" + k + "|" +
c, read as one hexadecimal number with the first digit counting most. k and c (the SEC company number) are
written in base ten without leading zeros; the text is ASCII. The desk id of the hard-technology desk is
"hardtech"; a later desk's id is fixed in its addendum before its first scan. Example: desk "hardtech", k = 7,
c = 320193 gives the text "desk-random-book|hardtech|7|320193", the digits 6714414319a64624 and the number
7427633441889732132. Numbers are compared as whole numbers; the "number between 0 and 1" of 18.2 is this number
divided by 2 to the power 64, and the division is never needed. Two companies of a size group with the same
number (it will not happen): the lower SEC number counts as the higher. The number depends on nothing else. So
it is the same at every scan, after a company comes back, and on every machine: nothing is drawn, and nothing
can be drawn again. A company is its SEC number: a company that gets a new SEC number gets new numbers.

24.16 The random books as sealed (completes 18.2). At each scan the 1,000 random books are one text. Line k, for
k = 1 to 1,000 in order: k, a bar, then for every company the book holds, in rising order of SEC number, the SEC
number, a colon and the weight with exactly 10 digits after the point; companies are separated by commas; every
line ends with a line feed; the text is ASCII. A line looks like this: 7|1001:0.0312500000,1002:0.0250000000
and so on. The text is a sealed file of part 1. Its sha256, taken before sealing, is the hash 18.2 asks for; it
stands in the clear manifest. The weights as written are the weights used: a random book's return is computed
from them, and its holdings at the next scan are read from them.

24.17 Traded value and cost (completes section 7 and 18.3). For the book and the figures book, traded value at a
scan is formed as 17.4 forms it for a plain book: the sum over companies of the absolute change in weight from
the weights set at the scan before to those set at this scan. A first set of weights trades its whole value
once. Cost = 0.001 times the traded value, charged to the month that starts at that scan. Said plainly: the
drift of weights inside a month is not counted, for any list. That leaves roughly a tenth of a point a year of
cost out, alike on both sides of comparison B.

24.18 Checked on invented data (referee's ref_seed.py, ref_seed2.py, ref_m.py; no data of the desk was read).
- The numbers of 24.15, for books 1 to 1,000 and three sets of 176 invented company numbers (spread out; 176 in
  a row; 1 to 176): uniform (176,000 numbers against the uniform: p 0.95, 0.36, 0.68); two books unrelated (all
  499,500 pairs: mean correlation 0.000, spread 0.076 as chance gives with 176 companies, largest 0.34 to 0.39
  against 0.33 to 0.35 for a standard generator); two companies unrelated across the books; no run along k; no
  link with the size of the SEC number; inside a group of 8 every place, and either order of two companies, as
  often as chance gives. Read low byte first, the same 8 bytes give unrelated numbers: hence "the first digit
  counting most".
- A period without a return, on an invented desk of 169 companies over ten years with no skill anywhere, the
  second period of the month missing. Where the missing companies lean to nothing, zero and the fill give the
  same place and the same t. Where they lean to what the book holds, zero moves the book against the market and
  the fill does not. One company a month: the place at the tenth reading moves by 0.01 to 0.02 under zero. Two a
  month: by 0.03 to 0.04 (down in a rising market, up in a falling one) and the t by 0.05. Eight a month: the
  place by 0.13 to 0.17 and the t by 0.2; the book then stands at 0.05 or lower at the tenth reading in 16% of
  rising records (7% with the fill) and at 0.95 or higher in 20% of falling ones (5%). Where the missing
  companies lean to the figures family, zero moves comparison A down and comparison B up at once. With the
  fill, the mean place stayed within 0.013 and the mean t within 0.02 of what the true returns give, in all 16
  cases.
```

24.19 The time limit, to the day (completes 24.7). The limit of 24.7 is the next month-end scan day. The panel
does not hold that day yet when the limit has to be applied, so the day is taken from the calendar: the last
day from Monday to Friday of the calendar month after the scan day's month; when that day is Good Friday or the
last Monday of May (Memorial Day), the day from Monday to Friday before it. Part 1 is in time when the run
reads its clock before 00:00 UTC of that day, just before it pushes. From 00:00 UTC of that day a run writes no
part 1; it writes the manifest of 24.9 that says there is no scan. For the scan of 2026-12-31 the day is Friday
2027-01-29. For the scan of 2027-04-30 it is Friday 2027-05-28, because Monday 31 May is Memorial Day. If the
exchange closes without notice on the calendar's day, the limit does not move. If the panel later holds its
month-end scan of that month on another day, the next manifest says so, and what was done stands.

24.20 Purchases and the scan day (how 24.5 is read; nothing changes). The feed's scan date t is the last day of
the calendar month. The desk's scan day D is the panel's month-end scan day of that month, a trading day, so t
is D or a later day. "Purchases by the feed's rules for that scan" (24.5) means the feed's output for t, and
the feed's run for t uses the filings with a filing date on or before t (PURCHASE_FEED_SPEC_v1.md). So a filing
dated after D and on or before t counts at the scan of D. It is the one input of part 1 that may be dated after
the scan day. It is registered so and stays so. The study's holding months are calendar months (4a). Every such
filing is public before the book's entry day, which is after t. And to run the feed for D instead would change
which purchases count. It matters only where a day on which the SEC takes filings lies between D and t. The
known case is a Good Friday at a month's end: the next two are 2029-03-30 and 2040-03-30. The manifest of part
1 gives D, t and the entry day and, when t is later than D, the number of filings dated after D behind the
purchases that run for the desk's companies at that scan. If a trading day ever lies between D and t, so that
the entry day is not after t, the run does not seal (24.21) and the case goes to a referee.

24.21 What a run must have read (completes 24.7: these are its registered checks). A scan is not sealed on
inputs that were there and were not read. Before a run computes a signal value, a score, a list or a weight, it
counts what it has read. If a check fails, the run seals nothing and is a failed try (24.7). The checks count
inputs only: none looks at a score, a list, a weight or the size of a return. They are the only checks of what
was read; an error of the code and the other rules of this section stop a run as before (24.2, 24.6, 24.7).
Part 1, counted over the desk's companies at the scan:
(a) Panel. The panel's file of the scan day was read, and the desk has at least half as many companies as at
    the last scan that was made (first scan: at least 82, half of the 164 counted at 2026-11-30).
(b) Accounts. For at least four fifths of the companies the company's accounts were read and at least one form
    built from accounts has a value.
(c) Company-facts files. The SEC's company-facts file, which the sector drivers read, was read for at least
    four fifths of the companies.
(d) Purchases. The feed's output for the scan's month-end (24.20) is there and is complete by the feed's own
    rule.
(e) Returns. Every return file of the twelve months of 24.4 that the panel holds was read, and at least four
    fifths of the companies have a volatility of their own.
(f) Judgment. Where section 22 lets the judge's outputs count at the scan, the run read the outputs of every
    company the judge's store holds for that round.
(g) Days. The scan day lies in the calendar month of the feed's scan date, and the entry day is after that
    date (24.20).
Part 2: every period file of the month is there and the periods join (24.2), and at least four fifths of the
desk's companies at the month's first scan have a return of their own in each period.
The numbers. On 2026-06-30 and 2026-11-30 the cover check found accounts and a company-facts file for every
company of the desk, and all 24 return periods of the year before for 97% and 98% of them. A store that was not
read leaves far less than four fifths; the desk's own changes do not come near it. A later desk's addendum may
set other numbers before its first scan.
A failed try seals nothing and shows nothing of the scan. It leaves one clear line: the check, its counts, the
time, the workflow run. The scan's manifest carries the lines of all earlier tries and the counts of every
check. The cause goes into CHANGES.md and the run is made again when the fault is put right (24.7). The time
limit does not move: if no run passes before it, the scan is not made (24.9). Part 2 has no limit: a run that
fails its check tries again at the next run.
The checks are not loosened, switched off or added to for a scan whose scan day has come (24.6). If a check
fails and there is no fault, because the desk has really changed, the scan is still not made; the check is
changed by registration, for later scans.
How section 5 is read with this. "Cannot be computed" is the state of a signal whose inputs do not exist yet
(P2 until 30 pickers have a record; a judgment score before the judge's first run). An input that exists and
was not read is a failed try, not that state, and no weight is passed on because of it. P1n can be computed
from the first live month (4a), so a scan is not sealed without the feed's output. The figures family has
nowhere to pass its weight: without it there is no scan (24.6).

## 25. A correction of the record (2026-12-25; written by the lead; a record, not a change)

25.1 What was wrong. The opening paragraph of this file says: "No signal, weight, portfolio or study result existed
at any of the three versions." Rows of the change log say "before any signal, weight or portfolio exists" and "no
result exists", and the row of v1.3 says "NOT SEEN: any return, picker's record, study figure or name". These words
are true of the system's own signals, weights and portfolio, of the purchase feed and of the forward purchase
study. Read word for word they are not true. Before v1 was written the lead had seen two things about the returns
of companies of the first desk's field:
- The judgment pilot of 2026-12-23 (PILOT_RESULT_2026-12-23.md, pilot/SCORES.md). It was scored on the runner
  against the returns of desk companies from 2026-06-30 to 2026-11-30. The lead read its aggregates: the median
  return of the 40 largest desk companies (-15.8%) and of the desk of 175 (-25.4%), and the rank correlations of
  the AI forecasts and of some plain figures with those returns (20.10, 22.24). No single company's return was
  printed or read.
- The screens' re-run at their first live run of 2026-12-22: the return of each live screen's list over its eight
  quarter-end lists from 2024-12-31 to 2026-11-30 (20.10). One screen, v_zla, picks 7 to 9 companies inside the
  desk's own field: +61.8%, against +27.8% for all companies.

25.2 How it was found. On 2026-12-25 the lead wrote to both referees of that day that no return of the desk's
companies had been computed. That was wrong. The referee of sections 20 to 23 found it from the pilot's score
sheet. The lead sent the fact to the referee of section 24, who then named the screens' re-run and the words of
25.1. Sections 20.10, 20.12, 21.9, 22.24 and 24.0 now say what had been seen. Both referees ruled again with these
facts before them (their addenda). No ruling changed, and the count stays 1.

25.3 What it changes. No rule, no weight, no count. The earlier rows of the change log stand as written; this
section and one new row correct them.

25.4 From here on. A sentence of the kind "nothing had been seen" says what was looked for and where, or it is not
written. 24.6 holds for every aggregate over desk companies, whichever part of the project makes it.
