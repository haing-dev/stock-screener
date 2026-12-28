# Independent check: seal follow-up (b3_datacheck_v3, check M1, check M2, the five test additions)

Checker: Opus, independent (neither builder, proposer nor referee). Date 2026-12-28 UTC. Private clone, branch
`agents/seal_fu_check`, HEAD 9091ac6 (six builder commits on 076fcc0). Object: `git diff 076fcc0..9091ac6` (10 files,
2,421 lines added) against gm/CHANGES.md first entry (items 3-10, RESULT (a)-(e)), docs/research/b3/CHECK_SEAL_CODE.md
(sections 5, 6, 9), docs/research/b3/CHECK_B3_DATACHECK_V1.md (M1-M4), the ruling
docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md (sections 2-4) and the builder's note BUILD_SEAL_FOLLOWUP.md. Nothing was
queued, nothing ran on the PC, no workflow or deploy was started, nothing in the clone was changed except this file. No
value, level, return or statistic of any market was read, computed or printed: all tests and plants used invented data.

## Verdict: APPROVED WITH CORRECTIONS

`tools/bbgq/jobs/b3_datacheck_v3.py` may be queued as it is (sha256
`7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14`, = the builder's note), with the reading rule R1
below. Check M1 (build_engine.py) is closed. Check M2 is closed for every form the first check named, but
`seal_coverage.py` 1.1.0 still lets other local-rate forms of the 19 bond markets through (MUST 1): it must not be used
on a real request file until that is fixed and rechecked.

## MUST

- **MUST 1 (blocks USE of seal_coverage.py on any real request file; does NOT block queuing v3).** These local-currency
  rate codes of the set-aside bond markets are not recognised, so a file holding only them prints
  "VERDICT | may be given out" (tried on an invented file, section C): Bloomberg FRAs `KWFR1C Curncy`, `SAFR1C Curncy`,
  `SAFR3C Curncy`; KORIBOR `KRBO3M Index`; Brazil DI swap `PREDI360 Index`; Brazil DI futures `OD1 Comdty`,
  `ODF7 Comdty`; KRW basis swap `KWBS5 Curncy`; Datastream country-prefixed local rates `KOCD91D`, `SAJIBAR3`,
  `POWIB3M`, `TKIBK3M`. The ruling's line (section 2) puts "the same government's local-currency rates, at any tenor,
  including bond futures and local swap rates" inside the set-aside, and entry item 8 requires every such code to print
  covered / NOT covered. A list of forms will never be complete, so make the script fail closed in a way that does not
  depend on guessing forms, e.g. (a) print the NAME of every unrecognised code (names only, as for recognised ones) so a
  person reads them before a file goes out, and/or (b) the country-token line the first check proposed ("better still"):
  an unrecognised code starting with an ISO2 / Datastream country code of the 19 (`KR KO CN CH IN ID TH MY TW TA PH BR
  MX CO CB CL PE ZA SA PL PO HU HN CZ TR TK RU RS`) or holding `FR`/`BS`/`DI` with a 19-market prefix -> "unsure", NOT
  covered; plus Bloomberg roots `OD` (DI futures), `PREDI`, `KRBO`. New version, smoke cases for each form above, short
  recheck. The list change itself stays a referee question (PROPOSAL_LIST_LOCAL_RATES.md).
- **R1 (procedural, at reading v3's report; no code change).** Accept the v2 comparison (RESULT (f), entry item 10) only
  when BOTH hold: the META line reads `v2_report | sha256 a5f0e46b... | = the recorded stage-1 report`, and a
  `COMPARE_VERDICT | v3 candidate table = v2 beyond lock and related lines` line is present. The job prints the v2 hash
  match as information only (line 798-799) and prints NO `COMPARE_VERDICT` line when the v2 report is missing or not
  usable (lines 788-802): either case = "not compared" = not accepted, report it to the lead.

## SHOULD (tests and small code points; none blocks queuing)

- S1. In a later v3.0.1 only (do not change the file to be queued now): always print a `COMPARE_VERDICT` (also
  "not compared" for a missing / unusable v2 report), and let "= v2" require the recorded v2 hash.
- S2. Test gaps shown by my plants (section D): a LOCK file that differs while the manifest is unchanged (V1); the LSEG
  seal-date pin (V2; the Bloomberg one is tested); `safe()` on the codes of the "belongs to the 45 markets and is not
  flagged" seal warning (V13); the OIS form `<pfx>SO<n>` in seal_coverage V5 (C3, e.g. `TYSO1 Curncy`); E5 in
  build_engine_lists_smoke is a text search that a commented-out `check_shipped_lists(...)` call passes (B4): check
  the call by `ast` or by running main's tail with mocks.
- S3. Pin order: v3 reads both manifests, both LOCK files, both catalogs and both lists before it compares any pin
  (`_check` lines 939-945, `check_pins` 914-935). Nothing is printed or computed for output before the comparison and a
  differing pin gives exactly one line, so this is not a leak; but a malformed catalog in a WRONG store gives
  "NOT COMPLETE" instead of "REFUSED". Computing the lock id from manifest + LOCK first, then the catalog, would make
  the refusal independent of the catalog.
- S4. `bbg_ok = lseg_ok = True` (line 946) is never changed; the `NOT AS REGISTERED` branch of the VERDICT is dead
  code (harmless: every differing pin raises before).

## A. b3_datacheck_v3.py

A(1) stdlib only, reads only metadata, cannot print a value: **YES.**
- Imports: builtins, csv, datetime, hashlib, io, json, os, re, sys, time (lines 28-37); no pandas / numpy / pickle /
  bbgdata / lsegdata (smoke P9b). The only environment variable read is `BBG_WORK` (line 1173; smoke P9c).
- Files opened: the guard's allow list (lines 883-889) = work2\bbg and work2\lseg `manifest.json`, `LOCK`,
  `catalog.csv`, work2\config `untouched_markets.csv` and `lseg_untouched.csv`, and (if it exists)
  local\results\b3_datacheck_v2.txt. Anything else, any write mode and any path under `sealed` raise GuardError
  (lines 270-292). Only `os.stat` / `os.path.getsize` touch other paths (sealed_access.log size and mtime, v2 report
  size): metadata only. No table, no Panel.
- Catalog columns read (BBG_COLS / LSEG_COLS, lines 381-384) are names, status words, dates and counts; there is no
  value column to read.
- Output paths: (i) normal report: every data cell must be `int` or `str` and a str must not look like a decimal
  (`Report._cell`, lines 195-202), META tokens are checked the same way (205-226), and `final()` scans every non-META
  line again (228-237); a refusal prints `SELF-CHECK FAIL | <position> | no table printed` (positions, not content).
  (ii) error paths (`produce`, lines 1155-1168): `DATA CHECK NOT COMPLETE | <constant input name> | <exception TYPE
  name>`, `DATA CHECK REFUSED | <constant pin name> | differs ...`, `DATA CHECK NOT COMPLETE | guard | GuardError`,
  `JOB ERROR | <type name>`; no message text, no file content (my plant V10, echoing the message, was caught by P5).
  (iii) v2 beside v3 (`read_v2` / `compare_v2`, lines 749-861): v2's report is read as text; a v2 cell is reprinted
  only through `v2_cell` (shape check + decimal scan, line 743-746), v2 notes never ("(text)"), and every reprinted
  line still passes `Report`'s scans. v2's own report was produced under v2's self-check (no decimal text), so it holds
  only names, dates, counts and words; reprinting shape-checked cells of it adds nothing v2 did not already print.
  Nothing is saved: the job only prints.

A(2) pins: **YES (all four checked, one line on a differing pin).** `REG_BBG_LOCK` 72e17ccd... (line 40),
`REG_LSEG_LOCK` 6dd796ae... (41), `PIN_LIST_SHA` c2b9d0a0... / 57c828a6... (44-45), all equal to the registered values
and to docs/research/bbg/LOCK_v3.json / docs/research/lseg/LOCK_LSEG_v6.json (smoke P9d). `check_pins` (914-935) tests
recomputed lock id == LOCK file == registered id for both stores, both catalog hashes, both seal dates, both reader
hashes, both config-list files and both manifest list hashes; the first failure raises PinError and `produce` prints
only `DATA CHECK REFUSED | <pin> | differs from the registered value` (exit 0). "Before anything is read": the
manifests, LOCK files, catalogs and lists are read before the comparison (necessarily for the manifest), but nothing is
printed or reported before it (see S3).

A(3) work2 only: **YES.** `work2_of` (1144-1147) = `<parent of BBG_WORK or cwd\work>\work2`; BBG_WORK itself is never
opened; `paths_of` (864-869) builds only work2 paths; `lib` appears in no path (smoke P9e). Reading v2's REPORT from
local\results is safe (A(1)(iii)). The META line "local/work and local/lib not read" is true.

A(4) related kind, Korea and cocoa: **YES.** Bloomberg list rows whose reason holds "(related instrument)" -> kind and
role `related`, market = first parenthesis (Korea / cocoa) (classify_bbg, ~lines 432-442); LSEG fixed KTBc1, 10TBc1,
LKTBc1 + any catalog row matching `(KTB|10TB|LKTB)C\d+` -> Korea, `LCCC\d+` -> cocoa (lines 133-135, 519-555);
related rows never serve a rule (1006-1008), still get their held-back flag checked (1086-1104); smoke P1a-P1g.

A(5) v2 and seal_rebuild_v1 untouched: **YES.** sha256 b3_datacheck_v2.py
a8474fdb63834967eddec350931bc2411459cefb81346a01ae00d3d09b607228; seal_rebuild_v1.py
5bd1ee2dd2d21a275e5316903b2f4b4df0d934d5aecbebecec54255e789e8725; neither is in the diff. The two registered lists are
not in the diff either (c2b9d0a0... and 57c828a6..., = RESULT (b)); the frozen copies are unchanged (95bce64e...,
17ec5fb3...).

A(6) builder's choices:
- Choice 1 (lists from work2\config, pinned to the new hash AND the manifest's config hash): consistent with entry
  item 3 ("lists in work2\config ... passed explicitly"; "every job written after item 6 passes ... pins v3 / v6 and
  reads work2"). Not a departure.
- Choice 2 (refuse with one line on a differing pin; v2 printed MISMATCH and went on): consistent with the v2 check's
  M3 (fail closed, one line) and with item 5's "refuses to start unless"; stricter than v2, not a departure.
- Choice 8 (verdict DIFFERS unless the only new rows are related rows; META lock lines not compared): consistent with
  item 10 ("v3's candidate table differs from v2's beyond lock and related lines -> not accepted, recheck"). It fails
  closed (any note wording change would also read DIFFERS). Reading rule R1 adds the missing-verdict case.
- U1 (LCC as related): SETTLED by the ruling, section 3: "Neither Korea futures nor London cocoa is a B3 candidate: B3
  trades the registered instruments (`GVSK..`, `CC`)". London cocoa on any source is a related instrument; v3's kind
  word is right.
- U2 (money-market / repo fixings inside): for the coverage script, treating them as inside is the fail-closed reading
  of ruling section 2 ("local-currency rates, at any tenor") and is consistent. Where the policy-rate boundary lies for
  a LIST change (e.g. China's repo fixing) is not settled by the registered text: for a referee (proposal open point 1).
- U3 ("beyond lock and related lines"): the builder's reading is consistent with item 10; G7 proved that only the 18 +
  3 related catalog rows changed, so the readings cannot differ in practice. No referee needed.

## B. build_engine.py (M1)

**No path ships the new lists. YES, the shipped lists are exactly the frozen copies. Nothing else changes.**
- `LIBS` no longer names `untouched_markets.csv` (it used to be copied from tools/bbgq = the NEW list); the LSEG loop
  skips both list names; `copy_libs` copies tests/data/untouched_markets_lockv2.csv (95bce64e...) and
  tests/data/lseg_untouched_lockv5.csv (17ec5fb3...) under the lib names after checking their sha256, and
  `check_shipped_lists` runs at the end of `copy_libs` and again just before DEPLOY.txt (lines 158-198, 275).
- Executed `copy_libs` of the new file and the old file's LIBS + optional + LSEG loop into two empty folders: same 32
  file names; every file byte-equal except the two lists (old code: c2b9d0a0... / 57c828a6...; new code: 95bce64e... /
  17ec5fb3...). The LSEG files are now copied earlier in main (before the freeze record and CPI files), with the same
  content; no name collides.

## C. seal_coverage.py 1.1.0 (M2)

- Every form named by the first check prints NOT covered: **YES.** Tried `PZSWO5` (bare), `KWSWO5 Curncy`,
  `IRSWNI5 Curncy`, `CCSWNI5 Curncy`, `HFSW5 Curncy` and bare `HFSW5`, `WIBR3M Index` and bare `WIBR3M`,
  `TRLIB3M Index`, `SHIF3M Index`, `KWCDC Curncy`, `ECTRY3M`, `ECPLN3M`, lower case `kwcdc curncy`, `shif3m index`,
  `ke1 comdty` (recognised, NOT covered: bbgdata flags the exact string).
- My own codes (two invented CSV request files, 80 codes; exit 2 on both):
  - NOT covered (right): `pzsw5 curncy`, `KWSWNI10 BGN Curncy`, `IRSWNI5 CMPN Curncy`, `wibr6m index`,
    `BZDIOVRA Index`, `MXIBTIIE Index`, `JIBA3M Index` / `JIBA3M`, `TYSO1 Curncy`, `CNRR007 Index`, `IHSW5 Curncy`,
    `THFX6M Index`, `BUBOR03M Index`, `PRIB03M Index`, `MOSKP3 Index`, `COOVIBR Index`, `GTTRY3M Govt`,
    `GTPLN3M Govt`, `SASW5 Curncy`, `sasw5 Curncy`, `ecpln3m`, `<ECKOR1Y>`, `ECSAF3M`, `ECTKL3M`, `ECZAR3M`,
    `KRW3MCD=`, `KRWCD3M=KFTC`, `MXNTIIE28D=`, `ZARJIBAR3M=`, `WIBOR3M=`; unsure (NOT covered): `XXSW5 Curncy`,
    `PLSW5 Curncy`, `ECXYZ3M`.
  - Covered (right): `KE1 Comdty`; LSEG codes held by the currency patterns of the LSEG list: `PLN3MD=`, `PLNFRA3X6=`,
    `TRYDEPO3M=`, `INRMIBOR=`, `CNYSHIBOR3M=`, `THBFIX6M=`, `CZKPRIBOR3M=`, `HUFIRS5Y=`, `INRIRS5Y=`, `COP3MD=`.
  - Not recognised, developed (right): `BPSW5 Curncy`, `SKSW5 Curncy`, `ECUSD3M`.
  - **Not recognised although set-aside (fails open, MUST 1):** `SAFR1C Curncy`, `SAFR3C Curncy`, `KWFR1C Curncy`,
    `KRBO3M Index`, `PREDI360 Index`, `OD1 Comdty`, `ODF7 Comdty`, `KWBS5 Curncy`, `KOCD91D`, `SAJIBAR3`, `POWIB3M`,
    `TKIBK3M`.
- So: yes, a code of the 45 markets can still come out "may be given out" when no list row covers it.
- Registered lists changed by the builder: **NO** (hashes = RESULT (b); not in the diff).
- PROPOSAL_LIST_LOCAL_RATES.md: **a proposal only** ("Status: DRAFT ... A PROPOSAL ONLY: no list, lock, reader or job
  is changed by it. Needs a referee's ruling").

## D. Tests and planted faults

Smokes run on the clone (full suite not run, as instructed): b3_datacheck_v3_smoke OK (11 s), build_engine_lists_smoke
OK, seal_coverage_smoke OK (14 s), seal_rebuild_smoke OK (10 s), seal_lists_smoke OK, b3_datacheck_smoke (v2) OK.

Plants: one text change at a time in a scratch copy (/tmp/sfc/prepo, from `git archive HEAD`), the named smoke run,
file restored. Caught = the smoke exits non-zero.

| # | file | plant | result |
|---|---|---|---|
| V1 | v3 | lock pin compares recomputed id only, not the LOCK file | MISSED (test gap, S2; the recomputed id still pins) |
| V2 | v3 | LSEG seal-date pin always true | MISSED (test gap, S2; seal date is inside the lock id) |
| V3 | v3 | work read instead of work2 | caught (P5d, P8a) |
| V4 | v3 | v2 cells reprinted without shape check | caught (P6e) |
| V5 | v3 | every v3-only row counted "expected" | caught (P7j) |
| V6 | v3 | LKTB dropped from the Korea pattern | caught (crash in P0) |
| V7 | v3 | LCC mapped to lean hogs | caught (P1c, P1g) |
| V8 | v3 | guard lets write modes through | caught |
| V9 | v3 | LSEG config-list pin skipped | caught (P4) |
| V10 | v3 | error message echoed instead of type name | caught (P5a, P5b) |
| V11 | v3 | comparison of three columns only | caught (P7g) |
| V12 | v3 | lists read from local\lib | caught (PinError) |
| V13 | v3 | `safe()` bypassed in the "not flagged" seal warning | MISSED (test gap, S2) |
| V14 | v3 | related rows allowed to serve rules | MISSED (equivalent: their kind `related` is required by no rule, so no output can change) |
| B1 | build_engine | new LSEG list shipped under the lib name | caught (final check) |
| B2 | build_engine | shipped-list check tests existence only | caught (E4) |
| B3 | build_engine | the list put back into LIBS | caught (SystemExit) |
| B4 | build_engine | final check before DEPLOY.txt commented out | MISSED (E5 text search, S2) |
| B5 | build_engine | frozen source hash not checked | caught (E3) |
| C1 | seal_coverage | catch-all disabled | caught (V5) |
| C2 | seal_coverage | EC codes of the 19 not mapped | caught (V5) |
| C3 | seal_coverage | OIS `SO` form dropped | MISSED (test gap, S2) |
| C4 | seal_coverage | KWCD root dropped | caught (V5) |
| C5 | seal_coverage | canonical case match without re.I | caught (V2) |

Caught 18 of 24 (14 in v3 with 10 caught, 5 in build_engine with 4 caught, 5 in seal_coverage with 4 caught). The six
misses: V1, V2, V13, B4, C3 are test gaps whose code I verified by reading (lines named above); V14 is an equivalent
change. None changes the verdict on the job.

## E. May b3_datacheck_v3.py be queued as it is?

**YES**, after the procedural steps of the builder's note section 7 (unique outputs name, write to
`Documents\WRDS results\local\jobs\b3_datacheck_v3.py`, read back, compare sha256) and with reading rule R1.
sha256 `7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14` (62,671 bytes). It runs after v2 (v2's report
must sit at local\results\b3_datacheck_v2.txt for the comparison). The full report stays on the PC / private notes; the
public repo gets the summary and its sha256 (RESULT (f)).

## In plain words

1. The new data-check job only reads lists of names, dates and counts from the new copies of the stores, refuses with
   one line if anything is not the registered version, and cannot print any price or return: it may be run.
2. The engine package now always ships the OLD set-aside lists to the PC, as the old jobs need: fixed.
3. The tool that checks request files before they go to you now catches every form of local interest-rate code the
   first check listed, but I found twelve other forms it still lets through: fix that before it is used on a real file.
4. My 24 deliberate faults: the tests caught 18; the rest are small test gaps or a change with no effect.
5. No list, lock or old job was changed; the list change for local rates is only a proposal for a referee.

## RECHECK 2026-12-28 (builder head 435bebb, diff 9091ac6..435bebb; seal_coverage-1.2.0, outside file, S2 tests)

Same checker, same rules (private clone, no PC job, no value of any market, plants only under /tmp, run_tests.py not
run). Files: tools/bbgq/seal_coverage.py sha256 5e817f4e4c3271e5e02a555a3846e46fb103c9b1f91abe61e742defb39a3369f,
tools/bbgq/seal_coverage_outside.csv 9155c4d368a7e497800e0c145929dbacc1b809c5532801cd7c91217a071684b2.

### Verdict for 1.2.0: NOT YET for a real request file (one MUST left); everything else APPROVED

- **RM1 (MUST, blocks use on a real request file).** Every code is now printed by name and my 12 codes of MUST 1 are
  all NOT covered, but rule **O9 ("no token of the 45" -> OUTSIDE)** still passes set-aside instruments that carry none
  of the tokens. Tried on an invented file: `TFT1 Comdty`, `TFC1 Comdty` and LSEG `TFc1` (China government bond
  futures: a related instrument of the China bond market, ruling section 2 "including bond futures"), LSEG `DI1F27`
  (Brazil DI futures), `CDI=`, `TUIBOR3M Index` and `MAKLIB3M Index` (Bloomberg country prefixes TU = Turkey and
  MA = Malaysia are not in PFX19; real tickers of this form exist, e.g. `TUBR1W`, `MAOPRATE`), `DTFA Index`
  (Colombia DTF). Each prints `OUTSIDE | ... | O9 no token of the 45 markets`, so a file holding only such codes
  reads "may be given out". So in the letter no code passes without a stated rule, but O9 is not a fail-closed rule.
  Fix (lead's choice, both are code changes + smoke cases + short recheck): (a) add the missing tokens and roots:
  Bloomberg country prefixes TU, BZ, MA; China bond-futures roots (Bloomberg TFT / TFC / TFS / TS, LSEG TF / TS);
  LSEG DI roots (DI1, DIJ); then names that collide (e.g. `MASB2Y` / `MASB10Y Index` = Singapore) go into O10 with a
  reason; and/or (b) make O9 "unsure" so that a no-token name passes only after a reviewed O10 entry.
- **R2 (procedural, until RM1 is closed and after):** before a request file goes out, a person reads every
  `OUTSIDE | ... | O9` line (names only). On the 65 templates there are 1,074 distinct O9 names; I grepped them for
  local-rate / bond forms of the 19 (BZ, TU, MA, SELIC, TIIE, IBOR, JIBAR, CDI, DI1, TF ...): only `BZSTSETA`,
  `TUBR1W` (policy rates, kind 1), `BZPIIPCY`, `BZUETOTN`, `TUCPIY` (statistics) and `MASB2Y` / `MASB10Y` (Singapore)
  turned up: no set-aside instrument hides there today.

Answers:
1. MUST 1: closed for every form I named (12 of 12 NOT covered, also `safr6c curncy`, `MPFR1A Curncy`,
   `BCBS2 Curncy`, `PZFR0C BGN Curncy`, `KWCD3M  Index` with two spaces). Not closed in principle: RM1. An empty cell
   is skipped; a bare number in a list cell (`12345`) is not counted as a code; a number inside a formula
   (`=DSGRID("906196",...)`) prints `OUTSIDE | [number] | O5`. Datastream accepts numeric codes for any series, so
   O5 is fail-open for a numeric Datastream code: SHOULD RS1 (make numbers "unsure" or require them in O10).
2. Outside file: pinned by sha256 in the script (`OUTSIDE_FILE_SHA`, a different file -> refusal, exit 1) and in the
   smoke (V6 checks the hash and the refusal): **yes**. Read in full (221 rows). Wrong: none that is plainly a code of
   a set-aside market or a related instrument. **Doubtful (for a referee, U2 / proposal open point 1):**
   `CHRR7D Index` (China 7-day repo: a money-market rate, and 1.1.0 itself treats China's repo fixing `CNRR` as a local
   rate inside the set-aside), `MXONBR Index` (Mexico overnight bank funding rate), `CHLR12M Index` (China loan prime
   rate); all three are outside only because the request label calls them policy rates, and those labels carry "?".
   Noted, not wrong: `KWN1M/3M/12M` and `BCN1M/3M/12M Curncy` are NDFs of KRW / BRL, book currencies outside the 15.
   Untidy: duplicate rows `CNFREXPY`, `CNFRIMPY`, `MXFR` (SHOULD RS2: remove at the next version).
3. Confirmed: P2_probe_futures_indexes_econ.xlsx gives exit 2 with exactly `MALC1` (aluminium), `MNIC1` (nickel),
   `MZNC1` (zinc) NOT covered; all 65 templates together: exit 2 with those three only. The LSEG list does cover the
   Datastream LME forms that returned data: pattern `^L(CP|AH|ZZ|NI|ED|TI)(CASH|3MTH)$` (LAH, LZZ, LNI, LED cash and
   3-month; copper and tin are held back too). It has no pattern for the Workspace LME RICs `M(AL|NI|ZN|PB)c<n>`; per
   the probe-2 record those returned no data ("all commodities except lumber and LME"), so nothing of them is in a
   store. A request for them now stops until a registered list change covers them (correct, fail closed). The
   Bloomberg list holds LA / LX / LN / LL generics and the LME indexes.
4. S2: re-planted my earlier misses on a scratch copy of 435bebb: V1 caught (P4 lock_file_differs), V2 caught (P4
   lseg_seal_date), V13 caught (S2 V13), B4 caught (E5 now by ast), C3 caught (V6 TYSO1); V14 still not caught
   (equivalent change, as before). 5 of 5 real misses caught. Smokes seal_coverage, b3_datacheck_v3,
   build_engine_lists: OK.
5. b3_datacheck_v3.py unchanged: sha256 7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14. Both
   registered lists unchanged (c2b9d0a0... / 57c828a6...). v3 may still be queued as approved above.

### In plain words (recheck)

1. The request-file checker now names every code and stops all twelve leaks I found before.
2. One rule ("no country or currency code in the name, so it is outside") still waves through things like Chinese
   bond futures or Brazilian rate futures: tighten it before the checker is used on a real file.
3. The list of names judged "outside" is pinned and mostly right; three short-term rates in it should go to a referee.
4. The three London Metal Exchange codes in an old probe file are now correctly stopped; the forms that gave data are
   held back.
5. The data-check job and both lists are unchanged; the job can still be run.

## RECHECK 2 2026-12-28 (builder head 30f6e53, diff 435bebb..30f6e53; seal_coverage-1.3.0)

Files: tools/bbgq/seal_coverage_outside.csv sha256 410cde05dbc178f7166a7bb1da7f68c34d9051047609a1305b4325bf55e0a1d4
(1,287 rows), pinned in the script (`OUTSIDE_FILE_SHA`, line 373) and in the smoke (V6, lines 285-287).

### Verdict: YES WITH CONDITIONS (1.3.0 may be used on a real request file once C1 is met)

- **C1 (code change before use, or until then a person reads every `O3 developed benchmark yield` line).** O3's
  Datastream benchmark rule clears `BM<xx>nnY` for ANY two letters that are not one of the 19 Datastream codes, so
  `BMKR10Y`, `BMTW10Y`, `BMTR10Y`, `BMRU10Y` (ISO2 spellings of Korea, Taiwan, Turkey, Russia) print
  `OUTSIDE | O3 developed benchmark yield`. Datastream's own codes for these are KO / TA / TK / RS, so such codes
  probably name nothing, but the rule should clear only a positive list of developed Datastream codes. Smoke case for
  each of the four.

Answers:
1. Decision function (`classify`, `outside_rule` lines 410-460): a code clears only by a list row / pattern (covered,
   HELD), an exact name in the pinned file (O10), O4 (an LSEG field or formula fragment) or O1, O2, O3, O5, O6; O9 and
   numbers now return None -> unsure. True as stated. O5 (US ISIN, RIC ending .N .O .OQ .P .A .K .L) and O6 (CDS / CDX
   / iTraxx) apply only to codes with no token of the 45, so a bond-future, rate, FX or commodity code with a token
   cannot take them. RM1 codes again: `TFT1 Comdty`, `TFC1 Comdty`, `TFc1`, `DI1F27`, `CDI=`, `TUIBOR3M Index`,
   `MAKLIB3M Index`, `DTFA Index` all unsure, NOT covered; RS1 `=DSGRID("906196",...)` unsure, NOT covered. New probes
   aimed at O1-O3 / O5: `IR1 Comdty` (O1, Australian bills), `QC1 Index` (O1, OMXS30) right and `QC1 Comdty` covered
   (cocoa); `KRWUSD Curncy` (O2, book currency), `SKSW5 Curncy` (O3), `CH10YT=RR` (O3, Swiss) right; `USDTRY1M=`
   NOT covered (TRY); `BMKR10Y` / `BMTW10Y` / `BMTR10Y` / `BMRU10Y` O3 (C1). Noted, not wrong by the ruling (FX of book
   currencies): `BRLON=`, `ZARON=` clear by O2 (overnight FX swap quotes). Pre-existing, SHOULD: a bare list cell with
   no digit and no "=" (e.g. `LCC.L`) is not read as a code at all; request templates name codes inside formulas,
   where they are read.
2. `CHRR7D`, `MXONBR`, `CHLR12M` are gone from the file (the only rows removed) and print unsure, NOT covered. 1,072
   rows were added (1,068 with the reason "request template code, read in the recheck of 2026-12-28"); none holds a
   token of the 45 (checked with the script's own `has_token` on all 1,072); a grep for roots of the 11 commodities,
   their index codes, Korea and China bond futures, DI and LME forms found only `SM1 Index` (Swiss SMI futures, not
   soybean meal `SM1 Comdty`). 60 rows read at random (seed 20261228): developed bonds, rates, statistics, equity
   indexes (incl. `JCI Index`, an Indonesian equity index: kind 2, outside), GSCI / futures of other commodities,
   Datastream list and template names: no set-aside instrument. SHOULD: the 1,068 generic reasons should name the
   kind (equity index, statistic, developed rate ...) at the next version. All 65 templates: exit 2 with exactly the
   three LME RICs and the three removed rates NOT covered.
3. b3_datacheck_v3.py 7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14 unchanged; both registered
   lists unchanged (c2b9d0a0... / 57c828a6...). seal_coverage_smoke OK.

### In plain words (recheck 2)

The checker is now a strict allow-list: anything it cannot place is stopped. One rule still lets through
Datastream bond codes spelled with the usual two-letter country code of Korea, Taiwan, Turkey or Russia; fix that
small rule (or have a person read those lines) and the checker can be used on real files. The data-check job and the
lists are unchanged.
