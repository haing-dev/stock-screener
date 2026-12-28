VERDICT: MERGE (= SWITCH-ON) OF THE LIVE LINE 'risk2' ALLOWED ONLY AFTER M1-M8; NOT COUNTED; NO USER'S YES NEEDED.

# Referee: switch-on of the live line 'risk2' (gm/CHANGES.md "risk version gm-3.1.0-risk2", item 9)

Referee under TESTING_PROTOCOL 7.14 item 6. I did not propose, build or check the line. I rule only from the
registered texts below, read at branch agents/risk2_referee, HEAD 4f38863 (2026-12-28):
- gm/CHANGES.md, entry "risk version gm-3.1.0-risk2" (line 340): items 8-14 (lines 418-506), ADDENDUM 2026-12-21
  (lines 507-568), NOTE 2026-12-27 (569), RESULT (a)-(d) (576-635);
- gm/CHANGES.md, entry "risk candidate gm-3.0.0-risk", ADDENDUM "the eleventh line 'risk'" (lines 1355-1374);
- docs/research/weakness_check/checks/CHECK_RISK2_RUN.md, live-line items (333-350) and MUST 2 (410-442);
- docs/research/global_macro/TESTING_PROTOCOL.md 7.14 item 6 (lines 668-673);
- the build note docs/research/global_macro/risk2_live/BUILD_RISK2_LIVE.md and the code check
  docs/research/weakness_check/checks/CHECK_RISK2_LIVE_CODE.md, as facts about the build (not as rules).

## Q1. The full suite

Ruling. The final line "ALL TESTS PASSED (n checks not run: need the frozen input store)" does NOT by itself meet the
registered condition. It meets it only together with a passing run of the store-bound checks on the frozen store
(M1-M5).

Relied on:
- gm/CHANGES.md 452-453 (item 9): "Tests: the eleven existing lines bit-identical with 'risk2' added (real data, after
  item 7); full suite ALL TESTS PASSED."
- gm/CHANGES.md 555-557 (addendum item 4): "Item 9 (the live line) needs ALL TESTS PASSED with no exception: those
  tests belong to D4 / D5, the live record's own code, and their cause is found in a separate piece of work."
- CHECK_RISK2_RUN.md 342-344: "Their cause (D4 / D5 code) must be found and fixed in a separate piece of work first.
  This is a blocker for the live line, not for 8e."
- gm/CHANGES.md 527-536 (addendum item 1 (a)-(g)): the frozen store is the 239 manifest files, each "exact" or
  "converted by record" (name ends in .xls, in zm["converted"], zm's entry carries "converted", sha256 on disk = zm's
  "sha256"); expected 222 / 17.

Reasoning. "No exception" excludes any named test that is excused. A check reported NOT RUN is excused: it asserts
nothing. Turning the three failures into NOT RUN changes how they are reported, not whether they passed. The addendum's
"their cause is found" says where the work is done; it is not a waiver. The cause has been found (inputs, not code:
build note part 4, agreed by the checker as far as checkable). The remedy that the text allows is therefore to run the
checks where their inputs exist and see them pass with their assertions unchanged. The only such place is the PC store,
and the addendum has already defined, for this entry, when that store counts as the frozen store (item 1 (f)). Using
that definition in the test precondition is the same reading the addendum made for the PC jobs; it changes no
definition, measure, pass mark, verdict or locked data. The checker's three points: (i) must be fixed (otherwise the
checks can run nowhere and are switched off in practice); (ii) must be fixed for a store that claims to be the frozen
one; (iii) must be fixed because the final line is the registered evidence and must not hide unasserted checks.

Not counted under 7.14 item 6 (no registered rule changes; addendum item 1's definition is applied as written). The
user's yes is not needed (no deciding verdict, pass mark or locked data changes). Accepting NOT RUN in place of a pass,
without the PC run, WOULD drop a pass condition of item 9: that is not ruled here and needs its own entry with a
referee.

What the lead must do:
- M1. tests/frozen_store.py status(): the precondition is addendum item 1 (a)-(f) as written: the store "is the frozen
  store" when work\free\gm_free_inputs.zip (or its cloud equivalent path) is present, its manifest digest equals the
  freeze's free_inputs_original_digest (378d65b0...), and each of the 239 files is exact or converted by record.
  Result states: ABSENT (no zip / manifest, or any of the 239 files missing) -> NOT RUN with the counts
  (equal / differ / missing) in the reason; PRESENT and every file exact or converted by record -> the check runs with
  its unchanged assertion; PRESENT (zip and digest found) but any file differs otherwise -> FAIL, not NOT RUN. Tests on
  invented data for the three states and for one PASS case with 17 recorded conversions.
- M2. On a fresh clone with no cache, gm_store_smoke T2 and gm_sources_smoke T9 are reported NOT RUN (named, counted),
  not "SKIP ... ok"; run_tests.py's last line names every check that did not assert. Add the small test of the summary
  logic (checker SHOULD 5, plant N4): a failure with a NOT RUN present must print "k FAILED", never "ALL TESTS PASSED".
- M3. One PC job (new name, sha256 printed; written to local\jobs, read back identical before queuing) runs, on the PC
  store local\work\free and on the code of the tree to be merged (sha256 of every file in the checks' paths printed and
  equal to that tree's): gm_store_smoke T2, gm_sources_smoke T9 and T6's real-file half, assertions unchanged. It
  prints the input check of addendum item 1 (exact 222 / converted by record 17, missing 0) and PASS / FAIL per check;
  no value of the licensed MSCI file leaves the PC (market names and counts only). It does not change local\lib, does
  not run tools/bbgq/build_engine.py (the seal entry's "do not redeploy" note), and carries its own copy of the code it
  needs in a separate folder. Its report is committed. A FAIL: no merge; the cause is found and fixed as D4 / D5 code
  or store work; no assertion is changed. If the PC cannot run it, the line waits.
- M4. The lead's full suite on the final tree, in both input forms (no cache; cache restored from
  macro-data-pin-264d0a2): 0 FAIL in each; the not-run list is exactly T2 and T9 (both forms) and T6's real-file half
  (no-cache form only); T6's real-file half runs and passes on the restored cache. Any other NOT RUN or FAIL: no merge.
- M5. RESULT (f) prints: this file and its commit; both final lines word for word with their not-run lists; the PC
  job's name, sha256, report path, input check line and the three PASS lines; and the sentence "Item 9's 'full suite
  ALL TESTS PASSED' is met by the cloud suite (M4) together with the PC run of the store-bound checks (M3); referee
  REFEREE_RISK2_LIVE.md Q1." This reading covers item 9 of this entry only.

## Q2. The site block

Ruling. The sentence is ALLOWED, NOT REQUIRED, and only in the exact form below (M6).

Relied on:
- gm/CHANGES.md 465-469 (item 9, "Shown:"): "months from 2011-01 (the saved series, then the run's own months) under
  the sentence ...; its worst month and worst fall beside the main book's over the same months; 1975-2010 not shown.
  No planning Sharpe, no health bands, no weekly estimate."
- gm/CHANGES.md 432-436 (item 8 e, label B, shown word for word): "... On 1975-2010 it earned less per unit of risk
  than the main book, by more than the 0.10 we allow. ..."
- gm/CHANGES.md 1368-1370 ('risk' addendum d): "1975-2010 is not shown (not saved)."
- CHECK_RISK2_RUN.md 410-421: "Word the measured cost exactly, in the message to the user and in the RESULT
  paragraph. ... It must not say the Sharpe fell by more than 0.10."; 440-441: "Label B's wording was fixed before the
  result and may not be edited. ... MUST 2 handles the risk of misreading it in the text around it."

Reasoning. Label B itself, which item 8 e requires on the site, is a statement about 1975-2010. So "1975-2010 not
shown" cannot mean that no 1975-2010 statement appears; read with the 'risk' addendum ("not shown (not saved)") and
with the list it closes (months, worst month, worst fall), it means: no 1975-2010 months, series, chart or statistics
of the line. The two figures restate what label B already asserts, in the numbers RESULT (c) printed, and they are the
correction the run check names for the text around the label. MUST 2's letter binds the message to the user and the
RESULT paragraph, not the site, so the sentence is not required. Not counted; no user's yes.

What the lead must do:
- M6. If the sentence stays: label B word for word, shown first; then only the three figures as RESULT (c) gives them,
  at three decimals (-0.044, -0.118, margin -0.10), with the smoke check against RESULT (c) kept; the clause that (i)
  and (ii) only show the rules work as built and are not evidence; no other 1975-2010 number (no Sharpe levels such as
  1.429 / 1.385, no era figures, no (i)-(iii) values, no series or chart); no word that claims better risk. Any wider
  1975-2010 content is forbidden by item 9. If the sentence is removed, nothing replaces it on the site. RESULT (e)
  prints the label as it appears on the site and says whether this sentence is shown.

## Q3. The switch-on

Ruling. With no workflow file changed, the merge commit into main IS the switch-on of item 9. The branch-copy dry run
in the --store --d5 form is sufficient, under M7. The D6-form dry run is not required now.

Relied on:
- gm/CHANGES.md 453-455 (item 9): "Then an independent code check, a dry run of the live workflow (gm_live_d4_dry.yml,
  with --store --d5), the switch-on (three copies of each changed workflow kept in step, "[skip actions]"), and the
  first monthly run started by hand or by schedule."
- gm/CHANGES.md 487-491 (item 13 (7)): "the live line built, code-checked, dry-run, switched on (item 9)."
- gm/CHANGES.md 504-505 (item 14 (f)): "live line: build commit, eleven lines bit-identical evidence, code check,
  dry-run id, switch-on commit, first live run id with GATE R figures ... and the line's status."
- CHECK_RISK2_RUN.md 345-347 (steps 4-5): dry run "(it carries --store --d5)"; switch-on "one commit with
  "[skip actions]"".

Reasoning. The switch-on is the act after which the scheduled run computes the line. gm_live.yml already runs
record.py with --store --d5 and without --no-risk2, so that act is the merge. "Three copies of each changed workflow"
then covers zero files. The dry run must be of the path the live run uses; main's gm_live_d4_dry.yml now carries
--d6 --d6-latest (D6 not switched on), which item 9 does not name, so main's file is not the registered form. Its
D5 form is the file as it stood before a70d124.

What the lead must do:
- M7. Dry run from a branch whose tree equals the tree to be merged except one file:
  .github/workflows/gm_live_d4_dry.yml byte-identical to `git show a70d124~1:.github/workflows/gm_live_d4_dry.yml`
  (record ... --store --d5 --dry-run, no --d6). That file never reaches main. Read origin/gm-live-dry:status.md: the run
  passes its gate; the section of the line 'risk2' is present with its GATE R line; the eleven lines are present;
  nothing was pushed to gm-live-record, gm-live-status or gm-price-store. Any code change after the dry run, or a
  change of main that the merge takes in (for example a D6 switch-on), requires a new dry run in the form the live
  run will then use (see M10).
- M8. The merge commit: its first line carries "[skip actions]"; it changes no file under .github/workflows,
  tools/gm_live/*.yml.draft or tools/gm_live/workflows (check with git diff --stat before pushing); it is pushed only
  after M1-M7. RESULT (f) names it "switch-on commit" and gives the items of item 14 (f), including the dry-run id of
  M7, the eleven-lines evidence (gm_record_risk_identity.py --risk2 on the restored cache), the code check
  (CHECK_RISK2_LIVE_CODE.md, its commit, verdict and how each MUST closed), and the running count 14 (13 at this
  entry, item 12).

## Q4. "running count 12" in tools/gm_live/sources.py

Ruling. Not a condition of the merge. It is a reporting error that must be corrected before the next monthly report
(M9). Not counted; no user's yes.

Relied on:
- TESTING_PROTOCOL.md 672-673 (7.14 item 6 (d)): "every report prints the running count of rule changes made after a
  result."
- gm/CHANGES.md 483-486 (item 12): "13 from this entry ... Every report of this entry prints the count."

Reasoning. The count is a fact to be printed, not a rule; D5 item 13 fixed the number true at D5's registration. Since
the risk2 entry (13) and D6 (14) the --d5 report prints a wrong count. The fault predates this build and the merge
neither causes nor cures it; the next scheduled run (2027-01-04) will print it whether or not the line is merged.

- M9. Correct the printed count (tools/gm_live/sources.py RUNNING_COUNT, its version, and the asserts in
  tests/gm_sources_smoke.py C-M1 and line 669) to the count in force, in a separate commit before the 2027-01-04
  monthly run; if the D6 switch-on lands, the value moves with it (15). If not done in time, the RESULT paragraph of
  the first run under 'risk2' states the stale figure and the true count.

## Q5. Other points

Ruling. One SHOULD becomes a MUST, conditionally; the rest stay SHOULD.

- M10 (checker SHOULD 1). Relied on: gm/CHANGES.md 447-449 (item 9): "on the same inputs and with the same data
  entries as 'risk' (E1, the D2 fallback, D3, D4, D5)"; CHECK_RISK2_RUN.md 336-337: "If D6 is switched on later, it
  applies to 'risk2' exactly as to 'risk'; keep the two lines in step." So --d6 may not enter gm_live.yml while
  'risk2' is on main (or the two may not be merged together) until a test runs engine_lines_d6 with 'risk2', shows it
  present and computed as 'risk' is (plant R17 must fail it), and the D6 switch-on's dry run shows the 'risk2' section.
  Whichever of the two switch-ons lands second carries this.
- Checker SHOULD 6 (a line missing from the gate defaults to ok): item 9 (lines 456-457) "Until a run passes it, the
  line's rows are 'held, not verified'" is met by run() today and guarded by a source-text test. SHOULD; it becomes a
  MUST in any change that touches run()'s gate assignments.
- Checker SHOULD 2, 3, 4: not required by the registered text (item 9 lists the identity test and the full suite as
  its tests). SHOULD. SHOULD 5 is folded into M2.
- Builder's Unclear 2 (identity on the restored cache): accepted; macro-data 264d0a2 is real data and the run is
  after item 7, as item 9 asks. The dry run of M7 is the first run on live free data.
- RESULT (e) (item 14 (e), "the label as it appears on the site") is written once the merged site shows it.

## In plain words

1. The test line that says "all passed, but three checks not run" is not enough on its own: those three checks must
   actually run once, on the PC where the original data sits, and pass.
2. The tests must stop calling a wrong data store "not run"; a store that claims to be the original and differs fails.
3. The short sentence on the site that gives -0.044 and -0.118 may stay, exactly as it is, and nothing more about
   1975-2010 may be added.
4. Merging to main is the switch-on: rehearse first with the old --store --d5 form of the dry run, then merge with
   "[skip actions]" and write it all down in RESULT (f).
5. Nothing here changes a rule, so the count of rule changes stays where it is and the user does not need to say yes;
   the wrong "12" in the D5 report should be corrected before the January run.
