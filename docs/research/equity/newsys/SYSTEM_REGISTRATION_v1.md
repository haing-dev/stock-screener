# Desks: system registration v1.4 (2026-12-25)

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
| OPEN-L | ledger file layout and sealing code; the size group of every company at every scan (17.1), the seed rule and the hash of the random books (18.2) | plan step 5, before the first live month |
| OPEN-F | the three figure composites from existing forms | before the first live month |
| OPEN-S | sector-driver signals of the hard-technology desk | plan step 4, before the first live month |
| OPEN-W | yearly weight rule | closed in v1.4: section 17 |
| OPEN-R | rule for reading the live record, with what holds when the two deciding comparisons of section 7 disagree, and how the lean of P1n to large companies is kept apart from skill (16.6) | closed in v1.4: section 18 |
| OPEN-P | closed in v1.2: the live form of P1 and P2 is section 4a; no list leaves WRDS | closed |
| OPEN-B | banks desk: universe, data, signals | plan step 6 |
| OPEN-V | check that 12 monthly returns exist for the desk's companies in the Triage files | plan step 5 |
| OPEN-M | manifest line: rank correlation of P1n with market value across the desk at every scan (16.6) | plan step 5 |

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

