# Desk code merged: as built (branch agents/desks-merge, 2026-12-25)

The three builds merged into one branch and the seams between them closed by a builder (Opus). Nothing ran on real
data; every test uses invented data; no return of a real company was read (24.6). No registered rule, weight, form,
threshold or date was changed and no signal was added. Not yet independently checked. The judge build (judge-1.0.0)
is being read by a checker now: its findings will land on code the merge touched (listed in section 5).

## 1. What was merged (git merge --no-ff, one commit each, in this order)
| Commit | Branch | Head merged |
|---|---|---|
| 5fba999 | agents/judge-1.0.0 | aac37e7 (judgment round, judge-1.0.0) |
| b1c6489 | agents/engine-1.0.0 | e0ee169 (engine and ledger 1.0.2); one conflict, tests/run_tests.py (both blocks kept) |
| e0f7075 | agents/feed-1.3.1 | 4f311a9 (purchase feed 1.3.1, with the corrections after its check); no conflict |
CLAUDE.md is main's (not touched). The three branches' histories are kept. Seam work follows in 6877a1d..52604a3.

## 2. Seams closed (file:line at the head of this branch)
a. **24.21 (f), the judge's outputs read in full.** desks/judge.py:572-620 `outputs_in_use` returns
   `round_companies` = the companies of the round's packs for which the store holds an output IN USE at the scan for
   at least one of the four seats (22.13, carried outputs included, decoys never), counted from the store apart from
   the shape the engine reads; [] without packs. desks/engine_cli.py:460-464 counts as read every company with an
   output of ANY of the four seats (engine-1.0.2 counted the judge's seat only, so a company held only through the
   name-only shadow, which 22.16 gives every desk company, would have failed (f) wrongly); desks/engine_cli.py:298
   fails (f) when the outputs count and the module gives no count of what the store holds (engine-1.0.2 passed
   "not given"). Tests from both sides: tests/desk_judge_smoke.py:740 (G_INUSE), tests/desk_engine_smoke.py:1056-1080
   (t_checks), tests/desk_e2e_smoke.py (the store holds 90 and the engine read 90 at the first scan); planted faults
   in both smokes.
b. **DESK_JUDGE_STORE, one name and one meaning** = the folder of a checkout of branch desk-judge-store.
   desks/judge.py:225 STORE_ENV; desks/engine_cli.py:47 JUDGE_STORE_ENV; desk_scan.yml and desk_judge_dry.yml set
   it. The engine now opens the store itself with its own DESK_PASSWORD (desks/engine_cli.py:193-210); before, the
   judge read DESK_SITE_PASSWORD, which desk_scan.yml did not set, so every sealing run would have stopped. A sealing
   run refuses when the store is not checked out (an input that exists would go unread, 24.21); a dry run without
   the store or the password reads no outputs and its status says J cannot be computed.
c. **Registry, frozen_texts.** One file, desks/registry.json, `frozen_texts` = {} (not frozen; 22.21 freezes after
   the technical rehearsal). One test of "frozen": desks/judge.py:133 `frozen` (registry AND CHANGES.md hold the
   sha256 of each text as it is now) now also takes the registry as read; the engine calls it
   (desks/engine_cli.py:89 `texts_frozen`): engine-1.0.2 took any non-empty frozen_texts as frozen, even with a text
   changed since. The live round and T008 refuse unfrozen texts as built (desks/judge.py run_round, run_t008_calls);
   tests/desk_judge_smoke.py:1094-1100 checks the real registry is not frozen. Code hashes of all 118 entries
   rewritten to the merged files (they were of engine-1.0.2's files and of feed.py 1.3.0) and the pin
   (tests/desk_engine_smoke.py:47) set again; see "For the lead" 6.
d. **One implementation of sections 20 and 21.**
   - Figures: desks/figures.py:41 `company_forms` (the forms of screens/ver.py for one company) is used by the
     engine (`measures`) and by T008 (desks/judge_score.py:254 `composites`, which now calls figures.composites and
     combine.rank_x); judge_score's own form table (F_FORMS, F_MIN) is gone, and its `level_x` (desks/judge_score.py:188)
     is combine.rank_x. Same numbers as before on every input (the two versions agreed; now there is one).
   - Sales line: 21.1 says the drivers read quarter sales "as the pack's quarterly table reads them (22.3)". The
     drivers now read them through the pack's own reader, desks/secfacts.py:193 `sales_table` (desks/drivers.py:121
     `sales_reading`, :216 `SALES_QVAL`), on the cut the pack builder uses (facts_subset, 10-Q facts since 2000, filed
     before the scan day). The pilot's 2% fallback is ONE switch, desks/secfacts.py:190 `SALES_FALLBACK`, read by
     both: NOT DECIDED, see "For the lead" 1. Both paths tested (tests/desk_engine_smoke.py:252 t_sales_reading: the
     pack and the drivers read the same line with the switch on and off).
e. **How the engine reads the feed** (24.21 (d), 24.20). desks/engine_cli.py:150 `Inputs.feed`: the output for t
   counts only when the signal file and manifest_<t> exist, both name t and the same version, the signal file's
   sha256 is the manifest's, and the feed's last status is not an incomplete run of the same day.
   desks/engine_cli.py:179 `feed_events`: events.json.gz (one file for every scan) is read for the count of 24.20
   only when it is the file manifest_<t> lists; when t > D and it is not, the run refuses (the count cannot be made).
   The manifest of part 1 carries the feed's code sha256 and `feed_code_registered` (desks/engine_cli.py:605).
   Tested on feed-1.3.1's REAL output files and status: tests/desk_feed_smoke.py:2061 `e2e_engine_reads` (a full
   fake-SEC run of the feed, then the engine's reader on its out folder), and in the engine smoke (t_feed_reader).
f. **tests/run_tests.py**: desk feed smoke (with its planted faults, ~30 s), desk judge smoke with `--no-mutants`
   (comment: the planted-fault run takes about 15 minutes and stays a by-hand run), desk engine smoke (with planted
   faults, ~6 min), desk e2e smoke.
g. **Workflows.** None starts on push or schedule (workflow_dispatch only, checked in the e2e smoke). Only
   desk_scan.yml pushes branch desk-record (checked). desk_scan.yml's job and desk_judge_dry.yml share the
   concurrency group `desk-judge-store` (one writer of the store at a time; a judge round pushing between the scan's
   part-1 push and its store push would have stopped the run after part 1). Both use the secret SCREENER_PASSWORD
   only (desk_judge_dry.yml had `SCREENER_PASSWORD || PORTAL_PASSWORD`: a store sealed with another password than
   the engine opens it with). desk_scan.yml's failed-try step now also pushes the judge's store, so the round's
   close time survives a failed part-1 run and a later try reads the same outputs (22.11). Feed cache name
   desk-feed-v2- in all three that read it.

Other seams found and closed: the engine's CODE list (manifest of every part) now holds desks/secfacts.py, judge.py,
packs.py, ai.py (part 1 reads through them); the pack builder's sha256 (desks/packs.py:52) covers packs.py AND
secfacts.py (the quarterly table and the sales switch live there); the SEC client of the engine and of the judge's
SEC cache takes saved answers from SCREENER_FIXTURES when set (tests only; as screener.py does). Versions:
engine-1.0.3, judge-1.0.1, packs-1.0.1, drivers-1.0.1, figures-1.0.1 (feed-1.3.1, book, combine, ledger unchanged).

## 3. End-to-end test (tests/desk_e2e_smoke.py, ~20 s)
In a temporary copy of the code (nothing written into the repository): invented Triage cache (grid, 34 panels, return
files, facts store), the SEC fixtures of the judge smoke for 90 companies (24.21 (a) asks 82 at the first scan) with
invented balance-sheet lines, feed outputs in the layout desks/run.py writes. Through the command lines: `python -m
desks.judge_cli round` (stub model tool, texts frozen in the copy) -> engine `scan --dry` (round not closed) -> `seal
scan --first` (round closed in the store; (f) 90 held, 90 read; P1n, J7, F3 computed) -> second scan (24.20 count
of filings after D) -> `returns` (part 2) -> `ledger-check` (0 problems); then a sealing run without the store
refuses, an incomplete feed day fails check (d). The engine's clock is set by a wrapper that calls the real main()
with the arguments (the scan days lie after today). Also: the judge's desk = the engine's desk on a panel with a tie
of size, workflow settings, registry hashes. The feed itself cannot run offline through its command line: its real
output is read by the engine in tests/desk_feed_smoke.py (seam e).

## 4. Choices made in the merge (where the text is silent; plainest reading)
M1 (f) counts read over all four seats and fails without a count of the store (2a). M2 a sealing run refuses
without the store; a dry run without it reads none (2b). M3 a later incomplete feed run of the same day stands
above an earlier complete output of that day (2e). M4 events of another run: the run refuses rather than writing the
24.20 line from them (2e). M5 the registry's code hashes rewritten in place (instructed; before any part 1).
M6 SCREENER_FIXTURES honoured by the two SEC clients. M7 pack builder sha over packs.py + secfacts.py. M8 versions
bumped. M9 `DESK_JUDGE_ONLY` (env) runs only the judge planted faults whose name holds the text (while building).

## 5. For the lead (not decided here)
1. **Sales line, the pilot's 2% fallback** (desks/secfacts.py:190 SALES_FALLBACK, now True = the judge build's
   reading). With it the pack (and now the drivers) may read another sales tag whose year total agrees within 2% and,
   of all candidates, the one reaching the newest quarter-end; without it only the line of the latest fiscal year
   (the engine's choice 17). 22.3 says "Sales are the line the accounts use for the latest fiscal year"; my reading
   is that this leans to False, but the text does not say what happens when the company changes tags after that
   year, so I did not choose. Either value now gives the same line to the pack and to S1-S5 (21.1). It changes pack
   text (no pack built on real data yet; texts not frozen) and S1/S2.
2. Quarter reader tie order: sales use the pack's secfacts.qval (first three-month entry in file order); gross
   profit (S3) and capital spending (S4) use drivers.qval (sorted). They differ only when two quarter entries end
   within 6 days of the same date. Not decided by 21.5.
3. Section 2's desk has two implementations (desks/packs.py:72 desk, desks/engine_cli.py desk_rows): packs could not
   call the engine's (planted-fault copies of desks/ cannot reach tools/ from the engine's ROOT). Equal on the e2e
   panel (with a tie of size) and tested there; one implementation is a small refactor of the planted-fault setup.
4. `feed_code_registered` (feed.py sha256 of the output's manifest = registry's P1n code hash) is printed, not
   enforced. Should a scan refuse an output made by other feed code?
5. M3 and M4 above (feed completeness and events) are readings of 24.21 (d) / 24.20: confirm.
6. The engine's design says registry entries are never edited (a later code change shows as
   registry_code_mismatch); on the brief's instruction all 118 code hashes were rewritten to the merged files. From
   the first sealed part 1 on, the registry should be append-only as the engine's note says. Any edit of
   desks/engine_cli.py, figures.py, drivers.py or feed.py after this commit shows up as a mismatch: rewrite the hashes
   and the pin once more right before the first scan, after the judge check's corrections.
7. The dry workflow (desk_scan_dry.yml) has no store and no password, so a dry status never shows J (says "no
   judgment outputs"). Giving it both would let a dry run read the round (close=False keeps it open).
8. Feed check items for a referee are unchanged (CHECK_FEED_1.3.1 S1, S2, S4); the corrections 1a03601..4f311a9 are
   not yet re-read by the feed's checker.
9. The judge check's findings: code the merge touched in the judge build: desks/judge.py (frozen, open_store/
   STORE_ENV, outputs_in_use round_companies), desks/judge_score.py (composites, level_x), desks/secfacts.py
   (sales_table, quarters, client fixtures), desks/packs.py (code_sha). Apply them on this branch.
10. The feed's output for the first scan comes from desk_feed_dry.yml (named a rehearsal) through the Actions cache
    desk-feed-v2- (scoped to the branch, deleted after 7 days unused: OPEN-L); desk_scan.yml restores it read-only.
11. CHANGES.md rows for the builders' number-settling choices: draft /tmp/merge_build/CHANGES_ROWS_DRAFT.md (not
    pasted); rows marked [OPEN] wait for items 1 and 8.

## 6. Tests (at the head of this branch)
- tests/desk_engine_smoke.py: 335 checks with 71 of 71 planted faults (258 without), ~6 min.
- tests/desk_feed_smoke.py: 27,308 checks; planted faults feed 70/70, sec13f 54/54, ids 83/83, run 51/51; ~30 s.
- tests/desk_judge_smoke.py: 299 group checks; planted faults by hand: secfacts 5/5, packs 16/16, ai 11/11, judge
  25/25, judge_score 14/14, judge_cli 1/1 (72 of 72), ~17 min.
- tests/desk_e2e_smoke.py: 38 checks, ~20 s.
- tests/run_tests.py (full): every block passes except the known gm_sources_smoke T6 (1 FAILED); the four desk
  blocks pass.

## 7. sha256 at the head of this branch
| File | sha256 |
|---|---|
| desks/__init__.py | 2c1f2b0b4aca4e329cfcf55404c3d74d1cc9a6fef5888e2821fe8b5428958c19 |
| desks/ai.py | b5c0d9337bdb27da3f5daff3e80e4b38c226ddd0e0329a1335e807b0dcbd3668 |
| desks/book.py | 0f4123c4a51e8a144e78e9d5ea4c35aca67295e10e947ddb5138c2684ae915c1 |
| desks/combine.py | 47cb74954fb83b165713ccb53a988fb0ce6e4d23ba40209f77b0e412333b084b |
| desks/diag.py | be8e6c19f3d14e7ca9f3c7133bb8b164e4615dcd7df0b71a27d6a1a6f7745836 |
| desks/drivers.py | c69b37ab78cfdbd421daeb1c1c9205d3b054423bbd13034b1987bd830ad6ea8b |
| desks/engine_cli.py | 3c5f22699c00b95526e67f9cd8ac91a43ceda5552ac0155986c075292040d548 |
| desks/feed.py | 782310f2a6c3892ac9248f50014098a28d5fa4f69445221ccdc3b6d140559b05 |
| desks/figures.py | 60149c1bd615952eda77fbef30255ac0bb6678bca3ec49276cc6c870dcbafce7 |
| desks/ids.py | f7c017f94fd80cea0e6d34627139d6cdb168dea901f2be51624303749b93d93a |
| desks/judge.py | 2309f7766032f4b44f74d6f6c02af1f5a56586edd0d3f6b467b9d7ad59fa8345 |
| desks/judge_cli.py | b2727abede18a66a8491a761d1ff49913c0d8b573692317e94b4f456977f84b1 |
| desks/judge_score.py | 55f0499f8453a83dc3ac5b81665b43a51456bcd3b474fe1af3660838cf5e97fe |
| desks/ledger.py | 5b0c6eb4a8b31a44ba327c87f76c58f6b885f00e1f99b225bf8ed30249c03bdf |
| desks/packs.py | b61a4940ebbf05f50415faecd3b151c83602c696435f2260d5d02ae8176a86bb |
| desks/run.py | f849bfc3b0c989ac63b2b93cb185155a8360122f9e50c50014f48e8547674926 |
| desks/sec13f.py | a72ea4555cd3fad83f6c3ff7e23f003d5a1899ea8d1651f760de9e0059e1e717 |
| desks/secfacts.py | 0e16fb8e25473234fabc037c1c55ef2d24bb16db3ab4389d8e5228dcda6eff30 |
| desks/registry.json | 9c71b1eee409e7b64a64dd1c6b924b0a6d25a6cd3536968ae77ed76061c6e31e |

## Round 2 (2026-12-25, after the lead's answers /tmp/merge_build/ROUND2.md and ROUND2_ADDENDUM.md)
Head of round 1: 91f605d. Merged in this round: main 43380f8 (re-read of engine-1.0.2, check of judge-1.0.0, feed
spec 13.13-13.17), agents/judge-1.0.1 0cbc647 (merge 39f8e36; conflicts desks/packs.py version line and the judge
smoke's planted-fault list, both sides kept), agents/feed-1.3.2 513f9a8 (merge commit after 39f8e36; conflict the
feed smoke's case lists, both sides kept). Versions: engine-1.0.4, judge-1.0.2 (judge.py, judge_score.py), packs-1.0.3,
drivers-1.0.2, feed-1.3.2; new modules members-1.0.0, days-1.0.0; figures, book, combine, ledger unchanged.

### A. The lead's answers, as built
1. Sales line = the latest fiscal year's line only (desks/secfacts.py:234 `sales_table`; the switch and the 2% fallback
   are gone). The drivers read it (desks/drivers.py:98 `sales_reading`).
2. One reader of lines (desks/secfacts.py:166 `line_from`, :203 `at`, :209 `qval`; desks/drivers.py:74-96 call them):
   filed last for the same key (21.1); of entries within 6 days, nearest, then filed last (lead's choice). Builder's
   completion for a quarter made by difference: cumulative figures from the shortest, then nearest, then filed last;
   the figure taken off: start nearest, then a quarter (91 days) nearest, then filed last.
   NUMBERS THAT CHANGE against the earlier builds, every case in the tests: (i) tests/desk_engine_smoke.py
   t_sales_reading, a second tag agreeing within 2% that reaches a newer quarter: the judge build read it (q =
   2026-09-30), now q = 2026-06-30 on Revenues (the engine build agreed with now); (ii) two quarter entries equally
   near (09-28 and 10-02): both builds 1.0, now 2.0 (filed last); (iii) two balance-sheet values equally near: the
   engine build 5.0 (the earlier date), now 7.0 (filed last); (iv) an 8-K sales figure: the engine build's four
   quarters of sales read it from the raw file (S4 moves), now the pack's line (S4 as without it). No other test's
   number changed (engine, judge, feed and e2e smokes passed with their earlier expected values).
3. Section 2 membership in one module, desks/members.py `rows` (used by desks/packs.py:73 desk and
   desks/engine_cli.py:356 desk_rows); it finds tools/ through qs, so the planted-fault copies of desks/ need no other
   setup. The judge's planted fault "desk price floor 4" moved to members.py (two faults there; one in the engine).
4. `python -m desks.engine_cli registry-check` (desks/engine_cli.py:103 `registry_mismatch`, :985): exit 1 when any
   code hash differs; desk_scan.yml runs it before sealing, desk_scan_dry.yml prints it without stopping. The manifest
   line `feed_code_registered` stays; the engine refuses nothing.
5. M3, M4 confirmed (no change).
6. Registry hashes and the pin written at the end (bee91d9, pin 2a769618...); `registry-check` prints 0.
7. desk_scan_dry.yml clones desk-judge-store read only and gives DESK_SITE_PASSWORD; the engine opens the store with
   DESK_SITE_PASSWORD or DESK_PASSWORD (desks/engine_cli.py:205), close=False.

### B. Findings closed
8. Re-read of engine-1.0.2: SHOULD 1-2 were closed in round 1; SHOULD 3-4: tests/desk_engine_smoke.py t_reread (odd
   last count, entry day = feed day, t after D with filings on and after D, a try line not overwritten, six own
   months, the tool form, --first on folders, a period file missing in part 2, returns with a month gap, a clock that
   moves past the limit or past day 10 while the scan is computed); a planted-fault copy for each of its 12 uncaught
   faults (F4, F5, F7, F8, F9, F12, F13, F14, F15, F22, S3-returns, S12-tool), all caught. SHOULD 5: desk_scan.yml
   input mode=no-scan (`seal no-scan`, verify, ledger-check, push); test: after the record of a scan not made, the
   next scan is not refused by the gap check. SHOULD 6: ledger-check exits 1 on a missing folder, a ledger without the
   desk (unless --empty-ok, given by the workflow for a first scan only) and an unreadable grid (unless --no-grid)
   (desks/engine_cli.py:954); two planted faults. SHOULD 8: the failed-try step commits no empty try; the store is
   pushed before part 1. SHOULD 7 is the lead's (CHANGES rows, draft).
9. Judge check S6: both workflows rebase the store onto origin before pushing (a store file is written once), plus
   the shared concurrency group of round 1. S11: round_companies (round 1) and the store's close pushed also on a
   failed try (round 1), now before part 1 in a successful run.
10. Scan days: desks/days.py (read_grid, month_end_scans, is_month_end) is the one function: desks/engine_cli.py:329
   and Inputs.grid, desks/judge.py:116, :125, :149. The engine sets the judge's GRID_FILE / PANEL_DIR to its own before
   reading the outputs in use (:224). tests/desk_e2e_smoke.py t_scan_days: a grid made by triage/panel.py scan_grid;
   2026-12-31, 2027-01-29, 2026-10-30 month-end and 2026-08-14, 2026-11-13 mid-month for the engine and the judge alike;
   2027-01-31 a scan day for neither.
Addendum: desks/judge_score.py:32 LATE_DAY = "2027-01-31" (23.4's words; the branch had 2027-01-29); tests on 29, 30
   and 31 January and a check that 24.19's limit of the first scan stays 2027-01-29; two planted faults.
Also found and fixed: the engine's CODE list (manifest of every part) had lost screens/ver.py and screens/base.py in
   round 1 (my comment swallowed them); now listed, with desks/members.py and desks/days.py; tested in the e2e smoke.

### C. Merges
judge-1.0.1's "For the merge" items are closed by 9 and 10. feed-1.3.2's real output re-read by the engine
   (tests/desk_feed_smoke.py e2e_engine_reads, on feed-1.3.2's run): passes; the engine reads the status's `complete`
   flag, not the message wording.

### Choices made in round 2
M10 members order and SEC numbers without leading zeros; M11 ledger-check problems (missing folder, desk, grid);
M12 the engine hands the judge its grid file and panel folder; M13 the store pushed first and rebased; mode no-scan;
the completion of answer 2 for quarters made by difference (above); test clocks for the judge CLI in the e2e smoke.

### For the lead
1. desks/run.py keeps its own desk count for the feed's STATUS (panel_and_desk); it touches no signal. Not moved to
   desks/members.py (feed code under its own registered spec).
2. feed-1.3.2's "For the lead" (a: the ruling's item 4 case (f) vs 13.14) and judge-1.0.1's S8 and S10 stand as
   their builders wrote them.
3. The CHANGES draft (/tmp/merge_build/CHANGES_ROWS_DRAFT.md) has no row marked [OPEN]; CHANGES.md's running count is
   2 on main: paste with the count in force.
4. Re-pin the registry once more if any desks/ code changes before the first scan (registry-check will say so).

### Counts (round 2)
- tests/desk_engine_smoke.py: 387 checks, planted faults 89 of 89 (one anchor fixed and that fault re-run alone).
- tests/desk_feed_smoke.py: 51,625 checks; planted faults feed 70/70, sec13f 79/79, ids 99/99, run 56/56.
- tests/desk_judge_smoke.py: 337 group checks; planted-fault run: see the hand-back.
- tests/desk_e2e_smoke.py: 45 checks.
- tests/run_tests.py (full): every block passes except the known gm_sources_smoke T6 (1 FAILED); the four desk blocks pass.

### sha256 at the end of round 2
| File | sha256 |
|---|---|
| desks/__init__.py | 2c1f2b0b4aca4e329cfcf55404c3d74d1cc9a6fef5888e2821fe8b5428958c19 |
| desks/ai.py | b5c0d9337bdb27da3f5daff3e80e4b38c226ddd0e0329a1335e807b0dcbd3668 |
| desks/book.py | 0f4123c4a51e8a144e78e9d5ea4c35aca67295e10e947ddb5138c2684ae915c1 |
| desks/combine.py | 47cb74954fb83b165713ccb53a988fb0ce6e4d23ba40209f77b0e412333b084b |
| desks/days.py | 09c5944053378368e044fd141bdf521d5f565f535f2d7d1ea844a67d4aaa914c |
| desks/diag.py | be8e6c19f3d14e7ca9f3c7133bb8b164e4615dcd7df0b71a27d6a1a6f7745836 |
| desks/drivers.py | 23d52878e42a6ff4f846441e7ab5546ec92ffa2bfe73b8879cee8db9845309a5 |
| desks/engine_cli.py | 72c8bd09cf5d0d0185e8113c330dd049a9787f64a53eccf5722ef9e84632fe8a |
| desks/feed.py | 630b96c6dfe538c5beef75100198f87e9f965af9c6faffad993632bc0933e9df |
| desks/figures.py | 60149c1bd615952eda77fbef30255ac0bb6678bca3ec49276cc6c870dcbafce7 |
| desks/ids.py | 76477af9be992dab3c3d7a24d6b4afbcf549ed8fe3486c314de092e224bf90fe |
| desks/judge.py | e6730d4fbc9a74ce4b6bc2139ce398ceee2e3f86b5af16f6289b346f6a5a9d85 |
| desks/judge_cli.py | 4cac60d218569e1c498e2d94b88d44ae8a275424c8590a0a11c44da2f608a965 |
| desks/judge_score.py | 16a07cd2f613fc502122b8c528b9f5d65fd39151cd9ef8a475d52546e847afef |
| desks/ledger.py | 5b0c6eb4a8b31a44ba327c87f76c58f6b885f00e1f99b225bf8ed30249c03bdf |
| desks/members.py | 830edb790fbef42be09cc64f3e3e8c94bb040df551b2dba52317c9bf62d7fc3f |
| desks/packs.py | 3d63b9ac780703a5a61c5d74d924a449ddbe8cd523cb48bdfea279ffdfc5c184 |
| desks/run.py | e2093fd4d4e95dca4da655a7ed9cc896c2a06c0fa306f7a4eec341632e314abc |
| desks/sec13f.py | 16f32a263679d7d4c17e16e26a1d17e754dd8753323d4f4480340af15a9aa5e9 |
| desks/secfacts.py | 34b447d22fda2aaa9b0f311e037eba5db7a4bb026d8de5d94af75867b8ec50c6 |
| desks/registry.json | 6854c7729ae28b0216dd712f48e2eb626cc206132f5306ad540638ab5dc98405 |

## Round 3 (2026-12-26, /tmp/merge_build/ROUND3.md: re-read of judge-1.0.1 and re-read of the merge)
Merged: agents/judge-1.0.1 9bb13ea (two lines of its note; merge ac8ef26). Versions: judge-1.0.3 (judge.py,
judge_score.py), members-1.0.1; engine stays engine-1.0.4 (changed code inside it; the lead's version rule for this
round named no new number: say so if one is wanted); feed-1.3.2 unchanged.

### Part A (re-read of judge-1.0.1)
1. SHOULD 1: desks/judge.py:317 `packs_floor`, called in round_packs for rounds only: first round 82 (24.21 (a)'s
   number; desks/members.py FIRST_MIN, the one dict the engine's check reads too), a later round half of the packs of
   the latest round before (rounded up, from the store); below it nothing is written. The lead's choice (CHANGES
   draft). Test tests/desk_judge_smoke.py g_floor (20 of 44 refused, the whole file builds; 21 of 44 refused at the
   next round, 22 pass; the rehearsal is not floored); two planted faults.
2. SHOULD 3: desks/judge_score.py:44 SCORING_FILES / :48 code_sha over judge_score, judge, packs, secfacts, figures,
   combine, members, days. Tests (the list; the hash taken over every file); planted fault.
3. SHOULD 5: the scored-once record is written at the end with the report (desks/judge_score.py:571); a failure
   before writes nothing. Test with an invented failure; planted fault.
4. F11 and F23: tests/desk_judge_smoke.py g_gapmonth (a grid without March 2027 and ending in June 2027): no month-end
   day for the gap month, never the next month's; the seventh scan in the month after the grid's last is "pending",
   all seven on file and nothing found "unresolved"; one planted fault each. F06, F18, F20 and F24 fall away: the
   desk now has ONE implementation (desks/members.py, round 2), which packs, the CLI, the rehearsal and T008 all read.
5. Merged (above). 6. Not changed: SHOULD 4, see "Open for a referee". SHOULD 2 done in round 2 (LATE_DAY 2027-01-31).

### Part B (re-read of the merge)
8. S1: desk_scan.yml part 2 skips only at the first scan (first=yes); any other failure fails the run; input
   mode=part2 runs part 2 alone (seal and part-1 push run only with mode=scan). The failed-try step pushes try lines
   only (any other change stops it).
9. S2: desks/engine_cli.py:220: a sealing run refuses when the judgment module cannot be imported; a dry run goes on
   and its status says so (Inputs.judge_note). Test, planted fault.
10. S3: tests/desk_engine_smoke.py t_round3: at() and qval() (three-month and cumulative) 6 days in, 7 out;
    year_before 10 days in, 12 out; planted faults G19, H1, H2.
11. S4: a text check that --empty-ok stands only in the first=yes branch of the first ledger check.
12. S5: judge_cli `close` removed; tests that no command line closes a round and that judge_cli never calls
    close_round; planted fault (a close command put back).
13. S6: desks/registry.json `code_files` = sha256 of 18 desks files (ai, book, combine, days, drivers, engine_cli, feed,
    figures, ids, judge, judge_cli, judge_score, ledger, members, packs, run, sec13f, secfacts); registry-check compares
    them with the entries (desks/engine_cli.py:110). Test, planted fault. (diag.py, the feed's reading aid, is not listed.)
14. S7: REPO_URL only in the steps that clone or push, secrets only in their steps (checked); seal, returns and
    restate refuse when SCREENER_FIXTURES is set (desks/engine_cli.py:1019; tests in the engine and e2e smokes; the e2e
    wrapper now hands the saved SEC answers to the engine itself); planted fault.
15. S8: a dry run reads the last scan's count from the ledger's clear manifest (desks/engine_cli.py:730; desk_scan_dry.yml
    clones desk-record read only into DESK_LEDGER_DIR); a failed store rebase is aborted and nothing is pushed (the
    sealing push step then fails, the failed-try step goes on to the try line); the header says one sealing run at a
    time and why. Remark on (f): `held` (round_companies) and `read` both come from one result of outputs_in_use, so
    check (f) catches a company dropped between the judge's result and the engine (a desk mismatch, a seat not read),
    not a fault inside the judge's own `in_use`; that one is tested in the judge smoke (G_CARRY, G_INUSE).

### Open for a referee
- Re-read of judge-1.0.1, SHOULD 4: carrying (22.13) and the drift window count calendar months where 22.13 says
  "scans"; they differ only after a month without a scan (24.9). Not changed.

### For the lead
- The engine's version string stays engine-1.0.4 though its file changed in round 3.
- The re-reader's W7 is a workflow edit: the text check catches it; the engine's planted-fault runner mutates desks
  files only, so it has no planted copy.

### Counts (round 3)
- tests/desk_engine_smoke.py: 410 checks, planted faults 96 of 96.
- tests/desk_feed_smoke.py: 51,625 checks; feed 70/70, sec13f 79/79, ids 99/99, run 56/56.
- tests/desk_judge_smoke.py: 352 group checks; planted faults 99 of 99 (secfacts 5, packs 18, members 2, ai 11,
  judge 35, judge_score 25, judge_cli 3).
- tests/desk_e2e_smoke.py: 47 checks.
- tests/run_tests.py (full): every block passes except the known gm_sources_smoke T6 (1 FAILED); the four desk blocks pass.

### sha256 at the end of round 3
| File | sha256 |
|---|---|
| desks/__init__.py | 2c1f2b0b4aca4e329cfcf55404c3d74d1cc9a6fef5888e2821fe8b5428958c19 |
| desks/ai.py | b5c0d9337bdb27da3f5daff3e80e4b38c226ddd0e0329a1335e807b0dcbd3668 |
| desks/book.py | 0f4123c4a51e8a144e78e9d5ea4c35aca67295e10e947ddb5138c2684ae915c1 |
| desks/combine.py | 47cb74954fb83b165713ccb53a988fb0ce6e4d23ba40209f77b0e412333b084b |
| desks/days.py | 09c5944053378368e044fd141bdf521d5f565f535f2d7d1ea844a67d4aaa914c |
| desks/diag.py | be8e6c19f3d14e7ca9f3c7133bb8b164e4615dcd7df0b71a27d6a1a6f7745836 |
| desks/drivers.py | 23d52878e42a6ff4f846441e7ab5546ec92ffa2bfe73b8879cee8db9845309a5 |
| desks/engine_cli.py | 84e9fa7ba81096bc895c6ce898c11dd5ca32d737a9bf6ef1c8c136dc7913f33f |
| desks/feed.py | 630b96c6dfe538c5beef75100198f87e9f965af9c6faffad993632bc0933e9df |
| desks/figures.py | 60149c1bd615952eda77fbef30255ac0bb6678bca3ec49276cc6c870dcbafce7 |
| desks/ids.py | 76477af9be992dab3c3d7a24d6b4afbcf549ed8fe3486c314de092e224bf90fe |
| desks/judge.py | b2c505d0cc5f8ea16dd5b40385721be6a4c15c8caa5bba7c3768e3fa008f5b2c |
| desks/judge_cli.py | 4450058e102208c808ec1203ff63a5c5066b995edb19dc5a37c38befb50a9616 |
| desks/judge_score.py | a338831ef80e75212ff4197010cc3f97c9e5c10d122616d142fb4672a131c8fd |
| desks/ledger.py | 5b0c6eb4a8b31a44ba327c87f76c58f6b885f00e1f99b225bf8ed30249c03bdf |
| desks/members.py | 05d755bddd268ddda900471392892ace4957c35c72f47febf963a776efd8487b |
| desks/packs.py | 3d63b9ac780703a5a61c5d74d924a449ddbe8cd523cb48bdfea279ffdfc5c184 |
| desks/run.py | e2093fd4d4e95dca4da655a7ed9cc896c2a06c0fa306f7a4eec341632e314abc |
| desks/sec13f.py | 16f32a263679d7d4c17e16e26a1d17e754dd8753323d4f4480340af15a9aa5e9 |
| desks/secfacts.py | 34b447d22fda2aaa9b0f311e037eba5db7a4bb026d8de5d94af75867b8ec50c6 |
| desks/registry.json | 7a26a8be78bd121fd38ad82a5e34fc13940ae8e3f8cb574a42966629b131297d |
