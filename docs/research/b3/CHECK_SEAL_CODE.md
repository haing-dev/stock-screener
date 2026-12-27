# Independent code check: seal gap closed (Korea bond futures, London cocoa, rouble and EM-yield codes)

Checker: Opus. I did not propose, referee or build this change. Date 2026-12-27 UTC. Objects: build commit 8bf1e88 (no
later commit touches these files; HEAD 930fee8c), checked against gm/CHANGES.md first entry "data: seal gap closed: ..."
items 1-12 and docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md (section 4 lines, section 6 procedure, section 8
corrections, section 9 order and outcomes). Part B (London cocoa QC1-QC12 Comdty) is built on the user's "ok" of
2026-12-22, so the "with part B" counts apply.

What I did: I read code, lists, lock metadata, build reports and the readers. I ran the tests on a private clone. I
applied 28 planted defects to a second clone, one at a time. I ran the coverage script on invented request files and on
the 65 request templates in the repo. I read and computed nothing from any series: names, codes, hashes, counts and
status words only. I had no PC access, queued nothing and started no workflow.

## Verdict: APPROVED WITH CORRECTIONS

`tools/bbgq/jobs/seal_rebuild_v1.py` may be queued AS IS (sha256 below). No code change is needed before the PC run. One
procedural MUST comes before queuing: a names-only folder check (P1). Two MUSTs come later and do not block the run:
the engine deploy script (M1, before the next engine deploy) and the coverage script's recognition (M2, before its
first use on a real request file).

Job: `tools/bbgq/jobs/seal_rebuild_v1.py`, seal_rebuild-1.0.0, 35,722 bytes, sha256
`5bd1ee2dd2d21a275e5316903b2f4b4df0d934d5aecbebecec54255e789e8725` (= BUILD_SEAL.md section 3).
Coverage script: `tools/bbgq/seal_coverage.py`, seal_coverage-1.0.0, sha256
`42b02da15893ef918977ec6d53a841cf03e63014da19ede9a9844eb4658ca58f`.

## 1. Lists (entry item 2, ruling section 4)

| check | result |
|---|---|
| `tools/bbgq/untouched_markets.csv` = parent bytes + the two code blocks of ruling section 4 (part A, part B), appended in order | yes, byte-exact (parsed from the ruling file by my own script); final newline kept, no `\r` |
| `tools/lseg/lseg_untouched.csv` = parent bytes + the third code block (four lines) | yes, byte-exact |
| any old line changed | none (both new files start with the parent's bytes) |
| sha256 at the parent of 8bf1e88 | `95bce64e...92395454` / `17ec5fb3...ef705185` |
| frozen copies `tests/data/untouched_markets_lockv2.csv` / `lseg_untouched_lockv5.csv` | `95bce64e...92395454` / `17ec5fb3...ef705185` = the parent files = LOCK_v2 / LOCK_LSEG_v5 config |
| new sha256 | `c2b9d0a0...1886cdb` / `57c828a6...ed1e039b` = the job's NEW_LIST_SHA = BUILD_SEAL.md section 3 |
| rows / tickers | 360 / 269 -> 374 / 283; LSEG 4 -> 8 patterns |
| the job's embedded ADDED_LINES | old lib bytes + ADDED_LINES gives exactly the new sha256 (the job checks this before writing) |

## 2. STOP condition (entry item 10)

LSEG patterns, my own scan (not the builder's):
- The 4,608 stored ids of LOCK_LSEG_v5.json: the old list flags 269 (= the lock's `untouched_series`). The new patterns
  add exactly `M|HP:KTBc1|CLOSE` and `M|HP:10TBc1|CLOSE`, both expected.
- The 496 FAILED catalog rows of `lseg_build_v5.txt`: only `HP:LKTBc1|CLOSE` (empty), expected.
  4,608 + 496 = 5,104 catalog rows, so G7's three LSEG rows are complete.
- Every token of 342 files: `tools/lseg/*.csv|*.py`, `tools/lseg/jobs`, `tools/bbgq/lib/*.py` (incl. `mon_lseg.py`),
  `tools/bbgq/jobs/*.py`, `tools/bbgq/*.csv`, all of `tools/**/*.py`, `gm/*.py` and its csv files, `macro/**`
  (py, csv, json), `docs/research/specs/*.md` and `docs/data_requests/*.py`. Newly flagged tokens appear in only three
  places:
  - `tools/bbgq/jobs/b3_datacheck_v1.py` / `b3_datacheck_v2.py`: `KTBC1`, `LKTBC1`, `10TBC1`, `RUB=`, `RUB1M=`,
    `RUB3M=`, `KR10YT=RR`, `ZA10YT=RR`. These are the B3 job's own seal probes, which exist to test these flags.
    Expected.
  - `docs/data_requests/build_lseg_pull3.py` (`KTBc1`, `LKTBc1`) and `build_lseg_pull4.py` (`10TBc1`): the old request
    builders that asked for these codes. They write request files and read no store. Expected.
  - No hit in `gm/`, any spec, any LSEG config list, the weekly builder / job, `mon_lseg` / `mon_lseg_v1`,
    `build_lseg_monitor.py` or `macro/`.

Bloomberg tickers:
- `KE1 Comdty`, `KAA1 Comdty`, `QC1`-`QC12 Comdty` appear only in four kinds of file: the request ticker lists and
  builders (`docs/data_requests/...`), `b3_datacheck_v2.py` (probe), the new job and the new tests. No hit in `gm/`,
  `tools/bbgq/lib`, `live_sources.csv` or any spec.
- LOCK_v2.json holds no per-ticker metadata (counts only: `untouched_series` 152, `untouched_tickers` 269,
  `untouched_listed` 269, catalog 4,210 rows). I therefore used the catalog lines that `bbg_visit_merge_v1.txt`
  printed. The added tickers have exactly 18 rows:
  - KE1 (R10) and KAA1 (R8);
  - QC1 x5 fields (R11);
  - QC2, QC5, QC7 (R11), and QC3, QC4, QC6, QC8-QC11 (first pull);
  - QC12, empty.
  That is 17 stored rows, so `untouched_series` goes 152 -> 169 and tickers 269 -> 283. These are the job's
  registered figures.
- `QC1 Index` (OMXS30), `SM1 Index` and `QS1 Index` stay off the list.

Outcome: no STOP condition met. Every match is one of the expected rows.

Registered figures in the job's REG, each checked by me against its source: old lock ids `d85a46cb...ea41fc9` /
`90322681...b4c074c` (lock files); untouched_series 152 -> 169 and 269 -> 271; tickers / listed 283 / 283; changed
rows 18 / 3; canonical sha256 of LOCK_LSEG_v5.json `series` `32baa430...2c8869` (4,608) and `tables`
`f30853dc...a12c81`; reader sha256 `0b26bb21...ca8e6351` / `0d1b500d...e16198de` (= the repo readers, unchanged);
seal date 2010-12-31 in both locks; Bloomberg tables 5, LSEG 4; the four other LSEG lists and `live_sources.csv` in
the repo = the v5 / v2 config hashes. All correct.

## 3. The rebuild job (entry items 3, 5, 6)

- Start pins:
  - The job refuses before writing anything unless the two readers in `lib\` have the registered sha256, the `lib\`
    list copies are the OLD lists, old bytes + registered lines give the NEW sha256, `work2` does not exist and the
    other lists are present.
  - The readers are loaded from those exact files and re-hashed after loading.
  - Per store, the job refuses unless the old LOCK = the registered id = `lock_id_of(old manifest)`.
  - Tested (C1a-C1e), and caught by my plants J1-J3.
- Where it writes:
  - `work2\config` (written outside the guard and read back against the new sha256), `work2\bbg`, `work2\lseg`.
  - The readers get the lists explicitly (`untouched_csv=`, `cfg_dir=`). `lib\live_sources.csv` is passed from `lib`,
    as the entry allows.
- Read-only on `local\work`:
  - The open() guard refuses every write under `local\work` and every `*.pkl` there.
  - RO compares size + mtime_ns of every old file, and the sha256 of the metadata files, before and after.
  - `os.open` / `os.replace` are not guarded (U9), but neither reader uses them outside `work_dir`. RO would see such a
    change.
- Opens no table / runs no check code / creates no Panel:
  - True for the stores' tables: no old or new `*.pkl` is opened; any read of a table under `work2` is refused.
  - No `bbg_check` / `lseg_check` import, no Panel.
  - The `rep` dict that the builds return (LSEG `rep` carries the entries' values) is thrown away, never printed.
- Can it produce v3 / v6 without opening tables? Yes, but only by doing what v2 / v5 did:
  - `bbgdata.build` and `lsegdata.build` re-read every workbook cell with openpyxl, and so hold every value in memory,
    sealed years and set-aside series included.
  - They compute the content hashes and write new tables into `work2`.
  - The readers have no other path: the lock hashes the table contents, so the tables must be rebuilt.
  - This is inside "opens no table" as the entry is written: the entry orders a rebuild "from the same workbook
    folders ..., reader code unchanged", so a re-parse of the workbooks is what it orders. The seal is a read guard on
    Panel and is not touched.
  - Nothing is printed from it. The LSEG `pull_date` is the workbook's mtime, so a re-saved workbook with unchanged
    bytes can still change rows and fail G5 / G7. That fails closed and is the intended outcome (ruling S3).
- What it prints:
  - Gate lines; CHANGED rows as `file|sheet|ticker|field|status` / `file|fn|code|field|per|status`. Any status word
    outside the readers' vocabulary prints as `other`; any key that does not fit the safe pattern prints as
    `[withheld]`.
  - On failure only: NOT CHANGED / REMOVED / COLUMN keys (column names, never contents) and DIFF keys with hashes
    and sizes.
  - Exception text never; DIR paths, which are already public.
  - LOCKMETA: v2's warnings for Bloomberg are already public in LOCK_v2.json; the LSEG warnings are file / sheet
    names already printed in `lseg_build_v5.txt`.
  - No price, return, level or statistic.
- Gates G1-G11 match item 6 one by one. G2 compares with the old manifest (U1). G7 checks the exact set, the
  registered reason, no 1 -> 0 and no other column. G8 exempts exactly the registered counts and checks the old figure
  too. G10 is the substitution proof. G11: LSEG series and tables = both the old `lock.json` and the pinned v5 hashes;
  the access log is checked for both stores.
- Fail closed:
  - Any exception inside build or gates means BUILD FAILED and every gate counts as failed.
  - A guard refusal means RO FAIL.
  - LOCKMETA is printed only when every line passes.
  - A reader import failure (e.g. a Smart App Control block) happens before `work2` exists, so nothing is written.
- Outcomes of item 10: VERDICT per store ("ALL GATES PASS | lock v3 <id> | lock v2 <id>", or "NOT REGISTRABLE | failed
  ... | lock v2 stays the lock of record"), and one store may pass alone.
- Runner fit:
  - `wrds_watch.ps1` sets `BBG_DIR`, `BBG_WORK` and PYTHONPATH `lib;pylib`, and leaves `LSEG_DIRS` unset.
  - So the folders are the same two that `lseg_build_v5` printed.
  - The 150-minute limit is well above the v2 build (140 s) plus the v5 build.

## 4. Registered jobs and pins (entry items 3-4, M1, M2)

- `git diff 8bf1e88^ HEAD` touches no registered PC job, neither reader, nothing in `gm/`, no lock file, no workflow
  and not `build_engine.py`. In `tools/` it adds only the new job and the coverage script.
- `b3_datacheck_v2.py` is still `a8474fdb...607228` (the smoke prints it).
- What pins the old list hashes:
  - `gm_b1_v1.py` 62, `gm_b2_v1.py` 63, `gm_postb2_v1.py` 65 pin `lseg_untouched.csv` = `17ec5fb3...`, checked
    against `local\lib` and the store manifest.
  - `b3_datacheck_v2.py` compares `lib\untouched_markets.csv` with the Bloomberg manifest and pins locks v2 / v5.
  - The lock files record both hashes.
  - All still hold, because `local\lib` keeps the old lists.
- How the smokes now read the frozen copies:
  - `b1_curve_smoke`, `b2_batch_smoke` and `postb2_smoke` copy BOTH frozen lists into the job's mock lib after the
    copy loop.
  - The v2 cases of `b3_datacheck_smoke` build the mock stores and lib from the frozen lists (N0 checks their sha256).
  - N1-N5 run the same v2 job on the new lists.
- Other smokes (a1, a2, diag_a2, core_v1, diag_preb, bbgq) copy the repo Bloomberg list but pin no hash of it, and pass.

## 5. Coverage script (entry item 8, M7)

- Names only; exit 2 and "NOT TO BE GIVEN OUT" when any recognised code is NOT covered; exit 1 when a file is
  unreadable.
- On the 65 xlsx files under `docs/data_requests` with the new lists: exit 0, 837 recognised codes, all covered (the
  builder's claim holds).
- Invented request files (scratch only):
  - LSEG formulas: `KTBc1` covered, `RUB=` covered, `BMKO10Y` covered, `BMUS10Y` not recognised (right), `<LCCc3>`
    covered.
  - `EURTRY=`, a contract `10TBH5` and `KRWIRS5Y=` are recognised and NOT covered. Exit 2, which is right: none of them
    is held back by the lists.
  - Bloomberg: `KE1 Comdty` covered; `KE2`, `KAA2`, `QCH5 Comdty` and `GTKRW10Y Govt` NOT covered (exit 2, right);
    `QC1 Index`, `SM1 Index` and `TUBR1W Index` not recognised (right).
  - A clean file: exit 0.
  - With the old lists, exactly the newly listed codes turn NOT covered.
- GAP (fails open), now M2. These forms are NOT recognised, so a file holding them would be "may be given out" and
  the series would arrive unflagged:
  - Bloomberg local swap / OIS / money-market tickers of the 19 bond markets: `PZSWO5`, `KWSWO5`, `IRSWNI5`,
    `CCSWNI5` and `HFSW5 Curncy`; `WIBR3M`, `TRLIB3M` and `SHIF3M Index`; `KWCDC Curncy`.
  - Datastream local deposit codes in the `EC<ccy>3M` form, which the repo already uses for developed markets (e.g.
    `ECTRY3M`, `ECPLN3M`).
  - Lower-case Bloomberg tickers.
  - The ruling's line puts "the same government's local-currency rates, at any tenor, including ... local swap rates"
    inside the set-aside, and its section 2 table names "EM swap" and "EM `EC<ccy>3M`" as families it checked.
  - No such code was ever requested: none is in any ticker list or template, so no existing lock is affected.
  - But B3's stated next step is local 3-month rates for 14 currencies. If the request for it uses one of these forms,
    the rule would not stop it.

## 6. Planted defects (28, one text change each, on a scratch clone; tests run: seal_lists, seal_coverage, seal_rebuild, plus b3_datacheck for list plants)

| # | plant | caught by |
|---|---|---|
| L1 | Bloomberg list: one added reason "(Korea)" -> "(korea)" | lists L2, rebuild C0 |
| L2 | Bloomberg list: QC12 line dropped | lists, coverage V3, rebuild C0, b3 N1 |
| L3 | LSEG RUB pattern `*` -> `+` (misses `RUB=`) | lists, coverage V2, rebuild C0, b3 N2/N4 |
| L4 | frozen copy: one old row edited | lists L1, rebuild C0, b3 N0 |
| J1 | start pin: reader refusal disabled | rebuild C1a |
| J2 | start pin: old-list refusal disabled | rebuild C1b |
| J3 | work2-exists refusal disabled | rebuild C1c |
| J4 | G2 compares size only (not sha256) | MISSED (the planted workbook change also changes the size) |
| J5 | G3 always PASS | rebuild G3 |
| J6 | G4 ignores the other config lists | rebuild G4 |
| J7 | G5 compares rows instead of content_sha256 | rebuild G5 |
| J8 | G6 key columns not compared | MISSED (only a missing row is planted; G7 would still FAIL on a key change) |
| J9 | G7 ignores flags removed | rebuild G7 (both stores) |
| J10 | G7 Bloomberg reason not checked | MISSED |
| J11 | G7 LSEG reason not checked | MISSED |
| J12 | G8 Bloomberg ticker counts not checked | rebuild G8 |
| J13 | G9 compares the number of warnings only | MISSED |
| J14 | G10 new LOCK file not compared | rebuild G10 |
| J15 | G11 access log not gated | rebuild G11 |
| J16 | G11 pinned v5 series hash not checked | rebuild G11 |
| J17 | guard: writes under the old store allowed | rebuild GUARD |
| J18 | RO ignores the snapshot | rebuild G11 / RO |
| J19 | registered changed_rows LSEG 3 -> 2 | rebuild C0 |
| J20 | registered untouched_series 169 -> 170 | MISSED (the smoke replaces REG with mock figures) |
| V1 | coverage never refuses (exit 0) | coverage V2 |
| V2 | coverage: QC root not recognised | coverage V2 / V3 |
| V3 | coverage: LSEG flag without normalising the code | coverage V1 / V2 |
| V4 | coverage: Workspace EM-yield recognition dropped | coverage V2 |

Caught 22 of 28. The six misses are test gaps, not code faults:
- I verified the code of G2, G6, G7 reason and G9 by reading it.
- I verified the REG figures against the lock files and the entry (section 2).
- G10 / G7 give a second line of defence for J4 / J8.
- G4 pins the lists from which the reasons come (J10 / J11).
None changes the verdict on the job.

## 7. Tests run (private clone, HEAD 930fee8c; cloud container without a data cache)

- `seal_lists_smoke` OK, `seal_rebuild_smoke` OK (all checks), `seal_coverage_smoke` OK; `b1_curve_smoke`,
  `b2_batch_smoke`, `postb2_smoke` and `b3_datacheck_smoke` (incl. N0-N5) PASSED.
- `python3 tests/run_tests.py`: last line "1 FAILED: T6 local holidays: ..." = only the known pre-existing
  `gm_sources_smoke` T6 failure (no local data cache). Every other check passed: the three seal smokes,
  `b3_datacheck_smoke`, the three repointed smokes, and the desk and screens smokes of other sessions. The FAIL words
  inside the smokes' outputs belong to their planted negative cases. No failure comes from this build.
- The coverage script on all 65 request templates (new lists): exit 0.

## 8. Rulings on BUILD_SEAL.md section 7 ("unclear" points)

- U1 (34 vs 35 LSEG workbooks): the builder's reading stands. LOCK_LSEG_v5.json and `lseg_build_v5.txt` hold 34; the
  entry's "35" is a slip in a parenthetical description. G2's test is equality with the old manifest, whose identity
  the lock id proves. The RESULT paragraph (d) prints 34 and names the slip.
- U2 (sealed_access.log for both stores): right. Ruling section 6 says "For both"; the entry's sentence order is not
  a restriction.
- U3 (stricter than the entry, a-g): all accepted. They only fail closed. Note on (c): if a run dies after `work2`
  is created (e.g. at the 150-minute limit), a second run needs `work2` renamed and a new job name. That is a re-run
  of a run that produced no verdict, not a second try at the gates; the lead records it as such.
- U4 (failure diagnostics print keys, column names, hashes): accepted. It is item 10's "differing items named (keys,
  names, hashes)", and nothing beyond keys and status words is printed.
- U5 (new lists built inside the job from the old lib bytes + embedded lines, sha256-checked before any write): it
  meets item 5 ("refuses ... unless both new lists have the registered sha256") and keeps `lib` old (M1). Accepted.
- U6 (LSEG folders restated before the reader import): the restatement is identical to `lsegdata.default_dirs()`, and
  the runner sets no `LSEG_DIRS`. Accepted.
- U7 (likely FAIL modes: stray or re-saved files in the three workbook folders): right reading; the gates are meant
  to fail. Because the run is meant to happen once, the names-only folder check P1 is required before queuing.
- U8 (count 13 vs 14): the REGISTERED line under the entry corrects item 11. RESULT (d) prints "running count 14
  (item 11's 13 predates D6; see the REGISTERED line)".
- U9 (guard covers open / io.open only): accepted, with RO as the backstop. A writer that restored size and mtime
  would pass RO, but neither reader does that.
- U10 (`build_engine.py` ships the repo lists into `engine_pkg/lib` = `local\lib`): a real hazard, now M1. Until it
  is fixed, an engine deploy would put the new lists into `local\lib`. That breaks M1, makes `gm_b1_v1`, `gm_b2_v1`,
  `gm_postb2_v1` and `b3_datacheck_v2` refuse on reproduction, and makes this job refuse if the deploy comes first
  (fail closed).
- U11 (coverage recognition rules): the "wider than the lists" design is right, but the rules are not yet wide enough
  for item 8. See M2.
- U12 (QC12 empty: 18 changed rows, 17 stored): confirmed from the catalog lines of `bbg_visit_merge_v1.txt`.

## 9. Corrections

MUST before the PC run (procedural; no code change):
- P1. Before queuing, the lead compares a names-only listing (name, size, modification time; no file opened) of three
  folders with the workbooks of LOCK_v2.json / LOCK_LSEG_v5.json and with the warnings that name files (LOCK_v2.json
  `warnings`; `lseg_build_v5.txt` lines 1188 ff.):
  - `...\Bloomberg_UBC_pull_2026-11-04\pulled results`;
  - `Documents\WRDS results\lseg\pull_2026-11-12`;
  - `G:\My Drive\Screener project\LSEG\09_contract_identity`.
  If any `*.xls*` file is new, missing or has another size, do not queue: report it to the referee (outcome table,
  "differs in more than the flags"). An mtime-only change is information, but for the LSEG files it can still move
  rows (the pull date = mtime). Record it, and expect G5 / G7 to decide.

MUST later (not before this run):
- M1. Before the next engine deploy: `tools/bbgq/build_engine.py` must not ship the new lists into `engine_pkg/lib`.
  Ship the frozen copies under the lib names, or leave the lists out (the lead decides how, as BUILD_SEAL U10
  proposes). Until then, no engine deploy.
- M2. Before `seal_coverage.py` is used on any real request file (at the latest before B3's local-rate request), its
  recognition must cover the forms in section 5:
  - Bloomberg local swap / OIS / money-market tickers of the 19 bond markets;
  - Datastream `EC<ccy>3M`-style deposit codes and other local-rate forms of the 19;
  - case-insensitive tickers.
  Better still, add a fail-closed line that counts any unrecognised code containing a currency or country token of
  the 45 markets as "UNSURE -> not to be given out". A new version, a smoke case for each form, and a short recheck.
  Related, for the lead and the referee: no LSEG pattern holds local 3-month rates of the 19 bond markets in the
  Datastream form, so such a pull also needs a registered list change first (item 8 works as intended once M2 is
  done).

SHOULD (tests only; the job stays as queued):
- S1. Add to `seal_rebuild_smoke`:
  - a workbook change of equal size (or the old manifest's workbook sha256 alone changed and resealed) for G2;
  - a key swap between two catalog rows for G6;
  - a wrong reason on an expected row, both stores, for G7;
  - a warning replaced by another of the same count for G9;
  - a check that the job's REG figures equal the entry and the lock files (old lock ids, 152/169, 283/283, 18/3,
    269/271, 4,608, the two v5 canonical hashes).
- S2. If a job v2 is ever needed: print the numpy / pandas / openpyxl versions in the JOB line, and check `lib`'s other
  four LSEG lists and `live_sources.csv` against the old manifests' config before the build, so that such a refusal
  writes nothing.
- S3. RESULT wording: 34 LSEG workbooks (U1); running count 14 (U8).

## 10. PC steps (for the lead)

1. P1 above. Also confirm `Documents\WRDS results\local\work2` does not exist.
2. Do not deploy anything to `local\lib`. It must keep `bbgdata.py` (`0b26bb21...`), `lsegdata.py` (`0d1b500d...`),
   the OLD `untouched_markets.csv` (`95bce64e...`) and `lseg_untouched.csv` (`17ec5fb3...`), `live_sources.csv` and the
   four other LSEG lists.
3. Copy `tools/bbgq/jobs/seal_rebuild_v1.py` under a NEW unique outputs name and write it to
   `Documents\WRDS results\local\jobs\seal_rebuild_v1.py`. Read it back and compare its sha256 with
   `5bd1ee2dd2d21a275e5316903b2f4b4df0d934d5aecbebecec54255e789e8725`.
4. The runner runs it once. Report: `local\results\seal_rebuild_v1.txt` (and `.err.txt`, which should be empty).
5. Read in the report:
   - the JOB line (its sha256 = step 3);
   - the PIN lines (all OK), the OLD lines (lock v2 `d85a46cb...`, lock v5 `90322681...`), the CONFIG lines (6
     files; the two lists = the new sha256, the other four = the v5 config), the DIR lines (both found);
   - per store G1-G11 and RO, each PASS: G2 "workbooks new 12 / old 12" and "new 34 / old 34" plus the NOTE line; G7
     18 / 3 CHANGED rows, every one "expected", no NOT CHANGED / REMOVED / COLUMN line; G8 152 -> 169 / 283 / 283 and
     269 -> 271; G11 "identical to" and "unchanged, absent";
   - any MTIME / NAME lines (information) and any GUARD line (must be absent);
   - VERDICT per store with both lock ids, LOCKMETA, and SUMMARY.
   Then write LOCK_v3.json / LOCK_LSEG_v6.json from LOCKMETA, update CLAUDE.md, and paste RESULT (c)-(e).
6. Any FAIL: ruling section 9 outcome table. `work2` stays as built and is read by nothing.

## 11. In plain words

The new lists hide exactly what the referee wrote: the Korean bond futures, the London cocoa futures, rouble codes and
emerging-market bond-yield codes. Nothing else changed, and nothing the engine or any registered study reads gets
hidden. The PC job that builds the two new data stores is sound and may be run as it is. It builds them next to the old
ones and touches the old ones in no way. It refuses to start if anything is not exactly as registered, and it proves
that the only difference is the hidden mark on 18 Bloomberg and 3 LSEG rows. Before running it, check the three folders
for stray or changed files, so the single run is not wasted. Two things must be fixed later, before they are used: the
engine deploy script would copy the new lists over the old ones on the PC, and the request-file checker does not yet
recognise some kinds of local interest-rate codes of the set-aside countries.
