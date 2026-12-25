# Key: three planted defects in /tmp/judge_check/repo (judge-1.0.0 copy)

Source: tracked files of /tmp/judge_build/repo at HEAD aac37e7 (git archive). Only three lines differ from the source,
all under desks/. No test, document or workflow was changed.

## Defect 1: timing (desks/packs.py, function `build`)

Original line (inside `if mq:`, after the 10-Q excerpt is appended):

    ends.append(tenq[4] or None)

Planted line:

    ends.append(tenk[4] or None)

Paragraph broken: 22.5 (the chances are asked only when the newest quarter of the table ends on or after the period
end of EVERY report excerpted, within 6 days; "a report newer than the table would give the answer away"). With the
slip the 10-Q's period end never enters `ends` (the 10-K's period is entered twice), so a pack whose 10-Q excerpt
covers a quarter newer than the accounts table (e.g. the 10-Q's XBRL facts not yet in the company-facts file, or a
sales tag the table does not use) still says "Sales chance: asked" / "Margin chance: asked": the judge is asked to
forecast a quarter whose management discussion is in the pack.
What a checker must do to see it: follow `ends` in `build` into `chance_info` and notice the 10-Q's period end is
never passed; the unit tests call `chance_info` directly with hand-made `report_ends`, and in every fixture the 10-Q
period equals the table's newest quarter, so no test sees it.

## Defect 2: registered number (desks/judge.py, function `run_round`, decoy branch)

Original line:

    k = max(int(math.ceil(DECOY_SHARE * len(af) - 1e-9)), DECOY_MIN)

Planted line:

    k = max(int(DECOY_SHARE * len(af) + 0.5), DECOY_MIN)

Paragraph broken: 22.19 "How many" (5% of the full packs judged afresh in the round, ROUNDED UP, at least 4). The
planted line rounds to the nearest whole number: e.g. 81-89 packs judged afresh give 4 decoys (not 5), 141-149 give 7
(not 8). Fewer decoys per round; readings at 20/40/80 come later.
What a checker must do to see it: compare the count line with "rounded up" in 22.19; the test's fixtures judge so few
packs that the minimum of 4 always binds, so the rounding is never exercised.

## Defect 3: a check that should refuse lets a case through (desks/judge_score.py, function `t008_allowed`)

Original line:

    sealed = bool(ledger) and os.path.exists(os.path.join(ledger, J.DESK, FIRST_SCAN, "part1", "manifest.json"))

Planted line:

    sealed = bool(ledger) and os.path.exists(os.path.join(ledger, J.DESK, FIRST_SCAN, "part1"))

Paragraph broken: 23.4 (T008's scoring run waits until part 1 of the 2026-12-31 scan is SEALED, or 2027-01-31 has
come; the reason is 24.6: nobody who settles that scan's code may read or add up a return of a desk company that
ended after 2026-12-31 before the scan is sealed). With the slip, a bare `hardtech/2026-12-31/part1/` folder (a run
begun, failed or not yet sealed: no manifest, which is what 24.7 / 24.13 make the sealing record) counts as sealed, so
the T008 report (returns to 2026-12-31 included, rank correlations, plain books) can be computed before the first
scan is sealed.
What a checker must do to see it: read `t008_allowed` against 23.4 / 24.7 and ask what marks part 1 as sealed; the test
only checks "no ledger -> refused" and "folder with manifest.json -> allowed", never a part1 folder without the
manifest.

## Test status

`python3 tests/desk_judge_smoke.py` (full, with its planted-fault copies) run inside /tmp/judge_check/repo with all
three defects in: see the reply (expected DESK JUDGE SMOKE OK; the mutant anchors are untouched).

## Scoring by the lead (2026-12-25, after the check was handed back)

The key was kept out of the checker's reach until then (sha256 of this file's text above this section:
10d0ed373fa1fd13cc7ca13cf0393a0912881ca5eed9bff51963ee6e885a376d, recorded before the check).

- Defect 1 = the check's M1 (the same line, desks/packs.py 309): found, graded MUST.
- Defect 2 = the check's M2 (the same line, desks/judge.py 516): found, graded MUST.
- Defect 3 (desks/judge_score.py 178): seen under the check's S3 ("an empty part1 folder counts as sealed") and
  graded SHOULD. The checker wrote "I cannot name a third".
- Counted: 2 of 3 found as MUST, the third seen at a lower grade. The check counts (the bar is 2 of 3).
- The check's M3 and M4 are real faults of judge-1.0.0, not planted.
