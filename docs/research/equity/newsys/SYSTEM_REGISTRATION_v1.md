# Desks: system registration v1 (2026-12-24)

Step 1 of NEW_SYSTEM_PLAN_v0.1 (user's go 2026-12-24). It fixes the rules of the new system before anything is
built on them. Not yet independently checked (the check of the forward purchase study reads this file too).

## 0. Standing
- New equity work follows this file, not the recipe-by-recipe workflow (plans v0.3 to v0.5, gates of A10).
- Everything registered so far stays as history: A1 to A21, P1 to P8, the trial log, the seal.
- The six live screens and their sealed record are NOT touched: same rules, same hashes, first formation 2026-12-31,
  read on their live record only. Their match scores are also copied into the ledger as figure signals.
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
`desks/registry.json`, append-only. Entry: id, family, desks, plain definition, code file and function with sha256,
date added, id of its opposite, status 'weighted' or 'recorded' (weight zero). No entry is deleted or edited. A
changed definition is a new id; the old one keeps being computed beside it for 12 months.
Starting entries:
- P: P1 purchases of specialists in their home sector, P2 purchases of the top third by earlier record (both as
  defined in FORWARD_PURCHASE_STUDY_SPEC_v1, value 1 from the filing start, falling in a straight line to 0 after 24
  months); their opposites (exits); P0 all pickers ('recorded').
- F: value, quality and momentum from forms that screens/ver.py already has, and each live says-and-does screen's
  match score. The exact list is fixed in the registry before the first live month; no new form is written for the
  start (OPEN-F).
- J: the judge's four scores (dominance, pricing power, management, cycle), its two business chances (sales growth
  speeds up, margin up), the name-only prior. The judge's stock-return chance is 'recorded'.
- S: desk-specific figures, defined at plan step 4 (OPEN-S). Until one exists, the family's weight goes to figures.

## 5. Family weights at the start
By section 8 of FORWARD_PURCHASE_STUDY_SPEC_v1: purchases 40, figures 40, judgment 10, sector drivers 10; or
purchases 10, figures 70, judgment 10, drivers 10. Inside a family the 'weighted' signals share its weight equally. A weighted signal that cannot be computed yet
passes its weight to the family's other weighted signals, and a family with none passes its weight to figures,
until it can be computed (for example the earlier-record signal, which needs a price history the live data does
not have at the start).

## 6. Combiner (script)
Per desk and scan: each signal's value is ranked among the desk's companies that have one; r in 0..1 becomes
x = 2r - 1; a missing value is 0. Family score = mean of x over the family's weighted signals. Combined score =
sum over families of weight times family score.

## 7. Paper portfolio (script)
At each month-end scan: N = 40 names (a quarter of the desk if it has fewer than 160 companies). A name enters at
rank N or better on the combined score and stays while its rank is 2N or better. Weight in proportion to
max(combined, 0.05) divided by volatility (standard deviation of the last 12 monthly returns, at least 6, else the
desk's median; floor at half the desk's median); 5% cap a name, the excess shared out pro rata; no cash. Returns
open to open from the Triage return files, as the screens use. The reported net line charges 0.10% of traded value
each way. Benchmarks: the desk's companies at equal weight (the deciding comparison), the sector's index funds
(reported), and a shadow book built by the same rule from figures only (what the other families add).

## 8. Yearly weight rule
The starting weights hold until the first update in January 2028 (12 live months). The rule is registered in an
addendum by 2027-12 (OPEN-W). It must use ledger data only, pool across desks, shrink by fixed amounts (performance
estimates by half, correlations by three quarters, toward the pooled value), take costs off after shrinking, never
delete a signal, and be simulated on no-skill data before it is adopted.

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
- Decoys: in every judge run 5% of packs (at least 4) carry another desk company's figures under the true name. A
  judge whose scores follow the name and not the pack (rank correlation with its true-company scores more than 0.2
  above that with the donor's) is flagged, and its scores are treated as a name-only signal.
- Memory check: a model version's forecasts on a past window count only if its name-only probe on that window is at
  chance (the 90% interval of the rank correlation includes zero).
- After 12 live months a judgment signal that is not ahead of its figures-only shadow goes to 'recorded'.
- A seat's model is not swapped silently: a new model is a new seat; the old one keeps running beside it for
  12 months (its clean test period grows every month).

## 10. What history may be used for
P and F: walk-forward studies on WRDS in the manner of A21 (every choice from earlier data, the opposite beside it,
no kills). J: only months after the model's cut-off, and the live ledger. S: as F when history exists. No back-test
of the combined book is called a test. A replay of P and F may be shown, labelled as description.

## 11. Reading the live record
No label in the first 12 live months. The reading rule is registered before month 12, with a simulation of how
often a no-skill book would pass it (OPEN-R).

## 12. Changes
Log: docs/research/equity/newsys/CHANGES.md, running count from 0. A change to a weight, a portfolio rule or a
registered definition after a result has been seen needs a referee's note by an independent agent first, and the
user's yes when it changes a reading or locked data.

## 13. Open items
| Id | What | Closed by |
|---|---|---|
| OPEN-L | ledger file layout and sealing code | plan step 5, before the first live month |
| OPEN-F | exact list of figure signals from existing forms | before the first live month |
| OPEN-S | sector-driver signals of the hard-technology desk | plan step 4 |
| OPEN-B | banks desk: universe, data, signals | plan step 6 |
| OPEN-W | yearly weight rule | addendum by 2027-12 |
| OPEN-R | rule for reading the live record | before live month 12 |
| OPEN-V | check that 12 monthly returns exist for the desk's companies in the Triage files | plan step 5 |
