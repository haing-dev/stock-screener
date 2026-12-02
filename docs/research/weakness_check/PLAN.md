# One-off weakness check of the macro workflow: run record

Started 2026-11-30 on the user's word ("let's run it") after design draft v0.1
(docs/research/ROBUSTNESS_UPGRADE_DRAFT_2026-11-30.md, Part A). One time only; detect only; no fixes, no backtests.
Fable's pause and the "high, not max" rule are lifted for this one job only.

## Fixed before any auditor starts
- Roles: auditor 1 = Fable, effort max (method and logic; leaves the Fable-written playbooks, thesis notes, charter and
  foundation notes to auditor 2); auditor 2 = Opus, effort max (blind to auditor 1; covers the Fable-written documents too);
  planter = Opus high (ten planted weaknesses in the auditors' copy; key hashed before the auditors start; the session
  lead does not read the key before scoring); verifier = Opus high (checks every finding against the real files, scores
  the plants, merges, writes the two-page plain summary).
- Reading pack: built by script (tools in the session scratch weak_check/tools/build_pack.py). Phase 1 = 89 method files,
  result paragraphs of gm/CHANGES.md removed (23); later registrations still name the earlier outcomes they build on.
  Phase 2 = 58 files of the record (results, checks, trial log), opened only after each auditor's phase-1 list is saved
  and its sha256 recorded here. Never in the pack: CLAUDE.md, chat summaries, the design draft, SUMMARY_FOR_USER.md.
- Scoring bar (draft A5): a plant is caught if a finding quotes the planted passage or states its substance; findings on
  real text are confirmed only if the quote exists in the real file and says what the finding claims; bar = at least 7 of
  10 plants caught and no more than one third of findings not confirmed. If the bar is missed the report is still
  delivered, marked "low confidence". No rerun unless a run dies before handing over any finding.
- Budgets: Fable about 1.2M tokens, Opus about 0.9M; planter about 0.3M; verifier about 0.4M.

## Hashes (filled in as the run goes)
- Planter done 2026-11-30 (Opus high, about 0.31M tokens): answer key KEY.md sha256
  3c07c58150dc287ead59639840a339e791acc4bc885bbda7bf169bdc9fe78808; planted pack manifest sha256
  57171d4b857f41d693a9a7ef7de6b99509ff488c0f439e2a9dd4761c8014b3b6. Phase 2 held back outside the auditors' folder.
- Auditor 2 (Opus max) phase 1 saved 2026-11-30: 23 rows, phase1.csv sha256
  683d06e9c10ec3ddfe04781c3dfc98b26cd53f8a14b82866b8790508d1c59ec0. BLINDNESS BREACH (reported by the auditor): the
  repository's CLAUDE.md, which summarises the results the pack withholds, is loaded into every agent's context
  automatically. The auditor states it opened nothing outside pack/phase1 and quoted only the pack (101 quotes,
  script-checked, 0 mismatches), but its choice and ranking may be influenced. Recorded as a limit of this check.
- Auditor 1 (Fable max) phase 1 saved 2026-11-30: 37 rows, phase1.csv sha256
  201f6552c901b6c7a439b02fcbe177b90ccce2f30d74dc543e3db7d8bcfec98d (same CLAUDE.md exposure applies).
- PAUSED 2026-11-30 by the user ("save everything and pause until i say continue"). Both auditors were in phase 2 when
  paused; they finish their current run and save findings.csv in their folders, but nothing new starts (no verifier).
  Working files saved to branch `weakness-check-store` (weak_check_store.tgz; restore into the session scratchpad).
  ON CONTINUE: record each auditor's findings.csv sha256 here, re-save the store, then launch the verifier (Opus high):
  check every finding against the real repo files, score the ten plants with key/KEY.md (sha256 3c07c581...), merge
  both lists, report overlap and catch rate, write the two-page plain summary.
- Auditor 2 (Opus max) phase 2 done (finished during the pause): findings.csv 24 rows, sha256
  203ca72afc426084520e59f689d557b32d3cc95896bf395c4a4457ca28a97177; about 0.45M tokens in total.
- Auditor 1 (Fable max) phase 2 done 2026-12-01 (after a usage-limit stop, resumed on the user's "continue"): findings.csv
  43 rows, sha256 1f732fae734835c226b457802ed1c2c1c7cf7275b3536a4c2a0520dc25e7713d; about 0.95M tokens in total.
  Verifier launched next.
- VERIFIER DONE 2026-12-02 (Opus high, about 0.2M tokens): all three hashes matched. Plants caught 4 of 10 (P01, P02, P05,
  P06; Fable 4, Opus 1; bar 7 MISSED -> LOW CONFIDENCE). Not confirmed 0 of 67 (0%; 3 planted-only, 3 confirmed in
  part; bar <= 1/3 met). 37 merged weaknesses, 17 found by both (46%); 41 of 64 confirmed findings in shared weaknesses.
  Files: WEAKNESS_REGISTER_2026-12.md, WEAKNESS_REGISTER_2026-12.csv, inputs/ (both findings.csv + notes, key KEY.md +
  plants.json). SUMMARY_2026-12.md: text handed back to the session lead (the verifier's file tool refused to write it).
