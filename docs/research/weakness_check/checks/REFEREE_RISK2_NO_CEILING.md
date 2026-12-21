# Referee review: risk version without the cost ceiling, gm-3.1.0-risk2 (second shadow line)

Referee: a separate Opus agent that did not propose this version and will not build, check or run it (TESTING_PROTOCOL
7.14 item 6 (a), (b), (c)). Written 2026-12-21. Read: the proposal
docs/research/weakness_check/checks/PROPOSAL_RISK2_NO_CEILING.md; gm/CHANGES.md, the entry "risk candidate
gm-3.0.0-risk" in full with its RESULT and ADDENDUM, the strategy-record entry items 1-4 (GATE R = item 3), the D5 entry
(items 6, 13 and the third-run paragraph); REFEREE_RISK_CANDIDATE.md, CHECK_RISK_CODE.md, CHECK_RISK_RUN.md;
docs/research/global_macro/review_2026-12-10/REVIEW.md sections 2-4 and risk_run/RISK_RUN_REPORT.txt;
tools/gm_risk/risk.py (configs, wrappers, validate_config, check_supported) and run.py (manifest check, build_inputs,
measures, main); tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt; tools/bbgq/engine_ref.json (inputs);
docs/research/registration/FREEZE_2026-11-28.json (data block); TESTING_PROTOCOL 7.9, 7.10, 7.14; CLAUDE.md block
"2026-12-10 QUANT BOOK REVIEW" items (2), (8), (10). Nothing was run from tools/gm_risk; no number of gm-3.1.0-risk2
exists or was computed. The only checks I ran compare file lists (section 4, fact 7).

The user's word of 2026-12-20 ("go ahead with any steps other than the LSEG one", in answer to a list that held "register
the risk version without the cost ceiling as a second shadow line") is read as permission to OPEN a new registration,
not as approval of its content.

## 1. Verdict: APPROVED WITH CORRECTIONS

The registration is allowed, as a SHADOW line only, with the corrections M1-M12 below written in (they are in the entry
text of section 7). It may claim nothing about history: it was chosen after the first package's result and after its
F1 / F2 / F3-alone lines, for 1975-2010 AND 2011-2026, were printed. Its only test is its live months.

MUST (each is written into the entry text of section 7):
- M1 Label: the figures "1.219 / 1.578" are the incumbent's FREE-DATA form re-run in the cloud on 2026-12-10, not the
  frozen book of record (the PC record prints 1.224 / 1.597, correlation 0.9891). Call it "the incumbent (free-data form
  of the frozen book)".
- M2 "Same job" is wrong: the first deciding job was tools/gm_risk/run.py in the CLOUD on the cached store (entry item
  6). This run is a NEW PC job with the same definitions and measures. run.py and risk.py stay byte-identical (sha256
  printed); risk2's config and the PC job live in new files.
- M3 The incumbent must be built exactly as in the first run: free-data form, no A1 panel cells (gm_risk run.py
  build_inputs; added = {}). On the PC the A1 panel is at hand and would give about 1.439, which the void rule would
  misread as a platform fault.
- M4 Reproduction gate, wider than "incumbent 1.429": before ANY risk2 book is run, the job re-runs the incumbent,
  gm-3.0.0-risk, F1 alone and F3 alone and must reproduce the 2026-12-10 report to its printed digits, and gm-3.0.0-risk's
  seal=None monthly net series must equal candidate_net_2011-01_2026-09.csv (largest monthly difference at most 1e-8).
  F1 and F3 are the two paths risk2 combines; the incumbent alone does not exercise them, and the PC runs other library
  versions than the cloud did (pandas medians and rolling windows decide F1). If any figure fails, the job stops and
  no risk2 number is computed.
- M5 The proposal's premise for question 1 overstates: only (i) and (ii) are expected to hold. (iii) is OPEN: by the
  first run's described lines F1 alone gave 0.10193 and F3 alone 0.11142 against the incumbent's 0.10946 (cost per unit
  of risk), and F2, the rule that pulled (iii) down in the package, is the rule left out. Outcome (c) is a live
  possibility and the entry says so.
- M6 "Already built and checked" holds for each rule, not for this config: F1 + F3 without F2 has never been run. The
  build gates of the first entry (7e steps 2-4: 24/24 with keys off, truncation test at the eight cut dates with
  risk2's keys on, independent code check) apply to it.
- M7 No number of risk2 on real data before the deciding job. The twelfth live line is built AFTER the run check (or
  built earlier and tested on invented data only until then); otherwise the line's own tests would compute risk2's
  2011-2026 series on refreshed data before the deciding run exists.
- M8 Item 4g is not strong enough (section 3, ruling 2): it applies only "if risk2 disappoints", its escape "a fault of
  a new kind" is undefined, and it does not say what happens to the two shadow lines later. Rewritten as item 10.
- M9 The outcome table had no written consequence for: the PC store not matching (what then, and whether a new store
  may be used), a reproduction failure, a job that stops after printing part of risk2, n not 432, risk2 identical to
  the incumbent, RISK failing while RETURN holds, RETURN better than the incumbent, a GATE R failure that never clears.
  Section 5 lists every outcome; item 8 of the entry carries them.
- M10 The live-data entries must name risk2: D5 item 6 lists the engine lines by name ("book, base, trend, carry,
  econ, value, risk"), so risk2 must be added to that list and to D4 / D3 / D2-fallback / E1 as for 'risk'. This
  carries an existing rule to a new line; it changes no rule and is not counted.
- M11 Labels must say what was seen: the version was picked after the F-alone lines, which include 2011-2026 (F1 alone
  0.381 against the incumbent's 0.373 there). "Chosen after the first package's result" alone hides that.
- M12 First live month (ruling 4): the clock is the commit of the entry on origin/main, compared with the close of the
  last NYSE day of a month, not "registration complete" in general; and no risk2 row is computed on real data before
  the consequence is applied.

SHOULD:
- S1 B3 (set-aside markets), if the user allows it: both shadow lines or neither, described only, with F1 groups and F3
  weights for the new markets fixed by class before any B3 number (ruling 5; entry item 11).
- S2 One line in CLAUDE.md (the lead's file, not mine) recording item 10 (no further risk versions on history) and that
  'risk' and 'risk2' are two tries, so a later session cannot miss it.
- S3 Reproduction runs (M4) are not trials: not appended to gm/trials.csv; only the two risk2 rows are, with family
  'risk'.
- S4 The job prints the platform (Python, numpy, pandas versions) beside the first run's, and the sha256 of every
  tools/gm_risk file it imports.
- S5 Public wording as in ruling 6 (plain words, losses shown).

## 2. Is the registration allowed, and what may it claim (job 1)

Allowed: yes, under 7.14 item 6, as a counted change made after a result. Reasons:
- 7.14 item 6 (b) lets a rule change when it is written before the affected result exists, reviewed by a referee who
  did not propose it, with old beside new, and with the user's yes only when a deciding verdict, a pass mark or locked
  data change. risk2's own result (F1 + F3 together) does not exist. No verdict changes: the 7b verdict on
  gm-3.0.0-risk, the frozen book as headline and book of record, the holdout verdict, the planning Sharpe 0.37 and all
  pass marks stay. No locked data changes. So the user's yes is not required by 6 (b); her word to open it was given.
- The record itself named this path: REVIEW.md section 4 ("A version without the cost ceiling would be a new
  registration, made after seeing this result, and needs the user's word") and CLAUDE.md item (2).

But it is exactly the move the first entry's item 5 ("never chosen between") was written against: the leave-one-out
choice is made because F2 alone carried the Sharpe fall in 1975-2010 (1.113 / 1.421 against 1.219 / 1.578) and F1
alone did best in 2011-2026. Its expected history is therefore biased upward by the choice: of the three ways to
drop one rule, the lead picked the one the printed lines favour. So it may claim:
- nothing about 1975-2010 or 2011-2026 as evidence: both were seen; the deciding run fixes a LABEL only;
- not "better than the first package": that is expected by construction (the dropped rule is the one that lost
  most) and is not printed as a comparison;
- not "tested", not "passed", not "safer" in general: only the three registered checks, two of which were expected;
- its live months, from the first live month, as its only evidence, and only at a registered live checkpoint, where
  'risk' and 'risk2' count as two tries.

Garden of forking paths: what stops a third, fourth version? Three things, all in the entry: (1) the count rises at
registration whatever the outcome, so every try is visible on the record page; (2) item 10 forbids any further sizing
or limit version on 1975-2026 data, whatever risk2's result, with narrow, defined exits; (3) both shadow lines are kept
and shown together until the checkpoint, so neither can be quietly dropped for the other.

## 3. Rulings on the proposal's questions (job 2)

1. Labels-only run when two risk checks are expected to hold. RULING: the run is kept. (iii) is open (M5) and so is
   RETURN; the run also produces the GATE R reference series, which must come from one pinned run on the registered
   inputs; and a version that fails a risk check must not become a line. A line with no run-dependent label would
   still need that series, i.e. the same run. (i) and (ii) are kept as implementation checks and labelled as expected.
2. Item 4g. RULING: not strong enough (M8). It must hold whatever risk2's result (also when it holds), cover the whole
   sizing and limit machinery, define its exits, keep both lines to the checkpoint and require that a promotion decision
   counts both lines as tries. The right place is this entry (it binds the gm records and every later entry must cite
   it to depart from it), plus one line in CLAUDE.md (S2) so later sessions see it. It is not a TESTING_PROTOCOL change.
3. Does the first entry forbid this registration? RULING: no, not as a rule; it binds the consequence of that entry
   (7g: the F-alone lines "change no consequence") and its item 7f names a new entry under 7.14 item 6 as the path for
   any definition change. But this registration IS a choice between F1, F2 and F3 in sight of their lines, against the
   intent of item 5. It is therefore allowed only as a declared departure, counted, labelled as chosen after those
   lines (M11), with no claim from history and with item 10. It does not reopen, relabel or replace 'risk'.
4. First live month. RULING: "registration complete" is the right idea but the clock must be exact: a month-end
   decision is out of sample for the rules if the rules were fixed before it. So: let T be the time the entry's commit is
   on origin/main; the first live month is the earning month after the first month-end whose last NYSE close is after
   T. Code and run following the registration do not move the clock (the rules cannot change after T: any definition
   change closes the entry). Entry committed before 2026-12-31 21:00 UTC -> first live month 2027-01, the same as
   'risk' (both shadow lines then cover identical months). Earlier months are shown as "before the rules were written".
   Until the consequence is applied no risk2 row on real data is computed (M7).
5. B3. RULING (S1): left to B3's own registration, with one binding condition written here: if B3 reports either risk
   line, it reports both and the incumbent, as described lines only (B3 cannot promote either); group membership for
   F1 and the F3 weights of the new markets are fixed by class (equity / currency / commodity / 2-year / 5-year /
   10-year-and-longer, the 30-year weight 2.0) in B3's registration before any B3 number.

## 4. Facts of the proposal checked against the files (job 4)

1. First package result (1.429 -> 1.284; lb95 -0.263; three risk checks held): correct (RISK_RUN_REPORT.txt).
2. F-alone Sharpes 1.211 / 1.510, 1.113 / 1.421, 1.256 / 1.567: correct. "Frozen book 1.219 / 1.578": WRONG LABEL (M1).
3. "Limit cut the book in 65% of the months of 2011-2026", "7.2% volatility": correct (0.6508; 7.22%). REVIEW's 66%
   comes from Q11 on another run; both are fine as rounded.
4. "January 1999, one position, -9.9% of capital": correct (fx_brl 1999-01 -0.09893).
5. "F2's reason: a convention, not a finding": correct (entry item 3).
6. "F1 and F3 exactly as registered ... already built and checked": rules yes; this config never run (M6).
7. Inputs: the manifest lists 239 files; the frozen inputs (engine_ref.json, FREEZE free_inputs_original_digest) list
   239 files; I compared the names: identical sets (raw/ prefix stripped). The manifest includes the licensed
   research/msci_manual_gross_local.csv, consistent with "one of them licensed, PC only". The claim that the store
   restored from macro-data differs in 67 files and lacks two is the lead's report; I did not verify it (no such
   restore is in the repo). The job's sha256 check against the manifest settles it either way.
8. "Same job": WRONG (M2). "Incumbent must print 1.429": right only for the free-data form (M3).
9. "(i) and (ii) ... expected to hold": right; the question's "two of three known by construction" is right only for
   those two; (iii) open (M5).
10. Running count 12 -> 13: correct (D5 item 13: 12; third-run paragraph: stays 12).
11. 4d (switch of the headline needs 7a's route): correct.
12. 4f (GATE R, same thresholds, reference from the run): correct; reference store vs live data differ, a pass is not
   guaranteed: correct and kept.

## 5. Outcomes of the proposed run and their consequence, listed before the run (7.14 item 6 (a); job 3)

G = build gates (24/24 keys off; truncation at the eight cut dates with risk2's keys on; tests ALL TESTS PASSED);
REPRO = the reproduction gate of entry item 6 (c); (i), (ii-a) 1975-89, (ii-b) 1990-2010, (iii) = RISK; RET = RETURN.

| # | Outcome | Consequence (entry item) |
|---|---|---|
| 1 | risk2 cannot be defined without editing risk.py or run.py, or without changing a definition of F1 / F3 | entry closed "not built"; no line; a later attempt is a new entry (counted) and must respect item 10 (8a) |
| 2 | A build gate G fails, or SealBreach | nothing run on real data; fix, re-run every gate; a fix changing a written definition closes the entry "not built" (8a) |
| 3 | Code check finds a MUST | fix, recheck before the run; definition change -> closed "not built" (8a) |
| 4 | The manifest file's own sha256 differs from the registered one | job STOPS before any build; nothing printed but the check (8b) |
| 5 | PC store: a file differs, is missing or is not listed | job STOPS, nothing run; no substitute store; entry closes "not run: registered inputs not available", no line; any revival is a new entry with a referee that also re-runs the incumbent and gm-3.0.0-risk and prints them beside the 2026-12-10 figures; the 7b verdict on 'risk' is never revisited (8b) |
| 6 | REPRO fails (incumbent, gm-3.0.0-risk, F1 alone or F3 alone not to the printed digits, or the CSV differs by more than 1e-8) | job stops before any risk2 book; no risk2 number exists; cause found; a fix that changes no definition allows ONE repeat of the job; a second failure closes the entry "not run cleanly" (8c) |
| 7 | Job stops after printing part of risk2's figures (crash) | treated as an error after numbers exist: one repeat, first output printed beside the second, both kept; a second failure closes "not run cleanly" (8g) |
| 8 | n of the paired test not 432, or risk2's net series identical to the incumbent's | an error for the run check (8g) |
| 9 | (i), (ii-a), (ii-b), (iii) hold; RET holds (identical excluded, #8) | 8d: line risk2 with label A |
| 10 | RISK holds; RET lb95 <= -0.10 (equal counts as not holding) | 8e: line risk2 with label B; the user is told the measured cost |
| 11 | RISK holds; RET not computable on a clean run | counts as not holding -> 8e |
| 12 | RET holds with dSR > 0 (risk2 above the incumbent), whatever p | 8d only; no claim of improvement; never called tested |
| 13 | (i) fails (tie fails) | 8f: closed "did not do what it is for", no line |
| 14 | (ii) fails in either era (tie fails; incumbent share 0 in an era = not applicable, held) | 8f |
| 15 | (iii) higher than the incumbent's (tie holds) | 8f |
| 16 | a RISK measure not computable on a clean run | counts as failed -> 8f |
| 17 | any RISK check fails while RET holds | 8f (return without the risk purpose is not a reason for a line) |
| 18 | 2011-2026 lines favour or disfavour risk2 | no consequence (8h) |
| 19 | Run check finds an error | consequence waits; fix without definition change; repeat once, old beside new; second error or definition change -> closed "not run cleanly", no line (8g) |
| 20 | Run check approves | consequence applied (8d / 8e / 8f) |
| 21 | Twelfth line: the eleven existing lines not bit-identical with risk2 added, or its code check fails | not switched on; fix; recheck (9) |
| 22 | Dry run of the live workflow fails | not switched on; fix; repeat the dry run (9) |
| 23 | GATE R fails on the first live run | risk2 rows "held, not verified"; health flag; nothing else changes; the reference is never re-made from other data by the lead (9) |
| 24 | GATE R still fails after three monthly runs | stays held; the user is told in plain words; a fix is a data entry for that line with a referee, never a change of risk2's rules (9) |
| 25 | Later: someone proposes another combination or number of F1 / F2 / F3, the limit, the floor or the target on 1975-2026 | refused by item 10 unless one of its exits applies |
| 26 | Later: one shadow line looks better live | nothing before the registered checkpoint; at it, both lines count as tries (item 10) |

Every outcome has a written consequence in the entry text below.

## 6. Labels and the first live month in plain words (job 5)

Public page (strategy page, beside the frozen book and the first risk line; never shown without both):
- Label A (outcome 9 / 12): "Shadow line. A second version of the risk rules, without the cost limit. We picked it in
  December 2026 after seeing how the first version and each of its three rules did on old data. Not tested."
- Label B (outcome 10 / 11): "Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it
  earned less per unit of risk than the main book, by more than the 0.10 we allow. We picked it in December 2026 after
  seeing how the first version and each of its three rules did on old data. Not tested."
- Under its months before the first live month: "Rules written in December 2026 after seeing 1975-2026; these months are
  not a test. Leaving out the rule that cost the most on old data makes this history look better than it would have
  been."
- Shown with it, always: its worst month and its worst fall next to the main book's, over the same months.
- First live month: "Counts from January 2027 (the position set at the end of December 2026)." (2027-02 if the entry is
  committed after the close of 31 December 2026.)
- Record page: "13 rule changes so far made after seeing results."

## 7. Entry text for gm/CHANGES.md (first entry; the lead pastes it unchanged)

```
## risk version gm-3.1.0-risk2: F1 and F3 without the cost ceiling, a second shadow line (proposed 2026-12-21 by the session lead, docs/research/weakness_check/checks/PROPOSAL_RISK2_NO_CEILING.md; reviewed and corrected by the referee, docs/research/weakness_check/checks/REFEREE_RISK2_NO_CEILING.md; registered BEFORE any code and before any number of this version; NOT IN FORCE until item 9 is done)
Why. The risk package gm-3.0.0-risk (entry "risk candidate gm-3.0.0-risk", 2026-12-10) held its three risk checks and
failed RETURN (1975-2010 Sharpe of the incumbent, the free-data form of the frozen book, 1.429 -> 1.284; lower bound
-0.263 against -0.10): consequence 7b, the shadow line 'risk'. Its described lines, which that entry forbade choosing
between, showed the fall mainly with F2, the cost ceiling (Sharpe 1975-1989 / 1990-2010: incumbent 1.219 / 1.578,
F1 alone 1.211 / 1.510, F2 alone 1.113 / 1.421, F3 alone 1.256 / 1.567; 2011-2026: incumbent 0.373, F1 alone 0.381,
F2 alone 0.313, F3 alone 0.346, package 0.315). F2's own reason was "a convention, not a finding". The two plumbing
faults of the review remain in the frozen book: the 5x limit counts face value (it cut 65% of the months of 2011-2026;
the book ran at 7.2% volatility against 10%) and pinned markets are sized as safe (fx_brl 1999-01, -9.89% of capital).
F3 answers the first and F1 the second. The user's word of 2026-12-20 opened this registration; it approves no content.
STATUS OF THIS VERSION, fixed now: it is chosen AFTER the first package's result and after the F1 / F2 / F3-alone lines
of 1975-2010 and 2011-2026 were printed. This departs from the intent of item 5 of the first entry ("never chosen
between"), which bound only that entry's consequence (its 7g); the departure is declared and counted here. Nothing of
1975-2026 is evidence for it; the deciding run below fixes a label only; it is never called tested; its only test is its
live months at a registered checkpoint, where 'risk' and 'risk2' count as two tries.
No registered rule, verdict, pass mark or locked data changes: the frozen book (A2-final, gm-2.0.4-candidate-x1) stays
the headline and the book of record; the holdout verdict, the planning Sharpe 0.37, the Core / Incubator classes, the
7b verdict and the label of 'risk' stay as they are. So the user's yes is not required (7.14 item 6 (b)); she is told in
plain words.
1. Definition. RISK2 = gm.config.variant(gm.config.A1_INCUMBENT, name="gm-3.1.0-risk2", vol_floor = deep copy of
   tools.gm_risk.risk.VOL_FLOOR, gross_weights = deep copy of tools.gm_risk.risk.GROSS_WEIGHTS), no cost_ceiling key.
   F1 and F3 are exactly items 2 and 4 of the first entry (same numbers, same name lists, same groups, same weights);
   every clause of item 2 that names F2 is void because F2 is absent (v* is still returned as 'vol', v as 'vol_raw').
   Nothing is fitted and no number is new. The config hash is printed before any run.
2. Code. gm/ is not edited. tools/gm_risk/risk.py (gm-3.0.0-risk, code 1.0.0) and tools/gm_risk/run.py stay
   byte-identical (their sha256 printed by every job); risk2's wrappers are risk.py's own (installed(), keys read
   from the config). RISK2 and the PC job are defined in new files (e.g. tools/gm_risk/risk2.py and a PC job under
   tools/bbgq/jobs/). If risk2 cannot be defined or run without editing risk.py, run.py or a definition of F1 or F3,
   the entry closes "not built" (item 8 (a)). The first entry's build gates apply to RISK2: (a) the 24 reproduction
   cells unchanged with the wrappers installed and the keys off; (b) the truncation test at the eight registered cut
   dates with RISK2's keys on; (c) tests/run_tests.py ALL TESTS PASSED; (d) an independent code check
   (weakness_check/checks/CHECK_RISK2_CODE.md) by an agent that neither proposed, refereed nor built it.
3. No number of RISK2 on real data is computed by anyone before the deciding job of item 6. Until the run check of
   item 7 approves, every test of RISK2 or of its live line uses invented data only.
4. Inputs. The deciding job runs ON THE PC, on the free-input store of the frozen record (local\work\free, the
   239 files whose names equal tools/bbgq/engine_ref.json "inputs"), checked file by file against
   tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt (239 "path sha256" lines; manifest sha256
   ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76). Any file that differs, is missing or is not listed:
   the job STOPS before any build (item 8 (b)). No other store is used. Inputs are built as gm_risk run.py build_inputs
   builds them: the free-data form, NO A1 panel cells (added = {}), design inputs cut at the seal, live inputs uncut.
   The job prints the platform (Python, numpy, pandas versions) beside the first run's, the gm file hashes against
   FREEZE_2026-11-28.json and engine_ref.json (must be IDENTICAL), and the sha256 of every tools/gm_risk file it imports.
5. Reproduction gate, BEFORE any RISK2 book is run. The job re-runs, at k = 1, costs x1: the incumbent (A1_INCUMBENT,
   free-data form), gm-3.0.0-risk (RISK_CANDIDATE), F1 alone and F3 alone, sealed design run and seal=None run. It must
   reproduce the 2026-12-10 report (RISK_RUN_REPORT.txt) to its printed digits: for each of the four books the
   1975-1989 and 1990-2010 Sharpe (3 decimals; incumbent 1.219 / 1.578, i.e. 1.429 over 1975-2010); for the incumbent
   and gm-3.0.0-risk (i) to 5 decimals with market and month, (ii) both eras to 4 decimals, (iii) to 5 decimals, and
   RETURN n 432, dSR -0.1457, lb95 -0.2634, p 0.9574; and gm-3.0.0-risk's seal=None monthly net series 2011-01..2026-09
   must equal docs/research/global_macro/review_2026-12-10/risk_run/candidate_net_2011-01_2026-09.csv (sha256
   7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4) within 1e-8 in every month. Each reproduced figure
   is printed beside the 2026-12-10 figure. Any failure: the job stops, no RISK2 book is run (item 8 (c)). These runs
   are reproductions, not trials: they are not written to gm/trials.csv.
6. The deciding run (after item 5 passes, in the same job). Candidate = RISK2; incumbent = the run of item 5. Every
   definition, measure, tie rule and threshold is item 6 of the first entry, word for word, with "candidate" = RISK2
   and "F3 weights" for RISK2:
   RISK, all three must hold. (i) largest single-market loss over 1975-01..2010-12 (strictly above the incumbent's; a
   tie does not hold; five largest of each book printed). (ii) share of earning months cut by the 5x limit (own
   weighted gross after the per-market cap above 5.0), 1975-1989 and 1990-2010, strictly lower in both (an era where
   the incumbent's share is 0 counts as held). (iii) cost per unit of risk, not higher (a tie holds). (i) and (ii) are
   implementation checks expected to hold (F1 alone and F3 alone produced them in the first run) and are not evidence.
   (iii) is OPEN: in the first run F1 alone gave 0.10193 and F3 alone 0.11142 against the incumbent's 0.10946, and F2,
   which lowered (iii) in the package, is absent.
   RETURN: r = gm.stats.paired_sr_test(rb = incumbent net, rc = RISK2 net, n = 10000, block = 6,
   seed = gm.config.TEST_SEED) on the common earning months 1975-01..2010-12 of the sealed run (432 expected); holds if
   r is 'identical' or r['lb95'] > gm.config.NI_MARGIN (-0.10), strictly. gm.stats.noninferiority H2 and H3 printed,
   not gating; H3 also at 10% realised volatility.
   Reported, no gate, old beside new: era statistics (return, volatility, Sharpe, worst month, worst fall, skew,
   kurtosis) of the incumbent, gm-3.0.0-risk, F1 alone, F3 alone (reproduced) and RISK2; RISK2's F1 market-months per
   era and market; unweighted and weighted gross notional per era. Then, described only (spent): the same for
   2011-01..2026-09 from the seal=None runs. No comparison of RISK2 with gm-3.0.0-risk is printed as a test: RISK2
   leaves out the rule that lowered the package's Sharpe most, so it is expected by construction to do better on these
   data. GATE R reference: RISK2's monthly net series 2011-01..2026-09 from its seal=None run, written to
   docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv, path and sha256 printed; the
   file committed must have that sha256. Trial log: two rows (RISK2 design, RISK2 seal=None) appended by the lead to
   gm/trials.csv with family 'risk' (never 'book' or 'pod'); the book / pod digest (103 rows) printed before and after,
   unchanged.
7. Independent check of the run (weakness_check/checks/CHECK_RISK2_RUN.md) by an agent that neither proposed, refereed,
   built nor ran it, recomputing every deciding number with its own code, BEFORE any consequence is applied.
8. Consequences, fixed now (old: the first package and the incumbent are printed beside RISK2 in every case):
   a. RISK2 cannot be defined or built without a change of risk.py, run.py or a definition of F1 / F3, or a build gate
      or the code check cannot be passed without such a change: closed "not built", no line.
   b. The manifest or the PC store does not match (item 4): nothing is run; closed "not run: registered inputs not
      available", no line. No substitute store. A later attempt is a new entry with a referee, counted, which must also
      re-run the incumbent and gm-3.0.0-risk on its store and print them beside the 2026-12-10 figures; the 7b verdict
      on 'risk' is never revisited.
   c. The reproduction gate fails (item 5): no RISK2 number exists; the cause is found; a fix that changes no written
      definition allows ONE repeat of the job; a second failure closes the entry "not run cleanly", no line.
   d. RISK holds and RETURN holds (also when RISK2's Sharpe is above the incumbent's, whatever p): the twelfth line
      'risk2' of the live strategy record, label A: "Shadow line. A second version of the risk rules, without the cost
      limit. We picked it in December 2026 after seeing how the first version and each of its three rules did on old
      data. Not tested." No claim of improvement is made.
   e. RISK holds and RETURN does not (lb95 at or below -0.10, or RETURN not computable on a clean run): the same line,
      label B: "Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it earned less
      per unit of risk than the main book, by more than the 0.10 we allow. We picked it in December 2026 after seeing
      how the first version and each of its three rules did on old data. Not tested." The user is told the measured
      cost.
   f. Any of (i), (ii) in either era, (iii) fails, or cannot be computed on a clean run, whatever RETURN shows: no
      line; closed "did not do what it is for".
   g. The run check finds an error, or the job stops after printing part of RISK2's figures, or n is not 432, or
      RISK2's net series is identical to the incumbent's: the consequence waits; the error is fixed without changing
      any written definition and the job is repeated once, the first output printed beside the second and both kept; a
      second error, or a fix that needs a definition change, closes the entry "not run cleanly", no line.
   h. The 2011-2026 lines change no consequence, whichever way they fall.
   i. In every case: never called tested; the frozen book stays the headline; a switch of the headline to either
      shadow line needs what item 7a of the first entry needs (a registered live checkpoint of at least 120 live months
      as 7.10 item 4, then the user's yes, or a new numbered sub-section of TESTING_PROTOCOL section 7 with a referee
      and the user's yes, counted), and at any such checkpoint 'risk' and 'risk2' are two tries (Holm over both).
9. The live line (only under 8d or 8e). Built AFTER item 7 approves: tools/gm_live/record.py (new version) adds the
   twelfth line 'risk2' = RISK2 at k = 1, seal=None, on the same inputs and with the same data entries as 'risk' (E1,
   the D2 fallback, D3, D4, D5); D5 item 6's list of engine lines reads "book, base, trend, carry, econ, value, risk,
   risk2" (an existing rule carried to a new line; not counted). The gm_risk wrappers are installed only around this
   run and removed after it. Tests: the eleven existing lines bit-identical with 'risk2' added (real data, after item
   7); full suite ALL TESTS PASSED. Then an independent code check, a dry run of the live workflow
   (gm_live_d4_dry.yml, with --store --d5), the switch-on (three copies of each changed workflow kept in step, "[skip
   actions]"), and the first monthly run started by hand or by schedule.
   GATE R: item 3 of the strategy-record entry, same thresholds, against the csv of item 6 (189 months). Until a run
   passes it, the line's rows are "held, not verified"; a fail changes nothing else and the reference is never
   re-made from other data. If it still fails after three monthly runs, the user is told; a fix is a data entry for
   that line with a referee, never a change of RISK2's rules. A pass is not guaranteed: the reference is made on the
   PC store (with the licensed MSCI file); the live line runs on refreshed free data (country-fund path for the 14
   MSCI markets).
   First live month: let T be the time this entry's commit is on origin/main. The first live month is the earning
   month after the first month-end whose last NYSE close is after T (entry on origin/main before 2026-12-31 21:00 UTC:
   2027-01, decided at the 2026-12 month-end, as for 'risk'; otherwise 2027-02). Code and runs after T do not move it.
   Earlier rows are computed only after item 7 and shown as "before the rules were written", never as live.
   Shown: always beside the frozen book and the line 'risk', never alone; months from 2011-01 (the saved series, then
   the run's own months) under the sentence "Rules written in December 2026 after seeing 1975-2026; these months are
   not a test. Leaving out the rule that cost the most on old data makes this history look better than it would have
   been."; its worst month and worst fall beside the main book's over the same months; 1975-2010 not shown. No
   planning Sharpe, no health bands, no weekly estimate.
10. No further risk versions on history. Whatever RISK2's result, no further version that adds, drops, combines or
    re-numbers F1, F2, F3, the volatility estimate or its floors, the per-market cap, the 5x limit or its weights, the
    10% target or the book scaler is registered on data of 1975-2026. Exits, only: (a) the registered live checkpoint
    of 'risk' and 'risk2' (item 8 (i)); (b) a code or data error in F1, F2 or F3, fixed under the error clauses without
    changing a written definition; (c) a fault of a new kind: a loss, limit or cost event in LIVE months (from 2027-01)
    that the review (REVIEW.md W1-W9, diagnostics Q1-Q15) and the first entry did not describe, named with its live
    month in a new entry whose referee confirms it is new BEFORE any history number of a fix is computed; such a fix is
    counted. Neither 'risk' nor 'risk2' is dropped, relabelled or hidden because of the other's results before that
    checkpoint.
11. Set-aside markets (B3), if the user allows that run: its own registration decides whether it reports the risk lines;
    if it reports either, it reports both and the incumbent, described only (B3 cannot promote either), and the F1 group
    and F3 weight of each new market are fixed by class (equity, currency, commodity; 2-year 0.2; 5-year 0.5; 10-year
    1.0; 30-year 2.0) in B3's registration before any B3 number.
12. Running count of rule changes made after a result (7.14 item 6 (d)): 13 from this entry (12 + this version, chosen
    in sight of the first package's result and its F-alone lines). It counts once, whatever the outcome: 8d or 8e adds
    nothing further; 8a, 8b, 8c, 8f or a "not run cleanly" close does not lower it. gm_site/web/record.html states
    "13". Every report of this entry prints the count.
13. Order of work, nothing skipped: (1) this entry committed (the clock of item 9 starts); (2) builder (Opus, neither
    proposer nor referee): risk2 config, PC job, tests on invented data, gates of item 2; (3) independent code check
    CHECK_RISK2_CODE.md approved; (4) the PC job queued, read back identical before queuing, run once (items 4-6);
    (5) independent run check CHECK_RISK2_RUN.md (item 7); (6) consequence applied (item 8); (7) under 8d / 8e only:
    the live line built, code-checked, dry-run, switched on (item 9).
14. Each later RESULT paragraph appended below this entry prints:
    (a) build: commit, new files and versions, sha256 of risk.py and run.py (unchanged), RISK2 config hash, gates (a)-(c)
        of item 2 with counts, tests run;
    (b) code check: file, commit, verdict, MUST / SHOULD items and their closure, planted defects caught;
    (c) PC run: job name and run time, platform beside the first run's, manifest lines (PASS, 239 / 239 / 0 / 0), gm code
        vs freeze IDENTICAL, the reproduction table (2026-12-10 figure beside the reproduced figure, PASS / FAIL each),
        then (i), (ii) both eras, (iii) and RETURN (n, dSR, lb95, p) for incumbent and RISK2 with the decision and the
        consequence letter, the reported lines old beside new, the 2011-2026 lines, the GATE R reference path and
        sha256, the two trial rows and the book / pod digest before and after, the running count 13, and a short
        summary in plain words;
    (d) run check: file, commit, verdict, the recomputation table;
    (e) consequence applied: the label as it appears on the site;
    (f) live line: build commit, eleven lines bit-identical evidence, code check, dry-run id, switch-on commit, first
        live run id with GATE R figures (months compared, correlation or largest difference) and the line's status.
```

## 8. Note for the user (plain words)

You allowed a second version of the risk rules that leaves out the cost limit. It is allowed only as a side line to
watch next to the main book, never as proof that it works: we picked it after seeing that the cost limit hurt most on
old data, and picking that way makes its history look better than it really was. One more run on your PC decides only
its label (and whether it gets a line at all: it can still fail one of its own risk checks). From January 2027 its real
months count. After this, no more variants of the risk rules are tried on old data; the next change has to come from
what the live months show. This is the 13th rule change made after seeing results.

---

## ADDENDUM RULING 2026-12-21

Asked by the session lead after the build (commit a8703bd; entry pasted at fa3f5c1). Written before the independent
code check and before any RISK2 number on real data exists. I pulled main at a70f92a and checked each fact myself.
I wrote no code and ran nothing from tools/gm_risk or tools/bbgq/jobs. The only things I ran were sha256 comparisons
of files, and tests/gm_sources_smoke.py at a8703bd~1 and at HEAD without a cache.

### A. Facts checked

FACT 1 (the PC store holds 17 converted files): CONFIRMED.
- tools/bbgq/build_engine.py (lines 200-230) rewrites every binary .xls input as xlsx bytes under the same name. Before
  shipping it, each converted file must read back identically with every pd.read_excel call gm makes on it. For each
  file, the zip's inputs_manifest.json records "original_sha256", "sha256" (the bytes shipped), "converted" (text) and
  the list "converted".
- The manifest holds 17 .xls files: research/cb_au_f2_hist.xls and the 16 eia_{cl,ho,ng,rb}{1-4}.xls.
- I recomputed gm_engine.original_digest (tools/bbgq/lib/gm_engine.py line 711) over the 239 lines of
  INPUT_MANIFEST_2026-12-10.txt. It gives 378d65b09c23d2342b4020071da030dc633dc936ffd520525a5b41283a204414, which is
  FREEZE_2026-11-28.json's free_inputs_original_digest. So the manifest holds exactly the ORIGINAL bytes of the frozen
  record's inputs, and the PC store is that record's store in its shipped form.
- On branch macro-data-pin-264d0a2 (= the restored cache), all 17 .xls originals equal the manifest.

FACT 2 (the cloud store): CONFIRMED.
- Against the manifest, macro-data-pin-264d0a2 has 170 files equal, 67 different (all Y_ Yahoo monthly files) and 2
  missing: research/RBI_CALLMONEY_M.csv and research/msci_manual_gross_local.csv.
- gm/data/RBI_CALLMONEY_M.csv equals the manifest's line (9bb122c9...).
- Build log docs/research/global_macro/review_2026-12-10/risk2_run/build_gates_cloud_2026-12-21.txt:
  - gate (a) in the cloud: wrapped = unwrapped 24 of 24, and 1 of 24 against engine_ref.json (both forms);
  - gate (b): truncation at 8 of 8 cut dates, 0 differing stages, PASS/FAIL and cell counts only;
  - tests/gm_risk2_smoke.py --full: 85 passed, 0 failed.
- Gate (c) without a cache: tests/gm_sources_smoke.py fails T6 ("local holidays") at a8703bd~1 AND at HEAD, with the
  same failure line. Between those commits nothing under tools/gm_live, gm/, tests/gm_sources_smoke.py or
  tests/gm_store_smoke.py changed. The cache form (gm_store_smoke T2, gm_sources_smoke T9) I could not run (no cache
  here); the code check must.

FACT 3 (first run's platform; 1.429 / 1.284): CONFIRMED as a fact, CORRECTED as a gate.
- RISK_RUN_REPORT.txt records no Python or library versions.
- engine_ref.json's "libraries" (python 3.13.18, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, xlrd 2.0.2; made
  2026-11-27) belong to engine_ref.json's own run, not to the risk run of 2026-12-10.
- The 1975-2010 Sharpe of the incumbent and gm-3.0.0-risk (1.429 / 1.284) is not a report line. It is in the entry's
  RESULT paragraph and was recomputed by CHECK_RISK_RUN.md to 1.4292 / 1.2835.
- Item 5 names it ("i.e. 1.429 over 1975-2010"). I rule it a gated figure (see C3).

FACT 4 (trial rows): CONFIRMED.
- The job appends the two rows to a temporary copy of lib\gm\trials.csv through run.py append_trials, prints the
  digest before and after, and prints the two CSV lines for the lead.

### B. Rulings

R1. Item 4: option (i), tightened. The rule is in the addendum text below.
- It checks what the engine reads (the converted bytes, against the zip's own record) and ties that record to the
  freeze through original_digest. So the check reaches back to the registered originals by the same route the frozen
  holdout run used.
- Option (ii) would hash files the engine never opens, which proves nothing about the run. Option (iii) would close
  the entry over a description error.
- The reproduction gate of item 5 remains the check on what the engine actually computes from these bytes.

R2. Gate (a) is met by BOTH:
- the cloud form already logged (wrappers installed with the keys off = unwrapped, 24 of 24); AND
- the PC job gm_risk2_gate_a_v1 on the PC store: 24 of 24 against engine_ref.json with difference 0, wrappers
  installed and keys off, under the input check of R1. It must pass and its report must be committed BEFORE the
  deciding job is queued.
- A failure follows item 8 (a): fix, re-run every gate, no RISK2 run.

R3. Gate (b), run on the restored cache, is accepted.
- Truncation is a property of the code, not of the store.
- Item 3 is read as: no RETURN, COST, RISK or other performance figure of RISK2, and no figure from which one follows.
- A positions-only comparison printed as PASS/FAIL with cell counts is not such a figure. Neither is the count of F1
  floored market-months: F1 is the first package's rule, whose counts were already printed.
- No repeat on the PC is required.

R4. Gate (c) is met in this form:
- the full suite shows no failure except named tests that fail with the same lines at a8703bd~1 on the same inputs,
  in code and test files the build did not change; AND
- tests/gm_risk2_smoke.py --full passes all its checks.
- The code check runs both commits on both input forms (no cache; restored cache) and lists the failing test ids.
- This exception covers the deciding run only. Item 9 (the live line) needs ALL TESTS PASSED with no exception,
  because the failing tests (gm_sources T6/T9, gm_store T2) belong to D4/D5, the live record's own code. The full
  suite passed all 1,270 checks at the D5 switch-on (2026-12-13), so the lead finds the cause in a separate piece of
  work, outside this entry.

R5. The platform is printed as the job does it now:
- "first risk run: not recorded";
- engine_ref.json's versions, labelled as engine_ref.json's.

R6. 1.429 and 1.284 become GATED figures. The gate is then 22 figures plus the csv. Code change in C3.

R7. Trial rows as the job does it now, with the conditions in the text below.

R8. Count: this addendum changes no definition of RISK2, F1, F3, a measure, a pass mark, a verdict or locked data.
It corrects item 4's description of the store and states how items 2, 3 and 5 are read. It is written before any
RISK2 number and before the code check. It is not a rule change made after a result, so the count stays 13.

### C. What the jobs must do (the builder changes them; CHECK_RISK2_CODE.md covers this addendum)

C1. Both PC jobs (gm_risk2_v1.py, gm_risk2_gate_a_v1.py) replace the file-by-file manifest check with the check of
addendum item 1, steps (a)-(g), in that order:
- every STOP happens before any input is built;
- the job prints each step's result;
- it prints the counts "exact N, converted by record M" (222 / 17 expected, printed, not required);
- it prints the zip's sha256;
- risk.py and run.py stay byte-identical, so the job must not call run.check_manifest on the PC store.

C2. Tests on invented data (tests/gm_risk2_smoke.py) for each STOP of addendum item 1, and one PASS case:
- a converted file not in the zip's "converted" list -> STOP;
- a converted file whose bytes differ from the zip's "sha256" -> STOP;
- a zip whose original_digest differs from the freeze -> STOP;
- a non-.xls file that differs -> STOP;
- zip missing -> STOP;
- a file not listed -> STOP;
- a file missing -> STOP;
- a store with 222 exact files and 17 recorded conversions -> PASS.

C3. gm_risk2_v1.py moves INFO_1975_2010 into the gate. The 1975-2010 Sharpe of the incumbent and gm-3.0.0-risk,
formatted to 3 decimals, must equal "1.429" and "1.284". The gate is then 22 figures plus the csv. The test for a
planted mismatch covers both.

### D. Addendum text for gm/CHANGES.md (paste unchanged directly under the entry "risk version gm-3.1.0-risk2")

```
ADDENDUM 2026-12-21 to the entry "risk version gm-3.1.0-risk2" (referee's ruling on the build's findings,
docs/research/weakness_check/checks/REFEREE_RISK2_NO_CEILING.md section "ADDENDUM RULING 2026-12-21"; written BEFORE
the independent code check and before any number of RISK2 exists; it changes no definition of RISK2, F1, F3, a
measure, a pass mark, a verdict or locked data, so it is not a rule change made after a result: running count 13,
unchanged).
Found by the build (a8703bd) and checked by the referee:
- the PC store local\work\free holds 17 of the 239 files (the 16 EIA files eia_{cl,ho,ng,rb}{1-4}.xls and
  cb_au_f2_hist.xls) as xlsx content under the same name, because the PC has no xlrd (tools/bbgq/build_engine.py);
- the zip work\free\gm_free_inputs.zip records, for every file, original_sha256 and the sha256 of the bytes shipped,
  and lists the converted files;
- the 239 lines of INPUT_MANIFEST_2026-12-10.txt give gm_engine.original_digest = 378d65b09c23d2342b4020071da030dc
  633dc936ffd520525a5b41283a204414 = FREEZE_2026-11-28.json free_inputs_original_digest.
So item 4's file-by-file check, as written, would stop on the frozen record's own store. Items 2, 3, 4, 5 and 8 (b)
are read as follows.
1. Item 4, input check (both PC jobs, gm_risk2_v1 and gm_risk2_gate_a_v1), in this order, every STOP before any input
   is built:
   (a) the manifest file's sha256 = ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76;
   (b) work\free\gm_free_inputs.zip exists and its inputs_manifest.json can be read (zm); its sha256 is printed;
   (c) gm_engine.original_digest(zm) = the freeze record's free_inputs_original_digest (378d65b0...);
   (d) zm's file set = the manifest's 239 paths (raw/ prefix mapped as engine_ref.json maps it), and for each,
       zm original_sha256 = the manifest's sha256;
   (e) every file on disk under work\free\raw and work\free\research is listed; none of the 239 is missing;
   (f) each file is "exact" if its sha256 = the manifest's, or "converted by record" if ALL of these hold: its name
       ends in .xls; it is in zm["converted"]; zm's entry for it carries "converted"; and its sha256 on disk = zm's
       "sha256" for it. Any other file that differs: STOP;
   (g) printed: exact N, converted by record M (222 / 17 expected).
   A STOP in (a)-(f) is item 8 (b) ("not run: registered inputs not available"). No other store, no original files
   placed beside the store, no other conversion. Item 5's reproduction gate remains the check that the engine
   computes the 2026-12-10 figures from these bytes.
2. Item 2 gate (a) is met by both:
   - the cloud form logged in docs/research/global_macro/review_2026-12-10/risk2_run/build_gates_cloud_2026-12-21.txt
     (wrappers installed with the keys off = unwrapped, 24 of 24); and
   - the PC job tools/bbgq/jobs/gm_risk2_gate_a_v1.py: 24 of 24 reference cells against engine_ref.json, difference
     0, with the wrappers installed and the keys off, under the input check of item 1. It runs no risk config.
   That job passes, and its report is committed, BEFORE the deciding job is queued. A failure follows item 8 (a).
3. Item 2 gate (b): the truncation test with RISK2's keys on, run on the store restored from macro-data 264d0a2
   (8 of 8 cut dates PASS, positions only, PASS/FAIL and cell counts printed), is accepted. Truncation is a property
   of the code. Item 3 is read as: no return, cost, risk or other performance figure of RISK2, and no figure from which
   one follows, before the deciding job. Positions compared and printed only as PASS/FAIL and cell counts, and counts of
   F1's floored market-months, are not such figures.
4. Item 2 gate (c), for the deciding run only: the full suite shows no failure except named tests that fail with the
   same lines at a8703bd~1 on the same inputs, in code and test files the build did not change; and
   tests/gm_risk2_smoke.py --full passes all its checks. Known at this addendum: without a cache gm_sources_smoke T6;
   with the restored cache gm_store_smoke T2 and gm_sources_smoke T9. The code check runs both commits on both input
   forms and lists the test ids. Item 9 (the live line) needs ALL TESTS PASSED with no exception: those tests belong to
   D4 / D5, the live record's own code, and their cause is found in a separate piece of work.
5. Item 4, platform: the job prints the PC's versions beside "first risk run (2026-12-10): not recorded" and beside
   engine_ref.json's versions, labelled as engine_ref.json's (made 2026-11-27).
6. Item 5: the 1975-2010 Sharpe of the incumbent and of gm-3.0.0-risk is GATED to 3 decimals: 1.429 and 1.284 (source:
   the RESULT paragraph of the entry "risk candidate gm-3.0.0-risk"; CHECK_RISK_RUN.md recomputed 1.4292 and 1.2835).
   The reproduction gate is then 22 figures plus the 2011-2026 csv within 1e-8.
7. Item 6, trial log:
   - the job appends the two RISK2 rows to a temporary copy of lib\gm\trials.csv (digest before and after printed,
     book / pod rows 103, unchanged) and prints them as CSV lines;
   - the lead appends those lines verbatim to gm/trials.csv in one commit, after which tests/holdout_smoke.py passes;
   - the run check confirms the appended lines equal the printed ones byte for byte.
8. Code changes needed (the builder makes them; the independent code check CHECK_RISK2_CODE.md covers this addendum):
   - items 1 and 6 in the PC jobs;
   - tests on invented data for each STOP of item 1 (a)-(f) and one PASS case with 17 recorded conversions;
   - a planted mismatch of each of the two figures of item 6.
   risk.py and run.py stay byte-identical; the jobs do not call run.check_manifest on the PC store.
Running count of rule changes made after a result: 13.
```

### E. In plain words

The PC holds the right data, but 17 old-format spreadsheets were saved in a newer format so the PC could open them.
The rule as written would have stopped the run over that. The ruling accepts those 17 files only when the PC's own
record shows they came from exactly the registered originals. The run must also first reproduce the old results,
including the two headline figures 1.429 and 1.284. Nothing about the new version has been measured yet, and the
count of rule changes stays at 13.
