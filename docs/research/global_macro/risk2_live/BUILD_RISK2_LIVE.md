# Build note: the live line 'risk2' (gm/CHANGES.md "risk version gm-3.1.0-risk2", item 9, RESULT (e)/(f))

Builder: Opus (neither proposer, referee nor checker of this entry). Branch agents/risk2_live, from origin/main 076fcc0.
Nothing here was run against a real ledger, no workflow was started, no branch other than agents/risk2_live was
touched. No return, Sharpe, volatility or loss of 'risk2' on real data was printed or computed by me beyond what the
entry's RESULT paragraphs already hold (the real-data identity run prints identity booleans and GATE R PASS / FAIL with
month counts only).

## 1. Files and versions

| file | what | version |
|---|---|---|
| tools/gm_live/record.py | the twelfth line 'risk2' (run_risk2, _shadow_runs, gate_r_risk2, shadow_here, gate_r_flag, period rule, status section, --no-risk2) | VERSION gm_live-2.3.1, D4 gm_live-2.4.2-d4, D5 gm_live-2.5.3-d4, D6 gm_live-2.6.2-d4 |
| tools/gm_live/sources.py | D5 item 6 list of engine lines + "risk2" | gm_sources-1.0.3 |
| gm_site/live.py | LINE_KEYS + risk2, load_risk2 (saved series by sha256, label B, item 9 sentence, RESULT (c) figures) | (site) |
| gm_site/web/strategy.js | risk2Block after riskBlock on the book page | (site) |
| gm_site/build.py | version string | gm_site-6.1.0 |
| tests/gm_record_risk2_smoke.py | NEW, invented data, in run_tests (37 checks) | |
| tests/frozen_store.py | NEW, precondition "frozen input store" + NOT RUN reporting | |
| tests/gm_record_risk_identity.py | --risk2 mode (real data, slow, not in run_tests) | |
| tests/gm_site_smoke.py | three risk2 checks in _risk_line | |
| tests/gm_store_smoke.py | T2 precondition; T10 version pin 2.3.0 -> 2.3.1 | |
| tests/gm_sources_smoke.py | T9 precondition; T6 real-file half precondition | |
| tests/gm_d6_smoke.py | R1 / R2 / R4 new runs with --no-risk2, tool strings read back to the base commit's | |
| tests/run_tests.py | runs the new smoke; prints the NOT RUN list and count in its last line | |

Unchanged (sha256): tools/gm_risk/risk.py 5b99b67fdb3713c69bfa490a737037655cf879923427ec06097abcddf408e0b5,
tools/gm_risk/run.py 51ca76ce75d38e22b021e45feab93b7c569845dca9f0f0b02adfb534014df5c0, tools/gm_risk/risk2.py
3e10c873... (risk2 1.0.0). RISK2 config hash 3c0890a465 (checked by run_risk2 before every run, with
risk2.check_definition()). No file under gm/, tools/gm_risk/ or .github/ changed.

GATE R reference: docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv, sha256
40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036, 189 months, read only with that sha256; thresholds =
strategy-record item 3 (corr >= 0.99 when >= 24 non-zero months, else every month within 0.0005), the same function as
'risk' (gate_r_line). First live month RISK2_LIVE_FIRST = 2027-01; earlier rows carry the period "before the rules were
written" (restated rows "...-restated").

## 2. Workflows

No workflow change is needed: record.py runs the line by default (the workflows call it with --store --d5 and no
--no-risk2), the line's rows go into the same returns.csv, and the site reads the saved series from the repository. No
workflow copy, draft or .d6 draft was touched, so tests/gm_d6_smoke.py K9's pins are unchanged.

## 3. Choices the entry does not settle (each one line)

1. Tool strings: the last number of each is raised (2.3.1 / 2.4.2-d4 / 2.5.3-d4 / 2.6.2-d4); the minor number stays the data entry's, because tools/gm_live/d6.py D6_TOOL_RE accepts only gm_live-2.6.x-d4 and D4 reads the -d4 suffix.
2. Order: 'risk' then 'risk2', both after the ten lines; the wrappers are installed around each shadow run separately.
3. Python interface: risk2=None follows risk in engine_lines / run_lines / d4_old_method, so internal callers that pass risk=False (the D3 comparison, tools/gm_live_diag/diag.py, the tests) leave out both; on the command line --no-risk2 is independent of --no-risk.
4. run_risk2 also refuses when tools/gm_risk/risk2.check_definition() reports a difference (entry item 1), besides the hash check.
5. GATE R of 'risk2' uses the reason texts of 'risk' (reference missing / sha256 differs / corr) and the same health flag text (new helper gate_r_flag; the ten lines' flags unchanged).
6. Status page: a section "## The twelfth line 'risk2'" with label B, the sentence of item 9 and the two-tries sentence, printed only when the ledger has rows of the line; a run without such rows prints what it printed before (tested).
7. lines.json does not carry 'risk2' (as 'risk'): no holdings page for a shadow line.
8. D4's old-beside-new table and D5's report list 'risk2' as they list 'risk' (the D4 table prints its two months' values in the run log, as for every line).
9. Site: the block shows only when the 'risk' block shows (never alone), directly after it on the book page.
10. Site: no "2011-2026 a year" column for 'risk2' (the 'risk' block has one); it shows the last month, the change since its first live month, and its worst month and worst fall beside the frozen book's over the same months (returns before interest on cash, months 2011-01 onward where both have a value).
11. Site, MUST 2: beside label B one sentence gives the measured difference (-0.044) and the lower bound (-0.118) against -0.10, and names (i), (ii) as checks of the build, not evidence; the two figures are a constant in gm_site/live.py that the smoke checks against RESULT (c)'s "dSR -0.0440, lb95 -0.1184".
12. Site wording: "two of the three sizing and limit rules of the line above ... no ceiling on trading costs" and "This line and the one above count as two tries whenever their live months are judged."
13. sources.py version raised to 1.0.3 for the list change (an existing rule carried to a new line; not counted, as item 9 says).
14. Frozen input store (part E) = the 239 files of tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt present under cache/macro/raw with their sha256; on the PC, whose 17 .xls are stored as xlsx, these checks would print NOT RUN (the addendum's "converted by record" rule is not applied in tests).
15. T6: only its real-file half (the Fed's closed 31 Dec 2021) needs cached files, and its precondition is the two files it reads (research/D__GSPC.csv, research/DEXUSEU.csv), not the whole store: it still runs and passes on the restored cache; the invented-dates half is always asserted.
16. T2: the engine runs and the printed gate lines still happen without the store (T10 uses the same runs); only T2's assertion is reported NOT RUN, with the largest difference and the gate verdict in the reason.
17. gm_d6_smoke R1's claim becomes "D6 off = the code before the D6 build, apart from the line 'risk2' (left out with --no-risk2) and the tool strings (read back to the base commit's)"; R2 and R4 run with --no-risk2 so they read the ledger R1 wrote.
18. The existing "SKIP (no frozen inputs)" lines that the D4 / D5 smokes print when there is no cache at all are left as they were (they count as ok); only the three checks that failed are now reported NOT RUN.

## 4. Part E: the cache-dependent failures, diagnosed

Inputs in the cloud: no cache in a fresh clone; the restored cache = branch macro-data-pin-264d0a2 (894 files) copied to
cache/macro/raw: against the 239-file manifest 170 equal, 67 differ (Yahoo monthly files, now pinned on
gm-price-store), 2 missing (research/RBI_CALLMONEY_M.csv and the licensed research/msci_manual_gross_local.csv).

- gm_store_smoke T2 (restored cache): asserts that the positions gate on the frozen inputs read through the store has
  largest difference below 0.00005 in every rule. On the restored cache the gate PASSES (largest difference 0.0006, 0
  cells over 0.002) but the assertion of identity fails: the 0.0006 is the floor of inputs that are not the frozen ones
  (DIAGNOSIS.md last section). Not a code fault. Now: NOT RUN unless the 239 files are exact; with them, the same
  assertion.
- gm_sources_smoke T9 (restored cache): asserts the exact set of markets whose 2026-08 return moves when each daily
  source is cut, in two worlds, "msci" and "nomsci". Without the licensed MSCI file the "msci" world IS the "nomsci"
  world: the Fed cut moves the 14 stock markets too (28 markets instead of the expected 13 currencies + Euro Stoxx).
  Not a code fault. Now: NOT RUN unless the frozen store is present; with it, the same assertion.
- gm_sources_smoke T6 (no cache): its second half reads ^GSPC's daily file and DEXUSEU; with no files the NYSE day list
  is empty, the state is "cut" instead of "complete", and the assertion fails. Not a code fault. Now: the invented-dates
  half is asserted; the real-file half is NOT RUN when either file is absent; with both (restored cache) it runs and
  passes as before.
NOT RUN lines read "NOT RUN (needs the frozen input store): <check> (<reason>)", are counted in tests/frozen_store.py
NOT_RUN, listed by tests/run_tests.py and named in its last line, e.g. "ALL TESTS PASSED (2 checks not run: need the
frozen input store)". No assertion was weakened; with the precondition present every check asserts what it asserted.

## 5. Tests run

- tests/gm_record_risk2_smoke.py: 37 of 37 (invented 65-market panel through the real engine with the real configs;
  the ten engine-run lines and 'risk' bit-identical, every key of every run, with 'risk2' added; run_lines with
  invented card parts: eleven lines + 'risk' identical; GATE R pass / fail / held; restatement after a pass; first live
  month; D5 held-market and positions clauses; status texts vs gm/CHANGES.md word for word; versions; health flag;
  frozen-store precondition).
- tests/gm_record_smoke.py: GM RECORD SMOKE OK.
- tests/gm_site_smoke.py: GM SITE SMOKE OK (3 new risk2 checks). risk2Block rendered in node with invented data: with
  and without live rows, with and without the 'risk' block (none then), no NaN / undefined.
- tests/gm_store_smoke.py on the restored cache (before part E): only T2 failed (0.00060), T10-T12 passed with the new
  record.py (T11 / T12 record runs include 'risk2').
- Real-data identity (restored cache, not the live free data): `python3 tests/gm_record_risk_identity.py --risk2`:
  book, base, trend, carry, econ, value identical with 'risk' added; with 'risk2' added every key of those six runs and
  of 'risk' identical; wrappers removed; GATE R of 'risk2' on the restored cache PASS, months 189, missing 0 (figures
  not printed). The four card lines are compared on invented data only (no card inputs in the cache), as for 'risk'.
- Full suite, ONE run (restored cache present; started 17:31 UTC on commit 47fde46, before the last
  test fixes; 1,406 ok): last line "4 FAILED: C-S1a ..., T13 ..., C-S2 ...,
  R1 ... (2 checks not run: need the frozen input store)". The two NOT RUN = gm_store_smoke T2 and gm_sources_smoke T9;
  T6 ran and passed (the restored cache holds its two files). The four failures were all test-side expectations the new
  line changes, not code faults:
  - C-S1a, T13, C-S2 (gm_sources_smoke): the test's own list of lines in cheap() was written as ALL + 'risk' while
    D5's engine-line list now has 'risk2' (T13, C-S2), and the flag text now lists "..., risk, risk2" (C-S1a). Fixed:
    the list follows the record's (RC.ALL + RC.shadow_here(res["lines"]), as d5_evaluate), the expected text has
    'risk2', C-S1b's count is len(ENGINE) = 8, two "ALL + (RISK,)" loops cover the shadow lines.
  - R1 (gm_d6_smoke): status.md and d4_report.txt differed from the pre-D6 code only by "gm_sources-1.0.3" (the D5
    section prints the sources version); _base_tools now reads that version back too.
  Re-runs after the fixes (targeted, not the full suite): `python3 tests/gm_sources_smoke.py` -> "GM SOURCES SMOKE OK
  (1 check not run: need the frozen input store)" (T9); gm_d6_smoke record runs R1-R4 (driver calling record_runs)
  -> R1 "differing []", R2, R3, R4 ok. gm_d6_smoke's K checks passed in the full run. So on the final tree the
  expected last line is "ALL TESTS PASSED (2 checks not run: need the frozen input store)"; that was NOT observed in
  one full run (the rule of this build allowed one).

## 6. Planted faults

24 one-line faults planted in a scratch copy (record.py 15, sources.py 1, gm_site/live.py 3, strategy.js 2,
frozen_store.py 1, D6 tool string 1, definition check 1); tests run: gm_record_risk2_smoke, gm_record_smoke, the site
smoke's risk-line part. First round 22 of 24 caught; the two missed (the risk2 run made without the wrappers; the
definition check switched off) showed test gaps, closed by a spy on the engine call and a planted definition
difference: 24 of 24 caught on the second round.

## 7. NOT done

- No independent code check (next step of item 9), no dry run (gm_live_d4_dry.yml), no switch-on, no first live run.
- No gm/CHANGES.md text pasted (draft below); CLAUDE.md not edited.
- The eleven-lines identity on the LIVE free data (the dry run's inputs) was not run: the sandbox has no network for
  data; it ran on the restored cache.

## 8. Unclear (left for the lead / referee)

1. Item 9 says "1975-2010 not shown"; MUST 2 asks for the point estimate and the lower bound beside label B, which are
   1975-2010 figures (label B itself names 1975-2010). Read here as: no 1975-2010 series or statistics block; the two
   figures shown in one sentence. If the referee reads it otherwise, remove the sentence (gm_site/web/strategy.js
   risk2Block, one paragraph) and its smoke check.
2. Item 9's identity test is on "real data, after item 7": done on the restored cache (macro-data 264d0a2); the dry run
   of item 9 is the first run of the line on the live free data.
3. The addendum (item 4) asks for "ALL TESTS PASSED with no exception" before the live line. In the cloud the suite now
   ends "ALL TESTS PASSED (N checks not run: need the frozen input store)": no failure, but N checks unjudged. Whether
   that meets the addendum, or the N checks must also be run where the store exists (the PC), is the referee's call.

## 9. Draft RESULT paragraphs (NOT pasted into gm/CHANGES.md)

RESULT (e) consequence applied, the label on the site (gm_site-6.1.0, BUILD COMMIT): on the book page, directly after the
block of the line 'risk' and only when that block is shown, a block headed "Risk rules, second version (shadow line)"
with label B word for word: "Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it
earned less per unit of risk than the main book, by more than the 0.10 we allow. We picked it in December 2026 after
seeing how the first version and each of its three rules did on old data. Not tested." Beside it (MUST 2): "What the
label means: the measured difference in return per unit of risk was -0.044; our rule asks for the cautious (95%) lower
bound of that difference to stay above -0.10, and it was -0.118. Its two risk checks (a smaller largest loss from any
one market, fewer months cut by the borrowing limit) only show that the rules work as built; they are not evidence that
it is better." Then the sentence of item 9 word for word, "The frozen book above stays the book of record. This line
and the one above count as two tries whenever their live months are judged.", its last month and the change since its
first live month (2027-01), and its worst month and worst fall beside the frozen book's over the same months from
2011-01. No 1975-2010 series, planning figure, health band or estimate between month-ends. Running count of rule
changes made after a result: 13 at this entry (the repository's count is 14 since D6; this result adds none).

RESULT (f) live line (part 1, build): branch agents/risk2_live, BUILD COMMIT; tools/gm_live/record.py gm_live-2.3.1
(D4 2.4.2-d4, D5 2.5.3-d4, D6 2.6.2-d4), tools/gm_live/sources.py gm_sources-1.0.3 (D5 item 6: "book, base, trend,
carry, econ, value, risk, risk2"), gm_site-6.1.0; risk.py 5b99b67f...e0b5 and run.py 51ca76ce...f5c0 unchanged; RISK2
config hash 3c0890a465 checked before each run. Eleven lines bit-identical with 'risk2' added: invented data
(tests/gm_record_risk2_smoke.py, every key of the six engine runs and of 'risk', and the eleven lines of run_lines) and
the restored cache (tests/gm_record_risk_identity.py --risk2: six engine runs and 'risk' identical; GATE R of 'risk2'
PASS, 189 months). Planted faults 24 of 24. The cache-dependent checks gm_store_smoke T2, gm_sources_smoke T9 and the
real-file half of T6 report "NOT RUN (needs the frozen input store)" when their inputs are absent (asserting as before
when present). Full suite (one run, before the last test fixes): 4 failures, all test expectations of the D5 / D6 smokes that the new line changes (fixed and re-run targeted: gm_sources_smoke OK with T9 not run; gm_d6_smoke R1-R4 ok); 2 checks not run (T2, T9). No workflow changed. Not yet: code check, dry run, switch-on, first live run
with GATE R figures. Running count 13 at this entry (repository 14); IN PLAIN WORDS: the second version of the risk
rules is now computed every month beside the main book and the first version, starts counting live from January 2027,
and is shown on the site with its label and the two figures that explain it; it changes nothing in the main book.

---------------------------------------------------------------------------------------------------------------------

# Round 2 (2026-12-28): the code check and the referee's ruling

Read: docs/research/weakness_check/checks/CHECK_RISK2_LIVE_CODE.md (APPROVED WITH CORRECTIONS; SHOULD 1-6; missed
plants R5, R9, R17, S5, N4-N8) and REFEREE_RISK2_LIVE.md (M1-M10 binding). Branch agents/risk2_live2 = main 85fc59b +
the round-1 commits + both files + the commits below. No file under gm/, .github/, tools/gm_risk/risk.py, run.py or
risk2.py changed; tests/run_tests.py was NOT run (the lead runs it twice on the final tree, M4).

## What changed, per item

- M1 tests/frozen_store.py: three states by ADDENDUM 2026-12-21 item 1 (a)-(f) as written. ABSENT (no zip or no
  readable inputs_manifest.json, or any of the 239 files missing) -> NOT RUN with the counts; CORRECT (zip found, its
  original digest = the freeze record's free_inputs_original_digest 378d65b0...4414, its file list and original sha256
  = the manifest's, every file exact or converted by record) -> the check runs with its assertion unchanged; WRONG (zip
  found but digest or file list not the registered one, or a file differs otherwise) -> FAIL through check(), never
  NOT RUN (frozen_store.gate). Layout: raw = <root>/cache/macro/raw, zip = <root>/cache/macro/gm_free_inputs.zip (the
  cloud equivalent of local\work\free\gm_free_inputs.zip). The PC store (222 exact / 17 converted by record) can meet
  it. Tests (invented stores): CORRECT with 5 exact + 17 converted; WRONG by digest, by a changed exact file, by an
  .xls not listed as converted, by an .xls whose bytes are not the recorded sha256; ABSENT by a missing file and by a
  missing zip; the gate's three outcomes. The restored cache (no zip) is ABSENT, so T2 / T9 stay NOT RUN in the cloud.
- M2: on a fresh clone gm_store_smoke T2 and gm_sources_smoke T9 print NOT RUN (named, counted), not "SKIP"; observed:
  gm_sources_smoke "OK (2 checks not run)" = T6 real files + T9, gm_store_smoke "OK (1 check not run)" = T2. The other
  "SKIP (no frozen inputs)" lines (T1, T3-T5, T7, T8, T10-T14) stay as they were: the referee's M4 fixes the not-run
  list as exactly T2, T9 and T6's real-file half. run_tests.py's last line = frozen_store.final_line(failures); tested
  in all three forms ("ALL TESTS PASSED", "ALL TESTS PASSED (2 checks not run: ...)", "1 FAILED: x (1 check not run:
  ...)"), a failure with NOT RUN present never prints ALL TESTS PASSED (plant N4).
- M3 PC job tools/bbgq/jobs/gm_frozen_checks_v1.py (built by tools/bbgq/build_frozen_checks_job.py; --check verifies
  that the payload equals the tree). See "The PC job" below.
- M9: tools/gm_live/sources.py RUNNING_COUNT 12 -> 14 (the count in force: risk2 entry 13, D6 registration 14),
  gm_sources-1.0.4; gm_sources_smoke C-M1 and the C-S1c assert 14 (C-M1 reads SRC.RUNNING_COUNT and asserts 14); the
  risk2 smoke asserts 14; gm_d6_smoke R1 reads the base commit's count back (12) as it reads the versions. If the D6
  switch-on lands, the value moves to 15 with it (RUNNING_COUNT, the C-M1 assert, the risk2 smoke). store.py's count
  (11, printed without --d5) was not changed: the referee did not order it; a run without --d5 is no longer a live run.
- M10 / SHOULD 1: tests/gm_record_risk2_smoke.py part_d6 runs engine_lines_d6 with the engine part replaced by invented
  stand-ins: 'risk2' runs after 'risk' and equals the non-D6 path's run in every key; risk2=False leaves it out (R17).
- SHOULD 2: part_order: SHADOW, shadow_here, returns rows and status sections list 'risk' before 'risk2' (R9).
- SHOULD 3: tests/gm_site_risk2_render.js + gm_site_smoke _risk2_render: risk2Block rendered in node with invented
  data; worst month and worst fall of the frozen book and of 'risk2' over the same months recomputed by hand (S5).
- SHOULD 4: record.py docstring ("gm_live-2.3.1 writes (gm_live-2.3.0 before the line 'risk2')") and the gm_d6_smoke
  comment (gm_record_risk_identity.py --risk2) corrected.
- SHOULD 5: folded into M2.
- SHOULD 6: compute_returns holds a shadow line ('risk', 'risk2') that is in the run's lines but has no GATE R entry
  ("no GATE R entry for this line"); the ten lines keep their default. Tested (part_s6). run()'s gate assignments are
  unchanged.
- R5: part_d5_evaluate: d5_evaluate itself hands line_reasons the ten lines, 'risk' and 'risk2'.
- N5-N8: tests/gm_frozen_checks_smoke.py run_store_bound: T6's real-file half runs and passes on two invented files
  (and is NOT RUN without them); text pins of the T2 / T9 gate and of T2's unchanged condition.
- M6: the site sentence is kept in the referee's form: label B first, then "What the label means: the measured
  difference in return per unit of risk was -0.044; our rule asks for the cautious lower bound of that difference to
  stay above -0.10, and it was -0.118. Its two risk checks (a smaller largest loss from any one market, fewer months
  cut by the borrowing limit) only show that the rules work as built; they are not evidence." ("(95%)" and "that it is
  better" removed); the smoke pins the paragraph and forbids 1.429, 1.385, 95%, era figures and "better" in the block.
  Site version gm_site-6.1.1.

Versions now: record.py gm_live-2.3.1 / 2.4.2-d4 / 2.5.3-d4 / 2.6.2-d4 (unchanged in round 2), sources.py
gm_sources-1.0.4, site gm_site-6.1.1.

## The PC job (M3)

tools/bbgq/jobs/gm_frozen_checks_v1.py, sha256 5b37a00321ec0f3b47bfd5f3a7970d6a2fd166b2f35c9432ec14cfc0c92c8276
(1.8 MB; 32 payload files = every repository file the three checks import or open, found with an audit hook on the
restored cache, + an empty tools/__init__.py). It unpacks its payload into its own temporary folder and prints each
file's sha256 against the tree's (PAYLOAD_SHA); copies local\work\free\raw, research and gm_free_inputs.zip into that
folder in the frozen_store layout; prints the input check line (frozen_store.input_line) and REFUSES unless the state
is CORRECT with exact 222 / converted by record 17; runs gm_store_smoke T1 + T2 + T10, gm_sources_smoke T6 and T9 with
their output captured (it carries numbers; never printed); prints PASS / FAIL per check by name, the modules it
imported with their path (all must be inside its folder), counts, and ONE verdict line: VERDICT PASS / FAIL / REFUSED /
STOP. PASS needs T2, T9 and T6's real-file half asserted and passed, 0 failed, 0 not run. Reads only local\work\free and
local\pylib (numpy / pandas); never local\lib or local\work2; never calls build_engine; removes its temporary folder.
Smoke: tests/gm_frozen_checks_smoke.py (14 checks, invented PC-layout stores, all outcomes; in run_tests as a
subprocess). Also exercised here on the restored cache through its own functions (unpack, the real run_checks): every
module imported from the job's folder; T1, T10 and T6 PASS, T2 / T9 NOT RUN (no zip), verdict FAIL as it must be there.

How the lead queues it: after the final tree is fixed run `python3 tools/bbgq/build_frozen_checks_job.py --check`
(PASS = the payload is that tree; else regenerate, commit, and use the new sha256); copy the job under a new unique
outputs name, write it to Documents\WRDS results\local\jobs\gm_frozen_checks_v1.py, read it back and compare the
sha256; report = local\results\gm_frozen_checks_v1.txt (commit it). Expected run time: two engine runs + eight panel
builds (about 20-40 minutes on the PC, my estimate). A FAIL: no merge (referee M3).

## Tests run in round 2 (targeted; not the full suite)

- tests/gm_record_risk2_smoke.py: 45 of 45. tests/gm_record_smoke.py: OK. tests/gm_frozen_checks_smoke.py: 14 of 14.
  tests/gm_site_smoke.py: OK (render and M6 checks included).
- Fresh clone (cache moved away): gm_sources_smoke "OK (2 checks not run)" (T6 real files, T9); gm_store_smoke "OK (1
  check not run)" (T2).
- Restored cache: gm_store_smoke "OK (1 check not run)" (T2); gm_sources_smoke "GM SOURCES SMOKE OK (1 check not
  run ...)" (T9; T6 ran and passed; C-M1 prints 14); gm_d6_smoke "GM D6 SMOKE PASSED" (R1 to R4 included).

## Planted faults, round 2

Re-planted the checker's misses and new ones (scratch copy; the job payload regenerated after each plant so that only
semantic tests count): R5, R9, R17, S5, N4, N5, N6, N7, N8, M1a (a changed file not WRONG), M1b (WRONG reported NOT
RUN), M1c (conversion accepted without the record), M3a (the job runs on a WRONG store), M9 (count back to 12), S6
(missing gate passes): 15 of 15 caught (M9 after adding the count assert to the risk2 smoke).

## Draft RESULT paragraphs, revised (M5, M6, M8; NOT pasted)

RESULT (e) consequence applied, the label on the site (written once the merged site shows it): on the book page,
directly after the block of the line 'risk' and only when that block is shown, a block headed "Risk rules, second
version (shadow line)" with label B word for word: "Shadow line. A second version of the risk rules, without the cost
limit. On 1975-2010 it earned less per unit of risk than the main book, by more than the 0.10 we allow. We picked it in
December 2026 after seeing how the first version and each of its three rules did on old data. Not tested." The MUST 2
sentence IS shown, after the label, in the form of REFEREE_RISK2_LIVE.md M6: "What the label means: the measured
difference in return per unit of risk was -0.044; our rule asks for the cautious lower bound of that difference to
stay above -0.10, and it was -0.118. Its two risk checks (a smaller largest loss from any one market, fewer months cut
by the borrowing limit) only show that the rules work as built; they are not evidence." Then the sentence of item 9
word for word, "The frozen book above stays the book of record. This line and the one above count as two tries
whenever their live months are judged.", its last month, the change since its first live month (2027-01), and its
worst month and worst fall beside the frozen book's over the same months from 2011-01. No 1975-2010 months, series or
statistics, no planning figure, health band or estimate between month-ends. Site gm_site-6.1.1 at SWITCH-ON COMMIT.

RESULT (f) live line: build commits of agents/risk2_live and agents/risk2_live2 (head ROUND2_HEAD); record.py
gm_live-2.3.1 (D4 2.4.2-d4, D5 2.5.3-d4, D6 2.6.2-d4), sources.py gm_sources-1.0.4 (engine lines "book, base, trend,
carry, econ, value, risk, risk2"; running count 14), gm_site-6.1.1; risk.py 5b99b67f...e0b5, run.py 51ca76ce...f5c0
unchanged; RISK2 config hash 3c0890a465. Eleven lines bit-identical: tests/gm_record_risk_identity.py --risk2 on the
cache restored from macro-data-pin-264d0a2 (six engine runs and 'risk' identical in every key, GATE R of 'risk2' PASS,
189 months) and on invented data (tests/gm_record_risk2_smoke.py). Code check
docs/research/weakness_check/checks/CHECK_RISK2_LIVE_CODE.md (4f38863): APPROVED WITH CORRECTIONS; MUST 1 closed by
the referee's Q1 and M1-M5, MUST 2 by M7; SHOULD 1-6 closed in round 2 (above). Referee REFEREE_RISK2_LIVE.md
(2d04ebf). Cloud full suite (M4), word for word: no cache "FINAL_LINE_NOCACHE" (not run: T2, T9, T6 real files);
restored cache "FINAL_LINE_CACHE" (not run: T2, T9). PC job gm_frozen_checks_v1, sha256 5b37a003...8276, report
tools/bbgq/results/gm_frozen_checks_v1.txt: "INPUT CHECK frozen store CORRECT | exact 222, converted by record 17,
differ 0, missing 0 ..."; PASS T2 ...; PASS T9 ...; PASS T6 local holidays: complete once ...; VERDICT PASS. Item 9's
'full suite ALL TESTS PASSED' is met by the cloud suite (M4) together with the PC run of the store-bound checks (M3);
referee REFEREE_RISK2_LIVE.md Q1. Dry run (M7): run DRY_RUN_ID from branch DRY_BRANCH (gm_live_d4_dry.yml =
a70d124~1's file, --store --d5 --dry-run): gate PASS, the 'risk2' section with its GATE R line, the eleven lines,
nothing pushed to gm-live-record / gm-live-status / gm-price-store. Switch-on commit SWITCH_ON_COMMIT ("[skip actions]",
no workflow file changed). First live run FIRST_RUN_ID with GATE R of 'risk2' (months compared, correlation or largest
difference) and the line's status. Running count of rule changes made after a result: 14 (13 at this entry, item 12).
IN PLAIN WORDS: the second version of the risk rules is computed every month beside the main book and the first
version, counts as live from January 2027, and is shown on the site with its label and the two figures that explain
it; the checks that need the original data were run once on the PC where that data sits; nothing in the main book
changes.
