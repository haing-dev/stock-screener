APPROVED WITH CORRECTIONS

Re-read of feed-1.3.2 (branch agents/feed-1.3.2, head cc0b1b5), diff 1a03601..cc0b1b5. No MUST. Eight SHOULD items. Nothing was run on real data; invented filings only (24.6).

## A. S5, S6, S7 of CHECK_FEED_1.3.1
- S6 CLOSED. desks/ids.py:239-262 `shape_ok` + `pick`; resolve_figi:412-415 refuses "not an object". Tests: ic_131c_control, ic_post_reasons (shapes); mutants P09, P10 (mine) caught.
- S5 CLOSED, with two gaps (see E). Name of one/two characters, other-row-of-filing, names as filed from EDGAR, old match refused/no company, 2% bound with 1,300+ listed (e2e_132_bounds), window ends (R47/R48/R50), real path to the limit (e2e_132_modes, e2e_131_faults): all have a test and a mutant. `panel_and_desk` default path: r_131c_panel_default.
- S7 CLOSED. The gaps N12, N08, N21, N28, E08, E11, U02 now have mutants S35-S39, S36, R50 etc. (sec13f.py:2697-2704 of the smoke test, run.py R47-R50).

## B. Items 13-17 against the code
- 13(a): agrees. sec13f.py:246 folder_names (object, directory.item non-empty list, each entry an object with a non-empty text name), :274 "index not readable", :284-286 period test, :288 UNREADABLE only after index + cover page with a period. One edge: an empty body (b"") counts as "index unreachable", not "not readable" (:272); harmless.
- 13(b): agrees. fault_record = any stored record without a table (sec13f.py:316); run.py:245-253 counts those filed in (d_end, scan]; message at run.py:252.
- 13(c): agrees. sec13f.py:359-368: one try per filing per run (`tried`), table replaces, failure/no table leaves the record, no `_fails` entry, no outage count, skipped after the deadline without counting as "still to read". A filing stored this run is not tried again in the same run (:384).
- 13(d): unchanged code, agrees.
- 14: agrees (ids.py:339-366). Company name by the line's company number; no request when it passes; guarded line appended, final; failing or company absent from ticker file -> stays due, asked again; ticker file unreachable -> resolve_figi not called, run incomplete ("CUSIPs still to look up"; t_transition). Departure: none.
- 15(a)-(d): agrees. name_guard ids.py:83 (any name as filed or OpenFIGI's; no-word names left out; no refusal when no comparison possible). "Decided once per pass": see D(c).
- 16: agrees. Status lines in run.py:369-390; keys edgar_faults_reason/noreason, edgar_retried, edgar_retry_table, old_matches, name_guard_stock. The old-match line prints at every run (zeros too): more than the text asks, harmless.
- 17: no code needed.

## C. Ruling section 5, items 4 and 5
Item 4 tests all exist: sc_132a_index (15 shapes incl. t_index's six, page for cover page, no period), sc_132b_retry (kinds, one try, replace, leave, none after budget), e2e_132_modes (html, jsonobj, nocover, raise, page, broken table, real folder without table; incomplete over limit, complete at next healthy run), e2e_132_bounds (25/26, 2% with 1,340+), e2e_132_transition (cases c, d, e with 0 requests; f and guard failure asked again; ticker file unreachable), e2e_131_guard (second run 0 requests).
Item 5 planted-fault copies all exist: S30, S31 (limit), S40, S41 (nine kinds), S22 (no retry), S42, S43, S48, S50, I80, I82, I83, I84, I85; pins I91, I92, I53 stay. All fail the test (smoke: feed 70/70, sec13f 78/78, ids 96/96, run 56/56).
Note: the ruling contradicts itself on case (f) (item 4 first says f leaves X its company, then says a company that left the ticker file is asked again). Build and text 14 agree: asked again, X loses company and signals (t_transition (f): differs for 1 company). Not a fault; the ruling's wording should be corrected.

## D. Builder's choices and points (a)-(d)
Settled by the text and built on its side: 1 (13(a) "with a name"), 2 (period of report), 3 (no XML/cover page = "no cover page", not "folder read, no table": 13(a) says that record needs index + cover page), 4 (page in place of table with valid cover page = no-table record; 13(a) allows), 5 (once a run), 8, 9 (leading zeros), 11, 13. Not settled by the text: 6, 7, 10, 12; all harmless except as below.
- (a) transition, company left the SEC ticker file: build asks again (ids.py:355, `k in cname` false -> due). Text 14 says asked again. Build = text. Ruling task list item 4 text conflicts; text wins.
- (c)/choice 12 vs 15(d): CONFIRMED by reading (not run): guard_old runs at every resolve_figi call. An old match that failed the own-line guard in pass 1 and was not sent (stop or budget) is re-guarded in pass 2 with more names as filed and can pass with no request (run.old popped, ids.py:360). If it was asked in pass 1 it is not due in pass 2, so "decided once" holds there. Effect: only on a run that stopped; a match stays that was valid in 1.3.0. SHOULD S1: guard only in the first call, or state the reading in 13.14/15(d).
- Choice 10: another row's name CAN change the answer. Run: company 5 with rows (X, "ZETA WIDGETS") first and (AAPL, "ACME HOLDINGS INC") second: old line AAPL "ACME HOLDINGS" fails; with the rows swapped it passes. ids.py:343-344. In SEC files the name is the same for one company number, so the real effect is probably nil. SHOULD S2: pass when any row of that company number shares a word (or use the line's own ticker row, which 13.14 does not allow). Mutant P18 (last row wins) is not caught.
- Choice 3 vs 13(a): consistent. Side effect (builder's point d): a folder with no XML waits three days; counts in the limit with its reason word.

## E. My planted faults (22, one at a time on a copy; run in parallel)
Caught 18: P01 empty name accepted, P02 `per is None`, P03/P14 reason counts swapped, P04 scan day left out, P07 id type lost on guarded line, P08 other-company count, P09/P10 shape rules, P12 asked-again company overwritten, P13 no-answer-yet, P15 stats swapped, P16 deadline, P17 guarded line date, P19 denominator = read now, P20 retried table not counted as read, P21 missing company not noted, P22 guarded line without name.
NOT caught (4): P05 skip of guarded lines dropped (equivalent: guarded lines are never due), P06 `run.old.pop` removed after a pass in the second pass (status count "asked again" stays too high), P11 refused identifiers no longer skipped in guard_old, P18 last row's name wins.
SHOULD S3: add one test of the second pass (old match failing in pass 1, unsent, passing in pass 2): it pins D(c), P06 and P11 together. SHOULD S4: a test with two rows of one company number and different names pins choice 10 (P18).

## F. Earlier evidence scripts (adapted to this copy, scratch in /tmp/reread_feed/scratch)
- t_index.py: eight shapes that arrive but are no folder index -> "index not readable"; cover page only -> "cover page unreachable"; no xml -> "no cover page".
- t_table.py: a page or non-XML for cover page -> "cover page not readable" (all three cases; none stored as no table).
- g_edgar_e2e.py (30 / 25 / 26 managers) and g2.py: folders dead or reading raises for 5 days -> incomplete ("stored without a table: 31 of 48 listed"); healthy again -> complete, 45 read, 34 signals; 25 of 43 -> 26 stored incomplete, 27 of 44 incomplete (the world's own one no-table filing counts).
- t_transition.py (corrected): c, d, e: 0 requests, X keeps company and signals, differs for 0; f: X asked again, no company, differs for 1; second run asks 0; ticker file unreachable -> incomplete.

## G. desks/feed.py
`git diff 1a03601 cc0b1b5 -- desks/feed.py`: one line, VERSION feed-1.3.1 -> feed-1.3.2. Nothing else.

## H. Other
- SHOULD S5: retries run before first-time reads in list order, each costing up to three requests per record per run. With hundreds of stored records during a long outage they can use the budget and leave new filings "still to read" (incomplete, no wrong result). Fix: retries after first-time reads, or a cap per run.
- SHOULD S6: ids.old_counts "same company" compares cik text exactly (ids.py `b[c] == run.old[c]`); old line's cik and the ticker file's cik come from the same file, so equal in practice; use _cik() on both to be safe.
- SHOULD S7: real 13F-HR filings whose own folder holds no table (combination reports) become no-table records that count in the limit and are retried at every run for ever; with more than 25 and 2% this makes a scan incomplete. Item 17 foresees it; read the first real run's "without reason word" line (should be near 0).
- SHOULD S8: the ruling's section 5 item 4 wording on case (f) (see C) should be corrected so the record and the code agree.
- No error swallowed that was not before (`_read` catches everything and stores "read error"); no record counted twice (`tried`); no retry without an end (one a record a run, deadline bound); status lines state only what the run did.

## Ran
tests/desk_feed_smoke.py on the head (OK, 49,355 checks, 48 s); the five evidence scripts; 22 planted faults; one direct guard_old trial. Could not check: the real EDGAR reader on real filings, the engine branch's reads of the feed's keys (not in this clone), the second-pass case D(c) by running (read only).
