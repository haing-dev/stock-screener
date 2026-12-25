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
