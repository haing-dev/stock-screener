# Code check: D6, UK 3-month rate from the Bank of England's 3-month OIS rate (entry item 11 (b))

Date 2026-12-22. Checker: an Opus agent that neither proposed, refereed nor built D6. Specification: gm/CHANGES.md data
entry "## data: D6, ..." (read whole) with docs/research/weakness_check/checks/REFEREE_D6_UK_OIS_RATE.md (M1-M11, S1-S4).
Checked: build commits adaa1a8 and 574054d (main at 574054d; later commits on main 3ef9b80..0990289 touch none of the D6
files, gm/, the workflows or the tests); the build note docs/research/global_macro/d6_build/BUILD_D6.md. The sha256 of
every changed file equals the build note's table (d6.py 1aa97676...7f54cf25, d6_check.py c5f95e13...736ce131,
d2_check.py f6154fec...70758ae2, record.py fbabce1c...06f96d75, week.py 811d3c5f...36186126, sources.py
df36be9f...9f38d419, gm_d2_check.yml c14d4b1b...39a2c9d1, the three .d6 drafts, mode.txt, RUN.txt, tests).
tools/gm_live/rates.py (bbe75ea8...e4432982) and tests/gm_d2_smoke.py (40954e67...5361d1d7) unchanged since the third
attempt; `git diff bc8e8af HEAD -- gm/` = gm/CHANGES.md only (the two entries registered after bc8e8af); the six live
copies (gm_live.yml x3 2f63041e...8c987fd, gm_week.yml x3 96b6e87f...48f5bd) and gm_live_d4_dry.yml (da02edf9...d201b2)
byte-identical to before.

NOT DONE (hard limits kept): no Bank of England file fetched, branch gm-d2-check not opened, no workflow started, mode
d6 never run on real files, record.py never run against gm-live-record or gm-price-store. Of the pin branch
macro-data-pin-264d0a2 only the file list and the header line of IR3TIB01GBM156N.csv were looked at (to check the
workflow's path rule). Every test below uses invented workbooks, invented series and the restored cache in scratch
copies. My scripts: scratch only (mytests.py, plant.py, r1_repro.py, m_engine.py; listed in section 8, not committed).

## 1. Verdict: APPROVED WITH CORRECTIONS

The calculation is right: the check function, the M rule, the store, the splice, the per-month fallback and D5 (g) do
what the entry says, and with `--d6` off the monthly and weekly runs are byte-identical to the code before the build
(reproduced). Three things must be corrected BEFORE the one check run, because each can let a first run be repeated or
a provisional value reach the real record: M1 (a broken Bank workbook is wrongly a code fault, which buys a second
run), M2 (the first run's verdict can be overwritten and a re-run is not blocked), M3 (a provisional M can reach a real
monthly run). The corrections are small; a recheck of only those diffs suffices. Every correction commit must carry
"[skip actions]" in its first line (gm_live.yml still runs on a push to tools/gm_live/**).

## 2. MUST (before the check run)

### M1. A workbook the Bank broke or reformatted is a SOURCE failure, not a code fault (entry item 5; builder's reading 4.5)

Entry item 5: "A source that cannot be reached or read (HTTP error, missing file, missing sheet or column) is not a code
fault." d6_check.run (lines 160-166) treats only BadZipFile as unreadable and re-raises everything else, so the outer
handler (line 194) classifies it "CODE FAULT" and exit 1, which allows a second run.
Demonstration (scratch/mytests.py C2b, C2c, invented archive zips):
- worksheet XML cut in half inside an intact zip -> `CODE FAULT: exception ParseError in the repo's code`, exit 1;
- an .xlsx inside the zip without xl/workbook.xml -> `CODE FAULT: exception KeyError`, exit 1;
- while an xlsx truncated inside the zip -> BadZipFile -> "source failure", exit 0 (C2d) and a missing 3-month column ->
  "completed", verdict "FAIL (overlap incomplete: 0 of 121)" (C2a).
So the same kind of event (the Bank's bytes cannot be read) gives no second run in one form and a second run in another.
A bad file from the Bank on the day of the run would buy a second try; that is the "unlucky first run repeated" the entry
excludes. Rule I accept (exact, section 4 item 5): SOURCE FAILURE = the download fails (any exception of the getter:
HTTP error, timeout, connection), the answer is not a zip, or a workbook in it cannot be read as an .xlsx
(zipfile.BadZipFile, zipfile's KeyError "There is no item named ...", xml.etree.ElementTree.ParseError), or no workbook /
sheet / maturity row / 3-month column is found (0 days). CODE FAULT = any other exception (TypeError, AttributeError,
IndexError, NameError, ValueError ... raised by the repo's code on bytes it can read, or while reading the pinned
reference or writing the outputs), status.md not written, or a contradiction of item 5's counts.
Fix (tools/gm_d2_check/d6_check.py):
```python
import xml.etree.ElementTree as ET
import zipfile

def unreadable(e):
    """Item 5: the Bank's bytes cannot be read as a workbook (a source failure, not a code fault)."""
    return isinstance(e, (zipfile.BadZipFile, ET.ParseError)) or (
        isinstance(e, KeyError) and "There is no item named" in str(e))
...
            except Exception as e:                               # noqa: BLE001
                if unreadable(e):
                    errs["archive"] = "not readable (%s)" % D6.err_text(e)
                else:
                    raise
```
Tests to add to K3: the two cases above -> source failure, exit 0, verdict NOT AVAILABLE; and a TypeError raised inside
rates.boe_ois (monkeypatched) -> still CODE FAULT, exit 1. (d6.read_fetch already records every parse exception as a
source error, so the live path needs no change.)

### M2. The first run's verdict can be lost and the run repeated without a fix (entry item 5, 7 (d))

Demonstrations:
- .github/workflows/gm_d2_check.yml (both copies), step "Result": `git init` in d2_out and `git push -q -f ... gm-d2-check`.
  Any later run (a second dispatch, or GitHub's "Re-run jobs" on the failed run of a CODE FAULT, which re-runs the SAME
  commit) force-pushes over the first run's status.md, result.json and candidate file, exactly as run 48496799536 erased
  run 48496324476's file on 2026-12-10. Nothing in the code refuses a run when the one run is spent or the code is
  unchanged (mytests C7c; read of the workflow).
- An exception after check_d6 has computed the verdict (mytests C2g: RT.check made to raise) -> classification "CODE FAULT",
  exit 1, and status.md carries NO verdict line, because status_text then fails on the missing key "old_rule" and the
  fallback text (line 203) prints only the classification; the verdict (PASS in the test) survives only in result.json,
  which the next run overwrites. Same with a failing status writer (C2h).
Fix:
(a) gm_d2_check.yml, both copies (keep identical): add before "Check"
```yaml
      - name: Earlier runs (branch gm-d2-check, read only; D6 item 5)
        run: git clone -q --branch gm-d2-check "$REPO_URL" prior 2>/dev/null || mkdir -p prior/d6
```
   pass `--prior prior/d6 --run-attempt "${{ github.run_attempt }}"` on the Check line, and replace the Result step's
   `git init` + `push -f` by an append-only push:
```bash
          mkdir -p d2_out && [ -f d2_out/status.md ] || printf '# D2 check\n\nThe check did not finish (see the run log).\n' > d2_out/status.md
          if [ -d prior/.git ]; then mv prior res; else rm -rf res; mkdir res; git -C res init -q -b gm-d2-check; fi
          D="res/d6/${{ github.run_id }}_${{ github.run_attempt }}"; mkdir -p "$D"; cp -r d2_out/. "$D/"; cp d2_out/* res/
          git -C res -c user.name=gm-d2-bot -c user.email=gm-d2-bot@users.noreply.github.com add -A
          git -C res -c user.name=gm-d2-bot -c user.email=gm-d2-bot@users.noreply.github.com commit -q -m "D6 check ${{ github.run_id }}"
          git -C res push -q "$REPO_URL" HEAD:gm-d2-check
```
   (no -f; the branch keeps the earlier history, top-level status.md = the latest run, every run in d6/<run id>_<attempt>/).
(b) d6_check.run(..., prior_dir=None, run_attempt=None): before any download, refuse (status.md "REFUSED: ...", no
   verdict, exit 1) when run_attempt is not "1" (a GitHub re-run is the same commit), when a prior d6/*/result.json is
   classified anything but CODE FAULT (the one run is spent), when two prior runs exist (item 7 (d): not judged), or when
   the one prior CODE FAULT run has the same commit (item 5: only the fixed code may change). d2_check.py passes the two
   new arguments in mode d6 only.
(c) The verdict is printed whenever it was computed: the fallback status (line 203) starts with
   `"## Verdict: %s" % (res["check"]["verdict"] if res.get("check") else "not judged")`, and the outer handler adds
   "after the verdict was computed" to the classification when res has "check". status_text must not depend on keys set
   after check_d6 (use res.get("old_rule"), res.get("after_2026_01", [])).
Tests: K3 cases for each refusal; C2g / C2h variants that require the verdict line in status.md.
Ruling for the lead (entry text, no new rule): with (a)-(c) a code fault after the verdict leaves that verdict on record;
the second run after the fix re-reads the same archive months and must print the same gate table. If its gate figures
differ from the first run's result.json, report both in R2; deciding which stands is beyond the entry's text and needs a
referee's addendum (none needed if they agree).

### M3. A provisional M can reach a real monthly run (entry item 9 (b); builder's reading 4.3)

record.run calls `D6.prepare(args.raw, args.store, days0, args.d6_latest)` for every `--d6` run, dry or not. While
SPLICE_M is None, resolve_m then takes M by the rule from --d6-latest, marked provisional. The switch-on draft
tools/gm_live/workflows/gm_live.yml.d6 passes `--d6-latest prev_latest.json` on every real run. So if the switch-on
commit copies the drafts but does not set SPLICE_M (a manual step in BUILD_D6.md section 7), every real monthly run
moves M to "latest decision + 1": M is never fixed, and the D6 value enters only the newest month each time.
Demonstration (mytests C4a): `RC.parse_args(["o","--store","s","--d5","--d6","--d6-latest",lj])` (no --dry-run) ->
resolve_m gives M = 2026-12 "provisional: SPLICE_M unset"; nothing in record.run refuses it.
Fix (tools/gm_live/record.py, after line 1013):
```python
    if args.d6 and not args.dry_run:
        from . import d6 as D6
        if D6.SPLICE_M is None:
            raise ValueError("--d6 without --dry-run needs SPLICE_M, set only by the switch-on commit (data entry D6 item "
                             "11 (f)); before it only the dry run may take M from --d6-latest")
```
and the same refusal in week.py (week.py is never a dry run; it publishes an estimate). Tests: K11 gains the refusal;
R2's non-dry record run and the week run set SPLICE_M in-process (e.g. a subprocess `python -c "import
tools.gm_live.d6 as D; D.SPLICE_M = '2026-12'; from tools.gm_live import record as R; raise SystemExit(R.main([...]))"`),
and R2 checks that the dry run still works with SPLICE_M unset.

## 3. SHOULD

S1. Classification wording (d6_check.run line 189): when the archive was read and only the latest file failed, the line
    reads "source failure (not a code fault): latest HTTPError 404" next to a PASS verdict (mytests C2i). Print
    "completed: the verdict stands (no code fault); latest file not read: ..." so nobody reads it as "no verdict". When a
    workbook was read with 0 days (no 3-month column) add "a workbook read with 0 days" to the line (C2a).
S2. `--today` reaches mode d6 (d2_check.py line 67) and moves the run month, so "available" can be set by a flag. The
    workflow passes none and status.md prints the run month, but refuse `--today` in mode d6 when GITHUB_ACTIONS is
    "true", and print GITHUB_RUN_ATTEMPT beside the run id.
S3. The reference step prints the pin commit but does not test it. Add `[ "$(cat ref_commit.txt)" =
    264d0a2cc2f74d02264b30a52d5e8f0950db9cca ]` (the pin is never moved, CLAUDE.md 3.13 (j); today the pin and macro-data
    both point there).
S4. Test gaps found by the planted defects (section 6): K3 does not look at the after-2026-01 table in status.md (P20) or
    the classification text of a latest-file failure (P21); K8 compares the series' markets with D6.D5_MARKETS itself,
    not with the entry's literal list (P17); no test runs record.py --d6 into a positions-gate FAIL (P14; the code is
    right: checker's run on the gate-FAIL world wrote neither d4_append.csv nor d6_append.csv, and the planted defect
    wrote d6_append.csv). Add one assertion each.
S5. Race at switch-on: SPLICE_M is computed from gm-live-record's latest.json and committed later. If a scheduled run
    publishes a decision in between, M equals a published decision month. Through decision 2027-01 this changes nothing
    (that month's rate has the carried value either way; verified by the analysis in section 5 item 4), but from decision
    2027-02 the fallback at decision M would be undone on the next run (its positions restated). Guard: with SPLICE_M
    set, record.py refuses when --d6-latest names a decision_month >= SPLICE_M whose "tool" is not a D6 tool string
    (gm_live-2.6.x-d4). And switch on on a day without a scheduled run (not the 4th, 10th or 13th).
S6. tools/gm_live/d6.py `append` (CLI) accepts months before STORE_FROM (mytests C3g: 2026-01 accepted); plan_store never
    lists them, but a one-line check in append() would make the file's own rule hold.
S7. BUILD_D6.md section 6 should add: never use "Re-run jobs" (it is a second run on the same commit; with M2 (b) it is
    refused); record the run id; read the classification line before the verdict (section 7 below).

## 4. Rulings on the builder's readings (BUILD_D6.md section 4)

| Item | Reading | Ruling |
|---|---|---|
| 1 | Store file rates/boe_ois3m_GB.csv on gm-price-store; D4 accepts files outside its Y_ manifest; extra `d6 verify --prev` | ACCEPTABLE. Confirmed: K5 on a real D4 seed passes; tests/gm_store_smoke.py passes apart from the known T2 (section 5 item 10); planting the file inside D4's namespace (P22, Y_ prefix) makes D4 refuse the store, so the sub-folder is what keeps D4's manifest intact. |
| 2 | Exactly four columns | ACCEPTABLE (entry's words). |
| 3 | SPLICE_M constant set by the switch-on commit; provisional from --d6-latest before it | ACCEPTABLE for the dry run only; WRONG as it stands for real runs -> M3. |
| 4 | week.py --d6 needs --store only (no --d5) | ACCEPTABLE. week.py has no D5 (CLAUDE.md block (8): gm_week.yml unchanged under D5); "needs --store and --d5" can only apply to record.py. |
| 5 | Code fault vs source failure (malformed workbook = code fault) | WRONG against item 5's words -> M1; the rest of the reading (download error, non-zip, missing sheet/column = source failure; contradiction or exception elsewhere = code fault) ACCEPTABLE. |
| 6 | Fetch step and --d6 in new draft files, live copies untouched | ACCEPTABLE (the entry's 11 (f) replaces the three copies at switch-on). |
| 7 | gm_live_d4_dry.yml left unchanged, its draft replaces it at 11 (e) | ACCEPTABLE and safer: a hand-started dry run cannot fetch the candidate before the check run. The draft pushes only gm-live-dry (K9, P16). |
| 8 | Archive month = settled whatever the daily file says | ACCEPTABLE (as written). |
| 9 | Guard with no stored month in the fetch = readable; 5 of 10 readable, 6 of 10 not | ACCEPTABLE ("more than half"). Limit to state in R4: a column misread in the very first fetch after switch-on cannot be caught (nothing stored to compare). |
| 10 | D5 dates = store dates + every date of a readable fetch | ACCEPTABLE. |
| 11 | Version strings unchanged without --d6 | ACCEPTABLE (needed for byte identity; R1 reproduced). |
| 12 | Per-month fallback: later months follow the engine (scaler) | ACCEPTABLE (item 9 (e) "volatility masked at m only"). |
| 13 | Archive missing: stored months, then the carried value, then the fallback | ACCEPTABLE (7 (f)). |
| 14 | Live run ERROR when the day-level reading differs from rates.boe_ois | ACCEPTABLE. Both readings run the same parser on the same bytes, so a difference can only come from a code change; a code fault is never used silently, and ERROR records nothing (the D4 convention); a source problem never reaches this branch (read_fetch records it as a source error first). |
| 15 | Push trigger removed from gm_d2_check.yml, mode.txt "d6" now | ACCEPTABLE. Item 5 says "started by hand"; nothing else reads mode.txt (searched .github, tools, macro, gm_site, scripts); no workflow dispatches gm_d2_check.yml; the run list shows no gm_d2_check run since 2026-12-10. |
| 16 | Count 14 printed | ACCEPTABLE (gm/CHANGES.md: the seal-gap entry is not counted; record.html says 14). |

## 5. What was checked, by item of the brief

1. Check function (items 2-4, 6). Reference: the workflow clones only `--branch macro-data-pin-264d0a2` (a moved
   macro-data cannot matter; P05 caught by K9); the path rule works under `bash -e` (missing EZ file tolerated, missing GB
   file fails the step; tested). Candidate: `RT.boe_ois` is called unchanged; d6.parse_days repeats parse_ois_zip
   line for line (diffed) and read_fetch requires equality. 121 months required (C1e: a month missing in the reference
   also fails); mean of |cand - ref| unrounded (C1h 0.2500001 fails; C1a exactly 0.25 passes; C1c +/-0.4 alternating:
   abs not signed); gates 121 / 49, reported 48 / 24 with first and last months (C1d; months outside 2016-01..2026-01
   never enter); availability relative to the run month at six boundaries (C1g). No month dropped, averaged or
   adjusted; no flag, env variable or mode.txt value selects another form, apart from `--today` (S2) and `--mode check`
   (the third attempt's own mode, kept by referee S1; the workflow passes neither). Output: exactly status.md,
   result.json, cand_gb_ois3m.csv (C2j); result.json holds workbook names, counts, the period statistics, the candidate
   values after 2026-01 beside the carried value, error type names; nothing of any strategy line. The whole check path
   runs on a Python without pandas / numpy, as on the runner (tested in a bare venv).
2. Code fault vs source failure: section 2 M1, M2. With M1-M2 the second run cannot be reached without a code change and
   cannot replace the first run's record.
3. --d6 off byte-identical: reproduced independently (scratch/r1_repro.py; worktree at bc8e8af vs this build, same
   invented world incl. the D6 zips, run day 2026-12-14, not the builder's 2026-12-11): record.py --store --d5 90 / 90
   output files identical apart from the run time, raw folders 896 / 896 and the store 80 / 80 identical; week.py
   --store: 2 / 2 outputs and the raw folder identical; exit codes 0; gm/ hash identical before and after. sources.py:
   the diff adds a "boe" group text (printed only for a boe series) and a first_t branch reached only by a series that
   has the attribute; C5a and gm_sources_smoke (section 5 item 10) confirm the D5 outputs.
4. M (9 (b)): m_rule at the switch-on states 2025-05 .. 2027-12 (K4, C4b); SPLICE_M fixed wins over a later latest.json
   (K4). No restatement, engine-level (scratch/m_engine.py on the invented world, test state M = 2026-11, i.e. as if
   decision 2026-10 were the latest published): returns of every market identical to earning month 2026-11, and for all
   seven engine lines (book, base, trend, carry, econ, value, risk) the positions to decision 2026-11 and net returns to
   2026-11 identical; first changed = earning month and decision 2026-12 (= M + 1; the four GB-rate markets move). So
   with M = latest published decision + 1 there is a month of slack: neither the decision M nor earning month M changes.
   January 2027 runs (4th / 10th / 13th): they publish decision 2026-12 and turn earning month 2026-12 from held to
   official; both read rate month 2026-11 and the fallback status of rate month 2026-12, which has the carried value
   with or without D6, and D5 (g) is out of scope for t = 2026-12 (C5b): nothing published can move. A held month is a
   status on an earning month <= the published decision, so the same argument holds. Leak of the provisional M: M3.
   Race at switch-on: S5.
5. Store (9 (c)): append-only, never replaced (K5, P08), earlier month appended later keeps order (C3e), deleted row
   caught by verify --prev (C3f), changed value caught (K5); SETTLED (C3h-j: f(m + 1) from the NYSE calendar, a holiday
   before f does not count; P13); guard 0.005 not printed at 0.004, printed at 0.0051; empty store readable; one stored
   month differing = unreadable; stored month absent from the fetch not compared (C3a-d); 5 of 10 readable, 6 of 10
   unreadable (K5, P07); D4 load / verify / push accept the file (K5) and tests/gm_store_smoke.py passes apart from T2.
   Push order in the gm_live draft: D6 append and verify inside the Store step before `store push`, the Store step
   before Record (`if: success()`); a failing `d6 append` (exit 2, pipefail) fails the Store step, so nothing is
   recorded and the status says ERROR; `store push` never forces. With a positions-gate FAIL neither append list is
   written (checker's run) and the Store step stops before the D6 lines anyway.
6. Fallback per month (9 (e)): trailing gap identical to rates.uk_fallback in positions and net (K6 on BASE and
   A1_INCUMBENT; C6a with another start); an interior gap masks only its months (K6, C6b, P11); eq_gb_ftse is not in
   UK_MARKETS and keeps gm/panel.py's US-rate rule (its rate path is untouched by the mask); gm.vol.estimate and
   gm.panel.rate3m restored on exit (K6, K7, C6c); gm/ files hash the same before and after a full record run.
7. D5 (g) (9 (f)): COMPLETE / EARLY by f(t + 1) (K8), out of scope for t - 1 < M and in scope at t = M + 1 (K8, C5b,
   P12), markets fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse (C5c, P17), not dead; held reason names the series; "out of
   scope" is neither early nor a missing f(t) (read: sources.early / line_reasons), so D5's other series and lines are
   unaffected; record.d5_evaluate refuses a pre-existing "boe" group.
8. Workflows: gm_d2_check.yml (both copies identical) is workflow_dispatch only, `permissions: contents: write`, uses
   only github.token, writes only gm-d2-check, reads the pin branch (C7a, C7b, K9); its force-push is M2. The three
   .d6 drafts differ from their live files only by "# D6" lines, the flags and the copy lists (K9; read); the dry draft
   pushes only gm-live-dry, has no store push and no site dispatch (C7d, P16). The six live copies and the dry file are
   byte-identical to before. Nothing in this build can start a real monthly run: gm_live.yml runs on a push to
   tools/gm_live/** and both build commits carried "[skip actions]" (the run list shows no gm_live run since); the
   weekly scheduled run of 2026-12-22 19:59 ran on this code without --d6, which R1 shows is byte-identical.
9. Builder's other readings: section 4.
10. Tests: tests/gm_d6_smoke.py 53 of 53 (K1-K11 in the quick form on a clean worktree, and in full inside the full
    suite below); tests/gm_d2_smoke.py 12 of 12; record / store / sources smokes inside the full suite. Full suite: see
    section 9 (appended when it finished).
11. Check-run instructions: section 7.

## 6. Planted defects (22; each in its own scratch copy, then the builder's quick tests and the checker's tests)

| # | Defect | Builder's tests | Checker's tests |
|---|---|---|---|
| P01 | pass mark `>= 0.25` instead of `> 0.25` | caught (K1) | caught (C1a) |
| P02 | second gate from 2022-02 (48 months) | caught (K1) | caught (C1d) |
| P03 | mean absolute difference rounded to 1 decimal | caught (K1) | missed |
| P04 | one missing overlap month tolerated | caught (K1) | caught (C1e) |
| P05 | reference from branch macro-data (both workflow copies) | caught (K9) | missed |
| P06 | availability window 4 months | caught (K1) | caught (C1g) |
| P07 | guard: exactly half differing = unreadable | caught (K5) | missed |
| P08 | append may replace a stored month | caught (K5) | missed |
| P09 | splice also writes months before M | caught (K7) | missed |
| P10 | M = latest decision month (no + 1) | caught (K4) | caught (C4b) |
| P11 | interior gap masks from its first month on | caught (K6) | caught (C6b) |
| P12 | D5 (g) out of scope also at t = M + 1 | caught (K8) | caught (C5b) |
| P13 | SETTLED without the f(m + 1) observation | caught (K5) | caught (C3i) |
| P14 | d6_append.csv written after a positions-gate FAIL | missed | caught (record run on the gate-FAIL world) |
| P15 | contradiction with the parse report not a code fault | caught (K3) | missed |
| P16 | dry-run draft pushes to gm-live-record | caught (K9) | caught (C7d) |
| P17 | D5 (g) markets without eq_gb_ftse | missed | caught (C5c) |
| P18 | fetched value wins over a stored month | caught (K5) | missed |
| P19 | candidate averaged with the month before | caught (K1) | caught (C1a, C1c) |
| P20 | status.md omits the candidate values after 2026-01 | missed | caught (C2k) |
| P21 | an archive / latest error ignored in the classification | missed | caught (C2m) |
| P22 | store file moved into D4's Y_ namespace | caught (K5: D4 refuses the store) | missed |

Caught: 22 of 22 by the two together; the builder's tests alone 18 of 22 (S4 closes the four gaps).

## 7. The one check run: what the lead reads, in order (after M1-M3 are applied and rechecked)

Before: main holds the corrections; tools/gm_d2_check/mode.txt reads "d6"; the two gm_d2_check.yml copies are
identical; start with `gh workflow run gm_d2_check.yml --ref main` once. Never "Re-run jobs" (with M2 (b) it is refused).
Then `git fetch origin gm-d2-check && git show origin/gm-d2-check:status.md` (also d6/<run id>_1/result.json). Read:
1. The run line: run id, commit = the corrected main, tools gm_d6_check-1.x + gm_d6-1.x, run month 2026-12 (or the month
   of the run).
2. "Run classification (item 5)":
   - "CODE FAULT ..." (the workflow is red, exit 1): no verdict counts yet; fix the code, new code check, then ONE second
     run (item 5); a second CODE FAULT = "not judged", consequence as FAIL (7 (d)).
   - "source failure (not a code fault) ..." with "## Verdict: NOT AVAILABLE": the one run is spent; consequence as FAIL
     (7 (c)); no second run, even after a timeout or a broken Bank file (entry item 5).
   - "completed ..." (or, without S1, "source failure ...: latest ..." beside a computed verdict): the verdict stands.
3. Inputs: the reference line must read branch macro-data-pin-264d0a2, commit 264d0a2cc2f74d02264b30a52d5e8f0950db9cca
   (also echoed in the Actions log), last month 2026-01; the two download lines; each archive workbook read with days
   > 0 and first / last dates (expect the 2016-2024 and 2025-to-present month-end workbooks, the 2009-2015 one named
   without a "spot, short end" sheet); the latest file read or its error; candidate rows, first and last month, last
   observation date; no CONTRADICTION line.
4. "available": yes / no.
5. The table: the window row must read "121 of 121"; then the two GATE rows (2016-01..2026-01, 121 of 121; 2022-01..2026-01,
   49 of 49), each mean absolute difference compared with 0.25 as printed to 6 places (the verdict uses the unrounded
   value); the two reported rows (48, 24) do not decide.
6. "## Verdict:": PASS only when available = yes, 121 of 121, and both GATE means <= 0.25; FAIL (overlap incomplete) /
   FAIL (gate named) otherwise; NOT AVAILABLE when available = no. The verdict line and the table must agree.
7. Old beside new, the candidate after 2026-01 beside the carried 2026-01 value, the count 14.
PASS -> R2 paragraph, then the user is asked with these numbers (item 7 (a)); nothing is switched on before her yes.
FAIL / NOT AVAILABLE -> R2 paragraph, the fallback stays, the user is told (7 (b), (c)).

## 8. Checker's scripts (scratch, not committed)

mytests.py (C1-C7, invented series and zips built with the builder's helpers), plant.py (the 22 defects), r1_repro.py
(R1 and week.py at another run day, gm/ hash), m_engine.py (engine-level M test, gate-FAIL record runs on the clean build
and on P14).

## 9. Full suite

`python3 tests/run_tests.py` on this tree (restored cache, 2 shared cores) ran through every section up to the D5 smoke and was then killed by a server restart before it reached gm_d6_smoke (not re-run: about 2 h on the shared cores). Up to that point the only real failures (lines starting `  FAIL`) were the two known ones on the restored cache: gm_store_smoke T2 and gm_sources_smoke T9; gm_d2_smoke 12 of 12, gm_record_smoke and gm_store_smoke otherwise ok. gm_d6_smoke was run separately: K1-K11 47 of 47 (quick form), and its R1 was reproduced independently (section 5 item 3); the builder's full run reports 53 of 53. The lead re-runs the full suite on the corrected tree (item 11 (a): ALL TESTS PASSED apart from the two known failures).

## 10. In plain words

The tools that compare the Bank of England's 3-month swap rate with the old UK rate compute the comparison exactly as
registered: every month from 2016 to January 2026 must be there, the average gap must be at most a quarter point over the
whole period and again over 2022-2026, and nothing is smoothed or rounded. The tools for using the rate later work as
written on made-up data, and without the new switch the monthly record comes out exactly as before. Three things must be
fixed before the one comparison is run: a damaged file from the Bank must count as "could not be read" (it currently buys a
second try), the result of the first run must be kept and a repeat without a code fix refused (it is currently
overwritten), and a real monthly run must refuse a starting month that was only worked out for the rehearsal. None of
this changes any number; it closes ways to get a second chance or a moving start.

## RECHECK 2026-12-27 (corrections dbf570f + build note 4828b4e; main 930fee8c)

Scope: only the diffs of dbf570f (gm_d6_check-1.1.0, gm_d6-1.0.1, gm_d2_check-5.1.0, record gm_live-2.6.1-d4, week
gm_live-week-1.3.1-d4, tests K12 / R4) and BUILD_D6.md section 10, against M1-M3, S1-S7 above and the D6 entry. Same
limits as before: no Bank file fetched, no workflow started, branch gm-d2-check not opened. sha256 of the four changed
code files = BUILD_D6.md 10.6.

### Verdict: APPROVED FOR THE CHECK RUN (no MUST open)

| Item | Closed? | Evidence (invented data, scratch copies) |
|---|---|---|
| M1 | yes | `unreadable()` = the accepted rule word for word; my C2b (ParseError) and C2c (zip KeyError) now classify "source failure", exit 0, NOT AVAILABLE; a TypeError in repo code stays CODE FAULT (builder K12). Planted Q1 (rule cut back to BadZipFile): caught by both suites. |
| M2 (a) | yes | Result step appends to gm-d2-check (clone of the branch, run in d6/<run id>_<attempt>/ with commit.txt and check_outcome.txt, `git push` without -f; "Earlier runs" step reads the branch first and fails the job if the branch exists but cannot be read). Both workflow copies identical. Planted Q2 (-f back): caught by both. |
| M2 (b) | yes | My 11 refusal cases (scratch/recheck.py R-a..R-k): attempt 2, spent by "completed", spent by "source failure", same-commit CODE FAULT, two CODE FAULT runs, no --prior on Actions, --today on Actions, an earlier folder without result.json (= status not written, counts as CODE FAULT) -> all REFUSED with no download; empty prior, a REFUSED-only prior and a CODE FAULT run with another commit -> run allowed. Planted Q3, Q4, Q5: caught by both. |
| M2 (c) | yes | status.md keeps "## Verdict: ..." when a fault comes after the verdict, with "(after the verdict was computed ...)"; second run prints the first run's table beside its own ("same: yes / NO"; which stands if NO = referee's addendum, as ruled). Planted Q6: caught by the builder's K12 (my old C2h demonstration now inverts, as expected). |
| M3 | yes | record.run refuses `--d6` without `--dry-run` while SPLICE_M is None, week.run refuses `--d6` while SPLICE_M is None, both before anything is read (R-q, R-r; live_guard R-l, R-m). Planted Q7, Q8: caught by both. |
| S1, S2, S3, S5, S6 | applied | S1 wording ("completed ...; latest file not read: ..."); S2 --today refused on Actions, attempt printed; S3 pin commit asserted in both copies (planted Q9: caught by K12); S5 live_guard (R-n..R-p; planted Q10 caught by both); S6 append before 2026-02 refused (R-s). |
| S4, S7 | applied | K3 table, K8 literal markets, R4 gate-FAIL record run; BUILD_D6.md 10.3 run steps incl. "never Re-run jobs". |

Planted defects on the corrections: 10 of 10 caught (builder's tests 10, mine 8). Tests on this tree: tests/gm_d6_smoke.py
quick form GM D6 SMOKE PASSED; my earlier mytests.py all pass except the two expected inversions (C2h was a demonstration
of the old fault; C7b's regex looked for the old push line; the only push target is still gm-d2-check, read by hand).

Nothing else changed: `git diff e650652 HEAD` is empty for gm/, tools/gm_live/rates.py, tests/gm_d2_smoke.py, the six
live workflow copies (gm_live.yml x3, gm_week.yml x3) and gm_live_d4_dry.yml; mode.txt "d6". `--d6` off: every added line
in record.py / week.py sits under `if args.d6` and the new version strings are used only with --d6; d6.append's new
check runs only on the --d6 path. My own re-run of R1 on this tree was stopped by the sandbox's time limit (slow shared
cores); the builder's full gm_d6_smoke R1 (BUILD_D6.md 10.5) reports 90 of 90 identical and a week.py run identical, and
the diff gives no path by which the off state could change. Not blocking.

NOTE (not blocking the check run): BUILD_D6.md 10.5 still reads "Full suite: FULL_SUITE_LINE" (placeholder). The full
`python3 tests/run_tests.py` on this tree must show only the known failures (gm_store_smoke T2, gm_sources_smoke T9 on the
restored cache) before switch-on (item 11 (f)); fill the line then.

### The one check run: exact steps (BUILD_D6.md 10.3, confirmed)

1. `git pull`; confirm main contains dbf570f, `cat tools/gm_d2_check/mode.txt` = d6, `cmp .github/workflows/gm_d2_check.yml
   tools/gm_d2_check/gm_d2_check.yml` silent.
2. `gh workflow run gm_d2_check.yml --ref main` ONCE; `gh run list --workflow gm_d2_check.yml -L 1` for the run id. Never
   "Re-run jobs" (refused; but do not try).
3. When finished: `git fetch origin gm-d2-check && git show origin/gm-d2-check:d6/<run id>_1/status.md` (also result.json,
   cand_gb_ois3m.csv, commit.txt, check_outcome.txt in that folder). If the Reference step failed (pin moved) or the
   "Earlier runs" step failed, the Check step never ran: nothing was downloaded, it is not a run; report and stop.
4. Read in order: run line (attempt 1, commit = main, tools gm_d6_check-1.1.0 + gm_d6-1.0.1); "Earlier runs ...: none";
   "Run classification (item 5)" BEFORE the verdict:
   - REFUSED -> not a run (should not happen on the first dispatch); read the reason.
   - CODE FAULT -> fix, new code check, ONE new dispatch of the fixed commit; a second CODE FAULT = not judged (as FAIL).
     If it ends "(after the verdict was computed ...)", the verdict above is on record and the second run must print
     "same table and verdict: yes" (NO -> report both; referee's addendum).
   - source failure + NOT AVAILABLE -> spent; consequence as FAIL (7 (c)); no second run.
   - completed (possibly "; latest file not read ..." / "; a workbook read with 0 days ...") -> the verdict stands.
5. Inputs: reference branch macro-data-pin-264d0a2, commit 264d0a2cc2f74d02264b30a52d5e8f0950db9cca, last month 2026-01;
   the two download lines; archive workbooks each with days > 0 and dates; latest file; candidate rows / first / last month
   / last observation date; no CONTRADICTION line; "available".
6. Table: window row "121 of 121"; GATE 2016-01..2026-01 "121 of 121" and GATE 2022-01..2026-01 "49 of 49", each mean
   absolute difference against 0.25 (verdict uses the unrounded value); the two reported rows do not decide.
7. "## Verdict": PASS only if available = yes, 121 of 121 and both GATE means <= 0.25; FAIL (overlap incomplete / gate
   named); NOT AVAILABLE. Then old beside new, the candidate after 2026-01 beside the carried value, count 14.
   PASS -> R2 paragraph, then the user is asked again with these numbers (7 (a)); nothing is switched on before her yes.
   FAIL / NOT AVAILABLE -> R2, fallback stays, user told (7 (b), (c)).

In plain words: the three fixes are in and work. A damaged Bank file now counts as "could not be read", the first run's
result is kept and cannot be overwritten or repeated without a code fix, and a real monthly run refuses a rehearsal start
month. The one comparison may now be started, once, by hand.
