# Independent code check: data entry D4 (append-only price store), item 14 (d)

Checker: a separate agent that neither proposed nor built D4. Written 2026-12-12. Checked: commit f9f90fd on main
(tools/gm_live/store.py gm_store-1.0.0, record.py / week.py `--store`, drafts, dry-run workflow, tests/gm_store_smoke.py),
branch gm-price-store at 0c0cfe8, and the runner's dry run 48948650148 (branch gm-live-dry). Measured against
gm/CHANGES.md D4 items 1-15 and the item 14 (b) result, REFEREE_D4_PRICE_STORE.md sections 3, 6, 7, and DIAGNOSIS.md.
All my work ran in my own clone and scratch folder. I copied the frozen inputs there and never wrote into the lead's
cache. I did not read the builder's scratch. Nothing was committed or pushed.
Scratch: /tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/d4_check/ (my/ holds my scripts:
seedcheck.py, world.py, cmp5.py, cmp6.py, patch.py, mk6.py, mk7.py, treesha.py).

## Verdict: APPROVED WITH CORRECTIONS

The core is right and I could not break it. My own re-implementation matches the rebuild rule in every cell. The
seed is exact. With D4 off, the outputs are byte-identical to the code before. Nothing leaks between the two methods
computed in one process: I proved this both ways, by measurement, on a world where they really differ. The runner's
dry run passes the deciding gate where the method before D4 fails it. It would store 156 prices, all 16 front
futures from their daily closes, with k = 1 for all 62 others and no open month.

Switch-on can follow two things. First, ONE code correction (MUST 1): today a positions-gate FAIL can end as an
ERROR, which is not the registered outcome. Second, the switch-on steps below (MUST 2), without which
tests/run_tests.py fails on the switch-on commit itself.

MUST 1, the defect. On a run whose positions gate FAILS, the S&P 500 and cash lines are still written "official" (they
are official whenever they have a value: record.month_checks, EXTRA). The D4 invariant then requires all 78 files'
prices for that month in the store. Nothing is appended on a FAIL, so the run raises "D4 invariant failed" and ends
ERROR. The registered outcome is item 11 (b), "FAIL: nothing recorded, nothing appended". I reproduced this on the
unchanged code (run A6 below). It will happen on any FAIL run that adds or moves an spx or cash row. That covers the
first D4 run, which restates 2026-10/11, and every new month: on 4 January, 2026-12's spx and cash rows are new. The
gate's margin today is thin (book's largest difference 0.0016 against 0.002 on the runner), so this case is likely.
The referee's attack 8 assumed "no row is official" on a FAIL. That assumption is wrong for spx and cash.

## Evidence

### 1. Diff and store.py read line by line; departures from the entry; the builder's 14 choices

I read all 863 lines of store.py and the record.py and week.py hunks. Every `--store` addition is gated by
`if d4 is not None` or `if args.store`. Without `--store` the only changes are `tool = VERSION` substitutions and one
whitespace edit (`changes ={`).

Places where the code decides something the entry does not say, beyond the 14 listed choices:
- (a) Daily-close condition (2) also requires the month to be complete in the ^GSPC dates (store.daily_close_ok via
  record.month_complete). Effect: an unfinished current month takes its bar, not today's daily close. Used in-process
  only, never stored. This matches D3. Acceptable.
- (b) The invariant raises RuntimeError, so the run ends "ERROR". That is right for a real miss. But together with
  EXTRA lines it misfires on a gate FAIL (MUST 1).
- (c) A dry run rewrites the 78 Y files in the raw folder and moves the fresh files to OUT/d4_fresh. This is by
  design of item 4 (the runner's raw folder is scratch), but choice 13's "writes only ..." is not literally true
  (see 8).
- (d) In the old-beside-new table, a line with a missing value prints "n/a / n/a". Fine.

The 14 choices:

| # | Choice | Judgement |
|---|---|---|
| 1 | values rounded to at most 15 significant digits | Acceptable. The stored value IS float(text), and the run reads the same text back (the read-back check in rebuild raises otherwise). The comment's reason is wrong in general: pandas misreads about 30% of 15-digit texts below 0.01 (my test: 44,899 of 50,000 in 0.001-0.01; 0 of 300,000 above 0.01). No series of the 78 is near 0.01 (smallest latest value is SEK 0.10). If it ever happens, the run stops with ERROR, never silently. SHOULD 4. |
| 2 | store layout: files at branch root + manifest.csv (+ README.md) | Right. |
| 3 | a late-filled open month inserted in month order | Right ("rows in month order"). Every earlier row stays unchanged (verify --prev compares by month: value text, source, added). |
| 4 | kind B warning class from the file name | Acceptable to the letter ("=X or ^"). But 000001.SS (Shanghai index, no "^") is classed "fund" and gets no warning. SHOULD 5. |
| 5 | "every copy" = research/<name> and <raw>/<name>; fresh files moved to OUT/d4_fresh | Right. On the runner, 4 of the 78 have a second copy in the raw root (Y_EWY, Y_GC_F, Y_GLD, Y_SPY). All 81 copies were rewritten (dry run: 81 rebuilt sha lines). |
| 6 | daily-close conditions exactly (1) and (2) of item 4 (c) | Right, plus point (a) above. |
| 7 | old beside new also prints the month after a filled month | Right (that month's return rests on the filled price; M7). |
| 8 | "data entry D4" reason text only where D4 moved the value against the method before D4 | Acceptable. A restatement caused only by a different download than the one recorded gets no D4 text. That is honest. A held row keeps the text without a fake restatement (elif branch; my second identical run restated nothing). |
| 9 | method before D4 in the same process, gm.panel.Y swapped to the fresh files | Right. No leakage, proved in 6. But no test guards it (11, SHOULD 1). |
| 10 | invariant checks all 78 files for every settled month from 2026-10 | Right, and stricter than needed. Wrong only together with EXTRA lines on a FAIL (MUST 1). |
| 11 | settled (2) = a ^GSPC date after the month's last NYSE day | Right. The ^GSPC dates are NYSE days, so this equals "includes the first NYSE day after". |
| 12 | --dry-run requires --store; writes status/health/changes/d4_report/d4_would_store | Right for the ledgers and the store. Also writes OUT/d4_fresh and rewrites the raw copies (see 8). |
| 13 | weekly uses the same settled-month decision rule | Right (ST.decide). Weekly decision 2026-11 = monthly decision 2026-11 on the same store (9 below). |
| 14 | append-only comparison at push time against a copy taken at the start | Right. The draft takes `git archive HEAD` into store_prev, then `verify --prev`. push() refuses if the remote head moved and never forces. |

### 2. The seed: rebuilt by my own code, compared with gm-price-store

`my/seedcheck.py`: the 78 Y files of INPUT_MANIFEST_2026-12-10 (77 research/ + Y_SPY.csv in raw), read with
gm.panel._csv(yahoo=True), months <= 2026-09 with a value. Output:

```
Y files in input manifest: 78
frozen files whose sha256 differs from the input manifest: []
branch files = 78 names + manifest + README: True
kind F count 16
rows 24182 files 78
problems: 0
branch value texts not equal to repr(float(text)): 0
```

Every file has the same months and the same values (exact float, through Python and through pandas). Nothing comes
after 2026-09. Every row's source is "frozen inputs". Manifest sha256, rows, last month and kind are right for all 78.
The branch holds one commit (0c0cfe8) with 80 files: the 78 Yahoo files, manifest.csv and README.md. Free Yahoo data
only.

### 3. D4 off = the commit before (6a34474)

The full `record.py` without `--store`, old code (git archive 6a34474) against new code, on two copies of the same
inputs. The card files came from pin branch macro-data-pin-264d0a2; none overlaps the frozen files. Prior ledgers
came from gm-live-record. The run minute was masked.
- Frozen inputs (`--today 2026-11-04`): changes.json, health.json, latest.json, ledger.csv.gz (also identical gz
  bytes), lines.json, returns.csv, status.md all SAME. stdout identical.
- Invented world with later months to 2026-12-10 (`--today 2026-12-11`, world w7): changes, health, ledger, lines,
  returns, status all SAME (the gate fails there on both, so neither writes latest.json).
- week.py without `--store`, old against new, on w7: week.json and week.md SAME.

### 4. D4 on, fresh = frozen

tests/gm_store_smoke.py T2/T10 in my clean clone:
- T2: book, trend, carry, value and econ all show largest difference 0.0000 and PASS. The book return has
  correlation 1.00000 and PASS.
- T10: panel 801 months x 65 markets equal True. Lines and positions of book, base and the four pods are equal.
- GATE R through the store on the frozen inputs (T2 run): every line passes.

My own record runs on world w6 (old months of the fresh files changed) also show the deciding gate's frozen-window
positions at 0.0000.

### 5. Rule 4 (a)-(c): my re-implementation against store.py

`my/world.py` (my own code from the entry text, not from store.py) and `my/cmp5.py`. Starting from the frozen inputs, I
invented later months: Sunday months with no bar for 15 futures (2026-11) and a GC=F bar kept in a Sunday month. I
also set up:
- daily files: present, absent (HO=F), failing the 95% match (RB=F), and stopping on 11-20 (KC=F);
- missing fresh files (CT=F, PL=F with no daily either, EZA);
- a dividend re-scale (SPY 0.98), a split (QQQ 1/8), a currency with k != 1 (AUDUSD 1.01);
- revised and added old months (^N225, SI=F, BRL=X), a missing October bar (ZS=F) and a new symbol (Y_NEWSYM).

Bars of the current month lag a day, and a live row is dated on the run day. Nine run dates: 2026-11-25, 11-30 (last
NYSE day), 12-01 (+1), 12-02 (+2), 12-28, 12-31, 2027-01-01, 01-02, 01-04. Every cell of every rebuilt file, as
gm.panel reads it, against mine:

```
2026-11-25: cells 24395, differ 0 | plan rows store.py 76, mine 76, same set True, stored = read True | months ['2026-10']
2026-11-30: cells 24406, differ 0 | plan 76 / 76 same | ['2026-10']
2026-12-01: cells 24406, differ 0 | plan 76 / 76 same | ['2026-10']
2026-12-02: cells 24406, differ 0 | plan 149 / 149 same | ['2026-10', '2026-11']
2026-12-28 .. 2027-01-02: differ 0 | plan 149 / 149 same | ['2026-10', '2026-11']
2027-01-04: cells 24407, differ 0 | plan 225 / 225 same | ['2026-10', '2026-11', '2026-12']
```

"differ 0" means agreement within 1e-13 relative. About 200 cells per date differ only by the 15-digit rounding of
choice 1; those cells are kind B values x k.

The sources agree, (file, month, source) for every planned row. On the 25th, the current month's bar and the live row
filed under the next month are used but never stored. The prints are right:
- k: SPY 1.0204, QQQ 8.0, AUDUSD 0.990 with the WARNING;
- named: CT=F "fresh monthly file missing: daily closes only", PL=F "both missing: store months only", HO=F "no daily
  file", RB=F "0.0% of 266 months: monthly bar used";
- fresh against store: ^N225 0/0/2 and SI=F 1/0/1;
- open months: KC=F 2026-11 (daily stops early, no Sunday bar), HO=F 2026-11, EZA every month.

### 6. Leakage between the two methods in one process (the most important check)

The worlds have fresh files that differ from the store in old months:
- Sunday months 2025-06, 2026-02 and 2026-03 put back for LE, KC, SB, ZS, ZW and GC;
- ^N225 2026-07 and EWJ 2026-08 changed;
- SPY, EWG and ^GSPC re-scaled.

In w7 the other live inputs were carried to 2026-12-10, so the decision month is 2026-11 as on the runner. Four runs,
each in its own process, on identical copies:
- A: the code with a dump hook only.
- B: the same, with `d4_old_method` patched out (`res_old = res`), so the old method is never computed.
- C: the code before D4 (6a34474), no `--store`, on the same fresh files.
- N: the new code, no `--store`.

`my/cmp6.py` on w7:

```
decision month A 2026-11 B 2026-11 | A old-method 2026-10 C 2026-10
deciding A == B  R True | pos True | net True | res_lines True | g True | gr True | new_rows True | plan True | vals True
A old-method == C: panel R True; positions (book, base, trend, carry, econ, value, risk) all True; net all True;
   lines (13) all True; positions gate True
power: A deciding vs A old differ in R cells: 271 | book positions cells: 18739
A vs B files: changes, d4_append.csv, health, latest, ledger.csv.gz, lines SAME; returns.csv differs ONLY in the reason
   text "data entry D4" (0 rows differ in month/period/line/ret/status; 9 reason differences, as expected because B has
   no old method); status.md / d4_report differ only in the old-method block
D4 off: new code vs code before D4: all files SAME
```

The same holds on w6 (decision month 2026-09). Conclusion: nothing read or cached for one method reaches the other.
- The deciding positions, both gates, every line, the plan and the values to store are bit-identical with or without
  the old method.
- The reported old-method results are bit-identical to the code before D4 on the same files.
- The old method reads the fresh files for real: its gate FAILS while the deciding gate PASSES.

By code reading: the only caches in the path (gm.signals._SDMX and _PIT, gm.bloomberg._CACHE, card_inputs._cache)
hold no Yahoo monthly data and are cleared per run. All swaps (P.Y, P.rate3m, VM.estimate) wrap the current attribute
and restore it on exit.

### 7. Settled months, decision month, appending, the invariant

- An unsettled month is never stored, at the last NYSE day, +1 or +2 (5 above; T5, T5b).
- Decision month: on 12-01 the code decides from 2026-10 and names 2026-11 "too fresh"; on 12-02 it decides from
  2026-11 (T5).
- A row for a stored month is refused (`after_append`). A store file edited by hand stops the run before anything is
  computed: A5 ended "ERROR - nothing written", StoreError on the sha256, with store, raw and ledgers byte-unchanged.
  Only status.md, health.json and changes.json were written (tree hashes).
- Stored = used: in every plan row of every date in 5, the value is exactly what the run read. The invariant
  compares exact floats.
- Second identical run (A2, store with A's 154 rows appended): 0 values to store, 0 added, 0 restated; returns.csv and
  ledger identical to A's; changes.json all false.
- A formerly open month now has a value (A3, HO=F gets a November bar): exactly 1 row stored (HO=F 2026-11, monthly
  bar); RB=F still open and printed.
- Gate FAIL, no official row (A4, US 10-year yields shifted from 2023 = an input outside the 78): GATE CONTINUITY
  FAIL, no d4_append.csv, store untouched.
- Gate FAIL with a moved spx or cash row (A6, the same shifted input, prior ledgers from gm-live-record): ERROR
  "D4 invariant failed: prices behind official rows not in the store: Y_000001_SS.csv 2026-10, ..." = MUST 1.
- Could the store miss a price behind an official row? Not on a PASS: every settled month with a value is planned,
  and the invariant re-checks. I found no way to make it store a value different from the one used.

### 8. --dry-run writes nothing it should not

Recursive sha256 of the ledger inputs (in the out folder and in recin/), the store and the raw folder, before and after
(w7/Adry):

```
w7/Adry/out: changed 0, removed 0, new 83  -> changes.json, d4_report.txt, d4_would_store.csv, health.json, status.md
                                             + 78 moved fresh files under d4_fresh/
w7/Adry/store: changed 0, removed 0, new 0
w7/Adry/raw:   changed 78 (the rebuilt Y files, by design of item 4), removed 0, new 0
recin:         changed 0, removed 0, new 0
```

The ledger.csv.gz, returns.csv and lines.json in the out folder (the dry run's inputs) are unchanged. gm.panel also
writes cache/gm/panel.pkl under the code folder on every run (true before D4 as well).

### 9. The drafts

- gm_live.yml.d4 against .github/workflows/gm_live.yml: only the 6 header lines, the "Price store" step (clone, head
  saved, store_prev, verify), `--store store --run-id`, the "Store" step, one status line for a failed store push,
  and two extra files in the status copy.
- Unchanged: fetch steps, cron `17 22 4,10 * *`, the push trigger, permissions, concurrency `gm-live`, the ledger
  steps.
- The store is pushed first, never with force, after the branch-head check and the append-only check.
- The Record step has `if: success()`, so a failed store push (pipefail is on under `shell: bash`) skips the ledger
  pushes. The status then starts "# ERROR: the price store push failed".
- gm_week.yml.d4: only the 3 header lines, a read-only depth-1 clone plus verify, and `--store store --fresh-dir
  week_fresh`. It has no store push. week_fresh lies outside week_out, so nothing extra is published.
- Weekly run on w7 with the seed store: decision 2026-11, the same as monthly run A; the store is byte-identical
  after. The weekly without `--store` decided 2026-10.
- All three YAML files parse.

At switch-on the lead must:
- copy gm_live.yml.d4 over .github/workflows/gm_live.yml AND over tools/gm_live/gm_live.yml.draft, and gm_week.yml.d4
  over .github/workflows/gm_week.yml AND tools/gm_live/gm_week.yml.draft. tests/gm_record_smoke.py `_drafts` passes
  only if gm_live.yml has sha256 prefix 6cb7380bc4207c57 or equals gm_live.yml.draft. Today it equals the draft
  (sha 72ea5b49...), so copying only the .github file makes run_tests fail;
- replace the D4 header lines ("DRAFT ... NOT switched on. Switch-on = copy this file ...") with one line saying it
  was switched on, the date, and that it follows this check;
- keep tools/gm_live/workflows/*.d4 (T8 reads gm_live.yml.d4) or point T8 at the live file.

### 10. The runner's dry run 48948650148 (branch gm-live-dry, finished 08:00 UTC, 16 min 50 s)

Everything items 7, 12 and 14 (c) ask for is printed: store commit read 0c0cfe8, manifest sha256, both positions gates,
old beside new per symbol and per line for 2026-10, 2026-11 and 2026-12, the values it would store with their source,
k, named files, open months, the running count 11, and in run.log the sha256 of the 81 fresh Y copies, the 61 D files
and the 81 rebuilt copies. "Store commit written" appears only in a real run (push step).
- Deciding gate (rebuilt files): PASS. book 0.0016, trend 0.0004, carry 0.0002, value 0.0003, econ 0.0015 largest
  difference; book return correlation 0.99586.
- Reported gate (method before D4): FAIL. book and trend have 18 cells over, largest 0.0161. Decision month it would
  take: 2026-10.
- Would store 156 rows = 78 files x (2026-10, 2026-11). All 16 front futures come from "daily close". All 16 daily
  files are present on the runner, including CL=F (268 months), HO=F (267), RB=F (266) and NG=F (268), and all match
  the store 100%. "Daily close where the bar is missing: 2026-11" is printed for all 16. No daily close differs from a
  bar by more than 0.5%. The 62 kind B rows are monthly bars with k = 1 for all (no |k - 1| > 1e-6). No open month, no
  named file.
- Fresh against store, months <= 2026-09: only CT=F, 0 / 46 / 0. Today's CT=F download lacks the 46 Sunday months the
  frozen file holds. This is why the method before D4 fails.
- Old beside new, book: 2026-10 -2.44% / -2.36%; 2026-11 +0.79% / +1.08%; 2026-12 (unfinished) +0.22% / +0.19%. Trend
  2026-11: +0.96% / +1.44%.
- Plausibility: the 2026-10 values against the frozen download's last row (intraday 10-30) have a median gap of 0.14%.
  The largest gaps are RB 4.2%, BZ 3.5% and HO 2.1%, all futures whose frozen row was intraday; BZ, LE and ZS equal
  the frozen daily file's October close exactly. Nothing looks wrong: no currency or index with k far from 1, no daily
  close far from a bar, no open month.
- Two things to note:
  - The deciding gate passes with little room: book 0.0016 against 0.002, econ 0.0015. The cause lies outside the 78
    files (daily D files and other inputs; item 13), so a FAIL is plausible soon, which is exactly where MUST 1 bites.
  - The dry-run status text says "Result: PASS - new months recorded" and "months restated: 2026-11" although nothing
    was recorded (SHOULD 3).

### 11. Tests and three deliberate breaks

In my clean clone (frozen inputs present, so T1, T2 and T10 run, not SKIP):
- tests/gm_store_smoke.py: GM STORE SMOKE OK (T1-T10 + T5b, 2 min 22 s);
- tests/gm_record_smoke.py: GM RECORD SMOKE OK;
- tests/gm_d2_smoke.py: GM D2 SMOKE PASSED;
- `python3 tests/run_tests.py`: ALL TESTS PASSED (22 min 17 s).

The breaks, each in a scratch copy:
- Break 1, the fresh value used for old months (store.compose): caught by T4 ("fresh revisions / extra / missing old
  months ignored"). GM STORE SMOKE FAILED: 1. T1, T2 and T10 do not catch it, since fresh = frozen there.
- Break 2, no settled rule (`settled()` always True): caught by T3, T5 (twice), T5b and T10, and T8 crashed.
- Break 3, the old method's files read by the D4 run (old method computed first and gm.panel.Y not restored, in
  record.py): NOT CAUGHT. gm_store_smoke OK, gm_record_smoke OK. Run on world w7, the break changes everything:
  - the deciding gate FAILS;
  - the decision month becomes 2026-10;
  - the run ends ERROR.

  It ended ERROR here only because of the MUST 1 path, by chance. On a day when the fresh files agree with the store
  in old months, it would pass silently. No test runs record.run with `--store` from end to end. This is a finding
  (SHOULD 1).

### 12. What else would bite on the first real run or in January

- MUST 1 (gate FAIL becomes ERROR) on the first FAIL. The margin is thin (10).
- Switch-on commit: tests break unless the .draft copies are updated (9). The commit without "[skip actions]" starts
  a real run (push trigger on .github/workflows/gm_live.yml): that is the first D4 run. It stores 2026-10/11 and
  restates the 2026-10/11 rows once.
- 4 January 2027 (Monday) 22:17 UTC: December is settled (last NYSE day Thu 12-31, 01-04 in the ^GSPC dates), so the
  run stores December. The 10th repeats it with nothing new (A2). The Tuesday weekly reads whatever store head
  exists. The 4th and the 10th share concurrency group gm-live, so the second run reads the first one's store.
- Reproducibility: the sha256 lists and d4_report go only to gm-live-status, which is force-pushed every run, and to
  the Actions log (90 days). The store itself is permanent, but item 12's prints of each run are not (SHOULD 2).
- If a front future's month ends on an NYSE holiday when CME trades, or the reverse, the daily close can miss the
  last-three-days window. It then falls back to the bar, or the month stays open and is printed. Rare.
- Item 13 limit stays: the daily D files (volatility) are read as fetched. They are the likely source of the gate's
  shrinking margin.

## Corrections

### MUST (before switch-on)

1. tools/gm_live/record.py, in `run()`, D4 block, just before `rr, radd, rres = returns_update(old_ret, comp,
   run_utc, tool)` (line 1011 in f9f90fd). Implement item 11 (b) as written ("FAIL: nothing recorded, nothing
   appended") for runs with `--store`:
   ```
   if d4 is not None and not pos_ok:            # D4 item 11 (b): a positions-gate FAIL records nothing
       rr, radd, rres = [list(r) for r in old_ret], [], []
       print("D4 item 11 (b): positions gate FAIL - nothing recorded, nothing appended")
   else:
       rr, radd, rres = returns_update(old_ret, comp, run_utc, tool)
   ```
   Then the invariant sees no official row, the run ends FAIL (exit 0, status shows the gate report), and nothing goes
   to the store. Add a test T11 to tests/gm_store_smoke.py: a FAIL run with a new spx/cash month must end FAIL, not
   ERROR, and write no returns row and no d4_append.csv. The alternative is to keep held rows but mark spx and cash
   "held" on a FAIL. That changes the registered strategy-record rule (EXTRA official whenever valued), so it needs
   the referee. The fix above needs nothing new: it is item 11 (b)'s own text.
2. Switch-on steps (9): copy the .d4 drafts over BOTH the .github workflow files and tools/gm_live/*.yml.draft; reword
   the draft header lines; keep the .d4 files or repoint T8; run tests/run_tests.py (ALL TESTS PASSED) on the
   switch-on tree before pushing.

### SHOULD (next version)

1. tests/gm_store_smoke.py: add an end-to-end `record.run --store` test on an invented world whose fresh files differ
   from the store in old months. Run 1 as is, run 2 with `d4_old_method` patched to return `res`. Compare decision
   month, ledger rows, lines, both gates and d4_append.csv (must be equal), and the old-method lines against a run
   without `--store` (must be equal). This catches break 3. my/cmp6.py is a working model.
2. gm_live.yml.d4 Record step: also copy live_out/d4_report.txt and the run.log sha256 block (or a d4_shas.txt) into
   gm-live-record, which is append-only. Item 12's prints then survive the force-pushed status branch and the 90-day
   log limit.
3. record.py dry run: status_text/L.status_text print "Result: PASS - new months recorded" and "months restated" in a
   dry run. Replace them with "would be recorded / would be restated" when `--dry-run`.
4. store.py `SIG_MAX` comment (line 127): the claim "exact up to 15 significant digits" is false below 0.01. Either fix
   the comment or choose the shortest text that gm.panel._csv reads back exactly (try repr, then 15, 14, ... digits).
   Today the read-back check already turns any miss into ERROR.
5. store.py `sym_class` (line 111): treat Y_000001_SS.csv (an index without "^") as an index for the k warning. Fix
   the grammar "a index".
6. gm_live.yml.d4 Status step: on a failed store push, also overwrite health.json with the error flag (as record.main
   does on ERROR) so the pages do not read a normal health file.

## Switch-on steps (after MUST 1 is in and tested)

1. Commit the MUST 1 fix and T11 with "[skip actions]". Run `python3 tests/run_tests.py`: ALL TESTS PASSED (with the
   frozen inputs present, so T1, T2 and T10 run).
2. Optional but cheap: start gm_live_d4_dry.yml once more by hand and read gm-live-dry (deciding gate, 156 values,
   no ERROR).
3. In ONE commit: copy tools/gm_live/workflows/gm_live.yml.d4 to .github/workflows/gm_live.yml and to
   tools/gm_live/gm_live.yml.draft; copy gm_week.yml.d4 to .github/workflows/gm_week.yml and to
   tools/gm_live/gm_week.yml.draft; reword the header lines; record the switch-on under the D4 entry in gm/CHANGES.md
   (date, this check, the dry-run run id). Run tests/run_tests.py on this tree.
4. Push that commit WITHOUT "[skip actions]": the push trigger starts the first real D4 run (or omit the trigger with
   "[skip actions]" and dispatch gm_live.yml by hand).
5. Read gm-live-status and the run log: store commit read 0c0cfe8, "store pushed: <sha>", 156 rows appended (2026-10,
   2026-11), deciding gate PASS, 2026-10/11 rows restated with old beside new. Then `git show
   origin/gm-price-store:manifest.csv` for 78 files with last month 2026-11.
6. Tell the user in plain words: the recorded October and November 2026 figures are restated once, and the running
   count of rule changes is 11.

## In plain words

The new price store does what the registered rule says. It keeps every month's prices fixed once they are used, takes
the futures' month-end prices from their daily closes so the missing "Sunday months" no longer break the record, and
the old and new methods in one run do not contaminate each other. The test run on GitHub shows the store would let the
record move forward again, where the old method fails.

One fix is needed first. When the continuity check fails, the run should end as a plain "failed, nothing recorded".
At the moment it crashes with an error instead, because the S&P and cash lines are always marked official. The
switch-on also has to update two draft copies, or the test suite fails.
