# Referee's note: four open points of the purchase feed (S1-S4 of the check of feed-1.3.1)

Independent referee, 2026-12-25. I did not write the feed, the spec, the check or the proposal. I built nothing.

**APPROVED WITH CORRECTIONS** (M1-M6). One counted change for the set: the running count goes 1 -> 2. The user's
yes is not needed; she is told.

Read: the proposal; CHECK_FEED_1.3.1 sections 3, 7, 8, 9; feed spec sections 12-13; registration 12, 16.9, 18.8, 19;
CHANGES.md; the copy at 4f311a9 (desks/sec13f.py 190-385, desks/ids.py 1-93 and 330-410, desks/run.py 196-262 and
358-376, qs/holders.py `_norm_name`). Ran three scripts of my own on invented filings (/tmp/referee_feed/scratch:
t_index.py, t_table.py; g2.py = the checker's g_edgar_e2e.py with one more mode). No network, no return of any
company, no repo edited.

No sentence of the proposal was found untrue. One premise of its section 1 does not hold (M2). Not verified by
me: that S5-S7 are corrected in 4f311a9 (I read the code of S1-S4 only).

## 1. Corrections to the proposal

**M1 (S1 ii + S2). Try again every stored record, not a list of reason words.** The proposal counts every reason
word but tries again only "unreachable", "index not readable", "no cover page" and "read error". "Cover page not
readable" and "table not readable" (sec13f.py 270, 281) would then be counted and never tried again: S2 under
another word. One rule without a list: every stored record without a table is tried again once a run.

**M2 (S1 i). The record the proposal exempts, "folder read, no table", is made from answers that are no folder and
no table.** Found by me; not in the check. (a) An index answer that is valid JSON but no folder listing
(`{"message": ...}`, `{}`, no items, an empty item list) is stored AT THE FIRST READ as "folder read, no table":
no reason word, not counted, never tried again (sec13f.py 255-261; t_index.py, 6 of 6 shapes). End to end (g2.py,
mode jsonobj, 30 managers): "complete" on day 1, 31 filings left out, faults 0, 4 companies with a signal in
place of 34, unchanged on 20 December after the source is healthy. (b) With a real folder index, a well-formed
page in place of the cover page and the table gives the same record at once (t_table.py). So the proposal as
written leaves S1's hole open, two days faster. Correction: the limit counts EVERY stored record without a table,
with or without a reason word; all are tried again (M1); and the no-table record needs a real folder index and a
real cover page (13.13 a). Reason for counting them: the EDGAR reader has never read a real filing; if on real
data more than 25 filings and more than 2% of those listed "have no table", the reader or the source is at fault
far more likely than the filings. Stated risk: the usual number of real 13F-HR filings without a table is not
known here (I hold it to be near zero; not verified, no network). The first real run shows it (13.16).

**M3 (S3). "The company's name from the day's ticker file" = the name that file gives for the line's company
number**, not for the line's ticker (the ticker may have moved to another company; the match is to the company).
Company not in the file = cannot be checked = asked again, as proposed.

**M4 (S3). Way (i) is no new rule.** It brings the build back to 13.1 (a), written 2026-12-24. Way (ii) is
refused: it leaves a registered sentence unmet and rests on three numbers of one day.

**M5 (S4). The two readings go into the rule with their limits** (AND and trade words are words; decided once,
a pass is final), and the text says in which direction the count of 7 can move.

**M6. Order.** The text below and the CHANGES row are on main BEFORE the builder's first commit and before the
EDGAR reader's first run on real data, so the row can truthfully say that no real EDGAR read had been seen.

## 2. Q1: text to paste into PURCHASE_FEED_SPEC_v1.md, section 13, after item 12 (it replaces the last line)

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

## 3. Q2: does it count? Yes, once for the set (1 -> 2)

Registration 12, last sentence: code that settles which purchases count is logged, "and after the study's report
has been read it is counted". Point by point: S3 alone is no change (M4). S4 (c) is output. S4 (a) is the reading
by which the count behind 13.12 was made, before the report. But item 13 replaces words of 13.5 (d) and 13.11 (a),
and S4 (b) differs from how the 7 were counted and was chosen in a build made after the report was read; each
settles which filings or identifiers are in a complete scan. These count. One count, not four: one amendment, one
note, one state of knowledge. For the reader of the count: no rule here looks at a manager, a company, a sector
or a return; each treats all filings and identifiers alike; each moves toward the rule already registered (4a:
filings after the newest data set are read from EDGAR; 13.1 (a)). The count records "written with the result
known", not "bent by it".

Row for CHANGES.md (the header becomes "running count of changes after a result: 2"):

| 2026-12-25 | 2 | PURCHASE_FEED_SPEC_v1, section 13 items 13-17, after the independent check of feed-1.3.1 (S1-S4) and AFTER the forward purchase study's report was read: counted, once for the set (registration 12, last sentence). (13) EDGAR reads: the limit of 13.11 (a) counts every stored record without a table, whatever its reason and also "folder read, no table"; every such record is tried again once a run (replaces 13.5 (d)); an answer that is no folder index is "index not readable", a cover page without a period is "cover page not readable". (14) A match made before the name guard is checked from its own cache line without a request and stays final when it passes (the build is brought back to 13.1 (a); alone not a change). (15) Two readings of 13.12 written down: any name as filed may share the word; a name without words cannot refuse; the count of 7 was made on the first name only. (16-17) status lines, what the first real run is read against, limits kept. SEEN BEFORE: the study's report (case A, with its lines by sector); the counts of the rehearsal of 2026-11-30 (among them 7 of 4,150); the checker's and the referee's runs on invented filings. NOT SEEN: any return of the live signal (none exists), any EDGAR read of a real filing (the reader had not run on real data), which identifiers the 7 are, any name. No signal's form, weight, reading rule or locked data changes; no scan is sealed | REFEREE_FEED_S1_S4.md, approved with corrections M1-M6; counted | not needed (no reading or locked data changes); told |

## 4. Q3: the user's yes

Not needed. No reading rule (registration 18; the study's section 8), no weight, no form of a purchase signal
(16.9) and no locked data change; no scan is sealed. She is told in the next reply: the count is now 2, and why.

## 5. Q4: the builder's task (fresh builder, branch from 4f311a9, a new version name; rules on main first)

1. sec13f.py: `edgar_filing`: the folder-index test and the cover-page test of 13.13 (a); `fault_record` = any
   stored record without a table; the retry (line 340) = any stored record without a table; a retry that fails
   or finds no table leaves the record.
2. ids.py / run.py: old matches guarded from their own line by company number (13.14); requests only for those
   that fail or cannot be checked; a guarded line appended.
3. run.py status: the lines of 13.16; the words "for an unreachable reason or a read error" go.
4. Tests that must exist (through `run.feed` wherever a scan's completeness is the point): modes html,
   nocover, raise, jsonobj (the six shapes of t_index.py), a page in place of cover page and table (t_table.py),
   cover page / table not readable: over the limit = incomplete; source healthy again = complete at the next
   run with every filing and the healthy world's signals. A real folder without a table: stored at once,
   counted, tried again, replaced when a table appears. A retry that fails leaves the record; one try a record
   a run; none after the budget. The bounds 25 / 26 and 2% with more than 1,300 listed and mixed kinds of
   record. Transition: 0 requests for old matches that pass, 0 at the second run; t_transition cases c, d, e, f
   leave X its company and its signals; an old match that fails the guard and one whose company left the ticker
   file are asked again; ticker file not reachable = incomplete.
5. Planted-fault copies that must each fail the test: the limit counts only unreachable and read error; only
   records with a reason word; the retry only for unreachable; the retry without one kind of record (each
   kind); a non-folder JSON stored as no table; a page for a cover page accepted; a failed retry replaces the
   record; two tries a run; none; old lines marked guarded without the test; the name taken by the line's
   ticker; a passing old match asked again; a failing old match still given to the rules; the names as filed
   not handed to the own-line guard. The pins of choices 1 and 2 (G5, G6, I53) stay.
6. Before the feed runs alone: the checker (another model) re-reads 1a03601..new head; a person reads the
   first real run against 13.16.

## 6. Q5: left as it is, with the limit stated

The numbers 25 and 2%; the outage rule; three days before a failed read is stored, while a real folder without
a table is stored at once; "AND" and trade words in the guard; the guard decided once per identifier; the 7
not read one by one; no way out when EDGAR stays at fault through a scan's time limit (that would be a new
ruling at that time, not a person's choice). All in items 15 (d) and 17.

## In plain terms

- The four fixes point the right way. Two needed widening: try every failed filing again, and never take an
  error page for "this filing has no table" (as built, that gives a "complete" list on day one with most of
  the new filings missing).
- Old company matches are kept without asking the look-up service again, as the rule already said.
- It is one change made after the study's result was known (count 2), though nothing in it could lean on it.
- She does not need to approve it; she needs to be told.
- Price of the safer rule: if the SEC's site, or our reader, misbehaves for weeks, there is no list rather
  than a short one that looks whole.

## Lead's note, 2026-12-25 (not the referee's words)

Section 5, item 4 of this note lists the transition case (f) (the company has left the SEC's ticker file) among the
cases that keep the match. Item 14 of the registered text (section 2 above) says such a match is asked again and the
answer stands as for a new identifier. The registered text holds and is what feed-1.3.2 builds; the independent
re-read (REREAD_FEED_1.3.2_2026-12-25.md, part D) confirms it. In that case the match is lost and its signals stop.
