# Judgment round of the desks: as built (judge-1.0.0, 2026-12-25)

Built from SYSTEM_REGISTRATION_v1.md sections 22 and 23 (context 2, 4, 5, 6, 9, 17.1, 17.2, 17.4, 17.5, 24.1-24.7) by
an Opus builder, from build_briefs/BRIEF_JUDGE_1.0.0.md. Not yet checked by a checker of another model. Nothing has
run against real data or a real model. The sha256 of each file is in the hand-back of the builder and is printed by
`sha256sum` on the commit; every manifest line that needs it (pack builder, scoring code) is printed at run time.

## Files
| File | What |
|---|---|
| desks/secfacts.py | the SEC's company-facts (stored in the shape of qs.extract.facts_subset, 10-Q facts since 2000) and submissions files of a company, in a cache folder; the cut 'filed before the scan day' (qs.pit.facts_as_of, strict); the name on the scan day (formerNames); filed documents; three-month quarters (durations, qval, year_before, quarters copied from the pilot) |
| desks/packs.py | the desk of section 2 from the Triage panel; packs of 22.2-22.6 (full, figures, name), the three lines of 22.5, the plain character table, sha256 identity; the text reader (pilot's, with R1-R3); decoy text (22.19); the quote check (22.10); the sha256 orders of 22.11, 22.12, 22.19, 22.21 |
| desks/ai.py | one tool-less run of the command line tool (22.8) and the validity rules of 22.9; binary $DESK_CLAUDE_BIN |
| desks/judge.py | the sealed append-only store; a round (22.11-22.16, 22.18, 22.19, 22.22, 22.23); carrying; close; decoys and their readings; drift; rehearsal (22.21); T008 calls (23.3); `outputs_in_use(desk, scan)` |
| desks/judge_score.py | outcomes of 22.17 (business chances; six-month returns filled as 24.3); the T008 report (23.4-23.9) |
| desks/judge_cli.py | `python -m desks.judge_cli packs|rehearsal|round|status|t008|score-t008|close` |
| .github/workflows/desk_judge_dry.yml | by hand only; Triage cache read only; own cache desk-judge-v1-; pinned tool 2.1.353; store pushed to desk-judge-store (never forced); counts-only status to desk-judge-dry |
| tests/desk_judge_smoke.py, tests/desk_judge_stub_claude.py | invented companies, filings, facts and returns; stub tool; checks named by paragraph; planted-fault copies of each module |

## How to run
- Rehearsal: `gh workflow run desk_judge_dry.yml --ref main -f step=rehearsal`, then
  `git fetch origin desk-judge-dry && git show origin/desk-judge-dry:status.md`.
- Freeze the texts (22.21): add `"frozen_texts": {"judge_v1.md": sha, "name_v1.md": sha, "system_v1.txt": sha}` to
  desks/registry.json and the three sha256 to newsys/CHANGES.md. Round and T008 refuse until both hold.
- T008 calls: step=t008 (two runs under the cap of 400). Scoring: step=score-t008 (refused before part 1 of 2026-12-31
  is on desk-record or 2027-01-31 has come; made once, a repeat needs `--repeat REASON`, kept in the store).
- A live round: step=round, scan=YYYY-MM-DD (month-end); repeat until the status shows no calls left; the engine's
  part-1 run calls `desks.judge.outputs_in_use("hardtech", scan)`, which closes the round.
- Secrets: CLAUDE_CODE_OAUTH_TOKEN, SEC_USER_AGENT, SCREENER_PASSWORD (else PORTAL_PASSWORD) as DESK_SITE_PASSWORD.
- Tests: `python3 tests/desk_judge_smoke.py` (about 12 minutes with the planted faults; `--no-mutants` for the groups).

## Choices (where the rule is silent)
1. Pack layout: header `# NAME (TICKER)` + `Industry group: GROUP.`; headings `## Figures as filed (US$ million)`,
   `### Annual`, `### Quarterly`, `### Other`, `## Report excerpts`, excerpt headings `### Business (opening), 10-K,
   period ended D`. Ticker missing: "n/a". Industry group = the label of the ZLA range of the panel's SIC code.
2. Desk rule: section 2 as written (no ticker needed, unlike the pilot); price >= $5, $2m a day, market value known.
3. "Filed in the 460 days before the scan day" = scan - 460 days <= filed < scan; form "10-K" only (no 10-K/A, 10-KT).
   The 10-Q: form "10-Q" filed after that 10-K and before the scan day.
4. Name on the scan day: a former name whose period holds the day (from <= day < to), else the current name.
5. 'Newest quarter' = the newest of the six-quarter table; accounts without any quarter: "none".
6. A report whose period end is unknown counts as newer than the table (chances not asked). A 10-Q whose discussion is
   not found is not excerpted and so not compared.
7. 'Other' gross margin follows the engine's 640-day rule (n/a when the accounts are stale); share count change is
   printed as c04q - 1 over three years; b01 as "N.Nx".
8. Reader changes R1 (business/risk end at Item 1A, 1B, 1C, 2 or 3), R2 ('PART I' on the line), R3 ('Items 1 and 2',
   'Description of Business'); each shown failing with the pilot's patterns on invented text in the smoke test.
9. A filed document the SEC answers 404 for: the company gets a name pack only (as if no 10-K). Any other fetch error
   stops the pack step (packs are built once per round and kept, so a network fault never changes a pack).
10. SEC cache: a cached facts or submissions file is used only when fetched on or after the day after the scan day
    (packs) or today (scoring); filed documents are cached for good.
11. The call's stdin = brief with {TODAY} filled in + a line break if missing + the pack. Effort flag `--effort medium`.
12. Whole numbers = JSON integers only (3.0 is invalid); all seven keys of the brief must be present; a chance not
    asked is not read, whatever it holds.
13. Quote check: the quote has the table applied, runs of white space made one space and its ends trimmed; it must
    be a substring of the excerpts part (from the line '## Report excerpts' on), same treatment; case kept.
14. Repeats: up to 3 tries per (seat, pack) per round, made at once after the invalid one. The rehearsal makes each of
    its 50 calls once (no repeats) and the date probe once.
15. "Judged afresh" = the judge was called on the pack in this round (valid or not).
16. Decoys: an extra call by the judge's model on the decoy text; finished per (true company, decoy text). Seat key
    "decoy". Their readings pool the valid decoy outputs of live rounds only (rehearsal and T008 apart), in order of
    run end; "the calls behind a reading" = all decoy tries ended up to the n-th valid one.
17. A decoy without a judge total for the true company or the donor at the decoy's scan is left out of the reading.
18. Label "follows the name on decoys": on from the scan of a flagged reading until a later reading is not flagged.
19. Seat identity = model, brief sha256 (before {TODAY}), system sha256. Output usable at its own scan only if its run
    ended at or before the close; at later scans always. "Newest" = latest scan, then latest end time.
20. outputs_in_use closes the round at `now` if it is not closed (close record written once in the store; the caller's
    workflow must push the store); with close=False an open round is read as it stands. Without the round's packs
    nothing is in use. The name-only seat's scores and chances are set to None for companies without a full pack at the
    scan (22.16 applied here).
20a. SHAPE FOR THE ENGINE (fitted to engine-1.0.0, its choice 9, on the coordinator's word; store and rules
    unchanged): `seats` keyed "judge", "second_judge", "shadow_figures", "shadow_name", each {SEC number (str): output};
    an output = {"scores": the four scores as replied, "void": [scores void by 22.10], "p_accel", "p_margin" (None when
    not asked), "p_beat", "pack": "full" | "figures" | "name", "valid": True, "outside"} plus extra keys (pack_sha,
    brief_sha, system_sha, model, tool_version, ended, scan, line). Top level: "closed", "hashes", "full_packs" (SEC
    numbers with a full pack at the scan), "decoy_label" (the 22.19 label or None). One difference to note: for the
    name-only seat without a full pack at the scan, "scores", "p_accel" and "p_margin" are None (22.16), so the
    engine never counts them; its p_beat stays. Decoy outputs are never in the result (22.14).
21. Drift: pairs = (company, pack) with a valid judge and a valid second-judge output, both made in the last six rounds
    (calendar month-ends t-5..t), newest of each.
22. Store file names = sha256 of (purpose, scan, seat, company, pack, try); store layout as in desks/judge.py's header.
23. Cost guard: the cap of 400 is shared through $DESK_JUDGE_RUN_COUNTER; a time budget (minutes) stops new calls too.
24. T008: the judge's model on the name packs is seat "name_judge", called right after the name-only shadow. Decoys:
    20 (fewer only when fewer than 40 eligible). Every company is called (no carrying).
25. T008 periods "join" = every panel scan day (15th and month-end) from 2026-06-30 to 2026-12-15 has a return file.
26. T008 J family score: J1-J7 through section 6 with the 80% rule of 22.15 (the half test counts all companies of
    each half); shadows' scores: their four scores and two chances, same rules. Composites of 20.5-20.6 computed in
    judge_score.py from screens/ver.py (the engine's desks/figures.py should agree; not compared yet).
27. T008 random books (23.7 e): book k = the 40 companies with a return with the highest numbers of 24.15
    ("desk-random-book|hardtech|k|c"); place = share of random books with a lower mean excess, ties at half.
28. T008 "pilot 40" = the tickers of newsys/pilot/set.json mapped to desk companies at the stand (never printed).
29. Business chances resolve on the next quarter = the first quarter ending 77-105 days after the pack's newest.
30. Intervals: 5% and 95% points of 2,000 resamples with fixed seeds (20261225 decoys, 20260630 T008).
31. The store refuses to open or write without the site password; salt = screens/data/site_salt.json (read only).

## Unclear or contradictory in the rule (reported, built as chosen above)
- 22.15's half test: "of the companies" does not say whether only those with a full pack count (chosen: all).
- 22.21 "frozen by sha256 in the registry": the registry's field name is not fixed (chosen: `frozen_texts`).
- 23.7 e needs random books but gives no sha256 text for them (chosen: the numbers of 24.15).
- 22.11 vs 22.23: the close time must survive a failed part-1 run, so it is written into the store by the engine's
  call; the engine's workflow must push the store.
- 22.17 says outcomes are "scored in the yearly note": the note itself is not built here (functions only).

## Not built
- The yearly note (22.17 records per seat) beyond the functions; the sceptic's quarterly audit; the engine's use of
  the outputs (signals J1-J7, 22.15 counts in the manifest) belongs to engine-1.0.0.
- No run on real data; the reader's share of business sections found on the real desk is not measured.

## 1.0.1 (2026-12-25): corrections after the independent check (CHECK_JUDGE_1.0.0_2026-12-25.md)

Builder: a fresh Opus builder (did not write 1.0.0). No rule, number, form or date changed; the three texts in
desks/briefs/ are untouched. Branch agents/judge-1.0.1 (from aac37e7 with main merged in = registration v1.7).

### The three planted lines of the check (not in the code; the test now catches each)
- 22.5 through `build` (check M1): `tests/desk_judge_smoke.py` g_packs, "22.5 a 10-Q newer than the table: the chances
  are not asked (the 10-Q's period end, not the 10-K's)": an extra invented company (LAG_I = 60, helper lag_company)
  whose company-facts file lacks the quarter of 2026-06-30 while its 10-Q of that quarter is filed; scan 2026-08-31.
  Planted fault "10-Q period end not compared (check M1)" (desks/packs.py `ends.append(tenq[4] ...)`).
- 22.19 rounded up (check M2): g_round, "22.19 decoys = 5% of 87 / 146 judged afresh, rounded up = 5 / 8": real
  rounds through the stub on a store prefilled (helpers fake_pack, prefill_round) so that only the decoys are left.
  Planted fault "decoys rounded to the nearest (check M2)".
- 23.4 sealed = manifest (check S3b): g_score, "23.4 a part1 folder without its manifest is not sealed: refused".
  Planted fault "a part1 folder counts as sealed (check S3b)".

### MUST
- M3 scan days by the panel. desks/judge.py, section "scan days by the panel": GRID_FILE / PANEL_DIR (defaults
  triage.paths.TRI/grid.json.gz and triage.paths.PANEL), grid(), scan_days(), month_end_days() (= the engine's
  month_end_scans: grid days after the 15th), month_end(i) (the panel's day of calendar month i, None if the grid
  holds none), grid_last_month(), is_month_end(scan) (a day of month_end_days()); carry_window(t) = t + the panel's
  month-end days of the five calendar months before; drift_line likewise; run_round refuses any other day.
  desks/judge_score.py: nominal_days replaced by period_days(start, end) (the grid's days) and periods_join(start, end)
  (24.2: start and end must be grid days; the grid's entry days make the periods join, as the engine's Returns reads
  them); window_returns and t008_allowed use them; resolve_chances counts calendar months and reads the panel's day.
  The command line's `packs` uses is_month_end. Tests: an invented grid made by triage/panel.py's own scan_grid from a
  fake price source (tests make_grid, HOLIDAYS); checks "24.1 a month-end scan day is the panel's last trading day of
  the month (weekend, Memorial Day)", "22.13 the carrying window by the panel's month-end scan days", "24.1 no round
  for 2027-01-31", "22.13 the outputs of the round of 2027-01-29 are in use at 2027-02-26 (line 1)", "22.13 the round
  of 2027-02-26 calls no seat whose output is carried", "23.5 the twelve periods, named as the panel names them",
  "23.5 the period files are those the panel names ...", "24.2 the last period must end on the entry day after
  2026-12-31". Planted faults: four "(check M3)".
- M4 no empty or early packs. desks/judge.py: scan_over(scan, now) (from 00:00 UTC of the day after the scan day);
  desk_rows(scan) (the desk from the panel's own file of that day; refused when it is not there or unreadable);
  round_packs refuses, writing nothing, before the scan day is over or for an empty desk; run_round refuses a scan
  day that is not over (also when its packs exist) and reads desk_rows only when no packs exist; run_rehearsal and
  run_t008_calls read desk_rows likewise; the rehearsal's order comes from the rows sealed with its packs; the command
  line's `packs` and `score-t008` read desk_rows. Tests "M4 ..." in g_round (empty desk; no panel file; started too
  early, then again when the panel file is there: the packs are built then; a scan day not over at 2027-06-01 and
  23:59 refused, 00:00 UTC of the next day allowed; round_packs early; rehearsal and T008 with an empty desk; each
  refusal leaves the store empty). Planted faults: four "(check M4)".

### SHOULD
- S1 desks/judge_score.py resolve_chances: each chance resolves on its own; adds state_accel / state_margin. Test
  "22.17 the sales chance is scored though the margin chance cannot be" (invented company 61). Fault "(check S1)".
- S2 judge_score.memory_line: under 20 companies no correlation, the check fails. Tests "23.8 a memory check of 14
  companies prints no correlation and fails", "... of 25 prints its correlation". Fault "(check S2)".
- S3 (a) judge_cli: no --today; the clock (UTC) names the day; test "23.4 cli: the caller cannot name the day"; fault
  "(check S3a)" (the judge_cli fault runner now also counts a help text that shows --today). (b) above. (c) LATE_DAY
  = 2027-01-29 (24.8 / 24.19 as corrected in v1.7); tests "23.4 with 24.8 / 24.19 (v1.7): allowed from 2027-01-29",
  "24.19 the limit ...: the last Monday-to-Friday day of January 2027". (d) "join" = periods_join on the grid (M3); the
  report says "periods 12 (joined on the panel's grid, 24.2)".
- S4 run_t008_calls keeps `<desk>/t008/<stand>/scoring_code.bin` (judge_score's sha256) at the first call; the report's
  head says "same as at the calls", "CHANGED since the calls (then ...)" or "not recorded at the calls". Tests "23.4
  the scoring code's sha256 is kept ...", "a scoring code changed after the calls is said so". Fault "(check S4)".
- S5 .github/workflows/desk_judge_dry.yml: the run's output is not cut; the published status holds the whole
  judge_out/status.md, then the last 40 lines of the log. Test "workflow publishes the whole status text".
- S7 desks/packs.py quote_found + excerpt_bodies: inside one excerpt's body, on word edges where the quote starts or
  ends with a letter or digit (packs-1.0.1; the pack builder's sha256 changes; no pack has been built for real).
  Tests "22.10 a quote that starts or ends inside a word ...", "... across two excerpts ...", "an excerpt's heading
  is not report text". Faults "(check S7)" x2; the old "quote case folded" fault moved to the new line.
- S9 t008_report refuses, before anything is written, when the desk formed from the panel differs from the rows sealed
  with the T008 packs. Test "(check S9)"; fault "(check S9)".
- S8, S10: unchanged (For the lead). S6, S11: for the merge (below).

### Choices made in 1.0.1 that the text does not settle
1. The panel's scan days are read from the grid file (cache/tri/grid.json.gz) as the engine reads them, not from a
   listing of the panel folder; a month-end scan day = a grid day after the 15th. A day enters the grid once settled
   (3 days) and its entry day has bars, so a round can start only then.
2. 22.17's seven scans count calendar months (22.11); a month inside the grid without a month-end day (24.9) counts
   and has nothing to read; a month after the grid's last month makes the chance "pending".
3. Choice 25 of 1.0.0 is replaced: "join" = start and end are grid days (the grid's entry days end each period where
   the next begins); the files must exist.
4. Choice 21 of 1.0.0: the six rounds of the drift line are the scan and the panel's month-end days of the five
   calendar months before.
5. M4's floor: only an empty desk is refused (plus no panel file, or the scan day not over). No floor of half the last
   count is applied to packs: the registered floor (24.21 a) is the engine's check of part 1.
6. "After the scan day" = from 00:00 UTC of the next day; the round refuses then even when its packs exist.
7. S3c: T008's scoring is allowed from 2027-01-29 (UTC date) without a sealed part 1.
8. S7: a word edge is required only where the quote's first / last character is a letter or digit (\w); a body = the
   lines after a '### ' heading under 'Report excerpts' up to the next heading.
9. S9 compares SEC numbers only (not tickers, sizes or groups).

### For the lead
- No difference found between the engine's rule (engine_cli.month_end_scans on grid.json.gz) and triage/panel.py
  scan_grid; M3 rests on the code, not on a listing of the real cache's file names (not opened).
- 23.4's text still says "2027-01-31"; the code follows 24.8 / 24.19 (2027-01-29), as the brief asked. A referee's
  word may be wanted to align the wording of 23.4.
- S8 (T008 decoys exactly 20; one invalid decoy leaves no reading): unchanged; calling more than 20 would change the
  registered number. For the referee.
- S10 (a model id with a suffix or a missing modelUsage stops the round): unchanged, the safe side; decide the
  comparison at the technical rehearsal's first call and log it.
- S7 changes the pack builder's sha256 (packs-1.0.1); log it in CHANGES.md with the other 1.0.1 choices before freeze.
- Choices 1-9 above to be logged in CHANGES.md (24.6) before the first scan is sealed.
- The engine's `Inputs.judge` calls outputs_in_use without the grid path; both read triage.paths, so they agree as
  long as the Triage cache is restored in the same place.

### For the merge (S6, S11: the judge side needs from the engine)
- S11 / 24.21 (f): outputs_in_use gives no `round_companies`. The engine's check needs the SEC numbers the judge's
  store holds outputs for in that round. The judge side can add `round_companies` = sorted SEC numbers with any
  output in `<desk>/round/<scan>/out` (or the packs' companies, if the engine means those); the engine must say
  which, then one line in outputs_in_use.
- S11 / 22.11: outputs_in_use(close=True) writes close.bin into the local store checkout; the engine's sealing workflow
  must push the judge's store right after that call, also when the run fails later (an `if: always()` step before
  part 1's push or straight after the call), or a later try reads outputs made after the close.
- S6: desk_judge_dry.yml and the engine's desk_scan.yml both push branch desk-judge-store: put both in one concurrency
  group (e.g. `desk-judge`, which desk_judge_dry.yml already uses), or fetch and rebase before each push (files are
  written once, so a rebase cannot collide). The store folder setting must be the same: DESK_JUDGE_STORE.

### Counts and hashes (1.0.1)
- tests/desk_judge_smoke.py: 328 checks pass on the real package (290 at 1.0.0); planted-fault copies 88 of 88 caught
  (secfacts 5/5, packs 19/19, ai 11/11, judge 30/30, judge_score 21/21, judge_cli 2/2; 70 at 1.0.0); whole run
  1,917 s ("DESK JUDGE SMOKE OK"). `--no-mutants` about 40 s.
- sha256 of the changed desks files: desks/judge.py d167a6ac68406ec49e3a48590184d44231a64757aba5b592bc085f4feed83eeb;
  desks/judge_cli.py 4cac60d218569e1c498e2d94b88d44ae8a275424c8590a0a11c44da2f608a965; desks/judge_score.py
  623a3483534d67aa5d1a2cb96eabd78be16aa8d0e4826156b66c5fc47a683d7b; desks/packs.py (pack builder, packs-1.0.1)
  b8281f4bf65272f55602bf9ec0a7289a81ed1d2f4cd16259a670c0f1c01feffe. Unchanged: desks/ai.py, desks/secfacts.py,
  desks/briefs/*.
- python3 tests/run_tests.py on this branch: only the known gm_sources_smoke T6 failure ("1 FAILED: T6 local
  holidays ..."); DESK JUDGE SMOKE OK inside it.
