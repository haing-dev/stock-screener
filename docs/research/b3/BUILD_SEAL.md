# Build note: seal gap closed (Korea bond futures, London cocoa, rouble and EM-yield codes)

Builder: Opus (neither proposer nor referee). Date 2026-12-23 UTC. Object: gm/CHANGES.md FIRST entry "data: seal gap
closed: ..." (registered 2026-12-22), item 9 step (3) only: lists and tests (items 2, 4), rebuild job (item 5 with the
gates of item 6), coverage script (item 8). Ruling: docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md (section 4 lines,
section 6 procedure, section 8 M1-M7 / S1-S3). Not built here: b3_datacheck_v3 (step 7, later). Nothing was queued,
nothing ran on the PC, no workflow was started. No licensed value, price, return, level or statistic was read, computed or
printed; all tests use invented data or names / hashes / counts from committed metadata.

PART B IS BUILT. The lead asked the user, in a paragraph of its own: "shall I add the London cocoa futures to the
Bloomberg set-aside list in the same rebuild?" (after explaining that the check found London cocoa futures in the
Bloomberg data without the held-back mark, that cocoa is one of the 45 set-aside markets and that London cocoa is already
held back in the LSEG data). Her answer, 2026-12-22 (her local date), word for word: "ok". So the "with part B" counts
apply everywhere (Bloomberg 374 rows / 283 tickers; G7 18 rows; untouched_series 152 -> 169; tickers / listed 283).

## 1. Files

| file | what |
|---|---|
| `tools/bbgq/untouched_markets.csv` | + 14 rows = ruling section 4 part A (KE1, KAA1 Comdty) and part B (QC1-QC12 Comdty), appended in order |
| `tools/lseg/lseg_untouched.csv` | + 4 lines = ruling section 4 (Korea futures, RUB, Workspace EM yields, Datastream EM benchmarks) |
| `tests/data/untouched_markets_lockv2.csv` | frozen copy of the old Bloomberg list (= lock v2, = PC `local\lib`) |
| `tests/data/lseg_untouched_lockv5.csv` | frozen copy of the old LSEG list (= lock v5, = PC `local\lib`) |
| `tests/b1_curve_smoke.py`, `tests/b2_batch_smoke.py`, `tests/postb2_smoke.py` | copy BOTH frozen lists into the job's mock lib (the PC lib keeps the old lists) |
| `tests/b3_datacheck_smoke.py` | every v2 case reads the frozen lists; new cases N0-N5 run the same v2 job on stores built with the NEW lists |
| `tests/seal_lists_smoke.py` (new) | lists = frozen + the ruling's lines (read from the ruling itself), hashes, counts, flags, STOP rule, old pins |
| `tools/bbgq/jobs/seal_rebuild_v1.py` (new) | the PC rebuild job (item 5), gates G1-G11 (item 6) |
| `tests/seal_rebuild_smoke.py` (new) | the job on mock stores built with the real readers: clean pass, refusals, one planted FAIL per gate |
| `tools/bbgq/seal_coverage.py` (new) | the coverage script (item 8 / M7) |
| `tests/seal_coverage_smoke.py` (new) | its test (mock request files and the real templates in `docs/data_requests`) |
| `tests/run_tests.py` | runs the three new smokes |
| `docs/research/b3/BUILD_SEAL.md` | this note |

Unchanged on purpose: both readers, every registered PC job (incl. `gm_b1_v1.py`, `gm_b2_v1.py`, `gm_postb2_v1.py`,
`b3_datacheck_v2.py`), `gm/`, the lock files, workflows, MONITOR_PROTOCOL, the registered text in gm/CHANGES.md.

## 2. Item by item

| entry item | done how |
|---|---|
| 2 lists | exact lines of the ruling's section 4, appended after the last line, final newline kept, no `\r`; `seal_lists_smoke` L2 checks new list == frozen list + the code-block lines of the ruling's section 4 (parsed from the ruling file) |
| 2 counts | Bloomberg 360 rows / 269 tickers -> 374 / 283 (L2); LSEG 6 lines -> 10 (4 + 4 patterns, one comment line, header) |
| 2 "45 markets unchanged" | no row of the old lists changed (the new files start with the old bytes) |
| 3 where | job builds `local\work2\bbg`, `work2\lseg`, lists in `work2\config` (the 4 other LSEG lists copied byte-identical from `local\lib`), passes them explicitly (`bbgdata.build(..., live_csv=lib\live_sources.csv, untouched_csv=work2\config\untouched_markets.csv)`, `lsegdata.build(dirs, work2, cfg_dir=work2\config)`); `local\work` and `local\lib` are only read |
| 4 tests | frozen copies with the registered sha256; the three smokes + the v2 cases of b3_datacheck_smoke read them, in the same commit as the list change; new cases in `b3_datacheck_smoke` (N1-N5) and `seal_lists_smoke` |
| 5 job | one file, stdlib + the two unchanged readers; refuses to start unless both readers and both new lists have the registered sha256 (and more, section 6); reads `local\work` read-only; opens no table, runs no check code, creates no Panel, prints no catalog text beyond keys and status words |
| 6 gates | G1-G11 per store, each printed PASS / FAIL, plus RO (section 6 below) |
| 8 coverage | `tools/bbgq/seal_coverage.py`, names only, exit 2 when any code of the 45 markets is NOT covered |
| 10 STOP | checked before commit and pinned as a test (section 5) |

## 3. Hashes and counts (for RESULT (b))

| list | old sha256 | new sha256 | rows / tickers |
|---|---|---|---|
| `tools/bbgq/untouched_markets.csv` | `95bce64e4313716abc0297796272db77b4a5ed505c0f90a0f2e553ae92395454` | `c2b9d0a08a6a13511b68371c8629c3ccb9f6d812b0fb07624754da94d1886cdb` | 360 / 269 -> 374 / 283 |
| `tools/lseg/lseg_untouched.csv` | `17ec5fb38c2cc3b3f337adac2478d04c100fb949bcbcfe159fd53f26ef705185` | `57c828a621b65e558a3fbb126f34405f348ae93db1706b73c1ee24b8ed1e039b` | 4 -> 8 patterns |

Frozen copies: `tests/data/untouched_markets_lockv2.csv` = `95bce64e...92395454`, `tests/data/lseg_untouched_lockv5.csv`
= `17ec5fb3...ef705185` (checked by `seal_lists_smoke` L1 and `b3_datacheck_smoke` N0).

Job: `tools/bbgq/jobs/seal_rebuild_v1.py` sha256 `5bd1ee2dd2d21a275e5316903b2f4b4df0d934d5aecbebecec54255e789e8725` (seal_rebuild-1.0.0). Coverage script:
`tools/bbgq/seal_coverage.py` sha256 `42b02da15893ef918977ec6d53a841cf03e63014da19ede9a9844eb4658ca58f` (seal_coverage-1.0.0). Pins inside the job: readers
`0b26bb21...ca8e6351` (bbgdata-1.2.0), `0d1b500d...e16198de` (lsegdata-1.0.0); old and new list hashes above; old lock
ids `d85a46cb...ea41fc9` (v2), `90322681...b4c074c` (v5); canonical-JSON sha256 of LOCK_LSEG_v5.json `series` (4,608
entries) `32baa430...2c8869` and `tables` `f30853dc...a12c81` (G11).

## 4. Where the old list hashes are pinned (grep for `95bce64e`, `17ec5fb3` and the two file names)

| place | pins | after this build |
|---|---|---|
| `tools/bbgq/jobs/gm_b1_v1.py` 62, `gm_b2_v1.py` 63, `gm_postb2_v1.py` 65 | `lseg_untouched.csv` = `17ec5fb3...` (LIB_SHA, checked against `local\lib` and the store manifest) | unchanged, byte-identical; valid because `local\lib` keeps the old list (M1) |
| `tools/bbgq/jobs/b3_datacheck_v2.py` | compares `lib\untouched_markets.csv` with the Bloomberg manifest's config hash; REG locks v2 / v5 | unchanged (sha256 `a8474fdb...607228`); the v2 report stays the "old" report |
| `docs/research/bbg/LOCK_v1.json`, `LOCK_v2.json`, `docs/research/lseg/LOCK_LSEG_v1..v5.json` | config hashes of the builds they record | unchanged (records) |
| `tests/b1_curve_smoke.py`, `b2_batch_smoke.py`, `postb2_smoke.py` | copied `tools/lseg/*.csv` into the job's lib, so the job's LIB_SHA check saw the repo list | now copy the frozen lists (both) after the copy loop |
| `tests/b3_datacheck_smoke.py` | built its mock stores and lib from the repo lists, expected "flag no" / "NOT covered" | v2 cases read the frozen lists; N cases use the new ones |
| `tests/a1_panel_smoke.py`, `a2_batch_smoke.py`, `diag_a2_smoke.py`, `core_v1_smoke.py`, `diag_preb_smoke.py`, `bbgq_smoke.py` | copy the repo Bloomberg list into a mock lib, pin no hash of it | left as they are (the entry names only b1 / b2 / post-B2 / b3); they pass with the new list (run_tests) |
| `tools/bbgq/build_engine.py` (LIBS) | deploys `tools/bbgq/untouched_markets.csv` into `engine_pkg/lib` = `local\lib` | NOT changed; see open point U10 |

## 5. STOP conditions checked (entry item 10, ruling section 9 row 2)

All checked BEFORE the list commit and kept as tests (`seal_lists_smoke` L4, `b3_datacheck_smoke` N2, `seal_coverage_smoke` V3):
- The 4,608 stored ids of LOCK_LSEG_v5.json: the old list flags 269 (= the lock's `untouched_series`); the new list adds
  exactly `KTBc1` and `10TBc1` (269 -> 271). `LKTBc1` is an empty catalog row (G7 expects it).
- Every code token (split at `:`, `|`, `#`) of `tools/lseg/*.csv` (engine map, spec needs, roots, live sources,
  exclusions), `tools/lseg/*.py` and `tools/lseg/jobs/*.py` (weekly builder and job), `tools/bbgq/lib/*.py` (incl.
  `mon_lseg.py`), `tools/bbgq/jobs/mon_lseg_v1.py`, `docs/data_requests/build_lseg_monitor.py`, `gm/*.py`,
  `docs/research/specs/*.md`, `tools/bbgq/live_sources.csv` (87 files, ~220,000 tokens in the first scan): NO token newly flagged.
- A fixed list of codes that must stay visible (book currencies EUR= JPY= GBP= KRW= BRL= MXN= ZAR=, developed yields
  US/DE/JP/CA/AU/GB ..YT=RR, developed Datastream benchmarks BMUS BMJP BMUK BMBD BMCN BMAU BMSW BMNW BMFR BMIT BMES BMNZ
  BMSD, rate / commodity futures, swaps and OIS codes, equity and statistics codes, `KTB`, `RUBBER`): none flagged.
- The 14 added Bloomberg tickers: no hit in `gm/`, `tools/bbgq/lib/*.py`, `tools/bbgq/live_sources.csv`, the specs or
  any `tools/bbgq/jobs/gm_*.py`. `QC1 Index` (OMXS30), `SM1 Index` (SMI), `QS1 Index` stay off the list (exact strings).
- The coverage script on the real request templates (L8, L10, Bloomberg files 3 and 5): with the OLD lists exactly the
  17 newly listed codes are NOT covered (KTBc1, LKTBc1, 10TBc1, KE1, KAA1, QC1-QC12); with the NEW lists none. On all
  65 xlsx files under `docs/data_requests` (LSEG pulls and probes, Bloomberg v4 / v5 / re-pull R1-R7 / visit R8-R12,
  monitor, contract identity, L14, L16, universe, equities) the new lists leave NOTHING NOT covered (exit 0).

Outcome: no STOP condition met; no referee addendum needed.

## 6. The rebuild job, gate by gate

Run order: pins -> old-store preconditions -> `work2\config` -> Bloomberg build + gates -> LSEG build + gates ->
SUMMARY. Every line is `KEY | store | ...`; changed rows are printed `file|sheet|ticker|field|status` (Bloomberg) and
`file|fn|code|field|per|status` (LSEG); a status word outside the readers' vocabulary prints as `other`; a key text
outside `[A-Za-z0-9 .:=<>/^#_()?&+-]{1,60}` prints as `[withheld]`. Exception messages are never printed (type and code
location only).

| gate | PASS when |
|---|---|
| G1 | new manifest `code_sha256` = old `code_sha256` = registered reader sha256 |
| G2 | the same workbook keys, and per key the same `sha256` and `size` as the old manifest; `mtime` / name changes printed as information (MTIME / NAME lines) |
| G3 | `seal_date` equal |
| G4 | the same config keys; every config hash except the list equal; the list hash = the registered NEW sha256 (old and new printed) |
| G5 | the same table keys and every `content_sha256` equal |
| G6 | header equal, row counts equal (and = the manifests' `catalog.rows`), key columns equal row by row (Bloomberg file, sheet, col, ticker, field; LSEG file, sheet, block, fn, code, field, per) |
| G7 | every column except `untouched` / `untouched_reason` byte-equal; rows 0 -> 1 = exactly the catalog rows of the added tickers / codes, their number = the registered 18 / 3, each with the registered reason; no row 1 -> 0; no reason change on a row whose flag did not change |
| G8 | every count equal except `untouched_series` (old = registered 152 / 269, new = 169 / 271) and, Bloomberg, `untouched_tickers` / `untouched_listed` (new = 283 / 283) |
| G9 | warnings equal |
| G10 | `lock_id_of`(new manifest with the list hash and `catalog.sha256` set back to the old values) = the registered old lock id = `lock_id_of`(old manifest), and the new LOCK file = `lock_id_of`(new manifest) |
| G11 | LSEG: new `lock.json` `series` and `tables` = the old store's `lock.json` AND = the pinned canonical hashes of LOCK_LSEG_v5.json (4,608 series); both stores: old `sealed_access.log` unchanged, none in work2 |
| RO | (stricter than the entry) every file of the old store has the same size and modification time after the run, its metadata files the same sha256, and the open() guard refused nothing |

A store's lock is registrable only when G1-G11 and RO all PASS (`VERDICT | <store> | ALL GATES PASS | lock v3 <id> |
lock v2 <id>`, S1: ids side by side); then a `LOCKMETA` line carries the metadata for LOCK_v3.json / LOCK_LSEG_v6.json
(lock id, previous id, seal date, code, build time, workbooks, config, tables, catalog (Bloomberg), counts, warnings;
LSEG: `series` omitted, replaced by its count and canonical sha256, since G11 proves it identical to v5).

Tests (`tests/seal_rebuild_smoke.py`, mock workbooks, real readers, real lists; 49 checks): C0 clean run (18 + 3 rows,
everything PASS, old store byte-identical incl. tables and times, lib unchanged and no `__pycache__`, no Panel, no table
read, no mock value in the report, the test's own catalog comparison agrees); C1 refusals (reader hash, lib list not
the old list, work2 present, old LOCK not registered: that store NOT BUILT and the other PASS, both refused: nothing
written); one planted FAIL per gate: G1 code hash, G2 workbook cell (and an mtime-only change PASSES with an MTIME
line), G2 LSEG workbook, G3 seal date, G4 a comment line in `lseg_roots.csv` (G4 + G10), G5 a table hash (G5 + G10),
G6 a missing row (G7 not run), G7 a non-flag column (named, content never printed) / an extra row flagged / a flag
removed / an expected code already flagged (both stores), G8 a count / a wrong registered figure, G9 a warning, G10 the
new LOCK, G11 lock.json series / wrong pinned hash / an access-log line written during the run, the guard (old table
read, new table read, write under `local\work`), RO (an old table's time changed); R1 the job as queued in runner
form on mock stores = both REFUSED (registered ids), nothing written, exit 0, empty stderr; R2 runner form with the mock
ids = both PASS.

## 7. Unclear or impossible as written (built to the most literal reading; not resolved silently)

- U1. Workbook count. The entry and ruling say LSEG has 35 workbooks; LOCK_LSEG_v5.json and `lseg_build_v5.txt` (34
  FILE lines, keys L1a ... L16f) show 34. G2 compares with the OLD MANIFEST (whose identity the lock-id precondition
  proves), and prints the entry's figure beside the actual one plus a NOTE line; it does not FAIL on 34 vs 35. The other
  parenthetical sizes (12 workbooks, 5 / 4 tables, 4,210 / 5,104 rows, 4,608 series) are printed as "entry figure";
  they match the locks. The gating targets are the registered G7 / G8 / G10 / G11 figures and hashes.
- U2. `sealed_access.log unchanged` stands in the G11 sentence after "(LSEG)", while the ruling says "For both". Built:
  G11 Bloomberg = the log check only; G11 LSEG = lock.json series and tables + the log check.
- U3. Stricter than the entry (fail closed), stated so the checker can object: (a) the RO line gates the verdict; (b)
  per-store preconditions refuse a store whose old LOCK is not the registered id or whose manifest does not give that id
  (G10 would fail anyway; refusing first avoids building); (c) the job refuses if `local\work2` exists (one run; to rerun,
  rename work2 and queue under a new job name); (d) G7 also requires the registered reason on each changed row, no
  reason change on unchanged flags, and the changed set = all catalog rows of the added tickers / codes; (e) G8 also
  checks the OLD `untouched_series` against 152 / 269; (f) G11 also pins the canonical hash of LOCK_LSEG_v5.json, not
  only the PC's old lock.json; (g) if both stores are refused nothing at all is written.
- U4. Printing of failure diagnostics: besides CHANGED rows the job prints the keys of NOT CHANGED, REMOVED and COLUMN
  rows (keys and column names, never contents) and, for G2 / G4 / G5, the differing keys with hashes and sizes. Read as
  "keys ... of changed rows" and "differing items named (keys, names, hashes)" (item 10).
- U5. The new lists reach `work2\config` from inside the job: old `lib` bytes + the registered lines embedded in the
  job, checked against the registered new sha256 before anything is written (so nothing has to be copied to the PC by
  hand, and `lib` stays old). `lib\live_sources.csv` (Bloomberg) is passed explicitly from `lib` and not copied (the
  entry names only the four other LSEG lists).
- U6. LSEG folders: the job restates `lsegdata.default_dirs()` (env `LSEG_DIRS`, else `<Documents>\WRDS
  results\lseg\pull_2026-11-12` and `G:\My Drive\Screener project\LSEG\09_contract_identity`, as `lseg_build_v5` printed)
  so that the reader is imported only after its hash check; the folders are printed (DIR lines; the paths are already
  public in `lseg_build_v5.txt`). The Bloomberg folder is the runner's `BBG_DIR`, as for lock v2.
- U7. Likely FAIL modes on the PC, intended by the literal gates: any file saved since 2026-11-14 / 11-27 into
  `pulled results` or the two LSEG folders that the readers pick up or warn about (a new L-key file, a newer copy of a
  workbook, any other file name -> G2 and / or G9 FAIL; a re-saved workbook with the same bytes only changes mtime ->
  information). The report names the differing keys; a new entry decides (ruling section 9).
- U8. The entry's item 11 says the running count is 13; its REGISTERED line says 14 (D6). Not touched by this build.
- U9. The guard covers `builtins.open` / `io.open` (pandas, openpyxl / zipfile, json); `os.open`, `os.replace`,
  descriptors are not covered. RO catches changes made that way (tested).
- U10. `tools/bbgq/build_engine.py` deploys `tools/bbgq/untouched_markets.csv` into `engine_pkg/lib` (= `local\lib`). A
  redeploy after this commit would put the NEW Bloomberg list into `local\lib`, against M1 ("the `local\lib` list copies
  stay at the old hashes"), and would make `b3_datacheck_v2` report "does not match". The same holds for any manual copy
  of `tools/lseg/*.csv` to `local\lib` (the gm_b1 / b2 / post-B2 jobs pin the old LSEG list there). Not changed here
  (outside the deliverables); before the next engine deploy the lead decides (ship the frozen copy as
  `untouched_markets.csv`, or leave the list out of the package). The rebuild job refuses to start if `lib` holds a new list.
- U11. Coverage recognition (which codes count as "the 45 markets or their related instruments") is a rule set in the
  script, wider than the lists on purpose (any unlisted Bloomberg ticker of the 45, EM local swap / OIS codes, Workspace
  LME RICs). Codes of other forms (e.g. Datastream exchange-rate mnemonics) are not recognised and not printed; the
  COUNT line still gives the total. A request file in such forms needs a look by hand or a v2 of the rules.
- U12. QC12 is an empty catalog row: it is one of the 18 changed rows but not stored, so `untouched_series` rises by 17.

## 8. PC run (steps for the lead, after the independent code check approves)

1. Nothing to deploy: `local\lib` must keep `bbgdata.py` (0b26bb21...), `lsegdata.py` (0d1b500d...), the OLD
   `untouched_markets.csv` / `lseg_untouched.csv`, `live_sources.csv` and the four other LSEG lists (all there since
   the v2 / v5 builds; the job checks the readers and both lists and refuses otherwise). Do NOT copy the new repo lists
   to `local\lib`.
2. Make sure `Documents\WRDS results\local\work2` does not exist.
3. Copy `tools/bbgq/jobs/seal_rebuild_v1.py` under a new unique outputs name, write it to
   `Documents\WRDS results\local\jobs\seal_rebuild_v1.py`, read it back and compare sha256 with section 3 (the job also
   prints its own sha256 in its JOB line).
4. The runner runs it once (cwd `local`, `BBG_DIR` = 'pulled results', `BBG_WORK` = `local\work`; LSEG folders by
   default). Expect two full reader builds (about the time of `bbg_visit_merge_v1`'s build plus `lseg_build_v5`).
   Report: `local\results\seal_rebuild_v1.txt` (metadata only: hashes, keys, counts, status words; it may be committed
   like the earlier build reports after reading).
5. Read per store G1-G11 and RO; for a store with `ALL GATES PASS`, write its LOCK file from the `LOCKMETA` line
   (`docs/research/bbg/LOCK_v3.json`, `docs/research/lseg/LOCK_LSEG_v6.json`, same form as v2 / v5; LSEG `series` =
   v5's, proven identical by G11), update CLAUDE.md's lock lines, paste RESULT (d)-(e). A FAIL: ruling section 9.

## 9. Facts for the RESULT paragraphs (the lead pastes them; not written into gm/CHANGES.md by the builder)

(a) Part B question and answer: asked in a paragraph of its own, "shall I add the London cocoa futures to the Bloomberg
set-aside list in the same rebuild?" (after the explanation quoted at the top); her answer on 2026-12-22 (her local
date), word for word: "ok". Part B built.

(b) Build: commit: the commit that adds this note (first line 'Seal entry build: ...'); `tools/bbgq/untouched_markets.csv` 95bce64e...92395454 -> c2b9d0a0...1886cdb, 360
rows / 269 tickers -> 374 / 283; `tools/lseg/lseg_untouched.csv` 17ec5fb3...ef705185 -> 57c828a6...ed1e039b, 4 -> 8
patterns; frozen copies `tests/data/untouched_markets_lockv2.csv`, `tests/data/lseg_untouched_lockv5.csv`; tests
repointed `b1_curve_smoke`, `b2_batch_smoke`, `postb2_smoke`, v2 cases of `b3_datacheck_smoke`; new `seal_lists_smoke`,
`seal_coverage_smoke`, `seal_rebuild_smoke`, N0-N5 in `b3_datacheck_smoke`; job `seal_rebuild_v1.py` sha256
5bd1ee2dd2d21a275e5316903b2f4b4df0d934d5aecbebecec54255e789e8725; coverage script sha256 42b02da15893ef918977ec6d53a841cf03e63014da19ede9a9844eb4658ca58f; run_tests: last line "1 FAILED: T6 local holidays: ..." = only the known pre-existing gm_sources_smoke T6 failure (no data cache); every other check passed, incl. the three seal smokes and b3_datacheck_smoke.

## 10. In plain words

The lists of hidden series now also hide the Korean bond futures, London cocoa futures, rouble codes and the
emerging-market bond-yield codes. Old results keep their exact fingerprints: the old stores and the copies of the old
lists on the PC are not touched, and the tests that replay finished jobs use frozen copies of the old lists. The PC job
that builds the two new data stores is written and tested on invented data but has NOT been run; it builds them next
to the old ones and proves, line by line, that the only change is the hidden mark on the expected 18 Bloomberg and 3
LSEG rows. A small script now checks any future data request file and refuses one that would bring in an unhidden
series of the 45 set-aside markets.
