# Desks: system registration v1.3 (2026-12-24)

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
| OPEN-L | ledger file layout and sealing code | plan step 5, before the first live month |
| OPEN-F | the three figure composites from existing forms | before the first live month |
| OPEN-S | sector-driver signals of the hard-technology desk | plan step 4, before the first live month |
| OPEN-W | yearly weight rule | before the first live month, and before the study's report is read (16.10) |
| OPEN-R | rule for reading the live record, with what holds when the two deciding comparisons of section 7 disagree, and how the lean of P1n to large companies is kept apart from skill (16.6) | before the first live month, and before the study's report is read (16.10) |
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
