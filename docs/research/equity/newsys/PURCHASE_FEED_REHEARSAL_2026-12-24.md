# Live purchase feed: read of the first rehearsal on real data (2026-12-24)

Spec 11.6 asks for this read before the first live month. Everything here is a count or an aggregate: the tables
that name managers and companies stay in the workflow's cache. No return and no study result is used. Scan date
2026-11-30, feed-1.2.0 on the side branch `agents/feed-1.2.0`. The full counts-only status of the last run is kept
in `rehearsal_2026-12-24/status_51565539146.md`.

## 1. The runs
| Run | Code | What happened |
|---|---|---|
| 51546556117 | 1.1.0 | Every request to the SEC failed: the user-agent secret holds a line break. Fixed (`clean_ua`). |
| 51548079649, 51551555541 | 1.1.0 | 34 data sets read (294,288 filings). Stopped with 6,263 identifiers "still to look up". |
| 51555080524, 51555815828 | 1.2.0 + counts | The 6,263 are exactly the identifiers with a wrong check digit. Letter-first identifiers had been asked under the wrong type: none of 6,633 matched. |
| 51557387069 | 1.2.0, fresh cache | 29.0 minutes. Letter-first identifiers now match (380 stocks). The guard stopped the look-ups at 26 refusals. |
| 51562603640 | + counts | All 26 refusals: "Invalid idValue format", first letter I or O (no CINS number starts with I, O or Z). |
| 51563162849 | + first-letter rule | Complete. 0 refusals. 0.8 minutes on the cache. |
| 51564337995, 51565539146 | + reading aid | The aggregates of sections 3 to 6 below. |
| 51571308952 | 1.3.0 (side branch) | Complete; the same counts. |
| 51575993495 | 1.3.0 on main, empty cache | Complete in one run of 28.9 minutes; 0 refusals; the same counts. |

The lead's first reading of the stop (a whole request refused) was wrong; the counts corrected it (spec 12.7).

## 2. Sources and identifiers
- 34 SEC data sets, filing windows 2018-07-01 to 2026-11-30; 6,647 submissions in the first window, 11,821 in the
  last. 227,495 first original filings selected over 33 quarter-ends.
- EDGAR: 0 filings, because the newest data set ends on the scan date. **The EDGAR reader has not run on real data
  yet.** It will at the first scan whose month is not yet in a data set.
- 43,159 identifiers in kept filings. Start with a digit: 36,526 (matched to a stock 3,762; known, not a stock
  10,398; unknown 22,366, of them 5,600 with a wrong check digit). Start with a letter: 6,633 (matched 388; known,
  not a stock 2,217; unknown 4,028, of them 663 with a wrong check digit and 114 that start with I, O or Z).
- Matched to a stock: 4,150 identifiers. The issuer name as filed shares no word with the company's name for 276
  of them; for 269 of these OpenFIGI's own name does (a renamed company); 7 are left to look at (0.2%).
- Unknown identifiers are mostly securities OpenFIGI no longer lists on a US exchange: companies that left the
  market are lost from the older books (a stated limit of the spec).

## 3. Books
- Kept books a quarter-end: 4,089 (2018-09-30) to 7,508 (2026-09-30). Books that pass the count and value test:
  1,886 to 3,164 a quarter-end; 81,237 passes in all.
- 19,107 passes (24%) are books with 151 to 400 identifiers of which at most 150 are stocks: the rest are funds and
  other securities. The study counts the same way (stocks of its set only).
- The share of a book's value that is matched to stocks: 50% to 58% for the middle book at every quarter-end since
  2018, with no drop in the older years. So the loss of companies that left the market does not show in the middle
  book.
- The share summed over all books is not a health figure: at 2018-09-30 one book holds 86% of all value, and one
  book holds 26% to 31% in three quarter-ends of 2024 (values a thousandfold off). The status's old "matched"
  column fell to 50% in those quarters for that reason alone.
- Unit flags (a book about a thousandfold off its neighbours, left out as registered): 17 to 50 a quarter-end
  before the SEC's change of unit; 1,080, 701 and 615 at the three quarter-ends after it (17%, 11% and 10% of kept
  books at 2022-12-31, 2023-03-31 and 2023-06-30); about 50 to 125 since. Stated limit: a manager that goes on
  reporting thousands is flagged for some quarters and then read a thousandfold too small, so it fails the $100
  million test.

## 4. Pickers and specialists (2026-09-30)
- 2,183 pickers. Quartiles: 27 / 59 / 96 stocks; book value $212m / $402m / $1,031m; home sector's share of the
  book 0.31 / 0.40 / 0.52.
- 591 specialists (27%): information technology 290, health care 106, financials 65, industrials 36, consumer
  discretionary 33, real estate 26, energy 20, four sectors under 10 each.
- **Information technology is home to 1,333 of the 2,183 pickers (61%).** The live sectors come from SIC codes,
  which put most of the largest companies into one sector; the study uses GICS sectors. To compare with the
  study's report (its group sizes and home sectors) before the first live month.

## 5. Purchases and signals at the scan
- New 1% purchases a quarter-end: 2,788 to 3,919; exits 2,323 to 3,541 (nine quarter-ends, 55,935 events).
- Running at the scan: 14,563 new purchases, 2,691 of them by a specialist in its home sector (health care 854,
  information technology 1,124, financials 346, real estate 135), 12,739 exits.
- Panel (3,222 companies): a purchase by any picker runs for 1,741 (54%), by a specialist in its home sector for
  674 (21%).
- Hard-technology desk (169 companies in the panel): any picker 143 (85%), specialist in its home sector 96 (57%).
  Pickers behind a company's specialist purchases: none 73, one 30, two to four 26, five to nine 18, ten to
  nineteen 13, twenty or more 9. Buyers minus sellers (any picker): more sellers 37, equal 29, more buyers 103.
- **On this desk the purchase event is common, not rare.** The registration's combiner values it as yes or no and
  describes what that does with a rare event (section 6). With 96 of 169 companies at "yes" the family only splits
  the desk in two. Proposal `PROPOSAL_V1.3_PURCHASE_COUNT_2026-12-24.md` (count of pickers, ranked) went to an
  independent referee before the study's report exists. The referee approved it with six corrections and ruled
  that it counts as a change made after a result (`REFEREE_V1.3.md`; registration v1.3, section 16; running count
  1).

## 5a. Identifiers that fail the form test (rehearsal 51567615612)
6,261 identifiers have a wrong check digit and 114 start with I, O or Z; none has another length. A simple repair
would match 420 of them to a stock. They carry almost no value: 0.9% of a book's value at the 99th percentile of
63,463 books; 241 books hold more than 5% in them. Not material, so no repair rule (spec 13.10).

## 6. Time and store
A run on an empty cache takes 29 minutes (data sets about 15, look-ups and company profiles the rest); a run on
the cache under 1 minute. The cache holds 271 MB in 41 files and is deleted by GitHub after seven days without use
(OPEN-L: a durable store before the first live month).

## 7. Not seen yet on real data
The EDGAR reader; a second scan (how much the signals move from one scan to the next, and whether a retry of an
unknown identifier changes a running signal); the durable store; P2.

## 8. Still to do before the first live month
The durable store (OPEN-L); the EDGAR reader on real data; the sector comparison with the study's report; the
value form of the purchase signal (v1.3 proposal); the 7 name mismatches read on the runner; OPEN-W and OPEN-R.

## In plain terms
The feed now reads eight years of the SEC's 13F files end to end and writes its signals. Getting there took three
fixes that only real data could show: a broken header, identifiers with typing errors that no look-up can answer,
and foreign-registered companies that have to be asked for under another identifier type. About 2,200 managers
count as stock pickers; they make about 3,400 new sizeable purchases a quarter. In hard technology nearly every
company has been bought by at least one of them in the last year, so "was it bought, yes or no" says little: what
can separate companies is how many pickers bought. That change of form has been put to a referee before the
study's result is known.
