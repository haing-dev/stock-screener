# Referee's note: registration v1.6 (the ledger, months and returns, the random books' numbers)

Independent referee, 2026-12-25 (UTC). The same referee who wrote REFEREE_OPEN_W_R.md, on the points that note
left "with OPEN-L". I read the registration as registered (v1.4, sections 3, 7, 12, 13, 17, 18, 19), the cover
status and triage_returns.py first, wrote down what sections 17.1, 17.2 and 18.2 still need, and read the lead's
proposal last. I worked only in /tmp/wr_referee, alone, with no network. Nothing was committed and nothing on the
user's PC was touched.

**Brought in line with REFEREE_V1.6_ADDENDUM.md the same day.** The lead's first word to me was that no return
of the desk's companies had been computed by anyone. I took it over into 24.0 and the row. It was not true: the
judgment pilot of 2026-12-23 had been scored against returns of desk companies, and the lead had read its
aggregates. The lead sent the sentence back before anything was registered. Changed since the first version of
this note: the heading line of section 24, 24.0, 24.6 (a passage added, M13), the row, the sentences of my own
sections that repeated the wrong statement, and three sentences on the cover check's rates and the tail shares
(listed at the end of the addendum). The addendum says why no ruling changes.

What I could not check from this folder, and take as stated by the lead:
- that no live month exists, and what had been seen of the desk's returns (24.0 as corrected);
- sections 20 to 23 of the registration (v1.5). My copy ends at section 19. The proposal asks for "a new section
  24", so four sections exist that I have not seen. If any of them speaks of months, returns, scans or the first
  scan, the lead must check that section 24 does not contradict it before pasting;
- the change log after its row of 2026-12-24 (my copy shows a running count of 1 and no row for v1.4 or v1.5);
- qs/backtest.run_returns and the screens' sealing code, which triage_returns.py and the proposal lean on.

Input hashes (sha256, first 12): proposal 0e6d7e86ec1b, registration as registered c53279a1e5d4, cover status
193d7c3cc616, triage_returns.py 8826105906b6. My scripts and outputs are in /tmp/wr_referee/scratch/v16 (list at
the end of section 2).

## Verdict

**APPROVED WITH CORRECTIONS.** OPEN-L, OPEN-V and OPEN-M may be closed now, with the text of section 24 below and
not with the proposal's own wording. The frame of the proposal stands: month-end scans, months built from the
panel's two return periods, a write-once ledger with clear manifests and a hash chain, a seed that is a pure
function of desk, book and company. Thirteen corrections (M13 came with the addendum). Four of them change what
a number is (M1 to M4); the others close gaps or pin wording.

- **M1. A period without a return counts as the mean of the company's size group, not as zero.** Zero gives the
  holder a slice of cash, so the holder's result moves against the market. In my simulation that bent both
  comparisons whenever the missing companies leaned to what the book holds; the group mean never did. The zero
  form is printed beside every reading as a record.
- **M2. The -30% stand-in is not a return, and returns need a restatement rule.** triage_returns.py values a
  company that left the exchange at -30% until its last price is looked up, and rewrites the file later. The
  proposal would seal the -30% for good. Added: the stand-in counts as "no return"; a month is restated when the
  real figure is on file; any other change of a sealed return needs a logged cause; a scan itself is never
  restated.
- **M3. Volatility uses the twelve months that ended at earlier scans.** "The last 12 monthly returns before the
  scan" can be built two ways. The month that ends at the scan runs to the next day's open, which was not known
  on the scan day. Also fixed: what "the desk's median" is, and that a filled period makes no monthly return.
- **M4. "Ended after", not "starts at or after" (proposal 2.5), and part 1 before part 2.** As proposed, the run
  may read the month that ends one trading day after the scan day before the scan is sealed. Now: a scan reads no
  return that ended after its scan day; its part of the folder is committed first, the month's returns second.
- **M5. The first scan, made honest in so many words.** One run of checked, committed code; nobody who finishes
  the code looks at the desk's January returns; a definition not registered before the scan day cannot be
  computed at that scan; the scan is marked "sealed late" and every reading shows the record with and without it.
- **M6. A scan that is not made.** "Holds its last book" is spelled out: same companies, same size groups, same
  weights with no drift and no trade, the purchase signals' clock runs on, the month's returns are still sealed.
- **M7. The seed is pinned to the last bit.** The 8 bytes can be read two ways (high byte first or low byte
  first); the two give unrelated numbers. Fixed: the first 16 hexadecimal digits, compared as whole numbers,
  with one worked example to test against. A later desk's id is fixed before its first scan.
- **M8. The random books' text is pinned, and the sealed text is the record.** Exact line format; the hash is of
  that text; returns and next month's holdings are read from the weights as written, not computed again.
- **M9. The ledger: a folder in two parts, and four things added to what is sealed or printed.** Each company's
  volatility as used; the family weights in force and what section 5 passed on; the files each part read; the
  time of sealing. Hashes in clear files are of files as stored. A change of the site password must not change
  the record.
- **M10. Traded value of the book and the figures book is defined** (as 17.4 defines it for a plain book).
  Section 7 and 18.3 charge "0.10% of traded value" and never say what traded value is.
- **M11. Words.** A month is named by the scan that starts it and ends at the next scan; its return is known one
  trading day after that. How "returns that end at or before the December scan" (17.3, 18.1) is read. The
  periods of a month must join. "As a rule two" periods, not always two.
- **M12. The record.** Section 24.0 and the row say what was known of the desk's returns (the judgment pilot's
  aggregates and the cover-check counts; corrected by the addendum), that the study's report had been read, and
  that the section holds for the scan of 2026-12-31 only if it is on origin/main before that day.
- **M13 (addendum). An aggregate is a return, whichever part of the project made it.** 24.6 forbids those who
  finish a scan's code to read or add up later returns of desk companies. A passage added: a median, a list's
  return or a rank correlation counts, also when a pilot's scoring or a screen made it. The pilot is the case
  in point: its script added desk returns up, the lead read the aggregates, and the sentence handed to me
  still said that no return had been computed. I do not know why, and the text does not need to know.

## 1. The five questions

**Question 1. Is a missing period return as zero fair to the book, the random books and the size-matched line
alike? Would "the mean of its size group" be better?**

Zero is even-handed in form and not in effect. The proposal applies it everywhere at once (book, lists, group
mean), which is the right way to apply any rule. But a zero is a position: whoever holds the company holds a
slice of cash for the period. Its excess for that period is minus the return of its size group. So the holder
loses against the others when the market rises and gains when it falls. That washes out only if the companies
without a return are spread over the lists by chance. If they lean to what the book holds (cheap companies that
get taken over; companies the specialists bought; companies that fall out of the panel), comparison A and
comparison B pick up the direction of the market. Section 2.1 gives the sizes: nothing at all when the missing
companies lean to nothing; 0.01 to 0.04 in the place and 0.01 to 0.05 in the t at one or two companies a month;
0.05 to 0.33 in the place in the stress cases (eight companies a month); where the lean is to the book's own
score and the market keeps one direction, the share of no-skill records in a tail is two to five times as high.

The mean of the size group is better, for five reasons.
1. By construction the company then adds nothing to any list's excess for that period: the list's return on it
   and the size-matched line on it are the same number. No market, rising or falling, can turn it into a result.
2. In the simulation it cannot be told from knowing the true returns: mean place within 0.013 and mean t within
   0.02 of the true-return figures in all 16 cases, in both directions of the market.
3. It is what the registration already does where the question came up before. Section 4a: a stock whose price
   file stops "counts to its last price and at that peer return afterwards". The study's amendment 1: an exit's
   "following months carry the sector's return". The size group is the desk's registered notion of a peer (17.1).
4. Section 7 says "no cash". A zero is cash.
5. One rule covers every kind of missing return, so no script has to decide which kind it is looking at.

What speaks for zero, said fairly: for a company that left the exchange for cash, zero is what a holder who did
nothing really had for the rest of the month. The fill credits the proceeds with the neighbours' return. For
that one kind, zero is the truer account of the paper book and the fill is the cleaner test of selection. The
two comparisons are tests of selection, so the fill decides; and the zero form is printed beside every reading
as a record, so that anyone can see whether the choice ever mattered. That is what I think a neutral person
would choose: the form that cannot lean, with the other one shown.

Two things neither form can do. A company that drops out of the panel on the 15th without leaving the exchange
has no return for the second period; if it goes on falling, nobody sees it, and whichever list held it is
flattered. And in a single record with many missing returns the place can be off by noise under either form (up
to 0.4 in the worst of my runs at eight companies a month). The manifest's counts are the guard. How many such
periods there will be is not known today, and I do not want to guess it. The cover check looks back, not forward:
5 of 175 and 3 of 164 companies lacked at least one of the 24 periods of the year before the scan, new listings
among them. The desk went from 175 companies to 164 in five months, but a company can leave the desk (price
under $5, under $2m traded a day) and stay in the panel with its returns. These counts allow anything from a few
companies a year to about one a month. The first manifests will say.

One finding the proposal did not have: triage_returns.py gives a company that left the exchange a stand-in of
-30% when its last price has not been looked up yet, and replaces it at a later run. Sealed "as the Triage files
hold them", a takeover target at a 5% weight would cost the book 1.5 points in a month in which it lost nothing,
and the ledger could never take it back. Hence M2: the stand-in is "no return" and is filled; the month is
restated when the real figure is on file.

**Question 2. Does 2.1 to 2.5 keep the first scan honest when its code is finished in January? What would you
add?**

Its two main rules are right: every definition registered before the scan day (2.3), and a scan that is not
sealed in time is never made later (2.4). What is missing is what makes them bite. Added in 24.5 to 24.8:
1. A definition that is not on origin/main before the scan day is "cannot be computed" at that scan, by section
   5's own word. As proposed, nothing says what happens to it.
2. "Ended after", not "starts at or after" (M4). As proposed, the run may read the month that ends at the open
   after the scan day before the scan is sealed, and volatility may be built on it.
3. Part 1 of the folder is committed before the run reads any later return; the returns are a second commit.
   The order is then on the branch for anyone to see.
4. One run of committed, checked code. A run is repeated for a failure, never for what a scan shows.
5. The people and agents who finish the code do not read or add up the desk's January returns until the scan is
   sealed. The proposal binds code ("no code reads"); the risk in January is not code.
6. Code choices are logged with their scan day, and the manifest carries the hash of CHANGES.md at sealing.
7. The scan is marked "sealed late" (more than 10 days after its scan day; the panel settles in three), and
   every reading prints the place and the t once more without such months.

With these I accept a first scan sealed up to 30 days late. The reason it matters to get this right and not
simply start a month later: a desk that starts with the scan of 2027-01-31 has 11 months by December 2027, so
its first reading and its first weight update move from January 2028 to January 2029 (17.7 and 18.1 need 12).
That is a strong pull to stretch the time limit. It must not be stretched: 24.8 says what happens instead.

Not in my folder, so only named: whatever the first scan needs besides this section (the figures composites,
the sector drivers, the judge's packs) falls under the same rule. What is not registered before 2026-12-31
cannot be computed at that scan.

**Question 3. Is anything in section 3 short of what sections 17 and 18 need at the January updates?**

I walked every formula of 17.4 to 17.8 and 18.2 to 18.6 against proposal 3.3 and 3.4. Short:
1. Each company's volatility as used. Without it no list's weights can be rebuilt and the random books' text
   cannot be checked.
2. The four family weights in force at the scan and what section 5 passed on. From 2028 the weights change every
   January; a reader must see which weights made a book.
3. "Cost" is sealed for every list, but traded value is defined only for plain books (17.4). Section 7 and 18.3
   charge the book and the figures book on "traded value" and never say what it is (M10).
4. The returns of a month are sealed "into the next scan's folder". If that scan is not made, they have no home.
   Hence a folder in two parts, and a part 2 that does not depend on a part 1.
5. Which returns the January rules read once a month has been restated (the part written last), and that a scan
   is never restated.
6. Each period's return with its mark and its fill, not only the month's return: needed for the zero form, for
   restatements and for any audit.
7. The desk at equal weight and the index funds: section 7 reports them, the proposal does not seal them.
8. The files each part read, and the time of sealing.
Not short: every signal's x is sealed, so 17.8's yearly note for every signal, weighted or recorded, can be
rebuilt; the plain books and shadow judges' books are there; the size groups are there; the hash chain is there.

**Question 4. Is the seed of 4.1 enough for "drawn once and kept for good"?**

Yes, and it is better than a draw: the number is a pure function of desk, book and company, so nothing is ever
drawn and nothing can be drawn again, at any scan, on any machine, after any absence. The numbers behave as
uniform and independent (section 2.2). Four things have to be pinned (M7):
1. The byte order. "The first 8 bytes read as an unsigned whole number" has two readings. They give unrelated
   numbers: two companies keep their order in 50.0% of cases. Two honest builders would build two different sets
   of random books. Fixed as "the first 16 hexadecimal digits, the first digit counting most", with one worked
   example in the text.
2. Compare the whole numbers. The division by 2 to the power 64 keeps 53 of 64 bits; I found no tie in 176,000
   numbers, but there is no reason to divide at all.
3. A later desk's id must be fixed before its first scan. The numbers are public and can be computed years
   ahead; that is harmless only because "hardtech" is written down before any live month exists, and before
   any combined score or size group has been computed. An id chosen later could be chosen for the random books
   it gives.
4. A company is its SEC number. One that gets a new number after a reorganisation gets new random numbers. That
   is acceptable and has to be said.

**Question 5. Does any of it count as a change under section 12?**

No. See section 3.

## 2. What I ran

### 2.1 A period without a return: zero against the mean of the size group

scratch/v16/ref_m.py. The invented desk of my earlier note (169 companies, ten years, four family scores with
their own persistence, the combiner, the portfolio rule of section 7, size groups of 8, 200 random books with one
fixed number per company, the size-matched line, costs, the registered t). New: every month is two periods, as
the panel has them, and each month some companies lack the return of the second period. Both forms are computed
on the same data, so the difference between them is exact and not a matter of luck. A third line uses the
returns the companies really had, which only invented data can show. No score has any skill. 250 runs a case.

"Lean": a company one standard deviation higher on the named score is 2.7 times as likely to be the one without
a return. "Rising": the desk gains 2% a month on average; "falling": it loses 2%; "mixed": plus 1%; all with the
usual swings of 5% a month.

| Missing companies lean to | a month | desk | weight in them: book / figures book / mean random book | zero minus fill: place at reading 10 | t at reading 10 | under zero: place 0.95 or higher / 0.05 or lower at reading 10 | with the fill | fill minus true returns: place |
|---|---|---|---|---|---|---|---|---|
| nothing | 2 | rising | 1.2 / 1.2 / 1.2% | -0.002 | -0.003 | 7.2 / 10.4% | 7.6 / 10.4% | -0.002 |
| nothing | 8 | rising | 4.7 / 4.7 / 4.7% | -0.001 | +0.008 | 9.2 / 7.2% | 10.0 / 7.2% | +0.003 |
| nothing | 8 | falling | 4.7 / 4.7 / 4.7% | +0.001 | -0.007 | 7.2 / 11.2% | 7.2 / 10.0% | 0.000 |
| the book's score | 1 | rising | 1.8 / 1.3 / 0.9% | -0.019 | -0.026 | 8.4 / 7.6% | 8.8 / 6.8% | -0.004 |
| the book's score | 1 | mixed | 1.8 / 1.2 / 0.9% | -0.006 | -0.014 | 7.6 / 8.8% | 8.4 / 8.4% | 0.000 |
| the book's score | 2 | rising | 3.5 / 2.5 / 1.7% | -0.034 | -0.047 | 8.0 / 14.0% | 9.2 / 11.6% | +0.004 |
| the book's score | 2 | falling | 3.5 / 2.5 / 1.7% | +0.038 | +0.048 | 10.0 / 8.0% | 9.2 / 11.6% | +0.008 |
| the book's score | 8 | rising | 13.7 / 9.7 / 6.9% | -0.133 | -0.185 | 3.2 / 16.4% | 7.6 / 6.8% | +0.003 |
| the book's score | 8 | falling | 13.7 / 9.8 / 6.9% | +0.167 | +0.203 | 20.4 / 3.6% | 4.8 / 8.8% | +0.010 |
| the book's score | 8 | mixed | 13.7 / 9.8 / 6.9% | -0.056 | -0.091 | 5.2 / 12.8% | 8.0 / 11.6% | +0.001 |
| the book's score, whole month missing | 8 | rising | 13.7 / 9.8 / 6.9% | -0.252 | -0.378 | 0.4 / 36.0% | 6.4 / 10.0% | +0.004 |
| the book's score, whole month missing | 8 | falling | 13.7 / 9.7 / 6.9% | +0.325 | +0.426 | 31.2 / 0.4% | 6.4 / 8.8% | +0.013 |
| the purchases score | 2 | rising | 2.4 / 1.3 / 1.8% | -0.014 | -0.052 | 9.6 / 8.4% | 10.8 / 8.0% | +0.005 |
| the purchases score | 8 | rising | 9.6 / 5.0 / 6.9% | -0.046 | -0.194 | 4.0 / 16.0% | 4.0 / 11.6% | -0.004 |
| the purchases score | 8 | falling | 9.7 / 5.1 / 6.9% | +0.066 | +0.184 | 16.4 / 4.4% | 13.2 / 8.4% | 0.000 |
| the figures score | 8 | rising | 9.1 / 11.6 / 5.2% | -0.076 | +0.172 | 4.0 / 14.4% | 9.6 / 10.4% | +0.005 |

(The tails with the fill are 7 to 12% and not 5%, because the figures of this invented desk lean on a style that
moves prices; that is section 18.7's point and has nothing to do with missing returns. The standard errors of
the paired columns are 0.001 to 0.011 for the place and 0.003 to 0.015 for the t.)

Reading.
- **Zero can bend both comparisons; the fill cannot.** Where the missing companies lean to nothing, the two
  forms agree to the third decimal. Where they lean to what the book holds, zero moves the book against the
  market, month by month: with eight companies a month, the book minus the mean random book is 0.22% lower in a
  month whose missing period rose and 0.17% higher in one that fell. Over ten years of one direction that is
  0.8% a year and 0.13 to 0.17 in the place. The share of no-skill records at 0.05 or lower goes from 7% to 16%
  in a rising market; at 0.95 or higher from 5% to 20% in a falling one. With the whole month missing the place
  moves by 0.25 to 0.33.
- **Comparison B bends too.** Where the missing companies lean to the purchases score, the book holds twice as
  much of them as the figures book, and the t moves by 0.19, down in a rising market and up in a falling one.
- **The two comparisons can be pushed apart.** Where the missing companies lean to the figures score, the
  figures book holds the most of them: under zero comparison A falls (place -0.076) while comparison B rises
  (t +0.17). A rule that can set the two deciding comparisons against each other for no reason is not neutral.
- **At one company a month, neither form matters much.** Leaning strongly to the book: 0.006 to 0.019 in the
  place, 0.01 to 0.03 in the t; "ahead" or "behind" given by one form and not the other at some reading in
  about 1% of runs. The real rate is not known yet: the counts on hand allow anything from a few companies a
  year to about one a month (section 1, question 1). So this is a choice on principle and on the worst case.
- **The fill is not the truth either.** It is a little smoother than a real return, which moved the mean place
  up by 0.003 on average (at most 0.013): a small fraction of zero's lean, and not tied to the market's direction.
  In single runs with eight companies missing, either form can differ from the true-return place by noise.

### 2.2 The seed

scratch/v16/ref_seed.py and ref_seed2.py. Books 1 to 1,000, desk id "hardtech", three sets of 176 invented
company numbers (spread from 1,000 to 2,100,000; 176 in a row from 1,045,800; 1 to 176), and three sets of
2,000 for the tails. A numpy generator of the same shape beside it as a yardstick.

| Check | Result |
|---|---|
| uniform: 176,000 numbers against the uniform (Kolmogorov-Smirnov; chi-square on 100 bins) | p 0.95 / 0.36 / 0.68; p 0.85 / 0.84 / 0.26; mean 0.4995 to 0.4999, variance 0.0831 to 0.0835 (1/12 = 0.0833) |
| uniform, book by book: share of the 1,000 books that fail at 5% | 4.6 / 4.0 / 6.4% |
| two books, all 499,500 pairs: correlation across the companies | mean 0.000; spread 0.0755 to 0.0757 (chance: 0.0756); largest 0.34 to 0.39, smallest -0.33 to -0.36; the generator: 0.33 to 0.35 and -0.34 to -0.36 |
| neighbouring books k and k+1 | mean -0.001 to +0.001, spread as chance |
| two companies, 15,400 pairs: correlation across the books | mean 0.000; spread 0.0314 to 0.0319 (chance: 0.0316) |
| companies next to each other in SEC number | mean correlation +0.001 to +0.004, spread as chance |
| one company along k: lag-1 autocorrelation | mean -0.002 to 0.000 (chance: 0, spread 0.032) |
| link with the size of the SEC number; with k | mean correlation -0.004 to +0.005 |
| inside groups of 8: a company's place in its group over the books (chi-square, 7 df) | mean 6.2 to 6.8 (chance: 7); above the 5% point in 2.8 to 4.5% |
| which of two companies of a group is the higher one, 7,000 pairs x 3 sets | beyond 1.96 in 5.1 to 5.5%; beyond 3.29 in 0.04 to 0.11% (chance: 0.10); the generator: 5.2 to 6.0% and 0.07 to 0.13% |
| the same book and companies under another desk id | unrelated (mean correlation +0.003) |
| distinct numbers; ties after the division | 176,000 of 176,000; none |
| the 8 bytes read low byte first | other numbers; two companies keep their order in 50.0% of cases |
| the SEC number written with leading zeros | another number |

The numbers behave as uniform and independent across k and across companies, also for company numbers that
differ by one. Nothing in them needs to change. What needs pinning is how they are written down (M7).

My scripts (sha256, first 12): ref_seed.py 89cf86a14a04; ref_seed_output.txt f9a41a053ebf; ref_seed2.py
cad4438747c1; ref_seed2_output.txt 90192bb4ba20; ref_m.py 496b36b4db9c; outputs outm_*.txt, one file a case
(16 cases); table.py and show.py only print them. All seeded. They should be kept beside this note.

## 3. Does any of it count under section 12?

**Ruling: no. The running count stays 1. No user's yes is needed. She should be told in a plain sentence.**

The test of section 12 for closing an open item: it counts when a live month of that desk exists, or when the
forward purchase study's report has been read and the item touches purchases.
- No live month of any desk exists. The first scan day is 2026-12-31. This holds only if section 24 is on
  origin/main before that day; registered later, it would close OPEN-L after the desk's first month had begun,
  and by its own 24.6 it could not serve the first scan.
- The report has been read (section 19). So the question is whether OPEN-L, OPEN-V and OPEN-M touch purchases.
  I ruled that they do not before the report was read (REFEREE_OPEN_W_R.md, section 6, point 3), and I see no
  reason to rule otherwise now. OPEN-M is a printed line. OPEN-V is a check that returns exist. OPEN-L is how
  things are stored, dated and hashed, and how a return that is not on file is treated. Every rule of section 24
  treats all lists alike: the book, the figures book, every family's plain book, the random books. None changes
  a signal, a weight or a portfolio rule.

Three places where section 24 does more than store, looked at one by one.
1. The missing return (24.3). It moves numbers of every list. Section 17.2 left it open by name ("OPEN-L")
   before the report was read. The form registered is the one that cannot favour any list; the lead's own
   proposal (zero) would, if anything, have cost a purchases-heavy book in a rising market. Knowing that
   purchases start at 40 cannot have bent a rule whose effect on a purchases-heavy book is nil by construction.
2. Volatility (24.4), traded value (24.17), a scan that is not made (24.9). Each completes a sentence of section
   7 that could be built two ways; none replaces a registered wording. That is the difference to v1.3, where a
   registered definition ("counts once") was replaced after its effect had been seen, and which was counted.
3. What had been seen (corrected by the addendum). Two things. The cover check's counts: how many desk
   companies have a return in each of 24 periods, accounts, forms. They are the plumbing counts OPEN-V was
   written to collect. And the judgment pilot of 2026-12-23: scored on the runner against returns of desk
   companies from 2026-06-30 to 2026-11-30; the lead read its aggregates (the desk's median return of -25.4%,
   the 40 largest at -15.8%, rank correlations of the AI forecasts and of some plain figures with those
   returns). No combined score, size group, book or random book had ever been computed.

So a result had been seen, and the first sentence of section 12 has to be tested as well: a change to a weight,
a portfolio rule or a registered definition after a result has been seen.
- Section 24 changes none of the three. It completes what sections 3, 7, 17.2 and 18.2 left open.
- The one borderline case is the -30% stand-in (24.3). Section 7 takes returns "from the Triage return files",
  and the stand-in is in those files. But the files mark it as a stand-in and replace it themselves, and 24.14
  follows them. What 24.3 settles is what a write-once ledger holds in between. That is OPEN-L.
- No rule of section 24 can use what the pilot showed. The lead knew that the desk had fallen by about a
  quarter in five months. The only rule whose effect could depend on the market's direction would have been
  the lead's own (zero); the fill has no effect on any list's excess, whichever way prices moved. Volatility,
  traded value and the timing rules treat every list alike and read no direction.
- The pilot's result is older than the registration itself (v1 is of 2026-12-24). On the lead's word, nothing
  about the desk's returns has been seen since the three items were opened, apart from the forward purchase
  study's report (section 19: purchases up to 2024, by sector at the finest) and the cover check's counts.

If any of this is committed after 2026-12-30, or after anyone has read or added up a return of the desk's
companies for a period that ended after a scan day, this ruling does not hold: the closing would then count and
would need a new referee's note.

## 4. The text to register

### (a) SYSTEM_REGISTRATION_v1.md: new section 24

```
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
if 24.6 holds for that scan day and part 1 is sealed before 2027-01-31. If not, the desk starts with the first
month-end scan for which both hold. Said plainly: the code for the first scan is finished in January, so that
scan is sealed late, when part of January's prices are public. What keeps it honest is 24.5 to 24.7: every
definition was registered before the scan day; the scan reads nothing later than the scan day; it is made by one
run; those who finish the code do not look at the desk's January returns; the scan is marked, and every reading
shows the record with and without it.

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

### (b) CHANGES.md: one row (the header's running count stays 1)

```
| 2026-12-25 | 1 | SYSTEM_REGISTRATION v1.5 -> v1.6 (section 24): OPEN-L, OPEN-V and OPEN-M closed. Months and returns (a month is named by the scan that starts it; its return is the product of the panel's period returns; a period without a return of the company's own, the -30% stand-in included, is filled with the mean of the other companies of its size group, and the zero form is printed beside every reading); volatility from the twelve months that ended at earlier scans; what a scan may read, one run, part 1 before part 2, the time limit, 'sealed late'; until a scan is sealed, those who finish its code read no later return of the desk's companies, aggregates and other workflows' figures included; the first scan (2026-12-31 if everything it needs is registered before that day); a scan that is not made; the ledger (a folder in two parts, what is sealed, clear manifests with a hash chain, restated returns, a scan never restated); the random books' numbers (first 16 hex digits of a sha256, compared as whole numbers) and their sealed text; traded value of the book and the figures book as 17.4. No registered definition is replaced and no live month of any desk exists, so it is NOT a counted change: the count stays 1. The forward purchase study's report had been read (section 19); the three items do not touch purchases in the sense of section 12 (every rule treats all lists alike; no signal, weight or portfolio rule changes). KNOWN BEFORE IT WAS WRITTEN, of the returns of the desk's companies (the lead's word): the aggregates of the judgment pilot of 2026-12-23, scored on the runner against the returns of desk companies from 2026-06-30 to 2026-11-30 (median of the 40 largest -15.8%, of the whole desk of 175 -25.4%; rank correlations of the AI forecasts and of some plain figures with those returns; top third minus bottom third by forecast; no single company's return printed or read), and the counts of the cover check of 2026-12-25 (runs 51724337213, 51725796803; no return printed). NEVER COMPUTED: a combined score, a size group, a book, a random book. NOT READ by the lead or any agent: a return of a period that ended after 2026-11-30. The one rule that puts a number in a return's place (the fill) was set by the referee in place of the lead's proposal and has no effect on any list's excess, whichever way prices moved. The referee's simulations use invented data only | REFEREE_V1.6.md with REFEREE_V1.6_ADDENDUM.md, approved with corrections M1-M13 (the referee replaced "a missing return counts as zero" by the mean of the size group, took the -30% stand-in out of the returns, and fixed which twelve months volatility uses; the first wording of the record said that no return of a desk company had been seen, which was not true, and the lead had it corrected before anything was registered); not counted | not needed (no registered definition replaced, no live month, purchases not touched); told |
```

### (c) Small edits that go with it

- Title: to "v1.6 (2026-12-25)".
- Section 13, rows OPEN-L, OPEN-V and OPEN-M, "Closed by": `closed in v1.6: section 24`.

## 5. Outside the text: what should go with it

Before the first scan is sealed:
1. **Commit before 2026-12-31.** Section 24, the row and the small edits, on origin/main. After that day this
   note no longer covers them (section 3).
2. **Check section 24 against sections 20 to 23**, which I have not seen, for any word on months, returns,
   scans or the first scan.
3. **The builder's tests** should plant these faults, since each is a way the build can drift from the text: a
   return that ended after the scan day changes part 1 (run part 1 twice on returns that differ only after the
   scan day: every hash must be the same); zero in place of the fill; a -30% stand-in sealed as a return; the 8
   bytes read low byte first; k or the SEC number with leading zeros; the month that ends at the scan used for
   volatility; part 2 written before part 1; a random book's weights computed again instead of read from the
   sealed text. The worked example of 24.15 is a ready unit test.
4. **Two small changes to the Triage return builder** would shrink the problem section 24.3 deals with. Neither
   is needed for the text to work. (a) Look up the last price of desk companies first, so that a stand-in rarely
   outlives the run that seals the month. (b) Compute both periods of a month for every company that was on the
   desk at the month's first scan, whether or not it is still in the panel on the 15th; then only a true exit or
   a missing price leaves a period without a return, and the survivor tilt named in 24.3 goes away. Adding
   companies to a return file changes no return the screens use. Both are code that carries a rule out; log
   them in CHANGES.md.
5. **Tell the user**: the ledger's rules are registered; a missing return is filled with the average of the
   company's size neighbours and not counted as zero; the first scan will be sealed late and marked as such;
   the record names the judgment pilot of 23 December, which had been scored on these companies' returns,
   and its first wording, which left that out, was corrected before anything was registered; the count is
   still 1.
6. **The same words stand in other places** (the registration's opening paragraph, earlier rows of the
   change log, perhaps sections 20 to 23). The addendum lists them. They are the lead's to settle.

A reminder that is not mine to rule on: the first reading and the first weight update come in January 2028 only
if the desk's first scan is 2026-12-31. If it slips to 2027-01-31, both move to January 2029.

## In plain terms

The lead asked me to approve the bookkeeping rules of the new system: how a month and its returns are defined,
how the record is stored so that nothing can be changed afterwards, and how the thousand random comparison
portfolios get their random numbers. I approve them with thirteen repairs. The main one: when a company's return
is missing for part of a month, the lead wanted to count it as zero; I tested that and found that zero quietly
turns into a small bet on the market's direction, which can make a portfolio with no skill look good in falling
markets and bad in rising ones, so the missing return is filled with the average of the company's nearest
neighbours in size instead, and the zero version is shown beside it. I also found that the price files put in a
placeholder of minus 30% for a company that has just left the exchange and correct it later; that placeholder
must never be recorded as a real return. The random numbers are sound: they behave exactly like fair draws and
can never be drawn a second time, once one detail of how they are written down is fixed. The first month's
portfolio will be computed a few weeks late because the code is not finished; that is acceptable only because
every rule was written down beforehand, nobody looks at January's returns while finishing the code, and the
month is marked as sealed late in every later reading. One sentence of the record was wrong at first. It said
that nobody had seen any return of these companies. In fact a pilot test two days earlier had been scored on
their returns of the last five months, and the lead had read its summary figures, among them that these shares
had fallen by about a quarter. The lead caught it and the record now says so. It changes no rule: the one rule
that could have leaned on the market's direction is the one I had already replaced by a form that cannot. I
added one sentence so that nobody finishing the code in January takes a summary figure of these companies'
returns for something harmless. None of this replaces a rule that was already written down, and the system
has no live month yet, so the count stays at one.
