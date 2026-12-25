# Proposal to the referee: four open points of the purchase feed (S1-S4 of the check of feed-1.3.1)

Lead's proposal, 2026-12-25. Nothing here is registered or built. The referee's text is what is pasted.

## 0. Facts
- feed-1.3.0 is on main and was rehearsed on real data (scan 2026-11-30). feed-1.3.1 (branch agents/feed-1.3.1, head
  4f311a9; your read-only copy /tmp/feed131_build/repo) builds spec 13.11 (a)-(d) and 13.12. Both were logged in
  newsys/CHANGES.md before the forward study's report was read; the running count of changes after a result is 1.
- The forward study's report was read on 2026-12-25 (case A: purchases weigh 40, all on P1n). By the registration
  (sections 12, 16.9, 18.8) a change that touches purchases is from then on a counted change: a referee's note first,
  and the user's yes where it changes a reading.
- No live scan exists and no return of the live signal has been computed. What has been seen of the live feed: the
  counts of one rehearsal (newsys/REHEARSAL_STATUS_2026-11-30.md; its panel and desk counts are of 2026-10-30, see the
  erratum row in CHANGES.md), among them "7 of 4,150 matched stocks fail the name guard".
- The EDGAR reader has never run on real data. Its first real use is the scan of 2026-12-31, read from about 2027-01-04.
- Independent check newsys/CHECK_FEED_1.3.1_2026-12-25.md (section 3 = S1-S7, sections 7-9 = evidence): 3 of 3 planted
  defects found, the build approved to merge and rehearse with corrections. S5-S7 are corrected (4f311a9). The
  checker's evidence scripts are in /tmp/feed131_check/scratch (g_edgar_e2e.py, t_transition.py).

## 1. S1: the limit of 13.11 (a) does not count "index not readable" and "no cover page"
As built (and as 13.11 (a) is written) only "unreachable" reasons and read errors count. A lasting fault that answers
with status 200 gives "complete" with 31 filings unread and 4 companies with a signal in place of 34, and those
records are never tried again.
PROPOSED: (i) every stored record of a filing listed in the scan's EDGAR days whose table could not be used counts
toward the limit, whatever its reason word; only the record "folder read, no table" does not. (ii) Records with the
reasons "index not readable" and "no cover page" are tried again once a run, like unreachable ones (13.5 (d)).

## 2. S2: over the limit through "read error", a scan never becomes complete again by itself
PROPOSED: a stored "read error" record is tried again once a run, like an unreachable one.

## 3. S3: the first run of 1.3.1 asks OpenFIGI again for every old match
Under 13.1 (a) a match is final. As built, an old match can be lost for 30 days (refusal on that day), switched off
(the service no longer knows it) or moved to another company for good (case e of the check).
PROPOSED: way (i) of the check: an old match is put through the name guard from its own cache line, without a
request (ticker and OpenFIGI's name from the line, the company's name from the day's ticker file, the names as filed
from the filings); only a match that fails the guard, or whose line cannot be checked, is asked again. A match that
passes stays final. Way (ii) (keep the build, read the first real run against three numbers) is the alternative.

## 4. S4: two readings of 13.12 that are in the build and not in the text
(a) When the company's name, or every other name, has no word left after cleaning, the build does not refuse.
(b) Any name as filed, in any kept filing read, may share the word; the count of 7 used the first name only.
(c) The status now prints the guard's refusals in all and among stock security types (done in 4f311a9).
PROPOSED: keep both readings of the build and write one sentence each into 13.12; say that the count of 7 was made
on the first name only, so the first real run need not refuse exactly those 7.

## 5. Questions for the ruling
Q1. For each point, the rule's exact text, ready to paste as new paragraphs of PURCHASE_FEED_SPEC_v1.md (13.13 on).
Q2. Does each count as a change after a result (the count is 1), one count for the set, or is it the completion of
    rules logged before the report was read? Give the row for CHANGES.md.
Q3. Does any of them need the user's yes (does any change a reading)?
Q4. What the builder must change, and which tests and planted-fault copies must exist before the feed runs alone.
Q5. Anything to leave as it is, with the limit stated.
