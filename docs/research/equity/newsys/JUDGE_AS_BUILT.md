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
