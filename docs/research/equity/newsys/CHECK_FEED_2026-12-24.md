<!-- The checker's report, unchanged, in the order it was written (first check and re-read, 2026-12-24). The lead's
record of how the check was set up and what was done about each finding is the last section. -->

# Independent check: live purchase feed (feed-1.0.0), copy "code under check" (7e6ca3d)

Checker: a model other than the builder's (claude-fable-5-2), 2026-12-24. Checked against
PURCHASE_FEED_SPEC_v1.md (sections 1-7) and SYSTEM_REGISTRATION_v1.md (sections 4, 4a, 5). The builder's note
(PURCHASE_FEED_AS_BUILT.md) was read last. Nothing in the clone was changed; all work files are in
/tmp/feed_check/scratch. desks/feed.py under check: sha256 c1b672d530ba9a72...

## Verdict: APPROVED WITH CORRECTIONS

Not to be rehearsed as it stands. M1, M2 and M3 are one-line corrections and must be in before the first run on
the runner (M3 would publish filing numbers on a public branch). M4 and M5 need the lead's ruling and must be
settled before the first live month; they do not change the counts of a single rehearsal scan much. After M1 is
corrected, my own rebuild of the rules agrees with the code in 240 of 240 cases.

## MUST

**M1. NEW1 purchases are taken from managers that are not pickers (desks/feed.py line 282).**
`if q in rows:  # NEW1 needs a picker at q` - the test is always true here (line 275 has already required
`q in rows`). The comment says what the rule is; the code does not apply it. Spec section 1 (P0 = "a NEW1
purchase by any picker"), section 3 and registration 4a. Effect: P0 and P0_24 are 1 for purchases of any filer
with a kept filing for q and q-1 (also a filer with 3 stocks, or $5 million, or no history, or a unit-flagged
book at q); P1 is not touched (a non-picker has no home sector).
Evidence: my rebuild against the code, 240 cases: pickers agree 240 of 240, events 0 of 240, signals 0 of 240.
In 10 invented worlds at scan 2026-05-31 the code gives 4,318 NEW1 events, 3,118 of them by a manager that is
not a picker at q. The builder's smoke test passes with the line as it is AND with the repair (my copy F01).
Fix: `if q in pk:`. Add a hand case (a non-picker with a new 1% position gives no event) and a mutant.

**M2. EDGAR is read only for managers with MORE than 8 passing quarter-ends (desks/run.py line 172).**
`if n > F.NEARLIER` - spec 2 (b): "at least 8 earlier passing quarter-ends in (a)"; the builder's own note says
">= 8". Effect: a manager with exactly 8 passing quarter-ends in the data sets is not read from EDGAR, so in
its first quarter as a picker its filing is missing at the scan of q + 2; its purchases start only when the
next data set appears (up to three months late, not extended), and a later rebuild of the same scan from the
data sets gives signals the live run did not have (against the as-of rule of section 2).
Evidence: probe P2 - 8 passes in the data sets: candidate by the code: none; by the spec: the manager; with the
q filing read it is a picker at q. The smoke test does not pin the boundary (my copy R01 passes).
Fix: `n >= F.NEARLIER`. Add an end-to-end case with a manager of exactly 8 passes.

**M3. The workflow publishes accession numbers (.github/workflows/desk_feed_dry.yml line 92).**
`echo "newest EDGAR files:"; ls -t cache/desks/feed/edgar | head -n 15` goes into status.md, which is committed
to the public branch desk-feed-dry. The files are named `<accession number>.json.gz` (desks/sec13f.py line
282). An accession number identifies one filing and leads straight to the manager. Spec section 5: "No name of
a company or manager and no CUSIP is printed to a log or committed"; brief D: nothing that identifies a filing.
Fix: print the count of files only (`ls ... | wc -l`). Add a test that reads the YAML and fails on any `ls`,
`find -print`, `cat` or `head` of cache/desks outside `wc`.

**M4. A "no" in the company cache is kept for ever (desks/ids.py lines 50-54, 165, 178-181).** Needs a ruling.
The first entry for a key is final, also when it says "no company" or "no 10-K". Spec section 2 makes only a
MATCH final ("A CUSIP once matched to a company keeps that company").
- A newly listed company has no 10-K for up to about 15 months. Its profile is cached `k10: false` at the first
  13F that holds it and never read again: by spec 3 (ii) it is a stock from its first 10-K on, by the code never.
- A CUSIP whose ticker is not yet in the SEC ticker file that day is cached without a company for good.
Evidence: probe P6 (profile with forms S-1, 10-Q cached 2026-01-05; a year later with a 10-K the cache still
answers `k10: false`; the same for a ticker that enters the file a month later). Effect: purchases of recent
listings never give a signal, silently; books of their holders are short by them. The entry day `d` is written
but read nowhere in desks/.
Fix (ruling needed, because it touches "can a rebuild of a past scan change"): keep a match final; read a
negative entry again after a fixed number of days and append the newer entry; say in the spec that a rebuild
can gain a company this way but can never change or lose one.

**M5. A running signal can switch off months early when the history window moves (desks/feed.py lines 214-217,
231-232, 258-259).** Spec conflict, needs a ruling (the builder's point 6.2).
Spec section 1: a signal runs at the scans q + 2 .. q + 13. Section 2: the 8 earlier passes "are counted inside
what is read", and what is read moves with the scan. A manager whose 8 earlier passes reach back more than
about 20 quarter-ends before q (16 for the 24-month forms) stops being a picker at q at a later scan, and its
running purchase disappears.
Evidence: probe P3 - passes 2019-09 .. 2021-06, then small books, a passing book with a new position at
2025-09-30: P0 is on at the scan 2025-11-30 and off at 2025-12-31 and at every later scan, where the timing rule
says on until 2026-10-31.
Fix: count the earlier passes and the home sector in a window fixed by q (the 24 quarter-ends before q) and read
the 8 further quarters that needs, so that a picker at q is the same at every scan.

## SHOULD

S1. desks/sec13f.py lines 283, 288-291: any ValueError / KeyError / AttributeError while reading an EDGAR filing
   is stored as "unreadable" for good. Probe P7: an HTML page answered for index.json (status 200) -> the filing
   is written unreadable and never tried again; the run still ends "complete". Write "unreadable" only when
   the folder index was parsed and holds no XML table; otherwise leave it for the next run. An unreadable filing
   of a candidate manager should stand in the status as a count AND keep the scan incomplete, or at least be
   named as "filings left out" beside the signals.
S2. desks/sec13f.py lines 251-255: the first XML file of the folder other than primary_doc.xml is taken as the
   information table, unchecked. Probe P7: with another XML listed first the filing is stored as a kept book with
   0 rows, no error. That manager then has no pass at q and, if its next quarter arrives before the data set
   does, every position of 1% or more reads as a NEW1 purchase. Take the XML that holds infoTable elements;
   0 rows where primary_doc.xml gives tableEntryTotal above 0 = not readable.
S3. desks/run.py lines 50-57 (clean_error): words without a capital letter and digit runs under six pass.
   Probe P5: "could not convert string to float: 'apple hospitality reit'" is printed whole; "KeyError: '19617'"
   prints the 5-digit CIK (many managers and companies have CIKs under six digits; the spec's own "six or more"
   has this hole). Print the error's class and the step it happened in, nothing of its text.
S4. desks/run.py lines 305-309: the scan date is not checked to be a real month-end. A date such as 2026-11-15
   is taken as the November scan. Refuse anything that is not a month-end (and a date after today).
S5. desks/ids.py lines 157-162: a CUSIP that OpenFIGI answers with an error is never cached, so one malformed
   CUSIP keeps the feed INCOMPLETE at every run (probe P6: still to look up = 1 for ever); if OpenFIGI refuses the
   whole request for it, the same batch is sent first at every run and nothing behind it is looked up. Not
   checkable here (no network). Send only CUSIPs of 9 letters or digits; cache the others, and a job refused
   three times, as unknown.
S6. desks/feed.py line 208 (unit flag with one neighbour; the builder's point 6.1). Probe P4: one wrong-unit
   quarter followed by a correct newest quarter flags BOTH; the correct quarter's purchase appears only when
   the next quarter is filed, three months late, and is not extended. The flag of q also depends on q + 1, a
   later quarter. Compare q with the nearest earlier quarter that is not itself flagged.
S7. Workflow lines 59-65, 77-82: every run saves a new copy of the whole cache under a new key; old copies are
   never removed. The repository's cache space (10 GB) is shared with the Triage caches, and a cache not used
   for 7 days is deleted. With a monthly scan the feed's cache will usually be gone at the next run: cold start
   each month, and the "append-only" company cache starts again from that day's OpenFIGI, ticker file and
   profiles, so "once matched keeps that company" and a stable rebuild do not hold across runs. Fine for the
   rehearsal; the live feed needs a durable store (OPEN-L). Delete the previous feed cache after a good save.
S8. Workflow lines 29-34, 75, 96: SEC_USER_AGENT, OPENFIGI_API_KEY and the push URL with the token are in the
   environment of every step (pip install too); set each on the one step that needs it. The feed's stderr is
   merged into feed.log (`2>&1`) and the last 40 lines are committed: a traceback raised outside main()'s try
   (an import error) or a library warning would be published uncleaned. Keep stderr out of the published log.
S9. Tests. The smoke test (1,314 checks, passes) does not pin these rules; each of my planted-fault copies below
   passes sections 1-4: NEW1 only for a picker (M1); the period must be a quarter-end; combination reports are
   used; the filing for q-1 "whatever it held" when it is beyond the loose cut; the 8 MOST RECENT earlier
   passes (the 8 oldest pass); mean share of value (share of the number of stocks passes); the loose cut on
   DISTINCT CUSIPs; one quarter-end fewer read; an exit timed by q's filing; X0 running 12 and not 24 months;
   exactly 10 pickers in a sector; the picker count beside a signal. For the other three files there is no
   mutant list at all, and the end-to-end case is thin: EDGAR candidates at exactly 8 passes, a notice read from
   EDGAR, a filing present in both sources, the first day after the data sets' end, the stops for "profiles
   still to read", "EDGAR filings still to read" and "break between windows", any 10-x form counting as a
   10-K, the desk being a subset of the panel, a refused job cached as unknown. Add hand cases and a mutant
   list for sec13f.py, ids.py and run.py.

## NOTE

N1. Choices in the code that settle which purchases count and are not in spec section 4 (brief G); all are in
   the builder's note (5.1-5.9), none has a row in section 4 or CHANGES.md yet: a picker whose q-1 filing is
   beyond the loose cut has no NEW1 and no exit at q (feed.py 277-279); a flagged earlier book gives no exits
   (286), although weights do not depend on the unit; the flag is taken on all share rows and only against the
   adjacent quarter-ends present (208); same-day originals by accession number (135); weights and shares rounded
   to 12 decimals; 25 quarter-ends read (Q and the 24 before); the first Equity result of OpenFIGI with a ticker,
   exchange code US; the first of two tickers that are equal after cleaning; a 10-K looked for in the recent
   list and three older pages. They should be written into section 4 before the study's report is read.
N2. Spec 2 (b) itself: a manager with 7 passes in the data sets and its 8th earlier pass among the filings after
   the newest data set is not read from EDGAR. A rebuild from the data sets reads every manager, so the two can
   differ; the same holds for every filing of a non-candidate in that gap. Stated nowhere as a limit.
N3. Against registration 4a I found no departure in the rules of feed.py other than M1 and M5. "About a
   thousandfold" is 300 in the spec (logged). REIT is kept as a security type while 4a leaves "trusts" out
   (logged as 4.1).
N4. Company matching is today's for every past scan (builder 6.7); with 24 quarters read at once, a retired
   CUSIP whose ticker now belongs to another company is matched to that company and kept. The spec asks only
   for a count (name_mismatch); nothing is left out on it.
N5. ids.py Cache: a line cut by a stopped run has no line end; the next entry is appended to the same line and
   is lost at the next load (looked up again then; harmless but the day changes).
N6. Workflow: `git push ... || true` hides a failed push; the budget (240 min) bounds the reading steps only,
   not feed.compute or the steps after it; if the job is cut at 300 minutes the save step may not run.
N7. The Actions cache holds the manager and company tables. They are built from public filings, but a cache of
   the default branch can be restored by other workflows of the repository.
N8. Per-quarter counts of pickers and specialists are printed whatever their size (the spec masks sectors only).
N9. The reference to the data-set layout, the EDGAR folder layout, form.idx, OpenFIGI answers and the SEC
   profile is tested on fakes only (as the builder says). The first rehearsal is the first real test.
N10. tests/desk_feed_smoke.py checks 1,314, the note says 1,313.

## What was checked and found right
- A (rules): my own rebuild of spec 3 and 4 (scratch/ref.py: own generator, own date arithmetic; only the
  pipeline's name cleaning is shared, because the spec names it) against desks/feed.py on 60 invented worlds x 4
  scan dates = 240 cases (23,210 picker-quarters, 45,666 events, 9,234 company signals in the reference; wrong
  units, late filings, amendments, second originals, notices under the original's form, periods that are not
  quarter-ends, share classes with one and with two issuer codes, retired CUSIPs held by issuer code and by
  name, options, principal amounts, funds, books beyond the loose cut, exact 1% rows). Code under check:
  pickers 240 of 240, events 0 of 240, signals 0 of 240 (M1). With line 282 corrected: 240 of 240 on all three.
  Read line by line and found right: first original by (filing date, accession number); amendments and notices
  never used; share rows; unit by filing date at 2023-01-03; pass 5..150 and $100 million inclusive; filing for
  q-1 whatever it held; 8 earlier passes strictly before q; home sector from the 8 most recent earlier passes,
  mean share, ties alphabetical, 50% inclusive; the three held-before tests both ways; exits need a picker at q
  and not a passing earlier book; timing q+2 .. q+13 / q+25, late filing late start and same end.
- As-of: 36 cases, signals, events and pickers identical with and without the filings dated after the scan.
- B (sources): data-set reader and EDGAR reader build the same Filing fields; share rows only; loose cut before
  matching (count stops at 401); EDGAR days strictly after the newest data set's last day up to the scan; a
  filing in both is taken from the data set (run.py 185); form index takes "13F-HR" only.
- C (companies): types "Common Stock" and "REIT" only; any form starting 10-K; sector by broad_sector; a match
  is final (first entry wins, also after a reload).
- D (output): every print and log call in desks/ gives counts, dates of windows, the version or a hash; the
  status text holds no company, manager or CUSIP; sectors under 10 are masked. Exceptions: M3, S3, S8.
- F (workflow): by hand only; Triage cache restored read-only with the same path list as triage.yml; own cache
  restored and saved with `if: always()`; one force-pushed commit; secrets are not echoed.

## What I ran
- python3 tests/desk_feed_smoke.py in the clone: DESK FEED SMOKE OK, 38 of 38 of the builder's mutants caught.
- scratch/ref.py + compare.py (the rebuild and the comparison), scratch/probes.py (P1-P7), scratch/mutants.py.
- My planted-fault copies (each one change, run against the builder's smoke test, bytecode off):
  desks/feed.py 29 made, 13 NOT caught; sec13f.py 10 made, 6 not caught; run.py 8 made, 7 not caught; ids.py
  8 made, 7 not caught. In all 55 made, 33 not caught (list in scratch/mutants_out.txt; a copy counts as not
  caught when sections 1-4 of the test pass). One of the 13 is the repair of M1.

## What I could not check here
No network: the real data-set ZIPs, EDGAR folders and form index, OpenFIGI's answers (S5: what it does with a
malformed CUSIP), the SEC profile, run time, memory and cache size, and the workflow on a runner. The Triage
panel file on the runner. Whether a job cut at its time limit still saves the cache.

## In plain terms
The rules that decide who is a stock picker, where a picker is at home and when a signal runs are built as
written: after one line is repaired, my own separate rebuild and the code give the same answer in all 240 test
cases. Three things are wrong and easy to fix: purchases are taken from every manager and not only from
pickers, managers with exactly eight good quarters are not read from the newest filings, and the status page
would publish the numbers of the filings it read. Two more need a decision: a company that is new on the market
is locked out for good the first time it is looked up, and a running signal can vanish early for a manager with
a patchy history. The builder's test passes all of this, and it missed 33 of the 55 faults I planted, so it
needs more cases before it can be trusted to guard the rules. Nothing here has touched real SEC data yet; the
first rehearsal will be the first real test, and it should run only after the three easy fixes.

## Re-read of feed-1.1.0

Commit 8b808a6 (top of /tmp/feed_check/repo), 2026-12-24, same checker, same rules of engagement. Read: spec
section 10 (Amendment 1), `git diff 7e6ca3d 8b808a6` of the four modules and the workflow, the builder's note
last. Nothing in the clone was changed. The builder's smoke test: DESK FEED SMOKE OK, 5,223 checks, its own
mutants feed 69 of 69, sec13f 18 of 18, ids 16 of 16, run 15 of 15.

**APPROVED TO REHEARSE on feed-1.1.0.** No MUST is open. What is listed under "Before the first live month"
does not stand in the way of the rehearsal.

### 1. Spec section 10 against the code
| Item | Built as written? | Remarks |
|---|---|---|
| 10.1 history by q | yes | `window` reads Q-32 .. Q (33 quarter-ends), `earlier_passes` counts in the 24 quarter-ends before q, pickers and events only for q from Q-8. For q = Q-8 the oldest earlier quarter-end is exactly the oldest one read. |
| 10.2 unit flag | yes | `unit_ref`: median of the 5 nearest earlier books inside the 24 quarter-ends before q, at least 3; else the 5 nearest on either side, at least 3; else no flag. Probe P4 of the first check now flags only the wrong-unit quarter. |
| 10.3 company cache | yes, and one rule more than the text | RETRY_DAYS 30 (inclusive); a match is final, the first final entry stays, else the newest answer; a profile is final with a 10-K and a SIC that has a sector; a CUSIP that is not 9 letters or digits is final and never sent. REFUSALS = 3 (a job OpenFIGI refuses three times is unknown for good) is in the code and not in 10.3. |
| 10.4 every older page | yes | read until a form starting 10-K is found. |
| 10.5 candidates, 200 days | yes | `n >= CAND_MIN` (6); more than 200 days after the newest data set: incomplete, no signal. The passes are counted over everything read, which is the wider reading. |
| 10.7 EDGAR table | yes | the first XML that holds infoTable elements; "not readable" only when the folder index was read and holds no other XML, or no file is a table, or no row while the cover page reports rows; every other failure returns "try again". |
| 10.8 output | yes | `error_line`: class and step only; `check_scan`: a real month-end, not after today; the status prints security-type names only. Workflow: section 4 below. |

Is section 10 itself wrong or unclear enough to change which purchases count? Nothing is wrong. Four sentences
are missing; each decides something in rare cases and should be written in before the report of the study is read:
- 10.2: which books are "books" for the reference (built: every selected original with share rows worth more
  than 0, also one beyond the loose cut and one that is itself flagged); how far "either side" reaches (built:
  everything read); a tie between an earlier and a later book at the same distance (built: the earlier one).
- 10.3: the three-refusals rule (it makes a CUSIP "not a stock" for good, so it belongs to section 4's kind).
- 10.3: "a rebuild can gain a company, never lose one" is true of companies, not of signals. A gained company
  enters the older books too: a book of 150 stocks becomes 151 and fails, a 1.00% weight falls under 1%, a 50%
  home share moves. So after a retry a running signal can change at a later scan. Rare (only at the bounds), but
  it is the one way left in which a picker at q is not the same at every scan, and it is stated nowhere.
- 10.7: a failure that never heals (a folder with another XML but no primary_doc.xml; an extra XML that does not
  parse) is tried at every run and keeps every scan INCOMPLETE, with no signal at all, until a data set covers
  that filing: up to about three months. Harmless for the rehearsal (it shows as "EDGAR filings still to read");
  for the live feed it needs a cap, as OpenFIGI's refusals have.

### 2. My rebuild, updated to section 10 (scratch/ref2.py, compare2.py, invariance.py)
Histories made longer and more broken (quarter-ends from 2014-12, starts up to 8 years in, managers that skip
more than half their quarters) so that the window decides something.
- Rebuild against the code, 40 invented worlds x 4 scans = 160 cases (15,697 picker-quarters, 32,094 events,
  6,778 company signals, 1,226 with P1): pickers 160 of 160, events 160 of 160, signals 160 of 160.
- "Picker status at q and the running signal are the same at every scan": 8 worlds, q = 2024-06-30, 2024-12-31,
  2025-03-31, the filings known at the scan of q + 2, the code run at every scan from q + 2 to q + 25 = 576 runs
  (236 picker-quarters, 520 events at the first scan). Scans at which the pickers or the events of q differ
  from the scan of q + 2: 0. Scans at which the running signals of q are not what the timing rule says (12-month
  forms on to q + 13, 24-month forms to q + 25): 0. The same test on feed-1.0.0 with the first plant repaired:
  76 of 576 scans differ. M5 is closed.

### 3. Planted-fault copies
The 33 copies the first smoke test missed, run on the new one (scratch/mutants2_out.txt, mutants3_out.txt):
- 25 fail as they are. 6 had lost their anchor because the rule changed; their nearest equivalents all fail
  (F01b NEW1 from any kept book = the first plant put back; S08b no row while the cover page reports rows; R01b
  candidates at 7; R04b the error line carries the error's text; I03b a job refused once is final; I06b older
  pages not read). That is 31.
- I05 (a company without a profile counts as a 10-K filer) passes and no longer applies, as the builder says:
  the run stops while any profile is due, so the line cannot be reached with a profile missing.
- S06 still passes: the EDGAR reader can drop the cover page's report type and no test notices. So I count 31
  that fail, not 32. Small in effect (a notice sent under the form 13F-HR has no table and is left out as not
  readable anyway), but the rule "a notice is never used" is pinned for the data sets only.
Fresh copies, 12 counted, 2 not caught:
- caught (10): N01 unit reference always from both sides; N02 earlier books not limited to 24 quarter-ends; N03
  earlier passes without the lower bound (history by the scan again); N06 reference = the largest of the five;
  N07 a profile with a 10-K and no sector is final; N08 retry only after 31 days; N09 malformed CUSIPs are sent;
  N10 no stop after 200 days; N11 a scan after today accepted; N12 an XML without a table read as an empty table.
- NOT caught (2): N04c pickers are also listed for q older than Q-8, where the history read is too short (it
  changes the picker table and the per-quarter counts of the status, not the signals); N13 the "not readable"
  count is always 0 (status only).
- Not counted: N04 (dropping `q < qev` in the events loop changes nothing, the picker loop already stops there)
  and N05 (the same change as one of the builder's own copies).

### 4. The workflow and the output rule
- M3: closed. No file name of the cache is printed; the status gives the size and the number of files; section
  4b of the smoke test reads the YAML and fails on a listing.
- S3: closed. An error prints "ERROR <class> in step <step>"; nothing of its text reaches the log.
- S8: closed. SEC_USER_AGENT and OPENFIGI_API_KEY are on the Feed step only, the push token on the Status step
  only; the error stream goes to a file under RUNNER_TEMP and only its line count is printed.
- N6: the push no longer ends in `|| true`, so a failed push fails the step. Still as before: the budget bounds
  the reading steps, not the rules or the steps after them, and whether a job cut at 300 minutes still saves the
  cache cannot be checked here. If the feed exits with an error, the line count of the error stream is not
  written (the step stops at the pipe); the status is still made.
- Everything else printed or committed is a count, a window's dates, a version, a hash or a security-type name.

### 5. The two points the builder left open
(a) Unit flag of the oldest quarter-ends read. I agree with the lead: a stated limit is enough, and it must be a
    sentence in the spec (today it is in the builder's note only). Reason: a quarter-end p can serve as an earlier
    pass only for q from Q-8, and for the 12-month forms only q from Q-4 runs, whose history starts at Q-28.
    Q-27 and later have 5 earlier quarter-ends read, as at any earlier scan. Only p = Q-28 (4 instead of 5), or a
    manager with gaps there, can get another reference, and the flag changes only if at least two of those few
    books are in the wrong unit. The 24-month forms (weight zero) reach back to Q-32 and are a little more open.
    My 576-run test, with 3% wrong-unit books, shows no case. Reading 5 more quarter-ends would remove it for a
    manager without gaps; not needed.
(b) The "not readable" count over every stored file. Right for the rehearsal (the store is new). For the live
    feed it grows with every scan and says nothing about this scan: store the filing date in the record and
    count the scan's days only. No test pins the count (N13).

### 6. Verdict
APPROVED TO REHEARSE on feed-1.1.0. For the rehearsal itself: a CUSIP of 9 characters that OpenFIGI refuses
takes three runs to settle (one refusal is counted per run), so the first runs can end INCOMPLETE for that
reason alone.
Before the first live month: (1) a durable store in place of the workflow cache (OPEN-L, spec 10.9), or the
company cache and "once matched" start again whenever the cache is dropped; (2) a cap on EDGAR reads that never
heal (section 1, 10.7), or one broken filing stops every signal for up to three months; (3) the four missing
sentences of section 1 and the limit of 5 (a) written into the spec; (4) the "not readable" count by scan;
(5) tests for S06, N04c and N13; (6) the first real rehearsal read against what could not be tested here: the
real file layouts, OpenFIGI's field `securityType`, the count of issuer and company names that share no word,
unit flags, run time and cache size.

In plain terms: the corrected feed does what the amended rules say. My own separate rebuild agrees with it in
all 160 new test cases, and a manager's status and a running signal now stay the same from month to month in all
576 runs where the first version changed in 76. The status page no longer shows anything that points to a
filing. The builder's test now catches 31 of the 33 faults it missed before (one no longer applies, one small
one still slips through) and 10 of 12 new ones. It can be rehearsed on real data; before it runs live it needs
a store that is not thrown away, a way past a filing that can never be read, and a few sentences added to the
rules.

## Lead's record (2026-12-24)

**How the check was set up.** A builder (Opus) wrote feed-1.0.0 from PURCHASE_FEED_SPEC_v1.md and registration
sections 4, 4a and 5, in its own clone, on invented data only. The lead made a copy and planted three defects that
the builder's test could not see: purchases counted for managers that are not pickers (desks/feed.py); managers
with exactly 8 passing quarter-ends not read from EDGAR (desks/run.py); the status step listing the file names of
the EDGAR store, which are filing numbers, into the committed status (the workflow). A first try (amendments
accepted from EDGAR's form index) was caught by the builder's own test and replaced. The checker (Fable at effort
high, a model other than the builder's) got the copy and a brief and was not told what was planted. The check
counts if at least 2 of 3 are found. Found: 3 of 3 (M1, M2, M3 above). The planted defects were never in the
builder's code; tests now catch each of them.

**What was done about the findings.**

| Pass | Finding | Done |
|---|---|---|
| 1.0.0 | M1, M2, M3 | the lead's plants; not in the code; a hand case, an end-to-end case and a workflow test added |
| 1.0.0 | M4 a "no" in the company cache kept for ever | spec 10.3: only a match is final; other entries read again after 30 days (1.1.0) |
| 1.0.0 | M5 a running signal could switch off early | spec 10.1: a picker's history is fixed by q; 32 quarter-ends read (1.1.0); the checker's 576 runs: 0 differ |
| 1.0.0 | S1, S2 EDGAR filings stored as not readable too easily; wrong XML file taken | spec 10.7 (1.1.0) |
| 1.0.0 | S3, S8 error text and error stream could carry names; secrets on every step | spec 10.8 (1.1.0) |
| 1.0.0 | S4 scan date not checked | month-end not after today (1.1.0) |
| 1.0.0 | S5 a malformed CUSIP kept every run incomplete | cached unknown, never sent; three refusals = unknown (1.1.0; spec 11.2) |
| 1.0.0 | S6 unit flag depended on the next quarter | spec 10.2: median of the nearest earlier books (1.1.0) |
| 1.0.0 | S7 the workflow cache is not durable | stated limit; the live feed waits for the ledger (OPEN-L) |
| 1.0.0 | S9 33 of 55 planted faults passed the test | hand cases and fault lists for all four files: 118 of 118 of the builder's, 31 of the checker's 33 (one no longer applies, one open) |
| 1.0.0 | N1 code-level choices not in the spec | spec 10.6 |
| 1.0.0 | N2 managers with 7 passes not read from EDGAR | spec 10.5: 6 or more passes; stop after 200 days |
| 1.1.0 | four sentences missing from section 10 | spec section 11 (Amendment 2), items 1 to 4 |
| 1.1.0 | an EDGAR read that never heals; "not readable" by scan; three untested copies | OPEN: spec 11.5, feed-1.2.0, before the first live month |
| 1.1.0 | durable store; read of the first real rehearsal | OPEN: spec 11.6 |

**What nobody checked.** Anything on real SEC or OpenFIGI data: the layout of the data sets, of EDGAR's folders
and form index, OpenFIGI's answers, the SEC profiles, run time and memory. The rehearsal on the runner is the
first real test.

**Cost.** Builder, two rounds: about 0.8 million tokens. Checker, two passes: about 0.6 million. Sums of the
figures the harness reports per round.

---

# Part 3: third pass, feed-1.2.0 (after the first runs on real data)

A new checker run (Fable, effort high; a fresh agent, since the first one's session had ended), on the diff from
feed-1.1.0 as re-read to feed-1.2.0 at e8a022f. No planted defects in this pass or the next: the count of the first
pass (3 of 3) stands for the seat. The checker's report, as written:

## Independent check, third pass: feed-1.2.0 (`git diff check..check3`)

Checker: a model other than the builder and the lead; third pass, 2026-12-24. Worked only in /tmp/feed_check (clone on
branch `check3`, scratch in scratch3). Nothing of the clone was changed, nothing pushed, no network, no other agent.
The earlier report (CHECK_FEED.md) was read for background only after the code. The as-built note was read last.

### Verdict: APPROVED WITH CORRECTIONS

feed-1.2.0 may be merged and rehearsed as it is: the rehearsal writes no durable state and no finding below can put
a wrong signal into a complete run. The two MUST items have to be closed before feed-1.2.0 becomes the live feed
(before the durable store of OPEN-L is seeded from this cache), because both end in "unknown for good", which the
append-only cache can never take back. desks/feed.py: only VERSION changed (one line), confirmed.

### MUST

**M1. The guard of 12.8 counts by look-up pass, not by run: 50 refusals were counted in one run.**
desks/ids.py 272-277 and 316-322 (the list `refused` lives inside one call of `resolve_figi`); desks/run.py 173-190
and 225 (`lookups` is called twice in a run: before EDGAR and after it). When the first pass ends with nothing due
(its refused identifiers reach their third day and become final), the second pass starts its own count at 0.
Evidence (scratch3/e1_twopass.py, end to end through `run.feed` with the smoke test's own invented world plus 25
refused identifiers in a data-set filing and 25 in an EDGAR filing): on the third day the run wrote 50 refusals,
the look-ups did not stop, and the status printed "identifiers refused by OpenFIGI in this run: 50 (more than 25:
none counted)". Spec 12.8 says: more than 25 in one run, the look-ups stop and none of that run's refusals is
counted. The smoke test has no case with refusals in both passes (its end-to-end case has one refused identifier).
Fix: one refusal list for the run (hand the first pass's count, or the list itself, to the second pass and write
once at the end of the run); a test with refusals in both passes; the status sentence only when it is true.

**M2. Shortest way to make identifiers of real companies unknown for good: three runs on three days in which no
more than 25 are refused. The guard does not see a wholesale refusal when few identifiers are due, or when another
stop comes first.** desks/ids.py 285-288 (a single identifier whose request gets HTTP 400 or 413 counts one
refusal), 297-299 (an "error" inside an answer), 316-322 (written whenever the run's total is at most 25, also after
a rate limit or the budget), 320 (three refusals, on any three days, never reset).
Evidence (scratch3/a2_guard.py, a3_slices.py):
- Five well-known identifiers due, every request answered 400 on three days: day 1 and 2 five refusals each, day 3
  all five final. A year later, with the service healthy, no request is sent for them (0 requests).
- 25 due, every job answered with an error inside a 200 answer: all 25 final on day 3.
- 300 due, every request refused, and a rate-limit stop before the 26th refusal (a service that misbehaves often
  does both): 18 counted a day, 18 final on day 3; with errors inside answers and no key (10 a request, stop after
  two requests): 20 a day, 20 final on day 3. Six such runs on ONE day counted 120 refusals (20 different
  identifiers each).
- Refusals add up for ever: refused on day 1, answered on day 2 (known security, ticker not yet in the SEC file,
  the case of a new listing), refused again 30 and 60 days later: final, and the final empty entry replaces the
  answer.
So the sentence of 12.8 ("a change at OpenFIGI cannot turn a month's identifiers into unknown for good within
three days") does not hold when at most 25 identifiers are due (the usual size of the second pass and of the runs
between two 30-day waves; those identifiers are mostly new securities, which is what a purchase feed is for), nor
when a stop ends the run early. This is where the rule kept from the misreading does harm: 12.7 states that no
request was ever refused as a whole, so 12.2 has never been seen at work, yet it turns an HTTP 400 or 413 (a
statement about the request; 413 is about size) into a count against the single identifier.
Fix, for the lead to rule (a rule change with a CHANGES line; no result exists): (a) a refused single-identifier
request is a stop ("request refused"), not a refusal of the identifier; (b) refusals of a run count only when the
service has shown in the same run that it answers: one fixed control identifier of each type sent with the first
request and again when anything is refused; control refused = stop, nothing counted; (c) nothing is counted in a
run that ends on another stop or the budget; (d) an answer sets the identifier's refusal count back to 0; (e)
consider making "three refusals" a long retry (for example 180 days) instead of for ever: 10.3 says only a match
is final.

### SHOULD (before the first live month)

**S1. Outage rule (12.5): four or more filings that never become reachable keep the scan incomplete for ever.**
desks/sec13f.py 328-333. After the first run only the failing filings are tried, so "at least four tried, more
than half unreachable" is true at every later run. Evidence (scratch3/b1_edgar.py): 1 or 3 dead filings are stored
as not readable on day 3; 4 or 6 dead filings are still "to read" after 10 days; 10 filings of which 4 are dead:
counted on day 1 (4 of 10), never again. Three dead and one malformed: the malformed one settles on day 3, the three
dead on day 6. The smoke test pins this ("an outage is never counted, on however many days": its five filings are
simply never reachable). 11.5 was written so that this cannot happen. Fix: judge an outage on reads tried for the
first time, or on a control read of a filing already stored, or count an unreachable failure anyway after it was
skipped on, say, five different days.

**S2. `refusal_word` (desks/ids.py 181-185) lets through more than spec section 5 allows, and the text goes to the
public status.** It replaces runs of six or more capitals and digits and cuts to 60 characters. It passes
(scratch3/c1_words.py): an identifier echoed in lower case or split by spaces or hyphens ("G1151 C101" style), a
ticker, a company name whose words are short or in mixed case, a URL, markup. Section 5: "cleaned of digit runs of
six or more and of names". OpenFIGI never receives a manager or a filing, so nothing can point to one; what can
leak is the identifier or what OpenFIGI knows about it (ticker, name). Fix: map the text to a short list of known
phrases ("Invalid idValue format", "request refused", "not an object", ...) and print "other" for the rest; keep
the raw text out of the cache too, or keep it only there.

**S3. A readable filing can be stored as not readable.** By the rule as written: the same "unreachable" word on
three different days, which need not follow each other, with fewer than four reads tried or less than half of them
failing (scratch3/b1_edgar.py B4: days 1, 2 and 5; B5: three filings and the folder server down on three days).
It then stays out until a data set holds it (the file exists, so it is never tried again): up to the next
quarterly data set, at most about 200 days by EDGAR_MAX_DAYS; that manager has no book for the quarter in every
scan until then. Suggest: records stored for an "unreachable" word get one more try at each later scan.

**S4. Other routes to "incomplete for ever" in the EDGAR reader.** (a) Reasons that alternate (index unreachable
one day, table not readable the next) never reach three (B3). (b) Three inputs crash the run instead of giving a
reason word (B8, B9; lines 229, 255, 259; old lines, but they defeat 11.5): `"item": null` in the folder index
(TypeError), a `"name": null` entry (AttributeError outside the try), `tableEntryTotal` = inf (OverflowError). A
crash at one filing ends every later run at the same place and no status is written. Fix: catch any error of
`edgar_filing` in `update_edgar` as the reason "read error".

**S5. "Wrong check digit = not a security identifier" (12.7) rests on less than it says.** The counts show that
OpenFIGI does not know these 9-character strings. They do not show that the first eight characters are no security.
15% of the digit-first identifiers (5,600 of 36,526) is far too many for typing errors; a common cause would be
filers who hold 8-character CUSIPs and fill the ninth place. The forward study matches on 8 characters. Before the
first live month, a count in the private cache (counts only): for how many of the 6,263 is "first eight + right
digit" among the identifiers already matched to a stock, and what share of kept book value do they carry. If the
share is material, the repair (look up first eight + right digit) is a rule for the spec.

**S6. Tests: what the smoke test does not pin.** 52 planted-fault copies of my own in the changed code (none from
the builder's lists; scratch3/d1_mutants.py and the second list): 27 not caught. The ones that matter:
- Output rule: the status gets the refused identifiers instead of their first character (C17); the raw error text
  is stored and printed (C18); runs of seven instead of six (C14); cut before cleaning (C15). The end-to-end check
  `clean_text` does not know the refused identifiers of the test world.
- Guard: refused single requests not counted by the guard (C21); two passes (M1).
- 12.5: needs 5 reads, or 2 (E01, E02); exactly half (E03); in an outage no failure at all is counted (E04); an
  outage judged on all failures (E05). 12.5 is pinned only by "five dead filings are never stored".
- A different reason on the same day does not restart the count (E07); "no cover page" and "table not readable"
  stored as not readable at once (E08, E11); the stored reason word dropped (E06).
- run.py passes the scan date as the day of the run, so every run is "the same day" (U10); not readable by scan
  without its upper end (U02); words of the first pass lost (U03); three status lines dropped (U07-U09).
- Look-up: exchange code US not sent (C13); a digit-first identifier with a letter in second place sent as CINS
  (C22); one more first letter treated as "no CINS letter" (A or X: C26, C27; only I, O, Z are tested, not that the
  other letters stay); wrong-check-digit count also counts I, O, Z (C23).
- Workflow: a broader restore prefix `desk-feed-` (the old cache comes back, W1); the budget input pasted into the
  shell script (W2).
Caught: every fault in the check digit itself (4), the thresholds 3 and 25/26 from both sides (4), the type rule
of 12.9, the split (3), I/O/Z anywhere in the identifier, three refusals not final, a wrong check digit not final,
an unreachable index or cover page stored at once, fail counts not saved, the by-scan count swapped, the key
without its dash, `clean_ua` (pinned on the real module in section 1).

### NOTE

1. Check digit: `check_digit_ok` equals my own version written from the standard (value table lookup, 1-based even
   places doubled, digit sum) on 400,000 random identifiers with letters in every place (0 differences), gives
   exactly one right ninth character for 20,000 random bodies, and accepts 51 identifiers of well-known US and
   foreign-domiciled companies that I know. It is only called behind `CUSIP_RE`; alone it raises on a non-ASCII
   digit.
2. First letter (12.10): right by the CINS standard as I know it (the country letters are A-H, J-N, P-Y; I, O and Z
   are not used). Z rests on the standard alone (no Z-first refusal was seen). It cannot drop a 0, 1 or 2 typed as
   O, I or Z: such a slip never keeps a right check digit (0 of 150,000 tries), so it is already out by 12.7. On the
   counts given no real company is lost (none of 6,633 letter-first identifiers matched as a CUSIP). I could not
   see what the 82 O-first identifiers with a right check digit are.
3. "Three days" are calendar dates of the runner (UTC): 23:55, the next day and 00:05 the day after make three
   counts in about 24 hours, for identifiers and for EDGAR reads.
4. Status counts: "wrong check digit" also counts identifiers that are not 9 letters or digits (line 389); the
   check-digit line sorts an empty or oddly starting identifier under "letter", the line above it under "digit"
   (lines 364 and 385); I, O, Z-first identifiers with a wrong check digit are counted and stored as "check digit",
   not "first letter" (12.10 says the status counts "them"); "left out as not readable: 0 of ..., 0 stored in all"
   is printed when the EDGAR step was never reached; the log's "read now" includes filings stored as not readable.
5. Spec 12.9 against the code: a FINAL entry of a letter-first identifier counts as an answer whatever type it was
   asked under (`figi_answer`). The spec sentence has no such exception. Without effect after the cache restart.
6. `_fails.json.gz` is never pruned (entries of filings that a data set now holds stay).
7. Workflow. Key: all three places read `desk-feed-v2-`, nothing matches v1. A run on a side branch restores the
   newest v2 cache of its own branch, else of the default branch, and saves under its own branch; main never sees
   a side-branch cache. So the first run on main after the merge starts with an empty cache (the complete run of
   the brief was on agents/feed-1.2.0), and day counts of refusals and failures do not cross between branches.
   The budget input is not checked: more than about 270 runs into the job's 300-minute limit, "nan" never stops.
   Every run saves a new cache; the 10 GB shared with the Triage caches was noted in the first report.
8. `openfigi_post` line 158: a `ratelimit-reset` header that is not a number raises, a very large one sleeps
   through the job. Old line.
9. The smoke test commits five real identifiers as check-digit examples; section 5 says no CUSIP is committed.
   They are textbook values and carry nothing of the data; invented ones made with `ck` would do the same.
10. As-built note: item 3 still says a stop writes nothing and "at most one a run"; items 4 and 6 correct both.
    Item 6 says run.py sums the refused count over both rounds; it does not say that the guard is per round (M1).
11. Built and not in the spec: the status lines with OpenFIGI's words and with the counts by first letter and
    first character (12.8 names only the number); the "bad" reason and the cleaned text "w" in the cache; the
    budget input.
12. Sentences of sections 11-12 that can be built two ways: 12.8 "in one run" (per pass or per run; whether a
    refused single request counts; whether a run ended by another stop counts); 12.6 "three different days" (in a
    row or not; whether an answer in between starts again; which clock); 12.5 "reads tried" (filings or files;
    first-time reads or all); 12.10 "the status counts them" (all I, O, Z-first, or those with a right check
    digit); 12.9 "does not count as an answer" (final entries too?); 12.2 "a single identifier refused" (an error
    inside an answer only, or also HTTP 400 on a request of one).

### What was checked and found right
- Identifier type by first character; wrong check digit and I, O, Z written final at once, before any request,
  never sent, never "still to look up", also when the budget is already over.
- Split down to single identifiers (2n - 1 requests for n); one refusal a day; three = final; exactly 25 written,
  26 stop with "refused" and write nothing, in one request or across requests, batch 10 and 100, also when the
  26th is the last identifier; three days of 26 never make anything final.
- The cache is still append-only; final = a match, or one of the four cases the spec names (form, three refusals,
  check digit, first letter); a letter-first entry not asked as ID_CINS is due at once and asked again.
- EDGAR: the seven reason words of 12.5; one count a day; another reason starts again; three days store the record
  with filing date and word; outage rule as written; counts by scan and in all; `_fails` kept out of the store.
- Output: no new log line; new status lines hold counts, first characters and cleaned words only; new stored
  fields stay in the cache. Error class and step only, as before.
- Spec numbers add up (5,600 + 663 = 6,263; 36,526 + 6,633 = 43,159; 3,762 + 388 = 4,150).

### What I ran
`python3 tests/desk_feed_smoke.py`: OK, 8,620 checks, mutants 70/70, 27/27, 39/39, 22/22 (the stray "x 0 25" lines
come from the builder's copy R21). Own scripts in scratch3: a1_checkdigit.py, a2_guard.py, a3_slices.py,
b1_edgar.py, c1_words.py, c2_counts.py, e1_twopass.py (end to end), d1_mutants.py (planted-fault copies on the
smoke test's own cases; equivalent copies and one duplicate left out of the 52).

### What I could not check here
OpenFIGI itself (which status code and words it gives for which fault, ID_CINS with exchange code US, whether a
400 ever names one identifier); the SEC's files; how GitHub scopes and evicts caches and what `always()` does at
the job's time limit; the real cache (what the wrong-check-digit and the O-first identifiers are, S5 and note 2).

### In plain terms
The new version does what the amended rules say in the normal case: identifiers with a letter in front are asked
the right way, broken identifiers are set aside at once, and the arithmetic of the check digit is right. Two
things are not yet safe for a feed that runs alone every month. The limit that should stop the feed when OpenFIGI
suddenly refuses many identifiers is counted twice in one run, and it does not work at all when only a few
identifiers are being asked or when the run is cut short, so a three-day fault at OpenFIGI could mark real
companies as "not a stock" for good. On the SEC side, four or more filings that can never be fetched would keep a
month's scan unfinished for ever, which is what the three-day rule was meant to prevent. Neither can put a wrong
purchase into a finished run today, so the rehearsal can go on while these are fixed.

---

# Part 4: fourth pass, feed-1.3.0 (the builder's round for part 3)

The same checker, resumed, on the diff from e8a022f to 249faf9 (the builder's commit 19dca6e on top of the lead's
reading aid and documents). The checker's report, as written:

## Independent check, fourth pass (confirm): feed-1.3.0 (`git diff check3..check4`)

Checker: the same model as in the third pass, not the builder and not the lead; 2026-12-24. Worked only in
/tmp/feed_check (clone switched to branch `check4`, nothing edited or committed; scratch in scratch4). No network,
no push, no other agent. The registration change v1.3 and its referee text were not read (out of scope).

### Verdict: APPROVED TO MERGE AND REHEARSE

Both MUST items of the third pass are closed. I found no way left to make an identifier of a real company unknown
for good through a refusal, and no way to finish a run with refused identifiers that are neither recorded nor
still to look up. desks/feed.py: only VERSION changed (one line). The reading aid changes no output file.

**Before the feed may run alone every month, three things still stand:** S1 below (a scan can now be marked
complete without its EDGAR filings), S2 (the status printer is not protected from the reading aid), and the
spec's own open items (11.6 durable store; 13.8 name mismatches read on the runner). S3 and S4 are smaller.

### MUST
None.

### SHOULD (before the feed runs alone)

**S1. A scan is now marked complete without its EDGAR filings when the filing folders cannot be reached on four
run-days while the form index can.** desks/sec13f.py 348-365; desks/run.py 220. Rule 13.5 (a) + (b) as written:
the outage rule protects a filing only at its first try; from the next run on every failure counts, and on the
third counted day the filing is stored as not readable and no longer keeps the scan open. There is no limit on how
many filings may go that way (the look-ups have one: 25).
Evidence: scratch4/b2_edgar_new.py c: 50 filings, folders dead, index reachable: day 1 not counted, day 4 all 50
stored, nothing left to read (day 3 with two runs on day 1). scratch4/e3_outage5.py, end to end through
`run.feed` in the smoke test's world: "complete: yes", 0 of 15 EDGAR filings used, 16 not readable, 0 companies
with a signal against 4 in the healthy run. When the server is back, a later run of the same scan reads them
(13.5 d works) and gives the healthy signals, so the scan's signals differ between two "complete" runs.
A total outage is safe (the form index fails first, nothing is counted). The case that is not safe is a lasting
change at the SEC that touches only the folder files (`index.json` withdrawn, or refused to the runner's
address): an unattended feed would write a month's signals from the data sets alone and say "complete".
Fix (a rule for the spec): when more than N filings of this scan's EDGAR days (say 25, or 5% of those listed) are
not readable for an unreachable reason or a read error, the run is incomplete and says so, like 13.2 (b).

**S2. `status_text` calls the reading aid's printer without protection.** desks/run.py 393 (`L += D.text(...)`).
13.9 says a failure in the aid never stops the feed; that holds for the feed (the two calls at 281 and 297 are
caught), but an aid record of another shape makes `status_text` raise (scratch4/e2_outage_diag.py j: KeyError or
AttributeError for five shapes), and the workflow then prints "no status" in place of the whole status, rules
part included. It can happen when a status file written by another version of the aid is in the cache and the feed
fails before it writes a new one. Fix: try/except around that line, printing "reading aid: not printed (<class>)".

**S3. `_fails` pruning gives a filing its "first try" back.** desks/sec13f.py 367-368. Pruning keeps only the
filings listed for THIS run's window and candidates. (a) Two scan dates run in turn on one cache (the rehearsal
has a scan input): 5 dead filings filed in December, scan to 31 December and scan to 30 November run each day for 8
days: the November run prunes the December filings, the December run sees them as first-time again, the outage
rule applies again, and they never settle (b2_edgar_new.py e; alone, the December scan settles on day 4). This is
the third pass's S1 under one condition. (b) A manager who leaves the candidates for one run (a gained or lost
company moved a pass count) loses his counts: two more days (f). Fix: prune what a data set now holds or what was
filed on or before the newest data set's last day, nothing else.

**S4. Tests.** My 27 copies that the smoke test missed in the third pass: 18 are now caught, 1 no longer exists
(the summed words), 8 are still missed: a folder without a cover page stored as not readable at once (E08); a
malformed table stored at once (E11), both against 13.5 (a); not readable by scan without its upper end (U02);
three status lines dropped (U07, U08, U09); the wrong-check-digit count also counting I, O, Z (C23); refused
single requests passing the guard (C21; harmless now, `finish_run` refuses to record more than 25).
35 new copies in this round's code (scratch4/d_new.py, d_new_diag.py): 12 not caught:
- control rule 13.2 (c): one answered control is enough (N02); an answer that is not a list of two accepted (N11).
  These two matter: with N02 a failure of the CINS type alone would be recorded.
- a recorded refusal dated with the old answer's day (N12); a later stop word replaces the first (N08);
- EDGAR: a retry that finds no table replaces the record and loses its filing date (N21); `_fails` never pruned
  (N24); pruned to this run's failures (N29); a retry after the budget's end (N28);
- reading aid (it has no case of its own): the "under 10" rule dropped in its sector line (N50); an identifier
  used as a count's name (N53); the largest book printed in dollars (N54); the aid emptying the signals makes the
  run crash, which the smoke test's list does not count (N52).
Caught: recording after a stop, a control without a security, the control without the exchange code or under one
type, a final refusal, a pass sending again what was refused, unrecorded refusals not counted as left, a refusal
without its type, exact-phrase matching, every outage and retry rule except the four above, all seven copies in
run.py (among them: a run complete with unrecorded refusals; one list per pass; the control before the EDGAR
step), and a manager's number in the aid's text.

### NOTE
1. Old cache lines. A line `"final": true` without a form reason (three refusals under feed-1.2.0) is still final
   under 1.3.0 and is never asked again (scratch4/a1_lookups.py 9); the cache key is still v2. By the counts given
   no such line exists (26 refusals stopped, then 0). One line closes it: `figi_final` accepts "final" only with
   "bad", or the key goes to v3.
2. What a refusal can still do, by the rule: when at most 25 identifiers are refused and the service answers the
   control afterwards, they are unknown at this scan for 30 days. Example: without a key (10 a request) two bad
   requests, then healthy: 20 recorded. Never final; a later answer replaced all five in my test on day 30, not on
   day 29 (a run 28 days later, after February, does not ask yet).
3. Control. Sent once, last, only when something was refused, with exchange code US, as one request of two; its
   answers are not cached. If one of the two fixed identifiers is ever retired, every run with a refusal stays
   incomplete until the code changes (safe, but it needs a person); the status says "refused" for this and for
   "more than 25" alike. 13.2 says the look-ups end with the word "refused"; after a stop the code prints the
   stop's own word (rate-limit, budget ...), which is more useful.
4. After the guard stops pass 1 on its last identifier, the EDGAR step and pass 2 still run and send requests;
   nothing is recorded and the run is incomplete.
5. A recorded refusal becomes the cache's current entry and hides an older "known, not a stock" answer for 30
   days (type counts only; nothing a stock depends on).
6. 13.5 (d): a retry that now reads the folder but finds no table, or a malformed one, leaves the "unreachable"
   record and is tried at every later run (one request each). A record stored for "not readable" or "read error"
   is never tried again, as written.
7. A filing listed twice in the form index pages costs one more day (the smoke test's world lists September
   filings in two pages; the real index lists a filing once).
8. Reading aid and the output rule. Nothing in it names a company, a manager, a filing or an identifier; the
   sector line uses the "under 10" rule. Figures of one manager or of very few companies do appear: the largest
   book's share of all value; the quartiles of stocks held and of book value (to $1 million), each the figure of
   one manager; the top bands of pickers behind a signal (a band can hold one company of 175 on the desk); events
   by sector without a floor; and one sector under 10 can be worked out from the printed total. All of it can be
   computed by anyone from the public filings with the public code, so I do not hold it against the rule; rounding
   the book-value quartiles to two digits would cost nothing. The lines on the share of a book's value in malformed
   identifiers are printed but not in 13.9's list.
9. The aid calls `manager_books` twice more for every manager (run time on real data not measured here). Output
   files with and without the aid are identical (four files, same hashes; counts equal).
10. 13.10 gives 43,157 identifiers and 6,261 wrong check digits, 12.7 gave 43,159 and 6,263 (another run, I take
    it). The private count answers my S5; I cannot check it here.
11. The one irreversible state a service fault can still cause is the old one: a match is final (10.3), so
    answers given back in the wrong order would be final matches. No guard; not new in this round.
12. Section 13, sentences built one of two ways: "tried for the first time in the run" (code: not in `_fails`, so
    pruning makes a filing first-time again, S3); "the look-ups end with the word refused" (note 3); "how many
    identifiers have a recorded refusal" (the count includes old "err" lines). Built and not written: the control
    is skipped when nothing was refused; a failed read in an outage is kept with count 0; a scan may complete with
    any number of filings not readable (S1). Written and not built: nothing found (13.8's open items are open).

### What was found right
- Look-ups (scratch4/a1_lookups.py, e1_twopass.py): every request refused, or every job answered with an error,
  with 5, 25, 26 and 300 due, three days, six kinds of control answer: nothing final in any case; nothing recorded
  unless the control answered both with a security; 26 never recorded. Stops: rate limit in pass 1, in pass 2
  after a clean pass 1, budget over before pass 2: nothing recorded, control not sent, run incomplete. Across
  passes: 25+0 and 13+12 recorded, 13+13, 25+1 and 0+26 not. Control identifiers refused themselves: not recorded.
  End to end: complete only when recorded; "refusals not recorded" in the missing list otherwise; no signal file;
  no refused identifier in status or log; recorded refusals asked again on day 30 and replaced by the answer.
- EDGAR (b1_edgar.py, b2_edgar_new.py): my B1-B7 all settle (1, 3, 4, 6 dead filings; alternating reasons on day
  3); the three crash inputs give "read error" and settle on day 3; a readable filing stored for an unreachable
  reason is read at the next run; the outage rule at its edges (3 of 3 counted; 4 of 4, 3 of 4, 3 of 5, 4 of 7,
  21 of 40 not counted; 2 of 4, 3 of 6, 20 of 40 counted); one count a day, latest reason kept.
- Output: only fixed phrases and stop words reach the status ("other" for any other text, also for old raw words in
  the cache); the two control identifiers are the only real identifiers left in code and tests; budget input
  checked (not a number, negative, infinite: 240; cap 280).
- Check digit unchanged (again 0 differences on 400,000).

### What I ran
`python3 tests/desk_feed_smoke.py`: OK, 11,868 checks, mutants 70/70, 38/38, 48/48, 28/28. Own scripts in scratch4:
a1_lookups.py, e1_twopass.py, b1_edgar.py (third pass's B1-B9), b2_edgar_new.py, e2_outage_diag.py, e3_outage5.py,
d_old.py (the 27), d_new.py and d_new_diag.py (35 new; a copy counts only when a check fails).

### What I could not check here
OpenFIGI and the SEC themselves; the real cache (old final lines, note 1; the counts of 13.10); the aid's run time
and its figures on real data; how GitHub handles the cache.

### In plain terms
The two dangerous faults from the last pass are gone: a refusal by the look-up service can no longer mark a real
company as "not a stock" for good, and the feed checks with two well-known companies that the service is working
before it writes anything down. The reader of SEC filings no longer gets stuck. But the cure went one step too
far: if the SEC's filing folders cannot be reached for four days while its index can, the feed now gives up on all
of those filings and calls the month finished without them. That should get a limit before the feed runs with
nobody watching; for a rehearsal that a person reads, the status line shows it. The new reading aid prints only
totals and spreads and changes none of the results; one small guard is missing so that a fault in it cannot blank
the status page.

---

# Lead's record for parts 3 and 4 (2026-12-24)

| Finding | What was done |
|---|---|
| Part 3 M1 (guard counted per look-up pass) | Spec 13.2: one refusal list for the run; built in feed-1.3.0; part 4 confirms |
| Part 3 M2 (a misbehaving service could make identifiers unknown for good) | Spec 13.1-13.3: a refusal is never final; recorded only in a run without a stop, with at most 25 refused, after two control identifiers were answered; retried after 30 days. Part 4: no sequence found |
| Part 3 S1, S3, S4 (EDGAR reader) | Spec 13.5 a-d; built in feed-1.3.0 |
| Part 3 S2 (words of the look-up service in the status) | Spec 13.4: fixed phrase list; built |
| Part 3 S5 (what the wrong-check-digit identifiers are) | Counted on real data (spec 13.10): 6,261 identifiers, 420 repairable, 0.9% of a book's value at the 99th percentile: no repair rule |
| Part 4 S2 (the reading aid's printer could hide the status) | Fixed by the lead after part 4 (`status_text`, one test, one planted-fault copy R30); not re-read |
| Part 4 S1 (a scan complete without its EDGAR filings when only the filing folders fail), S3 (`_fails` pruning), S4 (test gaps), the notes | Open: spec 13.11, feed-1.3.1, before the first live month. Nothing is live and the EDGAR reader has not yet run on real data |

Cost of the day for the feed (harness figures): builder (Opus) five rounds, about 2.85 million tokens (0.36, 0.46,
0.50, 0.63, 0.71); checker (Fable, effort high) four passes, about 1.45 million (0.30, 0.34, 0.35, 0.46); referee
of registration v1.3 about 0.27 million.

