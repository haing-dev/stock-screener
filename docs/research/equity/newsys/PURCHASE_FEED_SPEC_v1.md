# Live purchase feed: specification v1 (2026-12-24)

Step 3 of NEW_SYSTEM_PLAN_v0.1 (user's go 2026-12-24). Written while the forward purchase study's data pull was
running and before its report existed; no result of that study is used here. The rules are those of
SYSTEM_REGISTRATION_v1.md (v1.2), sections 4 and 4a. This file adds only what code needs: sources, order of
work, constants, outputs and tests. Where the code has to settle which purchases count, the choice is in section 4
and logged in CHANGES.md before the study's report is read.

## 1. What the feed does
At a month-end scan date t it computes, for every company, the purchase signals of registration section 4 from
the SEC's own 13F filings as public on t, and nothing else:

| Signal | Value 1 while it runs | Runs |
|---|---|---|
| P0 | a NEW1 purchase by any picker | scans q+2 .. q+13 months |
| P1 | a NEW1 purchase by a specialist picker whose home sector is the company's sector | scans q+2 .. q+13 |
| X0, X1 | the opposites: an exit by any picker; an exit by a specialist in its home sector | scans q+2 .. q+13 |
| P0_24, P1_24 | P0 and P1 with 24 months | scans q+2 .. q+25 |
| P2 | not built in this version: "cannot be computed" (registration 4a, 5) | - |

q is the quarter-end of the filing's period. A company with several running events of one signal has the value 1.
Beside each value the feed keeps the count of running events and of distinct pickers behind it (recorded only).

## 2. Sources and the as-of rule
- Filings: original 13F-HR filings (holdings or combination reports; notices and amendments are not used). One
  filing per manager (filer CIK) and period: the first by filing date. The period must be a calendar quarter-end.
- A run for scan date t uses only filings with a filing date on or before t. A rebuild for a past t must give the
  same signals whatever was filed later (tested).
- Where the filings come from: (a) the SEC's Form 13F data sets for every window they cover; (b) for filing days
  after the newest data set's window, EDGAR itself: the form index of those days and the information table of each
  13F-HR of a manager that could be a picker (at least 8 earlier passing quarter-ends in (a)). A filing found in
  both is read from (a). A public filing must not wait for the next data set: the registered timing starts a
  signal at the first scan after the filing deadline.
- History read: the 24 quarter-ends before the scan's newest quarter-end (HISTORY_Q = 24). Older quarters are not
  read; the "8 earlier passing quarter-ends" and the home sector are counted inside what is read.
- Companies: the SEC's ticker file and each company's SEC profile (SIC code, forms filed); CUSIP to ticker and
  security type from OpenFIGI. All are kept in an append-only cache with the day each entry was made. A CUSIP once
  matched to a company keeps that company.
- Desk companies and their sectors: the live panel (the Triage work cache), as the screens read it.
- Nothing comes from WRDS: no list, no record, no figure.

## 3. Rules (registration 4a, with the constants)
- Row of a book: SSHPRNAMTTYPE "SH" and an empty PUTCALL. Value in dollars: a filing made before 2023-01-03 reports
  thousands and is multiplied by 1,000. A book that would differ from the same manager's neighbouring quarters by a
  factor of 300 or more in the same direction is flagged and left out (UNIT_FLAG = 300), not guessed.
- Stock of the book: a row whose CUSIP matches a company that (i) has a SIC code with a sector in
  screens/ver.py `broad_sector`, and (ii) has filed a 10-K (any 10-K form type) with the SEC. Rows of one company
  are added up.
- Picker at q: 5 to 150 stocks (NMIN 5, NMAX 150) worth $100 million or more together (VMIN 1e8), both bounds
  inclusive; the manager also filed for the quarter-end before q (any original 13F-HR, whatever it held); at
  least 8 earlier quarter-ends pass the count and value test (NEARLIER 8; they need not be consecutive; q itself
  and later quarters never count).
- NEW1 at q: a stock with a weight of 1% or more of the book (W1 0.01, inclusive) that the manager did not hold at
  the quarter-end before. Exit at q: a stock with 1% or more of the book at the quarter-end before that the
  manager does not hold at q; the manager must be a picker at q; the earlier book need not pass the picker test.
- Sector: `broad_sector(sic)` of screens/ver.py, unchanged (eleven sectors).
- Home sector of a picker at q: the sector with the largest mean share of the book over the 8 most recent earlier
  quarter-ends that pass the test (q itself never). Specialist: that mean share is 50% or more (SPEC 0.50,
  inclusive). Ties go to the sector first in alphabetical order.
- Timing: a signal from a filing for q is 1 at the month-end scans from q + 2 months to q + 13 months (to
  q + 25 for the 24-month forms). A filing dated after the scan of q + 2 months starts at the first scan on or
  after its filing date and ends at the same scan as the others. No signal starts before the scan of q + 2 months.

## 4. Choices the code has to settle (logged in CHANGES.md on 2026-12-24, before the study's report is read)
1. Which securities are stocks: OpenFIGI security type "Common Stock" or "REIT" only. Funds, exchange-traded
   products, trusts that hold commodities or coins, depositary receipts, units, warrants, rights, preferred and
   notes are left out. Reason: the study's set is common shares; a trust can file a 10-K.
2. "Held at the quarter-end before": the earlier filing has any share row that (a) matches the same company, or
   (b) has the same first six characters of the CUSIP as a row of that company at q, or (c) carries the same
   issuer name after the pipeline's own name cleaning. Reason: a changed or retired CUSIP must not read as a new
   purchase. The same three tests decide "does not hold at q" for an exit.
3. A CUSIP that OpenFIGI does not know is not a stock (the row counts for "held", by 2 (b) and (c), but not for the
   book). Stated limit: companies that have left the market drop out of older books, so counts, values and sector
   shares of older quarters are slightly low.
4. Loose first cut: a filing with more than 400 distinct CUSIPs among its share rows is not kept (it cannot hold
   150 or fewer stocks in practice). The feed prints how many kept filings have 151 to 400 distinct CUSIPs and
   pass the exact test, so the margin can be seen.
5. HISTORY_Q = 24 and UNIT_FLAG = 300 as above.
6. P2 is not built in this version. The feed writes "cannot be computed" for it at every scan; by registration
   section 5 its weight passes on.

## 5. Output
- Kept in the workflow's own cache (not committed; the repository is public): the compact store of books per data
  set, the picker table (manager, q, stocks, value, home sector, share, specialist), the events (manager, q,
  company, weight, kind), the signals per scan and company with the event and picker counts.
- Committed by the rehearsal workflow to branch `desk-feed-dry`, one force-pushed commit, COUNTS ONLY: data sets
  read and their windows; filings read from each source; filings and managers per quarter; passes of the picker
  test per quarter; specialists and their share; pickers by home sector (a sector with fewer than 10 pickers
  prints "under 10"); NEW1 purchases and exits per quarter; share of book value matched to a company per quarter;
  the grey-zone count of 4.4; unit flags; for the scan: companies with a running P0, P1, X0, X1 in the whole
  panel and on the hard-technology desk (counts; no company, no manager); P2 "cannot be computed".
- No name of a company or manager and no CUSIP is printed to a log or committed. Error text is cleaned of digits
  runs of six or more and of names.

## 6. Code
- Package `desks/` (new): `desks/feed.py` (the rules of section 3, pure functions on plain tables, no network),
  `desks/sec13f.py` (reading the data sets and EDGAR into the compact store), `desks/ids.py` (CUSIP to company:
  OpenFIGI, ticker file, profiles, the append-only cache), `desks/run.py` (`python -m desks.run feed --scan
  YYYY-MM-DD` and `status`). VERSION "feed-1.0.0". Existing helpers may be imported unchanged (qs/sec.py client
  and rate limit, qs/holders.py table reader and OpenFIGI call, triage/owners.py list of data sets and unit date,
  screens/ver.py `broad_sector`, the panel loader the screens use). No file under screens/, triage/ or qs/ is
  changed (the screens' code is pinned by hash).
- `desks/feed.py` is the registered part: its sha256 goes into the feed's manifest and into the registry entry of
  each P signal at plan step 5.
- Workflow `.github/workflows/desk_feed_dry.yml`, by hand only: restores the Triage work cache read-only and its
  own cache (`desk-feed-v1-`), runs the feed for the last month-end, writes the status of section 5. Resumable: a
  run that meets its time budget saves what it has and the next run goes on. Secrets used: SEC_USER_AGENT,
  OPENFIGI_API_KEY if set. They are never printed.

## 7. Tests (tests/desk_feed_smoke.py, in tests/run_tests.py; invented data only)
- Every constant and boundary of section 3 by a hand case: 5 and 150 stocks, $100 million, the filing before q,
  8 earlier passes not consecutive, q never among the earlier ones, 1% inclusive, 50% inclusive, the unit date on
  both sides and the factor-300 flag, first filing by date, an amendment and a notice ignored, options and
  principal amounts ignored, share classes added up, a fund and a depositary receipt left out, a company without
  a 10-K or without a sector left out.
- "Held before" by each of the three tests of 4.2; an exit; a picker's exit where the earlier book fails the test.
- Timing by scans: on at q + 2, off after q + 13 (and q + 25); a late filing starts late and ends on time; nothing
  before q + 2 even when filed early.
- As-of: signals for a scan are unchanged when later filings are added; a filing dated after the scan is not used.
- The two sources agree: a filing read from EDGAR's form gives the same book as from the data set.
- Output rule: the status text holds no company name, manager name or CUSIP of the invented data; a sector with
  fewer than 10 pickers prints "under 10".
- A mutation list as in tests/eq_wf_smoke.py: copies of `desks/feed.py` with one planted fault each (at least: a
  look-ahead in the home sector, q counted among the earlier quarters, the held-before test read at q, timing one
  scan early, timing one scan long, 1% and 50% exclusive, the unit date ignored, an amendment used, exits without
  the picker condition, P1 without the home-sector condition) must each fail the smoke test.

## 8. Order of work
1. This spec and the CHANGES.md row are committed.
2. Builder (Opus) builds from this file and the registration. Independent check by another model on a copy with
   three planted defects (counts only if 2 of 3 are found), corrections, re-read.
3. Rehearsal on the runner (counts only). The feed's tables stay in the cache until the ledger of plan step 5
   exists (OPEN-L).

## 9. Known limits (before building)
- Section 4.3: older books lose companies that have left the market.
- The live sectors are SIC-based, the study's are GICS; the live set has no size rank (registration 4a).
- OpenFIGI gives today's ticker for a CUSIP; a ticker reused by another company could match wrongly. The cache
  keeps the first match and its day; the status counts CUSIPs whose issuer name and matched company name share
  no word.
- A 13F holds US-listed long positions only, 45 days late, and can leave out positions under a confidential
  treatment request.
Changes after a result: 0.

## 10. Amendment 1 (2026-12-24, after the independent check of feed-1.0.0, before any run on real data and before the forward study's report exists)
The check (CHECK_FEED_2026-12-24.md) and the builder's own questions showed five places where the rules above were
open or gave an unstable signal. They are fixed here; where this section and sections 2 to 4 differ, this section
holds.
1. History fixed by q, not by the scan (finding M5). The 8 earlier passes and the home sector of a picker at q are
   counted over the 24 quarter-ends before q (HISTORY_Q = 24, now relative to q). The feed reads the 32 quarter-ends
   before the scan's newest quarter-end Q, and Q itself (READ_Q = 32); events are computed for q from Q - 8 to Q
   (the 24-month forms need no older q). So a manager is or is not a picker at q whatever the scan date, and a
   running signal cannot switch off early.
2. The unit flag (finding S6, builder's point 1). Reference = the median dollar size (all share rows) of the 5
   nearest earlier books of the manager inside the 24 quarter-ends before q; at least 3 are needed. With fewer than
   3 earlier books, the 5 nearest books of the manager on either side (at least 3, else no flag). A book 300 times
   or more above or below its reference is flagged and left out as a book: no pass, no events at that q, not the
   earlier book of an exit. It still counts as a filing for "filed the quarter-end before" and its rows still count
   for "held".
3. What is final in the company cache (finding M4). Final: a CUSIP matched to a company; a company's profile once
   it shows a 10-K and a SIC code (the sector of that day stays). Not final: "OpenFIGI does not know the CUSIP", "the
   ticker has no SEC company", "no 10-K yet", "no SIC code". Such an entry is read again once it is 30 days old
   (RETRY_DAYS = 30) and the newer entry is appended. A rebuild of a past scan can therefore gain a company; it can
   never change or lose one. A CUSIP that is not 9 letters or digits is cached as unknown for good and never sent.
4. "Has filed a 10-K" (builder's point 6): the profile's recent filings and every older page are read until a form
   whose name starts with 10-K is found.
5. Which managers are read from EDGAR (finding N2): every manager with at least 6 passing quarter-ends in the data
   sets (NEARLIER - 2), because up to two of the 8 earlier passes can themselves lie in the days after the newest
   data set. If those days span more than 200 days the run stops as incomplete.
6. Added to section 4 (choices that settle which purchases count; all were in the builder's note, none is new
   after a result): a picker whose filing for q - 1 is beyond the loose cut has no NEW1 and no exit at q (counted
   in the status as "not tested"); two originals of one manager and period filed on the same day: the smaller
   accession number; weights and shares are rounded to 12 decimals before the 1% and 50% tests; OpenFIGI: the first
   Equity result with a ticker, exchange code US, field `securityType`; two tickers of the SEC file that are equal
   after cleaning: the first; combination reports count as originals.
7. EDGAR filings (findings S1, S2): the information table is the XML file that holds infoTable elements. A filing
   is stored as "not readable" only when its folder index was read and holds no such file, or the table has no row
   while the cover page reports rows; every other failure is tried again at the next run. The status prints the
   number of filings left out as not readable.
8. Output (findings S3, S8, M3): an error prints its class and the step it happened in, nothing of its text. The
   scan date must be a month-end not after today. The workflow publishes no file name of the cache, keeps the
   feed's error stream out of the published log, and gives each secret only to the step that needs it. The status
   also prints how many CUSIPs fall under each OpenFIGI security type (the type names only).
9. Stated limits added to section 9: company matching (OpenFIGI, ticker file, profiles) is today's for every past
   scan; a retired CUSIP whose ticker now belongs to another company is matched to that company (counted, not
   corrected); the workflow cache is not a durable store (the live feed needs the ledger of plan step 5, OPEN-L).
Changes after a result: 0.

## 11. Amendment 2 (2026-12-24, after the checker's re-read of feed-1.1.0, before any run on real data and before the forward study's report exists)
The re-read found section 10 built as written and four sentences missing from it. They describe what is built;
the fifth and sixth points are work still to do before the first live month.
1. Unit flag (10.2): a "book" for the reference is every selected original with share rows worth more than 0,
   also one beyond the loose cut and one that is itself flagged. "Either side" reaches over everything read. Of an
   earlier and a later book at the same distance the earlier one is taken. Stated limit: the oldest quarter-ends
   read have fewer earlier books than a scan that reads further back, so a pass near the start of the window can
   in rare cases differ between scans.
2. Company cache (10.3): a CUSIP of 9 letters or digits that OpenFIGI refuses at three runs (REFUSALS = 3) is
   unknown for good, so it is not a stock. This belongs to the choices of section 4.
3. Company cache (10.3): "can gain a company, never lose one" holds for companies, not for signals. A gained
   company enters the older books too and can move a book across 150 stocks, a weight across 1% or a home share
   across 50%. So after a retry a running signal can change at a later scan. Rare. The ledger of plan step 5 keeps
   what each scan saw.
4. Candidates (10.5): the passes are counted over everything read (the wider reading).
5. To build before the first live month (feed-1.2.0): an EDGAR read that fails in the same way at three runs is
   stored as not readable (today it keeps every scan incomplete until a data set covers the filing); the "not
   readable" count by scan; tests for the three copies the smoke test still passes (the report type of an EDGAR
   filing dropped; pickers listed for q older than Q - 8; the "not readable" count always 0).
6. To do before the first live month: a durable store (OPEN-L), because the workflow cache is deleted after seven
   days without use; and a read of the first rehearsal on real data (file layouts, security types, name
   mismatches, unit flags, run time).
Changes after a result: 0.

## 12. Amendment 3 (2026-12-24, after the first rehearsals on real data; no signal had been written and the forward study's report did not exist)
The rehearsals (runs 51548079649 and 51551555541: 34 data sets, 294,288 filings, 43,159 identifiers of kept filings)
stopped as incomplete with 6,263 identifiers never looked up. The look-up sends identifiers in sorted order and stops
at the first request OpenFIGI refuses as a whole; everything after that point was left. The identifiers left are
those that start with a letter: numbers of the international series (CINS), which 13F filings use for issuers
domiciled outside the United States, and which OpenFIGI takes under their own type.
1. An identifier of 9 letters or digits that starts with a letter is looked up as a CINS number (OpenFIGI type
   ID_CINS); one that starts with a digit as a CUSIP (ID_CUSIP). Everything after the look-up is the same: security
   type Common Stock or REIT, a company in the SEC's ticker file, a 10-K filed, a SIC code with a sector. So a
   company domiciled abroad that files 10-K reports is a stock, as registration 4a says. Stated difference: the
   study's set holds US-incorporated companies only. This belongs to the choices of section 4.
2. A request OpenFIGI refuses as a whole is split in two and sent again, down to single identifiers; a single
   identifier refused counts one refusal (three = unknown for good, 11.2). One bad identifier can no longer stop the
   others. A refusal that is not about the request itself (rate limit, server error, key) ends the look-ups of that
   run as before.
3. The status prints, as counts only: identifiers that start with a digit and with a letter, and for each how many
   are matched to a stock, known but not a stock, unknown, and refused.
4. feed-1.2.0 also builds the items of 11.5.
5. Lead's ruling on 11.5 as built (2026-12-24, before feed-1.2.0 ran on real data). An EDGAR read "fails in the
   same way" when its reason word is the same: the folder index, the cover page or the table, each unreachable or
   not readable, or no cover page. Another reason starts the count again. Outage rule: in a run where at least four
   reads were tried and more than half of them found a file unreachable, the unreachable failures of that run are
   not counted, so an outage of the SEC's site cannot store the filings of a scan's EDGAR days as not readable.
6. One count a day, for a refused identifier (11.2, 12.2) and for a failing EDGAR read (11.5): runs repeated on one
   day count once, so "three runs" reads "three different days". Stated effect: a scan with such an identifier or
   filing is complete on the third day at the earliest. A filing stored as not readable stays out until a data set
   holds it, and the status counts it by scan.
7. Correction of this section's first paragraph, and the check digit (2026-12-24, from the counts of rehearsals
   51555080524 and 51555815828 on feed-1.2.0 with diagnostics; counts only, no signal written). The first paragraph
   read the stop wrongly. No request was refused as a whole. The 6,263 identifiers left had been refused one by
   one in both runs and would have become unknown for good at the third run. They are exactly the identifiers
   whose ninth character is not the check digit of the first eight: 5,600 of 36,526 that start with a digit and
   663 of 6,633 that start with a letter; OpenFIGI refused every one of them, knew none of them, and refused no
   identifier with a right check digit (0 of 36,896). Separately, the 5,970 letter-first identifiers with a right
   check digit had been asked as CUSIPs and answered "unknown": not one of the 6,633 was matched to a stock. So
   item 1 stands on that count and item 2 stands as a safeguard.
   Rule: an identifier of 9 letters or digits whose ninth character is not the check digit of its first eight
   (the CUSIP rule; CINS numbers follow the same rule) is not a security identifier. It is unknown for good at
   once and is never sent to OpenFIGI. The three-refusals rule (11.2, 12.6) stays for identifiers with a right
   check digit. The status counts identifiers with a wrong check digit by first character.
8. Guard: when more than 25 identifiers with a right check digit are refused in one run, the look-ups stop with
   the word "refused", none of that run's refusals is counted, and the status prints the number. So a change at
   OpenFIGI cannot turn a month's identifiers into "unknown for good" within three days. (First build: 0 refused.)
9. The company cache starts again with feed-1.2.0 (the workflow's cache key changes), because under feed-1.1.0
   the letter-first identifiers were asked under the wrong type. Each look-up entry records the type it was asked
   under; an entry of a letter-first identifier that was not asked as a CINS number does not count as an answer.
10. First letter (2026-12-24, from the counts of rehearsals 51557387069 and 51562603640; no signal written). With
   identifiers asked under the right type, 380 letter-first identifiers were matched to a stock (none before). The
   guard of item 8 then stopped the look-ups: 26 identifiers with a right check digit were refused, OpenFIGI's
   words for all 26 were "Invalid idValue format", and all 26 start with I or O (4 of 4 that start with I, the
   first 22 of 82 that start with O). The CINS standard does not use I, O or Z as a first character.
   Rule: an identifier of 9 letters or digits that starts with I, O or Z is not a security identifier. It is
   unknown for good at once and is never sent to OpenFIGI. The status counts them.
Changes after a result: 0.

## 13. Amendment 4 (2026-12-24, after the checker's third pass; no signal is live and the forward study's report does not exist)
The third pass (CHECK_FEED_2026-12-24.md, part 3) approved feed-1.2.0 for merging and rehearsal and found two
ways in which a fault of the look-up service could make identifiers of real companies "unknown for good", which
the append-only cache cannot take back (M1, M2), and four weak points of the EDGAR reader (S1-S4). This section
replaces 11.2, the identifier half of 12.6, 12.8 and 12.5-12.6 for filings. "Run" means one execution of the
feed, with all its look-up passes. "Day" means the runner's date in UTC.
1. What is final in the look-up cache: (a) a match to a company; (b) an identifier that is no security identifier
   by its form: not 9 letters or digits, a wrong check digit (12.7), or a first letter I, O or Z (12.10). Nothing
   else is final. **A refusal by OpenFIGI is never final**: the rule "refused three times = unknown for good" is
   withdrawn.
2. Refusal: OpenFIGI answers an error for one identifier inside an answer, or refuses a request that holds only
   that identifier (12.2 stays: a refused request is split). The refusals of a run are recorded at the end of its
   look-ups, and only if all three hold: (a) the look-ups did not end on a stop (rate limit, key, server, network,
   other) or on the budget; (b) at most 25 identifiers were refused in the run, all passes together; (c) after the
   last refusal two control identifiers, one CUSIP and one CINS number of large companies fixed in the code, were
   sent in one request and both were answered with a security. Otherwise the look-ups end with the word
   "refused", none of the run's refusals is recorded, the identifiers stay to be looked up and the run is
   incomplete. The two control identifiers are public reference values and say nothing about any filing.
3. A recorded refusal makes the identifier unknown at this scan. It is asked again after 30 days like any unknown
   identifier, and a later answer replaces it. The status prints how many identifiers have a recorded refusal.
4. What OpenFIGI said is mapped to a short fixed list of phrases ("Invalid idValue format", "request refused",
   "not an object"); anything else is "other". Only the mapped phrase is stored and printed.
5. EDGAR reads. (a) A failed read counts once a day, whatever its reason; on the third day with a failure (the
   days need not follow each other) the filing is stored as not readable, with the latest reason. (b) The outage
   rule is judged only on filings tried for the first time in the run: when at least four were tried for the
   first time and more than half of those were unreachable, the run's unreachable failures are not counted. A run
   that tries no filing for the first time has no outage rule. (c) Any error while one filing is read is the
   reason "read error"; it never ends the run. (d) A filing stored as not readable for an unreachable reason is
   tried again once at each later run until a data set holds it; when it reads, it replaces the record.
6. Status. Identifiers that are not 9 letters or digits are counted apart from wrong check digits. Identifiers
   that start with I, O or Z are counted as such when their check digit is right (with a wrong one they are
   counted under the check digit). The "not readable" line is printed only when the EDGAR step ran. The line on a
   run's refusals says what happened: recorded, or stopped and not recorded.
7. Two sentences made exact. 12.9: a final entry counts as an answer whatever type it was asked under. 12.10: the
   first-letter rule rests on the CINS standard for Z; no Z-first refusal has been seen.
8. Still to do before the first live month, beside 11.6: a private count of what the identifiers with a wrong
   check digit are and what share of book value they carry (if material, a repair rule is written here first);
   the 7 name mismatches read on the runner; `_fails` pruned; the budget input checked; invented identifiers in
   place of the five real check-digit examples of the smoke test.
9. Printed output, logged here (no rule): after a complete run the status also prints a "Reading aid"
   (`desks/diag.py`, outside the rules; a failure in it never stops the feed): per quarter-end the kept books, unit
   flags, the matched share without flagged books, the middle book's matched share and the largest book's share of
   all value; quartiles of the pickers' books; pickers and specialists by home sector; running events by the
   stock's sector; for the panel and the desk the companies in bands of distinct pickers behind each signal, and
   buyers minus sellers; counts of identifiers that fail the form test and of those a simple repair would match;
   a count of name mismatches. Aggregates only. `feed.py` does not change for it: it already keeps the number of
   distinct pickers behind every signal.
10. The private count of 13.8 was made at rehearsal 51567615612: of 43,157 identifiers 6,261 have a wrong check
   digit (none has another length); a simple repair would match 420 of them to a stock (371 by the right ninth
   character, 49 by a zero put in front). In the newest nine quarter-ends they carry 0.0% of the middle book's
   value and of the 90th percentile's, 0.9% of the 99th's; 241 of 63,463 books hold more than 5% in them, 25 in
   the repairable ones. Not material: no repair rule is written.
11. After the checker's fourth pass (feed-1.3.0 approved to merge and rehearse, no MUST). To build as feed-1.3.1
   before the feed runs alone: (a) a limit for the EDGAR reader like 13.2 (b): when more than 25 filings of a
   scan's EDGAR days, and more than 2% of those listed, are not readable for an unreachable reason or a read error,
   the run is incomplete and says so (today a lasting fault of the SEC's filing folders alone would end in a
   "complete" scan without its EDGAR filings); (b) `_fails` is pruned only of filings that a data set now holds;
   (c) the tests the fourth pass lists (two in the control rule: both controls needed, an answer of another shape
   refused); (d) a "final" line is honoured only with a match or a form reason. Done by the lead after the pass:
   the reading aid's printer can no longer hide the status.
12. Name guard (2026-12-25, written before the forward study's report was read; it rests on the rehearsal's
   counts only). An identifier is matched to a company only when the company's name in the SEC's files shares a
   word with the issuer name as filed or with OpenFIGI's name of the security (words as the feed's name test
   makes them). Otherwise the identifier is unknown at this scan and is asked again after 30 days, like any
   unknown one; it is never final. Reason: a ticker can lead to another company than the one that was held. At
   the rehearsal 7 of 4,150 matched identifiers fail this test (269 others differ from the name as filed only
   because the company was renamed). The 7 are therefore not read one by one. Built in feed-1.3.1 with the items
   of 13.11, which are rules of this specification from the day they were written (2026-12-24).
13. EDGAR reads, after the check of feed-1.3.1 (2026-12-25, written after the forward study's report was read;
   referee's note REFEREE_FEED_S1_S4.md). (a) What counts as read. The answer to the index request is a folder
   index only when it is a JSON object whose `directory.item` is a list with at least one entry and every entry
   is an object with a name; any other answer that arrives is the failure "index not readable". A cover page
   that gives no period of report is the failure "cover page not readable". The record "folder read, no table"
   (no reason word) is made only from a folder index and such a cover page. (b) The limit of 13.11 (a) counts
   every stored record without a table of a filing filed in the scan's EDGAR days, with or without a reason
   word. This replaces "not readable for an unreachable reason or a read error" in 13.11 (a); the numbers 25
   and 2%, the filings listed and what an incomplete run does are unchanged. (c) This replaces 13.5 (d): every
   stored record without a table, with or without a reason word, of a filing listed in the scan's EDGAR days
   is tried again once at each later run, inside the run's budget, until it gives a table or a data set holds
   the filing. When the try gives a table, the filing replaces the record. When it fails or finds no table,
   the stored record stays as it is and nothing is counted for the try. (d) 13.5 (a)-(c) are unchanged; the
   outage rule covers unreachable failures only.
14. Matches made before the name guard. A cache line with a company and without the guard's mark is put through
   the guard of 13.12 without a request: ticker, security type and OpenFIGI's name from its own line; the
   company's name as the day's SEC ticker file gives it for the line's company number; the names as filed of
   the pass in which it is checked. If it passes, a guarded line with the same ticker, type, name and company
   is appended under the day and the match stays final (13.1 (a)). It is asked again, like an identifier never
   asked, only when it fails the guard or cannot be checked (the day's ticker file does not hold the line's
   company); the answer then stands as for a new identifier (13.2, 13.3, 13.12). Until its guarded line or its
   new answer exists an old match gives the rules no company and the run is incomplete; with the ticker file
   not reachable no old match is checked.
15. Name guard: two readings made exact, and the count. (a) "The issuer name as filed" means every different
   name under which a kept filing read in that pass reports the identifier; the guard passes when the company's
   name shares a word with any one of them or with OpenFIGI's name. (b) A name with no word left after the
   feed's cleaning cannot be compared and is left out; when the company's name has no word, or no other name
   has one, the test cannot be made and the guard does not refuse. (c) The count "7 of 4,150" in item 12 was
   made on the first name as filed only and counted nothing where that name had no word. The first real run
   need not refuse those 7: fewer where another name as filed agrees, more where the first name had no word
   and the others disagree. (d) Limits kept: "AND" (from "&") and trade words are words, so two companies that
   share one pass; the guard is decided once, at the look-up, with the names of that pass, and a pass is final.
16. Status and the first real run. The status prints, for the scan's EDGAR days: stored records without a
   table (the limit's count), of them with and without a reason word, records tried again in the run and how
   many of those gave a table; for the look-ups: old matches guarded without a request, old matches asked again
   (same company, another company, no company, refused), the guard's refusals in all and among stock security
   types. Before the feed runs alone a person reads the first real run against these lines: records without a
   reason word near 0, identifiers refused 0, guard refusals among stocks about 7.
17. Limits kept: a lasting fault of the filing folders, or a reader that finds no table in real filings, gives
   no complete scan (registration 24.21: then no scan) until the filings read or a data set holds them; up to
   25 filings, or 2% of those listed, can be missing from a complete scan while they do not read (item 13 c
   tries them at every run); with 25 or fewer listed the limit cannot bite; the limit's count can hold filings
   no longer listed. If real filings without a table turn out to be many, changing item 13 (b) needs a
   referee's note and is counted.
Changes after a result: items 1-12: 0. Items 13-17: one counted change (newsys/CHANGES.md, count 2).
