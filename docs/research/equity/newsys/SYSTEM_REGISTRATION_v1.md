# Desks: system registration v1.1 (2026-12-24)

Step 1 of NEW_SYSTEM_PLAN_v0.1 (user's go 2026-12-24). It fixes the rules of the new system before anything is
built on them. v1 was written first and then read by the independent checker of the forward purchase study
(CHECK_EQ_WF_2026-12-24.md, findings G1 to G10); v1.1 answers them. No signal, weight, portfolio or study result
existed at either version (section 14).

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
  Live form: books from the SEC's own 13F files; pickers by the study's structural test; home sector by the study's
  rule (8 earlier quarters, 50%) on the screens' eleven SIC-based sectors; a desk takes the purchases of its own
  companies by pickers whose home sector is the desk's sector. This is the nearest public-data form of what the
  study tests (GICS sectors, the 3,000 largest stocks, Thomson's copy of 13F, all sectors pooled); the pooled result
  is the starting assumption for a desk, not a finding about it. P2 needs each picker's earlier record, which the
  live data cannot give at the start (OPEN-P).
- F (level signals): one composite each for value, quality and momentum, from forms that screens/ver.py already has;
  the list is fixed in the registry before the first live month and no new form is written for the start (OPEN-F).
  The live screens' match scores are 'recorded', not weighted: they are near-copies of these ideas, and the sealed
  screens keep their own separate record.
- J (level signals): the judge's four scores (dominance, pricing power, management, cycle), its two business
  chances (sales growth speeds up, margin up), the name-only prior. The judge's stock-return chance is 'recorded'.
- S: desk-specific figures, defined at plan step 4 (OPEN-S).

## 5. Family weights at the start
By section 8 of FORWARD_PURCHASE_STUDY_SPEC_v1: purchases 40, figures 40, judgment 10, sector drivers 10; or
purchases 10, figures 70, judgment 10, drivers 10. Inside a family the 'weighted' signals share its weight equally.
A weighted signal that cannot be computed yet passes its weight to the family's other weighted signals, and a
family with no weighted signal that can be computed passes its weight to figures, until it can. So at the start:
an edge shown for P1 alone or for both puts the purchases weight on P1; an edge shown for P2 alone leaves figures
at 80 until P2 can be computed; no edge shown puts the 10 on P1.
Weights are shares of influence: every family score is brought to the same spread before it is weighted (section 6).

## 6. Combiner (script)
Per desk and scan:
- Level signal: ranked among the desk's companies that have a value; r in 0..1 becomes x = 2r - 1; missing is 0.
- Event signal: x is the signal's value (1 while it runs, 0 otherwise; one company with several events counts once).
- Family score = mean of x over the family's weighted signals that can be computed.
- Each family score is standardised across the desk's companies (its mean taken off, divided by its standard
  deviation, cut at -3 and +3). A family with no spread at that scan adds nothing; its weight is not passed on.
- Combined score = sum over families of weight times standardised family score. Ties: the larger company first.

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
  companies at equal weight and the sector's index funds.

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
such a change.

## 13. Open items
| Id | What | Closed by |
|---|---|---|
| OPEN-L | ledger file layout and sealing code | plan step 5, before the first live month |
| OPEN-F | the three figure composites from existing forms | before the first live month |
| OPEN-S | sector-driver signals of the hard-technology desk | plan step 4, before the first live month |
| OPEN-W | yearly weight rule | before the first live month |
| OPEN-R | rule for reading the live record | before the first live month |
| OPEN-P | how the earlier-record signal becomes computable live (a quarterly list of picker numbers from a WRDS job; the user's yes) | when the study's report is in |
| OPEN-B | banks desk: universe, data, signals | plan step 6 |
| OPEN-V | check that 12 monthly returns exist for the desk's companies in the Triage files | plan step 5 |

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
