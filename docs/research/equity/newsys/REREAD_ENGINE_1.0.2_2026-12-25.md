APPROVED WITH CORRECTIONS (no MUST; merge after SHOULD 1-4; "seal a scan" only after 1-6 and the S7 log row)

# Re-read of engine-1.0.2 (e0ee169) against CHECK_ENGINE_1.0.0 and registration 24.19-24.21
Reader: independent, own copy /tmp/reread_engine/repo. Invented data only (24.6 kept; no return opened).
Baseline: tests/desk_engine_smoke.py = 307 checks, 63 of 63 builder faults caught, OK (280 s).

## A. Items of the check
| Item | Status | Where | Test that fails without it (my fault) |
|---|---|---|---|
| MUST 1-3 (planted) | not in the code; guarded | engine_cli.py:407 (scan cut); ledger.py:308; book.py:57 | M1 accounts cut at entry day, M2 verify_append default, M3 floor half: all CAUGHT (20.1 / 24.10 / 22.15 tests) |
| S1 limit day | closed (24.19) | ledger.py:61-73, 76 | F1 Memorial month, F2 Good Friday offset, F3 `<`->`<=`: CAUGHT. Gap: nothing automatic writes the no-scan record (SHOULD 5) |
| S2 record protection | closed in code, workflow never run | desk_scan.yml: ledger-check, snapshot, verify, in-time, then push, no force | deleting the verify line: test CRASHES on index (caught). Removing the whole workflow check of ledger-check on a missing dir passes (SHOULD 6) |
| S3 gaps | partly | engine_cli.py:620-632 (gaps), 633-650 scan, 753 returns, 903-911 ledger-check | scan path CAUGHT; returns path NOT caught (no test); ledger-check swallows any exception in the gap check (prints, exit 0) |
| S4 hashes/pin | closed for today | registry.json, REG_PIN | edited registry sha: CAUGHT. All 76 engine_cli entries move at the merge (round_companies change): re-pin once then |
| S5 second rekey | closed | ledger.py:185-199, 266-281 | oldest-first read: CAUGHT (S5) |
| S6 restated lines | closed | engine_cli.py:849-852 | dropping return_files: CAUGHT |
| S7 choices in CHANGES.md | NOT closed | CHANGES.md has 26 lines, no engine row | none (24.6 asks the log before sealing; lead's task) |
| S8 no accounts | closed by 24.21 (b) | engine_cli.py:411-413, part1_checks | F18, F19, F20 CAUGHT |
| S9 feed day | closed | feed_day, manifest scan_day/feed_day | E2E test |
| S10 stamp at writing | closed in code, NOT tested | scan_cmd stamp = clock() after compute, second in_time | F14 (second check dropped) and F15 (late from start time) NOT caught: tests use one fixed clock |
| S11 note | closed (as-built 5) | | |
| S12 fixed forms, no-scan checks, restate at every run | closed except details | fixed(), no_scan_cmd, restate in workflow | `fixed()` off: CAUGHT; "tool" regex any text: NOT caught; no-scan any day: CAUGHT |
| S13 note hashes, choices 13/21 | closed | as-built hashes all equal the files (checked by script) | |

## B. 24.19 / 24.20 / 24.21, sentence by sentence
24.19: "last Mon-Fri day of the month after the scan month" = ledger.py:68-70 agrees. "Good Friday or last Monday of May -> day before": 71-73 agrees (memorial = last weekday is a Monday in May = last Monday; easter(y) uses the year of the NEXT month, right for December scans). "Before 00:00 UTC of that day": in_time uses sealed_at[:10] < limit: agrees (23:59:59 true, 00:00:00 false). "From 00:00 a run writes no part 1, writes the no-scan manifest": scan_cmd refuses, no_scan_cmd writes, but no workflow step runs it. By hand, limit by calendar, my days vs function:
2026-12-31 -> Fri 2027-01-29 ok; 2027-04-30 -> Fri 2027-05-28 ok (31 May Memorial Day); 2029-02-28 -> Thu 2029-03-29 ok (30 Mar Good Friday); 2024-02-29 -> Thu 2024-03-28 ok (29 Mar Good Friday); own: 2021-04-30 -> 2021-05-28 (31 May 2021 Monday) ok; 2013-02-28 -> 2013-03-28 (Good Friday 29 Mar) ok; also 2040-02-29 -> 2040-03-29, 2010-04-30 -> 2010-05-28 ok. All agree.
24.20: scan_day, feed_day, entry_day printed (engine_cli.py:574): agrees. Count of filings dated after D: after_scan_day (:196-203) counts distinct (manager, quarter) of new1 events of desk companies filed after D that run at t: agrees, BUT it reads events.json.gz, a file not named by date (SHOULD 1). Guard "entry day after t" = check (g): agrees.
24.21: (a) agrees (half rounded up of last scan; 82 first scan; panel read is a constant True). (b) agrees (market forms size, p03 excluded). (c) agrees; network failure counts as unread (fetch returns None), so it fails closed. (d) departs slightly: only file presence + signal hash is tested, not "complete"; acceptable because the feed writes no signal file unless complete. (e) agrees (all periods of the 12 months; own volatility >= 6 months). (f) departs: skipped when the judge module gives no round_companies (SHOULD 2). (g) agrees. Part 2 check agrees (four fifths own return in each period, files there). One clear line per failed try, nothing in the scan's folder: agrees; manifest carries earlier tries and counts: agrees. Checks run before scores/lists/weights (spy test); forms and volatility are built before (needed to count them).

## C. Planted faults (34 of mine, each alone, test run with the builder's DESK_ENGINE_PKG copy)
CAUGHT (22): F1, F2, F3, F6 (one return file may be missing), F10 (earlier failed tries dropped), F11, F17 ((f) one output may be missed), F18, F19, F20, F21 (scan day after today), M1, M2, M3, S5, S3-scan, S6, S12 fixed() off, S4 hash edit, (d) skipped, (g) month test dropped, workflow verify line removed.
NOT CAUGHT (12):
F4 half of last scan rounded down (odd prev count untested); F5 (g) entry day equal to feed day passes; F7 manifest never gives filings_after_scan_day (end-to-end has t = D); F8 after_scan_day `>=` D (no event on D); F9 a try line may be overwritten; F12 part 2 "files there" flipped; F13 own volatility needs 7 months not 6; F14 second time check dropped; F15 sealed_late from start time; F22 --first accepted on a non-empty ledger; S3 returns ignores gaps; S12 tool regex "any text"; also write_part's own "exists already" guard (second layer). F16 (gaps first day) is an equivalent mutant, not counted.

## D. New findings
No MUST (no wrong result, no registered rule broken that I could show in the code paths tested).
SHOULD 1. engine_cli.py:150-157, 445: feed_events ignores its argument, reads events.json.gz of "the last run", never checks it against the manifest of fday (the manifest lists its sha); a missing file gives `or []` -> the manifest prints 0 filings after D when nothing was read. Fix: check sha against manifest_fday, and fail (or print "not read") if absent.
SHOULD 2. engine_cli.py:360 / part1_checks f: if the judge module omits round_companies, "store holds" = "not given" and check (f) cannot fail. The judge branch does not give it yet. Fix: when judgment counts and the key is absent, fail check (f); test it.
SHOULD 3. Untested paths of the new checks: F4, F5, F8, F9, F12, F13, F22, S3-returns (list above). Fix: add the boundary cases (odd prev count, entry day = feed day, filing on D, same-second try line, six own months, --first on a non-empty ledger, returns with a gap).
SHOULD 4. S10 untested (F14, F15): the clock is fixed in every test. Fix: a clock that advances past the limit during build_part1.
SHOULD 5. 24.19 "a run writes the no-scan manifest": no workflow step or schedule does it, and a missing no-scan folder makes the next scan refuse (gap check). Fix: a desk_scan.yml mode that runs `seal no-scan` and pushes it, or say in the as-built note that it is by hand.
SHOULD 6. engine_cli.py ledger-check on a missing or wrong --ledger prints "manifests 0, problems 0", exit 0 (I ran it); the gap check's `except Exception` (about :909) also passes silently. Fix: exit 1 when the desk folder does not exist while origin has one, and do not swallow the grid error in the workflow.
SHOULD 7. S7: CHANGES.md still holds no row for the builder's number-settling choices; 24.6 wants it before sealing. Fix: lead logs choices 1, 4, 8, 10-17, 20 with the scan day.
SHOULD 8. desk_scan.yml, failure step: after an earlier try line exists, a run that fails for another reason finds the tries dir, `git commit` has nothing to commit and exits 1 (noise only); the judge store is pushed after part 1, so a failed second push leaves part 1 sealed and the round-close time not recorded. Fix: `git diff --cached --quiet ||`; push the store first or retry.
Small: try lines are outside the hash chain (verify_append sees them only after the snapshot); scan_cmd with `prev` only when a password is set means dry runs always use the 82 minimum.
D answers: no path writes part 1 twice (has() and write_part both refuse); a half-written folder (crash between makedirs and manifest) would block the same folder locally but the CI checkout is discarded and nothing is pushed; a failed try leaves exactly one file under tries/<scan>/ (test) plus, in a real run, the closed judge round in the local store checkout (not pushed on failure); no check is switched off by an environment setting (FIRST_MIN is in code, only the test overrides it); a malformed `--earlier-try` is refused.

## What I ran
Baseline full test (307 checks, 63/63 faults). 34 single faults in a copy of desks/ via DESK_ENGINE_PKG (no-mutants mode, 5-15 s each), one workflow line removal in place (restored, git status clean). limit-day function against my hand days. ledger-check on a missing directory.
## Could not check
Real data (24.6; none opened); the workflow on GitHub (never run); the judge and feed branches (not in this copy, so check (f)'s real interface and the merge reconcile are unread); the feed's events.json.gz layout on a real run; whether the 4/5 numbers fit the real desk (97-98% per the registration).
