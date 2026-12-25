APPROVED WITH CORRECTIONS (no MUST; five SHOULD; the merge notes S6 and S11 stand)

Head read: 0cbc647 (agents/judge-1.0.1, copy at /tmp/reread_judge/repo). Smoke --no-mutants: 328 checks pass, 55 s.

A. The three key lines. Each put back alone in a copy; the smoke now fails each:
 - packs.py:309 ends.append(tenk[4]) -> "22.5 a 10-Q newer than the table: the chances are not asked ..." fails.
 - judge.py:606 decoys rounded to nearest -> "22.19 decoys = 5% of 87 ... = 5 (made 4)" and "146 ... = 8 (made 7)" fail.
 - judge_score.py:206 part1 folder without manifest -> "23.4 a part1 folder without its manifest is not sealed" fails.

B. M3, scan days. Hand work from scan_grid (nominal 15th and month-end, last trading day on or before). I also ran
   scan_grid itself on a fake calendar (weekends, US holidays) and fed its grid to the judge's functions:
   2026-08: 14th, 31st. 2026-10: 15th, 30th (31st is a Saturday). 2026-11: 13th, 30th. 2026-12: 15th, 31st.
   2027-01: 15th, 29th (31st is a Sunday). Judge returns 08-31, 10-30, 11-30, 12-31, 2027-01-29 as month-end days;
   is_month_end true for 2027-01-29 and 2026-10-30, false for 2027-01-31, 2026-10-31, 2026-08-14.
 - Clean-window test: period_days from the grid gives the 12 days 06-30, 07-15, 07-31, 08-14, 08-31, 09-15, 09-30,
   10-15, 10-30, 11-13, 11-30, 12-15; the three weekend names of 1.0.0 are gone. Return files are <ym>.json.gz with
   ym = d (triage/paths.py:8, panel.py scan_grid), so the files are found by those names.
 - Round of 2027-01-29: starts (is_month_end true). Round for 01-31 refused.
 - Carrying from 2027-02-26 looks in 02-26, 01-29, 12-31, 11-30, 10-30, 09-30. Correct folders. drift_line (judge.py:871)
   and resolve_chances (judge_score.py:70-76) use month_end() likewise.
 - Places still building a scan day from the calendar: none in desks/judge*.py, packs.py. Remaining calendar uses are
   month COUNTING (midx) and "+1 day" (scan_over 159, judge_cli _day_after 31), both right. REHEARSAL_STAND /
   T008_STAND 2026-06-30 are Tuesday month-end days, read through desk_rows, not through is_month_end.
 - Not checkable: the real cache's grid file and file names (not opened, 24.6). The engine's engine_cli is not on this
   branch, so "same rule as the engine" rests on the builder's word and the reading of scan_grid.

C. M4, empty desk sealed. Driven by script (invented panel dir, store, fake grid), store dir stays absent after each:
 - panel file missing: refused, nothing written. Panel file empty (0 bytes): refused ("cannot be read"). Panel with no
   companies: refused ("no company"). Round for 01-29 with clock 2027-01-29 12:00 UTC: refused. Scan 2027-03-31 with
   clock 2027-02-05: refused (not over; in the real grid a future day is not even a scan day). round_packs(rows=[]),
   round_packs early, rehearsal and T008 calls with no panel file: all refused.
 - Start too early then again later: covered by the builder's test and by my run of the same order; packs are built on
   the second start.
 - Remaining soft spot (SHOULD 1): only EMPTY is refused. A panel file with a few companies seals a packs.bin for good.

D. SHOULD items of the check.
 - S1 closed: judge_score.py:54-100 resolve_chances, each chance alone; test "22.17 the sales chance is scored though
   the margin chance cannot be".
 - S2 closed: judge_score.py:576-588 memory_line; tests "23.8 a memory check of 14 companies prints no correlation and
   fails" / "of 25 prints its correlation". Fault on that line caught (F13b).
 - S3 closed: (a) --today gone (judge_cli.py:55; test "cli: the caller cannot name the day"); (b) manifest required
   (judge_score.py:206); (c) LATE_DAY 2027-01-29 (judge_score.py:29), test "allowed from 2027-01-29"; (d) join =
   start and end are grid days (periods_join), report says "joined on the panel's grid". See SHOULD 2 on (c).
 - S4 partly closed: scoring_code.bin kept at the first call (judge.py:1027-1029), same/changed line printed
   (judge_score.py:463-467), tests present. But code_sha() hashes judge_score.py only (line 44); the scoring also runs
   through judge.py (month_end, scan_days) and packs.py. See SHOULD 3.
 - S5 closed: desk_judge_dry.yml:98 no tail; status.md is the whole judge_out/status.md then 40 log lines; test
   "workflow publishes the whole status text".
 - S7 closed: packs.py:345-375 excerpt_bodies + quote_found; tests "22.10 a quote that starts or ends inside a word is
   not found", "... across two excerpts", "an excerpt's heading is not report text".
 - S8 not closed (left on purpose, For the lead). S9 closed: judge_score.py:443-445, refuses before any write; test
   "(check S9)". S10 not closed (left on purpose; rehearsal decides).
 - S6 and S11 (for the merge): the engine side must (a) put desk_scan.yml and desk_judge_dry.yml in one concurrency
   group or rebase before pushing desk-judge-store, with the same DESK_JUDGE_STORE; (b) say what `round_companies`
   means in 24.21 (f) (SEC numbers with any output in <desk>/round/<scan>/out, or the packs' companies) so one line can
   be added to outputs_in_use; (c) push the judge's store right after outputs_in_use(close=True), also when the run
   fails later (an `if: always()` step), else a later try reads outputs made after the close (22.11).

E. The builder's choices.
 1 grid file, grid days after the 15th: text 24.1 "month-end scan days"; on the text's side (same reading as scan_grid).
 2 / 4 calendar months for 22.13 and 22.17: the text says "scans" ("five scans before t"). Text does not settle the
   case of a month with no scan (24.9); with a gap month the window reaches one scan fewer than "five scans". Rare;
   SHOULD 4 asks for a referee word. 3 join: 24.2 settled by the grid; fine. 5 no floor: 24.21 (a) is the engine's,
   but packs cannot be rebuilt; see SHOULD 1. 6 00:00 UTC next day: matches 22.2 ("filed before the scan day"); fine.
 7 LATE_DAY 2027-01-29: 23.4 still says 2027-01-31 (registration line 933); 24.8/24.19 say no part 1 is written from
   01-29 00:00 UTC. Not settled by 23.4's words; consistent with 24.19. SHOULD 2. 8 word edges only for \w ends: text
   says "word for word", fine. 9 S9 compares SEC numbers only: nothing in the text; fine.

F. 24 planted faults, one at a time, in 4 parallel copies (script /tmp/reread_judge/scratch/plant2.py). Caught 17 of 24:
 caught: F01 month_end_days >=15; F02 is_month_end by day of month; F03 carry window one month short; F04 drift window
 one round short; F05 scan_over ">" for ">="; F07 empty desk allowed; F08 no scan_over check in run_round; F09 end not
 checked in periods_join; F10 period_days includes end; F12 LATE_DAY 2027-01-31; F14 S9 compare off; F15, F16 quote word
 edges off; F17 excerpt heading cut; F19 scoring code sha not kept; F21 same/changed swapped; F22 closed-round check
 skipped; F13b memory_line floor lowered (my first F13 hit a different function; redone).
 NOT caught: F06 desk_rows accepts an unreadable panel (harmless: PK.desk then reads the file itself and round_packs
 refuses an empty desk; but no test shows the "cannot be read" message); F11 resolve_chances "pending" boundary one
 month late (a real gap: nothing tests the month just after the grid's last); F18 judge_cli `packs` using PK.desk
 instead of desk_rows (the cli path is untested; refusal still comes from round_packs); F20 and F24 rehearsal / T008
 reading PK.desk instead of desk_rows (same outcome in tests); F23 month_end(i) returning the next month's day when
 month i has no scan day (24.9 gap month never tested). F11 and F23 are the two that matter.

G. Texts: sha256 bbdad0ef... (judge_v1.md), b0ccd79d... (name_v1.md), 246b99e7... (system_v1.txt). Match; git diff of
   desks/briefs is empty.

H. Other.
 - judge_score.py:447-452: t008_report writes run_NN.bin ("scored once") before window_returns; if that returned None the
   run is recorded as scored with no report. t008_allowed already checks the same files, so unlikely (SHOULD 5).
 - Status line "periods 12 (joined on the panel's grid, 24.2)" is true as built: start and end are grid days, files exist.
 - No swallowed error, no store write before a check found in the changed lines. Workflow status is still passed through
   the e-mail mask. --today is gone from every desks/ caller.

SHOULD
1. judge.py round_packs (~314): refuse a desk far below the last one or a floor (e.g. under 50% of the panel's own
   count for that scan); fix: a floor from the panel (the panel file is written whole, so low risk).
2. judge_score.py:29 vs registration 23.4 (line 933 "2027-01-31"): the code follows 24.19; referee should align 23.4's text.
3. judge_score.py:44 code_sha: hash judge_score.py + judge.py + packs.py together.
4. judge.py carry_window / 22.13: gap month (24.9) counts as a scan month; referee word.
5. judge_score.py:447: write the run record after the report's returns are computed.
Tests to add: gap-month month_end (F23), pending boundary (F11).

Ran: smoke --no-mutants (baseline and 28 faulted copies), own scripts b.py (scan_grid vs judge), c.py (M4 paths).
Could not check: the real cache / panel file names, engine_cli (not on branch), full mutant run (30 min), the live workflow.
