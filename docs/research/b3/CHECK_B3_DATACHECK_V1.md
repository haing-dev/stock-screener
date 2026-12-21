# Independent check: B3 stage-1 data-check job (b3_datacheck 1.0.0)

Checker: Opus, independent of the builder. Date 2026-12-21. Checked before the job was queued on the PC.
Objects: `docs/research/b3/STAGE1_DATA_CHECK.md` (133c434 + amendments in fb47c82), `tools/bbgq/jobs/b3_datacheck_v1.py`
(sha256 `c874ceb04f6be212c3568af7fd4bbb1d66e09f86f644fc6c432fe3aad04994f2`, confirmed), `tests/b3_datacheck_smoke.py` and its
hook in `tests/run_tests.py` (lines 1223-1228; the file compiles, the hook is listed). Context read: `bbgdata.py` (catalog
writer, copy check, `_log`), `lsegdata.py` (catalog writer, `clean_entry`, `lock.json`), both untouched lists, both
registered locks (ids equal the job's `REG_*_LOCK`), the B3 section of the robustness draft, `gm/panel.py`,
`gm/signals.py`, `gm/book.py`, `gm/bloomberg.py`, the PC runner block of `tools/wrdsq/runner/wrds_watch.ps1`.

All my tests used invented data only: the smoke test's own mock fixture (`--keep`), with planted edits. No licensed data
was read or needed. The builder's smoke test passes here (Python 3.13, every check `ok`, "B3 DATACHECK SMOKE OK").

## Verdict: APPROVED WITH CORRECTIONS

No path in catalog mode prints, saves or leaks a value of a held-back series. The job reads only the six metadata files
and the registered list, never a table, workbook or `Panel`, writes nothing, and leaves `sealed_access.log` untouched.
The four MUST items are about correctness of the rule words, failing closed, and scope (the presence switch). After
them the job's sha256 changes: re-run the smoke test with the new cases and have the diff rechecked (short recheck) before
it is queued.

## 1. Can a value leak? (task item 1)

What the catalogs hold, read in the writers:
- Bloomberg `catalog.csv` (`bbgdata.CATALOG_COLUMNS`): counts (`count`, `n_design`, `n_sealed`, `first_pull_*`), dates
  (`first`, `last`, `last_design`), status words, ids, flags, `copy_group` (block count). Value-derived content: (a)
  `top_error` = the most common NON-numeric cell text of the block, `str(cell)[:40]` (`bbgdata.py:362, 392`); if a value
  was stored as text (e.g. "1,234.50") or a number sits in the date column, it lands here; (b) `status = copy` and
  `copy_group` come from a hash of the value array (identity only, not a value). `label` is the request's row-2 text.
- LSEG `catalog.csv`: `error`, `header`, `label` are cell texts from the workbook; counts and dates as above.
- Manifests: hashes (tables' content hashes are hashes OF values: one-way, and the lock ids are already public), counts,
  warnings (text from the build; may quote cell errors). `lock.json` (LSEG, not read by the job) holds per-series first /
  last_design / n_design / n_sealed and is already in the public repo (`LOCK_LSEG_v5.json`).

The job reads from catalog rows only: status, series_id, duplicate_of, per, file, first, last, n_design, n_sealed, count,
copy_group, label (compared, never printed), untouched, source, ticker, field, sheet, fn, code. It never reads
`top_error`, `error`, `header`, `warnings`. Printed from data: dates via `ym()` (only `YYYY-MM` passes), counts via
`as_int` (non-integers become 0), the BBG `source` string, the LSEG `file` string, and in EXTRA lines catalog tickers,
fields, sheets and LSEG codes. Every other printed string is a constant of the job or the registered list.

Planted values (my test `plant_test.py`, one edit per run, result as printed):

| field planted | value | result |
|---|---|---|
| BBG `top_error`, LSEG `error` / `header`, BBG `label`, `copy_group` | `1234.5`, `77777` | never printed |
| BBG `first` | `1234.5` | not printed (`ym` refuses) |
| BBG `n_design` | `1234.5` | becomes 0; not printed |
| BBG `source` / LSEG `file` | `1234.5`, `43.21` | SELF-CHECK FAIL, no table |
| BBG `source` / LSEG `file` | `1234`, `1,234`, `.5`, `-0,75`, `4321` | PRINTED (note `source 1234`, where `4321/DS`) |
| BBG `n_design` / LSEG `n_sealed` | `98765` / `55555` | PRINTED as months, with a negative `missing` (`-98513`, `<=-98513`) |
| EXTRA BBG row `1234 Comdty`, field `5678` | | PRINTED |
| Report cell | `.5` `5.` `1,5` `-.75` `1 234` `Infinity` `1·5` `1٫5` | printed (self-check misses them); `1e5` `1.0` `NaN` refused |
| META value str | `1234.5` | printed (META_OK allows `.`) |

So an integer price in a count field is NOT distinguishable from a count by the self-check; it is distinguishable only by
consistency (months cannot exceed the span from first to last). Residual risk: low, because none of these fields is
written from cell values by either reader (`source` = "first"/R key, LSEG `file` = L key, counts = `len(index)`), so a
leak needs a reader bug plus a value that also passes the regex. S1 and S2 close most of it.

Tracebacks: an unexpected exception (malformed manifest, non-UTF-8 catalog) escapes `run()` and Python writes the
traceback to `results\b3_datacheck_v1.err.txt` (the runner redirects stderr). Messages seen: `KeyError: 'seal_date'`,
`UnicodeDecodeError ... byte 0xe9 in position 12627`. No value appears, but a message can echo input text; M3 asks for type
only.

`from_2011` counts and the last month: my view, acceptable. They are counts and dates of presence, not values; for the LSEG
codes the same n_sealed figures are already public in `LOCK_LSEG_v5.json`; availability is a legitimate design input for
stage 2, not an outcome. A series that stops early (for example after 2022) says that data stopped, which is public
knowledge. Keep them.

## 2. The open() guard (task item 2)

My test `guard_test.py` (inside `Guard([allowed])`, files invented):

| attempt | result |
|---|---|
| builtins.open, io.open, pathlib open / read_bytes, codecs.open, zipfile, shutil.copy | blocked |
| pandas.read_pickle (sealed and design), numpy.load, numpy.fromfile, pickle.load(open) | blocked (they call builtins open) |
| open of an int file descriptor; open for append on an allowed file | blocked |
| subprocess with captured output | blocked (as a side effect: pipes are opened by fd) |
| os.open + os.read, `_io.open`, mmap on an os.open descriptor | NOT blocked |
| os.replace, os.makedirs (writes without open) | NOT blocked |

The job's own code uses none of the unguarded calls (only `os.stat`, `os.path`, `os.environ`). The readers are imported
before the guard; their module level only defines constants (checked with `ast`: no read at import). `sealed_access.log`
is never opened (`os.stat` only) and the smoke test proves `work/` byte-identical after a run. A catalog-only read needs no
entry in `sealed_access.log` (that log records sealed-table access; writing it would also break "writes nothing"); the run
record is the report plus the job file in `jobs\done`, and the sha256 entry under "Record" in the design. Note the design
says the guard "replaces `open` and `pandas.read_pickle`": the code replaces `builtins.open` and `io.open` only; pandas is
covered indirectly (S8). Python 3.15 on the PC was not testable here; `pathlib` there still routes through `io.open`, as far
as I know.

## 3. The presence pass (task item 3)

Recommendation: REMOVE the code path from the queued job (M4), do not just leave it off. Reasons: it loads the held-back
markets' design value arrays into memory with `pandas.read_pickle`, bypassing `Panel`'s `allow_untouched=False`, and
nothing logs it; the user approved dates and counts from the catalogs; its only gain (exact design gaps) is not needed for
the 120-month rule. It can be switched on by accident: the runner starts the job with the inherited process environment,
and `B3_PRESENCE=" Design "` (any case, spaces) switches it on: my `fail_test.py` gives `META | mode | presence-design`.
If exact gaps are ever wanted, make it a separate stage-2 job with its own approval.

## 4. Correctness (task item 4)

Checked and correct: month counts (BBG `n_design + n_sealed` on the month-end grid, LSEG one observation per month after
`clean_entry`), the 120-month rule over all months, the to_2010 / from_2011 split at 2010-12-31, `missing` exact and the
gap printed as an upper bound, identity rules (exact ticker + PX_LAST + registered label, `?` = guess, copy / copy_group,
untouched flag; LSEG fn/code/field, wrong-series, copy), MARKETS 11 / 15 / 19 equal to the registered list (derived from
`untouched_markets.csv`, whose sha256 is checked against the Bloomberg manifest), lock id recomputation (same function as
both readers; registered ids equal `LOCK_v2.json` and `LOCK_LSEG_v5.json`), LSEG candidate keys match the series keys in
`LOCK_LSEG_v5.json` (e.g. `M|DS:GSCCEXR|X`, `M|HP:LGOc12|CLOSE`, `M|RH:TRY3M=|BID`), and the LSEG untouched patterns
cover every LSEG candidate except the RUB codes (none pulled).

Not correct (MUST M1, M2; SHOULD S3, S4), against what the engine reads (the B3 plan says "same rules, same settings,
same code; only the market list changes"):
- Commodity Value: `gm/book.py:110` and `:210` keep Value only for `fx_`, `bd_`, `eq_` ("commodity value: failed, out";
  SPEC_Value item 4 "Value holds no commodities"). The job's `RULES["commodity"]["value"] = return_index` prints `yes` for
  every commodity with a return index (10 of 11 in the mock report).
- Commodity "far": `classify_bbg` counts file 5 `ComCurve <root>12` as `far` for all 11 roots. That is about 12 months
  only for monthly-listed gasoil and the LME metals; cocoa and KC wheat list 5 months a year (CC12 / KW12 about 2.4
  years out), hogs, feeder cattle, soymeal and soyoil 8 a year (about 18 months). The engine's `commodity_carry` reads the
  file 1 `Curves` front and farthest point and treats any n >= 6 as one year. Many first-pull file 1 curve blocks are
  copies (CLAUDE.md), so the ComCurve point can be the one that decides "carry yes".
- Currency trend / carry via forwards: the engine's FX return is spot + local 3-month rate differential
  (`gm/panel.py:511`), carry is the 3-month rate differential (`gm/signals.py:418-419`); it never reads forwards. A
  forward route is new code. The job prints `yes` for trend and carry when a forward passes.
- "no" assumes bond 10-year yields and commodity return indexes have no free source. The engine already reads free
  month-end yields from stooq for its own bonds (`STQ_Y`) and free front futures (Yahoo `=F`) for its core commodities;
  for several of the 45 markets such files may exist (not checked). So "no" means "no licensed source served".

Observation (no item): LSEG "far" for lean hogs and feeder cattle is c6 (about 8-10 months); the registered Bloomberg
"~12m" points LH7 / FC6 are similar. A stage-3 matter.

## 5. The report and the public repo (task item 5)

The ROW / MARKET / REPLACE / SUPPORT / EXTRA / TOTAL lines carry market names, Bloomberg tickers, LSEG codes, file / sheet
names, status words, months and counts; labels are not printed. Nothing beyond tickers, codes and words names licensed
content. Publishing it is consistent with precedent (`tools/bbgq/results/bbg_visit_check_v1.txt` publishes per-ticker
status, first..last and n; `LOCK_LSEG_v5.json` publishes n_design / n_sealed of these same LSEG series). But the design
(section 11) says the lead commits the full report to `docs/research/b3/`, while the brief says the full text stays on the
PC / private and only a summary enters the public repo. Settle it in the design before the run (S6).

## 6. Runner fit (task item 6)

Catalog mode is stdlib-only except that `main()` imports `bbgdata` and `lsegdata` (numpy, pandas) just to print their
VERSION. With pandas blocked (simulated: a `pandas.py` raising ImportError in `lib`), the job still completes and prints
`not importable` (S7). Paths: cwd `local`, `BBG_WORK=local\work`, `lib\untouched_markets.csv` (bbgdata keeps it there).
Failure modes (`fail_test.py`, runner form):

| case | what happens |
|---|---|
| `work\lseg\manifest.json` missing, or `work\lseg` missing | `META load lseg FAILED`, then the FULL table (487 ROW lines), every LSEG row `absent / not in catalog`, rule words computed without LSEG, `VERDICT NOT AS REGISTERED`, `SELF-CHECK PASS` |
| `work\bbg` missing | same, all 372 BBG rows `absent`, words from LSEG only |
| `lib\untouched_markets.csv` missing | `untouched_csv NOT FOUND`, no table, no VERDICT line, ends `SELF-CHECK PASS | 0 cells` |
| manifest without `seal_date`; catalog not UTF-8 | exit 1, no report line at all, traceback in `.err.txt` |

It never falls back to reading tables (good), but it does not fail closed with one clear line (M3).

## MUST items

M1. Commodity Value word. Make commodity `value` = `n/a` (rule holds no commodities: `gm/book.py:110, 210`; SPEC_Value item
4), excluded from the yes/open/no totals, and fix the design table (section 5). Demo: smoke fixture report,
`MARKET | cocoa | commodity | yes | yes | yes | yes`; `TOTAL | markets | commodity | value | yes 10`.

M2. Far-point tenor. Count as `far` only points about 12 months out: file 1 `Curves` ~12m (CC6 LH7 FC6 KW6 SM8 BO8, LA13
LX13 LN13 LL13 QS13), file 5 `ComCurve` the same generic numbers for the six non-monthly roots and `<root>12` for gasoil
and the LME metals, LSEG c6 / c8 / c12 as now. Report `ComCurve CC12 KW12 LH12 FC12 SM12 BO12` as info (`far_long`). Fix
the design table. Demo: `classify_test.py` lists `('ComCurve','CC12 Comdty','Cocoa 12')` etc. as `far`.

M3. Fail closed. If either side's manifest / LOCK / catalog cannot be read or parsed, or the registered list is missing:
print `DATA CHECK NOT COMPLETE | <side or file> | <exception type>` and no ROW / MARKET / REPLACE / TOTAL lines, no
SELF-CHECK PASS. Move the catalog decode and `lock_id_of` inside the guarded try. Wrap `main()` so any other exception
prints `JOB ERROR | <type>` (no message, no traceback text) and exits non-zero. Demo: `fail_test.py` cases above.

M4. Remove the presence pass (`presence()`, `_months_gap`, the `B3_PRESENCE` switch, the design pickles on the allow list,
the pandas import) from the queued file; keep section 8 of the design as "not built, would need its own approval". Demo:
inherited `B3_PRESENCE=" Design "` gives `META | mode | presence-design` and the job loads the design pickles.

## SHOULD items

S1. Close the free-text routes: allow BBG `source` only as `first|R\d+`, LSEG `file` only as `L\d+[a-z]?`, and tickers /
codes / fields / sheets in EXTRA only from a fixed character set; widen the scan to catch `.5`, `5.`, `1,5`, `-.75`,
`inf(inity)` (keep `YYYY-MM` dates passing) and apply it to META values that are not hashes or version strings. Demo:
plant table rows 5, 7, 8, 9.

S2. Count bounds: mark a row `counts inconsistent` (enough = no) and print no counts when months > span(first, last),
n_design > months from first to 2010-12, n_sealed > months from 2011-01 to last, or missing < 0. Demo: planted
`n_design = 98765` printed as months with `missing -98513`.

S3. Currency forwards: print the forward route as `yes*` / note "forward route, the engine reads local 3-month rates: new
code, a stage-3 decision", or count it as `open`. Same for the plain summary.

S4. Word "no" = "no licensed source". In the plain summary do not say a market "cannot be run"; list the free sources
not checked (month-end EM 10-year yields on stooq; Yahoo front futures for cocoa, hogs, feeder cattle, KC wheat,
soymeal, soyoil; OECD CPI and 3-month rates). Give guessed-only rows their own word (`guess`) in the MARKET line, so the
12 bonds whose only 10-year candidate is a `?` ticker are not read as "no data".

S5. Seal hygiene found while checking (outside the job): Korea government bond futures are in both locks WITHOUT the
held-back flag: LSEG `HP:KTBc1` (from 1999-09) and `HP:10TBc1` (from 2008-02) (`docs/research/batches/
META_lseg_v5_2026-11-27.csv` lines 3319, 3617), Bloomberg `KE1` / `KAA1 Comdty` (sheet RatesFutExtra; ok in the visit
pull, `tools/bbgq/results/bbg_visit_check_v1.txt` lines 53, 138). `tools/bbgq/results/lseg_check_v3.txt` line 157
already printed a stale-run count on 10TBc1's design values (derived from values; design years only). Korea bonds are one
of the 45 markets. Add these as "related, not flagged" rows to the report (names, status, flag, counts) and add patterns
(`^(KTB|10TB|LKTB)C\d+$`, RUB codes, `^[A-Z]{2}\d+YT=RR$` for the 19 EM countries) to `lseg_untouched.csv`, and KE1 / KAA1
to the Bloomberg list, as registered config changes before stage 3 (each changes a lock's config hash).

S6. Decide where the full report lives (design s11 vs the brief) and write it into the design before the run. My view:
licence-safe to publish (metadata only, same kind as existing public results), but "full text private, plain summary +
sha256 public" is the lower-risk default.

S7. Print the reader versions by reading `VERSION = "..."` from `lib\bbgdata.py` / `lib\lsegdata.py` as text before the
guard (stdlib only) instead of importing pandas.

S8. Design wording: the guard replaces `builtins.open` and `io.open` (pandas, numpy, pathlib, zipfile are covered because
they call them); `os.open`, `_io.open`, mmap on a descriptor and `os.replace` / `os.makedirs` are not covered; the job
uses none of them.

S9. EXTRA LSEG line mixes codes of the 45 markets that are not candidates (CCc3-c5, LGOc3-c11, CNH1Y= ...) with held-back
codes of other markets (OJ, PA ...): split the two lists, or rename the line.

## The builder's five open questions

1. Presence pass: remove from v1 (M4).
2. Guessed tickers never count: keep (a run that cannot be undone must not rest on an unconfirmed instrument), but give
   them their own word (S4). The cheapest confirmation is metadata only: a Bloomberg name field (`NAME`, `SECURITY_DES`)
   for the 54 `?` rows on the next campus visit, or an LSEG name probe when access returns; that can be a stage-1
   addendum, still dates and counts only.
3. `lseg_untouched.csv` lacks EM-yield and RUB patterns: add them before ANY LSEG pull of such codes (a probe too, not
   only the replacement file), together with the Korea bond futures already pulled (S5). Registered change, new LSEG lock.
4. Free data not checked: acceptable for stage 1, but required before stage 2 sets pass marks, because the `open` cells
   decide whether value, economic trend and currency trend can run at all. Do it as its own metadata-only job; the free
   FX spot files of the 15 currencies are set-aside markets and get the same dates-and-counts-only treatment.
5. LME 3-month points as info only: agree (counting them would choose the LME carry definition here). Add one note on
   the 4 metals' carry line: "cash vs 3-month possible if registered in stage 3", so a `no` there is not read as final.

## Reproduction (invented data)

`python3 tests/b3_datacheck_smoke.py --keep` builds the mock fixture (TMPDIR picks the folder); my four scripts ran
against a copy of its `local/` folder:
- `guard_test.py`: `with J.Guard([allowed]):` try each call of section 2 on an invented `work/bbg/sealed/monthly.pkl`.
- `plant_test.py`: edit one field of one catalog row (csv DictReader / DictWriter), `J.run(work, untouched)`, search the
  printed lines for the planted text; `J.Report().add("ROW", v); final()` for the cell variants.
- `fail_test.py`: the runner form (`cwd=local`, `BBG_WORK`, subprocess) with a side removed, a manifest key deleted, a
  non-UTF-8 byte appended to the LSEG catalog, the list removed from `lib`, `B3_PRESENCE=" Design "`, and a `lib/pandas.py`
  that raises ImportError.
- `classify_test.py`: `J.classify_bbg` over `tools/bbgq/untouched_markets.csv`, rows whose kind is `far`.

## Plain summary

The job does what it promises on the main point: it only looks at the lists of what data exists (names, dates, how many
months), never at any price or yield of the 45 held-back markets, and it changes nothing on the PC. I tried to trick it
into printing a number in many ways; the only ways that worked need a bug in the readers that we did not find. Four
things must be fixed before it runs: it says commodities can be used by the "value" rule, but our book never uses that
rule for commodities; it counts some futures contracts as "one year out" when they are two years out; when a file is
missing it still prints a full-looking table instead of one clear "not complete" line; and it still contains an optional
switch that would load the held-back data into memory, which should be taken out. Separately, I found that Korea's bond
futures were pulled from both data sources without being marked as held back; that should be fixed in the lists before
the one-time run.

## RECHECK of v2 (2026-12-21, same checker)

Object: `tools/bbgq/jobs/b3_datacheck_v2.py`, commit ea6c051, sha256
`a8474fdb63834967eddec350931bc2411459cefb81346a01ae00d3d09b607228` (confirmed). I read the v1 -> v2 diff and the whole of
v2's `_check`, `produce` and `main`. I re-ran the builder's smoke test (all checks ok, "B3 DATACHECK SMOKE OK"; the
`run_tests.py` hook now names v2 and compiles), and my four scripts pointed at v2 and at the new fixture (invented data
only).

### Verdict: APPROVED to queue

No MUST is left. Three small remaining points are listed at the end; none blocks the run.

### Items

| item | closed? | evidence |
|---|---|---|
| M1 commodity Value | yes | `RULES["commodity"]["value"] = None` -> word `n/a`; every commodity MARKET line reads `n/a` in the value column; totals carry an `n/a` count |
| M2 far point | yes | see below |
| M3 fail closed | yes | each case gives exactly one line, `DATA CHECK NOT COMPLETE | <input> | <error type>`, with no table and nothing taken from file contents. Cases tried: lseg or bbg manifest missing; `work\lseg` or `work\bbg` missing; manifest without `seal_date`; manifest that is a JSON list; catalog hash not a string; LOCK missing; catalog not UTF-8; list missing; list with wrong columns. Any other error gives `JOB ERROR | <type>` and exit 1. The input names in these lines are constants; the error part is a type name |
| M4 presence pass | yes | no `presence()`, no pandas / numpy / pickle import, no `B3_PRESENCE` read (the only environment variable read is `BBG_WORK`). The allow list is the six metadata files, `lib\untouched_markets.csv` and `lib\lseg_untouched.csv`, so no table can be opened: a `BBG_WORK` pointing elsewhere can only reach files named manifest.json / LOCK / catalog.csv, and anything under `sealed` is refused. With `B3_PRESENCE=design` or `" Design "` set, the output is the same as without it |
| S1 free text | yes | `source`, the LSEG `file`, and EXTRA files / sheets / tickers / fields / codes only by shape, else `[withheld]`. The planted values `1234`, `1,234`, `.5`, `-0,75`, `R1234`, `4321`, `43.21`, EXTRA `1234 Comdty` / `5678` are no longer printed; `R12` is printed as designed. The widened scan refuses `.5 5. 1,5 1 234 -.75 Infinity 1·5 1٫5` |
| S2 count bounds | yes | months above the first-to-last span, design or later counts above their spans, a non-digit count, an unknown status or an unknown `per`: no counts or dates are printed (`counts inconsistent: not printed`). Planted 98765 / 55555 / 1234.5 are not printed |
| S3 forwards | yes | word `new code` (explained in a NOTE line) |
| S4 words | yes | `no licensed`, `guess`, `open`; NOTE lists the free sources not checked |
| S7 versions | yes | read as text with a fixed regex; with pandas made unimportable the job still prints both versions |
| S8 guard wording | yes | in the docstring and design section 8; my guard test gives the same results as for v1 (os.open / _io.open / mmap / os.replace still not covered; the job uses none of them) |
| S9 EXTRA split | yes | "codes of the 45 markets that are not candidates" / "held-back codes of other markets" |
| S5 Korea | reported | `seal_warning` lines by code (status word, flag yes/no); the pattern check against `lib\lseg_untouched.csv` prints only the six fixed probe codes and covered / NOT covered; the file's text is never printed (a bad pattern gives "not done") |
| S6 | decided | full report stays private; the public repo gets a summary plus the sha256 (design s11) |

M2, checked against the request builders myself:
- File 1 `Curves` ~12m = `build_bloomberg.py` ALT column 6: CC6 LH7 FC6 KW6 SM8 BO8 LA13 LX13 LN13 LL13. QS13 is the
  registered Curves row in `untouched_markets.csv`. These equal `FAR_CURVES`.
- File 5 `ComCurve` = `build_bloomberg_v5.py` COM_CURVE, generics 2 to 12 for every root. v2 counts the same generic as
  Curves for CC, LH, FC, KW, SM and BO; it counts 12 for QS and the four LME roots, and reports CC12 KW12 LH12 FC12 SM12
  BO12 as `far_long` (info).
- LSEG pulled CCc1-6, LHc1-6, FCc1-6, KWc1-9, SMc1-9, BOc1-9 and LGOc1-12 (`LOCK_LSEG_v5.json`). So c6 / c6 / c6 / c6 /
  c8 / c8 / c12 are the registered-equivalent points, and lean hogs c6 is the nearest pulled point to generic 7, with
  the note.
- `classify_v2.py` lists exactly these 22 `far` rows.

### New things in v2 that could print a value

- FARPOINT and NOTE lines: constants only.
- seal_warning (META) lines carry:
  - candidate codes, which are constants;
  - Korea codes, also constants;
  - a status word from a fixed set or `other`;
  - yes / no;
  - RUB / EM-yield codes, printed only when they fully match a fixed shape;
  - probe codes, which are constants.
- `[withheld]`: a constant that replaces the original text, which is never printed.
- `counts inconsistent`: prints neither the counts nor the dates.
- The final scan skips META lines, but that is not a hole. Every META line is built by `Report.meta()`, with no direct
  append anywhere in the file. `meta()` checks the key against a fixed list, the characters, and each token with the
  widened scan; only 64-hex hashes, and version strings on the four version keys, are exempt. What a META line can carry
  is constants, the recomputed lock ids and list hash (one-way hashes; the registered ones are already public), the
  start time, row and open counts, and the reader / Python versions.
- Residual risk, unchanged: an integer that falls inside the bounds of a count field (e.g. 87) is printed as a count.
  That needs a reader to write a value into a count column, which neither reader does.

### Korea note: the builder's corrections are right

- `lseg_check_v3.py` lines 148-160 compute the GAP line from the observation keys (months between consecutive keys), not
  from values. My v1 note called line 157 a stale-run count from values. That was wrong: it is a gap count of missing
  months.
- `tools/bbgq/results/bbg_visit_merge_v1.txt` line 525 reads `KE1 Comdty|PX_LAST [JUMP(1)]; KAA1 Comdty|PX_LAST
  [SHORT,STALE(2),NONPOS(12)]`, made by the `bbg_check_v2` code. `bbg_check_v2.py` lines 105-134 define them:
  - STALE = runs of unchanged values;
  - NONPOS = number of non-positive values;
  - JUMP = number of robust-z moves above the limit.

  These are value-derived COUNTS over design years only (KE1 1999-2010, KAA1 2008-2010). No value was printed. One
  addition: the same value checks ran on these series and printed nothing else. So "no other flag" is also weakly
  value-derived, in the same design years. That includes the LSEG stale check, which skipped only flagged instruments.
- Market: the futures are not one of the 45 markets. They are a different instrument of one of them, the Korea
  government bond market (class bond, market `Korea`; registered rows GVSK3YR Index and GVSK10YR Index, file 3
  YieldsExtra, and GVSK10YR Index, file 7 DailyRates: `untouched_markets.csv` lines 71, 72, 358).
- How serious, in plain words: small. Nobody has seen a price, return or result of Korean bonds or their futures. What
  was printed is when the data start and stop, how many months exist, and that one futures series had one unusually
  large move, two flat stretches and twelve zero-or-negative prices before 2011. None of that says whether a strategy
  would have made money in Korean bonds. Adding the codes to both held-back lists (the note's section 3 lines) before the
  one-time run closes the gap. It is a registered change: both lock ids change, so the job's registered ids would need a
  new job version.

### Remaining small points (not blocking)

- R1. `requirement()` ranks `guess` worse than `open` even when free data could fill the same requirement. Examples:
  RUB trend / carry (forward guessed, local 3-month rate free) and CNY value (China CPI code guessed, OECD CPI free) read
  `guess`; `open` (or "guess / open") would be more accurate. The plain summary should say this.
- R2. A NOT COMPLETE line exits 0; only JOB ERROR exits 1. That is fine for the runner, which saves stdout either way.
- R3. Residual from section 1: an in-bounds integer in a count field is printed as a count (see above).

### Plain summary of the recheck

The new version fixes everything asked for. It no longer says commodities can use the value rule. It counts only
contracts about one year out. When a file is missing it prints one clear "not complete" line and nothing else. The
switch that could load held-back data is gone completely. I tried my earlier tricks again and none of them prints a
number now. It can be put on the PC and run. On Korea: the builder was right that one line I flagged only counted
missing months. The real exposure is a few counts of odd price moves in Korean bond futures before 2011. That is too
little to say anything about how Korean bonds would have done, but those futures should be added to the held-back lists
before the one-time run.
