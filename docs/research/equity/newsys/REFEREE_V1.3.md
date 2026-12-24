# Referee's note: registration v1.3 (how a company's purchase signal is valued)

Independent referee, 2026-12-24. I read the registration (v1.2), the study's spec, the feed's spec, the rehearsal
status and the change log first, formed a view, and read the lead's proposal last. I worked only in this folder.
I did not write any of these files.

What I could not check from this folder, and take as stated by the lead: that the study's report job has not run
and no figure of it has been read; that the two earlier rehearsal runs named in the proposal (51563162849,
51564337995) showed the same kind of counts as the status I have (run 51565539146).

Input hashes (sha256, first 12): status a0f12badd141, proposal 569909baf354, registration 6ef82691b743, study spec
2ccf05073d56.

## Verdict

**APPROVED WITH CORRECTIONS.** Option B (the number of distinct pickers, ranked across the desk) may replace the
yes/no value as the weighted form, with corrections M1 to M6. The approval holds only if the text below is committed
before the study's report exists or is read (M2). If that is no longer possible, option A stands and nothing changes.

- **M1.** This is a change to a registered definition after a result has been seen. It is counted: the running count
  goes from 0 to 1, and the row says what had been seen. The lead's reading (count left at 0) is not accepted.
- **M2.** Three texts are committed together, before the study's report exists: section 16 of the registration, the
  row in CHANGES.md, and an amendment 4 of the study's spec (its amendment 2 still says "value 1 for the 12 months,
  then 0"). Section 16 must say that every weight sections 5 and 8 put on P1 or P2 sits on P1n or P2n.
- **M3.** The count is its own kind ("count"), not "level". The text fixes: zero is a value, never "missing"; the
  rank formula with ties; all counts equal or a desk of one company = no spread; what is counted (distinct pickers
  by SEC filer number, group test per purchase at its own quarter-end, a later exit does not stop a purchase); and
  for P2n that the top third is fixed at the purchase's quarter-end.
- **M4.** The one sentence the proposal adds to the rare-event paragraph is replaced by the numbers for a desk where
  the event is not rare, at weights 40 and 10, "meant and said" as v1.2 did.
- **M5.** The limits are rewritten. The proposal's reason (1) is half right: the purchase is the study's unit, but
  the study never tests whether more buyers is better than fewer, and it measures against stocks of the same size
  while the desk rank does not. The manifest prints the rank correlation of P1n with market value at every scan,
  and OPEN-R has to deal with that lean. Section 16 also says that sectors, the 50% test and the home sector stay as
  registered, with the counts that show what that means on this desk.
- **M6.** Record keeping: ids and opposites of every recorded form; a copy of the status file with its sha256 kept
  in the repository (the status branch is force-pushed, so the evidence would be lost at the next rehearsal); the
  extra lines of the status ("Reading aid") logged in the feed's spec as printed output.

## 1. Section 12: is this a change after a result?

**What had been seen.** The status of one complete rehearsal of feed-1.2.0 on real SEC data, scan 2026-11-30:
- how many companies have a running signal (panel and desk) for P0, P1, X0, X1 and the 24-month forms;
- for the panel and for the desk, how many companies have 0, 1, 2-4, 5-9, 10-19 and 20 or more distinct pickers
  behind each signal, and buyers minus sellers;
- pickers and specialists per quarter and by home sector; running events by the stock's sector;
- plumbing counts (identifiers, security types, unit flags, matched shares).
Not seen: any return, any picker's record, any figure of the study, any name of a company or manager.

**Ruling: yes, it is such a change, and it counts.** Reasons:
1. What changes is a registered definition, not an open item and not code. Section 6 says "one company with
   several events counts once" and calls its consequence "meant and said here so that it is no surprise". Section 4
   and the study's amendment 2 fix the weighted form as "value 1 for the 12 months, then 0".
2. The registration's own first paragraph says why v1 to v1.2 were clean: "No signal, weight, portfolio or study
   result existed". The change log repeats "no signal written" as its ground for count 0 in three rows. That ground
   is gone: the signals of a scan were computed and their spread over the first desk was read.
3. The proposal is caused by what was seen (its section 3: "What follows for section 6").
4. The bucket lines the proposal rests on are not in the feed spec's list of printed output (section 5 of that
   spec lists only the number of companies with a running signal). The status was widened to look at the signal's
   spread. That is a legitimate thing to do, but it is looking at a result of the rule.
5. The two sentences of section 12 on open items and on code (counted once the study's report has been read) widen
   the rule to those cases. They do not narrow "a result" for a registered definition. The earlier rows at count 0
   (check digit, first letter) were code choices under that clause, so there is no clash with them.

What the count of 1 does and does not say: the form of the weighted purchase signal was chosen knowing how the
signal spreads over the first desk at one scan. It was not chosen knowing any return. Neither test in the system
can have been bent by it: the study is untouched and unread, and no live month exists. The row must carry that
label so that a later reader can weigh it.

**Referee's note:** needed, and this is it.

**User's yes:** not required by section 12. No reading rule changes (the study's section 8 is untouched; the live
reading rule, OPEN-R, does not exist yet) and no locked data changes. She must be told in plain words, before the
study's report is read, that the count is now 1 and why. If the text cannot be committed before the report exists,
the change would be made with the outcome in reach: then it needs her yes and a new referee's note, and I would not
approve it on this note.

A route with count 0 exists: option A, with the wrong illustration in section 6 struck as description and the
counts recorded at weight zero. No definition changes then. I do not object to it; I rank it second (section 2).

## 2. The substance

**The proposal's numbers against the status (my own arithmetic).**

| Proposal | Status | Check |
|---|---|---|
| pickers 2,183; specialists 591 (27%) | 2183; 591 | 591 / 2183 = 27.1%. Right |
| specialists by home sector 290, 106, 65, 36, 33, 26, 20, four under 10 | same | named sum 576; 15 left for four sectors. Consistent |
| desk 169; P1 96 (57%); P0 143 (85%); X1 93; X0 140 | same | 56.8%; 84.6%. Right |
| P1 buckets 73 / 30 / 26 / 18 / 13 / 9 | same | sum 169; non-zero 96. Right |
| P0 buckets 26 / 17 / 39 / 25 / 23 / 39 | same | sum 169; non-zero 143. Right |
| panel 3,222: P1 674 (21%), P0 1,741 (54%) | same | 20.9%; 54.0%; bucket sums 3222. Right |
| yes/no: about +0.87 on, -1.15 off; at 40: +0.35, -0.46 | - | p = 96/169: +0.872, -1.147; x 0.4: +0.349, -0.459. Right |

The status is consistent inside itself: pickers over nine quarters sum to 18,291 and purchases plus exits to 55,935,
as its log says; the running purchases by sector sum to 14,563, the NEW1 of the last four quarter-ends; exits to
12,739 likewise.

Small points. (a) The proposal says "169 of its companies are in the panel"; by section 2 the desk IS the panel's
companies that pass the rule at the scan, so the desk has 169 companies at this scan (175 on 2026-06-30).
(b) Section 3 of the proposal says the yes/no value is "the one place where the live form departs from the form the
study tests". It is not the only one: section 4a lists SIC against GICS sectors, no size rank, the SEC's files
against Thomson's copy; the feed spec adds companies domiciled abroad. (c) The status of only one of the three
runs named is in this folder.

**Is the study's unit the purchase?** Yes, by the spec's words. Section 6: "the equal-weight mean, over all
purchases of the group that are within their 12 months of following". Section 5.3 counts purchases; the event table
counts "purchases, pickers, quarters". A company bought by five pickers of the group enters five times. So the
study's portfolio weights a company by its number of running purchases, and v1.2's "counts once" was a step away
from the tested form. It was written in the belief that the event is rare, where the step costs nothing. On this
desk it is not rare. From the bands: the 30 one-picker companies are at most 6% of the desk's picker-company
pairs (30 of at least 482), yet under the yes/no value each weighs as much as any of the 22 companies with ten or
more pickers, which hold at least half of those pairs (at least 310, against at most 296 for all the others).
The study's figure, if it shows an edge, will be an edge of a portfolio in which much-bought companies carry most
of the weight.

**What B brings in that the study does not test.**
1. Order by number of buyers. The study pools purchases. None of its registered lines is split by how many pickers
   bought the same stock, and section 6 says "Nothing else is computed". A positive pooled mean is compatible with
   "more buyers is better", "no difference" and "crowded purchases do worse". B assumes the first. Only the ledger
   can show it (P1 and P1n side by side).
2. Size and popularity. The study measures each purchase against stocks of the same sector and size. The desk rank
   has no such control. Large, liquid, widely followed companies collect more new 1% positions. Nine desk companies
   have 20 or more specialist buyers inside four quarters. P1n will lean to the largest and most popular names, and
   the deciding comparisons of section 7 (random-score books, the figures-only shadow) do not take size out. The
   yes/no form has the same lean, more weakly.
3. Many buyers at once is also a sign of a recently popular stock (crowding). Not tested.
4. Ranks flatten the top: thirty buyers count little more than twenty. The study's portfolio does not flatten. So
   B lies between the yes/no form and the study's literal weights.
5. Distinct pickers, not purchases: a picker that buys, sells and buys again inside the window is two purchases in
   the study and one picker here. Small, but it must be said.
6. What a count means depends on how many specialists the sector has (290 for information technology, under 10 for
   four sectors). Ranking inside the desk removes the scale, not the meaning.
Not new with B: a company with no purchase gets a negative score. The yes/no form does the same (-1.15).

**The options.**
- A (leave yes/no, record the counts). It does not break: the combiner works at any frequency. It gives +0.87 /
  -1.15, a split of the desk in two. Its defect is that it is further from the study's unit than need be, and that
  at 57% frequency one buyer among 290 technology-heavy funds weighs as much as thirty. Count stays 0. Second choice.
- B. Approved with corrections. Three things speak for it beyond the proposal's reasons. First, it is a strict
  widening of what is registered: when no company has more than one picker, the ranked count gives exactly the
  yes/no score after standardising (checked: 18 of 169 gives +2.896 either way; one of 169 is cut at +3 either
  way). So the case section 6 had in mind is unchanged. Second, zeros are ranked with everyone else, so finding G1
  of the first check (no rank "among the few companies that have one") is respected, provided M3 is written in.
  Third, nothing is dropped; the yearly rule can move weight back from 2028 on ledger data.
- C (weight both). Not approved. The two forms are near-copies of one tested idea; the study cannot choose between
  them; and section 5 would then split the purchases weight four ways once P2 exists.

**Other forms I looked at, none using an outcome.**
- The raw count, standardised and cut at 3 (the study's literal weights). Not better: a few companies would stand
  at the cut and the rest near zero; the family would be a popularity score.
- Buyers minus sellers. The study describes exits and decides nothing on them (its section 8). Record only, as the
  proposal says.
- The count ranked inside size thirds of the desk, to mirror the study's "similar stocks". Nearer to the study's
  comparison, but I cannot see how counts spread over size (the status does not show it), and a third of the desk
  with almost no purchase would give a signal nobody has looked at. The lead may register it as a recorded form
  (weight zero) with an exact definition. I do not require it. I require the lighter guard of M5.
- Adding a line "by number of buyers" to the study before its report runs. It would need new code and a new check
  of a module that is approved and whose pull is running. Not recommended.

## 3. The text: case by case

- **Zero.** "Every company has a value, 0 included" is right and must stay explicit. The proposal's section 4 text
  calls the signal "kind: level", and section 6 says of a level signal "ranked among the desk's companies that have
  a value; missing is 0". A builder who reads zero as "no value" would rank only the buyers. That is the error G1
  removed. Hence a third kind, "count" (M3). Zero also covers a desk company that the feed found in no book.
- **Ties.** "Share the mean of their ranks" is complete once r is written out. v1.2 never says how a rank becomes
  r (rank / n, (rank - 1) / (n - 1), or (rank - 0.5) / n). For a family with one signal it makes no difference after
  standardising; with two signals in the family it does. Fixed in the text for the count: r = (mean rank - 1) /
  (n - 1). The same gap is open for level signals (see section 4, can wait).
- **A wrong order?** I found none inside the rule. Two things to know. A desk company that no book holds scores as
  "not bought" (-1.03), not as "unknown" (0); that is the same under yes/no. And the largest single step is still
  from zero to one buyer (about 1.1 standard deviations on this desk), because 73 companies share the zero.
- **Every count equal.** No spread, adds nothing, passes nothing on. Covered by the proposal; kept.
- **A desk of one company.** (n - 1) is zero. The text says: no spread.
- **P2 not computable.** Unchanged: P2n cannot be computed until 30 pickers have a record; its weight passes to
  P1n; an edge for P2 alone leaves figures at 80. One open point belongs here: section 4a says "thirds among the
  pickers that have a record at the scan", the study's 5.3 fixes the third at the purchase's quarter-end. For a
  count of "pickers of the group" this must be one thing. Fixed in the text: at the purchase's quarter-end.
- **Empty at a scan (section 5).** All counts zero is the all-equal case. Same treatment as v1.2. No change.
- **Section 5's words.** It names P1 and P2 as the weighted signals. The proposal says section 5 is unchanged; then
  the weight would sit on signals that are now recorded at zero. One sentence fixes it (M2).
- **Paper portfolio (section 7).** Nothing breaks. N, the keep rule, the weights and the cap work on any combined
  score. The meaning shifts: at weight 40 the book leans to the most-bought names, which are likely the largest and
  least volatile, and the weight rule (score over volatility) leans the same way, up to the 5% cap. The two deciding
  comparisons do not separate that lean from skill. This goes to OPEN-R (M5).
- **Section 8.** Nothing breaks. The yearly rule will meet P1 and P1n as near-copies; its fixed shrinking of
  correlations is the place for that.
- **Still buildable two ways after the text below:** nothing in the purchase forms that I can find. Outside them:
  the r formula and ties for level signals, and whether the standard deviation divides by n or n - 1 (v1.2's
  examples fit both; it moves no order).

## 4. What else the rehearsal's counts contradict or leave unsaid (findings only)

**Contradicted.**
- Section 6's rare-event paragraph: 96 of 169 desk companies have a running P1 purchase, 143 a P0 purchase. "Nearly
  every company with a live purchase is in the book" cannot hold with 96 companies and 40 places. P0 as a yes/no
  form has almost no spread on this desk (85% on).

**Left unsaid.**
- One sector is home to most pickers. Under the SIC-based sectors, information technology is the home sector of
  1,333 of 2,183 pickers (61%) and of 290 of 591 specialists (49%). The 1,333 touches no signal: home sector matters
  only for specialists (and for the class a record is shrunk toward). The 290 matters. When one sector is a third
  or more of the market by value, "half the book in it" is a modest overweight; for utilities it is twenty times
  the market's share. So "specialist" is a much weaker statement for technology than for any other sector, and P1
  on the hard-technology desk is the signal of technology-heavy funds, not of narrow sector experts.
- P1 hardly exists in six sectors. Of 2,691 running P1 purchases in the panel, 1,124 are in information technology
  and 854 in health care (73% together); with financials and real estate 91%. Industrials: 20 of 2,430 new
  purchases. The study's pooled S-own figure will very likely be made in the same few sectors. The registration
  already says the pooled result is a starting assumption for a desk; it does not say how narrow its base is.
- Exits are as common as purchases on the desk (X1 93 companies, X0 140). Most companies have buyers and sellers at
  once. Nothing to change; the net form is recorded.
- The second desk: financials have 65 specialists and 346 running P1 purchases over the whole sector. Whether P1
  has any spread on a banks desk is not known. Belongs to OPEN-B.

**To settle before the study's report is read** (after that, each is a change made with the outcome in reach):
1. This change: section 16, the CHANGES row and the study's amendment 4 committed (M2).
2. That sectors, the 50% test and the home sector stay as registered, said in so many words with the counts above,
   and that the study's lines by sector move neither the form nor the desk. (In section 16 below.)
3. The third of a P2 purchase fixed at its quarter-end. (In section 16 below.)
4. Section 12 counts the closing of an open item after the report has been read "where the item touches purchases",
   and does not say which items do. On a plain reading OPEN-W (the rule that moves the purchases weight from 2028)
   and OPEN-R (the reading of a book in which purchases weigh 10 or 40) touch purchases. Either close both before
   the report is read, or write one sentence now that says which open items are held to touch purchases. Otherwise
   that question will be argued after the result.

**Can wait until before the first live month.**
- The r formula and ties for level signals; the divisor of the standard deviation (with OPEN-F).
- How the reading rule keeps a size lean apart from skill (OPEN-R).
- The reading aid should say whether "largest book's share of all value" includes flagged books (it reads 26-31% in
  three quarters of 2024 and 16% to 86% up to 2022-09, against 3% to 6% otherwise); the 7 name mismatches "to be
  looked at"; the items of feed spec 11.5 and 11.6.
- A printed line per scan with each sector's share of all pickers' book value, so that a reader can see how far
  above the market a 50% specialist stands. Description only.

## The text to register

### (a) SYSTEM_REGISTRATION_v1.md: title to "v1.3", and new section 16

```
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
```

### (b) CHANGES.md: header to "running count of changes after a result: 1", and one row

```
| 2026-12-24 | 1 | SYSTEM_REGISTRATION v1.2 -> v1.3 (section 16): the weighted purchase signals are the counts P1n and P2n (number of different pickers with a running purchase of the company, ranked across the desk with zeros in, ties at the mean rank); the yes/no forms P1 and P2 stay recorded at weight zero; P2's third fixed at the purchase's quarter-end; section 6's numbers restated for a desk where a purchase is not rare; sectors, the 50% test and the home sector confirmed unchanged. Forward purchase study spec, amendment 4 (same sentence in its section 12). SEEN BEFORE THE CHANGE: counts of the first complete rehearsal of the live feed (run 51565539146, scan 2026-11-30): a P1 purchase runs for 96 of the desk's 169 companies, with the number of pickers behind each in six bands. NOT SEEN: any return, picker's record, study figure or name. The study's report did not exist | REFEREE_V1.3.md, approved with corrections M1-M6; counted | not needed (no reading rule or locked data changes); told |
```

### (c) FORWARD_PURCHASE_STUDY_SPEC_v1.md: new section 14

```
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
```

Also to log in PURCHASE_FEED_SPEC_v1.md (one line, no rule): the status prints a "Reading aid" (bands of distinct
pickers per company for panel and desk, buyers minus sellers, events by the stock's sector, quartiles of the
pickers' books), as aggregates only. feed.py itself does not change: it already keeps the count of distinct pickers
behind every signal.

## In plain terms

The system planned to mark a company with a simple yes or no: has a sector specialist newly bought it in the last
year. The first real run showed that on the technology desk the answer is yes for more than half the companies, so
the mark says little. The lead wants to count how many specialists bought each company instead, and I agree,
because the study that will decide how much this signal weighs also counts every purchase, and because the old
yes/no mark is kept in the record beside the new one. The change was made after looking at how the signal is spread
over the desk, though not at any return, so it is honestly logged as the first change after a result (count 1); it
does not need the user's yes, but she should be told. What the study cannot show is that "bought by many" beats
"bought by one", and the count leans to large, popular companies, so that lean is now printed every month and has
to be dealt with when the rule for reading the live record is written. Everything here must be on file before the
study's report is read; after that, the form of this signal should not be touched again without the user.
