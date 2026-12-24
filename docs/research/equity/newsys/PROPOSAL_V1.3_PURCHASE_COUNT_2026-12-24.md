# Proposal for registration v1.3: how a company's purchase signal is valued

Lead's proposal, 2026-12-24, for an independent referee. Nothing here is adopted until the referee's note exists.
Written after the first complete rehearsal of the live purchase feed on real SEC data, and before the forward
purchase study's report exists: the study's data pull was started on the user's PC on 2026-12-24 and its report job
(`eq_wf_v1`) has not been queued.

## 1. What is registered (SYSTEM_REGISTRATION_v1.md, v1.2)
- Section 4: "P (event signals): P1 purchases of specialists in their home sector, P2 purchases of the top third by
  earlier record, in the form the forward purchase study tests: value 1 for the 12 months from the filing start,
  then 0. Recorded beside them at weight zero: their opposites (exits), the same two with 24 months, and P0 (all
  pickers)."
- Section 6: "Event signal: x is the signal's value (1 while it runs, 0 otherwise; one company with several events
  counts once)." The family score is standardised across the desk's companies and cut at -3 and +3. The section
  then says what this does with a rare event, "meant and said here so that it is no surprise": 1 company in 175
  stands at +3, 18 in 175 at +2.95, 35 in 175 at +2.0; at a weight of 40 "nearly every company with a live purchase
  is in the book while its signal runs".
- The study's deciding figure (FORWARD_PURCHASE_STUDY_SPEC_v1.md section 6): "Calendar portfolio (THE DECIDING
  FIGURE): each month, the equal-weight mean, over all purchases of the group". The unit is the purchase: a company
  bought by five pickers of the group enters five times.

## 2. What the rehearsal showed (counts only; no return, no study result)
Rehearsal runs 51563162849, 51564337995 and 51565539146 of feed-1.2.0 on the side branch, scan 2026-11-30, 34 SEC
data sets, 294,288 filings. The lead saw the counts below and nothing else: the tables that name managers and
companies stay in the workflow's cache.
- Pickers at 2026-09-30: 2,183. Specialists: 591 (27%); by home sector: information technology 290, health care
  106, financials 65, industrials 36, consumer discretionary 33, real estate 26, energy 20, four sectors under 10.
- Hard-technology desk: 169 of its companies are in the panel. A P1 purchase runs for 96 of them (57%), a P0
  purchase for 143 (85%), an exit by a specialist (X1) for 93, an exit by any picker (X0) for 140.
- Distinct pickers behind the running P1 purchases of a desk company: none 73, one 30, two to four 26, five to
  nine 18, ten to nineteen 13, twenty or more 9. Behind P0: none 26, one 17, two to four 39, five to nine 25, ten
  to nineteen 23, twenty or more 39.
- Whole panel (3,222 companies): P1 runs for 674 (21%), P0 for 1,741 (54%).

## 3. What follows for section 6
Its paragraph on a rare event does not describe this desk. With the yes/no value, a running P1 purchase stands at
about +0.87 on the standardised purchases family and no running purchase at about -1.15. At a weight of 40 that is
+0.35 against -0.46: the family splits the desk into two halves and says nothing inside either half. The sentence
"nearly every company with a live purchase is in the book" cannot hold when 96 companies have one and the book
holds 40.
The yes/no value is also the one place where the live form departs from the form the study tests: the study counts
purchases, and section 6 counts a company once.

## 4. Options
A. Leave the weighted signal as it is (yes/no) and only record the counts beside it.
B. Value a company by the number of distinct pickers behind its running purchases, ranked across the desk like a
   level signal; keep the yes/no form in the registry at weight zero.
C. Weight both forms (they share the family's weight equally).

## 5. Proposal: B
Proposed text.
- Section 4, P: "A company's value on P1 (and on P2) is the number of distinct pickers of the group with a running
  NEW1 purchase of the company at the scan (ids P1n, P2n; kind: level). These are the weighted purchase signals.
  The yes/no forms keep their ids (P1, P2) and are recorded at weight zero, with P0 and its count, the exits and
  their counts, the 24-month forms, and buyers minus sellers (P1n minus the count of specialists with a running
  exit)."
- Section 6, new line: "Count signal (P1n, P2n): every company of the desk has a value (0 when no purchase runs).
  It is ranked like a level signal; companies with the same count share the mean of their ranks; r in 0..1 becomes
  x = 2r - 1. When every company of the desk has the same count the family has no spread and adds nothing."
- Section 6, the paragraph on a rare event: kept as history, with one sentence added: "On the first desk the event
  is not rare (v1.3): the count form replaces the yes/no value in the weighted signals."
- Sections 5, 7 and 8: unchanged. "Cannot be computed" and "empty at a scan" keep their meaning. The study's
  reading rule (its section 8) is unchanged: it sets the family's weight, not the form.
Reasons. (1) The count is the form the study tests (purchases are its unit). (2) Ranks keep a handful of the
most-bought companies from deciding the family, as the combiner already does for every level signal. (3) Nothing
is dropped: the yes/no form stays in the registry and in the ledger.
Stated limits. A widely held company can collect more purchases than a small one; the study measures each purchase
against stocks of similar size, the desk score does not. Buyers minus sellers would be less tied to size, but the
study describes exits and decides nothing on them, so that form can only be recorded.

## 6. What the proposal did not use
No return of any stock. No result of the study. No name of a company or manager. One scan of one desk, read as
counts.

## 7. Questions for the referee
1. Is this "a change to a registered definition after a result has been seen" (section 12)? The lead's reading:
   counts of running signals at a rehearsal are not a result in that sense, since no return, record or study figure
   exists; the change is logged with the running count left at 0, and this note says what had been seen.
2. Is B the nearest form of what the study tests, or does it bring in something the study does not test?
3. Zero and ties: is "every desk company has a value, 0 included; ties share the mean rank" complete, and is there
   a case where it gives a wrong order?
4. Does anything in sections 5, 7 or 8 of the registration break under B?
5. Does it need the user's yes (section 12: only "when it changes a reading or locked data")?
6. Anything the lead has not seen: a better form that uses no outcome, or a reason to choose A.
