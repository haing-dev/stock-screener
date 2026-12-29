# Global Macro Book: rule changes and trial log

Every rule change gets a new VERSION in gm/run.py and a line here. Every variant tested on the design period
(1990-2010; extra check 1975-89) is logged so the deflated Sharpe can count the trials. The holdout (2011-2026) is run
once, after the rules are frozen, by gm/holdout.py.

## data: seal gap closed: Korea bond futures, London cocoa, rouble and EM-yield codes added to the set-aside lists; Bloomberg lock v3 and LSEG lock v6 built beside v2 / v5 (proposed 2026-12-22 by the session lead, docs/research/b3/PROPOSAL_SEAL_KOREA_RUB_EM.md; reviewed and corrected by the referee, docs/research/b3/REFEREE_SEAL_KOREA_RUB_EM.md; registered BEFORE any list, lock or job changes; NOT IN FORCE until the gates of item 6 pass)
Why. The independent check of the B3 stage-1 job (docs/research/b3/CHECK_B3_DATACHECK_V1.md, S5 and its recheck) found
Korea's government bond futures in both locks without the held-back flag (Bloomberg KE1 Comdty, KAA1 Comdty in lock v2;
LSEG HP:KTBc1, HP:10TBc1 in lock v5; HP:LKTBc1 an empty row), and no LSEG pattern for rouble or emerging-market yield
codes. The referee's completeness search found one more instrument of the 45 markets unflagged: London cocoa on
Bloomberg (QC1-QC12 Comdty, file 5; the LSEG list already holds London cocoa back, and the pre-B entry refused C5-D2's
London cocoa line as held back). Korea government bonds and cocoa are among the 45 set-aside markets
(tools/bbgq/untouched_markets.csv). No engine path, registered spec, LSEG config list or weekly / monitor store reads any
of these series. Printed so far: dates, counts and, from the data checks of unflagged rows, value-derived counts over
design years only (KE1 JUMP(1); KAA1 STALE(2), NONPOS(12); QC8-QC11 STALE(1-3); QC1 open interest and volume STALE(1)),
no price, return or result. This entry changes which series are hidden; no rule, measure, pass mark, verdict, recorded
number or registered result changes.
1. The user's word: on 2026-12-22, asked "Want me to put the Korean bond futures and the rouble and emerging-market yield
   codes to a referee for adding to the set-aside lists, which changes the locked data lists?", she answered "sure,
   please pull what's needed,". Ruled sufficient (7.14 item 6 (b)) for part A and the four LSEG lines of item 2 and for
   both rebuilds; NOT for London cocoa (part B), not for any pull or probe of a held-back code before item 6 passes, not
   for B3 stages 2-3. Part B is built only after her own yes to one question (referee's ruling section 5); her exact
   words go into the first RESULT paragraph; if she says no, part B is dropped.
2. Lists (exact lines: referee's ruling section 4). tools/bbgq/untouched_markets.csv: part A = KE1 Comdty and KAA1 Comdty
   (reason "... (Korea): bond futures (related instrument)"); part B = QC1-QC12 Comdty (reason "... (gm ALT_COMMOD
   cocoa): London cocoa futures contract (related instrument)"). 360 rows / 269 tickers -> 374 / 283 (362 / 271 without
   part B). tools/lseg/lseg_untouched.csv, four lines: ^(KTB|10TB|LKTB)C\d+$ (Korea, related instrument); ^RUB[0-9A-Z]*=$;
   ^(KR|CN|IN|ID|TH|MY|TW|PH|BR|MX|CO|CL|PE|ZA|PL|HU|CZ|TR|RU)\d+Y[A-Z]*=RR$;
   ^BM(KO|CH|IN|ID|TH|MY|TA|PH|BR|MX|CB|CL|PE|SA|PO|HN|CZ|TK|RS)\d+Y$. The 45 markets are unchanged; a "(related
   instrument)" row is never a B3 candidate. Outside the line, not flagged: country statistics and policy rates (STAGE1
   support inputs), equities, hard-currency sovereign credit, multi-market composites (listed in B3's registration,
   ruling S2).
3. Where: Bloomberg lock v3 and LSEG lock v6 are built into a new folder local\work2 (work2\bbg, work2\lseg) from the
   same workbook folders as v2 / v5, reader code unchanged (bbgdata-1.2.0 sha256 0b26bb21...e6351; lsegdata-1.0.0
   0d1b500d...16198de), lists in work2\config (the four other LSEG lists copied byte-identical), passed explicitly.
   local\work\bbg (v2), local\work\lseg (v5) and the list copies in local\lib stay unchanged and become reproduction-only:
   read only by registered jobs with pinned code (the freeze record, the A1 panel id e7f98d44..., B1, pre-B, B2,
   post-B2, repairs2, site export and B3 stage-1 v2 stay valid as recorded). Every job written after item 6 passes that
   reads Bloomberg or LSEG history pins v3 / v6 and reads work2; LSEG live, when registered, is built on work2.
4. Tests, in the same commit as item 2: frozen copies of the old lists in tests/data/untouched_markets_lockv2.csv
   (sha256 95bce64e...92395454) and tests/data/lseg_untouched_lockv5.csv (17ec5fb3...ef705185); b1_curve_smoke,
   b2_batch_smoke, postb2_smoke and the v2 cases of b3_datacheck_smoke read them; new cases test the new lists;
   tests/run_tests.py ALL TESTS PASSED on that tree.
5. Rebuild job (one PC job, stdlib + the two unchanged readers; independent code check before queuing; read back and
   sha256-compared before queuing): refuses to start unless both readers and both new lists have the registered
   sha256; reads the old manifests, catalogs and lock.json from local\work read-only; opens no table, runs no check
   code, creates no Panel, prints no catalog text beyond keys and status words of changed rows.
6. Gates, each printed PASS / FAIL, per store (Bloomberg v3 vs v2; LSEG v6 vs v5): G1 reader sha256 = old
   code_sha256; G2 every workbook key, sha256 and size equal (12 / 35; mtime printed as information); G3 seal date; G4
   other config hashes equal, the list hash = the registered new list (old and new printed); G5 every table
   content_sha256 equal (5 / 4); G6 catalog rows and keys equal (4,210 / 5,104); G7 every column except untouched and
   untouched_reason byte-equal, rows going 0 -> 1 exactly the rows of the added tickers / codes (Bloomberg 18 with part B:
   KE1, KAA1, QC1 x5, QC2-QC12; 2 without; LSEG 3: HP:KTBc1, HP:10TBc1, HP:LKTBc1), none going 1 -> 0, changed rows
   printed file|sheet|ticker|field|status / file|fn|code|field|per|status; G8 counts equal except untouched_series
   (Bloomberg 152 -> 169 / 154; LSEG 269 -> 271), untouched_tickers and untouched_listed (Bloomberg 283 / 271); G9
   warnings equal; G10 lock_id_of(new manifest with the list hash and catalog sha256 set back to the old values) = the
   old lock id (d85a46cb...ea41fc9 / 90322681...b4c074c); G11 (LSEG) lock.json series (4,608) and tables identical to
   LOCK_LSEG_v5.json; sealed_access.log unchanged. In force for a store when all its gates pass.
7. B3 stage 1: b3_datacheck_v2 runs as checked (v2 / v5) and is the old report; b3_datacheck_v3 pins v3 / v6, reads
   work2, classifies "(related instrument)" rows as kind related (information only), maps KTB / 10TB / LKTB to Korea and
   LCC to cocoa, prints its candidate rows per market and kind beside v2's; smoke test and short independent recheck;
   runs after v2. B3's stage-3 registration carries, for Korea and cocoa, the note of the ruling's section 3 and the
   composites list (S2); B3 trades only the registered instruments.
8. Coverage rule: before any LSEG or Bloomberg request file is given to the user, a script applies both registered
   lists to every code in it and prints each code of the 45 markets or their related instruments as covered / NOT
   covered (names only); a file with a NOT covered code is not given out until a registered list change covers it; no
   such pull or probe before item 6 passes.
9. Order: (1) this entry; (2) the part B question to the user; (3) builder (neither proposer nor referee): lists and
   tests (items 2, 4), rebuild job (5), coverage script (8); (4) independent code check; (5) PC run, once; (6) gates
   read; LOCK_v3.json and LOCK_LSEG_v6.json (metadata) to docs/research/bbg and docs/research/lseg, CLAUDE.md updated;
   (7) b3_datacheck_v3 built, checked, queued after v2.
10. Outcomes: part B declined or unanswered -> not built, "without" counts; a pattern or row found before the run to
   flag a series the engine, a spec, a config or the weekly store reads -> stop, referee addendum; G7 outside the
   expected set -> that lock not registered, addendum; any other gate FAIL -> that lock not registered, differing items
   named (keys, names, hashes), the old lock stays the lock of record, B3 stage 3 cannot start on that source, every B3
   job refuses the codes of item 2 by its own list until a new entry decides; one store passes -> registered alone; PC
   offline -> nothing runs, nothing else waits (no deadline); v3's candidate table differs from v2's beyond lock and
   related lines -> not accepted, recheck. Nothing that ran on v2 / v5 is re-run: no registered job read a newly hidden
   series, so every registered result is unchanged.
11. Running count of rule changes made after a result (7.14 item 6 (d)): not counted (no rule, measure, pass mark,
   verdict or recorded number changes; no result on these markets exists); 13 at this entry, unchanged.
12. Each later RESULT paragraph appended below this entry prints:
   (a) the user's answer to the part B question, word for word, with its date;
   (b) build: commit, list sha256 old -> new, rows / tickers, test files and the run_tests line;
   (c) code check: file, commit, verdict, MUST / SHOULD and their closure, planted faults caught;
   (d) PC run: job name, sha256, run time; per store G1-G11 PASS / FAIL with the printed counts and the changed rows (keys
       and status words only); old and new lock ids; the running count 13; a short summary in plain words;
   (e) the lock files written and the CLAUDE.md lines changed;
   (f) b3_datacheck_v3: sha256, check verdict, run time, report sha256, its seal_warning lines (flag yes / covered) and
       the candidate-row comparison with v2.
REGISTERED 2026-12-22 (this commit), after the entry "data: D6" below, which was registered earlier the same day and
brought the running count to 14. This entry is not counted (item 11): the running count is 14, unchanged; the "13" in
item 11 was written by the referee before D6 was registered.
RESULT (a) the part B question (2026-12-22). Asked in a paragraph of its own, after the explanation that the check had
found London cocoa futures (Bloomberg QC1-QC12) without the held-back mark, that cocoa is one of the 45 set-aside
markets and that London cocoa is already held back in the LSEG data: "shall I add the London cocoa futures to the
Bloomberg set-aside list in the same rebuild?" Her answer on 2026-12-22 (her local date), word for word: "ok". Part B
built ("with part B" counts).
RESULT (b) build (8bf1e88, note docs/research/b3/BUILD_SEAL.md). tools/bbgq/untouched_markets.csv sha256
95bce64e...92395454 -> c2b9d0a08a6a13511b68371c8629c3ccb9f6d812b0fb07624754da94d1886cdb, 360 rows / 269 tickers -> 374
/ 283 (KE1, KAA1, QC1-QC12 Comdty); tools/lseg/lseg_untouched.csv 17ec5fb3...ef705185 ->
57c828a621b65e558a3fbb126f34405f348ae93db1706b73c1ee24b8ed1e039b, four patterns -> eight; both = the old bytes plus
exactly the lines of the ruling's section 4. Frozen old lists tests/data/untouched_markets_lockv2.csv and
tests/data/lseg_untouched_lockv5.csv (old hashes). Tests: tests/seal_lists_smoke.py, seal_rebuild_smoke.py (49 checks),
seal_coverage_smoke.py, the changed b1_curve / b2_batch / postb2 / b3_datacheck smokes all OK; tests/run_tests.py ends
with the one known failure (gm_sources_smoke T6, no local data cache). No STOP condition of item 10 met.
RESULT (c) code check. docs/research/b3/CHECK_SEAL_CODE.md (76a830c): APPROVED WITH CORRECTIONS; the job may be queued
as it is. MUST before the run, P1 (a names-only listing of the three workbook folders against the locks): done by the
lead on 2026-12-27 before queuing: 'pulled results' 12 of 12 names and sizes equal; the two LSEG folders 34 of 34 names
and sizes equal plus P2_probe_futures_indexes_econ.xlsx (present at the v5 build and named in its warnings, not an L
pull file); local\work2 absent. MUST later, open: M1 (tools/bbgq/build_engine.py would deploy the NEW lists into
local\lib: no engine deploy before it is fixed), M2 (tools/bbgq/seal_coverage.py does not yet recognise Bloomberg
local swap / OIS / money-market tickers of the 19 bond markets, Datastream EC<ccy>3M deposit codes and lower-case
tickers: fix, and where needed a registered list change, before the script is used on a real request file). SHOULD:
five test additions to seal_rebuild_smoke. Planted defects: 28, 22 caught (the six misses are test gaps; the job's own
logic for each is correct). Rulings: the old LSEG manifest holds 34 workbooks (the entry's 35 is a slip); the count
printed is 14.
RESULT (d) PC run (2026-12-27, once). Job seal_rebuild_v1, sha256
5bd1ee2dd2d21a275e5316903b2f4b4df0d934d5aecbebecec54255e789e8725 (read back identical before the run), 186 s; report
tools/bbgq/results/seal_rebuild_v1.txt. PIN lines all OK (both readers, both old lib lists, both new lists). Bloomberg
(v3 against v2): G1 PASS; G2 PASS (12 / 12, 0 differ); G3 PASS (2010-12-31); G4 PASS (list 95bce64e... -> c2b9d0a0...);
G5 PASS (5 / 5 tables, 0 differ); G6 PASS (4,210 / 4,210 rows, 0 keys differ); G7 PASS (rows 0 -> 1: 18, 1 -> 0: 0,
other columns changed 0); G8 PASS (untouched_series 152 -> 169, untouched_tickers and untouched_listed 269 -> 283);
G9 PASS (warnings 1 / 1); G10 PASS (lock id with the list hash and catalog sha256 set back = d85a46cb...ea41fc9);
G11 PASS; RO PASS (local\work\bbg unchanged, guard refusals 0). LSEG (v6 against v5): G1 PASS; G2 PASS (34 / 34, 0
differ; NOTE the entry's figure is 35); G3 PASS; G4 PASS (17ec5fb3... -> 57c828a6...); G5 PASS (4 / 4); G6 PASS
(5,104 / 5,104); G7 PASS (0 -> 1: 3, 1 -> 0: 0); G8 PASS (untouched_series 269 -> 271); G9 PASS (35 / 35); G10 PASS
(= 90322681...09c4074c); G11 PASS (lock.json series 4,608 identical to LOCK_LSEG_v5.json, tables identical,
sealed_access.log unchanged); RO PASS. Changed rows (keys and status words), all "expected": Bloomberg
3|RatesFutExtra|KE1 Comdty|PX_LAST|ok, 3|RatesFutExtra|KAA1 Comdty|PX_LAST|ok, 5|ComFront|QC1 Comdty| PX_LAST,
OPEN_INT, PX_VOLUME, FUT_AGGTE_OPEN_INT, FUT_AGGTE_VOL (ok), 5|ComCurve|QC2 .. QC11 Comdty|PX_LAST|ok,
5|ComCurve|QC12 Comdty|PX_LAST|empty; LSEG L8|HP|KTBc1|CLOSE|M|ok, L8|HP|LKTBc1|CLOSE|M|empty,
L10|HP|10TBc1|CLOSE|M|ok. VERDICT Bloomberg ALL GATES PASS: lock v3
72e17ccd3a6df6cb9cb20f06469a6d284e9717f6f71c05f94c823cd849e5c627 (lock v2 d85a46cb...ea41fc9); LSEG ALL GATES PASS:
lock v6 6dd796ae36832ff71327dc0ac2b98490467c0b53a5df14ea8b975efbd6c46e4d (lock v5 90322681...09c4074c). IN FORCE for
both stores from this run. Running count 14, unchanged (this entry is not counted). In plain words: 18 Bloomberg rows
(the Korean bond futures and the London cocoa futures) and 3 LSEG rows (the Korean bond futures) are now marked as
held back in new copies of the two data stores; rouble and emerging-market yield codes are held back by pattern for
any future file; nothing else differs from the old stores, which stay untouched for re-running old jobs.
RESULT (e) files. docs/research/bbg/LOCK_v3.json and docs/research/lseg/LOCK_LSEG_v6.json written from the report's
LOCKMETA lines (metadata only; the LSEG series block is v5's, proven identical by G11, canonical sha256
32baa430...3d2c8869); CLAUDE.md updated (the stores of record for every new job are local\work2 with lock v3 / v6;
local\work with v2 / v5 and the lists in local\lib are for reproduction only; no engine deploy before M1 is fixed).
Open: (f) b3_datacheck_v3 (item 7) and the code check's M1, M2.
RESULT (f) b3_datacheck_v3 (item 7) and the code check's M1, M2 (2026-12-28). Build branch agents/seal_fu (three
rounds, head 30f6e53; note docs/research/b3/BUILD_SEAL_FOLLOWUP.md): job tools/bbgq/jobs/b3_datacheck_v3.py, sha256
7b1b0b18182e0c8623ca49671ee6a4490e97531ecc007be541fc7eb78e1b1e14 (b3_datacheck-3.0.0: reads local\work2 and
work2\config only, pins lock v3 / v6, both new list hashes and the reader hashes, refuses otherwise; stdlib only; no
table opened). Independent check docs/research/b3/CHECK_SEAL_FOLLOWUP.md (eb5aa49; rechecks f4e578b, fd2bac0):
APPROVED WITH CORRECTIONS; v3 "may be queued as it is" (24 planted faults, 18 caught, the misses are test gaps, closed
in round 2). PC RUN 2026-12-28 11:32 PC time (file read back identical before queuing), under 1 s, report sha256
c47c8b53a139ae1dcf2ac6836a7dce262dde2b7c8e602caefd5389e3fc899837 (the full report stays on the PC / private notes):
VERDICT locks as registered (Bloomberg lock v3 and LSEG lock v6), reader pins 12 of 12, both lists as registered and =
the manifests; guard opens 12, distinct files 9, refused 0; SELF-CHECK PASS (13,425 cells, no decimal-looking text).
Seal warnings: 20 related instruments named (Bloomberg KE1, KAA1, QC1-QC12; LSEG KTBc1, 10TBc1, LKTBc1, LCCc1-c3), all
with the held-back flag (Bloomberg catalog rows 18 of 18, LSEG 6 of 6); the nine pattern probes covered. COMPARISON
WITH v2 (the check's rule R1 met: v2's report a5f0e46b... "= the recorded stage-1 report" and a COMPARE_VERDICT line
present): rows same 487, differ 0, only in v2 0, only in v3 related 20, only in v3 other 0, MARKET lines differing 0 ->
"v3 candidate table = v2 beyond lock and related lines". So STAGE1_RESULT_2026-12-22.md stands unchanged on the new
stores. M1 CLOSED: tools/bbgq/build_engine.py ships the frozen OLD lists (tests/data, 95bce64e... / 17ec5fb3...) into
engine_pkg/lib and refuses otherwise (tests/build_engine_lists_smoke.py; the checker ran old and new copy steps side
by side: only the two lists differ); an engine deploy is allowed again. M2: tools/bbgq/seal_coverage.py is now
seal_coverage-1.3.0 (sha256 b0a2a858...), a strict allow-list: a request file "may be given out" only when every code
is covered by a registered list row, named in the pinned file tools/bbgq/seal_coverage_outside.csv (1,287 names,
sha256 410cde05...) or outside by the rules O1-O6 the rechecks read; anything else prints "unsure", NOT covered.
Recheck 2: usable on a real request file WITH ONE CONDITION C1 (rule O3 clears Datastream benchmark codes spelled
with a non-Datastream country code, e.g. BMKR10Y: fix, or a person reads every O3 line). Two request templates now
stop, as they should: P2_probe_futures_indexes_econ.xlsx on MALC1, MNIC1, MZNC1 (LSEG's LME aluminium, nickel, zinc
contract codes: set-aside commodities, no list row; they returned no data in November) and
2_Bloomberg_econ_policy_monthly.xlsx on CHRR7D, MXONBR, CHLR12M (short rates of set-aside bond markets labelled as
policy rates). OPEN, FOR A REFEREE (nothing changed in either list): docs/research/b3/PROPOSAL_LIST_LOCAL_RATES.md
(local 3-month and money-market rate codes of the 19 bond markets; where policy rates end) and the three LME codes.
Open, later: v3.0.1 (always print a COMPARE_VERDICT; a seal warning holding "[withheld]" should not lose the whole
report), C1. Not counted; the running count is unchanged. IN PLAIN WORDS: the check of the 45 set-aside markets gives
the same answer on the new data stores as on the old ones; the only new lines are the Korean bond futures and London
cocoa futures, now held back. The script that must clear any data request before it goes to the user now refuses
every code it does not positively know.

## data: D6, UK 3-month rate from the Bank of England's 3-month OIS (SONIA swap) rate, fifth attempt for D2 (proposed 2026-12-22 by the session lead, docs/research/weakness_check/checks/PROPOSAL_D6_UK_OIS_RATE.md; reviewed and corrected by the referee, docs/research/weakness_check/checks/REFEREE_D6_UK_OIS_RATE.md; registered BEFORE this data is read again; NOT IN FORCE until item 11 is done)
Why. IR3TIB01GBM156N, the registered UK 3-month rate, ends 2026-01 and gm/panel.py carries it to 2027-01. Four attempts
found no replacement that meets TESTING_PROTOCOL 7.10 item 2's definition (a 3-month interbank or bill rate of sterling);
the third attempt's fallback (item 4 of that entry) is in force: from the 2027-02 decision fx_gbp, bd_gb_10y and st_gb_5y
hold no position. The third attempt read candidate (c), the Bank of England's OIS (SONIA) spot curve at 3 months, for
132 months 2016-01..2026-12 (run 48496324476) and LISTED it: it departs from the definition and its overlap window (months
up to 2010-12) held no month. This entry changes two clauses of 7.10 item 2 for (c) alone, after that result: (i) the
overlap window moves to 2016-01..2026-01 (the holdout years are spent since 2026-11-29; the comparison is of two interest
rate series only, no return, position or statistic of any strategy), and (ii) on a PASS and the user's yes, a rate that is
a swap on the overnight rate, not an interbank or bill rate, becomes the UK 3-month rate from month M on. "Again": run
48496324476 wrote (c)'s monthly values to branch gm-d2-check (file cand_gb_ois3m.csv), force-pushed over about three
minutes later by run 48496799536; no comparison with the reference was computed or printed then, and the repo records no
reading of that file. No rule, weight, threshold, verdict or number of the frozen record changes; gm/ is not edited.
1. Candidate: exactly the third attempt's (c) (its item 1 (c): same two URLs, workbook names, sheet rule, maturity rule
   0.25 year or 3 months, value = the last observation dated in the month, newest workbook wins). No new source, no new
   parsing rule.
2. Reference: IR3TIB01GBM156N.csv from branch macro-data-pin-264d0a2 (a pin branch no workflow writes; 121 values in
   2016-01..2026-01, counted by the referee, no value read).
3. Available: as registered (an observation after 2026-01 and the last observation within 3 months of the run month).
4. Check (a new function; rates.check() and the third attempt's code are left as they are). Overlap = the months
   2016-01..2026-01 in which both have a value. PASS needs all of: available; all 121 months in the overlap; mean absolute
   difference (candidate minus reference, % a year, unrounded) at most 0.25 over 2016-01..2026-01; and at most 0.25 over
   2022-01..2026-01 (49 months). Reported, not gating: the same for 2016-01..2019-12 (48) and 2020-01..2021-12 (24).
   Fixed now, whatever the result: (c) is the month-end level and the reference a monthly average; in fast months the two
   differ mechanically; no month is left out, nothing is averaged or adjusted, and no other form of the check is run.
   What IR3TIB01GBM156N measures after 2021 is not recorded in the repo; the two gates cover both eras without needing it.
5. Run: once, in GitHub Actions, .github/workflows/gm_d2_check.yml started by hand (workflow_dispatch), after the code
   check of item 11 (b); tools/gm_d2_check/d2_check.py in mode "d6"; result to branch gm-d2-check (status.md, result.json,
   the candidate's monthly file, source named). A second run only after a CODE FAULT: the run ends with an exception in
   the repo's code, or status.md is not written, or the printed counts contradict the parse report (a workbook read with
   days > 0 that yields no month). A source that cannot be reached or read (HTTP error, missing file, missing sheet or
   column) is not a code fault. Between the two runs nothing changes but the faulty code (fixed, code-checked again).
6. Printed (status.md and the RESULT paragraph): run id, commit, tool version; reference branch and commit, its last month;
   each workbook read (name, sheet, maturity row, column, first and last observation date), whether the latest file was
   read or its error; candidate rows, first and last month, last observation date; available yes or no; for the whole
   window and each of the three periods: months (n of expected), first and last, mean absolute difference, largest
   absolute difference and its month, mean signed difference; the verdict; OLD BESIDE NEW: under the third attempt's rule
   "no overlap up to 2010-12: LISTED, not offered; fallback in force" beside this entry's verdict; and the candidate's
   values for every month after 2026-01 beside the carried value the engine uses now (the level at the splice). Nothing
   of any strategy line.
7. Outcomes and consequences, fixed now:
   (a) PASS -> the user is asked once more, in plain words, with the printed numbers (item 8); switch-on (item 11 (d)-(f))
       only after her explicit yes. Until then nothing changes and the fallback stays in force.
   (b) FAIL (any gate, or fewer than 121 overlap months) -> nothing changes; the fallback stays; no other candidate, window,
       bar or form is tried under this entry; the user is told; a later candidate needs a new entry (and is counted).
   (c) Not available -> as (b).
   (d) Code fault -> item 5's second run; a second code fault -> "not judged", consequence as (b).
   (e) PASS and the user says no, or gives no yes -> as (b) for as long as there is no yes; a later yes switches on by
       item 9 (M follows the published decisions, nothing restated).
   (f) After switch-on, a month missing (download failed, file late, the Bank stops publishing): the stored months stay;
       a decision month whose rate has no value gets the fallback at that month only (item 9 (e)); D5 holds the lines that
       earn with the series while it is EARLY (item 9 (f)); health flag gb_rate names the months.
   (g) After switch-on, the Bank changes its file layout: the parser finds no sheet or column -> as (f); the parser reads
       a different column (layout guard, item 9 (c)) -> no fetched month is used or stored that run, flag on. Reading a
       new layout needs a new data entry with a referee before its data is read.
8. The user's yes. Her answer of 2026-12-22 ("sure, please pull what's needed,") covers registering, building and running
   the check. Adoption needs her yes after the printed numbers exist (TESTING_PROTOCOL 7.14 item 6 (b): old result beside
   the new, then the yes; the third attempt: (c) is printed "so that the user can decide"). Her answer is recorded below
   this entry word for word, with the date.
9. Use after switch-on (tools/gm_live only; gm/ untouched; switch `--d6` in record.py and week.py, needs --store and --d5):
   (a) Splice: gm.panel.rate3m("GB") takes the D6 value for every rate month m >= M that has one; months before M keep the
       engine's own values (the carried 2026-01 value up to 2027-01); a month >= M without a D6 value keeps the carried
       value while one exists, else has none. No level adjustment. GB's start M and file name are D6's own constants
       (not LIVE_FROM, not FILES["GB"] = oecd_ir3tib_GBR.csv); E1 (euro) unchanged.
   (b) M = the month after the latest decision month on branch gm-live-record (latest.json, decision_month) at the commit
       that switches D6 on, never earlier than 2026-12. A rate month m enters earning month m + 1's excess returns, the
       signals of decision m + 1 and, at decision m, only whether the fallback applies; so with this M no published
       decision, return or held row is restated. Today M = 2026-12 (first changed: decision 2027-01 and earning month
       2027-01, published in February 2027).
   (c) Store: the monthly values (month, observation date, value, workbook) of SETTLED months from 2026-02 on are appended
       to rates/boe_ois3m_GB.csv on branch gm-price-store, outside D4's 78-file manifest (if D4's store code refuses a
       file outside its manifest, on branch gm-live-record under the same path; the builder states which and the code
       check confirms), append-only, never force-pushed, pushed BEFORE the ledgers (a failed push = ERROR, nothing
       recorded, as D4). SETTLED = the month is in the month-end archive, or the daily workbook holds an observation dated
       in the month and one dated on or after f(m + 1) (D5 item 2's NYSE calendar). A stored month is never replaced; a
       fetched value that differs from it by more than 0.005 point is printed; if more than half of the stored months
       present in a fetch differ by more than 0.005 point, the fetch is treated as unreadable that run (no fetched month
       used or stored; flag on). An unsettled month is used in the run, not stored.
   (d) Fetch: every run of gm_live.yml, gm_week.yml and gm_live_d4_dry.yml downloads the two zips into the raw store
       (continue-on-error).
   (e) Fallback, per month: for every decision month m from 2026-10 at which rate3m("GB"), as the live run reads it, has
       no value, fx_gbp, bd_gb_10y and st_gb_5y hold no position at m (volatility masked at m only); other months as
       usual. This is the third attempt's item 4 as written; for a trailing gap it is identical to today's code (tested).
       eq_gb_ftse keeps the engine's own rule (US rate when the local rate is missing).
   (f) D5: item 1 gains (g), the Bank's daily OIS workbook with the store, in scope for earning months t with t - 1 >= M;
       items 3-7 apply unchanged (COMPLETE for t when an observation dated on or after f(t + 1) is held, in the store or
       the fetch); markets fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse; not on the dead list.
   (g) Affected inside the engine, stated: the excess returns of fx_gbp, bd_gb_10y, st_gb_5y and eq_gb_ftse; GB bond carry,
       GBP currency carry, eq_gb_ftse dividend-yield carry; the UK monetary theme of Economic trend (its 12-month change
       straddles the two series for 12 months after M). Every line that holds these markets (book, BASE, the four pods
       alone, risk).
   (h) Health flag gb_rate: source and M, latest settled month, months under the fallback, unreadable fetch.
10. Not changed: every file under gm/; the frozen record; every month before M; E1; D4's 78 files and rules; D5 except item
    9 (f); the pass mark 0.25; the fallback rule (item 9 (e) implements it as written); every verdict.
11. Order (each step's result appended below, this text unchanged): (a) build by an Opus agent that neither proposed nor
    refereed D6: d2_check mode "d6", the check function, the store, `--d6`, per-month fallback, D5 item (g), flags, tests
    (new tests in tests/run_tests.py; tests/gm_d2_smoke.py unchanged and passing; ALL TESTS PASSED), commits with
    "[skip actions]" first in the message; (b) independent code check by an agent that neither proposed, refereed nor
    built it; (c) the one check run (item 5) and its RESULT; (d) on a PASS, the user's answer (item 8); (e) on her yes, a
    dry run that writes nothing (`gh workflow run gm_live_d4_dry.yml --ref main`, carrying --d6; read
    origin/gm-live-dry:status.md): M, the settled months, the D5 table with (g), and no published row changed; (f)
    switch-on: --d6 and the fetch step in the three identical copies of gm_live.yml (.github/workflows/,
    tools/gm_live/gm_live.yml.draft, tools/gm_live/workflows/gm_live.yml.d4) and of gm_week.yml, commit with "[skip
    actions]", full suite ALL TESTS PASSED on that tree; first live run under D6 appended.
12. Deadlines: none binding for safety (the fallback is in force and M follows the published decisions). To avoid any
    fallback decision, switch-on before the monthly run of 2027-03-04 (it publishes decision 2027-02, the first under
    the fallback); switch-on before the run of 2027-01-04 gives M = 2026-12.
13. Running count of rule changes made after a result (7.14 item 6 (d)): this entry adds one at registration (the window
    clause of 7.10 item 2 changed for (c) after its "no overlap" result): 13 -> 14 if no other counted entry is
    registered before it, otherwise the count stated by the counted entry registered just before it plus one; and one
    more at switch-on (the definition clause). The registration commit and the switch-on commit each state the number and
    update the sentence in gm_site/web/record.html.
RESULT paragraphs, each appended below in this order, each printing: R1 build (commits, tool versions, sha256 of the
changed files, test counts) and code check (file, verdict, corrections applied); R2 the check run (everything of item 6,
the verdict, the count); R3 the user's answer word for word with the date (only after a PASS); R4 the dry run (M,
settled months, D5 table, published rows changed: must be none) and the switch-on (commit, M, the count, the first live
run's id and statuses).
REGISTERED 2026-12-22 (this commit): running count of rule changes made after a result 13 -> 14 (no other counted entry was
registered before it); gm_site/web/record.html states 14.
RESULT R1 (2026-12-27, build and code check). Build adaa1a8, 574054d (gm_d6-1.0.0; note
docs/research/global_macro/d6_build/BUILD_D6.md). Code check checks/CHECK_D6_CODE.md (e650652): APPROVED WITH
CORRECTIONS, M1 (a Bank workbook that cannot be read is a source failure, not a code fault), M2 (the one run's verdict
kept per run id on gm-d2-check without force-push; re-runs and further runs refused before any download), M3 (--d6
without --dry-run refused while the splice month is unset), S1-S7. Corrections dbf570f, 4828b4e: gm_d6_check-1.1.0,
gm_d6-1.0.1, gm_d2_check-5.1.0; tests/gm_d6_smoke.py 77 checks, GM D6 SMOKE PASSED; tests/gm_d2_smoke.py 12 checks
unchanged. Recheck 2dbf69f: APPROVED FOR THE CHECK RUN, no MUST open (10 of 10 new planted defects caught). sha256 of the
changed files on the run's tree: tools/gm_live/d6.py ca0d3ac8...e58e8a6b, tools/gm_d2_check/d6_check.py
15c79e81...5dc377d7, d2_check.py c38b3e9f...1fbf49f5, tools/gm_live/record.py d700eeb1...7c74bf8d, week.py
4ac3a988...17482cff, sources.py df36be9f...9f38d419 (unchanged by the corrections), .github/workflows/gm_d2_check.yml
808aebd5...65255ea4 (= tools/gm_d2_check/gm_d2_check.yml), tests/gm_d6_smoke.py 19744cc2...3aa2a1c6. gm/ unchanged; the
six live workflow copies and gm_live_d4_dry.yml unchanged; SPLICE_M unset (not switched on). Open before switch-on: the
full suite line of BUILD_D6.md 10.5.
(Added 2026-12-27, later: the builder's full suite on the corrected tree 4828b4e finished, BUILD_D6.md 10.5, commit
3918dbe: 1,357 ok, 2 failed = the two known cache-dependent checks, gm_store_smoke T2 and gm_sources_smoke T9.)
RESULT R2 (2026-12-27, the one check run, item 5). Run 52156716445, attempt 1, started by hand 2026-12-27 19:03 UTC on
commit 2dbf69f105c4, tools gm_d6_check-1.1.0 + gm_d6-1.0.1, run month 2026-12; result on branch gm-d2-check, folder
d6/52156716445_1/ (commit fa5f2da; status.md, result.json, cand_gb_ois3m.csv, check_outcome.txt, commit.txt). Run
classification: completed, no code fault; earlier runs of mode d6: none. Reference IR3TIB01GBM156N from branch
macro-data-pin-264d0a2, commit 264d0a2cc2f7, last month 2026-01. Candidate: Bank of England OIS (SONIA) spot curve,
short end, 3 months, month-end; archive workbooks 2016-2024 (108 days) and 2025-present (23 days), latest file read
(2026-12, last observation 2026-12-17); 132 months 2016-01..2026-12; available: yes. Check (candidate minus reference,
% a year, pass mark 0.25 on both gates): window 121 of 121 months; GATE 2016-01..2026-01 mean absolute difference
0.096235 (largest 0.580649 in 2020-04, mean signed -0.078380); GATE 2022-01..2026-01 49 of 49 months, 0.069895 (largest
0.282402 in 2022-09, mean signed -0.043859); reported 2016-2019 0.123931, 2020-2021 0.094623. Old beside new: the third
attempt's rule (overlap up to 2010-12) = 0 months, listed, fallback in force; this entry's rule = PASS. After 2026-01
the candidate runs 3.545102 (2026-02) to 4.196499 (2026-11) and 4.081968 (2026-12, to 17 Dec) beside the carried
3.710000. VERDICT: PASS. Consequence (item 7): the user is asked again with these numbers; nothing changes before her
yes; the fallback stays in force meanwhile. Running count 14 (one more only at switch-on).
RESULT R3 (the user's answer, item 8). The lead put the question to her twice on 2026-12-27 (UTC), each time as the
last paragraph of a message that gave R2's numbers: "Do you want me to adopt the Bank of England 3-month rate as the UK
3-month rate in the live strategy record?" Her next message, 2026-12-27 her local date (received 2026-12-28 about 05:00
UTC), word for word: "ok continue, let me know what's the latest on being able to use data to interlink and make
educated guess about how the market will look like in 6-12 months". THE LEAD'S READING, not a referee's: "ok" answers
the question and is her yes. She is told of this reading in the same reply and that a word from her before the first
live run under D6 (2027-01-04) takes the switch-on back with nothing on the record changed.
(Added 2026-12-28, later: the switch-on was prepared (dry run 52231609697 and a comparison run without --d6: D6 changes
no published row; commit 9b97849 on branch agents/d6-switch-on-prepared) but NOT pushed to main: her words were not
taken as a clear enough yes. She is asked again in plain words; D6 stays off and the fallback in force until she
answers. Running count stays 14.)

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
NOTE 2026-12-27 (session lead; names only, no definition changes, not counted): the independent code check
(checks/CHECK_RISK2_CODE.md, 537b1d3: APPROVED WITH CORRECTIONS, M1 gate (a) must demand difference 0, M2 the trial log
is checked before any input is built) was applied under NEW job names because the job content changed: wherever this
entry or its addendum says gm_risk2_gate_a_v1 / gm_risk2_v1, the jobs queued are tools/bbgq/jobs/gm_risk2_gate_a_v2.py
(sha256 2f628e64...6474eac5) and tools/bbgq/jobs/gm_risk2_v2.py (ecabee5e...b9900d56); the v1 files stay in the
repository unchanged and are never queued. Recheck c38754b: APPROVED, no MUST (the 22 reproduction figures, RETURN, the
risk checks, consequences 8d-8g, config hash 3c0890a465, risk.py and run.py unchanged). The GATE R path is unchanged.
RESULT (a) build (2026-12-21 to 2026-12-27). Commits a8703bd, bb28ee7 (first build with the addendum's C1-C3) and,
after the code check, 248a5ab, 84ba644 (note risk2_run/BUILD_RISK2_CORRECTIONS.md). New files: tools/gm_risk/risk2.py
(risk2 1.0.0), inputs2.py (1.0.1), build_risk2_job.py, PC jobs tools/bbgq/jobs/gm_risk2_gate_a_v2.py (sha256
2f628e64...6474eac5) and gm_risk2_v2.py (ecabee5e...b9900d56), tests/gm_risk2_smoke.py. risk.py 5b99b67f...e0b5 and
run.py 51ca76ce...f5c0 unchanged; RISK2 config hash 3c0890a465. Gates of item 2: (a) by PC job gm_risk2_gate_a_v2
(report tools/bbgq/results/gm_risk2_gate_a_v2.txt, fb67749, committed before the deciding job was queued): 24 of 24
reference items at difference 0 with the wrappers installed and the keys off, wrapped = unwrapped in 24 of 24, input
check exact 222 / converted by record 17, trial-log preflight PASS -> GATE (a) PASS; (b) truncation on the restored
cache 8 of 8 cut dates, 0 differing stages; (c) tests/gm_risk2_smoke.py 139 passed, 0 failed (--full 152 passed), the
full suite with no failure except the named cache-dependent ones (gm_sources_smoke T6 without a cache; T9 and
gm_store_smoke T2 on the restored cache).
RESULT (b) code check. checks/CHECK_RISK2_CODE.md (537b1d3): APPROVED WITH CORRECTIONS; MUST M1 (gate (a) passes only
at difference 0 and nothing missing), M2 (lib\gm\trials.csv present with the freeze digest before any input is built),
SHOULD S1-S9; all applied in 248a5ab, none declined. Planted defects: 19 code defects, 16 caught by the builder's
smoke and 3 by the checker's recomputation (hence S4). RECHECK (c38754b): APPROVED, no MUST, 7 of 7 new plants caught.
RESULT (c) PC run (2026-12-27; one run). Job gm_risk2_v2, started 2026-12-27 18:55:55 UTC, 398 s; report
tools/bbgq/results/gm_risk2_v2.txt (ceaa958). Platform: python 3.15.0, numpy 2.5.4, pandas 3.1.1, scipy 1.18.1; first
risk run (2026-12-10): not recorded; engine_ref.json's versions as printed in the report. Input check (addendum form):
(a)-(g) PASS, zip sha256 95a201dd...bc518343, 239 files = exact 222 + converted by record 17, not listed 0, missing 0;
store copies equal 239 of 239; input record digest 90a5a44f...5bd3e4e9 equal in both reports. gm code (21 files) vs
freeze record: IDENTICAL; vs engine_ref.json: IDENTICAL. REPRODUCTION GATE PASS, 23 of 23 (the report's table prints
each 2026-12-10 figure beside the reproduced one, all PASS: era Sharpes incumbent 1.219 / 1.578, gm-3.0.0-risk 1.113 /
1.401, F1 alone 1.211 / 1.510, F3 alone 1.256 / 1.567; (i) -0.09893 / -0.04490; (ii) 0.2000 / 0.2619 and 0.0778 /
0.0079; (iii) 0.10946 / 0.09541; RETURN n 432, dSR -0.1457, lb95 -0.2634, p 0.9574; 1975-2010 Sharpe 1.429 / 1.284;
the 2011-2026 csv 189 months, largest difference 5.0e-11). DESIGN BLOCK, incumbent beside RISK2: (i) largest
single-market loss -0.09893 / -0.04508: HOLDS; (ii) share of months cut by the 5x limit 1975-1989 0.2000 (36 of 180) /
0.0333 (6 of 180), 1990-2010 0.2619 (66 of 252) / 0.0198 (5 of 252): HOLDS; (iii) cost per unit of risk 0.10946 /
0.10340: HOLDS; RETURN n 432, dSR -0.0440, lb95 -0.1184, p 0.8144: DOES NOT HOLD (the rule: identical, or lb95 above
-0.10). DECISION: RISK HOLDS, RETURN FAILS -> CONSEQUENCE 8e. Reported, no gate, old beside new (net, 1975-1989 /
1990-2010 Sharpe): incumbent 1.219 / 1.578; gm-3.0.0-risk 1.113 / 1.401; F1 alone 1.211 / 1.510; F3 alone 1.256 /
1.567; RISK2 1.228 / 1.494 (return 12.89% / 16.12% a year, volatility 10.50% / 10.79%, worst month -17.85% / -6.19%,
worst fall -17.9% / -12.7%). 2011-01..2026-09, described only (the holdout is spent): incumbent 2.70%/yr at 7.22%,
Sharpe 0.373, worst month -5.96%, worst fall -16.1%, limit binding 123 of 189 months, cost 1.244%/yr; gm-3.0.0-risk
0.315; F1 alone 0.381; F3 alone 0.346; RISK2 3.51%/yr at 10.38%, Sharpe 0.338, worst month -8.21%, worst fall -20.4%,
limit binding 24 of 189, cost 1.675%/yr. GATE R reference:
docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv, sha256
40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036 (189 months). Trial rows: the two printed lines
(risk:risk2:design and risk:risk2:2011-2026, family 'risk', config 3c0890a465) appended verbatim to gm/trials.csv
(ceaa958); the second row holds 1990-2010 statistics of the seal=None run, which differs from the sealed run only in
December 2010 (1.495 beside 1.494: the registered row form); book / pod digest 6c3d104ee2c7e3a2 (103 rows) before and
after: UNCHANGED. Running count of rule changes made after a result: 13 at this entry (the repository's count is 14
since D6; this result adds none). IN PLAIN WORDS: the second version of the risk rules does what it was built to do
(the single largest loss from one market is about half, and the borrowing limit cuts positions in 2-3% of months
instead of 20-26%; these two are checks that the rules work as built, not evidence of an edge), but on 1975-2010 it
earned a little less per unit of risk than the main book: the measured difference is -0.044 (Sharpe 1.429 against
about 1.385), and only the cautious lower bound of that difference, -0.118, is past the -0.10 we allow. By the rule
fixed beforehand it therefore becomes a shadow line, shown beside the main book, never called tested. It does not
show better risk in 2011-2026: its worst month, worst fall and costs were all larger there, at a higher volatility.
RESULT (d) run check. checks/CHECK_RISK2_RUN.md (46aaf55; job review aac5f03): THE RUN STANDS, WITH CORRECTIONS. MUST 1
(the deciding numbers recomputed with independent measure code on the PC): PC job gm_risk2_recheck_v1 (sha256
18bc4521...8760cf028; built by an agent that neither built nor ran gm_risk2_v2; reviewed by the run checker: may be
queued as it is), ran 2026-12-27, 213 s, report tools/bbgq/results/gm_risk2_recheck_v1.txt: figures PASS 38 of 38
(MUST 1's own 26 of 26: (i) with its five largest, (ii) both eras, (iii), the plain Sharpe difference, n / dSR / lb95
/ p for incumbent and RISK2), GATE R csv PASS (189 months, largest difference 5.0e-11), method checks PASS 6 of 6,
nothing written, last line AGREES -> MUST 1 met, 8e applies. MUST 2 (wording: the point estimate is -0.044 and only
the bound passes the margin; (i) and (ii) are implementation checks; no claim of better risk): kept in the plain
words above and in the message to the user. The checker also recomputed the 2011-2026 lines from the committed csv
(3.51%, 10.38%, 0.338, -8.21%, -20.4%) and re-derived the decision from the printed measures: 8e. Next: (e) the label
on the site and (f) the live line, built after this paragraph (item 9).
RESULT (e) consequence applied, the label on the site (gm_site-6.1.1; switch-on commit 22142ea5, 2026-12-29 UTC). On the
book page, directly after the block of the line 'risk' and only when that block is shown, a block headed "Risk rules,
second version (shadow line)" with label B word for word: "Shadow line. A second version of the risk rules, without the
cost limit. On 1975-2010 it earned less per unit of risk than the main book, by more than the 0.10 we allow. We picked
it in December 2026 after seeing how the first version and each of its three rules did on old data. Not tested." After
the label, in the form of REFEREE_RISK2_LIVE.md M6: "What the label means: the measured difference in return per unit
of risk was -0.044; our rule asks for the cautious lower bound of that difference to stay above -0.10, and it was
-0.118. Its two risk checks (a smaller largest loss from any one market, fewer months cut by the borrowing limit) only
show that the rules work as built; they are not evidence." Then item 9's sentence word for word ("The frozen book above
stays the book of record. This line and the one above count as two tries whenever their live months are judged."), its
last month, the change since its first live month (2027-01), and its worst month and worst fall beside the frozen
book's over the same months from 2011-01. No 1975-2010 months, series or statistics, no planning figure, health band or
estimate between month-ends. The block appears on the site once the ledger holds rows of the line (first monthly run
after this commit: 2027-01-04).
RESULT (f) live line (2026-12-28 / 29 UTC). BUILD: Opus builder, two rounds, commits 9220dbf..af1eeb8 on main through the
switch-on merge (branches agents/risk2_live, agents/risk2_live2; note docs/research/global_macro/risk2_live/
BUILD_RISK2_LIVE.md): tools/gm_live/record.py gm_live-2.3.1 (D4 2.4.2-d4, D5 2.5.3-d4, D6 2.6.2-d4; D6 stays off),
sources.py gm_sources-1.0.4 (engine lines "book, base, trend, carry, econ, value, risk, risk2"; prints running count
14), gm_site-6.1.1; tools/gm_risk/risk.py 5b99b67f...e0b5 and run.py 51ca76ce...f5c0 unchanged; RISK2 config hash
3c0890a465 checked before each run; no file under gm/ or .github/ changed. ELEVEN LINES BIT-IDENTICAL: on invented data
(tests/gm_record_risk2_smoke.py, 45 checks); on the cache restored from macro-data-pin-264d0a2
(tests/gm_record_risk_identity.py --risk2: six engine runs and 'risk' identical in every key, GATE R of 'risk2' PASS,
189 months); on the runner's live downloads, dry run 52367698723 (branch with 'risk2') beside dry run 52371086474 (main
without it), the same evening: positions gate identical, positions table identical, returns identical except the two
added 'risk2' rows, the 'risk' section identical. CODE CHECK docs/research/weakness_check/checks/
CHECK_RISK2_LIVE_CODE.md (1dc07ec; recheck 4a15588): first check APPROVED WITH CORRECTIONS (34 planted faults, 25
caught), recheck of round 2 APPROVED, no MUST (20 planted, 17 caught; the three misses are gaps in the PC job's own
tests). Its MUST 1 (the full suite and the "not run" form) closed by the referee's Q1 with M1-M5; MUST 2 (dry run in the
registered form before the merge) by M7; SHOULD 1-6 closed in round 2. REFEREE docs/research/weakness_check/checks/
REFEREE_RISK2_LIVE.md (d96915d): merge = switch-on allowed after M1-M8; not counted; no user's yes needed. M1-M2: the
frozen-store checks have three states (store absent -> NOT RUN, counted apart; present and correct -> the old
assertion; present but wrong -> FAIL). M3, PC JOB gm_frozen_checks_v1 (sha256 5b37a00321ec0f3b47bfd5f3a7970d6a2fd166b
2f35c9432ec14cfc0c92c8276; payload = the final tree's files; read back identical before queuing), 2026-12-28 17:00 PC
time, 1,455 s, report tools/bbgq/results/gm_frozen_checks_v1.txt (sha256 5bcd62e4...0903468c): "INPUT CHECK frozen
store CORRECT | exact 222, converted by record 17, differ 0, missing 0 (of 239; 222 / 17 expected)"; "PASS T2 gate on
the frozen inputs read through the store: largest difference 0.0000 in every rule, PASS"; "PASS T6 local holidays:
complete once the source has passed the next month's first NYSE day ..."; "PASS T9 map: the markets whose return R or
next-day return R1 change in 2026-08 lie in the map ..."; "COUNTS checks 7, passed 7, failed 0, not run 0"; "VERDICT
PASS"; temporary folder removed. M4, CLOUD FULL SUITE on the final tree 4a15588 (= main a786ff2 + the build; main did
not move before the merge), word for word: no cache "ALL TESTS PASSED (3 checks not run: need the frozen input store)"
(not run: gm_store_smoke T2, gm_sources_smoke T6 real files, T9); restored cache "ALL TESTS PASSED (2 checks not run:
need the frozen input store)" (not run: T2, T9). Item 9's 'full suite ALL TESTS PASSED' is met by the cloud suite (M4)
together with the PC run of the store-bound checks (M3); referee REFEREE_RISK2_LIVE.md Q1. This reading covers item 9
of this entry only. M7, DRY RUN 52412875981 (2026-12-29 00:15 UTC, branch agents/risk2_live_dry3 = the final tree with
gm_live_d4_dry.yml byte-identical to a70d124~1's file, --store --d5 --dry-run): Result PASS, positions gate PASS;
GATE R of 'risk2': months 189, missing 0, correlation 0.99598, largest difference 0.01316, mean difference 0.00192,
PASS; rows that would be added 2 (the 'risk2' rows of 2026-10 and 2026-11, "before the rules were written"), restated
6 (the six engine rows of earning month 2026-11 that every run since 2026-12-28 would restate, with or without this
line: D6 entry R3's note); prints running count 14; nothing pushed to gm-live-record, gm-live-status or
gm-price-store. Earlier rehearsals of the same code path with the same figures: 52375727441 (before round 2),
52393365641. Status copies: docs/research/global_macro/risk2_live/dry_runs/. M8, SWITCH-ON COMMIT 22142ea5 (merge,
"[skip actions]"; no file under .github/workflows, tools/gm_live/*.yml.draft or tools/gm_live/workflows changed: the
line runs by default; `--no-risk2` leaves it out). M9 done in the build (count 14). M10 stands: no --d6 in gm_live.yml
until the D6 switch-on's own dry run shows the 'risk2' section (tests/gm_d6_smoke.py now tests that path). First live
month 2027-01; first live run: the run of 2027-01-04 records the line's rows "before the rules were written" and its
GATE R; its id and figures are appended here. RUNNING COUNT of rule changes made after a result: 14 (13 at this entry,
item 12). IN PLAIN WORDS: the second trial version of the risk rules now runs beside the main book as a shadow line. It
is labelled as untested and as having earned less on old data, the main book stays the book of record, and adding the
line changed none of the other eleven lines' figures.

## data: D5, a month counts as verified only when every daily source it reads has passed it (proposed 2026-12-12 by the session lead; reviewed and corrected by the referee, docs/research/weakness_check/checks/REFEREE_D5_DAILY_SOURCES.md; registered BEFORE any code; NOT IN FORCE until the checks of its last item pass)
Why. The first run under D4 (48972661428) found that in the downloads of 3 and 7 December 2026 the Fed's daily
exchange-rate files (H.10, gm.panel.DEX, the first source of gm/panel.py fx_usd_value) ended on 2026-11-23. gm/panel.py
takes a month's value as the last observation dated in that month that a file holds on the day of the run, so
November's currency returns, and those of the currency-hedged stock markets, were the returns to 23 November, and
were recorded "official" for Carry (-0.65%, full month -0.08%) and Value (+0.10%, full month +0.59%) with no flag
(read-only run 48975093918: BRL, MXN, KRW, CAD, JPY recorded returns equal the returns to the 23 November values
within the ledger's rounding). The referee found the same class of fault in two more places: (1) the lines earn the
next-day form (gm/execution.py k1_returns): a month's return also uses each market's daily price on the first NYSE
day of the next month, and without it the engine falls back silently to the month-end form (frozen inputs, August
2026, Fed files complete to 31 August but nothing on 1 September: Carry -0.70 point, Value +0.45, book -0.16); (2) when
a fetch fails, the workflow keeps the copy restored from branch macro-data (264d0a2, 2026-11-01): Fed files to
2026-10-23, DGS10 to 2026-10-28, Yahoo daily files to 2026-10-30. Rows recorded so far are not affected: 2026-10 and
2026-11 were restated on 2026-12-12 from files that reach December. No rule, weight, threshold, market, label,
verdict or number of the frozen record changes; gm/ files are not edited (everything runs in tools/gm_live).
1. Scope = the DAILY SERIES the engine reads, listed by code from gm/panel.py's and gm/daily.py's own tables:
   (a) the 17 Fed H.10 files of gm.panel.DEX; (b) DGS2, DGS5, DGS10, DGS30, DFII10, T10YIE; (c) ten central-bank
   series as gm.daily.cb_daily(cc, n) reads them: DE 2 and 10 (cb_de_2y.csv, cb_de_10y.csv), JP 2 and 10
   (cb_jp_jgb_all.csv and cb_jp_jgb_recent.csv together), GB 5 and 10 (cb_gb_yields.csv), CA 2 and 10
   (cb_ca_yields.csv), AU 2 and 10 (cb_au_f2_hist.xls and cb_au_f2.csv together); (d) the 16 EIA files
   eia_{cl,ng,ho,rb}{1,2,3,4}.xls; (e) the 30 Yahoo daily files D_<symbol>.csv of gm.daily EQ_DAILY and CM_DAILY;
   (f) every stooq file S_<name>.csv that gm/panel.py asks for, when it exists (none today: stooq is switched off).
   Not in scope: monthly files (at most 3 observations dated in any calendar month), among them the 78 Yahoo monthly
   files (data entry D4), cb_de_10y_m.csv, cb_de_2y_m.csv, cb_ca_yields_legacy.csv, the FRED/OECD/BIS monthly files,
   French, AQR, World Bank, the manual MSCI file and the OECD SDMX files; and the card rule input files
   (card_inputs.FILES), which enter decisions only and keep their own staleness flag (strategy record item 9).
2. Calendar: NYSE days = the ^GSPC daily dates, as now. f(m) = the first NYSE day of month m.
3. A series is COMPLETE for earning month t when it holds an observation dated on or after f(t+1); otherwise it is
   EARLY for t. (This covers the month-end value of t and the next-day price on f(t+1); a local holiday at month end
   resolves when the source has passed it; no cutoff and no tolerance.) An EARLY series is STALE when its last
   observation is more than 14 calendar days before the run date.
4. Dead list: the 16 EIA files, last observation 2024-04-05 (they also end there on branch macro-data, and the live
   energy returns equal the frozen ones). A dead series is ignored while its last observation is that date. If it
   shows a later one, the markets it feeds (item 5) are held with the reason "dead source revived: <file>" and a
   health flag (id dead_source, level on); taking it back into the engine needs its own entry. A series not on this
   list that stops is EARLY in every later month until an entry deals with it.
5. Markets per series (a fixed table built by code; a superset, no "winning source" logic): Fed currency c -> the
   currency market of c (gm.panel.FXM) and every stock market quoted in c (gm.panel.EQUITY); DGSn -> bd_us_<n>y, DGS2
   and DGS10 also sp_us_2s10s, DGS10 also sp_us_breakeven10; DFII10, T10YIE -> sp_us_breakeven10; central-bank series
   (cc, n) -> the BONDS market (cc, 10) for n = 10 and the SHORT market (cc, n), DE also sp_de_2s10s; EIA root -> its
   gm.panel.EIA_ROOT market; Yahoo daily symbol -> its EQ_DAILY / CM_DAILY market; stooq file -> the markets of
   gm.panel's tables that read it (STQ_Y, STQ_FX by currency as for the Fed, EQUITY index fallbacks, COMMOD).
6. Effect, in tools/gm_live/record.py only, for every line that earns engine returns (book, base, trend, carry, econ,
   value, risk, c2r1, c3r2, c4r1, c4r5) and every live earning month t of the run:
   (a) the line is "held, not verified" when it held into t (position decided at t-1 not zero, the test of
       held_without_return, card positions included) a market of an EARLY series;
   (b) every engine line (book, base, trend, carry, econ, value, risk) is held when an EARLY series has no observation
       dated on or after f(t) (the positions of t-1 that earn t were set without it);
   (c) reason text, added to the line's other reasons: "daily source not complete for <t> (needs data dated <f(t+1)>
       or later): <series names, sorted, comma-separated>" and for (b) "; the decision of <t-1> was made before
       <series names> reached <f(t)>". No date of the day in the text, so the same early state gives the same text;
   (d) it is a month-level reason, but under amendment A1 an official row whose value has not moved beyond the
       restatement tolerance stays official whatever D5 says (as with the two gates);
   (e) when f(t+1) is not in the ^GSPC dates the existing reason "holding cut at the month-end" applies alone;
   (f) S&P 500 and cash keep their rules. Later runs restate by the existing rules (A1, A2); old rows are kept.
7. Decision and positions: unchanged (decision month rule, D4's settled-month rule, COVER, the positions gate). When
   any series is EARLY for the decision month, the health flag early_source (line all; level "waiting" when no
   EARLY series is STALE, "on" otherwise) names each EARLY series with its last observation date, the lines and
   months held, and says that the decision just published used these series and is restated when they are complete.
8. Data entry D4, item 5, changed in one point: a kind F month whose value comes from the daily file D_<symbol>.csv
   is appended to the store only when that daily file is COMPLETE for the month (item 3); until then the month is used
   in the run, not stored, and named open in the status. Nothing else in D4 changes; no stored value changes. Rows
   written with D5 keep a tool string ending in "-d4" (D4 item 8 reads that suffix).
9. Reported every run (status.md and the run's d4/ report folder): the D5 table (series, file(s), last observation,
   f(t+1) of each live month, COMPLETE / EARLY / STALE / dead, markets) and, per line and live month, the status with
   and without D5 (old beside new; D5 changes statuses, never a value).
10. Not changed: every file under gm/; the frozen record and its inputs (the frozen record's April 2024 energy returns,
    which end on 5 April because the EIA files stop there, stay as they are: locked, spent months); both gates and
    their thresholds; D3; D4 except item 8 here; the weekly estimate (its figures are estimates); the card lines'
    decisions; every verdict, pass mark and locked data set.
11. Known effects, accepted: on the run of the 4th the Fed's weekly file rarely reaches the new month's first trading
    day, so the engine lines will usually be held on the 4th and official on the 10th. December 2026: f(2027-01) =
    2027-01-04 and the Fed's week of 4-8 January appears on 2027-01-11, so the scheduled runs of 4 and 10 January
    cannot verify December; a monthly run started by hand on or after 2027-01-12 can, otherwise the run of 2027-02-04.
12. Old beside new at registration: (a) the months on record (2026-10, 2026-11) are complete under D5 with today's
    files: no status changes, to be shown by the dry run of item 14 (c); (b) test world with the Fed files cut at
    2026-11-23 (as on 7 December): the engine lines held for 2026-11, Carry and Value included; the card lines, S&P
    500 and cash official; (c) test world with the Fed files complete to 2026-11-30 but nothing on 2026-12-01: the
    same holds (the proposed cutoff would have passed it). The downloads of 7 December were not kept, so that run
    itself cannot be repeated.
13. Running count of rule changes after a result (7.14 item 6 (d)): 12 (11 + this entry; item 8 is part of the same
    rule and was written before any affected result). No deciding verdict, pass mark or locked data changes (only
    statuses and the timing of a store append), so the user's yes is not required; the user is told in plain words.
14. Before switch-on, in this order: (a) code by an Opus builder that neither proposed nor refereed D5, in tools/gm_live
    only, with tests T1-T15 of the referee's review section 5 (tests/run_tests.py ALL TESTS PASSED, including
    tests/gm_store_smoke.py and tests/gm_record_smoke.py); (b) an independent code check by an agent that neither
    proposed, refereed nor built it; (c) a dry run on the runner that writes nothing (`gh workflow run
    gm_live_d4_dry.yml --ref main`, read origin/gm-live-dry:status.md), result appended below this entry; (d) switch on
    before the scheduled run of 2027-01-04 (if the workflows need no change, switching on = merging the code after (a)-
    (c); any workflow change goes to all three copies of each workflow, with "[skip actions]").

RESULT of item 14 (a) (build, commit 5977709, 2026-12-12 15:30 UTC; Opus builder that neither proposed nor refereed
D5): code in tools/gm_live only. tools/gm_live/sources.py (gm_sources-1.0.0): the series list of item 1 built from
gm/panel.py's and gm/daily.py's own tables (79 series: 17 Fed, 6 Treasury, 10 central-bank, 16 EIA, 30 Yahoo daily),
items 2-4 (COMPLETE / EARLY / STALE / dead), the market map of item 5, the reasons of item 6, the flags of item 7, the
table of item 9. tools/gm_live/record.py: a switch `--d5` that needs `--store` (gm_live-2.5.0-d4); tools/gm_live/
store.py takes the arguments of item 8 only when record passes `--d5` (gm_store-1.0.1 unchanged). Without `--d5`
every output is byte for byte that of 004a471. Tests T1-T15 in tests/gm_sources_smoke.py (in tests/run_tests.py);
the builder's full suite ALL TESTS PASSED. The dry-run workflow gm_live_d4_dry.yml carries `--d5`; gm_live.yml was not
changed. So D5 sat behind a switch and switching on is a workflow change (item 14 (d), second case). Rehearsal from
the real ledgers and store with invented later months: docs/research/global_macro/live_gate_2026-12-11/d4_build/
REHEARSAL_D5_2026-12-12.md.

RESULT of item 14 (b) (docs/research/weakness_check/checks/CHECK_D5_CODE.md, commit 6e23bf1; an agent that neither
proposed, refereed nor built D5): independent code check of 5977709 APPROVED WITH CORRECTIONS. Verified: D5 off =
004a471 byte for byte in 7 pairs of runs (gate PASS and gate FAIL worlds, plain / --store / --store --dry-run, and a
world with the Fed files cut at 2026-11-23); D5 on changes statuses, reasons and flags only in five worlds (a stale
central-bank file, a gate FAIL, the Fed files cut at 2026-11-23, the Treasury files cut at 2026-11-23, the copy
restored from macro-data after failed fetches): no return, ledger row, position or store value moved, S&P 500 and
cash stayed official, a dry run wrote nothing, `--d5` without `--store` is refused; items 1-10 one by one (79
series; f(2027-01) = 2027-01-04; in a January world the runs of 2027-01-04 and 2027-01-10 wait and the run of
2027-01-12 verifies December, as item 11 says); 10 of 12 planted defects caught by the tests. MUST M1: with `--d5`
the report still printed the running count 11 (item 13 says 12). SHOULD S1: the early_source flag said "recorded as
held" also when no row was held (rows that stay official under 6 (d); a gate FAIL that records nothing); S2 and S4:
no test for "a missing or empty daily file is EARLY" and none guarding the months the store's invariant skips (the
two planted defects not caught); S3: see the note below. Corrections in 15cdc93 (gm_live-2.5.1-d4,
gm_sources-1.0.1; tests C-M1, C-S1a-c, C-S2, C-S3, C-S4; the path without `--d5` still byte-identical to 004a471
and still prints 11).
RECHECK of 15cdc93 (same file, commit b1b7954): APPROVED WITH CORRECTIONS, no MUST. M1, S2, S3, S4 closed; D5 off =
004a471 in 6 pairs of runs; D5 on = 5977709 in five worlds apart from the count, the version strings and the flag's
text; 8 of 9 new planted defects caught. SHOULD R1: after a positions-gate FAIL the flag always said "no result is
held", although results held by an earlier run can still stand on the record; R2: no test read the `held=` that
record.run passes (the defect not caught). Second corrections in 3ca4f80 (gm_live-2.5.2-d4, gm_sources-1.0.2; tests
C-R1a, C-R2): after a gate FAIL the flag says that the run recorded nothing and published no new positions, and lists
the results the record still holds for late daily data, read from the record itself (newest row held, reason opening
"daily source not complete for <that month>"); a run that records is unchanged.
SECOND RECHECK of 3ca4f80 (same file, commit 511969f): APPROVED, no MUST and no SHOULD. R1 and R2 closed: the
checker's own gate-FAIL run on the real ledger with four planted rows lists exactly the results held for late daily
data, each under its own month, and writes nothing; of 10 newly planted defects 9 change behaviour and all 9 are
caught (the defect of R2 by C-R2). With `--d5` every output equals that of 15cdc93 apart from the version strings
and, in the gate-FAIL world, the flag's new sentence; the reason texts in returns.csv are byte for byte the same;
without `--d5` the output is that of 004a471 in 6 pairs of runs; the count prints 12 with `--d5`, 11 without. Three
notes, no change needed: a result held only for "dead source revived" is not in the gate-FAIL list (the dead_source
flag names its markets); the early_source flag exists only while a series is EARLY for the decision month (item 7),
so a gate FAIL after every series has caught up lists nothing (the rows stay on the record with their reasons); the
list can name months other than the decision month.

NOTE on item 8 (the check's S3; the text of item 8 is not changed): item 8 holds back only a month whose value comes
from a daily file that is not yet complete. A later month of the same file whose value comes from the monthly bar
(D4 item 5: the daily file holds no close in that month) is appended once settled, so the store can hold month t+1
of a file while month t waits (test C-S3: months 2026-10 and 2026-12 stored, 2026-11 appended by the next run with
the completed daily file). No stored value changes and none is lost; the waiting month is used in the run from the
download of the day, as item 8 says, is named open in every status (health flag price_store_open) and closes only
when the daily file catches up. Under item 6 the lines that held the market are "held, not verified" meanwhile, so
no official result rests on a price that is not in the store. The checker read the store code for this case (the
re-scaling of the monthly files uses those files only; the futures are read month by month; the weekly estimate reads
the store without writing; appends are written in month order and checked append-only) and accepts it as a property
of item 8 as registered.

NOTE on item 3 (lead, recorded with the switch-on; no rule changes): a bar dated on the day of the run counts as an
observation. A scheduled run can fall on f(t+1) itself only when a month's first NYSE day is the 4th (for t =
2026-12..2031-11: January 2027 and September 2029), and it starts at 22:17 UTC or later, after the NYSE close, so a
Yahoo daily file can already hold that day. By their publication calendars the Fed's weekly file and the Treasury's
next-business-day series do not hold f(t+1) on that day, so every line that held a currency, a stock market quoted in
a foreign currency or a Treasury market is held under 6 (a) (in practice every engine line) whatever the Yahoo files
show; a result that is official on such a day and later moves is restated by the existing rules (A1, A2).

NOTES on wording, left as they are (the recheck's R4 and R6; no rule, status or value depends on them): (i) in a dry
run the flag's sentence "The positions just published ..." appears although a dry run publishes nothing; it reaches
branch gm-live-dry only; (ii) when two live months are held, both are listed under the sentence that names the later
month's date.

RESULT of item 14 (c) (run 49045493862, workflow gm_live_d4_dry.yml with `--d5`, 2026-12-13 00:40 UTC, code at
511969f = gm_live-2.5.2-d4 / gm_sources-1.0.2 / gm_store-1.0.1; nothing written; copy in
docs/research/global_macro/live_gate_2026-12-11/d5_dry_run_49045493862/): Result PASS. Store read at 624f2ac.
Deciding gate PASS (book largest difference 0.0016, no cell over 0.002, correlation 0.99586); the method before D4
FAIL (book and Trend 18 cells over 0.002; reported only). Decision month 2026-11; live months 2026-10 (needs data
dated 2026-11-02 or later) and 2026-11 (needs 2026-12-01). D5 table: all 63 live series COMPLETE for both months
(last dates: the Fed's 17 files 2026-12-04, the Treasury series 2026-12-10 and 2026-12-11, the central banks
2026-12-09 to 2026-12-11, the 30 Yahoo daily files 2026-12-11); the 16 EIA files dead (2024-04-05). Old beside new
(item 12 (a)): status without D5 / with D5 = official / official for each of the 11 lines in both months; D5 reasons
0; no early_source and no dead_source flag. Returns rows that would be added 0, restated 0; values to store 0; no
futures month waiting under item 8. The running count printed is 12.
An earlier rehearsal of the same workflow on the code as first built (run 49008003255, 2026-12-12 18:23 UTC,
gm_live-2.5.0-d4, before the corrections; copy in .../d5_dry_run_49008003255_preview/) gave the same report, line for
line, apart from the run time, the version strings, the hashes of the downloads and the count, which it printed as 11
(the check's M1, seen on the runner).

SWITCHED ON 2026-12-13 (this commit): `--d5` added to the record line of .github/workflows/gm_live.yml and of its two
copies tools/gm_live/gm_live.yml.draft and tools/gm_live/workflows/gm_live.yml.d4 (three identical copies; header
lines reworded). gm_week.yml is not changed (the weekly estimate is outside D5, item 10); the dry-run workflow has
carried `--d5` since the build. Schedules, triggers, permissions, concurrency groups and library pins are unchanged.
Full suite on this tree (3ca4f80 with this workflow change; the commits since then add check reports and evidence
only): ALL TESTS PASSED, 1,270 checks, none failed. D5 is IN FORCE from the first monthly run after this commit;
that run is started by hand and its result is recorded below. Notes that go with the switch-on (no rule is changed
by them):
 (i) the monthly run is always `--store --d5`. tools/gm_live/record.py refuses `--d5` without `--store`; it is never
     run against the ledgers of branch gm-live-record without both (a run without `--d5` computes the statuses of the
     method before D5 and would restate a held row to official);
 (ii) December 2026 (item 11): f(2027-01) = 2027-01-04, so the scheduled runs of 4 and 10 January 2027 leave
     December's engine lines "held, not verified"; they are verified by a monthly run on or after 2027-01-12, started
     by hand, otherwise by the run of 2027-02-04. A third scheduled run later in the month would remove this case; a
     schedule change needs the user's word and has not been made;
 (iii) lead's calendar count, not a test (docs/research/global_macro/live_gate_2026-12-11/fed_calendar_count.py): if
     the Fed publishes each week's rates on the following Monday, then over the 60 earning months 2026-12..2031-11 the
     run of the 4th finds the Fed's files complete in 0 to 7 months, the run of the 10th in 48 to 59, a run on the
     13th in all 60 (the range = whether a file published on the run's own day is picked up). In late November 2026
     the file was later than that calendar (it ended on 23 November in the downloads of 3 and 7 December).
Running count of rule changes after a result: 12 (item 13).

FIRST RUN UNDER D5 (run 49047378061, started by hand, 2026-12-13 01:00 UTC, on f92b9a4 = gm_live-2.5.2-d4 /
gm_sources-1.0.2 / gm_store-1.0.1; copy in docs/research/global_macro/live_gate_2026-12-11/d5_first_run_49047378061/):
Result PASS.
 - Deciding gate PASS: book largest difference 0.0016, no cell over 0.002, correlation 0.99586.
 - D5: live months 2026-10 (needs 2026-11-02) and 2026-11 (needs 2026-12-01); all 63 live series COMPLETE for both,
   the 16 EIA files dead; status without D5 / with D5 = official / official for the 11 lines in both months; D5
   reasons 0; no early_source, dead_source or price_store_open flag.
 - Store: read at 624f2ac, no row to add, verify OK (78 files, 24,338 rows, none changed or removed), nothing pushed:
   branch gm-price-store unchanged.
 - Record (branch gm-live-record e67c6c9, parent ed25800, append-only): no returns row and no ledger row added or
   restated; returns.csv, ledger.csv.gz, lines.json, latest.json and status.md are unchanged, only the report folder
   d4/2026-12-13_49047378061_1/ was added. The site was not rebuilt (nothing changed). The status report is that of
   the dry run 49045493862, line for line, apart from the run time and the dry-run wording.
 - Old beside new: nothing on the record moved. October and November 2026 stay as recorded on 12 December (book
   -2.36% and +1.08%, official). The first month D5 can hold is December 2026 (note (ii) above).

SCHEDULE, THIRD MONTHLY RUN (2026-12-20, on the user's word "go ahead"; this commit): cron `17 22 4,10 * *` ->
`17 22 4,10,13 * *` in the three copies of gm_live.yml. The run of the 13th is an ordinary monthly run (`--store
--d5`); no rule, status or value changes, so the running count stays 12. It closes note (ii): on the Fed's usual
calendar the week of 4 January 2027 is published on 11 January, so the run of 13 January verifies December 2026
(lead's count: complete on the 13th in 60 of 60 months 2026-12..2031-11; fed_calendar_count.py). GitHub starts
scheduled runs many hours late, so "the 13th" can mean the 14th UTC.

## data: D4, an append-only store for the monthly prices of the 78 Yahoo files; month-end prices of the 16 front futures from their daily files from 2026-10 (proposed 2026-12-11 by the session lead; reviewed and corrected by the referee, docs/research/weakness_check/checks/REFEREE_D4_PRICE_STORE.md; registered BEFORE any code; NOT IN FORCE until the checks of item 14 pass)
Why. Run 48742124858 (2026-12-11, gm_live-2.3.0, started by hand because GitHub's schedule ran 12-17 hours late)
ended "FAIL - nothing written": book and Trend 18 of 1,551 market-months over the 0.002 tolerance. The read-only
diagnostic 40 minutes later (run 48746225542) found 47 cells, all in cm_cattle, cm_coffee and cm_cotton, and two
downloads 40 minutes apart that disagree. Cause: Yahoo's monthly bars of the front futures ("=F") miss the months that
start on a Sunday, for a set of symbols that changes from one download to the next. In the frozen inputs 15 of the 16
front-futures files miss exactly those months (28 per file in 2011-01..2026-09; CT=F misses none); the funds and stock
indexes miss none, the currencies only before 2011. A missing bar gives no return in that month and the next (the
engine books 0). November 2026 starts on a Sunday. The same code on the frozen inputs matches the frozen record
exactly (largest difference 0.0000; confirmed by the referee). Every run re-downloads the whole history, so whether a
month is recorded depends on which answer the source gives that day. Record:
docs/research/global_macro/live_gate_2026-12-11/DIAGNOSIS.md. No rule, weight, threshold, market, label or verdict
changes; the frozen record (series.csv, rules_detail, 1975-01..2026-09) and both gates' thresholds are not touched;
gm/ files are not edited (everything runs in tools/gm_live, in-process or on the fetch folder).
1. Scope: the 78 files Y_<symbol>.csv of tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt (77 in research/, Y_SPY.csv in
   the raw folder). Kind F = the 16 front-futures files of gm.panel.COMMOD (CL=F, BZ=F, NG=F, HO=F, RB=F, GC=F, SI=F,
   HG=F, PL=F, ZC=F, ZW=F, ZS=F, SB=F, KC=F, CT=F, LE=F); kind B = the other 62 (funds, currencies, stock indexes).
   Every other input (FRED, OECD, central-bank, French, AQR, World Bank and stooq files, the daily D_ files, the
   ^GSPC days) is read as fetched. A Y file not among the 78 is read as fetched and named in the status.
2. Store: branch gm-price-store, append-only, never force-pushed. One file per symbol (its Y file name), rows
   "month,value,source,added" in month order (month YYYY-MM; value written so that it reads back to the same float;
   source "frozen inputs", "daily close", "monthly bar", "daily close (D3)"; added = run date and run id). A manifest
   holds each file's sha256, row count and last month.
3. Seed, made once before the first D4 run from the frozen inputs' 78 files: every month up to 2026-09 that has a value
   as gm.panel.Y reads it (gm.panel._csv with yahoo=True), source "frozen inputs". A month the frozen file lacks stays
   missing for good (the frozen record was computed without it): the Sunday months of 15 front futures and the
   pre-2011 gaps of BRL, CNY, NOK, SEK and PL. Consequence, accepted: live decisions keep reading the 2026-02 and
   2026-03 gaps (no return in 2026-02, 2026-03, 2026-04 for the futures-only markets) until they leave the 12-month
   signal window (decision 2027-03) and the volatility windows, as the frozen book would. Seed checks (must hold
   before switch-on): read through the store alone, gm.panel.Y of every one of the 78 symbols equals gm.panel.Y on the
   frozen file in every month up to 2026-09 (value or gap); the positions gate on the frozen inputs read through the
   store is exact (largest difference 0.0000). (Both shown by the referee on 2026-12-11.)
4. Each run (monthly gm_live.yml and weekly gm_week.yml), after the fetch and before anything is computed: for each of
   the 78 symbols the file the panel reads is rebuilt as
   (a) months up to 2026-09: the store's value or nothing; the fresh download is not used there;
   (b) months from 2026-10 that the store holds: the store's value;
   (c) months from 2026-10 that the store does not hold:
       kind F: the last close of the month in the daily file D_<symbol>.csv (as gm.daily.yahoo_daily reads it), when
       (1) the daily file matches the store in at least 95% of the months up to 2026-09 where both have a value
       (|daily - store| <= 0.5% of store), and (2) that close is dated on the month's last NYSE day (the ^GSPC dates)
       or one of the two NYSE days before it; otherwise the fresh monthly bar as gm.panel reads it, if any; otherwise
       nothing. No re-scaling. Where both the daily close and a bar exist and differ by more than 0.5%, printed.
       kind B: the fresh value x k, k = store / fresh at a = the latest month, among the store's last six months with
       a value, at which the fresh file also has a value. No such month: the symbol takes no fresh month in this run
       and is named. Printed: k when |k - 1| > 1e-6 (a fund's dividend or split re-scaling), the range of store /
       fresh over the common months of that six-month window, and a warning when a currency (=X) or index (^) symbol
       has |k - 1| > 1e-6 (these are not adjusted). A k mismatch never blocks a symbol.
   The rebuilt file ("date,value", dates YYYY-MM-01, values as stored) is written over every copy of that file name
   under research/ and the raw folder (research/ if there is none), so gm.panel and everything after it (engine, both
   gates, E1, the UK fallback, D3, every line) run unchanged. The fresh Y files are moved out of the raw folder first
   and their sha256 printed.
5. Appending, only in a monthly run whose positions gate passes. A month m is SETTLED when (1) record.month_complete
   gives its last NYSE day, (2) the ^GSPC dates include the first NYSE day after it, and (3) the run's UTC date is at
   least two calendar days after m's last NYSE day. Every settled month from 2026-10 with a value from 4 (c) is
   appended with its value and source; a value D3 fills into a settled month (item 6) is appended with source "daily
   close (D3)". A month not settled is used in the run but not stored, and a monthly run does not take an unsettled
   month as its decision month (it decides from the month before; the status says "month too fresh to store"). A
   stored value is never changed or removed. A settled month with no value stays open, is printed every run, and is
   appended by the first later run that has one. INVARIANT: after a run, every price of a settled month behind a row
   recorded "official" in that run is in the store. Push order: the store first, after checking that the branch head
   is the one read at the start of the run and the append-only check (as for the ledgers); if the store push fails,
   the ledgers are not pushed and the run ends "ERROR". (The proposer's 0.5% guard is struck: replaced by the daily
   close of kind F.)
6. D3 (strategy record item 7, A3) stays as registered for every symbol and month it covers, with one change: for the
   16 kind F symbols the daily close of item 4 (c) also applies to 2026-10 and 2026-11 (D3's first month was 2026-12).
   Reason: November 2026 starts on a Sunday; a future missing November's bar would otherwise lose its November and
   December returns. Made after the 2026-11 rows were recorded: counted (item 15).
7. Old beside new (7.14 item 6 (b)): every monthly run prints the positions gate twice, on the fresh downloads alone
   (the method before D4, with D3 as registered; reported, never deciding) and on the rebuilt files (deciding;
   thresholds as registered); per symbol, how many months up to 2026-09 the fresh download reads differently from the
   store (a value where the store has none, none where the store has one, a value more than 0.5% away); and per line
   the return under the old method and under D4 for 2026-10, 2026-11 and every later month in which a kind F price
   came from the daily close because the bar was missing. Information only.
8. Months already recorded: 2026-10 and 2026-11 were recorded from downloads that were not kept. Their prices enter the
   store at the first D4 run, so their rows may be restated once by this entry (reason text "data entry D4"); after
   that a month's stored prices no longer change, and a later restatement of a month can come only from another input.
9. Weekly estimate (gm_week.yml, week.py): reads the store and rebuilds the files as in item 4, never appends; its
   decision month and positions then equal the monthly run's on the same store and other inputs.
10. Failure cases: the store branch cannot be read, its manifest sha256 does not match its files, or the append-only
   check fails: the run stops before computing ("ERROR", nothing written). A kind B symbol's fresh file missing or
   unreadable: the store's months only, named. A kind F symbol: the daily path of item 4 (c) still applies; if both
   files are missing, store months only, named; its market then has no return for new months and is named among the
   markets held without a return.
11. Outcomes of the first D4 run and their consequences, written now: (a) gate on the rebuilt files PASS: months are
   recorded as registered, the store is appended, 2026-10 and 2026-11 are restated with old beside new; (b) FAIL:
   nothing recorded, nothing appended; the cause is in an input other than the 78 files, the diagnostic names it, and
   nothing further changes without a new entry; (c) ERROR: nothing written.
12. Reproducibility: each run prints the store commit read and the one written, the sha256 of every rebuilt file and
   of every fresh Y and D file, and the inputs digest as now. Every official row's Yahoo monthly prices can then be
   rebuilt from the frozen inputs and the store.
13. Not covered (known limits): the daily D_ files (volatility estimates and next-day trading returns) and the other
   sources are still read as fetched; if the source later serves full history for the months the frozen inputs lack,
   the record keeps the frozen history (adopting it would be a separate entry, seen after results, with the user's yes:
   it changes locked data and a spent test). Next Sunday months: 2027-08, 2028-10, 2029-04, 2029-07.
14. Before switch-on, in this order: (a) code by a builder that is not the session lead: tools/gm_live/store.py, steps
   in gm_live.yml and gm_week.yml, tests T1-T10 of the referee's review section 6 (tests/run_tests.py ALL TESTS PASSED),
   the seed pushed to the new branch; (b) one read-only diagnostic run (gm_live_diag) that prints, for LE=F, KC=F and
   CT=F, Yahoo's raw monthly response for 2026-02, 2026-03 and 2026-11: each bar's UTC timestamp and whether its close
   and adjclose are null; the result is appended below this entry (if a close exists where adjclose is null, our
   fetch code's list-level fallback in macro/fetch.py drops usable bars; fixing it is a separate entry); (c) a dry run of
   gm_live.yml on the runner that writes nothing (no ledger, no store push) and prints everything item 7 and item 12
   name and the values it would store; (d) an independent code check by an agent that neither proposed nor built it.
15. Running count of rule changes made after a result (7.14 item 6 (d)): 9 before this entry; 10 with D4 (made in
   sight of run 48742124858); 11 with item 6 (D3's first month moved to 2026-10 for the 16 front futures after the
   2026-11 rows were recorded). No deciding verdict, pass mark or locked data changes (the frozen inputs are used as
   they are; live rows move only by the registered restatement rule), so the user's yes is not required; the user is
   told, in plain words, that the recorded 2026-10 and 2026-11 figures will be restated once.

RESULT of item 14 (b) (run 48752230964, tools/gm_live_diag/raw.py, 2026-12-11 09:15 UTC; copy in
docs/research/global_macro/live_gate_2026-12-11/raw_run_48752230964.md): for LE=F, KC=F and CT=F the source's monthly
answer, asked three times each with the parameters of macro/fetch.py, has NO BAR AT ALL for 2023-01, 2023-10, 2024-09,
2024-12, 2025-06, 2026-02, 2026-03 and 2026-11 (every month since 2023 that starts on a Sunday); no bar has a null
close, and no bar has a close with a null adjusted close, so our fetch code drops no usable bar and needs no change.
The bars are stamped at midnight New York time on the first of the month (05:00 or 04:00 UTC). The three answers of
each symbol agreed in this run, and all three symbols had the gaps; the fetch of 08:37 UTC the same morning (run
48746225542) had the bars for cattle and coffee and lacked them for cotton, and the frozen inputs (2026-10-30) lack
them for cattle and coffee and have them for cotton: the answer changes over hours, not between two requests.

RESULT of item 14 (c) (run 48948650148, workflow gm_live_d4_dry.yml, 2026-12-12 08:00 UTC; nothing written; copy in
docs/research/global_macro/live_gate_2026-12-11/d4_dry_run_48948650148/): store read at 0c0cfe8 (the seed). Deciding
gate on the rebuilt files PASS (book largest difference 0.0016, no cell over 0.002, correlation 0.99586: the figures of
the run of 2026-12-07); the method before D4 on the same downloads FAIL (book and Trend 18 cells over 0.002; it would
decide from 2026-10). Decision month 2026-11. Values it would store: 156 = the 78 files x 2026-10 and 2026-11; all 16
front futures from the daily close (each daily file matches the store in 100.0% of 197 to 321 months; the monthly bar
of 2026-11 is missing for all 16), the other 62 from the monthly bar with no k other than 1; no file named, no settled
month left open. Fresh download against the store up to 2026-09: only Y_CT_F.csv differs (46 months without a bar).
Old beside new, book: 2026-10 -2.4376% / -2.3551%; 2026-11 +0.7927% / +1.0842% (method before D4 / D4).

RESULT of item 14 (c), second dry run (run 48963177049, 2026-12-12 10:42 UTC, on the corrected code gm_live-2.4.1-d4 /
gm_store-1.0.1; nothing written; copy in docs/research/global_macro/live_gate_2026-12-11/d4_dry_run_48963177049/):
store read at 0c0cfe8. Deciding gate PASS with the figures of the first dry run (book largest difference 0.0016, no
cell over 0.002, correlation 0.99586); the method before D4 FAIL (book and Trend 18 cells over 0.002; it would decide
from 2026-10). The 156 values it would store are those of the first dry run, file by file and digit for digit,
although the downloads had changed in between (sha256 of the 895 raw files f53dac6c... then 7c5a6720...). Old beside
new for 2026-10 and 2026-11 as in the first dry run. The open month 2026-12 moved under D4 between the two runs (book
+0.1886% then +0.0728%): an open month is read from the downloads of the day and is neither stored nor recorded.

RESULT of item 14 (d) (docs/research/weakness_check/checks/CHECK_D4_CODE.md): independent code check of f9f90fd APPROVED
WITH CORRECTIONS (the seed rebuilt independently = the branch; D4 off = commit 6a34474 byte for byte; the checker's own
re-implementation equal over 9 run dates; no leakage between the two methods in one process). MUST 1: with --store a
positions-gate FAIL ended ERROR instead of "nothing recorded" (item 11 (b)); corrected, with SHOULD 1-6, in 645a9c3
(tests T11 and T12; gm_store-1.0.1; gm_live-2.4.1-d4; each run's D4 report kept in gm-live-record under d4/). RECHECK
of 645a9c3 (c06105a): APPROVED WITH CORRECTIONS (the fix removed -> T11 fails; three planted leaks all caught by T12; the
seed re-made with gm_store-1.0.1 identical; full suite on the switch-on tree ALL TESTS PASSED), one line of the
workflow draft to change at switch-on (R1: the d4/ folder name carries the run attempt, so a re-run never overwrites
an earlier report).

SWITCHED ON 2026-12-12 (this commit): the two D4 workflow drafts copied over .github/workflows/gm_live.yml and
gm_week.yml and over tools/gm_live/gm_live.yml.draft and gm_week.yml.draft, with R1 applied and the header lines
reworded; the files tools/gm_live/workflows/*.d4 are kept with the same text (three identical copies of each
workflow; tests/gm_store_smoke.py T8 reads the .d4 copy, tests/gm_record_smoke.py the .draft copy). Schedules,
triggers, permissions, concurrency groups and library pins are unchanged. Full suite on this tree: ALL TESTS PASSED.
D4 is IN FORCE from the first monthly run after this commit; that run is started by hand and its result is recorded
below. Notes that go with the switch-on (the recheck's R2 and R4; no rule is changed by them):
 (i) from now on tools/gm_live/record.py is never run WITHOUT --store against the ledgers of branch gm-live-record: a
     run without it writes rows of the method before D4 and would restate D4 rows back to the downloads of the day;
 (ii) "nothing recorded" in item 11 (b) means no ledger row and no returns row; the run's D4 report folder
     (d4/<UTC date>_<run id>_<attempt>/ in gm-live-record) is kept on every run, also on a gate FAIL;
 (iii) residual limit: the store covers the 78 Yahoo monthly files only. The deciding gate passes with a largest
     difference of 0.0016 against the limit of 0.002, and that difference comes from inputs outside the store, which
     are still read as fetched. A later gate failure from another input needs its own entry (referee S4).
Running count of rule changes after a result: 11 (unchanged by the switch-on).

FIRST RUN UNDER D4 (run 48972661428, started by hand, 2026-12-12 12:26 UTC, gm_live-2.4.1-d4 / gm_store-1.0.1; copy in
docs/research/global_macro/live_gate_2026-12-11/d4_first_run_48972661428/): Result PASS.
 - Store: read at 0c0cfe8, written 624f2ac (parent 0c0cfe8, not forced): 156 rows added = the 78 files x 2026-10 and
   2026-11 (32 daily closes for the 16 front futures, 124 monthly bars), 24,338 rows in all, manifest sha256
   52d30049...; verify against the copy taken at the start: none changed or removed. The 156 values are those of both
   dry runs, digit for digit.
 - Deciding gate PASS: book largest difference 0.0016, no cell over 0.002, correlation 0.99586.
 - Record (branch gm-live-record ed25800, parent 8f55c5f, append-only): returns.csv 31 -> 42 rows (1 added, 10
   restated, old rows kept); ledger 123 -> 184 rows (the 61 position rows of 2026-11 restated); report folder
   d4/2026-12-12_48972661428_1/. Site rebuilt by run 48974229024.
 - Old beside new ON THE RECORD, book: 2026-10 -2.3543% official (run of 7 December), then -2.4376% held, not verified
   (the failed run of 11 December), now -2.3551% official; 2026-11 -0.0292% held, not verified (7 December: six
   commodities without a price), now +1.0842% official. Other lines for 2026-11, 7 December -> now: base -0.32% ->
   +0.42%, Trend +0.27% -> +1.43%, Carry -0.65% -> -0.08%, Economic trend -0.27% -> -0.24%, Value +0.10% -> +0.59%.
 - First weekly estimate under D4 (run 48975199813, started by hand, 2026-12-12 12:54 UTC, gm_live-week-1.2.0-d4):
   state ok; store read at 624f2ac, read only; the store and the record were not touched.
 - What D4 itself changed, on the same downloads (method before D4 / D4): book 2026-10 -2.4376% / -2.3551%, 2026-11
   +0.7927% / +1.0842%. The rest of November's change (-0.0292% on 7 December against +0.7927%) is NOT D4: it is the
   downloads themselves, see the finding below. Carry and Value hold no commodity and were restated without the D4
   reason.
FINDING of the first run (not D4; open, to be registered as its own entry before the run of 2027-01-04): in the
downloads of 3 and 7 December the Fed's daily exchange-rate series (H.10, the first source of gm/panel.py
fx_usd_value) ended on 2026-11-23, and the reader takes the last observation dated in a month as that month's
end. November's currency returns, and those of the currency-hedged stock markets, were therefore closed a week early
and recorded as official without any flag. Evidence (read-only run 48975093918, tools/gm_live_diag/fx.py, copy in
docs/research/global_macro/live_gate_2026-12-11/fx_run_48975093918.md): for the real, the peso, the won, the Canadian
dollar and the yen the return recorded on 7 December equals the return to the 23 November observation within 0.01
point (real -8.54%, to 30 November -1.75%); the same series now run to 2026-12-04. Yahoo's monthly bars of the same
currencies (the stored files) agree with the Fed's 30 November values within 0.6% (a different time of day). The
scheduled run of the 10th exists to catch late data, and it failed its gate this month.

## data: UK 3-month rate, fourth attempt for D2 (DMO bill, field rule fixed after a names-only probe) (step 1 registered 2026-12-10, BEFORE the probe runs)
Coordinator's request of 2026-12-10, after the third attempt (run 48496324476: DMO D2.2A answered with XML but no row met
the field rule guessed from documentation; D2.2D did not answer with XML). The fallback of the third attempt (item 4)
stays in force until a replacement is adopted by step 3 of this entry. Candidate (d) only: the UK DMO 3-month Treasury
bill tender yield (MEETS 7.10 item 2: a 3-month bill rate of sterling). Three steps, each written here BEFORE it runs; at
most three workflow runs in all for this entry (run 1 = the probe).
Step 1, PROBE, names only (one run of .github/workflows/gm_d2_check.yml, started by hand; tools/gm_d2_check/d2_check.py
4.0.0 in mode "probe", set by the file tools/gm_d2_check/mode.txt; result to branch gm-d2-check, status.md +
probe.json). For each URL, in this order:
  P1 https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2A
  P2 https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2D
  P3 https://www.dmo.gov.uk/data/ExportReport?reportCode=D2.2A
  P4 https://www.dmo.gov.uk/data/pdfdatareport?reportCode=D2.2A   (the report page: its documented request parameters)
  P5 https://www.dmo.gov.uk/data/treasury-bills/tender-results     (the DMO's tender-results page)
printed: HTTP status, content type, byte length; if XML: every element name with its count, every attribute name and
every leaf child name per element name (names only), the row count (count of the most frequent element that carries
fields) and, for every field whose name contains "DATE", its first and last date (dates only); if HTML: the page
title, the names of form fields (input / select, with the option TEXTS of select boxes, which are labels, not data),
and the links and form actions that contain "reportCode" or "ExportReport" / "XmlDataReport" / "parameters" (the URL
path and the parameter NAMES of each; the values only of parameters whose name or value looks like a date, a report
code or a format); if CSV / text: the first line (header) only. NO yield, price, amount or other number of a tender row
is printed, stored or compared; the check of step 2 is not run in this mode. If needed for a date range, the probe adds
nothing beyond P1-P5: a request with parameters is registered only in step 2, from what P1-P5 show.
Stop rule: if P1-P5 show no request that can give the 3-month (91-day) tender average yield by tender date back to a
month up to 2010-12, the attempt stops after step 1, the result is recorded here, and the fallback stays.
STEP 1 RESULT (GitHub Actions run 48496799536, 2026-12-10, started by hand, commit 7be33f9, d2_check 4.0.0 mode
"probe"; branch gm-d2-check status.md + probe.json; 1 of the 3 runs allowed): STOP, as registered.
- P1 XmlDataReport D2.2A: HTTP 200, text/xml, 105 bytes = an error document (elements Error, ErrorDetails with one
  attribute Message; its text was not printed: names only); no tender row, no date field.
- P2 XmlDataReport D2.2D, P3 ExportReport D2.2A, P4 pdfdatareport D2.2A, P5 the tender-results page: each HTTP 200,
  14,011 bytes of HTML titled "ShieldSquare Block" (the DMO site's bot protection blocked the GitHub runner after the
  first request); no form field, no parameter, no report link.
- So no request seen in P1-P5 gives the 3-month tender average yield by tender date, let alone back to 2010-12, and no
  request parameters could be read. The DMO site also blocks the scripted runner, so it could not serve as a live
  source refreshed each run (7.10 item 1) even with the right parameters. Steps 2 and 3 are NOT run; no field rule is
  registered; nothing of a tender was read. tools/gm_d2_check/mode.txt is set back to "check".
- In force, unchanged: the third attempt's fallback (item 4): from the 2027-02 decision (the first decision month at
  which rate3m("GB") has no value) fx_gbp, bd_gb_10y and st_gb_5y hold no position. D2 stays closed by the fallback.
  A later replacement needs a source the runner can reach and a new entry before its data is read.

## data: UK 3-month rate, third attempt for D2, and the registered fallback (registered 2026-12-10, BEFORE any of these data is read)
TESTING_PROTOCOL 7.10 item 2 (deadline: registered before 2027-01). Attempt 1 (amendment A9: BoE IUMAJNB, ended 2017-06)
and attempt 2 ("data: UK and euro-area 3-month rates from the OECD's own data service": OECD SDMX GBR ended 2026-02;
Bank Rate mean absolute difference 0.315 > 0.25) found no replacement. The user was asked to choose (2026-12-07) and has
not answered; this entry carries out the default stated then (CLAUDE.md): test a Bank of England SONIA OIS 3-month rate
and the UK DMO Treasury bill yield as further candidates, else set the three UK markets to zero. No value of any
candidate below has been read: the build sandbox cannot reach the Bank's or the DMO's hosts, so the file names and
layouts come from public documentation only (the CRAN package 'boe', R/boe_curve.R and R/yield_archives.R, for the
Bank's yield-curve zips; the DMO's list of data reports for D2.2A / D2.2D), and the check reads them in GitHub Actions.
1. Candidates, in this fixed order. The first candidate that MEETS 7.10 item 2's definition (a 3-month interbank or bill
   rate of sterling) AND PASSES the check (item 2) is used; later candidates are not read for that purpose (they may be
   printed). A candidate that departs from the definition never ends the search and is never used on a PASS alone.
   (c) Bank of England OIS (SONIA) spot curve, short end, maturity 3 months (0.25 year).
       Source: the month-end archive
       https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/oismonthedata.zip : every workbook in
       it whose name contains "OIS" and "month end" (case-insensitive) and ends in .xlsx (an .xls workbook cannot be
       read with the standard library: listed by name, not read); months after the archive's last month from
       https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/latest-yield-curve-data.zip , workbook
       whose name contains "OIS" and "daily", the last observation of each month. Sheet: the one whose name ends in
       "spot, short end" (comma optional, case-insensitive). Maturity row: the first of rows 4, 3, 5, 6 whose cells after
       column A are numbers; column = the maturity 0.25 (years); if no cell reads 0.25 and the row holds whole numbers
       up to 60 (months), the cell reading 3. Values = every later row whose column A is a date (Excel serial); month =
       the month of that date, value = the one on the last date of the month (a month-end level). Several workbooks
       covering one month: the newest workbook (latest file, then archive name order) wins.
       DEFINITION: DEPARTS. An OIS rate is the fixed rate of a 3-month swap on the overnight rate SONIA, not an
       interbank deposit rate or a bill rate; it is also a month-end level, not a monthly average. As Bank Rate in
       attempt 2: checked and printed so that the user can decide; NOT used without the 7.14 item 6 procedure (referee
       that did not propose it, old and new printed side by side) and the user's yes; adopting it would add one to the
       running count of rule changes. The Bank's OIS curve starts 2009 (the short end later, per the package notes), so
       it may have no overlap up to 2010-12: then it is listed as "no overlap", not accepted on definition.
   (d) UK Debt Management Office (DMO), Treasury bill tender results, 3-month bills: average yield.
       Source: the DMO's XML data report https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2A , else (if that
       returns no tender row as defined here) https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2D (the first code
       that returns tender rows; chosen by availability only). A row = an XML element, its attributes and its child
       elements' text, as fields. Fields by name (case-insensitive): tender date = a name containing "DATE" and one of
       "TENDER", "AUCTION", "DEAL" (else the first name containing "DATE"); average yield = a name containing "YIELD"
       and "AVERAGE" or "AVG"; a 3-month bill = a term / maturity / tenor field whose text reads 3 months ("3 MONTH",
       "3M", "3-MONTH", "91"), else a maturity date minus the settlement / issue date (else minus the tender date) of
       80 to 100 days. Month = the month of the tender date; value = the mean of that month's 3-month average yields
       (% a year). Printed: the report code used, the field names used (never values), rows read and 3-month rows. If
       the rows hold no tender month up to 2010-12, the download is "not read in full" and the candidate FAILS: the
       DMO's bill tenders run from 2000, so "no overlap" would be a fault of the download, not of the series, and
       "accepted on definition" does not apply.
       DEFINITION: MEETS (a 3-month Treasury bill rate of sterling). Known differences, stated before any data is
       read: a primary-market tender yield (the average accepted), weekly, averaged by calendar month; a bill rate, not
       the interbank rate the OECD series is.
   (e) none added (no further free, still-published 3-month sterling interbank or bill series was found: the OECD and
       FRED copies stopped with the OECD's UK series).
2. Check, unchanged from attempt 2 item 4 (tools/gm_live/rates.py check()): available = observations after 2026-01 and
   the last one within 3 months of the run; overlap = months up to 2010-12 where both the candidate and
   IR3TIB01GBM156N (branch macro-data) have a value; mean absolute difference at most 0.25 percentage point; no overlap:
   listed (accepted on definition only for a candidate that meets the definition and, for (d), was read in full).
   Printed: overlap months, first and last, mean and largest absolute difference, last observation; no 2011+
   statistic. Run in GitHub Actions by .github/workflows/gm_d2_check.yml started by hand (workflow_dispatch; the
   commits carry "[skip actions]" so no push starts any workflow); result to branch gm-d2-check (status.md,
   result.json). At most two runs; a second only if the first fails on a code fault (no change of candidate, source,
   order or rule between them).
3. Use on a PASS of (d): as E1 (attempt 2 item 5): in tools/gm_live only (in-process, gm/ untouched), rates.ADOPTED
   GB = True, gm.panel.rate3m("GB") takes (d)'s monthly value for months from 2026-10 on (earlier months keep the
   frozen record's values); the live workflows fetch the file each run into the raw store
   (research/dmo_tbill3m_GB.csv, continue-on-error); a missing file keeps the carried rate and the health flag. A PASS
   of (c) alone changes nothing until the user's yes (item 1 (c)); the fallback (item 4) is in force meanwhile.
4. FALLBACK (7.10 item 2; attempt 1 item 6; the default of 2026-12-07), in force whatever the result of items 1-3, for
   every decision month m from 2026-10 on at which gm.panel.rate3m("GB"), as the live run reads it (after any adopted
   splice), has no value: fx_gbp, bd_gb_10y and st_gb_5y hold NO position at m in every family and in every live line
   that holds them (book, BASE, trend / carry / econ / value alone). Implemented in tools/gm_live (gm/ untouched): the
   three markets' volatility estimate (gm.vol.estimate, the divisor of score x 40% / volatility) is set missing from m
   on, so their position in every family is missing and the class's count of markets with a position excludes them
   (the other markets of the class then share the class's risk, as for any market without a volatility); their
   positions go to zero (closing costs charged as usual). Months before m are unchanged; the frozen record is not
   touched. eq_gb_ftse is not one of the three: it falls back to the US rate as the engine already does (panel.py, the
   local-rate gap rule). Timing: IR3TIB01GBM156N's last month is 2026-01, carried 12 months to 2027-01; a month's
   excess return reads the previous month's rate, so the 2027-01 decision (earning 2027-02, rate 2027-01) still holds
   them and the FIRST decision without them is 2027-02 (earning 2027-03), unless (d) passes and its file covers that
   month. The live status (health flag gb_rate) names the month the fallback starts and says when it is in force.
5. The result is appended below this entry before any use; the CLAUDE.md D2 line is updated. Running count of rule
   changes made after a result: this entry adds none (a data entry registered before its data is read; the fallback
   is the one 7.10 item 2 already states, written as an exact rule); (c) would add one if the user adopts it.
RESULT (GitHub Actions run 48496324476, 2026-12-10 07:31 UTC, started by hand, commit 5ef7776, d2_check 3.0.0; branch
gm-d2-check): FAIL, no candidate passed; the registered fallback (item 4) is IN FORCE.
- (c) BoE OIS 3 months: LISTED, not accepted. Read: archive workbooks "OIS month end data_2016 to 2024.xlsx" and "..._2025
  to present.xlsx" (sheet "3. spot, short end", maturity row 4, column D = 0.25 year) + the latest daily file for 2026-12:
  132 months, last 2026-12 (available). The "2009 to 2015" workbook has no "spot, short end" sheet, so there is no month
  up to 2010-12: no overlap, and as a departure from the definition it cannot be accepted on definition. Nothing for the
  user to decide on this result (a departing candidate with no overlap check is not offered for adoption).
- (d) DMO 3-month bill: FAIL, not available as registered. D2.2A answered with XML but no row met the registered field
  rule (tender date + average yield); D2.2D did not answer with XML (ParseError). 0 rows read; no value seen. The field
  names of D2.2A were not printed (the rule prints them only for rows it finds), so it is not known whether the report
  holds tender rows under other names or needs request parameters; the second run allowed by item 2 was NOT used,
  because changing the field rule or the request would change a registered source (a new entry would be needed).
- Fallback in force from the first decision month at which rate3m("GB") has no value: expected 2027-02 (IR3TIB01GBM156N
  ends 2026-01, carried to 2027-01). Code: tools/gm_live/rates.py uk_stop_month / uk_fallback (gm.vol.estimate wrapped
  in-process, restored on exit; gm/ untouched); record.py gm_live-2.2.0 runs the book, BASE and the four pods alone
  inside it; the health flag gb_rate names the start month and says "IN FORCE" once the decision month reaches it
  (week.py uses the same run_lines). live.py's standalone path (not used by any workflow) is unchanged. Test
  tests/gm_d2_smoke.py (12 checks, in run_tests: ALL TESTS PASSED): on a synthetic book (BASE, A1_INCUMBENT) the three
  markets hold no position from m0, every earlier position identical, the others still hold. sha256: rates.py
  bbe75ea83ce33bc0, record.py d8cd97002aeb58e1, d2_check.py 76dbe2dd0148a9a0, tests/gm_d2_smoke.py 40954e67fc05adc3.
  The live workflow .github/workflows/gm_live.yml is unchanged (no fetch needed: nothing adopted). D2 is CLOSED by the
  fallback; a later replacement needs a new entry before its data is read (then the fallback stops on its own for the
  months the spliced rate covers).

## risk candidate gm-3.0.0-risk: three sizing and limit rules (registered 2026-12-10; corrected the same day by the referee's review, BEFORE any code and before any number of the candidate)
Source: the quant book review of 2026-12-10 (docs/research/global_macro/review_2026-12-10/REVIEW.md, W1-W3; diagnostics
Q11, Q14, Q15 on the frozen book). This entry adds a VERSION that runs beside the frozen book. It changes no registered
rule: the A2-final book (gm-2.0.4-candidate-x1), BASE, the holdout verdict, the planning Sharpe 0.37 and the Core /
Incubator classes stay as they are. Running count of rule changes made after a result (7.14 item 6d): 8 at this entry
(the count kept in the strategy-record entry, amendment A8, 2026-12-06; the '5' in the review's REGISTRATION.md and
REVIEW.md is out of date). This registration changes no registered rule and does not raise it. If 7a or 7b applies,
the live line is a change made in sight of results (as D3) and the count becomes 9.
The 7.14 item 6 steps are followed: a separate agent listed the outcomes (6a) and reviewed the entry as referee (6b)
BEFORE the deciding run: docs/research/weakness_check/checks/REFEREE_RISK_CANDIDATE.md, APPROVED WITH CORRECTIONS;
its corrections M1-M12 and S1, S2, S3, S5 are written in below (the first wording is in git at 4f12a8f). The session
lead proposes and does not approve (6c). Nothing below is fitted: the three numbers (0.5, 0.10, the maturity weights)
are conventions fixed here.
1. Code. gm/ is not edited: FREEZE_2026-11-28.json, tests/holdout_smoke.py and every PC job pin the gm file hashes and
   tools/bbgq/engine_ref.json. The rules are built in tools/gm_risk/risk.py (gm-3.0.0-risk, code 1.0.0) and enter the
   unchanged engine in-process at three points only: gm.vol.estimate wrapped to return v* (F1); each family's final
   score masked after it is built (F2); the existing config key gross_weights (F3). With the wrappers not installed
   every gm path is the frozen one. tests/gm_risk_smoke.py checks that, with the wrappers installed and the keys off,
   the 24 reproduction cells and every engine_ref number are unchanged, and that tests/run_tests.py still prints ALL
   TESTS PASSED. Editing gm/ instead would change what the freeze record pins: that needs its own entry, a referee and
   the user's yes before the code.
2. F1, config key "vol_floor" = {"ratio": 0.5, "min_group": 3, "groups": {...}}. v_i(t) = the volatility frame the
   engine sizes with today: gm.vol.estimate(R, cfg, daily) for the config (hybrid: after its own 0.75 x 10-year floor
   and its m36 fill). v*_i(t) = max(v_i(t), ratio x m_g(t)), m_g(t) = median of v_j(t) over the markets j of i's
   group, i included, whose v_j(t) is present; applied when that count is at least min_group, else v*_i(t) = v_i(t).
   v*_i(t) is missing wherever v_i(t) is missing (no position, as today). Groups are written in the config as lists of
   names (every eq_ market; every fx_ market; every cm_ market except cm_aqr_ew; bd_us_2y, st_de_2y, st_ca_2y,
   st_au_2y, st_jp_2y; bd_us_5y, st_gb_5y; bd_us_10y, bd_us_30y, bd_de_10y, bd_gb_10y, bd_jp_10y, bd_ca_10y,
   bd_au_10y). They are the groups named in the review's addendum 2 before any number, with two choices made after
   Q14 was read: the three spread columns sp_us_2s10s, sp_us_breakeven10 and sp_de_2s10s hold no position and are in
   no group; cm_aqr_ew, a basket, is in no group and is never floored, because a basket is calmer than a single
   commodity by diversification, not by pinning; Q14 had shown it below half the commodity median in 92% of its held
   months of 1990-2010. The 5-year group has two markets, so it is never floored. v* replaces v in: the family
   positions (both position paths), the per-market cap, the alternative-commodity risk share (inactive) and F2; the
   run returns 'vol' = v* and 'vol_raw' = v. v is never changed inside gm.vol nor in any score (a graded Trend score
   keeps v). The block scalers and the book scaler keep their formulas; they read the realised returns of the new
   positions.
   Reason: a managed or pinned price shows little volatility until it breaks (Brazil, January 1999).
3. F2, config key "cost_ceiling" = {"max": 0.10, "avg_months": 12, "min_months": 6}. For each market i with a column
   in the book, at month-end t: h_i(t) = 2 x c_i x (n_i + 1) / vbar_i(t), with c_i = gm.book.cost_bp(i)[0] / 1e4,
   n_i = gm.book.cost_bp(i)[1] (emerging stocks n = 0; short borrow not counted), vbar_i(t) = mean of the present
   values of v*_i in rows t-11..t of the monthly grid; fewer than min_months present: no ceiling at t. F2 reads v*
   after F1 (with F1 off, v* = v) and does not change it. When h_i(t) > max (strictly), i is excluded at t: its final
   score is set missing in every family after the score is built (the Trend score, the economic-trend score or theme
   scores, the carry after the X1 seasonal adjustment, the value score), never in R or in a raw input. As the code
   does for any missing score, i then drops out of the class rank (a 'cs' class with fewer than 3 markets holds
   nothing at t; Carry's 'half' keeps only its sign half) and out of the class count n (the other markets' positions
   rise by n/(n-1) before the block scaler). Its final book position at t is 0, so the trade out and the trade back in
   are costed. A class with every market excluded holds nothing at t; its block return is missing that month. For
   reference, h > 0.10 means vbar below 1.0% a year for bonds, notes, US and emerging stocks; 2.0% other developed
   stocks and developed currencies; 8.0% emerging currencies; 4.8% most commodities; 10.4% oil products; 15.6%
   natural gas. Point in time: reads v* up to t only.
   Reason: a convention, not a finding. Carver's speed limit: spend at most a third of a rule's expected pre-cost
   Sharpe on costs (about 0.13 at his assumed 0.4 per instrument); 0.10 is the reporting line registered for Q15 in
   the review's addendum 2 before Q15 was read. The review does not show that such positions lose money: by Q15's own
   measure (actual trading plus rolls, unfloored volatility) the markets above 0.10 netted +2.29% a year in 1990-2010
   and +0.16% in 2011-2026, and Japan's 2-year note (0.48) earned 0.20% and cost 0.20% a year in 2011-2026. F2's h
   counts one round trip a year and the floored v*, so no F2 value is known.
4. F3, the existing key 'gross_weights' (gm-2.1.0, E11), written in full in the config: 0.2 for bd_us_2y, st_de_2y,
   st_ca_2y, st_au_2y, st_jp_2y; 0.5 for bd_us_5y, st_gb_5y; 2.0 for bd_us_30y; 1.0 for every other column. The
   weighted sum is taken after the per-market cap, as today. Printed with it: the unweighted gross notional by era
   (mean and largest), since F3 lets face value pass 5 times capital. The weights are the rounded ratio of the
   maturity's duration to a 10-year bond's; the limit stays 5.0 on the weighted sum.
   Reason: the limit was hit in 66% of the months of 2011-2026 because 2- and 5-year notes took 56% of the notional.
5. Candidate: RISK_CANDIDATE = variant(A1_INCUMBENT, name="gm-3.0.0-risk", vol_floor, cost_ceiling, gross_weights as
   above), defined in tools/gm_risk. ONE candidate with all three rules; F1, F2 and F3 alone are run and printed as
   described lines and are never chosen between.
6. The deciding run: one job, tools/gm_risk/run.py, in the cloud, on the cached free raw store of this container
   (cache/macro/raw, as staged 2026-11-22 and used by the review's cloud re-run; 239 files, manifest
   tools/gm_risk/INPUT_MANIFEST_2026-12-10.txt = sorted "path sha256" lines, sha256 of the manifest
   ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76, written here before the run; the job prints the
   sha256 of every input file and stops if the store differs), every book at k = 1 (gm.execution.run_k1), costs x1.
   The deciding numbers come from the sealed design run (seal='design': nothing after 2010-12-31 is read and every
   holding ends at that close). The 2011-2026 lines come from a second run of the same books with seal=None. The
   incumbent is A1_INCUMBENT re-run in the same job on the same inputs (its free-data form, without the PC-only A1
   cells); the PC record's 1975-2010 figure is printed beside it with the correlation of the two monthly series.
   Design months 1975-01..2010-12:
   RISK, all three must hold. (i) and (ii) are implementation checks: they were expected to hold before the run,
   because the rules were written with Brazil January 1999 and the 5x limit in view, and they are not evidence.
   (i)   Largest single-market loss: the minimum over earning months m in 1975-01..2010-12 and markets i of
         position_i(decided at m-1) x the k = 1 return of i in m, before costs, in fraction of capital. Holds if the
         candidate's minimum is strictly above (less negative than) the incumbent's; a tie does not hold. The five
         largest losses of each book are printed with market and month.
   (ii)  Limit binding: share of earning months m in 1975-01..1989-12, and separately 1990-01..2010-12, whose position
         (decided at m-1) was cut by the 5x limit, i.e. the book's own weighted gross after the per-market cap was
         above 5.0 (weights 1.0 for the incumbent, F1 alone and F2 alone; the F3 weights for the candidate and F3
         alone); months counted where the net return exists. Holds if the candidate's share is strictly lower in both
         eras; if the incumbent's share is 0 in an era, (ii) is not applicable there and counts as held.
   (iii) Cost per unit of risk: (mean monthly cost charged against earning months 1975-01..2010-12 x 12) / (standard
         deviation of the monthly gross return over the same months x sqrt 12). Holds if the candidate's is not higher
         (a tie holds). Cost in % of capital a year is printed beside it.
   RETURN: r = gm.stats.paired_sr_test(rb = incumbent net, rc = candidate net, n = 10000, block = 6,
   seed = gm.config.TEST_SEED), common earning months 1975-01..2010-12 of the sealed run (n printed, 432 expected;
   stationary bootstrap, mean block 6 months, as 7.7 H1). Holds if r is 'identical' or r['lb95'] > gm.config.NI_MARGIN
   (-0.10), strictly. This is 7.7 H1 only; gm.stats.noninferiority(inc, cha, inc2x, cha2x) is called and its H2 (twice
   the costs) and H3 (tail test) are printed, not gating, because H3 in % points penalises a book meant to run nearer
   its 10% target; H3 is also printed with both books rescaled to 10% realised volatility over 1975-2010.
   Reported with them, no gate: return, volatility, Sharpe, worst month, worst fall, skew, kurtosis by era
   (1975-1989, 1990-2010) for both books; F2's exits and re-entries and the market-months F1 and F2 touch, per era
   and per market; what F2 would exclude under the era-cost table of repair R13 (printed if that table can be read
   from tools/bbgq/lib/repairs2.py without changing it, else noted as not printed); each rule alone. Printed after
   the design lines, described only (the holdout is spent): the same lines for 2011-01..2026-09, old and new side by
   side.
7. Consequences, fixed now:
   a. RISK holds and RETURN holds -> gm-3.0.0-risk becomes one more line ("risk") of the live strategy record from the
      next run and is shown on the site beside the frozen book, labelled as chosen in December 2026 after the holdout,
      with no test behind it. The frozen book stays the headline and the book of record. This entry cannot change
      that: under 7.9 item 5 a version made after the holdout is promoted only on its live record, so a switch needs
      either a registered live checkpoint (as 7.10 item 4: at least 120 live months) and then the user's yes, or a new
      numbered sub-section of TESTING_PROTOCOL section 7 with a referee and the user's yes, counted as a rule change.
      The live line's continuity reference (GATE R of the strategy-record entry, item 3, same thresholds) is the
      candidate's monthly net series 2011-01..2026-09 from the deciding job's seal=None run, saved with the run record
      (path and sha256 printed) before the first live run; until a live run passes GATE R against it, its rows are
      'held, not verified'. No planning Sharpe is set for it. On the site its months before its first live month
      appear only under the line: 'Rules written in December 2026 after seeing 1975-2026; these months are not a
      test.'
   b. RISK holds, RETURN does not -> the same live line, labelled "shadow: lowered the 1975-2010 Sharpe by more than
      the 0.10 margin", headline unchanged; the user is told the measured cost.
   c. any of (i)-(iii) fails -> no live line; the entry is closed as "did not do what it is for"; nothing changes.
   d. In every case the candidate is never called tested on history: 1975-2010 is where the faults were seen and
      2011-2026 was seen before the rules were written. Its test is its live months, and the set-aside 45 markets only
      if the user allows that one run.
   e. Order: (1) code; (2) reproduction 24/24 with the keys off; (3) truncation test at the eight registered cut dates
      with the keys on; (4) independent check of the code (weakness_check/checks/CHECK_RISK_CODE.md) approved; (5) the
      deciding run; (6) independent check of the run (CHECK_RISK_RUN.md) before any consequence is applied.
   f. If a gate of steps 2-4 fails, or a SealBreach is raised: nothing is run or printed; the code is fixed and every
      gate is re-run; a fix that changes the written definition of F1-F3 or of a measure is a new entry under 7.14
      item 6. If step 6 finds an error: the consequence waits; the error is fixed without changing any written
      definition and the run is repeated once, the first result printed beside the second and both logged; a second
      error, or a fix that needs a definition change, closes the entry as 'not run cleanly' and nothing changes. On a
      clean run, a RISK measure that cannot be computed counts as failed (7c); a RETURN that cannot be computed counts
      as not holding (7b if RISK holds). The decision rests on the incumbent and the candidate only; the report is not
      published until the F1, F2 and F3-alone lines exist.
   g. The 2011-2026 lines and the F1 / F2 / F3-alone lines change no consequence, whichever way they fall.
8. Trial log: one row per book run of the deciding job (incumbent, candidate, F1, F2, F3 alone; design and 2011-2026
   runs) in gm/trials.csv with family 'risk', never 'book' or 'pod', so the frozen digest of 103 book/pod rows checked
   by tests/holdout_smoke.py stays valid.

RESULT of the deciding run (2026-12-10; one run, code 4171beb, record cb99b14; report docs/research/global_macro/review_2026-12-10/
risk_run/RISK_RUN_REPORT.txt; independent checks CHECK_RISK_CODE.md and CHECK_RISK_RUN.md, both APPROVED WITH CORRECTIONS;
the run check recomputed every deciding number with its own code, to the printed digits; no re-run needed):
- The three registered risk checks held: (i) largest single-market loss -9.89% of capital (fx_brl, 1999-01) -> -4.49%
  (eq_au_asx, 1987-10); (ii) months cut by the 5x limit 20.0% -> 7.8% (1975-1989) and 26.2% -> 0.8% (1990-2010);
  (iii) cost per unit of risk 0.109 -> 0.095 (1.130% -> 1.011% of capital a year). (i) and (ii) were implementation
  checks expected to hold and are not evidence.
- RETURN did not hold: 1975-2010 Sharpe 1.429 -> 1.284, dSR -0.146, lower 95% bound -0.263 against the -0.10 margin
  (by era 1.219 -> 1.113 and 1.578 -> 1.401; -0.133 at twice the costs).
- CONSEQUENCE 7b: one more line 'risk' of the live strategy record, labelled "shadow: lowered the 1975-2010 Sharpe by
  more than the 0.10 margin"; the frozen book stays the headline and the book of record; the candidate is never called
  tested on history (7d). Running count of rule changes made after a result: 9 from this line on (8 before; this is
  where the count is kept from now, with amendment A8 of the strategy-record entry as its earlier record).
- Described only (no consequence, never chosen between): Sharpe 1975-1989 / 1990-2010: F1 alone 1.211 / 1.510, F2 alone
  1.113 / 1.421, F3 alone 1.256 / 1.567; the fall sits mainly with F2 (the cost ceiling). 2011-01..2026-09 (spent):
  candidate 3.30% a year at 10.5% volatility, Sharpe 0.315, against the frozen book's 2.70% at 7.2%, 0.373; the
  candidate's largest single-market loss, worst month and worst fall were LARGER there (-2.75% vs -1.99%, -9.20% vs
  -5.96%, -20.4% vs -16.1%); the 5x limit cut 9.5% of months against 65.1%. Counts of F1 / F2 market-months include
  the three sp_ columns, which hold no position (123 of the 584 design-era F2 exclusions).
- GATE R reference for the live line: docs/research/global_macro/review_2026-12-10/risk_run/
  candidate_net_2011-01_2026-09.csv, sha256 7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4.

ADDENDUM to the strategy-record entry: the eleventh line 'risk' (registered 2026-12-10, BEFORE any code of the line;
it implements consequence 7b and changes nothing else; it is not a further rule change, the count stays 9):
a. Definition: tools.gm_risk.risk.RISK_CANDIDATE (config hash ed349d7609) run at k = 1, seal=None, on the same inputs
   and with the same data entries as the book line (E1 euro rate, the D2 fallback, D3 gap fill), the gm_risk wrappers
   installed only around this one run and removed after it. The ten existing lines must stay bit-identical with the
   line added (tested).
b. GATE R: as item 3 of the strategy-record entry, same thresholds, against the csv named above (189 months
   2011-01..2026-09). Until a run passes it the line's rows are 'held, not verified'. The reference was made on the
   cached store of 2026-11-22, so a pass on refreshed data is not guaranteed; a fail is shown as such and changes
   nothing else.
c. First live month: the rules were written on 2026-12-10, so the first month that counts as live is the earning month
   2027-01 (position decided at the 2026-12 month-end). Rows for 2026-10..2026-12 are computed and shown as "before the
   rules were written", never as live.
d. Shown: the line's months from 2011-01 (the saved series, then the run's own months), always under the sentence
   'Rules written in December 2026 after seeing 1975-2026; these months are not a test.' and with the label "shadow:
   lowered the 1975-2010 Sharpe by more than the 0.10 margin". 1975-2010 is not shown (not saved). No planning Sharpe,
   no health bands, no weekly estimate for this line; it is one line on the strategy page beside the frozen book.
e. Code: tools/gm_live/record.py (new version), tests showing the ten lines unchanged, the site line; an independent
   check of that code before its first run.

## data: UK and euro-area 3-month rates from the OECD's own data service, second attempt for D2 and a new euro entry (registered 2026-12-06, BEFORE any of these data is read)
TESTING_PROTOCOL 7.10 item 2 (deadline: registered before 2027-01). D2's first candidate (BoE IUMAJNB) failed: the series
ended 2017-06 (gm-d2-check, run 47696156627). This entry names new candidates in a fixed order; for each country the
first candidate that PASSES is used and later ones are not read for that purpose (they may be printed). D1 is NOT
reinterpreted: its registered check stays failed; E1 below is a separate entry with its own check.
1. Source O (OECD data explorer, SDMX REST, free): dataflow OECD.SDD.STES,DSD_STES@DF_FINMARK (dimensions REF_AREA,
   FREQ, MEASURE, UNIT_MEASURE, ACTIVITY, ADJUSTMENT, TRANSFORMATION, TIME_HORIZ, METHODOLOGY), key
   <area>.M.IR3TIB...... (monthly 3-month interbank rate, % a year; the same concept and publisher as the FRED copies
   IR3TIB01GBM156N / IR3TIB01EZM156N the engine reads); URL
   https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_FINMARK,/<area>.M.IR3TIB......?startPeriod=1970-01&dimensionAtObservation=AllDimensions&format=csvfilewithlabels .
   If several series come back for one area, the one with the most observations is taken (all are printed).
2. D2, UK, candidates in order: (a) source O with area GBR; (b) Bank of England Bank Rate, daily series IUDBEDR averaged by
   calendar month (URL as IUMAJNB's with SeriesCodes=IUDBEDR). (b) is NOT a 3-month interbank or bill rate, so it departs
   from 7.10 item 2's definition: even on a PASS it is not used until the 7.14 item 6 procedure is complete (referee and
   the user's yes); it is checked so that the user can decide.
3. E1, euro area (new entry; D1 untouched): source O with area EA20, else EA19, else EA (the first code that returns
   data; chosen by availability). Compared with IR3TIB01EZM156N.
4. Check, the same for every candidate (as 7.10 item 2 and amendment A9): available = observations after 2026-01 and the
   last one within 3 months of the run; overlap = months up to 2010-12 where both the candidate and the series it
   replaces have a value; mean absolute difference at most 0.25 percentage point (no overlap: accepted on definition and
   listed). Printed: overlap months, first and last, mean and largest absolute difference, last observation; no 2011+
   statistic. Run once in GitHub Actions by .github/workflows/gm_d2_check.yml (re-pointed to these candidates), result to
   branch gm-d2-check.
5. Use on a PASS (D2 (a) or E1): in tools/gm_live (in-process, gm/ untouched), gm.panel.rate3m("GB") / rate3m("EZ") takes
   the candidate's value for earning months from 2026-10 on (the first live month), in place of the carried UK rate /
   the German stand-in; months up to 2026-09 keep the values of the frozen record. The live workflow (draft) fetches the
   file each run into the raw store (research/oecd_ir3tib_<area>.csv); a missing file keeps today's behaviour and raises
   the health flag. Running count of rule changes made after a result: unchanged (8); D2 (b) would add one if adopted.
6. On FAIL of every candidate of a country: nothing changes for it; its health flag stays on; the user is told.
RESULT (GitHub Actions run 47697086958, 2026-12-06 20:21 UTC, commit 2939e68, d2_check 2.0.0; branch gm-d2-check):
- D2 (UK): FAIL, no candidate passed. (a) OECD SDMX GBR.M.IR3TIB.PA._Z._Z._Z._Z.N: identical to IR3TIB01GBM156N on the
  300 overlap months 1986-01..2010-12 (difference 0.000), but its last observation is 2026-02: the OECD itself stopped
  the UK series, so "not available". (b) Bank Rate IUDBEDR monthly mean: overlap 432 months 1975-01..2010-12, mean
  absolute difference 0.315 (largest 1.69) > 0.25: FAIL (it would also have needed the user's yes). D2 stays OPEN; the
  UK flag stays on; a further candidate needs a new entry before 2027-01.
- E1 (euro area): PASS. OECD SDMX EA20.M.IR3TIB.PA._Z._Z._Z._Z.N, 395 rows to 2026-11; identical to IR3TIB01EZM156N on the
  204 overlap months 1994-01..2010-12 (difference 0.000). Adopted as registered (item 5): tools/gm_live/rates.py
  ADOPTED EZ = True; record.py runs the engine inside rates.spliced (rate3m("EZ") takes the EA20 value for months from
  2026-10; earlier months are the engine's own); the two live drafts fetch research/oecd_ir3tib_EA.csv after the macro
  refresh (continue-on-error). With the drafts off nothing changes (live.py does not use it). Test on the real store
  with an invented EA file (scratch only): GATE R and GATE CONTINUITY PASS unchanged; 2026-10 returns identical (the
  October excess return reads the September rate, which is not spliced). Health flag ez_rate becomes a note when the
  file covers the decision month. D1 is not reinterpreted.
- RECHECK R-M1 (2026-12-07, RECHECK_STEP1_RECORD.md a7a0e08): label bumped to gm_live-2.1.0 (the E1 code state). sha256 now: record.py e6117e09892d955f, rates.py 90b9859ee875d945, week.py bb96c3141235738e, gm_live.yml.draft 72ea5b4981697c38, gm_week.yml.draft f3e14c11c8662b54, gm_site.yml.draft 6e977197dffd5d85, tests/gm_record_smoke.py 84cc4430c315a6da, tools/gm_d2_check/d2_check.py d0d012a80a7891aa. R-S3: the swap starts with rate months from 2026-10, so it first changes earning month 2026-11 (the October excess return reads the September rate). Trend page text no longer types the market count (R-S2).

## Strategy record: live returns of the ten lines, weekly estimate, health flags, two data entries, simple pages (registered 2026-12-06, BEFORE any code and before any number named here)
Plan v1.1 step 1 (docs/research/monitor/MONITOR_AND_STRATEGY_PLAN_v1.1_2026-12-06.md, sections 2, 4, 6, 9; the user's go
2026-12-06). No rule, weight, threshold, market, label or verdict of any book, pod or card rule changes. The frozen record
(gm/site_data/series.csv, 1975-01..2026-09) is not touched. Nothing here is switched on by this entry: the new code runs
only after an independent check and after the draft workflows are copied into .github/workflows (TESTING_PROTOCOL 7.14
item 6: the checker is the referee; the session lead proposes, never approves). gm/ files are NOT edited: every live
data entry below enters in-process inside tools/gm_live (as gm_engine.Cut and repairs2 do), so engine_ref.json, the
freeze record's gm file hashes and every PC job stay valid. Name of the live engine: "gm-2.2.1 + live data entries v1"
(label gm-2.2.2-live); config.ENGINE_VERSION stays gm-2.2.1 for every design and holdout path.
1. The ten lines, live (definitions = the frozen record's, tools/bbgq/lib/site_export.py 1.0.0 and the job
   gm_site_export_v1): book = the A2-final book gm.config.A1_INCUMBENT (gm-2.0.4-candidate-x1) at k = 1
   (gm.execution.run_k1, seal=None), net; base = gm.config.BASE (gm-1.2.4) at k = 1, net; trend, carry, econ, value =
   A1_INCUMBENT with parts {"alone": [(pod, "*", "*")]} at k = 1, net (each pod alone, own costs, own 10% scaler);
   c2r1, c3r2, c4r1, c4r5 = the four watch-list card rules at their B2 held size (holdout.card_nets on holdout._view:
   b2_batch.card_rules + rule_run at k = 1, card 4 R1 by holdout.card4_r1); spx = the panel's eq_us_spx excess return;
   cash = the panel's US cash rate (gm.panel.build's fourth value). All in excess of cash, as in series.csv. Inputs: the
   free data the monthly workflow refreshes (no vendor cell, added = {}; the 14 MSCI-source stock markets on the country
   fund path, as the "Site v4" item 5 addendum). Card inputs live: the same 19 files card_inputs.FILES names, read from
   the refreshed raw store and parsed without the 2010-12-31 drop (holdout._parse_open); no lock check (LOCK_CARD_v1 pins
   the 2026-11-01 files; live months need newer ones); each file's sha256 is written in the run record. The FX values,
   TB3MS and LSEG forward earnings stay empty, as in the holdout run (the four rules read none of them).
2. Earning months. Live returns are recorded for earning months 2026-10 (earned by the 2026-09 decision, the last
   holdout decision) through the run's decision month as gm_live defines it (tools/gm_live/live.py decision_month). A
   month after the decision month is not recorded.
3. GATE R, returns continuity (per line, before a line's live months count): over the 189 months 2011-01..2026-09, this
   run's monthly value against series.csv's column: (i) every month with a value in series.csv has one in this run;
   (ii) if series.csv's column has at least 24 non-zero months in the window: Pearson correlation >= 0.99 (the bar the
   book's gate already uses); (iii) otherwise: every month within 0.0005 (0.05 percentage point) of series.csv.
   Printed with it, not gated: months compared, non-zero months, largest and mean absolute monthly difference. No other
   2011+ statistic is printed. A line that fails keeps being computed; its live months are recorded "held, not verified"
   (item 4). The thresholds are not changed after a result.
4. Ledger of returns: file returns.csv on branch gm-live-record (append-only, never force-pushed; the positions ledger
   ledger.csv.gz is unchanged in format and rules). Columns month, period, line, ret, status, reason, run_utc, tool; one
   row per earning month and line (the ten lines + spx + cash); ret printed with 8 decimals, empty when it cannot be
   computed. status = "official" when all of: the line passed GATE R this run; the positions gate (GATE CONTINUITY of
   "Site v4" item 5 and its addendum, unchanged) passed this run; every market the line held into that month has a
   return in it (a market held without a return contributes 0 in the engine); the holding was not cut at month-end for
   want of the next month's first trading day. Otherwise status = "held, not verified" and reason lists every failed
   check in plain words. spx and cash: "official" when a value exists. Each run recomputes every recorded live month: a
   (month, line) with no row gets one (period "live"); one whose newest row differs (status changed, a value appeared or
   vanished, or the value moved by more than 0.00005) gets a new row (period "live-restated"); old rows are never
   rewritten; months after this run's decision month are left as they are. A run whose positions gate fails still
   records returns, all "held, not verified" with that reason (the positions ledger is not written, as now).
5. Data entry D1, euro-area 3-month rate (TESTING_PROTOCOL 7.10 item 2). Replacement: IR3TIB01DEM156N (OECD via FRED,
   Germany 3-month interbank rate = a 3-month interbank rate of the euro from 1999; free; already fetched by the macro
   workflow and continuing past 2026-01). gm.panel.rate3m("EZ") already splices it in where IR3TIB01EZM156N is missing
   (panel.py: first(EZ, DE)), so it is in force from 2026-02 and no code changes. Check as registered: mean absolute
   difference against IR3TIB01EZM156N on the overlap months up to 2010-12 only, at most 0.25 percentage point; the
   result is appended below this entry before any other use. If the check fails, the W5 data flag for the euro rate
   stays on and the user is told; nothing is switched.
6. Data entry D2, UK 3-month rate (7.10 item 2): NOT chosen in this entry. Need: a free sterling 3-month interbank or
   Treasury bill rate, monthly, continuing past 2026-01, with overlap up to 2010-12 for the 0.25-point check (or listed
   as accepted on definition), fetched by the monthly workflow. The Bank of England and FRED hosts cannot be reached from
   the build session, so no series code could be checked. Until a later entry registers it, the W5 flag "UK 3-month rate
   carried forward" is on, with the month the carry stops (the OECD series' last month + 12: 2027-01; from the 2027-02
   decision fx_gbp, bd_gb_10y and st_gb_5y lose their excess return and eq_gb_ftse falls back to the US rate).
7. Data entry D3, gap fill from the daily files (tested as R18 in gm_repairs_v2; adopted for the live record under
   7.14 item 6). For market-months from 2026-12 on only (the first month with no recorded result at this entry), a month
   that gm.panel.Y reads as missing for a commodity symbol that has a daily file (D_<symbol>.csv) is filled with the last
   daily close of that month, when (a) the daily file has a close on that month's last NYSE day (the ^GSPC dates) or
   later, (b) the month is after the monthly file's first bar, and (c) the symbol's match rate is at least 95% within
   0.5% over all months where both exist (repairs2 MATCH_TOL / MATCH_MIN). Unlike R18 a month after the monthly file's
   last bar counts as missing (live months are where the gaps now are). Months before 2026-12 are never filled, so the
   frozen record, both gates and every recorded month stay as they are. Each run prints the filled market-months and the
   book's latest monthly return with and without the fill (old result beside the new, 7.14 item 6 (b)). Running count of
   rule changes made after a result (7.14 item 6 (d)): 6 (this one: its effect on history was seen in gm_repairs_v2).
8. Weekly estimate (draft workflow only). Every Saturday, for each line: the positions of the latest decision on file
   (the engine run on the refreshed data, decision month = the latest complete month) marked with free daily price
   returns (gm.daily.build through gm.execution.price_returns; for the 14 MSCI-source stock markets the country fund's
   daily price, D_<fund>.csv, turned into local currency with the currency's daily change where gm.daily has it, else
   left in dollars and flagged): "month so far" = trading days after the trade day (the first NYSE day of the month)
   through the latest day; "this week" = trading days after the previous Friday through the latest day, not before the
   trade day. Estimate = held size x sum over markets of position x compounded price return (card rules at their B2
   held size; card 4 R1 from holdout.card4_r1 on the extended days). Left out and said so: carry income, interest on
   cash and trading costs (card 4 R1 includes its costs). Share of risk covered = sum of |position x volatility| over
   markets with a price on the latest day / sum over all held markets. Written to branch gm-live-week (force-pushed);
   never written to the ledger; the official monthly figure replaces it, and the gap between the last estimate of a
   month and the official figure is shown once.
9. Health flags (WORKFLOW W5), written each run to the status branch (status.md and health.json): (a) data: markets held
   without a return in the latest month, daily prices older than 7 days at the run, decision month behind the last
   ended month, card input files whose latest observation is older than their registered lag allows, the UK and euro
   3-month rates carried forward (and when the carry stops), days filled by D3; (b) live results against the registered
   bands of 7.10 item 5 (every line: live rolling 36-month mean net return below the 10th percentile of its design-era
   rolling 36-month means) and 7.14 item 2 (the book: live rolling 36-month net Sharpe below the 10th percentile of
   36-month Sharpes drawn by the item 1 bootstrap of the holdout months); evaluated only once 36 live months exist,
   until then shown as "waiting, n of 36 live months" and not computed; (c) each rule's own stop conditions of 7.10 item 5
   that apply to a live line: card 2 R1, WALCL higher than 12 months earlier (C2-D1 failed, so no short-rate part);
   card 3 R2, FEDFUNDS 12-month range below 0.50; the standing notes "undecided (falsifier holds)" for card 3 R2 and
   card 4 R5 (7.14 item 4); Trend's breakdown line and Carry's funding break were not opened by D6 / D4 (none). A flag
   leads to a review; it never changes a position.
   [item 5 result, 2026-12-06, after commit a7cbf2f, the first number computed under this entry] D1 check on branch
   macro-data 264d0a2 (IR3TIB01EZM156N sha256 edc2f757296bea0c..., IR3TIB01DEM156N 2f09eb1bf24ce950...): overlap months up
   to 2010-12 = 204 (1994-01..2010-12); mean absolute difference 0.394 percentage point (largest 2.66) > 0.25: D1 FAILS
   as registered. Printed beside it, not adopted: on the 144 euro months 1999-01..2010-12 the two series are identical
   (difference 0.0000); the whole gap is 1994-98, when the German rate was a mark rate. Reading the check on 1999+ only
   would be a change made after the result (7.14 item 6: referee and the user's yes), so it is NOT made here. Effect:
   none on positions (the engine has spliced the German rate into the euro rate since 2026-02, as frozen in panel.py);
   the W5 flag "euro 3-month rate: registered replacement check failed (D1)" stays on, and the euro rate is carried 12
   months after the German series ends.
10. Pages (descriptive). The macro-book site gets one screen each for Book, Trend, Carry, Value, Economic trend and On
   watch: one sentence on what it does; the tools ("futures-style, long and short, with leverage; not built for funds");
   a scoreboard (this week* and month so far* from item 8, last month, since going live, last 12 months, 2011-2026),
   with the S&P 500 beside it, each line plus interest on cash as on the rule pages now; one chart of $100 grown with
   Live / 1 year / 5 years / All; holdings by market (no fund names); the health flags; the existing write-up collapsed
   under it. Navigation: Home | Situations | Time machine | Track record || Book | Trend | Carry | Value | Economic trend
   | On watch | More (Episodes, Technical record). Home, Situations, Time machine and Track record are the monitor's
   (another track; built from gm_site/web/monitor/ and macro/site_data/monitor/*.json when present, else a plain "being
   built" page). Fund names leave the strategy pages (plan S7); portfolio.html forwards to book.html. Every number on a
   page comes from data; losses are shown; no macro commentary, no fund advice.
11. Tests: smoke tests for the gates, the ledger, the data entries (truncation: cutting the inputs at a date leaves every
   earlier filled value unchanged; reproduction: with the entries on, every panel cell and every line before 2026-12
   equals the run with them off), the weekly estimate and the pages; tests/run_tests.py must print ALL TESTS PASSED.

Code and cloud gates (2026-12-06; entry a7cbf2f and D1 result d0b49b0 BEFORE the code; NOT ACTIVE: nothing new in
.github/workflows, nothing dispatched; gm/ files unchanged). tools/gm_live/record.py gm_live-2.0.0 (sha256
9c3aa3bffef98465...; live.py 1.2.0 imported unchanged), tools/gm_live/week.py gm_live-week-1.0.0 (eefa8c2664ea3167...),
drafts tools/gm_live/gm_live.yml.draft v2 (93a853b6c424be59...; runs record.py; pushes returns.csv and lines.json to
gm-live-record, health.json to gm-live-status), tools/gm_live/gm_week.yml.draft (68ce373a1cd5af79...; Saturdays 13:41
UTC -> branch gm-live-week), gm_site/gm_site.yml.draft v2 (6e977197dffd5d85...; copies the four live files in), site
gm_site-5.0.0 (build.py 603143017ff69aa1..., live.py 685c2f2a4d103cd4..., web/strategy.js c85cb7e0bf072416...), smoke
test tests/gm_record_smoke.py (edad4d2d058e9bbb...; 28 checks) + tests/gm_site_smoke.py v5 checks; tests/run_tests.py
ALL TESTS PASSED. Closed in the code: card inputs live = card_inputs.Inputs built without the lock check over
holdout._parse_open of the refreshed files (a missing file parses empty and raises the card-input health flag);
pods alone through gm.execution.run_k1 with parts {"alone": [(pod, "*", "*")]} (holdout.run's call, without the token);
cards through holdout._view + card_nets (no token check in either); the positions part of record.py calls live.py's
functions unchanged (gate, ledger, status), so the positions ledger is written exactly as by live.py; on a positions
FAIL the previous ledger is copied through unchanged, returns are still written (held) and changes.json tells the
workflow what to push. TWEXMMTH (ended 2019-12, the card rules switch to DTWEXBGS) is not counted as a stale card input.
GATE R on branch macro-data 264d0a2 (data to 2026-10-30, no vendor or MSCI file): book corr 0.99586 (largest monthly
difference 0.01136, mean 0.00135), base 0.99587, trend 0.99570, carry 1.00000 (identical), econ 0.99780, value 0.99266,
c2r1 / c3r2 / c4r1 / c4r5 1.00000 (identical; 174 / 110 / 57 / 115 non-zero months), spx and cash identical: all 12
PASS; the positions gate PASS as in live.py (correlation 0.99586). Every difference comes from the 14 stock markets on
the fund path. Decision month on that store 2026-09 (no live month: the October T-bill rate is not in it). Live path
tested with one invented TB3MS row for 2026-10 (test only, never committed): 12 rows for 2026-10, all ten lines "held,
not verified" with "holding cut at the month-end" (the store ends 2026-10-30, so November's first trading day is
missing) and spx / cash official; a re-run appended nothing. D3 reproduction on the real store: returns.csv and
ledger.csv.gz identical with the fill on and off (nothing is filled before 2026-12). Weekly estimate on the same store
as of 2026-10-31: works; risk covered 2-35% because FRED daily yields and FX rates lag the latest day (as registered:
"price on the latest day"). NOT tested: the drafts on GitHub runners, a live month with refreshed data, a real D3 fill.
Amendment A (registered 2026-12-06 after the independent check docs/research/weakness_check/checks/CHECK_STEP1_RECORD.md,
BEFORE any code change below and before any number named here; no live return exists yet, so no result is affected;
the checker is the referee under 7.14 item 6 and approved S1 and the D3 guard in the check):
A1 (check S1, amends item 4). The run-level checks (GATE R and the positions gate) decide the status only of a (month,
line) that has no row yet or whose value moved by more than 0.00005 from its newest row. A month whose newest row is
"official" and whose value is unchanged keeps that row, whatever the run-level checks say this run (a failed run-level
check is still shown in status.md and health.json). The month's own checks (a market held without a return, the
holding cut) are evaluated every run.
A2 (check S2, amends item 4). On a "held, not verified" row a change of the reason text is also a restatement (new row).
A3 (check S5, amends item 7, D3). A fill also needs the daily file's last close inside the month to be dated on that
month's last NYSE day or on one of the two NYSE days before it; otherwise no fill. Every filled market-month is named
in the reason column of the affected months of every line (status unchanged), and the old-beside-new line is printed
for all ten lines (check S4).
A4 (check S9, amends item 8). The weekly estimate uses the decision month of gm_live (live.decision_month); if the
month after it is not the current month, the page says "no estimate yet". The draft schedule moves from Saturday to
Tuesday 13:41 UTC (FRED's daily yields for Friday and the weekly H.10 rates are then out). "This week" becomes "last
week" = the most recent complete Monday-Friday week (trading days after the Friday before it through its Friday), not
before the trade day; "month so far" runs to the latest trading day. Each estimate is shown with its share of risk
covered (markets with a price on the window's last day); below 50% it is greyed (check M3).
A5 (check M4). lines.json (latest holdings) is written only when the positions gate passes; otherwise the previous one
is carried through. It carries "positions_gate" and "decision".
A6 (check S3, S12). status.md keeps live.py's "DATA BEHIND" and "Inputs: ... sha256" lines; an error run writes a
health.json with the flag "the last monthly run failed; figures are from the run before".
A7 (check S7, corrects the D1 result paragraph). The 12-month carry applies only where a market reads the German rate
directly (bd_de_10y). fx_eur, st_de_2y and eq_eu_stoxx50 read rate3m("EZ") = first(euro area, Germany) with no carry,
so they lose their excess return the month after the German series stops (or lags two months or more). The ez_rate flag
names these markets and the German series' last month.
A8 (check S8). Running count of rule changes made after a result (7.14 item 6 (d)): 7 before this amendment (5 at 7.14,
+1 the 2026-12-03 addendum to "Site v4" item 5, which took the 14 MSCI-source markets out of the gated cells after the
dry run, +1 D3); 8 with A1 (counted, although no live result existed, as the coordinator asked). REPAIR_PLAN is not
edited here (it is a record of 2026-12-02); this entry is where the count is kept.
A9 (D2, UK 3-month rate; TESTING_PROTOCOL 7.10 item 2; deadline: registered before 2027-01). Candidate, chosen by
availability and definition only: Bank of England series IUMAJNB, "End month level of discount rate, 3 month Treasury
bills, Sterling" (a 3-month bill rate of sterling; free; download
https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&Datefrom=01/Jan/1970&Dateto=now&SeriesCodes=IUMAJNB&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N ,
the same service the macro workflow already reads for cb_gb_yields.csv). Known differences by definition, stated
before any data is read: an end-of-month level, not a monthly average; a bill discount rate, not an interbank rate.
Check (one-off, in a GitHub Actions run, because the build session cannot reach the Bank's site): (i) available = it
has observations after 2026-01 and its last observation is within 3 months of the run; (ii) overlap = months up to
2010-12 where both it and IR3TIB01GBM156N (branch macro-data) have a value; mean absolute difference at most 0.25
percentage point. Printed: overlap months, first and last, mean and largest absolute difference, last observation; no
2011+ statistic. PASS -> a later commit (after this result, referee check) switches on the splice in tools/gm_live:
for months after the OECD series' last month, gm.panel.rate3m("GB") takes IUMAJNB's value of that month (in-process,
gm/ untouched; the 12-month carry then never applies to GB); D2 is closed. FAIL or not available -> no replacement; the
health flag stays on with the result; the user is told before 2027-01; from the 2027-02 decision fx_gbp, bd_gb_10y and
st_gb_5y lose their excess return and eq_gb_ftse falls back to the US rate, as stated in item 6. Another candidate
would need a new entry naming it before its data is read. The check runs once: workflow .github/workflows/gm_d2_check.yml
(push to tools/gm_live/d2_check/** or by hand), result to branch gm-d2-check (status.md); it never touches a ledger.
Code for amendment A (2026-12-06, after 648a70c; NOT ACTIVE except the one-off D2 check): record.py gm_live-2.0.0
(sha256 bdfd49e95e792d50...; A1 unchanged_official, A2 reason restatement, A3 three-day guard + filled months named +
all ten lines old beside new, A5 write_lines, A6 status lines + error health.json, A7 flag texts with the deadline and
the markets at risk), week.py gm_live-week-1.1.0 (bb96c3141235738e...; A4), gm_live.yml.draft (17f4c9b67c0381da...;
also carries the previous lines.json), gm_week.yml.draft (88ebadce5c2c333f...; Tuesdays 13:41 UTC), gm_site build.py
(bc2e4c68e8056942...; check M1: both spellings of the two renamed monitor fragments, page key = fragment stem, current
page marked in the navigation at build; the book's risk shares read from gm.config), web/strategy.js
(824353576f3ab029...; M3 coverage under each estimate, greyed below 50%; S10 sentences built from the data; S11 "†"
and "n/a" on the live windows; N7 cash note), tests/gm_record_smoke.py (7f5956b4d27d2154...; 37 checks, incl. A1-A5,
A9 and the S13 switch-on case) and tests/gm_site_smoke.py (M2: the v5 checks build without the monitor's fragments;
M1 contract against the real folder). D2 check: tools/gm_d2_check/d2_check.py (cda28ea8bf40bf41...), workflow
.github/workflows/gm_d2_check.yml (copy of tools/gm_d2_check/gm_d2_check.yml, 26bc65d1440855c9...). Path changed
before any data was read: the trigger folder is tools/gm_d2_check/** (not tools/gm_live/d2_check/**), because a push to
tools/gm_live/** also starts the live gm_live.yml. Real store (macro-data 264d0a2 + the invented TB3MS row): record.py
writes the same 12 rows as before; week.py as of 2026-10-31 gives the same estimates with coverage per window. Not
changed: S13's switch-on itself; the splice for D2 (only after a PASS). Check N3 applied (the code paragraph follows
item 11).
D2 check RESULT (GitHub Actions run 47696156627, 2026-12-06 20:12 UTC, commit 7ba44a7; branch gm-d2-check): FAIL, not
available. IUMAJNB read (510 rows) but its last observation is 2017-06, so it cannot replace a series that ended
2026-01. Printed beside it: overlap 1975-01..2010-12, 432 months, mean absolute difference 0.485 point (largest 2.77),
which would also fail the 0.25 bar. As registered: no replacement; the UK health flag stays on; D2 is OPEN and the user
is told. A further candidate needs a new entry naming it before its data is read (deadline: registered before
2027-01).

## Site v4 and the monthly paper portfolio (registered 2026-12-03, BEFORE any code, page or number named here)
The user's four asks of 2026-12-03 and her "go build" the same day. Items 1-4 are descriptive (no rule, weight,
threshold, market, data source, label or verdict changes; no gm/ engine change). Item 5 runs the frozen A2-final book on
new months only; it changes nothing in the book.
1. Pages. index.html = a short overview: the book in one paragraph, four rule cards linking to their pages, the current
   portfolio in brief, the test-years result. One page per rule (trend.html, carry.html, value.html, econ.html), each in
   the same order: the idea; what it measures (one line of reasoning per reading); its record against the S&P 500 (full
   history and last five years, with the per-market decision map and the reason pop-ups of Site v3); what it holds now
   and through which ETF; what we found (years it was built on vs years it never saw, and the grade our research gave
   the case for it). portfolio.html = the book's holdings at the latest decision on file, the change from the month
   before, the ETF for each market, and $100 in the book. episodes.html and record.html stay. Text only for reasoning
   and for reading the results; every number shown with what it means. Losses shown.
2. Lines. A rule's line = the rule run ALONE after costs (gm/site_data/series.csv columns trend / carry / value / econ,
   as exported by gm_site_export_v1) plus interest on cash (series.csv cash); the S&P line = spx + cash; the book =
   book + cash. Replaces Site v3 item 2 (the in-book line before costs, which flatters trend: 0.31 against 0.08 alone
   in the test years). No rescaling.
3. Trend against trend funds (descriptive, on spent years, NO rule change): tools/gm_site_data/trend_compare.py writes
   gm/site_data/trend_compare.json from rules_detail.csv.gz (the exported per-market trend positions and readings) and
   AQR's public TSMOM file (branch macro-data 264d0a2):
   (a) like for like by calendar year 2019-2026: our trend alone + cash against the Winton Trend Fund (UCITS, USD I,
       net, as published in its November 2026 monthly report; typed in with the source);
   (b) what-if versions, gross, equal risk per market, each scaled to 10% a year over 2011-01..2026-05 (the AQR file's
       last month): our signal (mean of the signs of 1, 3, 12-month moves) against the 12-month sign alone, each with
       36-month and 6-month sizing; AQR TSMOM scaled the same; return per unit of risk 1990-2010 and 2011-2026 and
       yearly returns 2019-2026 (2026 = January-May for all);
   (c) the in-book trend split by type of market (volatility from the 36-month realised spread of monthly returns;
       labelled approximate; its total is compared with the exact in-book total).
   A version that looks better on 2011-2026 is NOT adopted. A change could only enter as a challenger registered
   under TESTING_PROTOCOL 7.14's rule-change procedure and judged on live months.
4. ETF map: gm/site_data/etf_map.csv, one row per market: the contract the book's returns follow and the closest
   US-listed ETF, chosen by definition only (tracks the same index, contract or currency; if several, the largest; none
   when no fund tracks it; no leveraged or inverse fund), with what differs (currency inside, maturity range, roll,
   cost of shorting). Fixed before any ETF return is looked at. An ETF version of the book's returns is NOT computed
   here: it needs the notional positions, which no export prints yet (a later registered PC export).
5. Monthly paper portfolio (TESTING_PROTOCOL 7.10, live record of the A2-final book gm-2.0.4-candidate-x1 at k = 1):
   new code outside gm/ (tools/gm_live/) and a new workflow (gm.yml stays disabled). Each month after month-end: fetch
   the free data as the macro workflow does, run the book with seal=None (a live run, not a design run), then GATE
   CONTINUITY: for 2024-01..2026-09 every printed market-month's position x volatility by rule equals the PC export
   (gm/site_data/rules_detail.csv.gz) within 0.002 and with the same sign in at least 98% of non-zero cells, and the
   book's monthly net return 2011-01..2026-09 correlates at least 0.99 with series.csv book. On FAIL nothing is written
   and the page keeps showing the latest decision on file. On PASS the new months (after 2026-09) are appended to an
   append-only ledger on branch gm-live-record (restated rows appended with '-restated', never overwritten) in the
   rules_detail format, and the site shows them as live months. An independent check runs before the first live run.

Code and cloud gates (item 5) (2026-12-03; after the entry 031674e; NOT ACTIVE: no workflow in .github/workflows, nothing
run on GitHub, no ledger exists). tools/gm_live/live.py gm_live-1.0.0 (sha256 7f740cd2b624d1d4...), tools/gm_live/__init__.py
(sha256 fb094c5544a89c06...), workflow draft tools/gm_live/gm_live.yml.draft (sha256 2e84eea654a0901235...; copied to
.github/workflows/gm_live.yml only once the gate can pass), smoke test tests/gm_live_smoke.py (sha256 bdc81f256df0d006...;
in tests/run_tests.py, 31 checks). Closed in the code: (a) `python -m tools.gm_live.live OUT_DIR [--raw RAW_DIR]`: panel,
daily returns and the three signals the book reads (gm.panel.build, gm.daily.build, gm.signals econ_scores /
carry_values / value_values; gm unchanged) from the raw store as the macro workflow lays it out; CF.A1_INCUMBENT through
gm.execution.run_k1 with seal=None, NYSE days = the ^GSPC dates; no vendor cell (added = {}). (b) Rows for every month
1975-01..decision month by site_export3 market_frame / long_rows / mk_line (the strings the PC parser stores; columns =
rules_detail, checked). (c) The gate as registered, read strictly: market-months printed in either set 2024-01..2026-09
(a missing line counts 0), values as printed (4 decimals); for EACH of book, trend, carry, value, econ: every cell within
0.002 and the same sign in >= 98% of its cells non-zero in either; book net return (earning month) 2011-01..2026-09 vs
series.csv book: all 189 months present and correlation >= 0.99. (d) Decision month = the latest month before the run's
month whose last weekday is covered by the ^GSPC dates, with an S&P 500 return, returns for >= 90% of the markets that had
one the month before, and a non-zero book position. (e) Ledger = rules_detail columns, deterministic gzip; months
2026-10..decision month not yet in it appended as 'live'; a month whose NEWEST block now differs beyond the gate tolerance
gets a new block 'live-restated' (old rows kept; checked after writing and again in the workflow before the push). FAIL ->
status.md only, exit 1; error -> status.md 'ERROR', exit 2. No 2011+ statistic other than the correlation is printed.
DRY RUN on branch macro-data as it is (264d0a2; last daily close 2026-10-30; not refreshed): decision month 2026-09
(October has no S&P excess return: the 3-month bill rate for October was not yet published on 2026-11-01); 2,013
market-months in both sets, none in one only. book: non-zero 2,010, largest difference 0.0046, 56 over 0.002, same sign
99.05%; trend: 1,992, 0.0046, 56, 98.54%; carry: 886, 0.0002, 0, 100%; value: 714, 0.0003, 0, 100%; econ: 1,897, 0.0003,
0, 98.68%; book correlation 0.99586 (189 months). GATE CONTINUITY: FAIL (the 0.002 rule in book and trend). Cause, not a
bug: all 56 cells are non-US stock indexes (eq_tw 11, eq_au_asx 7, eq_mx_ipc 6, eq_cn 6, eq_za 5, eq_de_dax 4, eq_hk_hsi
3, eq_jp_nikkei 3, eq_kr_kospi 3, eq_gb_ftse 3, eq_in 2, eq_fr_cac 1). gm.panel takes their 2001+ returns first from
msci_manual_gross_local.csv (MSCI gross index in local currency, a manual licensed download that panel.py says is "not
redistributed" and that is kept out of git); the PC export had it (it is one of the 239 frozen free inputs, digest
378d65b0...), the cloud does not, so the panel falls back to the country ETF in local currency and some 1 / 3 / 12-month
trend signs flip. Checks: the same code on the frozen inputs (the repo cache, file list and sizes = engine_ref.json) and on
macro-data plus that one MSCI file (local only, never committed) both reproduce the PC export exactly: 0 cells over
0.002, largest difference 0.0000, same sign 100% in every field, correlation 1.00000. So the registered gate cannot pass
on free public data; nothing is loosened; the workflow is NOT pushed. Also found: the MSCI file ends 2026-09, so live
months would switch these 14 markets to the ETF path even on the PC (a source change inside the record that would need a
data entry). PASS path tested locally only (macro-data + the MSCI file + one invented TB3MS row for 2026-10, test only):
2026-10 appended as 'live' (61 rows), status.md and latest.json written, a re-run appended nothing. NOT tested: the
workflow itself, the macro fetch steps on GitHub runners (Yahoo, FRED key), months with refreshed data.


Addendum to item 5 (2026-12-03, the user's choice in chat after the dry run above, BEFORE any code change or new run):
the monthly run stays in the cloud on free data. (1) The 14 stock markets whose 2001+ returns came from the licensed MSCI
file (gm.panel MSCI_NAME: eq_de_dax, eq_gb_ftse, eq_fr_cac, eq_jp_nikkei, eq_ca_tsx, eq_au_asx, eq_hk_hsi, eq_cn,
eq_kr_kospi, eq_tw, eq_in, eq_br_ibov, eq_mx_ipc, eq_za) are taken out of the per-cell part of GATE CONTINUITY; their
differences are printed, not gated. Every other market keeps 0.002 per cell and 98% same sign, in each of book, trend,
carry, value, econ; the book-return correlation (>= 0.99 over 2011-01..2026-09) stays and still covers the whole book.
(2) Source switch, data entry: from the first live month (2026-10) these 14 markets use the free path the panel already
has when the MSCI file is absent (the country ETF in local currency); the PC export keeps the MSCI path for 1975-2026-09.
The site says so on the portfolio page. (3) Nothing else in item 5 changes. An independent check runs before the
workflow is switched on.
Check and switch-on (2026-12-03): independent check docs/research/weakness_check/checks/CHECK_LIVE.md APPROVED WITH
CORRECTIONS (2 must-fix, 6 should-fix), all applied before switch-on: (1) the ledger push is verified (a failed push
fails the step; gm-live-status then says "LEDGER PUSH FAILED"); (2) the home page shows the newest decision, live
months included; (3) a second run date, the 10th, and a DATA BEHIND warning when the latest complete month lags;
(4) nothing is pushed and the site is not rebuilt when no month was added or restated; (5) latest.json and status.md
carry a sha256 of the raw inputs each month was decided from; (6) the test asserts the reported-only list equals
gm.panel.MSCI_NAME; (7) portfolio-page wording. Note (check): the source switch of the 14 markets also reaches other
markets' econ positions through the risk theme (in the dry run, 18 of 1,452 econ cells 0.0000 vs +-0.0001). Also
applied: the public gm/site_data/rules_detail.csv.gz carried r1 / r3 / r12 of those 14 markets for 2001-2026-09 read
from the licensed MSCI file; tools/gm_site_data/mask_msci.py turns them into directions with flag vendor_return (4,315
rows; positions and scores unchanged; re-run it after any new parse of the PC report). Earlier commits keep the old
file in the repository history. Hashes: live.py gm_live-1.2.0 96cae2c42d05fccd..., .github/workflows/gm_live.yml 6cb7380bc4207c57..., tests/
gm_live_smoke.py 247152de42389b20..., mask_msci.py 8e6c38604a7bec69.... Dry run on macro-data 264d0a2: GATE CONTINUITY PASS (gated cells within
0.0006, same sign >= 98.76%, correlation 0.99586), decision month 2026-09 (DATA BEHIND: the October T-bill rate is not
in that store); the first workflow run refreshes the data. Workflow switched on: .github/workflows/gm_live.yml.

## Site v3: one block per rule, per-market decisions and the metrics behind them (registered 2026-12-03, BEFORE code)

Descriptive. No rule, label, verdict, config or engine version changes. Asked by the user 2026-12-03: the page must flow
(1) rule definitions, (2) the metrics each rule tracks, each with its reason, (3) per rule a performance chart against the
S&P 500 with what the rule was long or short at each point in time, for the full history and for the last five years, with
the latest decision, (4) the reason for a decision = the metrics as they stood then, shown on hover. No break-down into
historical periods on the main page; the tool should run its own paper portfolio so the page always shows what it is doing.

1. Pages: index.html = the four steps above, one block per rule (trend, carry, value, economic trend) and one for the
   whole book; episodes.html = the 14 fixed episodes of site v2 (unchanged content); record.html = the technical record.
2. A rule's performance line = its monthly in-book gross contribution (p_<rule> of the v2 export) times ONE constant per
   rule chosen so that the line's volatility over 1975-01..2026-09 is 10% a year ("as if the rule ran alone at the book's
   level of risk"; before costs; presentation only, no statistic or verdict is read from it; the constant is printed in
   the build log and the unscaled yearly contribution stays in the results exhibit). S&P 500 = the spx column of
   series.csv. Full history on a log scale; last five years = the 60 months to the latest month on file.
3. PC job gm_site_export_v3 (same unlock, pins and gates as gm_site_export_v2, which stay in force; lib site_export3):
   per month and market, (a) the four rules' positions x the engine's volatility estimate (fam_pos x vol) and the book
   position x vol; (b) each rule's score for that market as the engine forms it; (c) the inputs the score is formed
   from, as read at that month-end: trend = the market's own return over the past 1, 3 and 12 months; carry = the carry
   measure (bond: yield minus the last published 3-month rate; currency: local minus US 3-month rate; energy: the roll
   yield after the X1 seasonal step) ; value = the value measure (stock index: dividend yield as lagged; bond: yield
   minus 3-year average inflation; currency: minus the 5-year real change against the dollar) and its rank within its
   group; economic trend = the four theme readings of the market's country (inflation, trade, monetary, risk) with the
   sign each carries for the market's type.
   VENDOR RULE: where the market's return or carry input of that month is an A1 extension cell (vendor data), numeric
   inputs derived from it are not printed, only their direction (-1 / 0 / +1), and the cell is flagged; positions and
   scores are the book's own and are printed. Everything else is formed from free public data. No per-market
   contribution is printed and no return series other than the three trend readings.
   NEW GATES (any FAIL -> STOP before the first data line): the v2 frame rebuilt in the job has the registered POS SHA
   9aa69eb449b633a8... (same state as the v2 run); per month, each rule's per-market positions x vol summed by type of
   market = the v2 frame's exposure by type and rule, and the per-market book positions x vol = its class totals (1e-10
   before rounding); the trend score recomputed from the three printed readings = the engine's trend score; the economic
   trend score recomputed from the printed theme readings and the sign table = the engine's; the printed carry and value
   measures are the frames the engine's carry and value scores are formed from (object identity is not enough: the job
   re-forms the score from the printed measure with the engine's own rule and compares); the share of market-months in
   which a rule's position has the sign of its score is printed per rule (not a gate: the cross-sectional rules mix a
   rank with a sign). Lines parsed back = source; a SHA over the data lines.
4. Latest decision = the positions set at the last month-end on file, labelled with that date (2026-09 until item 5 runs).
5. The monthly paper run (TESTING_PROTOCOL 7.10) that appends live months is registered in its own entry before it
   starts; nothing of it is built under this entry.
6. Site text about a decision is generated from the exported inputs (same numbers as the pop-up), never typed.

Code and cloud gates (site v3, item 3) (2026-12-03; after the entry 4f51a35; NOT RUN on the PC, not deployed):
tools/bbgq/lib/site_export3.py 1.0.0 (sha256 aab796ba314566d4...), job tools/bbgq/jobs/gm_site_export_v3.py (sha256
b17be62c954175af...; LIB_SHA pins holdout.py c5c9e6bc..., site_export.py fa29e3fd..., repairs.py d7a675ca..., site_export2.py
2ce921b3... (all unchanged, already on the PC) and site_export3.py), parser tools/bbgq/site_rules_from_report.py (sha256
351eb1d0242e200e...; not run, gm/site_data/rules_detail.csv.gz and rules_markets.csv not created), interim writer
tools/bbgq/site_rules_interim.py (sha256 d5730ed986c53811...), smoke test tests/site_export3_smoke.py in run_tests (mock
panels; the real gm.signals econ combine on invented theme readings); build_engine packages the lib and the job. The job
keeps sections 1-5 of gm_site_export_v2 and every v2 gate (single-market and split gates included; its own unlock
site_export3.Export3Unlock, a SiteUnlock subclass that never writes a marker), prints no POS line, then the new gates and
`MKT | market | type | country | econ signs`, `MK HEADER` (timing), `MK | yyyy-mm | period | market | book | trend |
carry | value | econ | s_trend | s_carry | s_value | s_econ | r1 | r3 | r12 | carry_m | carry_rank | value_m |
value_rank | infl | trade | monetary | risk | flags`, `MK SHA`, wall time, SITE EXPORT V3 JOB DONE. Closed in the code:
(a) SCORE = the number gm.book.family_positions (default path, the one gm.book.run takes for A1_INCUMBENT) turns into a
block position, READ BACK from the engine's own block positions (score = p x vol x n / 0.40), so trend = mean of the
signs of the 1/3/12-month readings, econ = S['E'] (mean over the four themes of sign x tanh(z / 2), at least two), carry
= 0.5 x cs_rank + 0.5 x sign of the X1-adjusted measure (the average of its rank and sign forms, one block), value =
cs_rank; empty where the engine has no block position (no volatility estimate yet). Consequence: the share of
market-months in which a rule's position has the sign of its score is 1 for every rule by construction (registration
item 3 expected less because it read "score" as the measure); the job also prints carry against the sign of its
measure. (b) Inputs: r_h = lvl(t) / lvl(t - h) - 1 with trend_signal's own level (missing months count 0); carry_m =
x1_seasonal(S['C'] without equities); value_m = S['V'] (bonds, currencies, stock indexes); carry_rank and value_rank
= 'k/n' ascending among ALL markets of the class block with a measure (n = highest carry / cheapest; ties averaged;
'*' = two measures of the class equal that month); theme readings = gm.signals.themes as econ_versions combines them
(country of a stock index or bond; local minus US for a currency, euro = DE; mean of US, DE, JP, CN for a commodity),
computed in the run's own data context (sealed: under gm_engine.Cut at 2010-12-31; holdout: unsealed, gm caches
cleared, behind the token). Country and type map = econ_versions' dispatch (EQ_CC, BD, FX_CC + FX_MACRO, GLOBAL).
(c) Rounding: positions, scores, readings and theme readings 4 decimals; the carry and value measures 6 DECIMALS (not
4: at 4 decimals many carry and value measures tie and the rank could not be read back); masked readings '+1' / '-1' /
'0'. (d) Vendor masking window: r_h where an ('R', k) cell lies in t - h + 1 .. t; carry_m where a ('C', k) cell is
month t, and from the first cell to the END for an X1 market (the seasonal step averages every earlier same-month value);
value_m where a ('V', k) cell is month t; the risk reading wherever an ('R', e) cell of the country's first stock index e
(themes' choice) lies in t - 119 .. t (its 120-month window), passed on to currencies (local or US) and commodities (any of
the four countries); flags vendor_return / vendor_carry / vendor_value / vendor_risk; positions, scores and ranks
always printed. (e) A line is printed where the book or a rule holds a non-zero position; a rule's position is printed
where its score exists. (f) Gates in the order the job runs them (any FAIL -> STOP before the first MK line): EXPORT
CODE PATH (sign trend 1/3/12 without spot, averaged econ, equal weights, no grid / delay / scenario limit); the v2 gates;
V2 FRAME = V2 RUN (POS SHA 9aa69eb4...); per run: SCORE SOURCE (family_positions' volatility = the book's, no alternative
commodity in a block), PER-MARKET SUMS = V2 FRAME (1e-10), TREND SCORE = READINGS (1e-12, also gm.book.trend_signal),
ECON SCORE = THEME READINGS (1e-9, also S['E']), CARRY / VALUE SCORE = MEASURES (the engine's own 'half' and cs_rank
lines per class block, 1e-9), SIGN AGREEMENT (printed, not a gate); EXPORT = SOURCE (MK); SCORES FROM THE PRINTED FIELDS
(added here: the scores re-formed from the printed numbers alone = the printed scores, lines the printed numbers cannot
decide counted apart: a reading or carry measure printed as zero, a '*' rank, a masked risk reading); MASKED | market |
months and MASKED FIELDS PRINT A DIRECTION ONLY. Gates 3-5 run on the unrounded frames in memory; re-forming carry and
value from the printed MEASURES alone is not possible in general because cs_rank ranks every market of the class with a
measure, including markets with no position that month (no line): on the sealed run 2,428 of 9,328 carry and 742 of
8,015 value lines would differ that way, which is why carry_rank was added and the printed-form gate reads the ranks.
Cloud results (sealed free-data run, design months 1975-01..2010-12, added = {}): code path 0 problems; volatility
source diff 0; sums = v2 frame 432 months, max diff 0; trend 15,673 cells, 2.2e-16 (trend_signal 2.2e-16); econ 16,132
cells, 2.2e-16 (S['E'] 2.2e-16); carry 9,339 cells 4.4e-16, value 8,015 cells 4.4e-16; sign agreement 1.0000 for all
four (n 15,457 / 9,211 / 7,276 / 16,107), carry vs its measure's sign 0.9230 (n 9,199); export = source 233,503 cells;
printed form: trend 15,169 compared / 0 differ / 394 not decidable, carry 8,879 / 0 / 449, value 7,979 / 0 / 36, econ
16,121 / 0 / 0; 16,586 MK lines, 62 markets, 3.19 MB of MK text (full PC report estimated ~28,000 MK lines, ~5.4 MB).
Interim files (NOT in gm/site_data; scratch folder x3_interim, first gz line "# interim: sealed free-data run in the cloud,
design months only"): rules_detail.csv.gz 560,756 bytes, 16,586 rows (sha256 52bddd6e0d5bea00...), rules_markets.csv 62
markets (1759b93e7254b417...). The registration is met as written except (a)'s sign-agreement expectation, (c)'s
measure decimals and the added carry_rank field and printed-form gate, all stated here.

Addendum BEFORE the code change and the PC run (2026-12-03; independent check docs/research/weakness_check/checks/
CHECK_SITE_EXPORT_V3.md: APPROVED WITH CORRECTIONS, 1 must-fix, 3 should-fix; the checker recomputed 11 market-months by
its own code: 0 differences; vendor masking right for the frozen A1 panel):
1. MUST-FIX. Gate 5 (CARRY / VALUE SCORE = MEASURES) re-forms the scores from the PRINTED measure frames carry_m and
   value_m, as item 3 registered ("from the printed measure"), not from the engine's S['C'] / S['V'] frames; carry_rank
   and value_rank are computed from carry_m and value_m. As built, the printed value_m was tied to no gate (a value_m
   printed one month late passed every gate).
2. New gate LINES = V2 FRAME (MK), on the parsed MK lines alone: per month and type of market, the sum of the printed
   book field = the v2 frame's {class}_net and of each printed rule field = {class}_{rule}, tolerance 5e-5 x lines
   summed + 1e-9, every month START..E (a month with no line sums to 0). Catches whole lines labelled with the wrong month,
   which no job gate caught (the site build's check would have).
3. New gate NO MASKED RISK READING: the job STOPs if any line carries vendor_risk. The frozen A1 panel holds no
   stock-index return cell (its cells are gold and corn returns and the WTI carry), so none is expected; a masked risk
   reading could otherwise be worked back from s_econ and the other three readings (to about 3e-4).
4. Site side (no job change; gm_site/rules.py and index.html): places in the group come from the printed k/n
   (place = n + 1 - k); "cheaper / dearer half" from the sign of the value position; a reading printed as exactly 0 is
   shown as "no change or no data" and the trend size follows the count of up and down readings; commodity carry is
   labelled "% a year" and, for natural gas and gasoline, as above or below its usual level for the season.
Everything else in item 3 and the builder's paragraph is unchanged. New hashes are recorded below once the code is
changed; the re-check runs before the PC run.
Code (addendum items 1-3, 2026-12-03): site_export3.py 1.1.0 (sha256 a76673a2e094defc...), job gm_site_export_v3.py
(sha256 f54f979bba7a40a2...; LIB_SHA re-pinned for site_export3.py only), interim writer site_rules_interim.py (sha256
a5e7559a8b83e8cd...), parser unchanged (351eb1d0...). Smoke tests: SITE EXPORT3 SMOKE OK (new check: LINES = V2 FRAME passes on the
printed lines and fails with every line a month late or one field moved by 0.01; gate 5 fails with value_m or carry_m
printed a month late; value ranks = ranks of the printed value_m; a planted risk mask is counted), SITE EXPORT2 SMOKE OK.
Cloud rerun (sealed design months): every gate PASS; LINES = V2 FRAME 432 months, 8,640 cells, max diff 8.6e-4 within
5e-5 x lines, 0 failures; no masked risk reading; interim files byte-identical to before (52bddd6e..., 1759b93e...), as
the checker found (ranks unchanged).
Re-check (docs/research/weakness_check/checks/RECHECK_SITE_EXPORT_V3.md, independent, ~135k tokens): APPROVED, no
must-fix. Gate 5 now fails a carry_m / value_m printed a month late (passed under 1.0.0); ranks, MK lines (sha 7e56c899...)
and the interim files unchanged; LINES = V2 FRAME catches every line a month late or early, each of 62 markets' lines a
month late, 186 of 186 wrong-type pairs and 98.7% of single lines a month late (misses: positions below 1.1e-3); its
tolerance is the exact 4-decimal worst case; NO MASKED RISK READING stops the job on a planted stock-index cell; all five
pins match. QUEUED on the PC 2026-12-03 (lib site_export3.py and job written, read back, sha256 compared).
RAN on the PC 2026-12-03 (report tools/bbgq/results/gm_site_export_v3.txt, sha256 2d46115397cedf95..., 5.6 MB, 690 s,
error file empty). Every gate PASS: the v2 gates and V2 FRAME = V2 RUN (9aa69eb4...); per run SCORE SOURCE, PER-MARKET
SUMS = V2 FRAME (max 0.0), TREND (2.2e-16), ECON (2.2e-16), CARRY / VALUE from the printed measures (4.4e-16); EXPORT =
SOURCE (MK) 28,672 lines, 621 months 1975-01..2026-09, 62 markets, 405,053 cells, 0 mismatches; SCORES FROM THE PRINTED
FIELDS 0 differing (trend 26,929 / carry 14,402 / value 12,604 lines compared); LINES = V2 FRAME 621 months, 12,420
cells, max 9.0e-4, 0 failures; NO MASKED RISK READING 0 lines; MASKED FIELDS PRINT A DIRECTION ONLY (cm_corn 318 months,
cm_gold 248; 0 numbers in a masked field). Sign agreement 1.0 for every rule (by construction); carry against its
measure's sign 0.923 design, 0.935 holdout. MK SHA a91cfa5d7a4d4c05... Parser: gm/site_data/rules_detail.csv.gz
(sha256 3b3edefc91a09be0..., 28,672 rows: design 17,143, holdout 11,529) and rules_markets.csv (62 markets). Site build
gm_site-3.1.0: the per-market positions add up to the positions file (worst 0.0009, within the 4-decimal rounding);
the per-market grids and the reason pop-ups now show for every month 1975-01..2026-09; GM SITE SMOKE OK, SITE EXPORT3
SMOKE OK.

## Site v2: white paper, macro context, positions export (registered 2026-12-03, BEFORE the code, any episode figure and any run)
User 2026-12-03: the site is "too detailed and contrived"; she wants "something simple, logical and presentable" that
"stem[s] from context, like at a certain period in time, what was happening at macro level, indicated by what index and
therefore which trade was made", like a white paper. Descriptive only: no rule, label, verdict, config or engine change.
1. Pages. index.html = the white paper (the idea, how it works, the strategy in historical episodes, results, limits);
   record.html = the technical record (today's page: tables, register, checks), linked from the paper. Same encrypted
   data file and password.
2. Episodes, fixed NOW by macro history, before any episode return or position of the book is computed; every episode
   is shown with its result whatever it is; none is dropped or re-dated after results:
   1979-10..1982-08 Volcker shock | 1987-08..1987-12 the 1987 crash | 1990-07..1991-03 Gulf War oil spike |
   1992-06..1993-03 European currency crisis | 1994-01..1994-12 bond rout | 1997-07..1998-12 Asian crisis, Russia, LTCM |
   2000-03..2003-03 dot-com bust | 2007-07..2009-03 global financial crisis | 2011-05..2012-07 euro debt crisis |
   2014-06..2016-02 oil collapse and dollar surge | 2016-03..2019-12 calm years | 2020-01..2020-12 Covid |
   2021-06..2022-12 inflation and rate hikes | 2023-01..2026-09 latest years.
   Featured with a full panel (named now): Volcker, 1987, dot-com, financial crisis, Covid, inflation 2021-22.
3. Macro context series (public, branch macro-data): S&P 500 level (Yahoo ^GSPC), US 10-year yield (DGS10), federal
   funds rate (FEDFUNDS), US CPI year on year (CPIAUCSL latest vintage: context only, not a signal), WTI oil
   (WTISPLC), gold (GOLD), US dollar index (TWEXMMTH to 2005-12, DTWEXBGS after, chained at 2006-01), unemployment
   (UNRATE), NBER recessions (USREC). Builder tools/gm_site_data/context.py -> gm/site_data/macro.csv.
4. Positions shown: risk exposure = position x the engine's own volatility estimate, summed by asset class (stocks,
   bonds incl. 2-5 year notes, currencies vs the dollar, commodities) and by part (trend, carry, value, economic
   trend); and the six markets with the largest absolute risk exposure each month (name, sign, size). These are the
   book's own positions; no vendor value. NO per-market return or contribution is shown.
   Interim source (design months only): the sealed free-data run in the cloud (gm_engine.run seal=True, gm.book.run
   with A1_INCUMBENT; month-end target positions); it differs from the book as run in the 4 admitted Bloomberg
   commodity cells. Final source: PC job gm_site_export_v2 (all months 1975-01..2026-09, the A2-final book as run and
   the holdout run, the gates and unlock of gm_site_export_v1 / gm_repairs_v1; nothing written to the marker), which
   also prints monthly gross contributions by asset class and by part inside the book and monthly costs (gate: they sum
   to the monthly net of gm/site_data/series.csv). When it has run, the interim file is replaced entirely.
5. Episode figures: compounded book return above cash, S&P 500 above cash, each part alone (series.csv), the positions
   of item 4, the indicators of item 3. Text claims about positions are checked against the position file by a script
   test before publishing.
Code and cloud gates, item 4 (2026-12-03; entry 3563ad1 before the code; NOT RUN, not deployed): tools/bbgq/lib/
site_export2.py 1.0.0 (sha256 2ce921b3a63c7d86...), job tools/bbgq/jobs/gm_site_export_v2.py (sha256 abe72e931191c58e...;
LIB_SHA pins holdout.py c5c9e6bc..., site_export.py fa29e3fd..., repairs.py d7a675ca..., site_export2.py), parser
tools/bbgq/site_positions_from_report.py (sha256 656a88135f9c0534...; not run, gm/site_data/positions.csv not created),
smoke test tests/site_export2_smoke.py in run_tests (mock panels; the parser on a mock report). Gates (STOP before any
POS line): gm_repairs_v1's steps 1-2 (freeze record, marker present, holdout report lines, pins, gm code and data,
freeze items, A2 / Core v1 reports, free inputs; card inputs not read), free arm, A1 PANEL ID, A2-final book as run
(diag_a2.as_run); book structure (every market eq_/bd_/st_/fx_/cm_ or sp_; sp_* hold no position and no family
position; families = trend, carry, value, econ*; no held market without a volatility estimate; no delay / scenario
limit / grid); repairs.decompose replication (positions and fam_pos re-formed = the engine's, 1e-10) on the sealed and
the holdout run; Export2Unlock (a subclass of site_export.SiteUnlock: its checks, its own log line, never writes a
marker); holdout panel = A1 panel; unsealed = sealed (net k = 1 to 2010-11; pos, pos x vol and each fam_pos to
2010-12, 1e-12); window E = 2026-09; the six CRITERION lines; A1 cells end <= 2010-12; per month c_* sum = gross and
p_* + caps - costs = net (1e-10); spliced net = series.csv book for all 621 months (5e-9, same missing pattern); POS
lines parsed back = source. Closed in the code: (a) splice as series.csv: line t <= 2010-12 from the sealed run, 2011-01..E
from the holdout run, so line 2011-01's returns are earned by the holdout run's 2010-12 position (gated equal to the
sealed one shown on line 2010-12); (b) exposures signed (sum over the class of position x vol, vol = out["vol"], the
annualised estimate the engine sizes with); part exposures use fam_pos (one cap shrink per month), class totals use pos,
so totals minus the four parts = the caps leftover; (c) top six by |pos x vol| of the book position, ties by market key,
fewer than six printed as empty fields; (d) costs = gross - net (trading, rolls, EM borrow, as R17); caps = gross - sum of
the part contributions; (e) the 621 book values are carried in site_export2.BOOK_REF (sha256 5d515bf0790d3ecc...; taken
from gm/site_data/series.csv sha256 a6c84109de8b16d2...); (f) line format, after the timing statement in POS HEADER:
`POS | yyyy-mm | period | eq_trend | eq_carry | eq_value | eq_econ | bd_.. | fx_.. | cm_.. (16, 4 decimals) | eq_net |
bd_net | fx_net | cm_net (4) | top1..top6 'market:+0.0000' | c_eq | c_bd | c_fx | c_cm | p_trend | p_carry | p_value |
p_econ | caps | costs (6 decimals)`; then `POS SHA | <sha256 of the POS lines joined by newlines>` and SITE EXPORT V2
JOB DONE. Exposures empty in months with no position; returns empty where the book has no gross return. build_engine
packages site_export2.py and the job. PC lib files new: site_export2.py only (repairs.py, site_export.py, holdout.py as
deployed for gm_repairs_v1).

Pages built (2026-12-03, gm_site-2.0.0; after the entry 3563ad1): gm_site/web/index.html = the paper (summary, Exhibit
1 = growth of $1 with the 14 episode bands, the four rules each with a worked example, the five steps from rules to a
portfolio, six episodes told in full with indicators / holdings strip / result, a table of all 14, results by period,
the S&P's ten worst quarters, each rule's contribution, what can go wrong, how it was tested); gm_site/web/record.html
= the page of site v1 (same data file; the unlocked key is shared for the browser session). Data: gm/site_data/macro.csv
(tools/gm_site_data/context.py macro; 633 months, macro-data 264d0a2), gm/site_data/positions.csv (INTERIM: the sealed
free-data cloud run, design months; its first line says so; replaced by the PC export), gm/site_data/episodes.json (the
registered list with its text). gm_site/paper.py fills every figure in the text from series.csv / macro.csv (tokens)
and REFUSES the build when a verb's sign is wrong ("gained" on a loss), when a position claim fails, or when a 'held'
text covers months without positions; position claims = the class's net exposure, or one rule's exposure in the class,
has the stated sign in at least the stated share of held months. Closed here: (a) episode return = the compounded
monthly net k = 1 return above cash, first to last month inclusive (book and S&P columns of series.csv); (b) held
during month m = the positions set at month-end m - 1; (c) panel window = 12 months before the episode to 3 after;
(d) strip colour = |exposure| against that class's own 90th percentile over all months on file, size words by its
terciles; (e) worst quarters = complete calendar quarters; (f) the contribution exhibit and the cost sentences copy
the PC reports gm_repairs_v1 (R17 means) and gm_repairs_v2 (R13); (g) DEPARTURE from item 5: "each part alone" is not
shown inside episodes, because the stand-alone series pay their own costs and scaler and mislead there (gm_repairs_v1
R17); in-book contributions by part follow with the PC export; (h) the Covid and 2021-22 episodes carry no 'held' text
and no position claim until the PC export provides their months. Tests: tests/gm_site_smoke.py (registered episode
list and dates, tokens, claims, refusals, held-month rule, worst quarters by pandas, no outside resource in either
page).

Addendum BEFORE the PC run and before the code below (2026-12-03; independent check docs/research/weakness_check/
checks/CHECK_SITE_EXPORT_V2.md: APPROVED WITH CORRECTIONS, one must-fix): (1) in a month in which a class holds ONE
earning market, c_<class> is that market's own contribution, which item 4 forbids (found: the commodity class is the
AQR basket alone in 1975-01..1986-02 on the free panel). Allowed only where the month is a design month (<= 2010-12)
AND that market's return is a free-data cell, not an A1 extension cell. New gate: the job prints per class `SINGLE-MARKET
CLASS MONTHS | class | n | first..last | market keys` and STOPS before any POS line if such a month lies after 2010-12
or inside an A1 return extension of that market (cells ("R", market), first..last plus one month). The site shows class
contributions only summed over an episode or longer and names the single-basket span in its notes. (2) New gate on the
split by rule (the identity gates cannot see a wrong lag or grouping there): in months whose positions, set at t - 1,
were not capped (engine positions = total x scaler within 1e-14), |caps| <= 1e-12; in uncapped decision months each
class total = the sum of its four parts within 1e-12; the sealed run must have at least one such month. (3) Parser:
621 rows, last month 2026-09, no market twice in one row's top six. (4) Any unexpected error at the unlock stops with
scrubbed frames. The lib is unchanged (pin 2ce921b3...); the job and parser hashes change and are recorded below.
Notes taken from the check for the site text: exposures are stand-alone risk summed with signs, so longs and shorts
inside a class cancel; a positive currency exposure is long the foreign currency against the dollar; bonds include the
2-5 year notes; the caps term is an attribution leftover, not a cost; the first trading day of January 2011 on the
positions of November 2010 is on no line (as in series.csv).

Corrections applied (2026-12-03, after the addendum; NOT RUN): job tools/bbgq/jobs/gm_site_export_v2.py sha256
1c7880a44ebf1611... (was abe72e93...): single_market_months / single_gate / split_gate before "PASS SITE EXPORT V2
GATES", unexpected unlock errors stop with scrubbed frames; parser tools/bbgq/site_positions_from_report.py sha256
3307d8e10e93bac3... (was 656a8813...): 621 rows, last month 2026-09, no market twice in one top six; lib
site_export2.py unchanged (2ce921b3...). Closed in the code: a class "earns" through a market in month t when the
position set at t - 1 is non-zero and the market has an earned return in t; "not capped" = max over markets of |engine
position - total x scaler| < 1e-14 in a month with positions (repairs.book_scaler); the sealed run must have at least
one uncapped earning month, the holdout run need not. tests/site_export2_smoke.py: the single-market months by hand,
both gates PASS on the mock, STOP with no POS line on a planted single-currency holdout month and on a single-market
design month inside an A1 return extension, the split gate FAILS on contributions lagged one month more (which the
identity gates do not see) and on a part grouped into another class, the parser's three new refusals. On the sealed
free-data cloud run (design months, public data): commodities = cm_aqr_ew alone in 134 months 1975-01..1986-02, no
other class has a single-market month; split by rule PASS (217 uncapped decision months, max |caps| 2.8e-17, max
|class total - parts| 5.6e-17).

Re-check of the corrections (same checker, recorded at the end of CHECK_SITE_EXPORT_V2.md): APPROVED to run. QUEUED on
the PC 2026-12-03 08:05 UTC: lib\site_export2.py and jobs\gm_site_export_v2.py written and read back, sha256 identical
to the repo (2ce921b3..., 1c7880a4...); holdout.py, site_export.py, repairs.py on the PC equal their pins.

RAN 2026-12-03 on the PC (report tools/bbgq/results/gm_site_export_v2.txt, sha256 4fa55cc0dd08875c..., 377 s, "SITE
EXPORT V2 JOB DONE", every gate PASS, no STOP line): book structure 0 problems on both runs; R17 replication diff 0 on
both runs; monthly identities on 621 months (5.6e-17 / 2.8e-17); BOOK NET = series.csv book on 621 months (max abs diff
5.0e-09 = the rounding of the 8-decimal file); EXPORT = SOURCE; SINGLE-MARKET CLASS MONTHS: none in any class (on the
A1 panel the commodity class has at least two earning markets every month; the free panel's 134 basket-only months do
not occur), so the site needs no single-basket note and the sentence drafted for it was removed; SPLIT BY RULE PASS
(sealed run 241 / 240 uncapped months, holdout run 308 / 306; max |caps| 8.3e-17, max |class total - parts| 4.2e-17);
621 POS lines, POS SHA 9aa69eb449b633a8.... gm/site_data/positions.csv written by the parser (1975-01..2026-09; replaces
the interim file). Every position claim written on the interim file holds unchanged on the export. Site (gm_site-2.0.0):
'held' text and claims added for the Covid and 2021-22 episodes; per episode "where the result came from" = the
monthly contributions added over the episode, by type of market and by rule, with costs and the position-limit
leftover named; 'source_claims' in episodes.json (sign of a contribution, and whether it is the largest of its group)
are checked at build like the position claims. CORRECTION from the data: the Covid text drafted before the export said
most trends still pointed up at the end of February 2020; the export shows the book already slightly short stocks and
long bonds for March (+6.0% that month) and losing in April-May (-5.3%) while still short, so the text now says the
rules coped with the crash and were too slow for the rebound. Not shown: any per-market return or contribution.

## Weakness-check repairs, part 2: PC job gm_repairs_v2 (registered 2026-12-03, BEFORE its code and run): data and cost re-runs
Descriptive re-runs of the A2-final book (gm-2.0.4-candidate-x1, k = 1) for weakness-register items R09, R10, R13, R18
(REPAIR_PLAN_2026-12.md "later"). No engine version, config, label, verdict or rule changes; the registered figures
stand. A fix that changes the book is adopted only later, as a registered engine version for the LIVE record (7.10),
under the 7.14 item 6 procedure (referee, old result beside new). Same print rules, gates and unlock as gm_repairs_v1
(aggregates over >= 60 months; no per-market return values; no Bloomberg / LSEG values; reproduction gates first, STOP
before any item line; the marker is never written). Every line: design 1975-01..2010-12 Sharpe and holdout
2011-01..2026-09 Sharpe beside the registered 1.439 / 0.3734, plus the six holdout criteria on the holdout months.
1. R13 costs by era. Source: Hurst, Ooi and Pedersen (2017), "A Century of Evidence on Trend-Following Investing",
   Appendix B: costs twice as high in 1993-2002 and six times as high before 1993 as in 2003-2013 (based on Jones 2002);
   one-way costs 2003-2013: equities 0.06%, bonds 0.01%, commodities 0.10%, currencies 0.03% of notional.
   Forms: (a) our cost table (gm/book.cost_bp) x 6 for months to 1992-12, x 2 for 1993-01..2002-12, x 1 after;
   (b) the HOP 2003-2013 one-way table by asset class (equity indexes 6 bp, bonds and short rates 1 bp, commodities 10 bp,
   currencies 3 bp; EM markets keep our table's EM premium ratio) with the same era multipliers; (c) form (b) at x 1 in
   all eras. Our roll counts and the EM borrow charge are kept in every form. Net = gross - costs recomputed from the
   book's positions as run (the engine's formula with the replaced one-way table and multiplier per month).
2. R18 commodity gaps. A monthly commodity bar missing in the Yahoo monthly file (Y_*.csv) is filled with the last
   daily close of that month from the daily file of the same symbol (D_*.csv, branch macro-data) when one exists;
   before filling, the job prints the match rate of daily last close vs monthly bar close on months where both exist
   (fill used only if the match rate is >= 95% within 0.5%; else that symbol is printed unfilled). Printed: months
   filled per class, book Sharpe design / holdout with the filled panel.
3. R09 first-release US inflation. Every use of cpi_yoy("US") in the signals is replaced by year-on-year change from
   the ALFRED first-release US CPI file (research/CPIAUCSL_FR.csv, branch macro-data 264d0a2 or the cached copy the PC
   holds): yoy(t) = first-release level(t) / first-release level(t-12) - 1, same lags as the engine. Other countries
   unchanged (no vintages). Printed: book Sharpe design / holdout, and Economic trend alone design / holdout.
4. R10 free vs LSEG front-contract returns (LSEG lock v5, as-of reader): for each commodity market with >= 60
   overlapping design months, the correlation and the mean absolute difference (percentage points per month) of the
   free panel's monthly return vs the LSEG front-contract (c1, rolled as lsegdata does) monthly return; and a summary
   (median, worst). Statistics only, never returns. Reading fixed now: correlation < 0.9 or mean absolute difference
   > 1.0 point flags a market as "free data doubtful".
5. All of 1-3 combined (costs form (a)), printed as one line.
ADDENDUM 2026-12-03 (lead, before any run or result of this job): the ALFRED first-release US CPI file rebases its
index at 1988-01 (345.9 -> 115.9), so the registered item 3 formula gives about -65% for 1988. Item 3 prints the
registered form as written (known broken in 1988) AND the form with the card-inputs break rule (card_inputs.fr_change,
k = 12: latest-vintage yoy where a break of more than 2 points lies in the window or no first-release yoy exists); the
break-rule form is the one read and the one used in item 5. Not counted as a rule change after a result (no result
exists).
Independent check before the run (docs/research/weakness_check/checks/CHECK_REPAIRS_V2.md, 2026-12-03): APPROVED, no
must-fix; 6 can-wait items (pooled match rate incl. 2011+ decides a fill; R09 first-release form is not a full
real-time vintage and the break-rule form uses the latest vintage in 1988 and before 1973-07; R10 rolls on LSEG expiry
dates with rules fallback, platinum and gasoline before 2005-10 by rules only; duplicate print line; the registered R09
form's 1988 break also feeds 60-month value sums; the 0.3734 gate repeats the CRITERION gate).
Code and cloud gates (2026-12-03; entry 52ce6b5 before the code; NOT RUN, not deployed; independent check due before
it runs): tools/bbgq/lib/repairs2.py 1.0.0 (sha256 2b802fe7f9108eef...), job tools/bbgq/jobs/gm_repairs_v2.py (sha256
ea7bc60598b675f7...; LIB_SHA pins gm_repairs_v1's five files + repairs2.py, b1_curve.py, lsegdata.py, lseg_rules.py,
lseg_roots.csv = the LOCK_LSEG_v5 code and config hashes). Gates: gm_repairs_v1's, unchanged (incl. the S3 / S4 /
challenger / CRITERION reproductions), plus: the engine's own cost and net re-formed from the positions as run (diff 0,
sealed design and unsealed holdout runs); the variant path (sealed run on the holdout panel cut at 2010-12-31) = the
sealed A2-final book (<= 2010-12, 1e-12); the book prints 1.439 / 0.3734. Unlock and holdout data paths imported from
repairs.py / holdout.py. Each book line prints the six criteria as values beside their registered bars and "bars met n
of 6 (descriptive, no verdict)". Closed in the code: R13 multiplier by the NET month (the month the k = 1 trade executes
and the cost is charged), EM borrow at x 1; EM premium ratio = our EM one-way / our developed non-US one-way of the class
(equities 5 / 2, currencies 8 / 2); markets outside the four classes (sp_*) keep our table (the book holds none). R18:
a missing bar = a month between the Y file's first and last bar as gm.panel.Y reads it; daily last close by calendar month
via gm.daily.yahoo_daily; match |daily - monthly| <= 0.5% x |monthly| over all months with both; D_ files exist only for
the 12 gm.daily.CM_DAILY futures (CL=F, NG=F, HO=F, RB=F and the ETFs stay unfilled); the fill enters through gm.panel.Y
replaced in-process while holdout.build runs (restored after; gm/ untouched); "per class" printed by commodity
sub-class (energy, metals, agriculture, livestock) and in total, with gm_repairs_v1's interior-missing counts before /
after. R09 PACK PROBLEM (for the checker): research/CPIAUCSL_FR.csv changes its index base at 1988-01 (1967 = 100 ->
1982-84 = 100; first-release level 345.9 in 1987-12, 115.9 in 1988-01), so the registered yoy(t) = FR(t) / FR(t-12) - 1
is about -65% in 1988-01..1988-12. The job prints the registered form as written AND a second form with the card-inputs
rule (data entry "card inputs" item 5, card_inputs.fr_change at k = 12: latest-vintage yoy, research/CPIAUCSL.csv at the
same commit, where a first-release break > 2 points lies in the 12-month window or no first-release yoy exists; the only
break found is 1988-01); ALL uses the second form. yoy in percent (the unit of gm.signals.cpi_yoy); gm.signals.cpi_yoy
wrapped for cc -> 'US' only, in-process. The two CPI files are shipped in lib by build_engine from git at macro-data
264d0a2, sha256 pinned (repairs2.CPI_FILES); missing -> "R09 | NOT COMPLETED". R10: LSEG c1 return rolled on LSEG's own
identity (TR.ExpiryDate on c1 / c2: the contract c1 holds at month-end t, from its price at t-1 on c1 or c2; where an
expiry is missing, lseg_rules: registered listing models for NG, HO, GC, KC, the base rule calendar otherwise; platinum
has no TR.ExpiryDate, so its identity is rule-only, agreement ~92% in IDENTITY_STATUS); lsegdata.Panel as-of 2010-12-31;
months 1975-01..2010-12; lock not v5 -> "R10 | NOT COMPLETED". Smoke test tests/gm_repairs2_smoke.py in run_tests (mock
panels, a mock lsegdata store, synthetic prices; the real public CPI files); build_engine packages repairs2.py, the job
and the CPI files.

RAN 2026-12-03 on the PC (report tools/bbgq/results/gm_repairs_v2.txt, sha256 1c7c2affc6fb5148..., 856 s, "REPAIRS2 JOB
DONE", every gate PASS, no STOP / NOT COMPLETED line; lib and job read back identical before queuing). Descriptive; no
rule, label, verdict, config or engine version changes; the registered 1.439 / 0.3734 stand. Sharpe of the A2-final book,
k = 1, design 1975-2010 / holdout 2011-2026 (as run 1.439 / 0.3734):
R13 costs by era: (a) our table x 6 to 1992, x 2 1993-2002: 1.161 / 0.3734 (6 of 6 holdout bars); (b) the Hurst-Ooi-
Pedersen 2003-2013 table with the same era steps: 0.861 / 0.2601 (5 of 6: Sharpe under 0.3); (c) that table x 1 in all
eras: 1.356 / 0.2601 (5 of 6). The published table costs more than ours in the holdout years, so the holdout figure
moves only under (b) and (c).
R18 gap fill: 11 Yahoo monthly files filled from their daily files (match rate >= 0.995; CL=F, NG=F, HO=F, RB=F have no
daily file: unfilled); 537 panel cells changed, none outside commodities; interior missing market-months 358 -> 45
(design), 238 -> 18 (holdout); book 1.446 / 0.3781 (6 of 6).
R09 first-release US CPI: registered form 1.437 / 0.3735 (its 1988 rebase year is wrong by construction, see the
addendum); break-rule form (the one read) 1.435 / 0.3735; Economic trend alone design 0.53 -> 0.51, holdout -0.09 -> -0.09.
R10 free vs LSEG c1 monthly returns, design months: 15 markets with >= 60 overlapping months (Brent 33: not printed;
cm_aqr_ew has no LSEG root); correlation median 0.981, lowest 0.692 (cattle); mean absolute difference median 1.03,
highest 2.15 points a month; 'free data doubtful' by the registered reading: 8 (cattle, coffee, corn, cotton, gasoline,
soybeans, sugar, wheat); not doubtful: copper, gold, heating oil, natural gas, platinum, silver, WTI.
ALL (R13 form (a) + R18 + R09 break-rule): 1.164 / 0.3782 (6 of 6).
READING: (1) the design-era Sharpe depends on what trading cost before 2003: 1.44 with today's costs throughout, 1.16
with our table scaled by era, 0.86 with the published table; (2) the holdout figure does not move with data repairs
(gap fill +0.005, first-release CPI +0.000) but falls to 0.26 under the published cost table; (3) the free prices of
eight agricultural and livestock markets differ from LSEG's front-contract returns by more than the set limit, so
those markets' history is the weakest part of the free panel (R27 already showed 0.26 without all broken-input
markets). Site: gm/site_data/repairs_pc2.json (tools/gm_repairs/pc_results2.py, tied to the report's sha256).

## Weakness-check repairs, PC job gm_repairs_v1 (registered 2026-12-02, BEFORE its code and run)
Registered descriptive PC job (TESTING_PROTOCOL 7.14 item 8: "PC jobs for R05, R18, R21, R22, R27, R33 ... are
registered in gm/CHANGES.md before their code, each with an independent check before it runs"); this entry covers R05,
R17 (added by the session lead), R18, R21, R27 and R33 (R22 and the three-way reading of items not in the series follow
separately). No rule, weight, threshold, gate, cost, market, data source, label, verdict or config change; no gm/ code
change (no engine version, engine_ref.json unchanged); no trial row (nothing is tried or chosen); every registered
label, verdict and figure stands. Nothing printed can move a rule or label (7.14 item 6 applies to any later proposal
that cites it). Job tools/bbgq/jobs/gm_repairs_v1.py, library tools/bbgq/lib/repairs.py 1.0.0, cloud smoke test
tests/gm_repairs_smoke.py (mock panels and synthetic data only; in tests/run_tests.py).
1. Unlock. The holdout is SPENT (2026-11-29). repairs.RepairsUnlock is a subclass of holdout.Unlock (so the holdout
   data functions accept it) built on the site_export.SiteUnlock pattern: it requires the registered freeze record
   (sha256 e0a9c597...) AND the existing one-time marker work\holdout_done_<freeze sha256>.txt whose header and body
   hold the registered 101 report lines (sha256 4f6e71dc...); it never writes or removes a marker (mark() raises) and
   prints one "REPAIRS UNLOCK" line. holdout.Unlock still refuses (MarkerExists); gm/seal.py, holdout.py, site_export.py
   and every other caller unchanged and sealed.
2. Checks, in this order, each PASS / FAIL with counts only; any FAIL prints "STOP: ..." and the job ends before any
   item line: (a) as gm_site_export_v1 steps 1-2: freeze record, marker present, results\gm_holdout_v1.txt = the
   registered report lines, lib pins (holdout.py c5c9e6bc..., site_export.py fa29e3fd..., repairs.py, core_v1.py
   ee013205..., rebuild_s4.py 4f191fea...), gm code and gm\data = engine_ref.json, freeze items (configs, engine, lib
   files, trial digest, pinned reports, LOCK_v2, LOCK_CARD_v1 not needed and not read, free inputs); A2 and Core v1
   report facts; (b) free arm vs reference, A1 panel rebuilt with the registered id; the A2-final book as run
   (diag_a2.as_run against the A2 report); (c) REPRODUCTION of gm_core_v1: the three "S3 | trend / carry / value" lines
   and the five S4 lines (decisive trend, carry, value; reported carry_fx_v2, carry_energy) recomputed (core_v1 book
   runs; the S4 rebuild run as gm_core_v1 step 3: interface v2 raw inputs checked against the engine's measures,
   rebuild_s4.part_returns, validate_rebuild) must equal the committed report lines character for character; (d) the
   A2 challenger (config.A2_CHALLENGER, gm-2.2.1-a2-challenger, as in gm_a2_v1) sealed k = 1 run: its three "BOOK |
   challenger | k1 | costs x1" lines = the A2 report; (e) after the unlock: holdout panel = A1 panel on the design
   months (holdout.panel_identity); unsealed = sealed net k = 1 to 2010-11 for the A2-final book and the challenger;
   window E = 2026-09 (holdout.window_end); the six "CRITERION" lines of the A2-final book (k = 1 net, 2011-01..E,
   C1 0.3734) recomputed = the holdout report lines exactly.
3. Print rules (all items): descriptive only, no label, verdict or rule word except quoting a registered one; every
   item line starts with its id (R05, R17, R18, R21, R27, R33); statistics only over >= 60 months (else count and sign);
   no per-market return value; no Bloomberg or LSEG value (only book / part aggregates of the A1 panel, as every earlier
   report); dates and counts are metadata. Nothing is written (no marker, no work file except what
   gm_engine.ensure_free_inputs rewrites in every job).
4. R05 (tail test S3 of Core v1), design months 1975-01..2010-12, A1 panel, k = 1, as core_v1 (equal-risk E9 books of
   config.CORE_PARTS masks, both as run, gm.stats.tail_test, margins 2 / 1 points). Registered form beside (the
   reproduced lines): with = trend + carry + value, without = the other two. Value-out form: with = trend + carry
   (two-part equal-risk book), without trend = carry alone, without carry = trend alone. Printed per part and form:
   n, max-fall margin and worst-month margin (points), the two max drawdowns, which margin(s) breach (2 / 1 points), the
   month (yyyy-mm) of each book's worst month and of each book's max-fall peak and trough. Synthetic false-fail rate
   (synthetic data only, never market data): 432 months, 2,000 replications, seed 20261202; parts independent, each
   the GARCH(1,1)-t(5) AR(0.1) generator of tools/power/power_3_3.py (GEN df 5, a 0.05, b 0.90, ar 0.10; code copied,
   equality with power_3_3.garch_t checked in the smoke test), unit volatility plus a true Sharpe; book = equal-weight
   sum of the parts, each book scaled to 10% by its full-sample volatility (power_3_3 convention, not the engine's
   trailing scaler); fail = S3 breached. Cells: tested part 1.19 with others (0.75, 0.01) (trend-like) and 0.75 with
   (1.19, 0.01) (carry-like), 3-part form and 2-part form (Value-like part removed); tested part 0.4 / 0.8 / 1.2 with
   others (0.8, 0.8) and (0.8). Printed: fail share per cell and form.
5. R33 (S4 rebuild on an absolute footing): for trend, carry, value (decisive) and carry_fx_v2, carry_energy (reported),
   from the same engine and rebuild series as the reproduced S4 lines: absolute Sharpe difference (rebuild minus
   engine, each over its own months in 1975-01..2010-12), absolute mean difference (%/yr), common months and their
   correlation, and the Sharpe of each on the common months. No pass mark is applied (reported only).
6. R18 (metadata only, no return value): for each commodity market (column cm_*) of the FREE panel (a1_panel.free_inputs
   R, no A1 cell), the interior missing months between its first value and 2010-12, and separately the missing months in
   2011-01..E (E = 2026-09) after its first value and up to its last value in that window (holdout panel R; gate: every
   A1 extension cell ends <= 2010-12, so those months are free data): count and yyyy-mm ranges; totals over markets.
   For each gap range a..b, the raw monthly bars around it: for each raw source file gm.panel reads for that market
   (ETF Y_<etf>.csv, front future Y_<fut>.csv, stooq S_<stq>.csv, EIA daily eia_<root>1/2.xls for energy), for each
   month a-1..b (at most the first 3 and last 3 months of a long range), the raw date stamps assigned to that month
   (Yahoo rule: a bar stamped on day >= 20 belongs to the next month), or "none" / "file absent"; daily files print the
   last day and the row count. Dates only.
7. R21 (A2 challenger over the spent holdout, 7.14 item 8): the challenger's k = 1 net Sharpe over 2011-01..E beside the
   A2-final book's (0.3734, reproduced in 2e), their difference, and both design Sharpes (1975-2010, from the reproduced
   A2 lines). Sharpe only.
8. R27 (inputs that end or switch inside the window; markets named from 7.13 item 4b / holdout addendum 3 and gm/panel.py,
   fixed here before any number): groups JP (Japan CPI ends 2021-06): eq_jp_nikkei, bd_jp_10y, st_jp_2y, fx_jpy;
   MX (Mexico CPI 2024-07): eq_mx_ipc, fx_mxn; ZA (South Africa CPI 2025-01): eq_za, fx_zar; C25 (CPI ends 2025-12:
   Sweden, Norway, Switzerland, France): fx_sek, fx_nok, fx_chf, eq_fr_cac; SW (source switch inside the window):
   cm_copper (CPER), cm_wheat (WEAT); RT (OECD GB / euro-area 3-month rate ends 2026-01, carried; markets whose return
   reads rate3m GB or EZ in gm/panel.py): eq_eu_stoxx50, eq_gb_ftse, bd_gb_10y, st_gb_5y, st_de_2y, fx_eur, fx_gbp.
   Variants: ALL NAMED = union of the six groups (21 markets); ALL NAMED + COMMODITIES = that plus every cm_* market
   (addendum 3: the commodities' global inflation mean loses Japan); and each group alone. "Without" = the A2-final book
   (k = 1, net, costs x1) re-run on the holdout panel with those markets' columns removed from R and the daily panel
   (other markets' signals unchanged; the book re-sizes as coded). Printed per variant: markets removed, holdout Sharpe
   2011-01..E beside the full book's 0.3734, difference; and the same variant's design Sharpe 1975-2010 (sealed A1
   panel) beside 1.439.
9. R17 (within-book decomposition; added at the session lead's request, 7.14 item 8 R17): for the A2-final book (k = 1,
   net, costs x1), on the holdout run over 2011-01..E and on the sealed design run over 1975-01..2010-12 (check: its
   Sharpe = 1.439), the family contributions as they sit in the book: contribution_f(t) = sum over markets of
   fam_pos_f(t-1) x R_earn(t) (gm.book's fam_pos: family positions after the book scaler and the caps' common shrink),
   f = trend, carry, econ, value; residual terms: caps = gross - sum of the contributions (the per-market and gross
   caps clip markets unevenly, fam_pos carries one shrink factor per month), costs = gross - net (trading, rolls, EM
   borrow); identity sum + caps - costs = net checked (1e-12). Printed per window: each contribution's mean %/yr, its
   Sharpe contribution (mean / sd of the book's net, annualised; the terms add up to the book's Sharpe), its own
   Sharpe, the caps and costs terms; pairwise correlations of the four contributions. Book scaler s(t) (book_vol / the
   trailing 36-month realised volatility of the unscaled book, lagged, as gm.book._finish; recomputed by replicating
   run()'s block loop and checked by re-forming the engine's positions from total x s with the caps, 1e-10): mean and
   median by era (1975-89, 1990-2010, 2011-15, 2016-20, 2021-01..E) and the correlation of s(t) with the book's net
   return of month t+1 (design and holdout windows).
Code and cloud gates (2026-12-02; entry 7a1f118 before the code; NOT RUN, not deployed; independent check due before
it runs): tools/bbgq/lib/repairs.py 1.0.0 (sha256 b23064ddcd565cf3...), job tools/bbgq/jobs/gm_repairs_v1.py (sha256
5649f68be0295cf8...; LIB_SHA pins holdout.py, site_export.py, core_v1.py, rebuild_s4.py and repairs.py; every other lib
file, report, lock and the trial log through the freeze record as gm_site_export_v1). Closed in the code: the S3 / S4 /
challenger / CRITERION reproduction gates compare the recomputed lines with the committed report lines character for
character; R05's deciding months use gm.stats.maxdd's convention (index from the first common month); R18's raw stamps
read only the date column (values only to drop non-numeric rows, never printed); an item section that raises prints
"<id> | NOT COMPLETED: <exception type and frames>" and the job continues with the next item. Smoke test
tests/gm_repairs_smoke.py in run_tests (mock panels, synthetic data; it also executes the job's item sections on the
mock objects): unlock, line formats re-formed from the committed reports, hand checks per item, STOP paths. build_engine
packages repairs.py and the job.
Independent check before the run (docs/research/weakness_check/checks/CHECK_REPAIRS_V1.md, 2026-12-02): APPROVED WITH
CORRECTIONS. Applied before the run (repairs 1.0.1, sha256 d7a675ca28a0ebdc...; job sha256 1580ad05ec875856...): item 1
the two Value-out R05 lines print "(descriptive, no verdict)", never S3 PASS / FAIL; item 2 R18 counts interior gaps only
up to a market's last value (or to 2010-12 if it has a value in 2011+) and prints trailing runs (cm_aqr_ew ends by rule
2000-12) apart, TOTAL with and without them; item 3 R27 header wording (scores unchanged; ranks, class sizing and
scalers re-formed). Can wait (not applied): 4 marker contents checked only in RepairsUnlock (after the sealed gates);
5 R17 caps term = the leftover of uneven clipping (true by construction; the real checks are pos_diff / fam_diff);
6 a family's own Sharpe counts zero months before it holds anything; no 60-month guard in r05_line (n >= 403); 7 the
design 1.439 is reproduced by DG.as_run, not a separate gate.
RAN 2026-12-02 on the PC (report tools/bbgq/results/gm_repairs_v1.txt, 7,818 s, "REPAIRS JOB DONE", every gate PASS,
no STOP, no NOT COMPLETED). Descriptive only; no label or rule changes. R17 (settles the reread's open gap): inside the
book, Sharpe contributions in 2011-2026 trend +0.320, carry +0.159, econ +0.067, value +0.001, caps -0.002, costs
-0.172 = 0.3734 (design: 0.985 / 0.392 / 0.136 / 0.055 / -0.017 / -0.113 = 1.4394); own gross Sharpe inside the book in
the holdout trend 0.31, carry 0.48, econ 0.22, value 0.01; checks exact (positions and family positions diff 0). The
pod-alone series of the site (trend 0.08, carry 0.22, econ -0.09, value -0.20) differ from these mainly by their own
costs and their own scaler (not split further); the book scaler did not rise after 2010 (mean 0.071 in 1990-2010,
0.066 in 2021-26; corr with next month's return 0.08 / 0.11). R05: Value-out form trend +12.3 / +4.6 pts (no breach),
carry -6.4 / -4.0 (breach); synthetic false-fail of S3 for a working part 0.15-0.36 (3-part form), 0.21-0.39 (2-part).
R21: challenger 0.3844 vs A2-final 0.3734 in the holdout. R27: without all 21 named markets 0.2607 (Japan group alone
0.2819); other groups within +/-0.03. R33: rebuild minus engine Sharpe within +/-0.02, correlation 0.99-1.00.
R18: 358 of 2,776 design and 238 of 3,024 holdout commodity market-months missing (cm_aqr_ew's 120 trailing months
apart); cause = missing monthly bars in the Yahoo front-futures files (each missing bar removes two returns). Site
gm_site-1.2.0 shows these (tools/gm_repairs/pc_results.py -> gm/site_data/repairs_pc.json, tied to the report sha256).

## Weakness-check repairs, part 1 (registered 2026-12-02, BEFORE the re-read code and every number it prints): TESTING_PROTOCOL 7.14
Registered rule and reading changes after the one-off weakness check (WEAKNESS_REGISTER_2026-12.md); no engine code,
config, cost, market or data source changes; no engine version; engine_ref.json unchanged; no trial row (nothing is
chosen by a return). Contents (exact text in TESTING_PROTOCOL 7.14):
1. Planning Sharpe = holdout net Sharpe of the A2-final book (k = 1) with a 90% block-bootstrap range; replaces the
   "expected Sharpe" 1.18 for every later use; all alternatives printed beside it (R01-R03).
2. Second live band for the book from the holdout bootstrap (R01).
3. Three-way reading shown / undecided / shown not to work beside every registered label; undecided Shelved items stay
   on the live watch list (R28, draft C3).
4. A falsifier that holds blocks Incubator: card 3 R2 and card 4 R5 become "undecided (falsifier holds)", watch list
   only (R15). Departure from 7.7, counted.
5. Holdout D5 reading "slow reaction, as D5 found in design" WITHDRAWN (R34): the line is the gate's other branch.
6. Rule-change procedure (consequence table before every deciding run, referee agent, old result beside new, user's yes
   for verdicts / pass marks / locked data, running count printed). Count now 5.
7. Outside anchors from AQR's public TSMOM and Century of Factor Premia files (branch macro-data 264d0a2), pairing and
   reading fixed in 7.14 item 7 (R12, R30, R02).
8. Descriptive re-reads from gm/site_data/series.csv (R04, R06, R16, R17) by tools/gm_repairs/reread.py; PC jobs for the
   rest registered separately. Map of all 37 items: docs/research/weakness_check/REPAIR_PLAN_2026-12.md.
REREAD RAN 2026-12-02 (reread 1.0.0, then 1.1.0 after the independent check docs/research/weakness_check/checks/
CHECK_714.md: APPROVED WITH CORRECTIONS, 13 items, all applied; every figure reproduced by the checker's own code).
Correction 1 settles how 7.14 item 3's "registered label rule passes" is read, in sight of the output: reading A (used)
= the item holds the best label open to it on its judged months (book: holdout PASS; shadow pods and card rules:
Incubator; Core-eligible pods that failed Core: no); reading B (any Incubator counts) printed beside. Readings are given
only on the judged period; the other period shows the range alone. Results (tools/gm_repairs/results/reread_v1.txt):
planning Sharpe 0.37 (90% range 0.03 to 0.74); second live band 36-month Sharpe -0.29; three-way: book holdout shown,
Economic trend design shown, card 4 R1 design shown (B adds trend and carry), the rest undecided, none shown not to
work; R04: Trend alone meets 4 of 6 marks, Carry 4, Value 3, Economic trend 3 (one month, 2020-03, -37.4%, sets its
falls), the 45/25/15/15 pod mix 4; R17: the same mix tracks the book in design (1.42 vs 1.44, corr 0.96) but gives 0.05
vs 0.37 in the holdout: unexplained until the PC job splits the book; R16: worst fall at 10% volatility about -22%;
AQR anchors: TSMOM 1.40 -> 0.36, All Macro Carry 0.91 -> 0.06, Value 0.87 -> 0.23, Multi-style 1.36 -> 0.33: the
book's drop (ratio 0.26) matches AQR's multi-style (0.24); Value's drop is ours only; TSMOM meets 5 of 6 marks (6 of 6
at 10% volatility). Site gm_site-1.1.0 shows these (section "Checks"); card 3 R2 and card 4 R5 shown as undecided.

## Site export (descriptive, after the spent holdout) (registered 2026-12-01, BEFORE the site-export code, the site code and any run): password site of the gm/ books
Registered descriptive entry (no rule, weight, threshold, gate, cost, market, data source, label or verdict changes; no
gm/ engine code change, so no engine version and engine_ref.json is unchanged; no trial row, because nothing is tried
or chosen). Why: the user asked for a password-protected website that shows the macro book's strategies and their
performance against the market over time. The one-time holdout ran 2026-11-29 and is SPENT ("Holdout run (one time)",
HOLDOUT RUN): 2011-01..2026-09 is no longer an untouched test, so a DESCRIPTIVE export of the frozen books' monthly
returns over design and holdout months is allowed. It carries no verdict, changes nothing, and no statistic computed
from it (on the site or anywhere) is a test or can move a rule, label or expected Sharpe; the registered statistics
stay those printed in the A2, Core v1, B1, B2, post-B2 and holdout reports.
1. Contents (one PC job, tools/bbgq/jobs/gm_site_export_v1.py, library tools/bbgq/lib/site_export.py, because the A1
   panel exists only on the PC). Monthly NET returns in excess of cash, timing k = 1 (decisive timing of every
   registered test), costs x1, months 1975-01..E, one row per month, columns:
   | column | series | design rows (<= 2010-12) | holdout rows (2011-01..E) |
   |---|---|---|---|
   | book | A2-final book gm-2.0.4-candidate-x1 (77374d7bef), engine gm-2.2.1 | sealed run = diag_a2.as_run (A2 report) | holdout.run k1, unsealed (= the holdout's judged series) |
   | base | BASE gm-1.2.4 (f1d682c384), book of record | sealed diag_a2.book_k1 | holdout.run k1 |
   | trend, carry, econ, value | each pod alone, one-part equal-risk book, k = 1 (the A2 POD lines and the holdout POD lines) | sealed diag_a2.pod_book | holdout.run parts alone |
   | c2r1, c3r2, c4r1, c4r5 | the four Incubator card rules (card 2 R1, card 3 R2, card 4 R1, card 4 R5) at their B2 fixed held size 0.10 / 0.40, versions averaged (the holdout CARD lines) | sealed b2_batch nets (the B2 report) | holdout.card_nets on the unsealed view |
   | spx | S&P 500 excess return = panel eq_us_spx (k = 0 monthly; SPY total return minus cash from 1993, Ken French US market before) | same series | same series |
   | cash | the US cash rate of the panel (gm/panel.py build: Ken French RF, after its end FRED TB3MS / 1200), monthly | same | same |
   Splice, closed here: design rows hold the SEALED design runs and holdout rows the holdout's unsealed runs, so the
   export's design months reproduce the A2 / B2 reports and its holdout months reproduce the holdout report; the one
   day from the 2010-12-31 close to the close of the first NYSE day of 2011 is in neither (as registered for the holdout,
   7.3 item 5). Missing values stay empty (a pod or rule before its first month). E = the holdout window rule's end on
   the frozen inputs (holdout.window_end), which must equal 2026-09 (gate). Period label per row: design (<= 2010-12),
   holdout (2011-01..2026-09), live (later months; appended only by a future registered live record, not built here).
2. Print and commit exception. The job prints one line per month, "SERIES|yyyy-mm|period|book|base|trend|carry|econ|
   value|c2r1|c3r2|c4r1|c4r5|spx|cash" (8 decimals), and tools/bbgq/site_series_from_report.py turns the report into
   gm/site_data/series.csv (committed). Why allowed (the holdout's whole-book quarterly precedent, entry item 6 there):
   book, BASE and the pods are aggregates over many markets after signals, scalers, caps and costs, from which no single
   vendor series can be recovered; the card rules trade only US 2-year / 10-year bonds and the S&P 500, all from free
   data; spx and cash are public free series (Yahoo SPY, Ken French, FRED). Gates: no A1 (Bloomberg) extension cell in
   eq_us_spx, and no card rule holds a market that has an A1 extension cell. No other per-market value and no input
   value is printed or committed; no Bloomberg or LSEG value is dated in the holdout months (holdout entry item 2).
3. Unlock (narrow, logged; gm/seal.py, gm_engine, a1_panel, card_inputs, b2_batch, diag_a2 and holdout.py unchanged and
   sealed for every other caller). site_export.SiteUnlock is the only path; it is a subclass of holdout.Unlock (so the
   holdout data functions accept it) whose constructor requires ALL of: the freeze record's sha256 = e0a9c597... (the
   registered FREEZE_SHA); the one-time marker work\holdout_done_<freeze sha256>.txt EXISTS (the holdout is spent); the
   marker header names report-lines sha256 4f6e71dc86d6ceb045ce07f2677b20c91e40d983f9f2e01988e3d2cf0e57a612 and the
   marker's body lines hash to it (101 lines). It never writes or removes a marker (its mark() raises), prints one
   "SITE EXPORT UNLOCK" line, and refuses otherwise. holdout.Unlock still refuses when the marker exists (the holdout
   stays one time). Tested in the cloud on mocks: every holdout data path still refuses without a token; SiteUnlock
   refuses without the marker, with a changed marker or freeze record; gm.book.run, run_k1, a1_panel.free_inputs,
   card_inputs and the B2 view still end at 2010-12 after a SiteUnlock exists.
4. Gates, STOP before any SERIES line (PASS / FAIL and counts only before the series): (a) every pre-unlock check of the
   holdout job (freeze record, gm code and data = engine_ref.json, lib pins incl. holdout.py c5c9e6bc... and
   site_export.py, freeze items, A2 / Core v1 / B2 report facts, free inputs, LOCK_v2, LOCK_CARD_v1); (b) the sealed
   design part (A1 PANEL ID, A2-final book as run, B2 AS RUN for the four cards, holdout.card4_r1 = b2_batch); (c)
   SiteUnlock; holdout panel = A1 panel on the design months; unsealed = sealed on the design months for the book, BASE,
   the four cards (as the holdout) and the four pods (net k = 1 to 2010-11); (d) REPRODUCTION: the holdout report
   recomputed with holdout.compute / report / trial_row on the same inputs equals, line by line, the marker body and the
   report file results\gm_holdout_v1.txt (101 lines, sha256 4f6e71dc...); window E = 2026-09; (e) EXPORT = SOURCE: the
   8-decimal values parsed back equal the source series within 5e-9 with the same missing pattern; (f) statistics
   recomputed from the PARSED export equal the printed report lines exactly: holdout CRITERION C1-Q2 (6), QUARTER rows
   book and BASE (63), "BOOK | BASE gm-1.2.4 k = 1", ERA book (3), POD (4), CARD (4; held months from the run); design:
   A2 "BOOK | incumbent | k1 | costs x1" for 1975-2010 / 1975-89 / 1990-2010 (3), A2 "POD | incumbent" trend / econ /
   carry / value (4), A2 "P4 | incumbent", B2 "POD | card ..." of the four cards (text from "| months"); (g) the vendor
   gates of item 2. No truncation rerun: (d) proves the series are the ones the holdout's 11-date truncation passed.
5. The site (descriptive): code gm_site/ (python -m gm_site; NOT gm/site.py: gm/*.py is the hashed engine package of
   engine_ref.json and the freeze record, so a new file there would make every PC job's gm-code check and the frozen
   gm_files item fail), data gm/site_data/series.csv + gm/site_data/strategies.json (names, plain-English descriptions,
   status, registered test results copied from the reports with file and line references, also for the shelved items
   with no series). Output macro_book_site/ = index.html + data/data.bin (gzip + AES-256-GCM, key PBKDF2-SHA256 250,000
   iterations, qs.portal.Sealer, own public salt data/gm_site_salt.json) + keyinfo.json + wrangler.jsonc (Worker
   "macro-book", static assets) + .assetsignore; refuses to publish unencrypted without an explicit preview flag.
   Workflow .github/workflows/gm_site.yml (secret MACRO_BOOK_PASSWORD; force-pushes branch gm-site; wrangler deploy when
   CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID are set). Page statistics, closed here: Sharpe = mean / sd (ddof 1) x
   sqrt 12; annual return = mean x 12; volatility = sd x sqrt 12; worst fall = compounded index from 1 at the period
   start (start counted as a peak, as holdout C2); alpha vs S&P = 12 x intercept of OLS of the strategy's monthly excess
   return on eq_us_spx's, with its Newey-West t (Bartlett, 6 lags, the gm.stats.nw_alpha_t form); beta = the slope;
   correlation = Pearson; rolling = 36-month windows; periods design 1975-01..2010-12, holdout 2011-01..2026-09, live,
   eras 1975-89, 1990-2010, 2011-15, 2016-20, 2021-01..E. They are descriptive and labelled so; where they differ in form
   from a registered line (e.g. alpha against a zero Core book in B1 / B2), the register shows the registered figure.
6. Live rows later: a registered live-record step appends months after E with period "live" by the same column
   definitions (positions decided from data known at each month-end, k = 1); the site then shows them as a third
   period. Not built here.
SITE EXPORT RAN 2026-12-01 (PC job gm_site_export_v1; report tools/bbgq/results/gm_site_export_v1.txt): "SITE EXPORT
JOB DONE", no STOP or FAIL; 621 SERIES lines, 1975-01..2026-09 (design 432, holdout 189, live 0); gates passed.
gm/site_data/series.csv sha a6c84109de8b... (built by site_series_from_report.py, matches the report cell for cell).
Site: python -m gm_site; workflow gm_site.yml publishes to branch gm-site / Worker macro-book once the secret
MACRO_BOOK_PASSWORD exists (Cloudflare deploy only if CLOUDFLARE_API_TOKEN + CLOUDFLARE_ACCOUNT_ID are set).

## Holdout run (one time) (registered 2026-11-28, BEFORE the holdout code and run): TESTING_PROTOCOL 7.9, 7.13
Registered run entry (no rule, weight, threshold, gate, cost, market or data source change; no gm/ code change, so no
engine version; every earlier verdict stands). Nothing dated after 2010-12 has been read, printed or computed by
anyone for this programme: the holdout months are unseen. The run is one PC job (tools/bbgq/jobs/gm_holdout_v1.py,
library tools/bbgq/lib/holdout.py), because the A1 panel exists only on the PC. gm/holdout.py (an old stub of
2026-11-01: BASE, k = 0, free panel) is NOT the registered path and is not run.
0. Decision and departure. USER DECISION (2026-11-28, chat, on Claude's recommendation): run the sealed 2011+ period
   ONCE on the book we actually have, although Core book v1 is empty. Registered departure, TESTING_PROTOCOL 7.13 (same
   commit): 7.6 step 6 says "If no Core part passes, Core book v1 is empty: ... there is no holdout run (BASE continues,
   labelled 'no Core book')", and 7.9 item 2 runs the holdout on "the frozen Core book". Here the holdout runs once on the
   A2-final book instead. Nothing is redesigned after the result, whatever it shows: no rule, weight, parameter, market,
   pod, version or label of any item is changed on holdout data; no further holdout run exists for this book or any
   other (WORKFLOW rule 4: "one holdout run").
1. Book judged (a). The A2-final book gm-2.0.4-candidate-x1 = gm/config.py A1_INCUMBENT, config hash 77374d7bef (A2 RUN:
   "A2-final book = the incumbent, unchanged"), engine gm-2.2.1, gm code = tools/bbgq/engine_ref.json's code block
   (engine_ref.json sha256 cebd4932e8643f14c541258abe68809a4e3c119f0c384beaa3d656b44c955e39; reference gm commit
   0dadb20f3f10d2d4e0fb46caeea64fa390958d55). Timing k = 1 decisive (7.3 item 1, gm.execution.run_k1); k = 0 and the
   one-month delay reported. Equal family shares are NOT used: the book is the A2-final book at its CANDIDATE shares
   (45 / 25 / 15 / 15 incl. Economic trend and every Value and Carry leg), as A2 judged it; 7.1 F8's equal-risk Core book
   does not exist.
2. Data (a). The same registered sources and panel as A2: the free inputs (original-file digest
   378d65b09c23d2342b4020071da030dc633dc936ffd520525a5b41283a204414, 239 files, file list and sizes = engine_ref.json);
   the A1 panel A1 PANEL ID e7f98d4439fccf91f3451bc4b9e78079e3bc2cc2452931363b28520460b6cb43 (Bloomberg LOCK_v2
   d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9, read as of 2010-12-31 only: the A1 rule admits
   backward extensions only, so every admitted Bloomberg cell is dated before its market's free start and before 2011;
   the sealed Bloomberg tables are never opened); the card inputs LOCK_CARD_v1
   6c154f7d736cefd141fac2252a71536811e7440724d8e3cb4d4eacfecb8e3110 (descriptive card lines only, item 6). LSEG
   (LOCK_LSEG_v5 90322681...) is NOT read: no item of this run uses an LSEG series. The holdout panel = the free panel
   built by the same gm loaders WITHOUT the 2010-12-31 cut, plus the A1 extension cells copied unchanged (block 1 panel
   returns; the signals recomputed on that panel as a1_panel.build does; block 2 / 3 signal cells copied). Its months
   1975-01..2010-12 must equal the A1 panel (R and every signal; tolerance 1e-12, missing pattern identical) or the job
   STOPs. No new data source, market or series; no parameter re-fitted: every volatility estimator, scaler, expanding
   or trailing window runs forward as coded (point in time).
   Inputs known to end early, used as registered: the OECD GB and euro-area 3-month rates end 2026-01 and are carried
   forward at most 12 months (gm/panel.py rate3m, ffill limit 12), so from 2026-02 the excess returns of fx_gbp,
   fx_eur, bd_gb_10y, st_gb_5y, bd_de_10y, st_de_2y (and the local cash rate of eq_gb_ftse, eq_eu_stoxx50) use the
   carried 2026-01 rate. The Ken French country files can be up to 12 months stale; E4's 12-month dividend lag makes
   Value read the same lag in design and holdout. Any other input that ends before the window end: the engine as coded
   (no return in a month = no contribution to that month's book return; no value = no signal, no volatility, no
   position); the job lists each market whose last panel return is before the window end, by name and month (dates
   only). No missing month is filled.
3. Window (b). 2011-01 .. E, E = the latest month t >= 2011-01 with all of: (1) a ^GSPC close in the free inputs on an
   NYSE weekday of month t+1 (month t is complete and its k = 1 return has its first-trading-day term); (2) a panel
   return of eq_us_spx at t (criterion C3); (3) a k = 1 net return of the judged book at t; (4) panel returns at t for at
   least 90% of the markets that have a panel return in 2010-12. As-of delays are the engine's (7.3 item 4; official
   statistics at their registered release lags, signals read only what is known at the decision close). STOP before
   any statistic if a month 2011-01..E lacks a k = 1 net book return, if the window has fewer than 120 months, or if it
   does not contain all of 2022 (E before 2022-12: criterion C4 could not be evaluated; addendum, second registration
   commit, before any code).
   Continuity: the positions decided at month-end 2010-12 (from data up to 2010-12, the design warm-up carried over) are
   the first holdout positions, traded at the close of the first NYSE day of 2011 (k = 1); the move from the
   2010-12-31 close to that close belongs to the holding decided at month-end 2010-11, which the design run cut at
   2010-12-31 (7.3 item 5): that one day is in neither window. The expected end: 2026-10 (190 months) if the free
   inputs reach November 2026; the rule decides, whatever the end.
4. Decisive criteria (c), registered 2026-11-01 (white paper; 7.9 item 3) plus Q1, Q2 (added before the run, item 5),
   all on the judged book's monthly k = 1 net returns 2011-01..E:
   | # | Criterion | Definition | PASS |
   |---|---|---|---|
   | C1 | Net Sharpe | mean / sd (ddof 1) x sqrt 12 | >= 0.3 |
   | C2 | Worst fall | min over t of I(t) / max(I up to t) - 1, I = compounded net index, I = 1 at the 2010-12 close counted as a peak | > -25% |
   | C3 | Correlation with the S&P | Pearson, against the panel's eq_us_spx monthly excess return (k = 0 monthly) | <= 0.3 |
   | C4 | 2022 | prod(1 + net) over 2022-01..2022-12 - 1 | > 0 |
   | Q1 | Quarters positive | share of complete calendar quarters inside the window with prod(1 + net over its 3 months) - 1 > 0 | >= 50% |
   | Q2 | Worst quarter | the lowest complete-calendar-quarter return (same definition) | > -12.5% |
   PASS = all six. Verdict words, fixed: "HOLDOUT VERDICT PASS (6 of 6 criteria)" or "HOLDOUT VERDICT FAIL (k of 6
   criteria; failed: <ids>)". A partial last quarter (E not a quarter end) is not a complete quarter: it is excluded
   from Q1 and Q2 and printed as a partial row.
   Consequence, fixed now (7.9 item 5, WORKFLOW s6, registration 3.4): no redesign from holdout data either way.
   PASS: the book may start the live paper record as the main candidate; BASE stays the live paper book of record until
   a registered step changes that. FAIL: it still runs on paper, labelled "holdout failed", no real-money step before
   the live checkpoints. Expected Sharpe (the centre of the W5 live bands) = design net Sharpe at k = 1 (1.439, A2
   report) minus the selection inflation of 7.8 item 2, and on FAIL the lower of that and the holdout net Sharpe,
   floored at 0. Computed now from the frozen trial log (103 book / pod rows, 102 with a 1990-2010 Sharpe; mean 0.656, sd
   0.703, z 2.54): inflation +1.78, so design minus inflation = -0.35 and the expected Sharpe is 0.00 under BOTH
   outcomes (floored at 0 also on PASS, because a negative band centre is not a usable expectation; recorded reading).
   Plainly: once every logged book and pod trial is counted as 7.8 item 2 is written, the design record by itself
   supports no positive expected Sharpe; the holdout can lower nothing further and raise nothing. Reported beside,
   context only and NOT used: the same formula over the 40 "book" rows alone gives +0.26 (design minus inflation 1.18).
   Closed choice, why the written figure decides: 7.8 item 2 names the "book" and "pod" rows; taking the smaller,
   book-only figure now, knowing it is smaller, would be a choice made in sight of its effect.
   Power of the criteria (synthetic books only, tools/power/holdout_q_power.py = power_3_3 part holdout's generators
   and seeds scheme, 20,000 books per cell, 190 months = 63 complete quarters; GARCH-t5 calibrated generator, true S&P
   correlation 0 / 0.2 in brackets; csv docs/research/power/csv/holdout_q.csv):
   | true Sharpe | four (C1-C4) | six (C1-C4, Q1, Q2) | six / four | Q1 alone | Q2 alone |
   |---|---|---|---|---|---|
   | 0.0 | 0.054 (0.046) | 0.042 (0.037) | 0.79 | 0.47 | 0.50 |
   | 0.4 | 0.314 (0.293) | 0.253 (0.240) | 0.81 | 0.90 | 0.60 |
   | 0.8 | 0.587 (0.547) | 0.476 (0.446) | 0.81 | 0.99 | 0.67 |
   | 1.2 | 0.753 (0.704) | 0.624 (0.589) | 0.83 | 1.00 | 0.73 |
   Gaussian iid control: six / four 0.86-0.97 (Q2 alone 0.74-0.96). Reading: the six-criterion set passes a true book
   about 0.8 times as often as the four-criterion set (about 11-13 points less at Sharpe 0.4-1.2); Q2 (worst quarter)
   carries nearly all of it, Q1 adds little above Sharpe 0.4 (at true Sharpe 0.3 a quarter is positive with chance
   Phi(0.15) = 0.56, so the 50% bar is consistent with C1). The false-pass rate of a book with no edge falls from 0.054
   to 0.042. 189 months (power s3.8) gives the same figures within 0.005.
5. Quarterly view (user, 2026-11-28, chat: "it should also be judged on a quarterly view as well, since macro can change
   a lot in a year"). Q1 and Q2 are added as decisive criteria BEFORE any code and before anything after 2010 has been
   seen; adding criteria at this point is legitimate because no holdout number exists to be fitted. Reported, not
   decisive: every complete quarter's whole-book net return as a table (and the partial last quarter, marked); the share
   of rolling 4-quarter windows (consecutive complete quarters) with a positive compounded return; the longest run of
   consecutive losing quarters; the same table and lines for BASE.
6. Reported, not decisive (d), each over 2011-01..E unless stated: per pod alone (trend, carry, econ, value; one-part
   equal-risk book at k = 1, as the A2 POD lines); eras 2011-15, 2016-20, 2021-E for the book and each pod; k = 0 and
   the one-month delay; BASE gm-1.2.4 (f1d682c384) on the same holdout panel at k = 1 and k = 0 (context; its own
   criterion values); costs x2; P4 (S&P-hedged Sharpe: w = r - b x m, b by least squares with intercept over every month
   from 1975-01 to the month before, first value 1978-01, m = panel eq_us_spx; diagnostics M1: S&P alone); k = 1
   flagged share by year; Economic trend's D5 delay readings (k = 1, delays 0 / 1 / 3 / 6 / 12, 7.9 item 6); the
   register C19 statement (policy starved macro playbooks for much of the window: context, never an excuse); the
   expected-Sharpe line of item 4. The four B2 Incubator card rules (card 2 R1, card 3 R2, card 4 R1, card 4 R5) at their
   B2 fixed held size (0.10 / 0.40 per unit of rule risk, versions averaged, B2 positions code b2_batch 1.0.1; card 4 R1
   windows for every year whose entry date is inside the data, same dates and gates): DESCRIPTIVE ONLY, no verdict, they
   stay Incubator; the live record is their only route (7.10 item 4). Under WORKFLOW rule 5 the holdout is evidence only
   for parts documented before 2011 (7.2: Trend, ranked currency carry, energy carry, equity value); the book verdict
   is on the whole book as one registered object; no part gets a pod verdict (no Core part exists, 7.9 item 4).
   Print rule: registered statistics only. Pod, card-rule and market results: values only over >= 60 months, shorter as
   count and sign. Exception (whole book only = the judged book at any timing or cost, and BASE): the 2022 calendar
   return and the calendar-quarter returns print as numbers. Why: the 2022 criterion is decisive and the quarterly
   table already contains 2022's four quarters, so printing only a sign would hide nothing; a whole-book return is an
   aggregate over 61 markets after signals, scalers, caps and costs, from which no single vendor series can be
   recovered, and no Bloomberg or LSEG value is dated in the holdout months at all (item 2). No market-level number and
   no input value is printed; dates and counts are metadata.
7. Freeze record (e): docs/research/registration/FREEZE_2026-11-28.json, sha256
   e0a9c597fe0b0140f5d14427861e30746807de033690d97f95a0d590ebc1396e (line-normalised 7819ef7523b0a354...): config hashes
   (BASE f1d682c384, CANDIDATE 438a092b53, A1_INCUMBENT 77374d7bef, A2_CHALLENGER 1faa343535), engine gm-2.2.1 and the gm
   file hashes of engine_ref.json, the sha256 of the lib files already on the PC that the run imports (gm_engine,
   a1_panel, a2_batch, diag_a2, b2_batch, diag_preb, card_inputs, bbg_panel, bbgdata, postb2; lsegdata, lseg_rules
   imported, not read), the free-input digest, the A1 panel id, LOCK_v2, LOCK_CARD_v1, LOCK_LSEG_v5 (not read), the
   trial-log digest (103 book / pod rows, 6c3d104ee2c7e3a29fb664ba6e775dfded0f8ff3a5456b0993cb7c134a341f48 by
   diag_a2.trial_rows_digest), the line-normalised sha256 of the reports gm_a2_v1, gm_core_v1, gm_b2_v1, gm_postb2_v1,
   the window rule and the six criteria. The job pins this sha256 and STOPs before the seal opens if the file, or any
   item in it, differs from what the job finds (gm code, configs, lib files, locks, panel id, trial log, reports). The
   code of the holdout job itself is pinned in the job (LIB_SHA) and in the build note, not in the freeze record (it is
   written after it).
8. One time only (f). The seal opens only inside the job, through an explicit, logged unlock in holdout.py tied to the
   freeze sha256 (holdout.Unlock: the freeze file's sha256 = the registered one and no marker): gm/seal.py, gm_engine,
   a1_panel, card_inputs and b2_batch are unchanged and stay sealed for every other caller (tested). The job writes
   local\work\holdout_done_<freeze sha256>.txt after every gate has passed and every report line has been formed, and
   immediately before the first holdout statistic is printed; it STOPs at its start if that file exists. A second run is
   not allowed. A rerun is allowed only if the job stopped before writing the marker (no holdout statistic printed);
   it is logged in this file with the reason. If the job fails after the marker, there is no rerun: the failure is
   recorded and the FAIL consequence of item 4 applies.
9. Gates before any holdout statistic (STOP on a FAIL, nothing after 2010 printed): every pin of item 7; the A2 report
   facts (diag_a2.a2_facts), CORE BOOK V1 EMPTY (b2_batch.core_facts), the B2 report facts; the A1 panel rebuilt with its
   registered id; the A2-final book as run = the A2 report (diag_a2.as_run, sealed, as every job since A2); the holdout
   panel = the A1 panel on 1975-01..2010-12 (item 2); the unsealed run = the sealed run on the design months: positions
   and the k = 0 net return 1975-01..2010-12, and the k = 1 net return 1975-01..2010-11 (2010-12 differs by the holding
   cut of 7.3 item 5 by construction, not compared), tolerance 1e-12, for the judged book and for BASE; the four card
   rules' unsealed nets = their sealed B2 nets 1975-01..2010-11 and the sealed card nets = the B2 report (held months,
   episodes, Sharpe); truncation: the holdout builder with every loader cut at T (gm_engine.Cut; card inputs cut at T)
   against the full holdout build, at the 8 registered design dates (gm_engine.CUT_DATES) and at 2014-12-31,
   2018-12-31, 2022-12-31; stages panel returns, signals E / C / V, the judged book's positions (months <= T) and k = 1
   net (months before T's month), the four card nets (months before T's month); tolerance 1e-12; PASS or FAIL and counts
   printed, no value. Then the window (item 3).
10. Trial row: one row, family "holdout" (not "book" or "pod", so the trial-log digest of item 7 and the selection
   inflation are unchanged), config = the judged book's hash, the freeze sha256, the window and the verdict.
Addendum (second registration commit, 2026-11-28, before any code): the 2022 STOP of item 3. Closed readings for the code, fixed here: a 'losing quarter' (item 5) is a complete quarter with a return below 0; 'held months' of a card rule = window months whose earning position is not zero (card 4 R1: months with a non-zero daily position); era '2021-E' is printed as 2021-01..E; the k = 1 flagged share is printed for the years 2011..E's year (gm.execution.flag_share_by_year).
Code and gates: not written yet (registration only).
Addendum 2 (2026-11-28, session lead's decision, registered BEFORE the holdout.py 1.0.1 code and before any holdout statistic exists): the selection inflation that sets the book's expected Sharpe (item 4) is computed over the trial rows that competed to BE the book, the family "book" rows only: 40 rows with a 1990-2010 Sharpe, mean 1.482, sd 0.117, z 2.19 -> inflation +0.26, design minus inflation 1.439 - 0.26 = 1.18. PASS: expected Sharpe = 1.18; FAIL: the lower of 1.18 and the holdout net Sharpe; floored at 0 in both cases. Reasons: (1) pod and card-rule rows are not alternatives to the book: they are smaller sleeves with other volatilities and Sharpe ratios, so pooling them inflates the spread (sd 0.70 instead of 0.12) and with it z x sd (+1.78), which makes the consequence empty at any holdout result; 7.9 item 5 cannot have intended a mark-down that no result can move; (2) the choice is made before any holdout statistic exists, in sight of the design trial log only, which every earlier step already saw. This replaces item 4's "Closed choice, why the written figure decides" and its "expected Sharpe is 0.00 under BOTH outcomes" reading. The all-rows figure (+1.78 over 102 book / pod rows) stays a printed context line, not used. The freeze record does not pin the formula (it holds no inflation or expected-Sharpe item), so it and its sha256 are unchanged.
Addendum 3 (2026-11-28, docs only, registered BEFORE the run and before any holdout statistic; independent check CHECK_HOLDOUT M3, C1, C4): inputs that end or switch inside the window, from the frozen free inputs' METADATA only (first / last date of each file, digest 378d65b0...; the checker's input_end_dates.txt; no value read). Each is used as registered and as coded: no fill, no source change, no new series.
1. OECD CPI year-on-year (oecd_cpi_yoy.csv, preferred by signals.cpi_yoy; the FRED CPALTT01 fallbacks end earlier, e.g. CPALTT01JPM659N 2021-06): Japan ends 2021-06; Mexico 2024-07; South Africa 2025-01; Sweden, Norway, Switzerland (and France, Italy, Spain, Netherlands) 2025-12; the other countries 2026-08 / 2026-09.
   Economic trend: the inflation theme (zchg of CPI, lag 1, no forward fill) is missing for Japan from about 2021-08 (about 62 of the 189 window months), for Mexico from about 2024-09, for South Africa from about 2025-03, for Sweden / Norway / Switzerland from about 2026-02. Those markets' scores are the mean of the 3 themes present instead of 4: eq_jp_nikkei, bd_jp_10y, st_jp_2y, fx_jpy (local minus US) and every commodity, whose GLOBAL inflation mean then reads the US, Germany and China only.
   Value: CPI is forward-filled at most 18 months, so fx_jpy's value signal (rolling 60 values) is gone from about 2023-02 and bd_jp_10y's real-yield value from about 2024-02; fx_mxn from about 2026-03; fx_zar from about 2026-09.
2. Source switches inside the window (gm/panel.py first(): the ETF ahead of the front future): cm_copper is the CPER ETF from 2011-11 and cm_wheat the WEAT ETF from 2011-09; both were front futures in the design months, and the ETFs carry fees and their own roll.
3. Rates: the OECD GB and euro-area 3-month rates end 2026-01 and are carried at most 12 months (item 2); the JP 3-month rate (IR3TIB01JPM156N, from 2002-04) ends 2026-08 and the JP local rate is the call-rate splice after it; other 3-month rates end 2026-08 / 2026-09.
4. Other: the Ken French country files end 2025-12 (E4's 12-month lag reads them as registered); the BIS effective exchange rates NB*BIS end 2026-07 (trade theme at lag 1: decisions to 2026-08 covered); the card inputs end 2026-09 (core CPI at lag 1: the four card rules are covered to E); the OECD leading indicators end 2019-2024 but feed only the growth theme, which the book does not hold (econ_themes = inflation, trade, monetary, risk).
5. Expected window end corrected: the ^GSPC daily data in the frozen inputs end 2026-10-30, so the rule of item 3 (a ^GSPC day in month E+1) gives E = 2026-09 at most: 189 months, 63 complete quarters, no partial quarter (item 3's '2026-10 (190 months)' was an expectation, not the rule; condition (4), coverage, is computed by the job only). This is the registered treatment, as coded.
6. Departure named (C1): addendum 2 departs from 7.8 item 2 ("book" and "pod" rows) for the expected-Sharpe figure only; 7.8 item 2 stays as written for every other use. The freeze record's window rule text lacks the 2022 STOP of addendum c19388c (C4): the registration governs and the code implements it; the record is not changed (its sha256 is pinned).
Code and cloud gates (2026-11-28; entry 686e6b3 and addendum c19388c before the code; NOT RUN; no statistic of any month after 2010 computed on real data): tools/bbgq/lib/holdout.py 1.0.0 (sha256 2e37384dad0dc67c...), PC job tools/bbgq/jobs/gm_holdout_v1.py (b59bd3f2a2825c23..., pins holdout.py and the freeze sha256; every other lib file, report, lock, panel id and the trial log through the freeze record). The seal opens only through holdout.Unlock; gm/, gm_engine, a1_panel, card_inputs, b2_batch, diag_preb unchanged (engine_ref.json unchanged). Closed in the code: card 4 R1's holdout windows are b2_batch's logic re-written in holdout.card4_r1 (b2_batch stops its years at 2010), gated by an exact match with b2_batch on the sealed view; the monthly card rules run b2_batch.card_rules on the unsealed view with empty FX / TB3MS / EPS inputs (used only by rules not reported here); a pod or card Sharpe under 13 months prints the sign of its mean. Gates in the cloud: tests/holdout_smoke.py in run_tests (ALL TESTS PASSED, tools/bbgq/results/run_tests_gm_2026-11-28h_holdout.txt); mock truncation 11 of 11 PASS with the look-ahead control FAILING (tools/bbgq/results/holdout_trunc_mock_2026-11-28.txt). Queue and hash table: docs/research/batches/HOLDOUT_BUILD_2026-11-28.md.
Code 1.0.1 and cloud gates (2026-11-28; addendum 2 8b62682 before the code; NOT RUN): holdout.py 1.0.1 (sha256 ed71289080cd005e...): expected_sharpe uses the 'book' rows' inflation (PASS design minus it; FAIL min(that, holdout); floor 0), the EXPECTED SHARPE line prints it as decisive and the all-rows figure as context; job gm_holdout_v1 LIB_SHA updated (job sha256 66bb2738e202343c...). Freeze record unchanged (e0a9c597...). Smoke check of the formula added; mock truncation 11 of 11 PASS with the control FAILING (holdout_trunc_mock_2026-11-28b.txt); run_tests ALL TESTS PASSED (run_tests_gm_2026-11-28i_holdout.txt); build_engine rebuilt; hash table in the build note.
Code 1.0.2 and cloud gates (2026-11-28; independent check CHECK_HOLDOUT APPROVED WITH CORRECTIONS; addendum 3 a6635f1 before the code; NOT RUN): holdout.py 1.0.2 (sha256 c5c9e6bccbb87ed9...) and job gm_holdout_v1 (b14c1cbe67375b78..., LIB_SHA updated): M1 the marker holds every report line after its header (one exclusive create, before the first line is printed); M2 the HOLDOUT_TEST_CUTS hook removed, the job STOPs if it is set; M4 CRITERION lines and the trial-row note print C1 / C3 to 4 decimals and percentages to 3; C2 two-sided comparison; C3 'flat (n)'; C5 lib\gm\data checked against engine_ref.json; C6 a truncation FAIL names stages without a value. The marker's content is not registered (no change to the run). Freeze record unchanged (e0a9c597...). Mock truncation 11 of 11 PASS with the control FAILING (holdout_trunc_mock_2026-11-28c.txt); run_tests ALL TESTS PASSED (run_tests_gm_2026-11-28j_holdout.txt); build_engine rebuilt; hash table in the build note.
HOLDOUT RUN (2026-11-29 02:34-03:02 UTC, PC job gm_holdout_v1, holdout-1.0.2; report tools/bbgq/results/gm_holdout_v1.txt;
durable copy = the marker work\holdout_done_e0a9c597....txt on the PC, report lines sha256 4f6e71dc86d6ceb0; lib files read
back and matched before queuing; every freeze item, pin, identity (holdout panel = A1 panel, unsealed = sealed, B2 as run)
and the 11-date truncation PASS; the run is now SPENT: no second run).
VERDICT: PASS, 6 of 6 (window 2011-01..2026-09, 189 months, 63 quarters; k = 1, net): C1 Sharpe 0.3734; C2 worst fall
-16.085%; C3 correlation with the S&P -0.2780; C4 2022 +10.064%; Q1 quarters positive 55.556% (35 of 63); Q2 worst quarter
-7.175% (2015Q2). Consequence as registered: the A2-final book may start the live paper record as the main candidate; BASE
stays the paper book of record until a registered step changes that; nothing redesigned.
Expected Sharpe as registered (addendum 2): 1.18 (design 1.439 minus book-row inflation 0.26). READING (not decisive, no
rule changed): the holdout's own Sharpe is 0.37, about a quarter of the design figure; 1.18 is the registered centre of the
live bands, but the evidence supports planning on roughly 0.3-0.4 until the live record says otherwise.
Reported: k = 0 0.41 (6/6); one-month delay 0.22 (5 of 6); costs x2 0.20 (5 of 6); BASE gm-1.2.4 k = 1 0.31 (6/6). Eras
2011-15 0.53, 2016-20 0.01, 2021-26 0.47; volatility 5.7-8.3 %/yr (below the 10% target). Pods alone: trend 0.08, carry 0.22,
econ -0.09 (worst fall -47%), value -0.20; the book beats every pod alone (diversification). Economic trend delay check D5:
delay 3 months 0.32 vs delay 0 -0.09 ('slow reaction', as D5 found in design). S&P-hedged 0.35. Card rules (descriptive,
stay Incubator): card 4 R1 year-end window 0.73 (all three eras positive, worst fall -5.2%); card 2 R1 0.00; card 3 R2
-0.08; card 4 R5 -0.05. Rule 5: evidence counts only for parts documented before 2011; no pod verdict.
REVIEW: the book held up out of sample on every registered mark, but earns far less than in design (Sharpe ~0.37 vs 1.44),
is flat in 2016-20, and is sensitive to costs and delay (both halve the Sharpe). Trend and value were weak in 2011-26; the
result rests on diversification across four weak sleeves. Of the investor rules only the year-end window held up.
One trial row (family holdout) appended.

## Post-B2: replication check (R) and sizing re-test (S) (registered 2026-11-28, AFTER the B2 results were seen and BEFORE the post-B2 code and run): TESTING_PROTOCOL 7.12
Registered run entry (no rule, weight, threshold, gate, cost or market change of any existing pod, rule or book; no gm/
code change, so no feature version; the B2 verdicts and every earlier verdict stand unchanged). Why: after B2 the user
asked "why do these investors outperform if their rules don't make money; we are replicating them, something is
amiss", and asked for two things: (R) how much of real macro-fund returns our book explains, 1980-2010; (S) a re-test of
the ten B2-judged card rules with the investors' own sizing method ("size up when right, cut fast when wrong") instead
of B2's fixed size. Both run in one PC job (tools/bbgq/jobs/gm_postb2_v1.py, library tools/bbgq/lib/postb2.py), because
the Bloomberg store, the LSEG store and the A1 panel exist only on the PC. The builder read the B2 report (gm_b2_v1.txt,
already public in the repo) and the card notes; no statistic of part R or of the overlay has been computed on any data.
1. Status of each part.
   a. R is descriptive, zero-slot (as a 7.5 diagnostic): it adopts, drops or resizes nothing and has no gate. It answers
      one question: what share of each fund index's mean excess return 1980-2010 a linear combination of our existing
      series explains.
   b. S is a SECOND LOOK after the B2 results were seen. Every overlay number below is fixed before any overlay result,
      but the decision to re-test the rules with a sizing overlay, and which rules, were made after seeing B2. So: each
      overlay item is a NEW item ("card n Rk + sizing overlay"), hindsight-flagged twice (rule 5: card rule layers are
      never Core, 7.2 item 3; and "second look after B2 results"), Incubator at best (shadow), never Core. The B2 label
      of the plain rule is not reopened: a SHELVED rule stays Shelved and an Incubator rule stays Incubator whatever
      its overlay item shows.
   c. Departure, registered as TESTING_PROTOCOL 7.12 (same commit): 7.7 says "Shelved: the rest; logged, never re-run
      with tweaks". The sizing overlay is a re-run of six Shelved rules with a new sizing layer. It is allowed only as a
      separately labelled second-look item under item 1b, counted in the trial log (item 16), at the user's request.
2. R targets (Bloomberg LOCK_v2 d85a46cb..., file 4 sheet Benchmarks2, field PX_LAST, monthly), as named in the pull
   request builder (docs/data_requests/bloomberg_v5/bloomberg_v5_tickers.csv; the "?" there means the ticker was not
   confirmed by a name field when requested, so the identity of each index is the request's, unverified):
   | Ticker | Requested as | Expected months (bbg_check_v2 metadata) |
   |---|---|---|
   | HEDGGLMA Index | Credit Suisse Hedge Fund Index, Global Macro (discretionary macro funds) | 1993-12..2010-12 |
   | BARCSYST Index | Barclay Systematic Traders Index | 1980-01..2010-12 |
   | BARCBTOP Index | Barclay BTOP50 Index | 1986-12..2010-12 |
   | EHFI251 Index | Eurekahedge CTA / managed futures | 1999-11..2010-12 |
   | EHFI253 Index | Eurekahedge macro | 1999-11..2010-12 |
   Read only through bbgdata (bbgdata-1.2.0, Panel(work) with the design part only; the sealed part is never loaded):
   series id "<ticker>|PX_LAST", per "M", as known on 2010-12-31 (Panel.asof("2010-12-31").series). A target is used only
   if its catalog row has status "ok" and an empty duplicate_of (else listed as "not used" with its status; the job
   STOPs if none is usable). Consequence, stated now: Benchmarks2 has a registered live delay of 20 days
   (tools/bbgq/live_sources.csv), so the December 2010 values are not known on 2010-12-31 and every index window ends
   at 2010-11; the as-of read is kept, not bypassed.
3. R returns and cash. Index return of month t = PX(t) / PX(t-1) - 1 (consecutive month-end observations only). Excess
   of cash = minus TB3MS(t-1) / 1200, i.e. the 3-month T-bill rate known at the start of month t (gm/panel.py's
   convention for equity excess returns: "rate known at the start of the month"). TB3MS comes from the free inputs
   (gm_free_inputs.zip, panel.F("TB3MS") under the 2010-12-31 cut, exactly the series the B2 job read for card 3 R4):
   LOCK_CARD_v1 holds no TB3MS file, so the request's "TB3MS from LOCK_CARD_v1" is read as the free series (correction,
   no choice). A month enters when the index return and TB3MS(t-1) exist.
4. R explanatory sets (all net of costs, 1975-01..2010-12 as run, k = 1 unless named; all from the registered engine
   paths, nothing re-fitted):
   - a1: the A2-final book (gm-2.0.4-candidate-x1, 77374d7bef; diag_a2.as_run, the k = 1 book, net).
   - a2: its four pods, each alone at 10% (diag_a2.pod_book, masks trend / carry / econ / value), jointly. Value starts
     about 1982-04 (345 months): a pod month without a return enters as 0 (the pod held nothing), counted.
   - b: a2 + eq_us_spx's k = 1 excess return (b2_batch inputs R1["eq_us_spx"]).
   - c: b + the four B2 Incubator rule layers (card 2 R1, card 3 R2, card 4 R1, card 4 R5) at their held size
     (b2_batch.rule_run net, k = 1 or card 4 daily windows), 0 outside their windows.
   - d (context): b + all ten B2-judged rule layers at their held size.
   - a1 at k = 0 (context line): the same book on the engine's same-close path (book.run) with eq_us_spx's k = 0 return,
     because index months run month-end to month-end while k = 1 months start one trading day later (a one-day offset
     that can only lower the k = 1 fit).
5. R statistics, per index and set, on the common months: months; the index's mean excess return %/yr (x 1200) and
   Sharpe (gm.stats.sharpe); correlation of the index with the a1 book and with eq_us_spx (Pearson); OLS of the index's
   excess return on the set with intercept: R2 and adjusted R2, alpha %/yr (intercept x 1200) with its Newey-West t
   (Bartlett, 6 lags: the protocol's registered reported line, 7.1 table), every beta; share of the index's mean excess
   return the set explains = 1 - alpha / mean (printed only when the mean is above 0, else "n/a (mean <= 0)"). Eras
   1975-89 / 1990-2010 (the registered ERAS) for each set: months, alpha, NW t, R2, share; an era with fewer than 60
   months prints count and sign only (BTOP50 1987-89, every index starting later has no 1975-89 cell). No bootstrap,
   no test, no threshold.
6. R known limits, stated in the report and the note: (a) index returns are net of fees, ours are before fees (net of
   costs only): a fee of 2 and 20 lowers a fund's excess return by roughly 3-4 %/yr, so alpha and share explained are
   biased against the funds' gross skill, not toward it; (b) hedge-fund database indexes carry self-selection, backfill
   and survivorship biases (funds report when they wish, and dead funds leave); (c) the Credit Suisse index is
   asset-weighted (large funds dominate); the Barclay and Eurekahedge indexes are averages of reporting programmes
   (provider descriptions, not checked here); (d) ticker identities unverified (item 2); (e) the book is a 61-market
   futures book at a 10% target with registered costs; funds hold other instruments (options, credit, single stocks) and
   use leverage freely; (f) MANAGER-LEVEL RECORDS ARE NOT AVAILABLE: month-by-month returns of Duquesne, Quantum, Tudor,
   Bridgewater, Elliott, Graham, Andurand's funds and Karsan's fund are not free; only approximate annual figures exist
   (press, book charts), so no manager is fitted; Karsan's fund and Andurand's 2011+ years fall in the sealed holdout in
   any case (7.3 item 5), so even with data they could not be read now.
7. S numbers from the cards: none. The cards and the claim quotes they cite (macro-vault pipeline/card_1.4_*/pack/
   CLAIMS.json) give no loss level, gain level or add multiple. Card 1: "No price stop: they give no level" (s6);
   "adding if the p&l is good" (Bessent, MT141-C11-1), "when I'm hot, I'm supposed to turn the dial way up"
   (Druckenmiller, MT148-C08-3), "if I was down I had not earned the right to play big" (MT153-C11-4), "a third of a
   position and then ... I go" (MT153-C10-3: already B2's entry version E3); against a price stop: "if the reason I
   bought a stock is no longer the case I don't care what I paid for it" (MT151-C07-2), and Bessent as an allocator
   adds "when they are in a slump" (MT141-C12-1). Card 2: "When to cut, stops: they do not say". Card 3: "Dropped: no
   stop level in any quote"; "never add as it loses" is the card reader's, in no quote. Card 5: "I want to to reduce my
   positions" when he does not understand the market (MT125-C08-7), "No exact trigger"; the card's analyst bar (one
   monthly standard deviation against the view) is the reader's. So every number in item 8 is a registered grid value
   or a convention, each a tuned knob (item 12).
8. S overlay, per rule, on its B2 positions (b2_batch-1.0.1, unchanged: versions, E3, fixed sizes, held size, costs).
   a. Trade group = the units of one version that share one direction array: card 1 R5 = (version, currency) with its
      stock leg and, in the stocks-and-bond form, its bond leg; every other monthly rule = the version (card 1 R1, R2:
      both legs; card 3 R2, card 4 R5: the 2s10s pair; card 2, card 3 R4: one leg); card 4 R1, R3 = (version, window).
   b. Episode = a maximal run of decision months in which the group's direction is the same non-zero value (card 4:
      the window's held days). First month t0 of a monthly episode: the first decision month of the run.
   c. Trigger P&L, known at the decision close: C(s) = sum over months t = t0+1..s of sum over the group's markets of
      b(t-1) x R(t), b = the group's B2 position in rule units (before the overlay and before averaging), R = the panel's
      month-end excess return (k = 0; a missing R counts 0): the same measure as E3's "moved the trade's way" (B2 item
      5c), so the trigger reads nothing after the close of month-end s. Card 4 R1, R3 (daily, their native frequency): C(d)
      = sum over held days d' <= d of b x the ^GSPC price return of d' (close to close); E14's carry part is spread over
      the month from the month's panel return, so it is NOT known inside the month and is left out of the trigger (the
      earned return stays E14's e(d)).
   d. Unit of loss and gain: s0 = 0.40 / sqrt(12), the monthly volatility the B2 sizing gives one full unit of rule risk
      (card specs s5: notional 0.40 / annual volatility; every B2 form sums to 0.40 per version at entry). Constant,
      known in advance, no estimate. Because C is measured on the B2 position actually held, an E3 version that holds a
      third must move three times as far before its trigger: the levels are on money, not on price.
   e. Overlay factor f per group and decision month (card 4: per day): f = 1 at t0. Cut: the first month s > t0 with C(s)
      < -L x s0 sets f = 0 from s to the end of the episode (flat until the group's next new on-run; a cut cannot be
      undone inside its episode). Add (cells with add on): the first month s > t0 with C(s) > G x s0 sets f = 2 from s on;
      it stays 2 until the episode ends or a cut sets 0 (a cut is checked first in the same month). Card 4: the state
      after the close of day d sets f for days d+1 onwards (held days entry < day <= exit, as B2).
   f. Position = f x the B2 position of the group, both legs of a pair scaled by the same factor (the hedge ratio is
      kept, as E11's one-factor joint caps keep a vector's shape). Caps: the B2 card rule layers carry no position cap
      (b2_batch items 5d-5g: 0.40 / volatility, held size 0.25, no rescaling; E11 joint caps belong to Strip reversion and
      Curve carry), so none is added or removed; while added, a group holds two units of rule risk (20% volatility at
      held size), stated, not capped.
   g. Timing and costs unchanged: monthly rules earn at k = 1 (the position decided at s earns month s + 1), costs on the
      averaged position (b2_batch monthly_returns, book.run conventions, so a cut or an add pays its trade); card 4
      R1, R3: the B2 day accounting (entry / exit one-way on each change of the daily position, roll pro rata).
9. S grid and averaging (E7: versions averaged, no picking). Overlay cells (L, add): (1, off), (2, off), (1, on with G =
   1), (2, on with G = 2). Each rule's overlay position = the mean over its B2 versions and the four cells of f x the
   version's position (an off version counts 0). Versions per rule = B2 versions x 4: card 1 R1 64, R2 64, R5 32, card 2
   R1 8, R2 8, card 3 R2 16, R4 16, card 4 R1 24, R3 8, R5 8 = 248 (62 x 4).
10. S tests and verdicts per rule (as B2, Core book v1 EMPTY): F0 on the overlay positions (held months from the rule's
   first decision month to 2010-11 and episodes, diag_preb.f0; card 4 R1, R3 on held months 1975-2010); T1 alpha against
   the empty Core book (= mean) with the whole-month bootstrap (gm.stats.alpha_boot, 10,000 resamples, block 6, seed
   20261101), raw p (no Holm count: nothing Core-eligible); T2 alpha at twice the costs (printed); T3 1,000 placebos,
   seed 20261101, the B2 date maps and moved windows exactly (b2_batch.rule_placebo's order), with the overlay RE-RUN on
   each placebo's positions and the destination month's returns (monthly rules: every unit's direction array moved
   jointly, legs re-sized by the destination's volatility, E3 and fixed sizes re-applied, a market without volatility
   holds nothing = the b2_batch 1.0.1 mask; card 4: moved windows, gates re-read, the trigger on the moved days); T4 not
   applicable. Verdict: F0 met and T1 alpha > 0 and T3 pass -> "INCUBATOR (second look)"; else "SHELVED (second look)";
   F0 not met -> "not judgeable (second look)". The B2 verdict of the plain rule is printed beside, unchanged.
11. S payoff shape (the direct test of "size up when right, cut fast when wrong"): per rule, on its B2 window, d(t) =
   overlay net minus the B2 fixed-size net. Printed: Sharpe difference (gm.stats.paired_sr_test: paired stationary
   bootstrap, 10,000, block 6, seed 20261101; dSR, one-sided 95% lower bound, p) and the mean difference %/yr with its
   one-sided 95% lower bound (b2_batch.alpha_lb on d). Reported, no gate: the overlay item's verdict is item 10's.
12. S reported lines per rule: OVERLAY counts (episodes, and per cell the episodes cut and the episodes added, counts);
   ERAS; POD line (Sharpe, mean, achieved volatility, max drawdown, skew, Lo-adjusted Sharpe); each cell alone (all B2
   versions, one cell): Sharpe, mean, dSR against fixed size with its lower bound; "cells with dSR > 0: k of 4"; TUNED
   KNOBS = B2's count + 3 (the L grid {1, 2}, G = L, the 2x add multiple), "hindsight-flagged; second look after B2
   results". Then the selection inflation of 7.8 item 2 twice: over the shipped trial log's book / pod rows, and with
   this run's 50 pod rows added.
13. Identity and as-run checks, before any statistic (STOP on a difference): (a) b2_batch.identity with diag_preb on the
   same inputs (as the B2 job); (b) the overlay with every factor 1 (cell "off") gives each rule's B2 net series exactly
   (b2_batch.rule_run / card4_run on the same inputs: max absolute difference 0 on every month of the net series, and the same
   positions); (c) F0 on the B2 positions = the B2 report's F0 lines (held months, episodes) and each rule's B2 POD
   Sharpe recomputed = the report's POD line to 2 decimals (the B2 positions as run); (d) the B2 report carries "B2 JOB
   DONE" and the registered "B2 SUMMARY" line (four INCUBATOR, seven SHELVED as recorded); (e) the A2-final book as run
   (diag_a2.as_run against the A2 report), as every job since A2.
14. Seal and truncation: all inputs cut at 2010-12-31 (gm.seal), outputs checked by gm.seal.check_output; the Bloomberg
   reader is opened on its design part (no holdout key). Overlay truncation gate at the 8 cut dates of
   gm_engine.CUT_DATES: every B2 rule stage (b2_batch.rule_stages) plus, per rule, the overlay trigger P&L per group,
   the overlay factors, the overlay rule position (or daily position), gross and net, rebuilt with every input dated
   after T removed and compared for months (days) <= T ('T-1' stages, which need month t+1's first trading day, for
   months <= T - 1); 0 differing cells = PASS. Control: a trigger that reads next month's panel return (card 4: the next
   day's price return) must FAIL. Part R's explanatory series are the registered engine paths already truncation-gated
   (A2, Core v1, B2 jobs); its index series are read as of 2010-12-31.
15. Printing (as B2 item 11): Sharpe ratios, means, alphas, t-statistics, R2, betas, shares, p-values and correlations
   only over at least 60 months, else count and sign; worst-month levels not printed; ids, counts, dates of first and
   last index months, PASS / FAIL; no Bloomberg or LSEG value (an index level or return is never printed).
16. Trial count (7.8 item 1): 55 TRIAL ROW lines, appended to gm/trials.csv by the coordinator: 10 "pod" rows (each rule
   + overlay, all four cells averaged; sr_9010, t_9010, maxdd_9010, sr_7589, turnover as B2, empty under 60 months), 40
   "pod" rows (each rule with each overlay cell alone: the new versions this look adds, counted so that the selection
   inflation sees every one), 5 "diag" rows (the replication check per index used; a target not used gives no row).
   Placebos and paired differences are report lines of their trial.
17. Job (tools/bbgq/jobs/gm_postb2_v1.py, the gm_b2_v1 pattern): STOP before any Bloomberg or LSEG value is read unless
   the gm .py files equal engine_ref.json's code block; sha256(lib\engine_ref.json) = cebd4932...c955e39; ENGINE_VERSION
   gm-2.2.1 and the four config hashes; lib postb2.py, b2_batch.py (1.0.1, b16b68a4...), diag_preb.py, card_inputs.py,
   diag_a2.py, a2_batch.py, a1_panel.py, gm_engine.py, bbg_panel.py, bbgdata.py, lsegdata.py, lseg_rules.py and the
   five LSEG config lists = LIB_SHA (the lists also = the store manifest); the book / pod rows of lib\gm\trials.csv =
   the digest of gm/trials.csv at the registration commit (53 rows, bf660c0e9c9b235d8a648c1eb14504e139822ff3d27edaf0ef8a92f99ae272fe);
   results\gm_a2_v1.txt (A2 facts), gm_core_v1.txt (CORE BOOK V1 EMPTY), gm_b2_v1.txt (item 13d) and, by sha256, the
   repo copy of gm_b2_v1.txt; Bloomberg LOCK_v2; LSEG LOCK_LSEG_v5; gm_card_inputs.zip = LOCK_CARD_v1 file by file; the
   free inputs = the reference; then the A1 panel rebuilt (id e7f98d44...), the A2-final book as run, the identity
   checks (item 13), the truncation gate (item 14), part R, part S, the trial rows, "POSTB2 JOB DONE". Only the forward
   EPS is read from LSEG (card 3 R4); no strip contract. Nothing is written to lib\, the stores or work\a1\.
18. Cloud: no statistic of part R or of the overlay on Bloomberg, LSEG, A1 or free data. Cloud work = the code,
   tests/postb2_smoke.py in tests/run_tests.py (mocks: the overlay by hand on small cases, identity with the overlay off,
   cut / add timing and persistence, pairs scaled together, card 4 daily trigger on the price return, placebo re-run,
   paired difference, part R on invented index series with a known answer, the as-of read ending at 2010-11 on a mock
   reader, truncation with its failing control, printing, trial rows, job STOP paths), the shipped trial log
   tests/data/trials_postb2_shipped.csv (= gm/trials.csv at the registration commit), build_engine and the build note
   docs/research/batches/POSTB2_BUILD_2026-11-28.md (sha256 table and queue).
19. After the run (an "outcomes" paragraph under this entry): part R's shares explained per index and set; part S's
   second-look verdicts and payoff-shape lines; nothing else in the specs, the register or 7.x changes from this run.
Readings closed while writing the code (2026-11-28, registered BEFORE the code commit and any run; no data read; none
changes a rule or a number of items 1-16; items above are not rewritten):
(1) Item 14's card 4 control: a trigger that reads the next day's return sets day k + 1 from day k + 1's own return, a
read dated on the position's day, which no cut at a day's close can see. The daily control therefore reads day k + 2's
return (dated after the position's day); the cloud mock gate checks it at 1984-12-31, inside a card 4 R1 window, where
a card 4 stage must differ. The monthly control stays next month's panel return.
(2) Item 17's "by sha256, the repo copy of gm_b2_v1.txt": the sha256 of the report's lines with line endings normalised
("\n".join of its lines; the PC writes CRLF), aac264a0d236816f689432d97bf659f350b181c612fb9927c1b6984e4f61b5d4, so a
copy that differs only in line endings passes and any changed character fails.
(3) Item 4's "a1 at k = 0 ... with eq_us_spx's k = 0 return": a1 holds no S&P term, so the context fit is the k = 0
book alone ("R FIT | <index> | set a1 at k = 0 (context)"), and the k = 0 S&P return enters an "R INDEX K0" line
(correlations of the index with the k = 0 book and the k = 0 eq_us_spx return).
(4) Items 11-12 and 16: the PAYOFF SHAPE, FIXED SIZE, CELL and CELLS lines print for every rule, also one whose overlay
item is not judgeable under F0 (T1-T4 are then not computed), so the 40 cell rows always exist.
(5) Item 13c also compares each rule's window length (months) with the B2 report's POD line.
(6) Item 4's sets: the a1 regressor is the k = 1 book's net series as returned by diag_a2.as_run (the run that is
checked against the A2 report); the pods are recomputed by diag_a2.pod_book on the same inputs (as_run checks the same
four pods to 2 decimals).
Code and cloud gates (2026-11-28; entry 2195a0f and readings ab536d9 before the code; NOT RUN; no post-B2 statistic
computed in the cloud): tools/bbgq/lib/postb2.py 1.0.0 (sha256 fe29bd4de4f3cc479c1ce7144e9808c3361e5fb8d3be165dd132fe7787adf236),
PC job tools/bbgq/jobs/gm_postb2_v1.py (sha256 54fcaf38101c18cb7e2da3266c05d27dd8b3834c9a6af79648a0569855e77de1),
tests/postb2_smoke.py (51 checks, in tests/run_tests.py), tests/data/trials_postb2_shipped.csv (= gm/trials.csv at
2195a0f), tools/bbgq/postb2_trunc_mock.py; build_engine ships the lib and the job. gm/ unchanged (code = engine_ref.json,
0 differing), so the 2026-11-28d k = 0 reproduction and engine truncation stand. Gates: overlay truncation 8 of 8, 308
stages, mock inputs, control FAILS monthly (2007-06-30) and on a card 4 stage (1984-12-31)
(tools/bbgq/results/postb2_trunc_mock_2026-11-28.txt); run_tests ALL TESTS PASSED
(results/run_tests_gm_2026-11-28f_postb2.txt). NOT RUN: queue in docs/research/batches/POSTB2_BUILD_2026-11-28.md.
Commit ids as pushed (rebased before the push; content identical): registration 1ea0650 (was 2195a0f), readings
16e7938 (was ab536d9), code 2055cf0 (was 1edbb85). The ids in this paragraph, in postb2.py's comment and in the code
commit message are the pre-rebase ones (CHECK_POSTB2 M1; postb2.py not edited for this).
Corrections after the independent check (CHECK_POSTB2, APPROVED WITH CORRECTIONS, 2026-11-28; registered BEFORE the
postb2-1.0.1 code and BEFORE any run; items above are not rewritten; no result was read for any of them; the checker's
probes ran on mocks only; M2 was found from metadata, bbg_check_v2's STALE(1) flag on BARCSYST, no value read):
- M2 (item 3): a month inside a run of 6 or more equal month-end levels (bbg_check STALE definition: 5 or more
  consecutive zero changes) has no index return; such months are counted, dated and left out of every fit. The R TARGET
  line prints "zero-change months n | stale runs (>= 6 equal levels) k: first..last, ... | months dropped m" (counts and
  dates only, item 15). A run of 5 equal levels (4 zero changes) is kept.
- C2 (item 5): an R ERAS cell prints with the months of its own regression and its share uses the index mean over
  those months (identical on the registered inputs, where no regressor month is missing).
- C3 (item 2): a target whose excess series is empty after item 3 is "NOT USED: no index return" (no crash; part S runs).
- C5 (item 12 with reading 4): a rule whose overlay item is not judgeable also prints its ERAS, POD and TUNED KNOBS lines.
- C9 (item 8f): the OVERLAY line states "an added group holds 2 units of rule risk (20% volatility at held size)".
- Noted for the outcomes paragraph, no code change: C1 (F0 of card 4 R1 / R3 is counted on the averaged position; the
  overlay cuts versions separately and can break the form A / form C netting that made B2's episodes, so a "not
  judgeable" there would come from netting and the episode rule, not from the overlay's effect); C8 (7.12 item 3 "every
  overlay version is a row" is met as item 16 writes it: 50 pod rows, the four cells alone and the average, not 248).
Code 1.0.1 and cloud gates (2026-11-28; corrections 7b064c0 before the code; NOT RUN): tools/bbgq/lib/postb2.py 1.0.1
(sha256 ecfa54ce28e6809c3ad2d5a6139050dde93709bf7b3016bc3070beac538e27f6; replaces 1.0.0 fe29bd4d...), job
gm_postb2_v1.py (sha256 26032c936108b7ed427de2562a23394e3288c8120dbb37bde72db2fa385c079d; LIB_SHA updated; R TARGET
carries the stale clause), tests/postb2_smoke.py 50 checks (+4: M2 6-level run dropped and dated / 5-level run kept, C3,
C5, C9; the 1.0.0 count was 46, not the 51 written above). Gates: overlay truncation 8 of 8, 308 stages, controls FAIL
(tools/bbgq/results/postb2_trunc_mock_2026-11-28b.txt); run_tests ALL TESTS PASSED
(results/run_tests_gm_2026-11-28g_postb2.txt); build_engine: packaged postb2.py and gm_postb2_v1.py byte-identical; gm/
unchanged. NOT RUN: queue in docs/research/batches/POSTB2_BUILD_2026-11-28.md.
POST-B2 RUN (2026-11-28, PC job gm_postb2_v1, postb2-1.0.1; report tools/bbgq/results/gm_postb2_v1.txt; files read back
from the PC and matched the build-note sha256 before queuing; every pin, the overlay-off = B2 identity (10 of 10, diff
0), B2 as run and the 8-date truncation PASS; check CHECK_POSTB2 APPROVED WITH CORRECTIONS, M1-M2 + C2, C3, C5, C9 applied).
ERRATUM (found when reading the report; no rerun): the printed "share explained" divides a MONTHLY alpha by an ANNUAL
mean (postb2.py _share: alpha is beta[0] per month, mean = y.mean() * 12), so every printed share is about
1 - (1 - true share) / 12. The correct value under the registered formula 1 - alpha / mean, from the printed alpha and
mean (both %/yr, >= 132 months), is given below; R2, alphas, t values and betas are unaffected. Fix in a later version.
Outcomes part R (descriptive; to 2010-11; index identities unverified; index net of fees, ours before fees):
- HEDGGLMA (Credit Suisse Global Macro, 1994-01..2010-11, 203 months; mean excess 8.87 %/yr, Sharpe 0.89; correlation
  with the book 0.38, with the S&P 0.19): R2 0.15 (book) -> 0.17 (four pods) -> 0.21 (+ S&P) -> 0.22 (+ four Incubator
  rules) -> 0.28 (+ all ten rules); alpha 3.12 -> 2.53 -> 2.06 -> 1.91 -> 1.49 %/yr, NW t 1.34 -> 0.68 (never
  significant); corrected share of the mean explained 0.65 / 0.71 / 0.77 / 0.78 / 0.83.
- BARCSYST (Barclay Systematic Traders, 1987-01..2010-11, 287 months after 83 stale months 1980-02..1986-12 dropped;
  mean 5.86, Sharpe 0.42) and BARCBTOP (BTOP50, 287 months; mean 5.60, Sharpe 0.54): fully explained, mostly by Trend
  (betas 0.65 / 0.54; R2 0.25 / 0.33 with four pods, 0.39-0.40 in 1990-2010); alpha about 0 (-0.2 %/yr) on four pods,
  negative in 1990-2010 (-3.3 / -2.7 %/yr). Corrected shares four pods 1.04 / 1.04.
- EHFI251 / EHFI253 (Eurekahedge, 1999-12..2010-11, 132 months; Sharpe 1.55 / 1.89): little explained (corrected shares
  four pods 0.24 / 0.36; alpha 6.4 / 5.4 %/yr, NW t 2.9 / 3.7). EHFI251's correlation 0.60 with the S&P and 0.09 with
  the book does not fit a CTA index: its identity ('Eurekahedge CTA ?') is doubtful; both read as unreliable.
Outcomes part S (second look, hindsight-flagged twice, never Core; B2 verdicts stand):
- Payoff shape (overlay minus fixed size, dSR, one-sided lb95): card 1 R1 -0.13 (-0.30), card 1 R2 +0.14 (-0.01), card 1
  R5 -0.10 (-0.19), card 2 R1 0.00, card 2 R2 +0.06, card 3 R2 -0.20 (-0.41), card 3 R4 +0.11 (-0.07), card 4 R1 -0.03,
  card 4 R3 +0.04 (+0.01; a rule that loses money), card 4 R5 -0.04. The overlay does not lift any rule that earns.
- Second-look verdicts: INCUBATOR card 2 R1, card 4 R1 (as in B2); SHELVED card 1 R1, R2, R5, card 2 R2, card 3 R2
  (B2 Incubator), card 4 R3, card 4 R5 (B2 Incubator); NOT JUDGEABLE card 3 R4 (F0 not met with the overlay).
- 55 trial rows appended (50 pod: 10 rule-with-overlay + 40 cell-alone; 5 diag); selection inflation with them +1.78 (C8:
  one row per cell, as 7.8 item 1).
REVIEW: (1) Trend followers are replicated: our book explains the CTA indexes in full. (2) Discretionary macro funds
earn 8.9 %/yr over cash net of fees; our exposures account for about two thirds to four fifths of that average, but
only about a fifth of their month-to-month moves (R2 0.15-0.28): the funds do largely different things month by month,
and what is left (1.5-3 %/yr net, more gross of fees) is not significant over 203 months. (3) Size-up / cut-fast does
not rescue the card rules; it hurts the steady ones. The gap is in discretionary choices and instruments the rules do
not see, not in sizing. The four B2 Incubator rules stay on the live watch list as registered (B2 verdicts stand).

## Batch B2: Strip reversion and ten card rule layers (registered 2026-11-28, BEFORE the B2 code and run): TESTING_PROTOCOL 7.6 step 9, 7.7, 7.8, register T11, T13-T32
Registered run entry (no rule, weight, threshold, gate, cost or market change; no gm/ code change, so no feature
version: the pod and the rule-layer engine are new code under their specs in tools/bbgq/lib, and BASE / CANDIDATE at
k = 0 are untouched; no statistic of Strip reversion or of any card rule has been computed on any data, cloud or PC;
the builder read only the pre-B and B1 reports the job pins, i.e. gate outcomes and counts). The LSEG store and the A1
panel exist only on the PC, so every statistic is computed by one PC job (tools/bbgq/jobs/gm_b2_v1.py, library
tools/bbgq/lib/b2_batch.py). Every choice below is closed from the registered text (7.x, the specs, the pre-B entry
and its addenda, the B1 entry, the data entries), with the reason; none reads a result.
1. The registered text. 7.6 step 9: "Batch B2 = Strip reversion (2 versions), only if R1 passes and daily settlements of
   dollar contracts 1-8 are locked (else dropped unbuilt, logged); Curve carry if moved; and every card rule that
   survives its gates"; "Each card rule is tested and labelled on its own (Incubator, Shelved or not judgeable); a
   card's shadow pod is the sum of its Incubator rules, netted with every other card's (register B19) ... A netting
   report shows any standing net position left after netting (register C7; reported)." Budget rule: "WORKFLOW's 'at
   most 4' counts new systematic pods only. Card rule layers do not count". 7.7: Window, Held size ("A rule layer's
   test return is its position return times 0.10 / 0.40 ... no rescaling"), T1-T4, F0, Verdicts, reported list, P3,
   P4. 7.2 item 5: "Strip reversion is qualified but has no registered live source ... becomes Core-eligible only if
   LSEG is registered as a live source (7.10 item 3) before B2 starts." 7.3 items 1-5. CORE BOOK V1 RUN: EMPTY, so "B
   tests read alpha against a zero book (the pod's own mean)". 7.8 items 1-4.
2. Contents, from the registered outcomes (PRE-B DIAGNOSTICS RUN; B1 RUN):
   a. Strip reversion, versions A (adjacent spread S_n) and B (adjacent curvature K_n): R1 PASS (882 of 1,179, 0.748);
      precondition "daily settlements of dollar contracts 1-8 locked" met by LOCK_LSEG_v5 (pre-B item 4).
   b. Card rule layers judged in B2 (F0), with the versions the gates kept:
      | Rule | Versions in B2 | Gates applied |
      |---|---|---|
      | card 1 R1 Squeeze | 8 (L 6/12 x FEDFUNDS/GS10 x R4 gate off/on) x entry E1/E3 = 16 | C1-D1 pass; C1-D2 both legs stay; C2-D1 FAIL: no floor versions |
      | card 1 R2 Tightening into warnings | 8 (T 6/12 x k 2/3 x gate off/on) x E1/E3 = 16 | as R1 |
      | card 1 R5 After the fall | 4 (G 15/10 x stocks / stocks and bond) x E1/E3 = 8 | C1-D1 pass; C1-D2 both legs stay |
      | card 2 R1 Not paid to hold | 2: bar 'third' x hedge gate off / on (C2-D2 left out the two bar-0.0 versions) | C2-D2 |
      | card 2 R2 Rates-only repricing | 2: X 1.5 and X 1.0, labour gate off (C2-D2 left out both gate-on versions) | C2-D2 |
      | card 3 R2 Steepener | 2 (bar 1.0 / expanding mean) x sizing off/on = 4 | C3-D1 kept, FLAGGED (0.529) |
      | card 3 R4 No alternative | 2 (B 1.0 / 0.0) x sizing off/on = 4 | C3-D1 kept, FLAGGED (0.631) |
      | card 4 R1 Year-end window | 6 (entry end-October / mid-December x form A/B/C) | C4-D1 FAIL: no sizing versions |
      | card 4 R3 After the ramp | 2 (window 1 / window 2) | C4-D1 FAIL: no sizing versions |
      | card 4 R5 Disinflation steepener | 2 (inflation only / plus Fed cut) | C4-D2: R5 stays; no sizing version exists |
      62 rule versions in all. Card 3 C3-D2 kept the R1 activity gate, which changes nothing here (card 3 R1 is not
      judgeable). Card 3's sizing version and card 1's entry versions are versions of the card text (7.6 step 9 table
      "with entry or sizing versions"; card specs s6), so B2 builds them.
   c. Not in B2: Curve carry (B1 SHELVED, not moved); card 1 R3, R4, card 3 R1, R3, card 4 R2, R4, card 5 R1 (not
      judgeable or dropped: analyst watch conditions, logged in the pre-B outcomes); card 1 R6, card 5 R2 (held back).
3. Core eligibility when the batch starts (7.7 T1): Strip reversion is 7.2-qualified but has no registered live source
   (lsegdata LIVE_START is not set; Eurodollar futures ended in 2023 and the live dollar strip, SOFR, has no design
   history and needs its own 60-month normal, spec s8); so B2 has NO Core-eligible pod, the Holm count is 0, raw p
   values are reported outside it, and no B2 item can be Core. Card rule layers are never Core (7.2 item 3; WORKFLOW
   s6). T2 is printed, decisive only for Core (as B1). The budget rule is met (one systematic pod; rule layers do not
   count).
4. Strip reversion, closed here (spec s3-s9; the R1 readings of the pre-B entry item 5 R1 a-h kept wherever they apply,
   so the pod reads the same strip, normal and stale screen that passed R1):
   a. Currencies: sr_usd (Eurodollar, ED) and sr_eur (Euribor, FEI): the only roots with eight quarterly contracts in
      one locked daily source (data entry "LSEG registered" item 2a: "the strips ED (1982-2012), FEI (1999-2012),
      daily"; item 3: all eight priced on 3,149 of 3,149 Euribor days 1999-2010). Spec s4: Euribor "enters when all
      eight have locked daily settlements"; short sterling and Euroswiss are not identified (data entry item 2d), Canada
      BA and Euroyen are out (spec s4). Contracts: catalog rows per D, status ok, duplicate_of empty, function DS, code
      "<" + root + H/M/U/Z + year digit + "^" + decade digit + ">" (decade digit >= 5 -> 19xx); serial months unused;
      settlement on a day = an observation dated that day (R1 a). Last trading day = lseg_rules.dates(root, y, m).
   b. Days: NYSE days (7.3 item 6; R1 c); decision day d of month t = its last NYSE day, d1 = the next NYSE day.
      Holding end h(d) = the first US business day of month t + 2 (R1 d). Strip at d = the first eight quarterly
      deliveries whose last trading day is after h(d) (spec s3 step 1; R1 e); it exists only if all eight have a
      settlement on d.
   c. r_k = (100 - settlement) x 100 bp; y_n = mean of r_1..r_n; S_n = y_n - y_(n-1) (n = 2..8, contracts 1..n); K_n =
      2 y_n - y_(n-1) - y_(n+1) (n = 2..7, contracts 1..n+1).
   d. Normal (spec s3 step 5; R1 g, for every measure of both versions): mean of the measure over earlier month-ends
      (from the currency's first month-end with a settlement) whose contract n expires in the same calendar month as
      contract n at d, using a month-end only where every contract the measure uses has a settlement on its last NYSE
      day; it exists once the measure's first month-end value is at least 60 calendar months before d and its group has
      an earlier value; per currency, never across currencies.
   e. Stale screen (spec s3 step 9; R1 h): a contract fails at d unless its settlement changed on at least 15 of the 20
      NYSE days before d; a measure with a non-zero weight on a failing contract gives no position at d.
   f. Gap G = measure at d minus its normal; cost gate (step 8): a measure gives a position only where |G| >= 2 x 0.5 x A
      (A = 2/n for S_n, (2n+4)/(n(n+1)) for K_n): the spec's "no position from a measure while |G| < 2 x c x A".
   g. Version position q (step 10): sum over the passing measures of sign(G) x w, w as spec step 7 (S_n: +1/n on
      contract n, -1/(n(n-1)) on contracts 1..n-1; K_n: -1/(n+1) on n+1, (n+2)/(n(n+1)) on n, -2/((n-1)n(n+1)) on
      1..n-1); q_j > 0 is long contract j (rates fall, the measure falls).
   h. Start per currency (spec s7): the first decision month at or after 1990-01 at which the strip exists and every
      measure of at least one version has its normal (R1 j); the dollar's start is the pod's start; nothing before a
      currency's start; after it, a month without a strip holds nothing in that currency. "Currencies with a strip" for
      the equal-risk division (spec s5 item 1) = the started currencies with a strip at d (a currency that cannot hold
      a position before its normals exist does not share the risk). Expected from metadata: USD 1990-01 (R1: first
      normal 1990-01), EUR about 2004 (Euribor month-ends from 1998-12 plus 60 months).
   i. Volatility (spec s3 step 12, "the engine's own estimator"): strip positions on NYSE day tau = the first eight
      quarterly contracts whose last trading day is on or after tau; slot j's daily return = 0.25 x (P(tau) - P(tau-))
      / 100 on the contract in slot j on day tau (both settlements needed); "complete days" = days on which all eight
      slots have a return (other days are missing for every slot); slot j's monthly return = the sum of its complete-day
      returns in the month (a month without a complete day is missing). sigma(q) = gm.vol.estimate's hybrid form with
      CANDIDATE's vol config (fast = daily EWMA, half-life 35 days, at least 40 days, else the monthly EWMA, half-life 6,
      at least 12 months; slow = 120 months, at least 36; 0.7 / 0.3 blend floored at 0.75 x slow; else the 36-month
      estimate) applied to the return series of today's q on those histories up to d; computed exactly as quadratic
      forms of EWMA and rolling covariance matrices of the slot returns (identical to gm.vol.estimate on the q series:
      smoke test; gm.vol's 0.25 outlier screen cannot bind at these magnitudes, also tested).
   j. Position x_(c,v) = 0.40 / sigma x q / n_c (n_c of item h); pod p = (x_A + x_B) / 2 at the unscaled stage (E7: a
      missing version adds 0).
   k. Returns: the notional of slot j decided at t is held from the settlement of d1 (first NYSE day of t + 1) to the
      settlement of the first NYSE day of t + 2, on the contract in slot j at d; return = 0.25 x (exit - entry) / 100 per
      unit notional (spec s3 step 11, gm/bloomberg.py short_rate_market convention); a contract without a settlement on
      either day earns nothing that month (counted on a DATA line).
   l. Book of the pod alone (spec s5; book.py run() conventions, as B1 4l): one block (all strip contracts of both
      currencies); block return r_b(t) = sum p(t-1) x return(t); block scaler 1 / (36-month std, at least 24, x sqrt 12),
      lagged, at most 50; book scaler 0.10 / (36-month std of the active raw book return, at least 24, x sqrt 12),
      lagged; leg cap (spec s5 item 5, E11): cap_j = 0.10 x 0.10 x 3 / vol_j, vol_j = gm.vol.estimate (CANDIDATE) on
      slot j's monthly and complete-day returns of item i, the currency's whole vector multiplied by min(1, min_j cap_j
      / |x_j|) (gm.book.cap_positions, one group per currency, cap_from None); 5x gross cap with gross weight 0.25 / 1.9
      per contract (E11).
   m. Costs (spec s9): one-way 0.125 bp of notional per unit traded (0.5 bp of rate per contract per side x 0.25),
      charged on every change of notional per identified contract (delivery), trade(t) = sum over contracts of |x_c(t)
      - x_c(t-1)| (a contract absent on one side counts 0 there), no separate roll charge; net(t) = gross(t) - c x
      cost(t-1), c = 1 (T1) or 2 (T2: "1 bp of rate per side; positions and the gate unchanged").
   n. Holding cut (7.3 item 5; spec s7): decisions to 2010-10 earn (last return month 2010-11); decisions 2010-11 and
      2010-12 are computed and earn nothing.
   o. Window (7.7): return months with a net test return (active block and book scaler) from the first one to
      2010-11; fewer than 120 = "insufficient data". Expected from metadata: positions from 1990-01, block scaler from
      about 1992, book scaler about 1994, so about 200 months; the job prints the exact WINDOW line before any
      statistic.
   p. Timing: native k = 1 (7.3 item 3). Reported: the decision-day-settlement form (falsifier 2, not tradeable) and the
      one-month delay (notionals per contract applied one month later; a contract that has expired by then earns
      nothing, as item k).
   q. Not computed in b2_batch 1.0.0 (reported lines only, no gate): the weekly-implementation check of spec s7 and 7.7
      (tranches 1-3 need their own holding-period accounting across month ends; to be added before the freeze review
      if wanted); the 4.3 correlation with T10 strip markets (none is admitted: A3 empty).
5. Card rule-layer engine, closed here (card specs s3, s5, s9; pre-B entry item 5 and addenda A3-A6, which define every
   rule state; nothing in a state is re-read):
   a. Inputs (as the pre-B job): the A1 panel R (e7f98d44...), free daily D, ^GSPC daily closes, NYSE days, card inputs
      LOCK_CARD_v1 (card_inputs-1.0.0), panel.fx_usd_value (card 1 R5), free TB3MS (card 3 R4), LSEG DS:@:USSP500|A12FE
      (card 3 R4), all cut at 2010-12-31 (gm.seal). Volatility = diag_preb.card_vol (engine hybrid, CANDIDATE).
   b. States and per-version legs = diag_preb 1.1.1's constructions (card1_rules, card1_r5, card2_rules, card3_rules,
      card3_r4, card4_days, card4_r5 and their helpers leg, tail, pair_vol, pair_rule, par_dur), per version; where
      diag_preb returns only the average, b2_batch rebuilds the versions with the same formulas, and item 9 proves it.
   c. Entry versions (card 1 s3 step 5): E1 = the base position. E3, per version and per leg (one market; for R5 each
      currency's legs): an episode = a maximal run of held decision months of that leg; at its first month the leg
      holds one third; from the first decision month s of the run at which the leg's cumulative panel excess return
      since the episode's first month-end, prod over months t0+1..s of (1 + R) - 1 (a missing R counts 0), times the
      leg's direction is above zero, it holds full size to the end of the run; a new run starts at one third again.
      Reason: "moved the trade's way is judged per leg, on its cumulative panel excess return" (spec); the panel return
      is known at the decision close.
   d. Fixed size (card 3 s5 item 3; card 4 s5 item 2 "Size is fixed while a rule is on", read the same way): card 3 R2,
      R4 and card 4 R5: per version, the notional (and, for the 2s10s pair, the hedge ratio h = D2 / D10) is fixed at
      the first decision month of an on-run (consecutive on-months with the same direction) at that month's volatility
      (card 3 sizing version: max(volatility, its expanding median)) and kept to the run's last month (diag_preb
      fixed_runs). Card 4 R1, R3: each window's notional = 0.40 / the eq_us_spx volatility at the last month-end before
      its first held day, fixed for the window (spec s5 item 1 names that volatility; item 2 fixes it while on).
      Cards 1 and 2: 0.40 / volatility of each decision month (their specs have no fixed-size rule).
   e. Averaging: rule position = mean over its B2 versions (an off version counts 0).
   f. Timing: monthly rules at k = 1 (7.3 items 1-2): gm.execution.k1_returns on R and D with the NYSE days (flagged
      market-months use the k = 0 return, reported); a position decided at month-end t earns month t + 1; decisions to
      2010-11 (2010-12 is never traded). Card 4 R1, R3 (7.3 item 3): held days entry < day <= exit, earning e(d) =
      gm.execution.spx_daily_excess (E14) on the A1 panel's eq_us_spx and ^GSPC; a window running into 2011 ends at the
      last NYSE day of 2010 (spec s7); the month's return = the sum over its days of position x e(d) (spec s3).
   g. Held size (7.7): test return = net position return x 0.10 / 0.40; no rescaling.
   h. Costs (specs s9; book.run conventions) on held-size positions per market: one-way gm.book.cost_bp x |change| at
      each decision, plus |position| x one-way x 2 x rolls / 12 per month held; net(t) = gross(t) - c x cost(t-1).
      Card 4 R1, R3: one-way at every entry and exit close (charged on that day), roll cost pro rata per held day
      (|position| x one-way x 2 x rolls / 12 / N(m), N(m) = NYSE days of the month: a full month pays book.run's monthly
      roll charge). c = 1 or 2.
   i. Window (7.7, specs s7): return months from the rule's first decision month + 1 to 2010-12, off months 0 (card 4
      R1, R3: the day window 1975-01-01..2010-12-31, so return months 1975-01..2010-12). First decision months: card 1
      R1, R5 and card 2 R1, R2: 1975-01; card 1 R2, card 3 R2, card 4 R5: the first month of GS2 (1976-06 in the locked
      file); card 3 R4: the first month of the LSEG forward EPS (1985-01, META_lseg_v5). A market without a k = 1 return
      in a held month contributes 0 (counted); a leg without volatility holds nothing (diag_preb leg).
6. Tests and verdicts (7.7; Core book v1 EMPTY):
   T1 = gm.stats.alpha_boot(net test return, zero book) on the window (alpha = mean; one-sided centred stationary
   bootstrap p, 10,000 resamples, mean block 6, seed 20261101); raw p printed, Holm count 0 (item 3). T2 = alpha at twice
   the costs, printed. T4: not applicable (the B1 / "Core book v1" item 4j reading: a zero book has no volatility target).
   T3 (1,000 placebos, seed 20261101; share of placebos with net Sharpe >= the item's on its window < 0.05):
   - Strip reversion: the per-measure score arrays (sign of G where the gate passes, 0 where it fails; both versions,
     both currencies) of the decision months whose holdings earn the window (the month before each window month) moved
     jointly in 12-month blocks aligned to the first of them (gm.stats.placebo_perms, move_rows), then masked by the
     destination month's data rules (strip exists at d, the measure's normal exists, none of its contracts stale: the
     CHECK_B1 M1 reading of "placebo positions obey the destination month's own data rules"), weighted, re-sized with
     the destination month's volatility, scalers, caps and costs.
   - Monthly state rules (every rule but card 4 R1, R3): each version's direction array per leg (before division by
     volatility; tails and gates inside it) of the decision months start..2010-11, all versions and markets of the rule
     moved jointly by the same date maps (T = window length, blocks from the first decision month); at the destination
     the legs are re-sized with that month's volatility (pairs: its hedge ratio), E3 and fixed-size runs are re-applied
     to the moved runs with the destination's returns and volatilities, a market without volatility there holds
     nothing (diag_preb leg), same costs. (B1 moved rows labelled by the window months; here the rows are labelled by
     decision month, so the moved rows are the decisions that earn the window: same block count.)
   - Card 4 R1, R3 (7.7 T3, gm.stats.move_windows): one random start per distinct window (same entry and exit days) of
     the rule, uniform among the NYSE days of the same calendar year as its entry, length in NYSE days kept, cut at the
     last NYSE day of 2010; every version holding that window re-reads its gate at the new dates (R1 forms B / C: the
     close before the new entry against the last close of the year before the original entry's year; R3: the close
     before the new entry against the last October close of the year before its window's year); notional at the
     month-end before the new first held day; numpy default_rng(20261101), draws in a fixed order (placebo, then
     windows in date order).
   F0 (7.7): recomputed on the B2 positions (diag_preb.f0 on the held decision months; card 4 R1, R3 on held months as
   pre-B item 5 F0 a); it must equal the pre-B outcome (item 9, else STOP).
   Verdicts: Strip reversion: window >= 120 and T1 alpha > 0 and T3 pass -> Incubator, else Shelved; under 120
   "insufficient data". Each rule on its own: F0 met and T1 alpha > 0 and T3 pass -> Incubator, else Shelved (F0 not
   met: not judgeable). A failed test is written "not shown" (7.6 step 10).
7. Reported, not decisive (7.7 list, those that apply; specs s5, s10, s12): eras 1975-89 and 1990-2010 (alpha = mean,
   one-sided 95% lower bound from the T1 draws, Sharpe; Strip: 1990-2010 only, 1975-89 has no data); POD line (Sharpe,
   mean, achieved volatility, max drawdown, skew, Lo-adjusted Sharpe); k = 0 and the one-month delay (monthly rules:
   panel k = 0 returns; delay = book.py delay_months 1 on the k = 0 returns; card 4 R1, R3: not applicable, the dates
   are the signal; Strip: item 4p); the share of held market-months flagged at k = 1; share of versions positive (each
   version alone as the whole rule); by class and market (gross contribution); fragility (largest change of the annual
   net mean without one calendar year, one market or one pair (rules with more than one); flag when one year gives more
   than 40% of the net profit); P4 with the S&P 500 alone (M1; a2_batch.p4) from 1978-01; T2 as cost sensitivity; Strip
   leg-cap binding share and achieved volatility; the mean |G| by months to expiry of contract n (spec s15); tuned knobs
   (7.8 items 3-4 and specs s12: the hybrid estimator in every item; card 1 R1, R2 the R4 gate chosen with post-2010
   sight; card 2 R1 the hedge gate seen in a related rule; card 3 R2 the 1.0 bar chosen with post-2010 sight; every
   rule hindsight-flagged); the "loss not seen" flag (specs s10: not flagged, each names window months; printed with
   whether the item held a position in them); the selection inflation of 7.8 item 2. Falsifier lines (specs s10, fixed
   now on the design window; returns k = 1 unless named; decisions to 2009-12 wherever a line looks 12 months ahead):
   - Strip (spec s10): 1 pod and each version's mean gross monthly return <= 0; 2 the same pod entered and exited at the
     decision-day settlements (d to next d) has gross mean > 0 while the traded pod's is <= 0; 3 correlation of the
     pod's gross return with the sum of |G| over the measures holding a position <= 0; 4 roll part (each held contract's
     price change set to minus the rate change that ageing by the holding period, in calendar days, implies on the
     decision-day strip by linear interpolation in days to expiry, below contract 1 extrapolated from contracts 1 and 2)
     >= the pod's gross mean; 5 / P3: positions held in 1998-08..1998-10, 2007-07..2007-08, 2008-09..2008-12.
   - Card 1 R1, R2: the averaged position's gross mean over held months <= 0; or in more than half of the episodes
     (condition months, any version, F0 c gap rule) whose last condition month is 2009-12 or earlier, GS2 12 months
     after the last condition month is higher than at it. Card 1 R5: the stock leg's gross mean over its held months <=
     0 (the Economic trend trade-theme part is not computed: no gate, needs that theme's positions).
   - Card 2 R1: bd_us_10y's mean return in the months after on-months (any kept version) >= in the months after off
     months. Card 2 R2: the S&P's compounded panel excess return over t+1..t+12 after on-months >= after other months
     (decisions to 2009-12); mechanism line: share of episodes in which GS10 rose a further 1.0 or more over the 12 months
     after the episode's last on-month (printed).
   - Card 3 R2: the pair's mean monthly return over on-months <= 0, or more than 80% of its net P&L in months after
     decisions with FEDFUNDS(t) < FEDFUNDS(t-6). Card 3 R4: the S&P's mean return after on-months >= after off-months.
     Card 3 (c), per rule: the rule's mean return in the worst tenth of eq_us_spx months of its window < 0.
   - Card 4 R1: in years with the S&P up 15% or more by the day before entry (close against the previous year's last
     close), the mean e(d) over form A's held days is no higher than in other years, per entry version. Card 4 R3: the
     mean e(d) over held days of gated windows >= 0. Card 4 R5: more than 80% of net P&L in months after decisions with
     FEDFUNDS(t) < FEDFUNDS(t-6); reported: share of months version 1 is on.
8. Netting report (7.6 step 9, register B19 / C7; reported): positions at held size (rule position x 0.25; card 4 R1,
   R3: the month's mean daily position), per market and decision month 1975-01..2010-11: (i) the shadow book = the sum
   over cards of their Incubator rules; (ii) for context, the sum of all ten judged rules. Per market: months with a
   non-zero net, their share of the 431 decision months, the share of those long, months in which two rules held it
   with opposite signs, and the ratio of mean |net| to mean sum of |rule positions|. Descriptive: no threshold, no flag.
9. Identity with the pre-B diagnostics (before any statistic; STOP on a difference): (a) Strip: from b2_batch's own
   strip, normals, stale screen and next-day gaps, R1's counts (eligible, qualifying, by n, left out by reason, window
   start and end, first normals) equal diag_preb.r1 on the same contracts and days; (b) each card rule: b2_batch's base
   layer (the versions without E3 and without fixed size; card 2's kept versions; card 3's sizing versions included,
   as diag_preb builds them) averaged equals the diag_preb 1.1.1 position on the same inputs (card1_rules, card1_r5,
   card2_rule with diag_preb.c2d2's keep, card3_rules R2, card3_r4, card4_days direction sums per day, card4_r5): max
   absolute difference <= 1e-12 x max(1, |x|); the full B2 positions (E3, fixed sizes) have the same signs and the same
   held months as that base layer; (c) diag_preb.c2d2 on the same inputs keeps exactly the versions of item 2b, and F0
   on the B2 positions gives the pre-B held months and episodes; (d) gm_diag_preb_v1.txt's PREB SUMMARY line carries
   the outcomes of item 2.
10. Seal and truncation: inputs cut at 2010-12-31 (gm.seal), outputs checked by gm.seal.check_output. Pod / rule
   truncation gate (7.4 gate for new paths, as B1 item 7): at the 8 cut dates of gm_engine.CUT_DATES every B2 path
   (Strip: strip table, normals, gaps, scores, q, volatilities, positions, scalers, legs, gross, net; each rule: states,
   version positions, rule position, gross, net) is rebuilt with every input dated after T removed (A1 panel, free daily,
   ^GSPC, card inputs by observation date, fx values, TB3MS, LSEG contracts and EPS) and compared with the full run
   for months <= T (returns that need the next month's first trading day, i.e. k = 1 returns, the Strip returns and
   card 4's exit costs, for months <= T - 1, as gm_engine's 'T-1' stages); 0 differing cells = PASS. A planted
   look-ahead (next month's volatility in one rule; a normal that includes the current month-end in Strip) must FAIL
   it (control). In the cloud on a mock store and synthetic panels; on the PC inside the job before any statistic
   (STOP on a FAIL; PASS / FAIL and counts only).
11. Printing (as B1 item 8): Sharpe ratios, means, alphas, p-values, shares and correlations only over at least 60
   months, else count and sign; worst-month levels not printed; ids, counts, PASS / FAIL; no LSEG or Bloomberg value.
12. Trial count (7.8 item 1): 13 gm/trials.csv rows written by the coordinator from the job's TRIAL ROW lines: 11 "pod"
   rows (Strip reversion; each of the ten rules; k = 1; sr_9010, t_9010, maxdd_9010 over 1990-2010 months, sr_7589 over
   1975-89 months, each left empty under 60 months; turnover) and 2 "diag" rows (Strip reversion's spec s10 falsifiers
   incl. the non-tradeable variant; the card falsifier lines and the netting report). Placebos, version-alone,
   fragility and delay runs are report lines of their trial.
13. Job (tools/bbgq/jobs/gm_b2_v1.py, the gm_b1_v1 pattern): STOP before any Bloomberg or LSEG value is read unless the
   gm .py files equal engine_ref.json's code block; sha256(lib\engine_ref.json) = cebd4932...c955e39; ENGINE_VERSION
   gm-2.2.1 and the config hashes BASE f1d682c384, CANDIDATE 438a092b53, A1_INCUMBENT 77374d7bef, A2_CHALLENGER
   1faa343535; lib b2_batch.py, diag_preb.py (1.1.1, 2e9cadd9...), card_inputs.py (4091f84b...), diag_a2.py, a2_batch.py,
   a1_panel.py, gm_engine.py, bbg_panel.py, bbgdata.py, lsegdata.py, lseg_rules.py and the five LSEG config lists = the
   sha256 in LIB_SHA (the lists also = the store manifest); work\free\gm_card_inputs.zip file by file = LOCK_CARD_v1
   (6c154f7d...); the book / pod rows of lib\gm\trials.csv have the digest
   4fd1775ecdbf4bf073d2cce984fb5b3fe07919d3659502fcb8f783a4b2a53a09, N = 42 (41 + the B1 pod row); results\gm_a2_v1.txt
   gives the A2 facts; gm_core_v1.txt "CORE V1 JOB DONE" and "CORE BOOK V1 EMPTY"; gm_diag_preb_v1.txt "PREB JOB DONE"
   and item 9d; gm_b1_v1.txt "B1 JOB DONE" and a B1 VERDICT line ending "SHELVED" (Curve carry not moved); Bloomberg
   LOCK_v2; LSEG LOCK_LSEG_v5 (manifest, read before any table); the free inputs match the reference. Then the A1 panel
   rebuilt, extension-only, id e7f98d44... (compared with the saved file when present), the A2-final book as run, the
   identity checks (item 9), the truncation gate (item 10), the WINDOW / DATA lines, the tests, verdicts, reported
   lines, the netting report and the TRIAL ROW lines. Nothing is written to lib\, the Bloomberg or LSEG stores or
   work\a1\ (gm_engine.ensure_free_inputs as in every job).
14. Cloud: no statistic of Strip reversion or of a card rule on LSEG, A1 or free data. Cloud work = the code, tests on
   synthetic panels and a mock LSEG store with invented settlements (tests/b2_batch_smoke.py in tests/run_tests.py:
   strip weights and level neutrality, the volatility identity with gm.vol.estimate, caps, contract costs, E3,
   fixed sizes, card 4 windows and costs, the placebo masks on a mock with coverage gaps (no moved position on an
   impossible market-month), the diag_preb identity, truncation with its failing control, printing, trial rows, job
   STOP paths), the engine gates (k = 0 reproduction 24 of 24, truncation 8 of 8: gm/ unchanged, so engine_ref.json is
   unchanged), build_engine and the build note docs/research/batches/B2_BUILD_2026-11-28.md (sha256 table and queue).
15. After the run (an "outcomes" paragraph under this entry): each item's verdict (Incubator, Shelved, not judgeable,
   insufficient data), window, T1-T3; the netting report's shadow book; then the batch review (7.6 step 10). Nothing in
   the specs, the register or 7.x changes from this run except those status words.
Correction found while writing the code (2026-11-28, BEFORE the code commit and any run; no data read; items above are
not rewritten): item 10's Strip control "a normal that includes the current month-end" is not a look-ahead in time
(the month-end value is known at d), so a truncation test cannot catch it. The Strip control is instead a normal that
includes the NEXT month-end's value of the measure (a value dated after d); the rule control stays next month's
volatility. Reason: the control must plant information dated after the cut.
Readings closed while writing the code (2026-11-28, registered BEFORE the code commit and any run, as CHECK_B1 C6
asks; no data read, none changes a rule): (1) Strip: a contract slot in which the pod holds no position is missing,
not 0, in the position frames (costs still count an absent contract as 0, item 4m); the version average is taken cell
by cell (E7, as B1 4k). (2) Strip, falsifier 2 and the delay line: the positions and both scalers are the traded pod's
(item 7: "the same pod"); only the earning returns change. (3) Card 4 T3: all windows of a rule are moved in one call
of gm.stats.move_windows in date order, which draws exactly as one call per window in that order. (4) P4 is computed on
one sorted month index (the union of the item's months and the S&P's), since a2_batch.p4 slices by label. (5) The job
reads an environment override B2_N_PLACEBO for tests only; it prints a NOTE when set; the registered run uses 1,000
(the queue says not to set it). (6) Test-only: tests/diag_preb_smoke.py and tests/b1_curve_smoke.py now copy the trial
log as shipped to their jobs (tests/data/trials_b1_shipped.csv = gm/trials.csv at a997f23), because the B1 rows
appended at 2d13f47 broke their 41-row pin (6 failures in run_tests before the fix; no job or lib changed).
Code and cloud gates (2026-11-28; entry c18eb0c and readings c7d9352 before the code 7ac8db9; NOT RUN; no B2 statistic computed in
the cloud): tools/bbgq/lib/b2_batch.py 1.0.0 (sha256 48b308d7f45f44edc36ddb2f8050656e65e5c625dadb8e139b2a83926e0130ae),
PC job tools/bbgq/jobs/gm_b2_v1.py (sha256 ec97551c940130408ffab435ec0310f1c413d94f538b87812d3d0e3d6ce31c3c),
tests/b2_mocks.py, tests/b2_batch_smoke.py (48 checks, in tests/run_tests.py), tools/bbgq/b2_trunc_mock.py; build_engine
ships the lib and the job. gm/ unchanged, so engine_ref.json is unchanged. Gates: k = 0 reproduction 24 of 24,
difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-28d_gm-2.2.1.txt); engine truncation 8 of 8, 21 + 37 stages
(results/engine_trunc_cloud_2026-11-28d_gm-2.2.1.txt); B2 truncation 8 of 8, 258 stages, mock inputs, both controls FAIL
(results/b2_trunc_mock_2026-11-28.txt); run_tests ALL TESTS PASSED (results/run_tests_gm_2026-11-28d_gm-2.2.1.txt). NOT
RUN: queue in docs/research/batches/B2_BUILD_2026-11-28.md.
Corrections after the independent check (CHECK_B2, APPROVED WITH CORRECTIONS, 2026-11-28; registered BEFORE the
b2_batch-1.0.1 code and BEFORE any run; items above are not rewritten; no result was read for any of them; the
checker's probes ran on mocks only):
- M1 (refines reading (1) of c7d9352; entry items 4h, 4o, 6 T3): a month at or after a currency's start in which that
  currency holds no contract (no strip at d, no measure passing the screens, or no volatility) holds 0 in its eight
  slots, not missing. A slot holding 0 contributes 0 to the block return and the gross return whatever its return
  (also where the contract has no settlement). The block return, both scalers, the window and the costs count such a
  month (gross 0; the cost of going flat is charged). Slots before a currency's start stay missing. T3 moves every
  decision month from the window's first month - 1 to 2010-10 (T = the window's span in months). The report prints a
  DATA line with the window's flat months (gross 0) and its interior gaps; the job STOPs if the window has an interior
  gap. Reason: 4h "holds nothing" and 7.7's window ("off months entering with return 0") and T3 alignment ("the
  decision months whose holdings earn the window"); a missing month would drop out of the scalers and the window and
  leave later decisions unmoved in every placebo.
- M2 (item 11): in the card 4 R1 and R3 falsifier lines (means of e(d) over held days), n of the printing rule = the
  calendar months that the held days span; the day count is printed beside as a count.
- C1 (tests only): tests/b2_batch_smoke.py copies tests/data/trials_b2_shipped.csv (= gm/trials.csv at 943b1fb, 42
  book / pod rows) into the job layout, so appending the B2 rows later does not break its pin.
- C3 (item 9c, job): the F0 STOP also compares each rule's held months and episodes with the pre-B report's "F0 |
  <rule> | held months N | episodes E" lines; any difference STOPs.
- C4 (item 4a, job): STOP unless at least one Eurodollar and one Euribor contract parse, and the parsed Euribor count
  equals the number of catalog rows (daily, ok, primary, Datastream) whose code starts with FEI.
- C7 (job): with the test override B2_N_PLACEBO set, the trial rows print as "TEST TRIAL ROW" (never appended).
- Noted for the batch review, no code change (C2): the volatility history's slot j (j-th contract with last trading
  day on or after the day, entry 4i) is the position strip's slot j - 1 in the months whose strip skips a contract
  expiring in month t + 1 (Feb, May, Aug, Nov decisions): sigma(q) and the leg cap then read the neighbouring
  contract's history. It follows 4i as written; not a look-ahead; a later version could map by contract. C5, C6, C8-C10
  noted, not done.
Code 1.0.1 and cloud gates (2026-11-28; corrections 5bf2fb5 before the code; NOT RUN): tools/bbgq/lib/b2_batch.py 1.0.1
(sha256 b16b68a44295b59a483e6cc323fa2e2cebfdd3f8f07c363df2d36c8bb211d0d9; replaces 1.0.0 48b308d7...), job gm_b2_v1.py
(sha256 2605c29133e570e009fb419b22ac25218382a5faaf265295662f45dbaedad549), tests/b2_batch_smoke.py 55 checks,
tests/data/trials_b2_shipped.csv. Gates: B2 truncation 8 of 8, controls FAIL (tools/bbgq/results/b2_trunc_mock_2026-11-28b.txt);
run_tests ALL TESTS PASSED (results/run_tests_gm_2026-11-28e_gm-2.2.1.txt); gm/ and engine_ref.json unchanged (k = 0
reproduction and engine truncation of 2026-11-28d stand). NOT RUN: queue in B2_BUILD_2026-11-28.md.
B2 RUN (2026-11-28, PC job gm_b2_v1, b2_batch-1.0.1, report 155 s, job about 4 min; report tools/bbgq/results/gm_b2_v1.txt;
lib files read back from the PC and matched the build-note sha256 before queuing; every pin, lock, A1 panel id, as-run
check, the eleven diag_preb identities, F0 against pre-B and the 8-date B2 truncation PASS; strip contracts parsed ED
124 of 125, FEI 56 of 56; check CHECK_B2 APPROVED WITH CORRECTIONS, M1-M2 + C1, C3, C4, C7 applied before the run).
Outcomes (k = 1 or card 4 daily windows, net, alpha against the EMPTY Core book = mean, raw bootstrap p, Holm count 0):
- Strip reversion: SHELVED. Window 1994-03..2010-11 (201 months, contiguous, 29 flat months). T1 -0.32 %/yr, p 0.921;
  T2 -0.76; T3 share 0.138 -> FAIL. Sharpe -0.29 (A spread 0.28, B curvature -0.70); max drawdown -6.0%; leg cap binds
  in every held contract-month; falsifier 1 holds (gross mean 0.12 %/yr, B <= 0) and falsifier 4 holds (the roll part,
  0.33 %/yr, exceeds the gross: the profit that exists is Carry); falsifiers 2-3 do not hold; funding-stress months held.
- card 1 R1 Squeeze: SHELVED (F0 met, 257 held months, 6 episodes; T1 1.24 %/yr p 0.118; T3 share 0.656 FAIL).
- card 1 R2 Tightening into warnings: SHELVED (T1 > 0, p not decisive; T3 share 0.618 FAIL).
- card 1 R5 After the fall: SHELVED (T1 1.81 %/yr; T3 share 0.305 FAIL; 1975-89 Sharpe 0.61, 1990-2010 0.18).
- card 2 R1 Not paid to hold: INCUBATOR (127 held months, 3 episodes; T1 1.28 %/yr p 0.096; T2 1.24; T3 share 0.002
  PASS; Sharpe 0.24, max drawdown -17.4%, skew 2.42; 1975-89 Sharpe 0.38, 1990-2010 0.05: almost all from the early era).
- card 2 R2 Rates-only repricing: SHELVED (T1 -1.33 %/yr; T3 share 0.261 FAIL; max drawdown -43.8%).
- card 3 R2 Steepener: INCUBATOR (241 held months, 5 episodes; T1 1.99 %/yr p 0.032; T2 1.60; T3 share 0.029 PASS;
  Sharpe 0.33; both eras positive, 1990-2010 0.44; falsifier holds: 0.81 of net P&L after Fed funds fell over 6 months).
- card 3 R4 No alternative: SHELVED (T1 0.18 %/yr; T3 share 0.083 FAIL; fragility FLAG, 2000 gives 2.05 of the net).
- card 4 R1 Year-end window: INCUBATOR (84 held months, 6 episodes; T1 1.66 %/yr p 0.0002; T2 1.64; T3 share 0.011
  PASS; Sharpe 0.59, max drawdown -5.5%; both eras positive, 1990-2010 0.47; 6 of 6 versions positive).
- card 4 R3 After the ramp: SHELVED (T1 -0.23 %/yr; T3 share 0.366 FAIL; falsifier holds).
- card 4 R5 Disinflation steepener: INCUBATOR (231 held months, 7 episodes; T1 1.43 %/yr p 0.043; T2 0.95; T3 share
  0.040 PASS; Sharpe 0.29; 1990-2010 0.35; falsifier holds: 1.30 of net P&L after Fed funds fell over 6 months).
Netting (shadow book of the four Incubator rules): standing positions only in bd_us_10y (short, 92% of months),
bd_us_2y (long, 82%) and eq_us_spx (long, 19%); no month with opposite rules. card 3 R2 and card 4 R5 hold the same
US 2y-long / 10y-short pair (the overlap the register named): in the shadow book they are one curve position, not two.
Selection inflation (7.8 item 2, printed beside): expected best Sharpe from luck alone about +0.54 over 41 logged rows.
BATCH REVIEW (7.6 step 10): Strip reversion's premium is NOT SHOWN on 1994-2010 (not refuted): the local-bend signal
does not beat random timing after costs, and what little gross return exists is the roll (Carry). Shelved; it may only
return through a new registration. Four card rule layers reach INCUBATOR (shadow, never Core; hindsight-flagged under
rule 5): card 2 R1, card 3 R2, card 4 R1, card 4 R5. Six are SHELVED (not shown): card 1 R1, R2, R5, card 2 R2, card 3
R4, card 4 R3. Read with care: card 2 R1 earns almost only before 1990; card 3 R2 and card 4 R5 are one shared curve
bet driven by Fed easing; card 4 R1 is the strongest (both eras, small falls) but its net Sharpe 0.59 is near the
selection-inflation figure. C2 (CHECK_B2; volatility slot of the neighbouring contract in Feb/May/Aug/Nov decisions)
did not matter for the verdict: it changes sizing, not signs, and the Strip pod fails T1 and T3 by a wide margin. B2 trial rows (13) appended.

## Batch B1: Curve carry (registered 2026-11-28, BEFORE the B1 code and run): TESTING_PROTOCOL 7.6 step 8, 7.7, 7.8, register T08
Registered run entry (no rule, weight, threshold, gate, cost or market change; no gm/ code change, so no feature version:
the pod is new code under its spec in tools/bbgq/lib, and BASE / CANDIDATE at k = 0 are untouched; no statistic of
Curve carry has been computed on any data, cloud or PC). The LSEG store (and the A1 panel the reported lines read) exist
only on the PC, so every statistic is computed by one PC job (tools/bbgq/jobs/gm_b1_v1.py, library
tools/bbgq/lib/b1_curve.py). Every choice below is closed from the registered text (spec, 7.x, the LSEG data entry, the
Core book v1 entry), with the reason; none reads a result. The builder read the coverage counts of lseg_contract_v3
(metadata: months with both legs priced) and no value.
1. The registered text. 7.6 step 8: "Batch B1 = Curve carry (2 versions, register T08). It runs only once the LSEG
   contract history (with delivery month per observation, last trading and first notice days) is locked with the 2011+
   seal. If that lock does not exist when step 7 ends, Curve carry moves to B2 (charter s3) and B1 is empty ... a market
   holds nothing in a month in which the last trading day or first notice day of either leg, as the LSEG reader reports
   it, falls inside the holding month; Brent's far leg is the same rule." 7.3 item 3: "Curve carry trades at the
   decision-day settlement (k = 0) because no daily far-contract settlements exist; this departure is accepted and
   reported ...; its test 1 uses the Core book's k = 0 returns". 7.6 step 6 / CORE BOOK V1 RUN: Core book v1 is EMPTY,
   so "B tests read alpha against a zero book (the pod's own mean)". 7.2 item 3: Curve carry "not qualified"; 7.2 item
   5: "No B1 or B2 pod can be Core under today's data: Curve carry is not qualified". 7.7 T1-T4, Window, Held size,
   Verdicts, reported list, P3, P4; 7.8 items 1-4 (Curve carry 1 tuned knob, the hybrid estimator).
2. Precondition (7.6 step 8): MET by LOCK_LSEG_v5 (90322681b9f989cc24393ae7de4fe24bf5af2f32074ffa6400b1cbed09c4074c,
   data entry "LSEG registered as a source for history", 2026-11-27), so B1 runs and Curve carry does not move to B2:
   a. delivery month per observation: contract-level series carry it in their code (data entry item 2a: CL, LCO, RB,
      SI, HG, PL, C, W, S, SB, CT, LC; L14a-l Datastream, L16a-e Brent HistoricalPricing); NG, HO, GC, KC by the
      registered listing models of lseg_rules-1.1.0 (item 2c) on their continuous positions;
   b. last trading day: the observed TR.ExpiryDate of the contract where LSEG shows one (c1 / c2 series, item 2b-c),
      else lseg_rules.dates() (the exchange rule); first notice day: lseg_rules.dates() (None where no notice precedes
      the last trading day: CL, LCO, NG, HO, RB, SB). These are "the LSEG reader" of the data entry (lsegdata-1.0.0 +
      lseg_rules-1.1.0, both hashed in it); LSEG itself returns no contract dates on this licence (L11);
   c. sealed: the job reads the design part only (observations dated <= 2010-12-31; item 7).
   Not identified (item 2d), so those market-months hold nothing: gasoline before RB (HU, deliveries before 2006),
   copper before 1988, cotton and cattle contracts of the 1970s.
3. Markets and instruments (spec s4): the 16 panel commodities, root -> engine id as tools/lseg/lseg_roots.csv (CL
   cm_wti, LCO cm_brent, NG cm_natgas, HO cm_heatoil, RB cm_gasoline, GC cm_gold, SI cm_silver, HG cm_copper, PL
   cm_platinum, C cm_corn, W cm_wheat, S cm_soybeans, SB cm_sugar, KC cm_coffee, CT cm_cotton, LC cm_cattle). Two leg
   instruments per market, far (D) and front (F); the spread id is cc_ plus the market name (cc_wti, ...). Recorded (CHECK_3.2_B s4): the 16
   panel commodities are the panel's hand-picked surviving universe (gm-1.2.0 "Known and documented").
4. Closed here (simplest reading of the registered text; none from results):
   a. Contract series: catalog rows of the files L14* and L16* (the contract-level pulls of data entry item 2a), per M,
      status ok, primary (duplicate_of empty), price fields (no TR. date field), code = lsegdata RIC_RE with the decade
      digit ("^d"; decade digit >= 5 -> 19xx, as lseg_contract_v3), root by its ric_root (HU, the alternative root, is
      not pulled). One series per (root, delivery): Brent the HistoricalPricing form first, every other root the
      Datastream form first (data entry item 2a names those forms), the other form only where the first is missing.
      Listing roots (NG, HO, GC, KC): the monthly continuous positions of lseg_roots.csv (depth_m and depth_m_l11); at
      each month-end the identity day = lsegdata.trading_day(observation date, market) and the delivery of position n =
      lseg_rules.held_contract(root, n, day, observed expiries); the contract's settlement that month = that position's
      value; two positions naming one contract in a month -> no settlement for it that month (counted).
   b. Observed expiries (item 2b-c): the TR.ExpiryDate monthly series of c1 and c2 of each root (primary), each date
      mapped to the delivery whose rule last trading day lies within 10 days of it (the nearest; lseg_ident_v4's
      method); identity facts, not returns.
   c. Settlement at month-end t = the monthly value labelled t (Datastream: the last weekday; HistoricalPricing: the
      calendar month-end label, which carries the last trading day's close).
   d. As-of: lsegdata.load_design (lock verified, held-back instruments hidden, design part only) with the delay of spec
      s3 step 10 and data entry item 1 for settlements: 0 days ("settlements are public the same day; no publication
      lag"). Reason: the sheets of L12, L14 and L16 are not listed in lseg_live_sources.csv, so the reader's default (1
      day, a build warning, not a registered delay) would hide the 2010-12-31 settlements at the as-of seal date and drop
      the registered last return month 2010-12 of the contract-level roots.
   e. Front leg (spec s3 step 2) F(t) = the nearest delivery at least three calendar months after month t with a
      settlement at t ("listed" = priced at t, the reading of lseg_contract_v3 whose counts data entry item 3 records).
      Far leg (step 3) D(t) = F's delivery month one year later; no settlement of D at t -> no position (no substitute).
   f. Stale screen (step 4): the monthly form for every leg, because no Curve carry leg has daily settlements of an
      identified contract in LOCK_LSEG_v5 (the daily L9a c1 / c2 series are continuous across rolls, which step 1 forbids
      as a contract's series): a leg is stale at t when its settlement at t equals its settlement at t-1 exactly; a
      contract without a settlement at t-1 is not stale.
   g. Calendar exclusion (7.6 step 8): market m holds nothing at decision t when the last trading day or the first
      notice day of F(t) or D(t) (item 2b) falls in calendar month t+1 (the holding month). Counted and printed.
   h. Returns: leg return r_X(t) = P_X(t) / P_X(t-1) - 1 of the contract chosen at t-1; spread return r_s(t) = r_D(t) -
      r_F(t) only where both legs have settlements at t-1 and t; otherwise neither leg earns (counted). Front-leg
      return r_F(t) where F(t-1) has settlements at t-1 and t.
   i. Volatility (step 8): gm.vol.estimate on the monthly r_s frame with CANDIDATE's vol parameters (model hybrid,
      hl_months 6, fast_w 0.7, floor 0.75), no daily input; the spread history is every month with an r_s (the screens
      remove positions, not data). Eligible(m, t) = gm.vol.slow(r_s) exists at t (at least 36 spread returns in the 120
      months to t: "after 36 monthly spread returns, so the slow part and the floor exist"). Leg-cap volatility (spec s5
      item 5) = the same estimate on r_F; no cap volatility -> no position.
   j. Start (spec s7): t0 = the first decision month with at least 8 of the 16 markets eligible (availability counts
      only); no position before t0; markets enter as they become eligible after it.
   k. Scores (step 6): V1 s = +1, V2 s = +1 if B(t) = 0 else 0 (B(t) = 1 if F's settlement > D's at t), defined where t
      >= t0, the pair exists at t, neither leg is stale and the calendar exclusion does not bite; elsewhere missing.
      Version position p_v = s_v x 0.40 / v / n_v, n_v = markets with a non-missing p_v that month (V2's zeros count,
      spec s5 item 1). Pod position p = (p_1 + p_2) / 2 at the unscaled stage (E7: a missing version adds 0, no position
      where neither has one).
   l. Book of the pod alone (spec s5 items 3-5, book.py run() conventions): one block (all 16 are commodities); block
      return r_b(t) = sum_m p(m, t-1) r_s(m, t); block scaler k = 1 / (36-month std, at least 24, x sqrt 12), lagged one
      month, at most 50; unscaled book = p x k (0 where missing); active months = months with r_b x k; book scaler
      0.10 / (36-month std of the active raw book return, at least 24, x sqrt 12), lagged; legs far = +pos, front = -pos;
      E11 joint cap (gm.book.cap_positions, group {far, front}, cap_from front, cap = 0.10 x 0.10 x 3 / front-leg
      volatility); 5x gross cap with gross weight 1 per leg; gross return = sum of leg positions at t-1 x leg returns at
      t, where active and the book scaler exist.
   m. Costs (spec s9): one-way cost per leg = gm.book.cost_bp(engine id)[0] bp (4 bp; natural gas 6 bp); a leg's trade
      at t = |L(t) - L(t-1)| when it holds the same contract at t and t-1, else |L(t)| + |L(t-1)| (close one contract,
      open the next: "rolls are charged as the trades they are"); no rolls-per-year term; net(t) = gross(t) - c x
      cost(t-1), c = 1 or 2 (book.py timing; missing positions as book.py: a trade from a missing position is not
      charged).
   n. Holding cut (7.3 item 5): decisions are computed to month-end 2010-12, which earns nothing; the last return month
      is 2010-12 (decision 2010-11).
   o. Window (7.7): return months 1975-01..2010-12 with a net test return; fewer than 120 = "insufficient data". The
      expected length, recorded now from lock metadata (lseg_contract_v3 LEGS and the continuous-series first dates of
      docs/research/batches/META_lseg_v5_2026-11-27.csv): eight markets eligible about 1983 (corn, sugar, silver,
      cotton, soybeans, wheat, gold, coffee), first scaled test month about 1987, so about 280-290 months; the job
      computes the exact window from availability alone and prints it (WINDOW line) before any statistic.
   p. Timing: k = 0 decisive (7.3 item 3); reported: the one-month delay (positions applied one month late on the leg
      columns, book.py delay_months 1); no k = 1 form; no weekly check (spec s7: no daily far-contract settlements).
5. Tests and verdict (7.7), Core book v1 EMPTY:
   T1 = gm.stats.alpha_boot(pod net, zero book) on the window (beta 0, alpha = mean; one-sided centred stationary
   bootstrap p, 10,000 resamples, mean block 6, seed 20261101). B1's Core-eligible pods: none (Curve carry is not 7.2
   qualified and has no registered live source: lsegdata LIVE_START is not set), so the Holm count is 0 and the raw p is
   reported outside it. T2 = alpha at twice the costs (printed; decisive only for Core). T3 = 1,000 placebos (gm.stats
   placebo_perms, 12-month blocks from the window's first month, seed 20261101): both versions' score arrays (step 6,
   missing values included, as gm.book._perm_rows moves w) moved jointly for all markets, then re-sized with each
   month's own volatility, scalers, caps and costs; share with net Sharpe >= the pod's on the window < 0.05. T4: not
   applicable (empty Core book; the reading of "Core book v1" item 4j: test 5 compares two books at the same volatility
   target and a zero book has none; the registered text adapts only the alpha). Verdict: Core impossible (not
   Core-eligible; no rebuild is run); Incubator = window >= 120, T1 alpha > 0 (point estimate) and T3 pass; else
   Shelved; under 120 months "insufficient data". 7.6 step 10: a failed test is written "not shown".
6. Reported, not decisive (7.7 list, those that apply; spec s5, s10, s14): the eras 1975-89 and 1990-2010 (alpha =
   mean with a one-sided 95% lower bound from the T1 bootstrap draws, Sharpe); by class (one class, commodities) and by
   market (gross contribution); share of versions positive (V1 alone, V2 alone, each as the whole pod through item 4l-m);
   the one-month delay; cost sensitivity (T2); tuned knobs 1 (the hybrid estimator, 7.8 items 3-4); fragility (largest
   loss of the annualised net mean when one calendar year or one market is removed; flag when one year gives more than
   40% of the net profit); P4 with the S&P 500 alone (M1 outcome; A1 panel eq_us_spx, a2_batch.p4) from 1978-01; skew,
   Lo-adjusted Sharpe, achieved volatility; share of held market-months with a binding leg cap; correlation of the pod's
   monthly net return with Carry's and Trend's commodity blocks of the A2-final book at k = 0 (book.run blocks) by era;
   the falsifier lines of spec s10 (items 1-3 on V1's equal-risk positions before scaling, gross; item 2 split by each
   market's own state at the decision; item 3 = ten worst V1 months vs months with a held front moving from at or below
   to above its far contract, against that share over all window months; item 4 NOT computed: USREC is in no registered
   source; item 5 and the P3 flag: "loss not seen" unless a crude or oil-product spread (WTI, Brent, heating oil,
   gasoline) is held in 1990-08..1990-10 or an item-3 month is in the window); the selection inflation of 7.8 item 2
   (printed beside). Not applicable: Sharpe difference of the Core book with the pod (empty book), k = 1 flagged share,
   weekly check, untouched markets (none of the pod's markets is held back).
7. Seal and truncation: the job reads only the design part (load_design) and checks every output with gm.seal
   check_output. Pod truncation (the registered gate for new paths, 7.4): at the 8 cut dates of gm_engine.CUT_DATES the
   pod is rebuilt with every LSEG observation dated after T removed (contract prices, continuous positions, expiry series)
   and compared with the full run for months <= T: contract table, legs, states, eligibility, scores, volatilities,
   version and pod positions, final leg positions, gross and net returns (0 differing cells = PASS). In the cloud on a
   mock store; on the PC inside the job before any statistic (STOP on a FAIL; PASS / FAIL and counts only).
8. Printing: Sharpe ratios, means, alphas, p-values, shares and correlations only over at least 60 months, else count
   and sign; worst-month levels not printed; ids, counts, PASS / FAIL; no LSEG or Bloomberg value.
9. Trial count (7.8 item 1): two gm/trials.csv rows written by the coordinator from the job's TRIAL ROW lines: one
   "pod" row (Curve carry, k = 0, LOCK_LSEG_v5; sr_9010, t_9010, maxdd_9010, sr_7589, turnover of the pod's net return)
   and one "diag" row (the spec s10 falsifier computations, no Sharpe columns). The placebos, version-alone runs and
   fragility runs are report lines of the pod trial.
10. Job (tools/bbgq/jobs/gm_b1_v1.py, the gm_diag_preb_v1 pattern): STOP before any Bloomberg or LSEG value is read
   unless the gm .py files equal engine_ref.json's code block; sha256(lib\engine_ref.json) = cebd4932...c955e39;
   config.ENGINE_VERSION gm-2.2.1 and the config hashes BASE f1d682c384, CANDIDATE 438a092b53, A1_INCUMBENT 77374d7bef,
   A2_CHALLENGER 1faa343535; lib b1_curve.py, diag_a2.py, a2_batch.py, a1_panel.py, gm_engine.py, bbg_panel.py,
   bbgdata.py, lsegdata.py, lseg_rules.py = the sha256 registered in the job (LIB_SHA); the book / pod rows of
   lib\gm\trials.csv have the digest f200d02ce574f002753c0d9ad54ae7a082c8e7f3d2ad120a14905fcf498e268a, N = 41;
   results\gm_a2_v1.txt gives the A2 facts; results\gm_core_v1.txt has "CORE V1 JOB DONE" and "CORE BOOK V1 EMPTY";
   results\gm_diag_preb_v1.txt has "PREB JOB DONE" (step 7 ended); the Bloomberg store is LOCK_v2; the LSEG store's lock
   id (manifest and LOCK, read before any table) is LOCK_LSEG_v5; the free inputs match the reference. Then: the A1
   panel rebuilt, extension-only, id e7f98d44... (compared with the saved file when present), the A2-final book as run
   (diag_a2.as_run); the pod truncation gate (item 7); the WINDOW and data lines (counts only); the tests, verdict and
   reported lines; the TRIAL ROW lines. Nothing is written to work\ or lib\.
11. Cloud: no statistic of Curve carry on LSEG or A1 data. Cloud work = the code, tests on a mock LSEG store with
   invented contract prices (tests/b1_curve_smoke.py in tests/run_tests.py: leg rules, identity, screens, sizing, caps,
   contract-space costs, placebo identity, truncation, printing, job stops), the engine gates (k = 0 reproduction 24 of
   24, truncation 8 of 8: gm/ is unchanged, so engine_ref.json is unchanged), build_engine, and the build note
   docs/research/batches/B1_BUILD_2026-11-28.md (sha256 table and queue).
12. After the run (an "outcomes" paragraph under this entry): the verdict (Incubator, Shelved or insufficient data), the
   window, T1-T3 values; then the batch review (7.6 step 10). Nothing in the specs, the register or 7.x changes from this
   run except that status word.

Code and cloud gates (2026-11-28; entry fd13ffb before the code 32a15be; NOT RUN; no Curve carry statistic computed
in the cloud): tools/bbgq/lib/b1_curve.py 1.0.0 (sha256 e8e8844f3b4f974bc8a0baa9ae644884cb89da32ae08b651273b28dc306eb4f5),
PC job tools/bbgq/jobs/gm_b1_v1.py (sha256 8f2076604ace0096a889c44f8d22a44fd1b7d1d6b26910254f7b6ec8a86492c7),
tests/b1_curve_smoke.py (39 checks, in tests/run_tests.py), tools/bbgq/b1_trunc_mock.py; build_engine ships the lib
and the job. gm/ unchanged, so engine_ref.json is unchanged. Gates: k = 0 reproduction 24 of 24, difference 0
(tools/bbgq/results/engine_repro_cloud_2026-11-28b_gm-2.2.1.txt); engine truncation PASS at all 8 cut dates, 21 k = 0
and 37 feature stages (results/engine_trunc_cloud_2026-11-28b_gm-2.2.1.txt); pod truncation PASS at all 8 cut dates,
39 stages, mock store (results/b1_trunc_mock_2026-11-28.txt), a planted look-ahead fails it; run_tests ALL TESTS PASSED
(results/run_tests_gm_2026-11-28b_gm-2.2.1.txt). Closed while coding (no rule change): the score of month-end 2010-12
is computed (it earns nothing; the placebo window's last block holds it, as gm.book's placebo); a spread whose leg lacks
a settlement at t earns nothing in either leg that month (counted on the DATA lines); fragility's market removal keeps
t0 and reads the pod's window months. NOT RUN: queue in docs/research/batches/B1_BUILD_2026-11-28.md.

Corrections after the independent check (CHECK_B1, APPROVED WITH CORRECTIONS, 2026-11-28; registered BEFORE the
b1_curve-1.0.1 code and BEFORE any run; items above are not rewritten; no result was read for any of them; the
checker's mock-store probe is evidence about the code path, not a B1 statistic):
- M1 (T3, item 5): a placebo position obeys the destination month's own data rules. Reading of spec s3 step 3 ("If D
  has no settlement at t, market m holds nothing that month"), step 4 (a stale leg sets market m to no position) and
  7.6 step 8 (the calendar exclusion), which bind every position the pod holds, placebo positions included. After the
  score arrays are moved, they are masked with the destination month's validity (item 4k: pair priced, no stale leg,
  no calendar exclusion, t >= t0). Reason: gm.book's placebo gets this mask automatically, because a market without
  data has no volatility there; Curve carry's volatility exists in months without a priced pair, so the mask must be
  explicit. Without it, moved scores land on impossible market-months, take a share of 1/n, earn nothing and pay a
  roll every month. The identity map still reproduces the pod exactly (its scores are already masked).
- M2 (item 8, printing): a trial-row column that covers fewer than 60 months is left empty (None): sr_9010, t_9010,
  maxdd_9010 on 1990-2010 months, sr_7589 on 1975-89 months (the expected window starts about 1987).
- C2 (item 10): the job also pins the five LSEG config lists in lib (lseg_engine_map, lseg_exclusions,
  lseg_live_sources, lseg_roots, lseg_untouched) to the LOCK_LSEG_v5 config hashes, in LIB_SHA and against the store's
  manifest (STOP on a difference); lseg_roots.csv sets ric_root and depth, so identity.
- C3 (item 10, wording): "Nothing is written to work\ or lib\" reads: nothing is written to lib\, to the Bloomberg or
  LSEG stores or to work\a1\; gm_engine.ensure_free_inputs (shared by every earlier job) rewrites
  work\free\inputs_manifest.json and unpacks missing free input files, as before.
- C4 (item 6, DELAY line): the one-month delay applies the face values decided at t-2 to the returns of the pair
  chosen at t-1 (registered "on the leg columns"); the report line and the batch review say so.
- C6 (process): the three "Closed while coding" readings of the paragraph above were written after the code commit
  32a15be; they are readings already implied by items 4h, 4n and 6, not rule changes. Such readings go into the entry
  before the code from now on.
- Noted, not done (can wait): C1 (list L12, L14*, L16* in lseg_live_sources.csv at the next LSEG lock, delay 0), C5
  (P4's first beta from 1975-01 uses few pod months; reported only), C7 (record the empty-book readings T4 n/a and
  alpha = mean as a 7.12 sub-section), C8 (a second truncation control on the leg choice).

Code 1.0.1 and cloud gates (2026-11-28; corrections f236677 before the code ce45981; NOT RUN): tools/bbgq/lib/b1_curve.py
1.0.1 (sha256 2f5b859c359c9caad2a74356463d40c869050a5a0a1fe52a9a5414c4750ff526; replaces 1.0.0 e8e8844f...), job
gm_b1_v1.py (sha256 0db1fee3bd945522ff28c64d8fc5eccebdd0a5d05158c9dc6f4329ebaf6bc7f8), tests/b1_curve_smoke.py 41
checks. Gates: k = 0 reproduction 24 of 24, difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-28c_gm-2.2.1.txt);
engine truncation 8 of 8, 21 + 37 stages (results/engine_trunc_cloud_2026-11-28c_gm-2.2.1.txt); pod truncation 8 of 8,
39 stages, mock store (results/b1_trunc_mock_2026-11-28b.txt); run_tests ALL TESTS PASSED
(results/run_tests_gm_2026-11-28c_gm-2.2.1.txt). gm/ and engine_ref.json unchanged. NOT RUN: queue in B1_BUILD_2026-11-28.md.

B1 RUN (2026-11-28, PC job gm_b1_v1, b1_curve-1.0.1, 568 s; report tools/bbgq/results/gm_b1_v1.txt; every pin, lock,
A1 panel id, as-run check and the 8-date pod truncation PASS; check CHECK_B1 APPROVED WITH CORRECTIONS, M1-M2 applied
before the run): B1 VERDICT SHELVED. Window 1990-02..2010-12 (251 months; 16 markets, t0 1985-12). T1 alpha vs the empty
Core book 0.54 %/yr, raw bootstrap p 0.385 (alpha > 0); T2 at 2x costs -0.93 %/yr; T3 placebo share 0.149 >= the pod's
Sharpe 0.10 -> FAIL; T4 n/a. Reported: max drawdown -38.7%, Sharpe 0.10 (V1 0.06, V2 0.08), one-month delay 0.08; leg cap
binding 79% of held market-months; 2006 gives 1.55 of the net profit (fragility FLAG); correlation with Carry's
commodity block 0.21, with Trend's -0.01; falsifiers 1-3 do not hold, 4 not computed, 5 loss seen.
BATCH REVIEW (7.6 step 10): Curve carry's premium is NOT SHOWN on 1990-2010 (not refuted): the pod earns a small
positive gross spread but does not beat random timing of the same exposure after costs. Shelved; it may only return
through a new registration. B1 trial rows (2) appended.
## data: card inputs (FRED / ALFRED first release, macro-data branch) (registered 2026-11-27, BEFORE first use): 7.4 E15
Registered data entry (no rule change; no statistic of any card rule has been computed on these files; the builder
read only file metadata: first / last dates, row counts, the fetch mode in the branch manifests, and the size of month-
to-month jumps in the first-release levels for item 5). It is the "card inputs (FRED / ALFRED)" entry that "Pre-B
diagnostics" item 4 asks for; with it the pre-B job gm_diag_preb_v1 (not yet run) is extended in place (diag_preb
1.1.0, "Pre-B diagnostics" addendum below), not replaced by a v2.
1. Source: branch origin/macro-data, commit 264d0a2cc2f74d02264b30a52d5e8f0950db9cca ("macro data 2026-11-01T01:08Z"),
   written by the Macro Compass fetch (macro/fetch.py for the root files: registry.FRED, FRED API with the user's key,
   "first release" = ALFRED output_type 4 where registry.FRED has fr=True; macro/fetch_research.py for research/:
   public FRED csv = latest values, and research/<id>_FR.csv = ALFRED first release). Files (raw bytes as in the commit):
   | File | Mode (branch manifest "how") | sha256 | Serves |
   |---|---|---|---|
   | GS1.csv | api | 3ab25da1ce76f092ada31ea7ea83c89b98c7facbb7523049d5c504564c4ee7df | card 3 R3 (measure 2) |
   | GS2.csv | api | c92b08197af1084e93f09a06bd0fd5620e2a9eacb2f9e1956bd71fe250063dc9 | card 1 R2, card 3 R2 / R3, card 4 R5 |
   | GS5.csv | api | 4097a254739c4a69ae6b564f063ec1800986d40c56b3b5647264fd481ecb89b7 | card 1 R2 warning (a) |
   | GS10.csv | api | 14101ef859fbbacf0f0be00bc7a7ad70eea56b640a7a33b41a19982519639c60 | card 1 R1 / R2 / R3, card 2 R1 / R2, card 3 R2, card 4 R5 |
   | FEDFUNDS.csv | api | 1febfbfd22ef4d1e354d412ab224009f9df4214fd880e60e3b1d3d6f22798573 | card 1 R1-R4, card 3 R1 gate / R3, C3-D2, card 4 R5 v2 |
   | BAA.csv | api | a19a4e7230f5dbf42ad2b056b7b13a8cee53307f1ae893fb073d829a6e0f8f1c | card 1 R2 warning (b), R3 |
   | TWEXMMTH.csv | api | a5c1ea123197ae46207e489052debaf4cc1309d734a356eeff3900717dc7d33e | card 1 R1 dollar (to its last month) |
   | DTWEXBGS.csv | api (daily) | d1c0528a9e337567a70a576a2721829446551d1d6e00a1e7d6197723dfb1e33d | card 1 R1 dollar (after TWEXMMTH) |
   | WTISPLC.csv | api | 0f917359164123db1598402e455c1694e8c639fe58b9cc8e66ba03bcc3d5f4ef | card 1 R1 oil |
   | VIXCLS.csv | api (daily) | 1c4696be0611e16d07d696bced9182b5dada3fc0e0850ea7b63bb25941efaaf4 | C4-D1 |
   | M2SL.csv | first release | 871ca3301a05ad1b462fb26edc408a8eeeb9d14a6e6f3b9a564c0825a80074bf | card 1 R2 warning (c), first published |
   | PCEPILFE.csv | first release | 2580087dc66e991d6e4275d7602ebd3bd8c96963eb87d157ceb9bca4e0590a18 | card 3 R3, first published |
   | research/CPILFESL_FR.csv | first release | 32f8c0ab27789d3cafac39644cfd239ca62846cb67c440eaf50fb02b7edc75a8 | CPILFESL first published (cards 1, 2, 4, 5) |
   | research/UNRATE_FR.csv | first release | 32a5962ede84fe0a42e7b1dac474dc91ba326432881878d7470a3777328295b0 | UNRATE first published (card 2 R2) |
   | research/CPILFESL.csv | latest | 90d152a56c2be24e3a595308feff963d22c8431dda24cc9f948c12c420a19a50 | CPILFESL in months without a first vintage (flagged) |
   | research/UNRATE.csv | latest | 65fb73bccaa4086aaaf3d19fbae5802daa62401ea3383322c1c5046468757c45 | UNRATE in months without a first vintage (flagged) |
   | research/M2SL.csv | latest | c745c8995d819bbee56d32156cd1e3c514db199df23606886ad7aef0cc0b4a9d | M2SL in months without a first vintage (flagged) |
   | research/PCEPILFE.csv | latest | cdf87be0d6669f8346c08b853b3b78bf669f84f9a6f028208b24587a641271f3 | PCEPILFE in months without a first vintage (flagged) |
   | manifest.json (root) | - | 2d0213bd625eb5b71d8aa8249971b225b002d32e3410defff22cdb1fb4025561 | provenance only: the "how" of every root file |
   TB3MS and the OECD IR3TIB01 rates stay on the free inputs (they are engine inputs already); not in this lock.
2. Which file serves which input, and why:
   - Rates, spreads, the dollar, oil, VIX (lag-0 / market or unrevised series): the ROOT files. They are the Macro Compass
     live fetch (macro/fetch.py, registry.FRED): the same series, from the same fetch code, serve history and live
     (item 7). research/ copies of GS1, GS2, GS5, GS10, FEDFUNDS exist but come from another fetch path; not used.
   - First published (the specs: card 1 s3 step 2 "each month's first-published value from ALFRED where a vintage
     exists"; card 2 s3 "CPILFESL and UNRATE as first published where vintages exist, else latest, flagged"; card 3 s3
     "PCEPILFE as first published where vintages exist, else latest, flagged"; card 4 s3 R5 and card 5 s3 R1 step 4
     "first published ... as card 1"): CPILFESL and UNRATE from research/*_FR.csv (the named first-release files);
     M2SL and PCEPILFE from the ROOT files, whose branch manifest records how = "first release" (macro/fetch.py with
     fr=True and the FRED key: ALFRED output_type 4). So first vintages of M2SL and PCEPILFE DO exist on the branch
     (the coordinator's note listed them as missing; corrected here from the manifest). Check (builder, metadata):
     the root CPILFESL.csv and UNRATE.csv hold the same dates and values as their _FR files (the root files are not
     used). First-vintage coverage: CPILFESL from 1996-12, UNRATE from 1960-03, M2SL from 1980-01, PCEPILFE from 2000-07.
   - Months without a first vintage (before those starts): the research/ latest file of the same series, each such
     month flagged, as every spec writes ("Months with no vintage use the latest value and carry a flag; the share of
     flagged months is reported", card 1 s3 step 2; cards 2-5 "else latest, flagged"). No row stays blocked for want of
     a vintage.
3. Cut and seal: the reader (tools/bbgq/lib/card_inputs.py) drops every observation dated after 2010-12-31 before it
   computes anything; its outputs are checked by gm/seal.py like every design input. The zip holds the raw files
   whole (so their hashes are the source's); no function returns a later value.
4. As-of (release lag, the specs' own wording; "A lag of 1 means the last value used at t is month t-1", card 1 s3 step
   1): FEDFUNDS 0, GS1 0, GS2 0, GS5 0, GS10 0, BAA 0, TWEXMMTH 0, DTWEXBGS 0 (card 1 s3 step 1; card 3 s3 R2 / R3
   "Lags 0"; card 4 s8 "FRED, lag 1 / 0"); WTISPLC 1, CPILFESL 1, M2SL 1 (card 1 s3 step 1); UNRATE 1 (card 2 s3);
   PCEPILFE 2 (card 3 s3 R3 step 2); VIXCLS 0 (card 4 s8 "FRED, lag 0"; C4-D1 reads the month's average). Daily series
   (DTWEXBGS, VIXCLS) enter as the mean of the month's daily values (card 1 s3 R1 step 1: "monthly average of daily
   values, the same averaging as TWEXMMTH"; C4-D1: "the month's average VIXCLS"). The monthly averages of lag-0 series
   carry 7.3 item 4's registered one-day tolerance; nothing else is shifted.
5. First-published changes (card 1 s3 step 2: "a change (12-month growth) is computed from two first-published
   values"): a change over months m - k .. m uses the two first-release values when both exist and are comparable, else
   the latest values of both months, flagged. Comparable: no first-release level break inside m - k + 1 .. m, a break
   being a month whose first-release month-to-month change differs from the latest series' change of the same month by
   more than 2 percentage points (an index rebase or a unit change moves the level by the base ratio, 6-8% for the two
   PCEPILFE rebases inside the design years and about 1000x for a unit switch; one month's revision moves it by far
   less). Reason: two first-published values from vintages with different base years are not a change of the series
   (the Macro Compass reader corrects the unit case the same way, macro/engine.py _unit_breaks). The reader prints the
   break months found (metadata) and every report prints the flagged share per input. Levels used as levels (UNRATE
   against its own prior 240 values) use the first-release value where it exists, else latest, flagged.
6. Lock: docs/research/card_inputs/LOCK_CARD_v1.json (commit, seal date, the file table of item 1), lock id =
   sha256(json.dumps({"source": "origin/macro-data", "commit": ..., "seal_date": "2010-12-31", "files": {path:
   sha256}}, sort_keys=True)) = 6c154f7d736cefd141fac2252a71536811e7440724d8e3cb4d4eacfecb8e3110. Packaging: a
   separate small zip work\free\gm_card_inputs.zip built from git at that commit (tools/bbgq/build_card_inputs.py),
   checked file by file against the lock by the reader; the free inputs zip, its digest, engine_ref.json and the k = 0
   reproduction are untouched (the card inputs are not engine inputs).
7. Live: the same FRED series by the same fetch (macro/fetch.py, FRED API; first release where registry.FRED has fr
   = True), same lags; registered as a live source for the card rule layers under 7.10 item 1 ("Free public data
   qualify"). The live cycle needs no LSEG or Bloomberg input for these rows.
8. Inputs still not available: none of the rows of "Pre-B diagnostics" item 4 needs anything beyond this entry, the
   free inputs and LOCK_LSEG_v5.
Code (2026-11-27; this entry 9a40cd6 before the code 732f592): reader tools/bbgq/lib/card_inputs.py 1.0.0 (sha256
4091f84bcbb11f43061bcc0330520a4a5580cb775895148a38849c0fbcab7b80), builder tools/bbgq/build_card_inputs.py (from git at
264d0a2, deterministic zip, sha256 4f84b01d07ad59da05ad7e8ca4e78b31b1ed687941c6852da804c685be1b068d), lock
docs/research/card_inputs/LOCK_CARD_v1.json (lock id 6c154f7d...); build_engine ships the zip as
work\free\gm_card_inputs.zip and lib\card_inputs.py. Metadata facts printed by the builder (no value): first vintages
CPILFESL 1996-12, UNRATE 1960-03, M2SL 1980-01, PCEPILFE 2000-07; first-release breaks by item 5: PCEPILFE 2003-11 and
2009-06 (the two rebases), M2SL 1983-01 and 1996-01 (first-release level shifts against the revised series); CPILFESL
none; UNRATE is used as a level only (no break rule); the root CPILFESL.csv and UNRATE.csv equal their _FR files up to
2010-12-31. The free inputs zip, engine_ref.json and the k = 0 reproduction are unchanged.

Correction 1 (2026-11-28, from the independent check CHECK_PREB items C2-C4, BEFORE the diag_preb 1.1.1 code; no
value of a card rule read; no rule change):
(a) Item 5 threshold. Break counts at other thresholds (the checker's count of month-to-month input changes only):
   PCEPILFE the same 2 months (2003-11, 2009-06) at every threshold from 1 pp to beyond 5 pp; CPILFESL none at 0.5 pp
   or more; M2SL 2 months (1983-01, 1996-01) at 1.5-2.9 pp, 4 at 1 pp, none at 3 pp or more. So for M2SL the 2 pp
   threshold decides which series serves the 24 change-months around those two dates (first release, or the latest
   values flagged; the specs allow both). Item 5's reason "one month's revision moves it by far less" is NOT accurate
   for M2SL: its two months are 2-3 pp benchmark or definitional shifts of the first-release level, not index rebases
   or unit switches; they count as breaks because the rule as written classifies them so. The 2 pp threshold stands as
   registered (a rule by index base gives the same PCEPILFE and CPILFESL months and cannot be applied to M2SL, a
   dollar series).
(b) Item 3 seal check. From diag_preb 1.1.1 the pre-B report passes the reader's observations (by observation date,
   before any lag) and every card rule output (conditions, legs, positions on the panel's months) through
   gm/seal.check_output. Before 1.1.1 item 3's claim rested on the parse-time cut and the smoke test only.
(c) Item 7 live source. The research/ files (the latest-value series that the break rule compares with and that fill
   months without a vintage, and the CPILFESL / UNRATE first-release files research/<id>_FR.csv) are fetched by
   macro/fetch_research.py (public FRED csv; ALFRED first release for _FR); it is registered as their live source,
   beside macro/fetch.py for the root files. Same series, same lags, same break rule live.

## Pre-B diagnostics (registered 2026-11-27, BEFORE the diagnostics code and run): TESTING_PROTOCOL 7.6 step 7, 7.5 order item 3
Registered run entry (no rule, weight, threshold, gate, cost or market change; no gm/ code change; no statistic of any
diagnostic below has been computed on real data, cloud or PC). The A1 panel (Bloomberg values) and the LSEG store exist
only on the PC, so every diagnostic is computed by one PC job (tools/bbgq/jobs/gm_diag_preb_v1.py, library
tools/bbgq/lib/diag_preb.py). The builder has read the reports the job pins (gm_a2_v1, gm_diag_v1, gm_core_v1); no
choice below reads a result: each is closed from the registered text, with the reason given.
1. The registered text. 7.6 step 7: "The pre-B diagnostics of 7.5 order item 3." 7.5 order item 3: "After Core book v1
   (7.6 step 6), before B2 is run: R1 (needs daily dollar contracts 1-8 locked), C1-D1, C1-D2, C2-D1, C2-D2, C3-D1,
   C3-D2, C4-D1, C4-D2, C5-D1, C5-D2, F0." 7.5: "No diagnostic adopts anything or uses a Holm slot (charter s5). Each
   is logged as a design-data run (7.8)"; "Every diagnostic reads positions, signals or its registered outcome only;
   none reads a sealed day after its fix." Gates: the 7.5 table rows R1, F0, C1-D1 .. C5-D2 with their 3.4 fixes, the
   paragraph on the "already held" thresholds, and the specs' section 13 (SPEC_Strip_reversion, SPEC_Card1-5).
   Consequences: 7.6 step 9 (B2 = Strip reversion "only if R1 passes and daily settlements of dollar contracts 1-8 are
   locked (else dropped unbuilt, logged); Curve carry if moved; and every card rule that survives its gates").
2. Book and data. "The registered systematic book" (7.5: "the four existing pods in their final Batch A form at the
   CANDIDATE shares, all parts (Core and Incubator), sign of its net position per market (book.run "pos")") = the
   A2-final book A1_INCUMBENT gm-2.0.4-candidate-x1 (config 77374d7bef), engine gm-2.2.1, no grid, on the A1 panel
   e7f98d4439fccf91f3451bc4b9e78079e3bc2cc2452931363b28520460b6cb43, every loader cut at 2010-12-31; its positions are
   book.run's "pos" (identical at k = 0 and k = 1, "Diagnostics after A2" item 2), checked as run against the A2 report
   (diag_a2.as_run) before any diagnostic line. Free inputs: the shipped zip (TB3MS, the OECD IR3TIB01 3-month rates,
   ^GSPC daily closes, panel.fx_usd_value). LSEG: LOCK_LSEG_v5 90322681b9f989cc24393ae7de4fe24bf5af2f32074ffa6400b1cbed09c4074c
   (data entry "LSEG registered as a source for history"), lsegdata-1.0.0, lseg_rules-1.1.0, design part only, as of
   2010-12-31; its item 4 names the inputs read here: "Strip reversion strips", "card 3 R4 forward EPS", "card 5 R1
   fronts" (and SPEC_Card5 s8 lists "for D2 also cocoa, LME cash, grains" as LSEG). Volatility of every card position:
   the engine hybrid estimate with the CANDIDATE vol config (the card specs s5), on the A1 panel and the free daily
   returns; no volatility, no position.
3. The empty Core book (CORE BOOK V1 RUN: "CORE BOOK V1 EMPTY"). How each diagnostic reads:
   - C3-D1 (the only row that names the "Core book"): 7.5 fix "'Core book' read as the registered systematic book
     (below), because the question is content, not trading status (Core book v1 exists by then but holds Core parts
     only)"; and "Core or Incubator is a trading status, not a content question". So C3-D1 compares with the registered
     systematic book of item 2, which an empty Core book v1 does not change.
   - C1-D2: "> 80% of held months same sign as the registered systematic book": the same reference, unchanged.
   - C5-D1 and C4-D2 name Trend: ">= 75% of held months with the 12-month Trend versions long" (C5-D1), "R5 overlap
     with card 3 R2 and Trend" (C4-D2). Trend is a pod of the registered systematic book (Incubator since Core book v1);
     the reference is content, so the empty Core book changes nothing.
   - R1, C1-D1, C2-D1, C2-D2, C3-D2, C4-D1, C5-D2, F0 name no book. F0's pass reads "judged in B2", where B tests "read
     alpha against a zero book (the pod's own mean)" (7.6 step 6): a B2 matter, not this step's.
4. What runs now and what is blocked (inputs checked against the free inputs (docs/research/batches/
   META_first_dates_2026-11-27.txt), the A1 panel and LOCK_LSEG_v5; "blocked" = an input not in any registered source):
   | Id | Runs | Inputs | Blocked by |
   |---|---|---|---|
   | R1 | yes, PC | LSEG ED quarterly contracts, daily (deliveries 1982-2012, L14), NYSE days | - |
   | C1-D1 | R5 only | R5: panel.fx_usd_value | R1-R4: FEDFUNDS, GS2, GS5, GS10, BAA, TWEXMMTH / DTWEXBGS, WTISPLC, CPILFESL, M2SL (ALFRED) not in the free inputs |
   | C1-D2 | R5 legs only | R5 + the book | R1-R4 legs: as C1-D1 |
   | C2-D1 | yes, PC | TB3MS, IR3TIB01 JP / DE then EZ / GB / CA, panel bonds and indexes | - |
   | C2-D2 | no | - | card 2 R1, R2 (GS10, CPILFESL, UNRATE) and card 1 R4's state (CPILFESL, FEDFUNDS) |
   | C3-D1 | R4 only | LSEG S&P 500 forward EPS, ^GSPC month-end, TB3MS, the book | R1 (FEDFUNDS gate versions), R2 (GS2, GS10), R3 (FEDFUNDS, GS1, GS2, PCEPILFE) |
   | C3-D2 | no | - | FEDFUNDS |
   | C4-D1 | no | - | VIXCLS |
   | C4-D2 | no | - | card 4 R5 (CPILFESL, FEDFUNDS, GS2, GS10), card 3 R2 (GS2, GS10) |
   | C5-D1 | yes, PC | LSEG HG c1, CL c1 (monthly), the A1 panel (Trend 12-month versions, volatility) | - |
   | C5-D2 | yes, PC | LSEG c1 of HG, CL, W, C, S; LCC c1, LME cash (reported line) | - |
   | F0 | card 1 R5, card 3 R4, card 4 R1-R4, card 5 R1 | as their rows / ^GSPC daily | card 1 R1-R4, card 2 R1-R2, card 3 R1-R3, card 4 R5: as above |
   No input needs a new LSEG pull. The blocked rows need ONE registered data entry before their run: "card inputs (FRED /
   ALFRED)" = GS1, GS2, GS5, GS10, FEDFUNDS, BAA, TWEXMMTH, DTWEXBGS, WTISPLC, VIXCLS, UNRATE and the
   ALFRED first vintages of CPILFESL, M2SL, PCEPILFE, UNRATE (A1 entry item 8 already lists them as "card inputs,
   fetched before B2"), fetched once, cut at 2010-12-31, locked (file hashes) apart from the free inputs zip, with the
   metadata listing of 7.6 step 2; then a job gm_diag_preb_v2 (its own dated entry) runs the blocked rows with the
   rule signals of their specs. The rows that run now are not re-run then. B2 cannot start before the blocked rows run
   (7.5: each card rule is "judged in B2" only after its gates).
   R1's precondition "daily dollar contracts 1-8 locked" (7.5, 7.6 step 9): met by LOCK_LSEG_v5 (contract-level
   Datastream daily, identity in the code; IDENTITY_STATUS item 11: "Eurodollar 1990-2010 all eight quarterly contracts
   priced on 5,475 of 5,480 trading days"); the 7.11 blocker ("contracts 3, 5, 6, 7 not pulled, monthly start dates of
   5-8 unknown") is closed by the L14 pulls and the lock. The job re-counts this coverage before R1 (printed, no gate).
5. Closed here (the simplest reading of the registered text; none chosen from results):
   R1 a. Contracts: catalog rows of the LSEG store with per D, status ok, no duplicate_of, function DS, code
      "<ED" + H / M / U / Z + year digit + "^" + decade digit + ">" (lsegdata RIC_RE; decade digit >= 5 -> 19xx, as
      lseg_contract_v3); serial months are not used (spec s3 step 1); one source (Datastream daily), so no strip mixes
      settlement conventions. Settlement on a day = an observation dated that day (no carry-forward).
      b. Last trading day: lseg_rules.dates("ED", y, m) (registered rule, matches the observed last priced day).
      c. Trading days = NYSE days (gm.execution.nyse_days on the free ^GSPC closes, cut at 2010-12-31; 7.3 item 6).
      Decision day d of month m = its last NYSE day; next trading day d1 = the next NYSE day; month-end of the normal =
      the last NYSE day of each month from 1981-12.
      d. Holding end h(d) = the first US business day of month m + 2 by lsegdata's US holiday calendar (calendar
      arithmetic: for d = 2010-11-30 it lies in January 2011, and no 2011 price or NYSE date is read). The strip
      depends on h only through "last trading day after h", and every ED last trading day falls on or after the 13th of
      its month, so any day in the first week of month m + 2 gives the same strip.
      e. Strip at d: contracts 1-8 = the first eight quarterly ED contracts by delivery whose last trading day is after
      h(d). A month-end d is in R1 only if all eight have a settlement on d and on d1 (spec s3 step 1; d1 is where the
      second gap is read).
      f. r_k = (100 - settlement) x 100 bp; y_n = mean of r_1..r_n; K_n = 2 y_n - y_(n-1) - y_(n+1), n = 2..7.
      g. Normal of K_n at d: the mean of K_n over the earlier month-ends e < d (from 1981-12) whose contract n (on e's
      own strip, h(e)) expires in the same calendar month as contract n at d, using e only where contracts 1..n+1 each
      have a settlement on e's last NYSE day (7.5 fix: "replaced by the last trading day's settlement, else left out of
      the normal"); "screened or not" (spec s3 step 5): no stale screen inside the normal. It exists at d if the
      measure's first month-end value (any group) is at least 60 calendar months before d and the group has at least
      one earlier value. G(d) = K_n(d) - normal; G(d1) = K_n on d1's settlements of d's strip - the same normal.
      h. Stale screen at d: each contract 1..n+1 (every contract with a non-zero weight in K_n) must have changed on at
      least 15 of the 20 NYSE days before d (d excluded); a change on day t = settlements on t and on the NYSE day before
      t that differ (a missing settlement is no change). A triple-month with a failing contract is left out of
      numerator and denominator (7.5 fix) and counted.
      i. Cost of K_n = 2 x 0.5 x (2n + 4) / (n (n + 1)) bp. A triple-month qualifies when |G(d)| > cost, |G(d1)| >
      cost and sign G(d) = sign G(d1).
      j. Month-ends: from the later of 1990-01 and the spec s7 start (the first month-end at which the strip exists and
      every measure of at least one version, S_2..S_8 or K_2..K_7, has its normal by g; S_n = y_n - y_(n-1) on contracts
      1..n, grouped by contract n) to 2010-11 (7.5 fix); a triple-month enters where its normal exists ("where a normal
      exists", spec s13).
      k. Gate (7.5): qualifying / eligible >= 0.5 -> R1 PASS: Strip reversion enters B2 with both versions; else
      dropped unbuilt and logged. Printed: eligible and qualifying counts and the share, by n; left out by reason (no
      normal, strip missing on d or d1, stale); the first normal month per measure; NYSE days 1990-2010 with all eight
      contracts priced. No return is computed.
   F0 a. Held month: monthly rules: a decision month t (position decided at month-end t, held over t + 1) from the
      rule's start (its spec s7) to 2010-11 (7.3 item 5: "the decision at month-end 2010-12 is never traded"); card 4's
      daily date rules: a design month 1975-01..2010-12 with at least one NYSE day whose return the averaged rule earns
      with a non-zero position (held days: entry < day <= exit; a window running into 2011 ends at the last NYSE day of
      2010, SPEC_Card4 s7).
      b. Averaged rule position = the mean over the rule's registered versions, an off version counting 0; non-zero =
      not exactly 0 (versions that share one volatility are summed as integer directions, so a cancellation is exact).
      c. Episodes: a new episode starts at a held month whose previous held month is 12 or more months earlier (month
      index difference >= 12). d. Judgeable = at least 48 held months and at least 3 episodes; else "not judgeable"
      (analyst watch condition).
      e. Entry versions (card 1 E1 / E3), sizing versions (card 3 max(vol, expanding median), card 5 50% cap) and C4-D1's
      half-size version multiply a position by a positive factor over the same months (E3 holds one third or full, of the
      same sign, from the same first month): they change neither sign nor held months, so positions for every count here
      are built from the versions without them.
      f. Card 5 R1's real-ceiling versions need CPILFESL (blocked), but a ceiling version holds a subset of its
      non-ceiling twin's months (runs start only at trigger months; the ceiling only ends a run early) and every R1
      position is long; so the averaged rule's non-zero months are those of the four non-ceiling versions (H 24 / 36 x
      crude out / in). F0 and C5-D1 for card 5 R1 use them on this reading of the rule text.
      g. Known from the rule text before any data: card 4 R1 form A holds every year from late October or mid-December
      to mid-January (gaps of 10 or 11 months), R2 holds a window before every monthly expiry and R4 one around every
      month end; so under F0 c each has one episode whatever the data and is "not judgeable" when F0 is computed. This
      entry changes nothing about it (7 intro: a change needs a numbered sub-section 7.12, dated and committed before the
      run it affects); the job computes F0 as registered.
   C1-D1 / C1-D2 / F0 card 1 R5 a. m_i(t) = 100 x (v_i(t) / v_i(t - 6) - 1), v = panel.fx_usd_value at month-end, for
      the universe EUR, JPY, GBP, AUD, CAD (spec s3 R5 step 1); trigger of currency i at t (version G): at least three
      universe currencies have m(t), and m_i(t) <= their median - G, G = 15 or 10.
      b. A currency's legs are held at t when it triggered in t - 12 .. t (the 12-month tail, "to 12 months after the last
      one", inclusive); stock leg = its index (both versions), bond leg = its 10-year bond (version "stocks and bond");
      a leg holds a position only where its market has a volatility at t.
      c. C1-D1: condition months = months with a trigger of any universe currency at G = 10 (which contains every G =
      15 trigger: "any version"); tail months not counted (spec s13); episodes as F0 c; gate: fewer than 6 -> analyst
      watch condition (and 7.5: "kept with F0 (both must hold)").
      d. C1-D2: a leg = one leg of the rule text (R5: the stock-index leg, the bond leg), counted over the market-months
      in which the averaged rule holds that leg (any version, tails included) pooled across its markets; same sign = the
      book's pos of that market at t has the leg's sign (a zero or missing book position is not the same sign); gate:
      share > 0.80 -> the leg is dropped.
   C2-D1 a. Countries and rates as SPEC_Card2 s13: US TB3MS; JP IR3TIB01JPM156N; DE IR3TIB01DEM156N, then
      IR3TIB01EZM156N where DE has no value; GB IR3TIB01GBM156N; CA IR3TIB01CAM156N (the named series only: no call-rate
      fill for Japan); stock index and 10-year bond = panel monthly excess returns of eq_us_spx / bd_us_10y,
      eq_jp_nikkei / bd_jp_10y, eq_de_dax / bd_de_10y, eq_gb_ftse / bd_gb_10y, eq_ca_tsx / bd_ca_10y; design months
      1975-01..2010-12.
      b. Worst fifth: the months in which the stock index's return is at or below its 20th percentile (numpy linear)
      over its design months with a return. Short rate = the rate of the same month (the state the month was in); low =
      below 1.0, other = 1.0 or above; a month needs the bond return and the rate.
      c. Pooled over the five countries (Japan also reported apart; Japan alone may make up the pooled count, spec s13).
      Gate: at least 30 pooled low-rate months, the other mean above 0 and the low-rate mean below half of it -> PASS:
      floor versions (TB3MS at least 1.0) on card 1 R1 and R2 (+16, +32 with entry) and a stop line in card 2; else no
      change.
   C3-D1 card 3 R4 a. E(t) = 100 x EPS(t) / X(t), EPS = LSEG DS:@:USSP500|A12FE at month-end t (delay 0, lag 0, spec s3
      R4 step 3), X(t) = the last ^GSPC daily close of month t; on while E(t) - TB3MS(t) < B, B = 1.0 or 0.0; short
      eq_us_spx; decision months from the first EPS month to 2010-11.
      b. Share of held months (any version) in which the book's eq_us_spx pos is negative. Gate: >= 0.80 -> R4 dropped
      before B2; 0.50 to 0.80 kept and flagged. The spec's reported lines (cards 1 and 2 in shared markets; R1 against
      Economic trend's monetary theme; R3 against Carry's directional bonds) need blocked rules: not printed.
   C5-D1 / C5-D2 / F0 card 5 R1 a. P = the LSEG continuous front c1 month-end close as served (HP:HGc1|CLOSE copper,
      HP:CLc1|CLOSE WTI; monthly; spec s3 R1 step 1). Trigger at t: P(t) above every earlier month-end P of the series,
      with at least 120 earlier values. Long from a trigger month to H months after the last trigger month (inclusive),
      H = 24 or 36; copper always, WTI in the crude versions; a position only where the market has a volatility on the
      A1 panel.
      b. C5-D1: over R1's held market-months (any version), the share in which the 12-month Trend versions (config
      TREND_GRID with h = 12: sign and graded, hybrid and 36-month volatility; book._trend_version on the A1 panel; each
      version's position sign where it and its volatility exist, a missing version counting 0) are long by average sign
      (mean of the four signs > 0). Gate: >= 0.75 -> R1 not registered. This row names its own reference ("12-month
      Trend versions"), so the book's net sign is not used for the gate; it is printed beside as a reported line. The
      R2 part is not computed (R2 held back).
      c. C5-D2: a break = a trigger month (a) with no trigger in the 12 months before it, up to 2008-12; higher = P(t + 24)
      > P(t). Slow class = copper (the markets R1 can trade; crude reported apart); grains = W, C, S c1 pooled. Gate:
      slow share at least 0.15 above the grains share and at least 10 breaks in each class; fewer breaks = not passed
      -> R1 dropped unbuilt. Reported line: London cocoa (HP:LCCc1|CLOSE) and the LME cash prices (DS:LCPCASH, LAHCASH,
      LZZCASH, LNICASH, LEDCASH, LTICASH) pooled.
6. What each outcome triggers (an "outcomes" paragraph under this entry after the run; nothing is adopted here): R1 ->
   Strip reversion in B2 or dropped; C1-D1 -> card 1 R5 stays or becomes an analyst watch condition; C1-D2 -> each R5
   leg stays or is dropped; C2-D1 -> floor versions and a card 2 stop line, or no change; C3-D1 -> card 3 R4 kept,
   flagged or dropped; C5-D1 / C5-D2 -> card 5 R1 registered and built, or not; F0 -> each computed rule "judged in B2"
   or "not judgeable". Spec edits are text changes after the run, each citing this entry.
7. Printing (tools/bbgq/README.md export whitelist): shares, means and gaps only over at least 60 months; a smaller
   group prints its count and the sign of its value; gates PASS / FAIL; counts, months and ids. C5-D2's break shares
   are printed as counts only when a class has fewer than 60 breaks. No LSEG or Bloomberg value is printed.
8. Trial count (7.8 item 1, family "diag"): one gm/trials.csv row per diagnostic run: R1, C1-D1, C1-D2, C2-D1, C3-D1,
   C5-D1, C5-D2, F0 (8 rows, no Sharpe columns; hash = config hash of the id, diag_preb version, book hash, A1 panel id
   and LSEG lock id), written by the coordinator from the job's TRIAL ROW lines; the blocked rows get none.
9. Job (tools/bbgq/jobs/gm_diag_preb_v1.py on the PC; the gm_core_v1 pattern): STOP before any Bloomberg or LSEG value
   is read unless the gm .py files equal engine_ref.json's code block; sha256(lib\engine_ref.json) = cebd4932...c955e39;
   config.ENGINE_VERSION gm-2.2.1 and the four config hashes; the lib files (diag_preb, diag_a2, a2_batch, a1_panel,
   gm_engine, bbg_panel, bbgdata, lsegdata, lseg_rules) have the sha256 registered in the job; the book / pod rows of
   lib\gm\trials.csv have the digest f200d02ce574f002753c0d9ad54ae7a082c8e7f3d2ad120a14905fcf498e268a, N = 41 (40 + the
   Core book v1 row); results\gm_a2_v1.txt gives the A2 facts; results\gm_diag_v1.txt has the A3-empty summary;
   results\gm_core_v1.txt has "CORE V1 JOB DONE" and "CORE BOOK V1 EMPTY"; the Bloomberg store is LOCK_v2; the LSEG
   store's lock id is LOCK_LSEG_v5; the free inputs match the reference; the free arm matches engine_ref.json. Then it
   rebuilds the A1 panel, asserts extension-only and the registered id, compares it with the saved file when present
   (STOP on a difference), writes nothing, checks the A2-final book as run, and prints the diagnostics and the TRIAL
   ROW lines.
10. Cloud: no diagnostic statistic is computed on the free, A1 or LSEG data. Cloud work = the code, tests on synthetic
   panels and a mock LSEG store (tests/diag_preb_smoke.py in tests/run_tests.py), the engine gates (k = 0 reproduction
   24 of 24, truncation 8 of 8; gm/ is unchanged, so engine_ref.json is unchanged).
Correction found while coding (2026-11-27, BEFORE any run; from the rule text, no data; item 5 F0 g is not rewritten):
item 5 F0 g is wrong for card 4 R1. Its six versions are averaged, and on a day inside one entry's window form A (+1),
form B (+1 above last year's close, else 0) and form C (+1 above, -1 below) sum to 3 above the bar and to 1 + 0 - 1 = 0
below it: the averaged R1 rule is flat in every year whose close before both entries is below the previous year's
close. So R1's held months and episodes depend on the data, as for any state rule; the job computes them. What stays
true from the rule text: card 4 R2 (every version long before every monthly expiry) has one episode on any data; R4
holds around every month end unless both versions' month-to-date signs cancel or are exactly zero, so it has one
episode unless that happens in 11 months running. F0 is computed as registered for all four.
Correction 2 found while coding (2026-11-27, BEFORE any run; no data read): item 5 C5-D2's "Reported line: London cocoa
(HP:LCCc1|CLOSE) and the LME cash prices" is NOT computed. Those instruments are held back: tools/lseg/lseg_untouched.csv
(part of LOCK_LSEG_v5's config) lists LCC and CC futures ("alternative commodity not in the book") and the LME cash / 3m
prices, and lsegdata hides them unless Panel(allow_untouched=True), which no registered entry grants for a design run
(the A1 rule likewise excludes held-back markets). The job opens the LSEG store with allow_untouched=False and prints
the line as "not computed (held-back instruments)". The gate (copper against wheat, corn, soybeans) is unchanged; no
gate input is held back (HG, CL, W, C, S, ED, the S&P 500 forward EPS are not on the list).
Code and cloud gates (2026-11-27; entry 97c3e2f and corrections 29d1986 before the code 2e25e47; no diagnostic
statistic computed in the cloud): tools/bbgq/lib/diag_preb.py 1.0.0 (sha256
072b3dbe075353cc2ad6a3b2a95e0c50e97221ec05a8fddcf20b813493d11c77), PC job tools/bbgq/jobs/gm_diag_preb_v1.py (sha256
in docs/research/batches/PREB_BUILD_2026-11-27.md), tests/diag_preb_smoke.py (52 checks, in tests/run_tests.py),
build_engine ships diag_preb, the job and the LSEG reader files (lsegdata 0d1b500d... = LOCK_LSEG_v5's code hash,
lseg_rules 56869991..., the config CSVs = the lock's config hashes). gm/ unchanged, so engine_ref.json is unchanged.
Gates: k = 0 reproduction 24 of 24, difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-27g_gm-2.2.1.txt);
truncation PASS at all 8 cut dates, 21 k = 0 and 37 feature stages (results/engine_trunc_cloud_2026-11-27g_gm-2.2.1.txt);
run_tests ALL TESTS PASSED (results/run_tests_gm_2026-11-27i_gm-2.2.1.txt). Test-only fix in the same round: the
diag_a2 and core_v1 smoke tests read the trial log as shipped to their jobs (tests/data/trials_core_v1_shipped.csv,
book / pod digest 676b7b0f..., N 40), because the Core book v1 row appended at c69083e broke their record pin (6
failures in run_tests before the fix; no job or lib changed). Closed while coding (no rule change): the job opens the
LSEG store with allow_untouched=False after reading its lock id from the manifest; card 4's day windows that run past
2010-12-31 are laid on US business days by lsegdata's calendar and cut there; a C5-D2 break without a 24-month value
counts as not higher (counted and printed). NOT RUN: queue in PREB_BUILD_2026-11-27.md.
Addendum 1.1.0 (registered 2026-11-27, after the data entry "card inputs" and BEFORE the diag_preb 1.1.0 code; the
job has not run, so it is extended in place, as the coordinator asked; items above stand where not named here; nothing
chosen from a result):
A1. Scope: with the card inputs locked, every row of item 4 runs: C1-D1, C1-D2 and F0 for card 1 R1-R5; C2-D2 and F0
   for card 2 R1, R2; C3-D1, C3-D2 and F0 for card 3 R1-R4; C4-D1, C4-D2 and F0 for card 4 R1-R5; R1, C2-D1, C5-D1,
   C5-D2 and F0 card 5 R1 as before. The BLOCKED lines go. Trial rows (item 8): 12 (R1, C1-D1, C1-D2, C2-D1, C2-D2,
   C3-D1, C3-D2, C4-D1, C4-D2, C5-D1, C5-D2, F0). The job also pins card_inputs.py and checks work\free\
   gm_card_inputs.zip file by file against LOCK_CARD_v1 (id 6c154f7d...) before reading a value; every report prints
   each first-published input's flagged share (data entry item 2).
A2. Order and F0 basis: each card's own gates first (C3-D2 before C3-D1; C2-D2's version prune; C1-D2's leg drop), then
   F0 on the rule as it would enter B2 (versions left out, legs dropped and a dropped gate removed); a rule that a gate
   removes (C1-D1 watch condition, C3-D1 dropped, C4-D2 not registered, C5-D1 / C5-D2) still gets its F0 line, marked
   with that gate. Versions that only add a condition to a rule whose versions all hold the same sign per market
   (C2-D1's floor versions on card 1 R1, R2) or only scale a position by a positive factor (card 1 E3, card 4 C4-D1
   half size, card 5 50% cap) change neither sign nor held months and are not built. Card 3's sizing version is built
   (card 3 R1's versions hold opposite signs in one market, so magnitudes decide the averaged sign).
A3. Card 1 (SPEC_Card1 s3; closed here where the spec is silent): the dollar's L-month change is taken in TWEXMMTH when
   both ends have a TWEXMMTH value, else in DTWEXBGS (monthly mean); WTISPLC lag 1 compares t-1 with t-1-L; R2
   warning (c) compares the 12-month growth of M2SL at t with the same growth at t-24, each by data entry item 5;
   R3's spread percentiles are numpy linear over the expanding window from the first month both BAA and GS10 exist,
   the S&P level is the last ^GSPC daily close of the month, gold's level is the cumulated A1-panel cm_gold excess
   return (book.trend_signal's construction); R4's core inflation c(t) is CPILFESL's 12-month change by data entry
   item 5 at lag 1, state on while c > H and FEDFUNDS(t) < c(t); R4-B's basket = the spec's 16 panel commodities with
   a volatility at t, each 1/n of the leg. C1-D2 legs: R1, R2 the 2-year and 10-year legs; R3 the 10-year and S&P legs;
   R4 the 2-year and 10-year legs (both actions) and the S&P and basket legs (action B); R5 as item 5. Starts: R2 at
   GS2's first month; the others 1975-01.
A4. Card 2 (SPEC_Card2 s3, s13): R1 y(t) = GS10(t) - c(t) (c as A3); bar b = at or below the numpy-linear 33.3rd
   percentile of y from its first month to t, once 120 values exist; hedge gate = Pearson correlation of the 12 panel
   excess returns t-11..t of eq_us_spx and bd_us_10y above 0 (all 12 present). R2 d(t) = GS10(t) - GS10(t-12); on when
   d >= X and the ^GSPC 12-month % change (month-end closes) >= -10 x d; labour gate = UNRATE at t (lag 1, first
   published else latest) at or below the lowest of its 240 prior lagged values (all present). C2-D2 per version over
   decision months 1975-01..2010-11: on-months = condition months; left out if fewer than 24 on-months, fewer than 3
   episodes, or more than 2/3 of on-months in card 1 R4's state at H 4.5.
A5. Card 3 (SPEC_Card3 s3, s5, s13): R1 reads the named FRED / OECD series only, each currency from its own start (7.11:
   "R1 runs on FRED alone, each currency from its own start"; the LSEG entry names only a deposit-rate cross-check), all
   at lag 1; equal changes: shape A flat, shape B ties go to the first in the order US, JP, CH, EZ, GB, CA, SE; a leg's
   notional is fixed at the first month of a run with the same sign and role (A: the currency; B: long leg, short leg,
   basket) and kept for the run; the sizing version uses max(vol, expanding median of vol). R2's pair: 10-year notional
   = 2-year notional x D2 / D10 at that month's GS2, GS10 (par, semiannual), the pair's volatility from its own monthly
   return R2y(t) - h(t-1) R10y(t). R3 as the spec (PCEPILFE change at lag 2 by data entry item 5). C3-D2: design months
   1975-01..2010-12 with FEDFUNDS's 12-month range (t-11..t) below 0.50; C3-D1 then on the averaged rule (any version),
   market-months pooled over the rule's markets, sign equal to the book's pos.
A6. Card 4 (SPEC_Card4 s3, s13): R5 c(t) as A3; v1 on while c(t) < c(t-6), v2 also FEDFUNDS(t) <= FEDFUNDS(t-6) - 0.25;
   pair as A5; start GS2's first month. C4-D2 per R5 version: share of on-months with card 3 R2 on (either version), and
   share with Trend long bd_us_2y and short or flat bd_us_10y, Trend = the A2-final book's single Trend form (A2 FAIL:
   one version, so "the average of Trend's registered versions" is that form's score, book.trend_signal on the A1 panel),
   long = score > 0; gate: either share >= 0.80 in both versions. C4-D1: month-ends 1990-01..2010-06 (7.5 fix); up-month
   = ^GSPC month-end close above its close 6 months earlier; state on = the month's mean VIXCLS above that of 6 months
   earlier; outcome = the largest fall of ^GSPC daily closes from the last close of t to the last close of t + 6, over
   sqrt(252) x the standard deviation (ddof 1) of daily returns in months t-2..t; gate = median(state-on up-months) /
   median(other up-months) >= 1.25 over 1990-01..2010-06, 1990-01..1999-12 and 2000-01..2010-06; printed as the two
   counts and yes / no per window (the ratio over >= 60 months each).
Code 1.1.0 and cloud gates (2026-11-27; addendum efacaeb before the code 732f592; NOT RUN; no diagnostic statistic
computed in the cloud): tools/bbgq/lib/diag_preb.py 1.1.0 (sha256 5273944bcb9811ccba83510da3359996e28def8eb8b89a4408ed3efad855c64e),
job tools/bbgq/jobs/gm_diag_preb_v1.py extended in place (sha256 in PREB_BUILD_2026-11-27.md: pins card_inputs.py,
checks gm_card_inputs.zip against LOCK_CARD_v1 before any value), tests/diag_preb_smoke.py 71 checks. Gates: k = 0
reproduction 24 of 24, difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-27h_gm-2.2.1.txt); truncation PASS
at all 8 cut dates, 21 k = 0 and 37 feature stages (results/engine_trunc_cloud_2026-11-27h_gm-2.2.1.txt); run_tests ALL
TESTS PASSED (results/run_tests_gm_2026-11-27j_gm-2.2.1.txt). Closed while coding (no rule change): a market the panel
lacks holds no position; card 3 R1's euro rate is the DE-then-EZ series of C2-D1 and the dollar's is TB3MS; card 3's
reported lines (spec s13) are not printed in this version (they are no gate). Trial rows: 12.
Bug fix 1.1.1 (registered 2026-11-28, from the independent check CHECK_PREB (APPROVED WITH CORRECTIONS), BEFORE the
diag_preb 1.1.1 code; the job has not run; no registered reading changes: the code is brought to the text above):
B1 (M1) Card 1 R3: the spread percentiles (A3: "numpy linear over the expanding window from the first month both BAA
   and GS10 exist") were taken after the series were laid on the panel's months (from 1960-01). 1.1.1 takes them on
   BAA - GS10's own months from its first month (1953-04 in the locked files), then lays them on the panel's months.
B2 (M2) Card 2 R1 bar b (A4; SPEC_Card2 s3 R1 step 2 "all values of y from its first month up to t"): the same fix on
   y = GS10 - c on its own months (first month 1958-02); the 120-value minimum counts from there.
B3 (M3) Card 2 R2 labour gate (A4; SPEC_Card2 s7 "from 1968"): the lowest of the 240 prior lagged UNRATE values is
   taken on UNRATE's own months (from 1948), then laid on the panel's months. Before the fix the gate first existed
   at 1980-01, so the gate versions were off in 1975-01..1979-12.
B4 (C9; a reported line, no gate) R1 also prints the count of eligible triple-months whose next-day settlements equal
   the decision day's for all eight strip contracts (Datastream pads holidays with the last value; such a d1 repeats
   G(d)). No count is excluded for it.
B5 (C8) Trial rows: config and note carry the card-inputs lock id (LOCK_CARD_v1 6c154f7d...), since 11 of the 12 rows
   read card inputs (the row hashes change; no row has been written).
B6 (C3) Seal: as data entry "card inputs" correction 1 (b).
B7 (C5, C6) Job: also checks sha256(work\free\gm_card_inputs.zip) against LOCK_CARD_v1 zip_sha256 (4f84b01d...),
   informational beside the file-by-file check; its docstring lists the 1.1.0 rows.
Noted, not done (C7): the reported lines of card 3 s13 (cards 1 / 2 in shared markets, R1 against Economic trend's
   monetary theme, R3 against Carry's directional bonds) and card 5 s13 (C5-D1 against card 1 R4-B) stay unprinted in
   1.1.1; their inputs now exist, no gate depends on them; a later version may add them.
Reference fix (C1): commit references written before the rebase are corrected in this file and in PREB_BUILD
   (12e108c = 9a40cd6, 6146c2c = efacaeb, 049ab75 = 732f592).
Code 1.1.1 and cloud gates (2026-11-28; bug fix 1ca0787 before the code 280bdd6; NOT RUN; no diagnostic statistic
computed in the cloud): tools/bbgq/lib/diag_preb.py 1.1.1 (sha256 2e9cadd9d41250b8009ca159e23fc69f5c73d44bc79dd9cca51cc8aa4a4ee102),
job gm_diag_preb_v1.py (sha256 c269fadeb486562031eec1c5c94fa1ac5c1dbd1096a0cd2c87cd9b5597d7b83d), tests/diag_preb_smoke.py
76 checks. Gates: k = 0 reproduction 24 of 24, difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-28_gm-2.2.1.txt);
truncation PASS at all 8 cut dates, 21 k = 0 and 37 feature stages (results/engine_trunc_cloud_2026-11-28_gm-2.2.1.txt);
run_tests ALL TESTS PASSED (results/run_tests_gm_2026-11-28_gm-2.2.1.txt). gm/ and engine_ref.json unchanged.

PRE-B DIAGNOSTICS RUN (2026-11-28, PC job gm_diag_preb_v1, diag_preb-1.1.1, 240 s; report
tools/bbgq/results/gm_diag_preb_v1.txt; every pin, lock and as-run check PASS; check CHECK_PREB APPROVED WITH
CORRECTIONS, must-fix M1-M3 applied before the run). OUTCOMES:
- R1 PASS (882 of 1,179 triple-months qualify, share 0.748; every contract triple 0.70-0.77) -> Strip reversion
  enters B2 with both versions.
- Card 1: R1, R2, R5 stay (C1-D1 episodes 9 / 6 / 13; no leg above 0.80 same-sign); R3 (0 condition months) and R4
  (2 episodes) -> analyst watch conditions, not in B2; R4's 2-year leg would be dropped (C1-D2).
- C2-D1 FAIL (no change to card 2 R1); C2-D2: card 2 R1 and R2 each keep 2 of 4 versions.
- Card 3: R1-R4 kept and FLAGGED (0.53-0.63 same sign as the systematic book); C3-D2 gate kept (71 months).
- C4-D1 FAIL (median ratio 1.02 < 1.25) -> analyst question only; C4-D2: card 4 R5 stays.
- Card 5: C5-D1 R1 stays (0.625), but C5-D2 FAIL (fewer than 10 breaks per class) -> card 5 R1 dropped unbuilt.
- F0 judged in B2 (10 rule layers): card 1 R1, R2, R5; card 2 R1, R2; card 3 R2, R4; card 4 R1, R3, R5. Not
  judgeable (analyst watch conditions): card 1 R3, R4; card 3 R1 (1 episode), R3; card 4 R2, R4 (1 episode each);
  card 5 R1.
Trial rows (12, family diag) appended.
## Core book v1 (registered 2026-11-27, BEFORE the Core book v1 code and run): TESTING_PROTOCOL 7.6 step 6
Registered run entry (no rule, weight, threshold, gate, cost or market change; no gm/ code change; no statistic of S1-S4,
of any Incubator test or of Core book v1 has been computed on real data, cloud or PC). The A1 panel holds Bloomberg
values and exists only on the PC, so every statistic is computed by one PC job (tools/bbgq/jobs/gm_core_v1.py, library
tools/bbgq/lib/core_v1.py). The builder has read the A2 and diagnostics reports (repo files the job pins); no choice
below reads them: each is closed from the registered text, with the reason given.
1. The registered text. 7.6 step 6: "Core book v1. For each Core part of an existing pod (7.2: Trend; Carry currencies
   v2 + energy; Value equities), on the final Batch A design run (k = 1, 1975-01 to 2010-12): S1 placebo passes (7.7 T3);
   S2 its net mean return at twice the costs is above 0; S3 tail test 5 on the Core book with and without the part
   (both rescaled as 7.7 T4); S4 an independent rebuild from the spec alone matches within 15% (WORKFLOW 4.5: design net
   Sharpe and annualised mean each within 15% relative). Departure from WORKFLOW s5 ("Decisive, all four"): test 1 is not
   decisive for these parts. Reported, not decisive: leave-one-out alpha of the part on the other Core parts with its
   bootstrap p. ... A part that passes S1-S4, with a free live source for every input, is Core. Core book v1 = the Core
   parts at equal risk as defined in 7.4 E9, 10% target, the engine's caps. Every other part of an existing pod
   (Economic trend; Carry currencies v1 and bonds; Value bonds and currencies) and any Core part that fails S1-S4 takes
   the Incubator rule (7.7) against Core book v1: pass = Incubator (shadow), fail = Shelved. If no Core part passes, Core
   book v1 is empty: B tests read alpha against a zero book (the pod's own mean), and there is no holdout run (BASE
   continues, labelled "no Core book")." 7.7 T3, T4, Window, Held size, Incubator (quoted in gm-2.1.0 item 5 and 7.7);
   test 5 (section 2): "Maximum drawdown and worst month on the window (both books at the same vol target) | max fall not
   worse by more than 2 points and worst month not worse by more than 1 point"; 7.8 item 1: family "book" = "a change
   that could alter the book: A2, A3, Core book v1".
2. Book and data (closed by "A3: empty" item 2): the final Batch A book = the A2-final book A1_INCUMBENT
   gm-2.0.4-candidate-x1 (config 77374d7bef), engine gm-2.2.1, A1 PANEL ID e7f98d4439fccf91f3451bc4b9e78079e3bc2cc2452931363b28520460b6cb43,
   design months 1975-01..2010-12, every loader cut at 2010-12-31 and the holding cut of 7.3 item 5. Timing k = 1 for
   every decisive line (gm.execution.run_k1); k = 0 and the one-month delay are reported for Core book v1 only (7.3
   item 1).
3. Parts and masks (7.2 item 5; 7.4 E9; gm-2.1.0 closed item 5; gm/config.py CORE_PARTS and SHADOW_PARTS, unchanged):
   Core candidates (three parts): trend = [(trend, *, *)]; carry = [(carry, FX, 2), (carry, CM, 1), (carry, CM, 2)];
   value = [(value, EQ, *)]. Shadow parts (three): econ = [(econ, *, *)]; carry shadow = [(carry, FX, 1), (carry, FI,
   *)]; value shadow = [(value, FI, *), (value, FX, *)]. Readings: Carry's CM leg is energy only (the four EIA markets
   cm_wti, cm_natgas, cm_heatoil, cm_gasoline are the only CM markets with a carry value on free data, SPEC_Carry s3 and
   s4; E13 adjusts natgas and gasoline); Carry is always split into v1 (sign) and v2 (rank) for masks (gm-2.1.0 closed
   item 5), so "currencies v2" exists without a grid; the A2-final book has no grid (A2 FAIL), so Trend and Value hold
   one version each and "Value equities (both versions)" is version 1 as held (v2's equity leg is "equities as v1",
   SPEC_Value s3). "Carry currencies v2 + energy" is ONE part, as 7.6 step 6 lists it and CORE_PARTS holds it (n = 3);
   its two legs alone are reported only.
4. Closed here (simplest reading of the registered text; none from results):
   a. A part's test return ("Held size", 7.7: "its block at the book's 10% target with the engine's caps") = the part
      alone as a one-part equal-risk book of E9 (its masked blocks, block scalers, part scaler, the 10% book scaler, the
      per-market and gross caps, costs at cost multiple 1), at k = 1. Window (7.7): the months 1975-01..2010-12 with a
      net return of the part alone; fewer than 120 = "insufficient data": not tested, not Core, status "insufficient
      data" (7.7 Window: "not tested").
   b. S1 = 7.7 T3 on the part alone: 1,000 date maps (gm.stats.placebo_perms: the window's months in 12-month blocks
      from its first month, the last part-block kept, numpy default_rng(20261101)); for each, the score / rank arrays of
      all markets moved jointly inside the window (gm.book.placebo_net_fn, runner gm.execution.run_k1 with the NYSE
      days, the part's mask; only the part's components enter a one-part book), re-sized with each month's own
      volatility, scalers and caps, same costs; Sharpe on the window; p = share of placebos with net Sharpe >= the
      part's (gm.stats.placebo_runs); pass p < 0.05.
   c. S2 = the mean monthly net return of the part alone at cost multiple 2 over its window > 0 (point estimate).
   d. S3: "the Core book" = the candidate Core book of item 3 (all three Core candidates at equal risk, E9, n = 3);
      "without the part" = the equal-risk E9 book of the other two candidates (n = 2). All three parts are judged on S1-S4
      side by side against this one candidate book, not in sequence (no order exists in the registered text, and an
      order would be a choice). "Both rescaled as 7.7 T4": each book as run, because its own book scaler is T4's
      convention (10% target, trailing 36-month realised volatility, lagged one month; gm-2.1.0 closed item 6: "the
      Core book is taken as run (its own book scaler is the same convention)"). Test 5 = gm.stats.tail_test(without,
      with) on their common months in 1975-01..2010-12: the book with the part has a maximum fall not worse by more
      than 2 points and a worst month not worse by more than 1 point.
   e. S4: the rebuild is tools/bbgq/lib/rebuild_s4.py, written by a separate agent from the specs and the registered
      texts alone, to the interface docs/research/batches/S4_INTERFACE.md (written before this entry; the builder of
      core_v1 does not read that file). Decisive keys trend, carry, value_eq (the three parts of item 3); carry_fx_v2 and
      carry_energy reported. Engine figure = item 4a's series. Statistic over 1975-01..2010-12, each series over its
      own months with a net return (A2's convention): annualised net Sharpe (gm.stats.sharpe) and annualised mean (12 x
      monthly mean). Pass = |rebuild - engine| / |engine| <= 0.15 for both. The rebuild's sha256 is registered in the
      job (REBUILD_SHA) by a dated line under this entry before the job is queued; the job STOPs (before any statistic)
      if the file is missing or differs, if its source imports gm, gm_engine, a1_panel, a2_batch, diag_a2, core_v1,
      bbgdata or bbg_panel, if it raises, or if an output breaks the interface's section 3 (a broken rebuild is not a
      failed part).
   f. "A free live source for every input": live runs read the free panel (A1 rule, 7.6 step 2: a Bloomberg series
      "may only extend a market's free history backwards ... (live runs on the free source, rule 7)"), so the inputs a
      live run of a part reads are the free panel's. Check per part: every market the part alone holds at the last
      design decision (month-end 2010-12, non-zero position) has, on the FREE panel, a monthly return at 2010-12 and,
      for carry and value, its measure at 2010-12 (free C or V); and the A1 extension-only check passed (already a STOP
      condition). Pass = no held market lacks one. The markets and any missing input are printed (ids only). Recorded
      with it, not changing the check: the GB and euro-area 3-month rates end 2026-01 and are carried 12 months; 7.10
      item 2 requires a registered free replacement before 2027-01 (else fx_gbp, fx_eur, bd_gb_10y, st_gb_5y, bd_de_10y,
      st_de_2y lose their excess return live); the specs' rule 7 lines (SPEC_Trend s8, SPEC_Carry s8, SPEC_Value s8:
      "every input has a free live source") govern sources (7.1 item 2); MSCI country indexes are a manual free
      download (gm/panel.py:203).
   g. Verdict of a Core candidate: Core = S1, S2, S3 and S4 pass and item 4f passes. Core book v1 = the parts that are
      Core, at equal risk (E9 with n = their number), 10% target, the engine's caps and costs, k = 1; if all three are
      Core it is the candidate book of item 4d.
   h. Leave-one-out alpha (reported, never decisive): gm.stats.alpha_boot(part alone, the item 4d "without" book) on
      their common window months (10,000 resamples, mean block 6, seed 20261101): alpha x 12 (%/yr) and p.
   i. Incubator rule (7.7: "not Core, and alpha of T1 above 0 at single costs (point estimate), T3 and T4 pass") for
      the three shadow parts and for every Core candidate that is not Core, against Core book v1: T1 = alpha_boot(part
      alone, Core book v1 net) on common window months, alpha > 0 decides, raw p reported (outside any Holm count: no
      Holm here); T3 = item 4b (a failed Core candidate reuses its S1 result); T4 = gm.stats.t4_tail(Core book v1 net,
      part net) (Core book v1 + the part at lambda 0.5, rescaled to 10%, against Core book v1 alone). Pass = Incubator
      (shadow), fail = Shelved; fewer than 120 common months = "insufficient data". T2 (alpha at twice the costs) is
      printed, not decisive (it is not in the Incubator rule). F0 does not apply (parts, not rule layers).
   j. Empty branch: no Core candidate is Core -> "CORE BOOK V1 EMPTY". Then T1 reads alpha against a zero book (the
      part's own mean; gm.stats.alpha_boot with a zero series: beta 0, alpha = mean), as the registered text says for B
      tests; T4 is printed "not applicable" and does not block (test 5 compares two books "at the same vol target", and a
      zero book has no volatility to rescale; the registered text names only the alpha adaptation); the job prints that
      there is no holdout run and that BASE continues labelled "no Core book".
   k. Reported for Core book v1 (7.7 reported list, the lines that apply to a book; 7.3 item 2; 7.8): at k = 1, k = 0
      and the one-month delay, cost multiples 1 and 2: months, net Sharpe, mean, volatility, maximum drawdown, skew,
      Lo-adjusted Sharpe for 1975-2010, 1975-89 and 1990-2010; the k = 1 flagged share 1975-2010 and by year; P4 with
      the S&P 500 alone (M1 outcome), 1978-01..2010-12; the selection inflation of 7.8 item 2 from the book / pod rows
      of the trial log as shipped (printed beside, never subtracted); the tuned-knob counts of 7.8 item 4 as
      registered. Each part alone (Core candidates and shadow parts): net Sharpe and mean, 1975-2010 and eras.
5. Printing: Sharpe ratios, means, alphas, p-values, shares and drawdowns only over at least 60 months; a group with
   fewer months is printed as its count and sign; worst-month levels are not printed (test 5 is printed as its two
   margins in points and pass / fail; maximum drawdown levels are printed); gates as PASS / FAIL; ids and counts.
6. Trial count (7.8 item 1): ONE gm/trials.csv row, family "book", for Core book v1 at k = 1 on the A1 panel (config
   hash = cfg_hash of A1_INCUMBENT with the key "core_parts" = the sorted list of Core parts; sr_9010, t_9010,
   maxdd_9010, sr_7589, turnover as gm/trials.py; note: panel id, LOCK_v2, engine, parent 77374d7bef, the verdict of
   every part), written by the coordinator from the job's TRIAL ROW line. If Core book v1 is empty the row has no
   Sharpe columns (as a diag row). S1-S4, the placebos, the Incubator tests and the part-alone runs are report lines of
   this one trial, not trials (none can be adopted into the book except through this row).
7. Job (tools/bbgq/jobs/gm_core_v1.py on the PC; the gm_diag_v1 pattern): STOP before any Bloomberg value is read
   unless the gm .py files equal engine_ref.json's code block; sha256(lib\engine_ref.json) = cebd4932e8643f14c541258abe68809a4e3c119f0c384beaa3d656b44c955e39;
   config.ENGINE_VERSION = gm-2.2.1 and the config hashes BASE f1d682c384, CANDIDATE 438a092b53, A1_INCUMBENT
   77374d7bef, A2_CHALLENGER 1faa343535; core_v1.py, diag_a2.py, a2_batch.py, a1_panel.py, gm_engine.py, bbg_panel.py,
   bbgdata.py have the sha256 registered in the job, and rebuild_s4.py REBUILD_SHA (item 4e); the book / pod rows of
   lib\gm\trials.csv have the digest 676b7b0f157cc6cc3e14f4e82754d5ad4c80bc61e3e9e5aa7c26596c6403e5ed, N = 40;
   local\results\gm_a2_v1.txt gives the A2 facts as in "Diagnostics after A2" item 9; local\results\gm_diag_v1.txt has
   "DIAG JOB DONE" and a DIAG SUMMARY line with "D1: candidate half blocked", "D2: closed" and "D3: closed" (A3 empty);
   the store's lock id is LOCK_v2; the free inputs match the reference; the free arm matches engine_ref.json. Then it
   rebuilds the A1 panel, asserts extension-only and the registered id, compares the rebuild with
   work\a1\a1_panel_e7f98d4439fc.pkl when present (STOP on any difference) and writes nothing to work\ (beyond the free
   inputs manifest refresh noted at the diagnostics, W3). It runs and validates the rebuild before any statistic is
   printed, then checks the A2-final book as run against the A2 report (diag_a2.as_run, STOP on a difference), then
   prints S1-S4, the live-source check, the verdicts, Core book v1, the Incubator tests, the reported lines and the
   TRIAL ROW.
8. Cloud: no statistic of S1-S4, of an Incubator test or of Core book v1 is computed on the free or the A1 panel. Cloud
   work = the code, mock-store and synthetic-panel tests (tests/core_v1_smoke.py in tests/run_tests.py, with the stub
   rebuild tests/data/rebuild_s4_stub.py), the engine gates (k = 0 reproduction 24 of 24, truncation 8 of 8; gm/ is
   unchanged, so engine_ref.json is unchanged) and identity plumbing on the free panel that prints differences, ids and
   PASS / FAIL only (the Core and shadow masks partition each pod's components; the identity date map reproduces the
   part-alone series exactly; the interface inputs build with the documented keys and shapes).
9. After the run (an "outcomes" paragraph under this entry): the verdict of each part; Core book v1's parts and config
   hash (the B1 / B2 test-1 book, 7.1 F9, and the book of step 11); each shadow part's status (Incubator or Shelved).
   Nothing in the specs, the register or 7.x changes from this run except those status words.

Code and cloud gates (2026-11-27; entry 28f14a6 before the code 9aa8527; no statistic of S1-S4, of an Incubator test or
of Core book v1 computed in the cloud): tools/bbgq/lib/core_v1.py 1.0.0 (sha256
817380e8e9e7ed49f4f2a4ec2495b3e4ec154c186104dd99b07eab06738f1423), PC job tools/bbgq/jobs/gm_core_v1.py (sha256 in
docs/research/batches/CORE_V1_BUILD_2026-11-27.md; it changes once REBUILD_SHA is set), stub tests/data/rebuild_s4_stub.py
(tests only), tests/core_v1_smoke.py (70 checks, in tests/run_tests.py), cloud script tools/bbgq/core_plumbing.py. gm/
unchanged, so engine_ref.json is unchanged. Gates: k = 0 reproduction 24 of 24, difference 0
(tools/bbgq/results/engine_repro_cloud_2026-11-27f_gm-2.2.1.txt); truncation PASS at all 8 cut dates, 21 k = 0 and 37
feature stages (results/engine_trunc_cloud_2026-11-27f_gm-2.2.1.txt); run_tests ALL TESTS PASSED
(results/run_tests_gm_2026-11-27g_gm-2.2.1.txt); free-panel identities PASS (results/core_plumbing_cloud_2026-11-27.txt:
masks partition each pod, identity date map = each part alone, interface inputs as documented, live check runs).
Closed while coding (no rule change): the job runs the rebuild on the interface inputs (A1 panel, cut at 2010-12-31)
and validates it before the as-run check and any statistic; the S3 "without" books and the candidate Core book are run
once and reused by S3 and the leave-one-out alpha; a candidate with fewer than 120 window months is "insufficient data"
and is not sent to the Incubator rule (7.7 Window: "not tested").
S4 rebuild: written by the separate agent and committed by it (1204233, rebuild_s4 1.0.0, sha256
3febdce707c9706d43d189c64f0700705a3b5b1bd2ee912e8fe430be1dac8ebf as committed; the core_v1 builder neither read nor
edited it). REBUILD_SHA is NOT set: item 4e's dated registration line is the coordinator's after accepting the
rebuild. NOT RUN: queue in docs/research/batches/CORE_V1_BUILD_2026-11-27.md.

Corrections after the independent check (CHECK_CORE, APPROVED WITH CORRECTIONS, 2026-11-27; registered BEFORE the
core_v1-1.1.0 code and BEFORE any run; the items above are not rewritten; none chosen from a result; the coordinator's
decision on M2 is option A):
- M2 (S4 scope = the full spec, option A). TESTING_PROTOCOL 7.6 step 6 asks for "an independent rebuild from the spec
  alone" (WORKFLOW 4.5: "of each Core pod from its written spec alone"). Interface v1 handed the rebuild the engine's
  carry measure C, value measure V and volatility estimate, which narrowed the registered test. That narrowing is
  WITHDRAWN (so no 7.12 sub-section is needed): S4 also rebuilds the carry measure (SPEC_Carry s3 steps 2-3 and the X1 /
  E13 text), the value measure (SPEC_Value s3 item 1 with E4) and the hybrid volatility model (SPEC_Trend s3 step 4)
  from the spec text. The rebuild receives RAW month-end and daily inputs only, before any engine signal or volatility
  code: docs/research/batches/S4_INTERFACE.md version 2 (v1 kept in the file's git history, commit 28f14a6). Item 4e is
  amended accordingly; its decisive keys, statistic and 15% band are unchanged. The job checks, before any statistic,
  that the raw inputs reproduce the engine's measures exactly (carry of the currencies and energy markets, the equity
  dividend yields; a packaging check, max abs difference and missing pattern, nothing else printed) and STOPs if not,
  or if A1 admitted a dividend-yield extension (interface v2 has no form for one; none was admitted).
- M1 (the rank weights must not be clipped): fixed by the separate rebuild agent in rebuild_s4 (1.0.1 or later), from
  the spec text, together with interface v2. The core_v1 builder does not touch rebuild_s4.py.
- M3: REBUILD_SHA is set only after the corrected rebuild (M1 and interface v2) is accepted, by the dated item-4e line
  under this entry in the same commit; rebuild_s4 1.0.0 (3febdce7...) is not registered.
- Item 4e REGISTERED (2026-11-27, coordinator, before the Core book v1 run): rebuild_s4 1.1.0 (commit 4a5d5b6, written
  by the separate rebuild agent from the specs alone; readings N1-N25 in docs/research/batches/S4_REBUILD_NOTES.md)
  ACCEPTED after the independent re-check (CHECK_CORE 'Re-check': APPROVED; synthetic self-test 85/85; core_plumbing
  --rebuild PASS, no statistic). REBUILD_SHA = 4f191fea1dfac0ae4f67ddd3974c92dd79969f6fa5414ef107de70d5315ed17d.
  Re-check note R1: two readings in S4_INTERFACE v2 were written by the core_v1 builder with sight of the engine,
  like N2: "the 12-month sums need all 12 months (US too)" and "the model uses D's values as given" (bond and note
  price returns as the daily vol input); S4 does not test these two points independently (effect tiny).
- S1 / N2 gap rule, a dated clarification of SPEC_Trend s3 (2026-11-27, mirrored there as an amendment): "Gap rule (N2),
  clarifying "gaps as 0 where data exist" and step 2's "no value if lvl(t-h) is missing": the level lvl of a market
  exists at every month-end from its first month with a monthly excess return onward, including later months without
  a return (interior gaps); a gap month adds a return of 0, so lvl(t) = lvl(t-1) there, and the score at and after a gap
  month is computed from that level like any other month; lvl is missing only before the market's first return." It
  states the rule as the engine's registered design implements it (for the record only: gm/book.py:71 trend_signal,
  `lvl = (1 + X.fillna(0)).cumprod().where(X.notna().cummax())`, and book.py:165 _trend_version, sign shape). It was
  written with sight of the engine code, so S4 does not test this one point independently. No engine behaviour
  changes.
- C1: every Core candidate that is not Core goes to the Incubator rule, including one with "insufficient data"; such a
  part prints "insufficient data" there (its common months with Core book v1 are also fewer than 120), the same outcome
  as before, now as item 4i writes it.
- C2: the k = 1 flagged share by year (item 4k) is coverage metadata, not a return statistic; it is printed by year as
  item 4k registers, outside item 5's 60-month rule (which governs return statistics).
- C4: the job sets sys.dont_write_bytecode, so importing the lib modules writes no __pycache__ (nothing is written to
  lib\ or work\).
- Not applied here (can wait, CHECK_CORE): C3 (the import scan reads import statements; the sha pin covers the rest),
  C5 (agent and run ids go into the notes of later steps), C6 (the rebuild notes' check count, the rebuild agent's
  file), C7 (Core book v1's two test-5 margins against the candidate book, for the outcomes paragraph), C8 (stated).
Code 1.1.0 (2026-11-27, commit 57cc241; corrections e18bc33 before it): tools/bbgq/lib/core_v1.py 1.1.0 (sha256
ee01320501fd1ec1f1fcc8b89dca91000e7644f728ed67cbb9e4ac674b04549e; replaces 1.0.0 817380e8...), job gm_core_v1.py
(sha256 80ff15f25f2ce1a6de33057208b66dc608b03a9cd0feb2f9df23e9a20127220d with REBUILD_SHA unset), stub 0.0.2,
tests/core_v1_smoke.py 75 checks. Gates: run_tests ALL TESTS PASSED (tools/bbgq/results/run_tests_gm_2026-11-27h_gm-2.2.1.txt);
free-panel identities PASS (results/core_plumbing_cloud_2026-11-27b.txt: the raw inputs reproduce the engine's
currency carry, energy carry before E13 and equity value with E4 exactly, difference 0); gm/ unchanged, so the k = 0
reproduction (24 of 24) and truncation (8 of 8) results stand. Closed while coding (no rule change): the raw check
compares on the design grid with tolerance 1e-12 and the missing pattern; the A1 block-2 contract extension is applied
to the raw EIA contracts by the same steps as a1_panel.build (its result is what the raw check compares). NOT RUN.

CORE BOOK V1 RUN (2026-11-27, PC job gm_core_v1, 4476 s; report tools/bbgq/results/gm_core_v1.txt; every pin, raw check,
A1 panel id and as-run check PASS): CORE BOOK V1 EMPTY. Per candidate (k = 1, 1975-2010, net):
- trend: S1 PASS (placebo share 0.000), S2 PASS (10.37 %/yr at 2x costs), S3 FAIL (with vs without: max fall 12.1 pts
  BETTER, -21.2% vs -33.3%, but worst month 1.2 pts worse > the 1-pt margin), S4 PASS (rebuild Sharpe 1.21 vs 1.19,
  relative 0.016 / 0.005, corr 0.99), live PASS -> NOT CORE.
- carry (FX v2 + energy): S1 PASS, S2 PASS (5.19), S3 FAIL (max fall 4.0 pts worse, worst month 3.3 pts worse), S4 PASS
  (0.008 / 0.012, corr 1.00), live PASS -> NOT CORE.
- value (EQ): S1 FAIL (placebo share 0.462), S2 FAIL (-0.13), S3 FAIL, S4 FAIL (relative 2.36: both Sharpes ~0, 0.01 vs
  -0.01; corr 1.00), live PASS -> NOT CORE.
The S3 'with' book is the equal-risk book of all three candidates (closed choice: judged together, the checker found it
faithful to the text, which gives no order); value, which fails S1/S2/S4, is in every 'with' book. This reading was
registered before the run and is not changed after it.
Consequences, as registered (7.6 step 6): B tests read alpha against a zero book (the pod's own mean); there is NO
holdout run; BASE continues, labelled "no Core book". Incubator rule (against the empty book; T4 not applicable):
INCUBATOR trend, carry, econ, carry_shadow (FX v1 + bonds), value_shadow (bonds + currencies, T1 raw p 0.26 -> PASS by the
registered 'alpha > 0' reading); SHELVED value (EQ; T3 placebo share 0.462). S4 note: the independent rebuild matched
the engine within 2% on trend and carry and within 5% on the reported legs, so the existing book's rules are
reproducible from the specs. Trial row (book, core_parts []) appended.
## A3: empty (registered 2026-11-27, after the diagnostics run and BEFORE Core book v1): TESTING_PROTOCOL 7.6 step 5
Record entry (no rule, weight, threshold, cost, market or code change; nothing is run; no trial row).
1. The registered text. 7.6 step 5: "Batch A3, items opened by diagnostics only (charter s5; register B9): breadth (D1,
   alternative commodities and T10 strip markets that qualify), no-trade buffer (D2), faster book scaler (D3). Each is
   tested alone against the A2-final book by 7.7 H1-H4 with its own target decisive (H4). An item whose preconditions
   (locked history with the 2011+ seal; a registered live source for T09/T10 markets) are not met when A3 starts is not
   run; it may be registered with B1 or B2 before that batch starts, else it waits for the live path (WORKFLOW s6)."
   REGISTRATION_3.4 part (c) item 5: "Before A3, one entry per opened item: the D2 buffer, the D3 scaler, the D1 breadth
   markets (with E12 for any T10 strip market)".
2. What the diagnostics opened (the "DIAGNOSTICS RUN" paragraph of "Diagnostics after A2", job gm_diag_v1, report
   tools/bbgq/results/gm_diag_v1.txt): D2 closed -> no no-trade buffer item; D3 closed -> no faster book scaler item; D1
   candidate half not run (blocked, that entry's item 6a) -> no breadth item. So no A3 item is opened and no part (c)
   item 5 entry exists. A3 is empty: nothing is tested, no Holm or hygiene slot is used, no gm/trials.csv row is written,
   and the A2-final book (A1_INCUMBENT gm-2.0.4-candidate-x1, config 77374d7bef, engine gm-2.2.1, A1 panel e7f98d44...)
   is the final Batch A book that 7.6 step 6 reads ("on the final Batch A design run").
3. The D1 breadth item is not run because its preconditions are unmet when A3 starts (7.6 step 5, quoted above):
   T09 (alternative commodities): no registered data entry names a T09 series, E1 keeps the Bloomberg alternative
   columns off, and no T09 market has a registered live source; T10 (strip markets other than the dollar): 7.5 D1's
   extension admits a strip "only with eight contracts locked and a registered live source", LSEG lock v5 has
   eight-contract strips only for ED (the dollar, excluded) and FEI (euro, 1999-2010), and LSEG LIVE_START is not set
   (data entry "LSEG registered as a source for history" item 6), so no T10 market has a registered live source.
4. How it may come back (the registered text, nothing added): "it may be registered with B1 or B2 before that batch
   starts, else it waits for the live path (WORKFLOW s6)". Read exactly, a breadth market can return only if, before
   B1 (or B2) starts, in this order: (a) its preconditions are met (T09: a data entry naming the series, a locked history
   with the 2011+ seal and a registered live source; T10: eight contracts locked with the seal, a registered live source,
   i.e. LSEG LIVE_START set by its own data entry, and E12 coded for that market under its own entry); (b) D1's candidate
   half runs for it as registered in "Diagnostics after A2" item 6a and 7.5 D1 (zero slot, design months, gate "both
   averaged shares < 1/2, >= 120 months before 2011, costed at 8 bp"), logged as a "diag" row; (c) a market that passes
   the gate gets its own entry (REGISTRATION_3.4 part (c) item 5) registered with B1 or B2 before that batch starts,
   tested by 7.6 step 5's rule (alone against the A2-final book, 7.7 H1-H4, H4 = breadth target "lower first-factor share
   of Trend's variance", baseline 0.20 from the D1 structural half). Because Trend is a Core part, that entry must also
   say, before its run, how an admitted market enters Core book v1. If (a)-(c) are not all done before B2 starts, the
   item waits for the live path. Nothing here opens, schedules or prefers any of this; B1 / B2 do not wait for it.
5. Trial count: none (no run). The book / pod rows of gm/trials.csv are unchanged (digest 676b7b0f..., 40 rows).

## Diagnostics after A2 (registered 2026-11-27, BEFORE the diagnostics code and run): TESTING_PROTOCOL 7.6 step 4, 7.5 order item 2
Registered run entry (no rule, weight, threshold, gate, cost or market changes; no gm/ code change; no statistic of any
diagnostic below has been computed on real data, cloud or PC). The A1 panel holds Bloomberg values and exists only on
the PC, so every diagnostic is computed by one PC job (tools/bbgq/jobs/gm_diag_v1.py, library tools/bbgq/lib/diag_a2.py).
1. The registered text. 7.6 step 4: "The diagnostic pass of 7.5 order item 2 on the A2-final book." 7.5 order item 2:
   "After A2: D1 (its candidate half only where a locked history exists), D2, D3, D4, D5, D6, X2, M1, S1." 7.5: "No
   diagnostic adopts anything or uses a Holm slot (charter s5). Each is logged as a design-data run (7.8)"; "Every
   diagnostic reads positions, signals or its registered outcome only; none reads a sealed day after its fix." Gates:
   the 7.5 table (rows D1-D6, X2, M1, S1, with the 3.4 fixes: D1 extension to T10, D3 state months end at 2009-12, D4 one
   shared bad-state set and one crisis table, D5 overlap printed, X2 90% interval reported, M1 gate kept, S1 five-state
   table, Fung-Hsieh part only with a locked factor file), CHARTER_1.2 s5 (computations), THESIS_1.3_xs s5 (X2),
   THESIS_1.3_method s7 (M1). A2 entry item 5: the specs' falsifier lines other than the splits A2 reported "are read on
   the A2-final book ... with the 7.5 order item 2 diagnostics, family 'diag'; X2 and D4 supply their inputs".
2. Book (closed by the A2 RUN paragraph: "A2-final book = the incumbent, unchanged"): A1_INCUMBENT
   gm-2.0.4-candidate-x1, config 77374d7bef, old code path, no grid, CANDIDATE shares 45 / 15 / 25 / 15, engine
   gm-2.2.1, A1 PANEL ID e7f98d4439fccf91f3451bc4b9e78079e3bc2cc2452931363b28520460b6cb43, design months 1975-01..2010-12,
   every loader cut at 2010-12-31 and the holding cut of 7.3 item 5. Timing: every return a diagnostic reads is the
   k = 1 return (7.3 item 1, decisive timing; gm.execution.run_k1); positions are book.run's (identical at k = 0 and
   k = 1). Only D5, whose subject is timing, also prints the k = 0 path beside.
3. In this pass: D1 structural half, D2, D3, D4, D5, D6, X2, M1, S1 (equity-state part) and the falsifier lines of
   SPEC_Trend, SPEC_Carry, SPEC_Value and SPEC_Economic_trend s10. Not in this pass: X1 (done, order item 1); R1,
   C1-D1, C1-D2, C2-D1, C2-D2, C3-D1, C3-D2, C4-D1, C4-D2, C5-D1, C5-D2, F0 (order item 3: after Core book v1, before B2;
   their registered cuts stay: R1 month-ends to 2010-11, C4-D1 last state month 2010-06, C5-D2 breaks to 2008-12);
   blocked parts in item 6.
4. Closed here (the simplest reading of the registered text; none chosen from results):
   D1 a. Trend profit and loss of market m in month t at equal risk = clip(score(t-1), -1, 1) x 0.40 / vol(t-1) x R1(t)
      (book.py trend_signal and the line w x 0.40 / vol), score = book.trend_signal of the A2-final config (sign,
      1 / 3 / 12 months), vol = gm.vol.estimate (hybrid), R1 = the k = 1 return; before costs, class division and scalers.
      b. Markets: the book's Trend class-block markets except cm_aqr_ew (7.1 item 3: "61 markets ... plus cm_aqr_ew"),
      i.e. the 61 distinct markets.
      c. Windows: every trailing 60-month window ending 1979-12 .. 2010-12 (373 windows inside 1975-01..2010-12); in each,
      the markets with a P&L in all 60 months and non-zero variance; a window needs at least 3 markets.
      d. Principal components = eigen-decomposition of the window's correlation matrix (equal risk: each stream
      standardised); first-factor share = largest eigenvalue / number of markets; loading = eigenvector x
      sqrt(eigenvalue) (the market's correlation with the factor), signed so the loadings sum to >= 0; class mean
      loading = mean over the class's markets in the window. Each averaged over windows with equal weight (a class over
      the windows in which it has a market).
      e. Pod Sharpe over mean market Sharpe: per window, the Sharpe of the Trend pod alone (one-part equal-risk book of
      gm-2.1.0 E9, mask (trend, *, *), k = 1) BEFORE costs (its gross return, since the market streams are before costs)
      over the mean of the window's market Sharpe ratios; windows where that mean is <= 0 or the pod lacks a month are
      skipped and counted; averaged over the rest.
      f. This half has no gate (the registered gate is on candidates); reported only. Candidate half: item 6.
   D2 a. The book's positions are rebuilt from their intermediates (unscaled family-class positions p, volatility vol,
      block scalers k, book scaler s, per-market caps, gross cap; book.py run / _finish, old path); the rebuild must
      equal book.run's "pos" (max absolute difference <= 1e-12, printed; if not, D2 prints FAIL and is not gated).
      b. "Volatilities and all scalers held at last month's values": the position at t is built from the scores at t
      (q = p x vol = w x 0.40 / n, the volatility-free part of each family-class term) with vol(t-1), k(t-1) and s(t-1);
      the per-market cap, a function of vol, from vol(t-1); the gross cap is applied to the result (caps are rules,
      not scalers). "Scores held" (reported): q(t-1) with vol(t), k(t), s(t) and the caps at t.
      c. Turnover = sum over markets of |position(t) - actual position(t-1)| (book.py turnover). Market-months in which a
      held input is missing (a market's first month with a volatility, a block scaler's warm-up, the book scaler's
      warm-up) are left out of both the numerator and the denominator.
      d. Gate statistic per era (trade months 1975-89, 1990-2010): 1 - (turnover with volatilities and scalers held) /
      (actual turnover), sums over the era's market-months. Reported: the scores-held share = (turnover with scores
      held) / (actual turnover).
      e. Cost drag per market (reported): mean yearly cost in basis points of capital (trades x one-way cost + roll
      charge + EM borrow, book.py at cost multiple 1) over the design months with a position.
   D3 a. r = the A2-final book's net k = 1 return; forward volatility FV(t) = standard deviation (ddof 1) of r over
      t+1..t+12 x sqrt(12), all 12 months present; state months from the first month with a state and an FV to 2009-12
      (7.5 fix), so no forward window passes 2010-12.
      b. Split (a), named state = trailing 12-month Pearson correlation of eq_us_spx and bd_us_10y monthly excess
      returns (A1 panel, months t-11..t, all 12 present) above 0 (the premise MT194-C16-3, "positive correlation which
      means ... you have more risk on", CHARTER_1.2_check table D3); other = the rest.
      c. Split (b), named state = mean over Trend's book markets with a score at t of |trend score| (book.py:72,
      score as D1) at or above its 90th percentile over the state months (numpy linear); other = the rest.
      d. Difference = mean FV in the named state - mean FV in the other state months. One-sided 90% lower bound =
      difference - 90th percentile of (bootstrap difference - difference); stationary bootstrap of the state months
      (state and FV resampled together, gm.stats._stationary_idx), mean block 12, 10,000 resamples, seed 20261101.
      Per split: open if difference >= 0.02 and bound > 0. Either split open -> the A3 faster book scaler item.
   D4 a. State at month-end t, S&P base: compounded excess-return index of eq_us_spx (A1 panel R); fall = 1 - index(t) /
      max(index over t-23..t); age = months since that maximum. Reported beside: the same states on the four-market
      average of protocol.py:200 (equal-weight mean of the monthly returns of eq_us_spx, eq_eu_stoxx50, eq_jp_nikkei,
      eq_gb_ftse that exist that month).
      b. Five states (also S1's "five-state equity table"): fall < 5% (no age split); 5% <= fall <= 15% with age <= 2
      ("young") and age > 2; fall > 15% with age <= 2 and age > 2.
      c. Return of a pod in month t = its family contribution at k = 1 before costs (held family position x k = 1
      return, a2_batch.contrib_fam, the A2 convention); mean per state; a state with fewer than 6 months is reported,
      not used (it cannot open a gate).
      d. Gates (S&P base): Trend's mean < 0 in the 5-15% young state and > 0 in the two > 15% states pooled -> SPEC_Trend
      s10 line "young, shallow equity fall"; Carry's summed contribution < 0 in both the "1998 LTCM" (1998-08..10) and
      the "2008 Lehman" (2008-09..12) windows -> SPEC_Carry s11 stop state "funding break".
      e. Crisis table (one shared bad-state set, 7.5 fix): bad months = the six config.py STRESS_WINDOWS that end by
      2010-12 together with the months whose eq_us_spx return is at or below its 20th percentile over 1975-01..2010-12
      (numpy linear); per pod and per Carry leg (FX, FI, CM): mean contribution in bad and in other months; per stress
      window and pod: the summed contribution.
      f. S1: the five-state table for all four pods on both bases; reported only.
   D5 a. Economic trend alone = one-part equal-risk book (E9, mask (econ, *, *)), net, at k = 1, with config key
      delay_months d = 0, 1, 3, 6, 12 (book.py _finish: positions earn 1 + d months after the decision); each Sharpe over
      its own months in 1975-01..2010-12 (A2's convention). Gate as written: Sharpe(d = 3) < 0.5 x Sharpe(d = 0) ->
      claim "slow reaction" (falsifier "no fading with delay"); else "a lasting macro state". Reported beside: the same
      five on the k = 0 path, and the caution of charter JP8 (at 3 months' delay 9 of the 12 months of the 12-month
      inputs overlap).
   D6 a. Per calendar year 1975-2010 and market of D1: the year's annualised Sharpe of D1's P&L and of the market's
      k = 1 return R1 (12 monthly values each, both with non-zero variance; else that market-year is out).
      b. Year level: y = mean over markets of the trend Sharpe, x = mean over markets of |market Sharpe|; years with at
      least 3 markets.
      c. Per era (1975-89, 1990-2010) least squares of y on x with intercept; Newey-West slope standard error, 2 lags,
      Bartlett weights (as gm.stats.nw_alpha_t); z = (slope 1990-2010 - slope 1975-89) / sqrt(se1^2 + se2^2) (eras
      independent). Gate: |z| < 2 -> "trend return per unit of market move, against the design slope" registered as
      Trend's breakdown check (SPEC_Trend s11); else dropped.
   X2 a. Legs EQ, FI, FX of Value as held in the A2-final book (fam_pos value; the book has version 1 only, so the
      averaged position is version 1's).
      b. Income of market m in month t = held position(t-1) x C_m(t-1) / 12, C = gm.signals.carry_values of the A1 panel,
      raw (equities: 12-month dividend yield at lag 0 minus the local 3-month rate; bonds: yield minus 3-month rate;
      currencies: rate gap to the dollar; E13 touches only natgas and gasoline); total = held position(t-1) x R1(t);
      price = total - income; over market-months with a position, a carry value and a return; the covered share of the
      leg's gross position is printed.
      c. Gate per leg: mean over the months with a covered position of the monthly summed price part <= 0 -> the
      register entry "paid by income" for that leg. Reported: mean income, price and total (%/yr) and the 90% interval of
      the price part's mean (stationary bootstrap of the monthly price part, mean block 6, 10,000 resamples, seed
      20261101, 5th and 95th percentiles).
   M1 a. r = the A2-final book's net k = 1 return; m1 = eq_us_spx, m2 = bd_us_10y monthly excess returns of the A1 panel
      (the P4 form of the A2 report); b(t) by least squares with intercept over all common months 1975-01..t-1, first
      value in month 37 (1978-01); one-market w = a2_batch.p4; two-market w = r - b1 m1 - b2 m2 with joint slopes.
      b. Sharpe of r, w (S&P) and w (both) over 1978-01..1989-12 and 1990-01..2010-12 (1978-2010 reported). Gate as
      written: in either era Sharpe(w both) <= Sharpe(w S&P) - 0.05 -> P4 uses both markets; else the S&P alone.
   Falsifier lines (A2 item 5; specs s10), each printed "holds" or "does not hold", reported only:
      Trend (1) pod alone net Sharpe <= 0 in both eras; (2) the two > 15% S&P states pooled: mean Trend contribution
      <= 0 (D4). Trend's carry / price split and class-average / relative split: already read on this same book by
      gm_a2_v1 (CARRYPRICE and SPLIT lines, incumbent); not recomputed.
      Carry (1) pod alone and each leg alone (one-part books with masks (carry, FX / FI / CM, *)) net Sharpe <= 0 in both
      eras; (2) FX: the leg's mean contribution in the bad months (D4 e) not below its mean in the other months; (3) CM:
      "high-carry positions" = the long side (version 1 is long where carry > 0, version 2 long the upper half of the
      rank): mean monthly contribution of the CM market-months held long <= 0; (4) FI standing long: on the FI leg alone,
      its mean net return <= the mean net return of a constant position in each bond equal to the leg's mean position in
      it over the months it holds it (same months; cost = the roll charge of the constant position, which never trades);
      (5) per leg (FX, FI, CM) the split of X2 b with income = carry / 12 at the prior month end: holds for a leg whose
      income part <= 0 or whose price part > its income part.
      Value (1) pod alone net Sharpe <= 0 in both eras; (2) = X2; (3) Value against Trend's relative part: read at A2
      (VALUE lines, incumbent); not recomputed.
      Economic trend (1) pod alone (= D5 d = 0) net Sharpe <= 0 in both eras; (3) theme split: the econ score E is the
      mean of the theme parts present (gm.signals.econ_versions, at least 2 present), so theme t's part of the held
      position = held Economic trend position x (theme score_t / number of themes present) / E, exact; market-months
      with E = 0 hold nothing; the check sum of parts = held position is printed; contribution per theme at k = 1 before
      costs by era; holds if the inflation part's mean <= 0 in both eras while the sum of the other three is > 0 in both.
      Theme scores = gm.signals.econ_theme_scores of the A1 panel, computed on the PC under the 2010-12-31 cut.
      Loss-event lines (P3): text only, nothing computed.
5. Printing (tools/bbgq/README.md export whitelist): Sharpe ratios, means, slopes, correlations and shares only over
   at least 60 months; a state, window or group with fewer months is printed with its month count and the sign of its
   value only, never the value; gates as pass / fail; counts and ids. Gates are evaluated on full precision on the PC.
6. Blocked (not run; listed by the job):
   a. D1 candidate half. T09 (alternative commodities): no registered data entry names a T09 series (the LSEG data
      entry item 4 lists the LSEG inputs it serves, and T09 is not among them; the A1 entry item 4 lists "every
      non-panel commodity" as not a candidate; E1 keeps the Bloomberg alternative columns off), and no T09 market has a
      registered live source. T10 (strip markets): LSEG lock v5 identifies eight-contract strips for ED (the dollar,
      which T10 excludes) and FEI (euro, 1999-2010) only; 7.5 D1's extension admits a strip "only with eight contracts
      locked and a registered live source", and LSEG LIVE_START is not set (LSEG data entry item 6), so no candidate can
      be admitted whatever its statistics; E12's return form is coded only for an admitted market. Consequence: this
      pass opens no A3 breadth item; 7.6 step 5 applies (an item whose preconditions are not met when A3 starts is not
      run; it may be registered with B1 or B2 before that batch starts, else it waits for the live path).
   b. S1's Fung-Hsieh part: the factor file is not obtained and locked (7.11).
7. What each outcome triggers (recorded after the run as an "outcomes" paragraph under this entry; nothing is adopted
   here): D2 open -> the A3 no-trade buffer item; D3 open (either split) -> the A3 faster book scaler item; each opened A3
   item gets its own entry before A3 (REGISTRATION_3.4 part (c) item 5); D4 -> the SPEC_Trend s10 line and the
   SPEC_Carry s11 stop state, or neither; D5 -> SPEC_Economic_trend's claim wording; D6 -> Trend's breakdown check line
   or none; X2 -> a "paid by income" entry per leg in the thesis register, or none; M1 -> P4's form in every later
   report; S1 and the falsifier lines are reported only. Spec and register edits are text changes made after the run,
   each citing this entry.
8. Trial count (7.8 item 1, family "diag"): one gm/trials.csv row per diagnostic run: D1, D2, D3, D4, S1, D5, D6, X2,
   M1 and one row for the falsifier lines = 10 rows, no Sharpe columns (as the X1 row), hash = config hash of the
   diagnostic's id, diag_a2 version, book hash and panel id; written by the coordinator from the job's TRIAL ROW
   lines. Family "diag" rows do not enter the selection-inflation count (book and pod rows only, 7.8 item 2).
9. Job (tools/bbgq/jobs/gm_diag_v1.py on the PC; the A2 pattern): STOP before any Bloomberg value is read unless the gm
   .py files equal engine_ref.json's code block; sha256(lib\engine_ref.json) = cebd4932e8643f14c541258abe68809a4e3c119f0c384beaa3d656b44c955e39;
   config.ENGINE_VERSION = gm-2.2.1 and the config hashes BASE f1d682c384, CANDIDATE 438a092b53, A1_INCUMBENT
   77374d7bef, A2_CHALLENGER 1faa343535; diag_a2.py, a2_batch.py, a1_panel.py, gm_engine.py, bbg_panel.py, bbgdata.py
   have the sha256 registered in the job; the book / pod rows of lib\gm\trials.csv (item 10, C7) have the registered
   digest; local\results\gm_a2_v1.txt has "A2 JOB DONE", the registered A1 PANEL ID PASS line, "A2 VERDICT FAIL" and
   "A2-final book = gm-2.0.4-candidate-x1 (77374d7bef)"; the store's lock id is LOCK_v2; the free inputs match the
   reference; the free arm matches engine_ref.json. Then it rebuilds the A1 panel, asserts extension-only and the
   registered id, compares the rebuild with work\a1\a1_panel_e7f98d4439fc.pkl when present (STOP on any difference) and
   writes nothing. As-run check against the A2 report before any diagnostic line (STOP on a difference): the A2-final
   book's net Sharpe 1975-2010 at k = 1 / k = 0 / one-month delay (3 decimals: 1.439 / 1.481 / 1.064, tolerance
   5e-4), each pod alone at k = 1 1975-2010 (2 decimals, tolerance 5e-3) and the P4 book / specific line (2 decimals),
   all read from gm_a2_v1.txt.
10. A2 check items applied here (CHECK_A2 "can wait"):
   C1 stale text corrected: tools/bbgq/README.md A2 lines (gm-2.2.1, a2_batch 1.1.0 for the run, hashes 77374d7bef /
      1faa343535, gm_a1_v2 named as the A1 rerun whose report gm_a2_v1 reads), tests/run_tests.py label, build_engine.py
      docstring.
   C4 a2_batch-1.1.1: the SPLIT check line prints PASS only if max(maxdiff_parts, maxdiff_held) < 1e-9 (a reported line;
      the verdict never read it). The A2 run used a2_batch-1.1.0 (sha256 87b24d8f558da20f6b5403d67006629b87edf45cea2d7e36cfa71605b014797b),
      whose line read maxdiff_parts alone; its printed maxdiff_held values (1.1e-15, 1.8e-15) pass the 1.1.1 criterion.
      gm_a2_v1.py keeps the 1.1.0 hash (it is the record of that run; a frozen copy tests/data/a2_batch_1.1.0.py serves
      its smoke test). Future jobs pin 1.1.1.
   C6 the diag job compares the rebuilt A1 panel with the saved file before anything else and never writes it; any
      later job that writes the A1 panel prints that comparison before writing.
   C2 pins of item 9 (engine_ref.json sha256, ENGINE_VERSION, the four config hashes).
   C7 the job pins only what it relies on in the trial log: the sha256 of the sorted lines "trial|family|hash|sr_9010"
      (raw CSV text) of the rows with family book or pod = 676b7b0f157cc6cc3e14f4e82754d5ad4c80bc61e3e9e5aa7c26596c6403e5ed,
      N = 40 (39 + the A2 challenger 1faa343535, 1.526); appended diag, data or fix rows do not change it. A2 item 4l is
      not amended (A2 has run).
11. Cloud: no diagnostic statistic is computed on the free or the A1 panel. Cloud work = the code, synthetic-data and
   mock-store tests (tests/diag_a2_smoke.py in tests/run_tests.py), the engine gates (k = 0 reproduction 24 of 24,
   truncation 8 of 8; gm/ is unchanged, so engine_ref.json is unchanged) and identity plumbing on the free panel that
   prints differences only (D2 rebuild = book.run positions; X2 income + price = total; theme parts sum to the held
   Economic trend position).

Code and cloud gates (2026-11-27; entry 3fdd3f9 before the code 3fd5d1b; no diagnostic statistic computed in the
cloud): tools/bbgq/lib/diag_a2.py 1.0.0 (sha256 b811df2b4a9ad009668856bb0a2fdd84cc03334aa5d4213e473e4165a99e9caa), PC job
tools/bbgq/jobs/gm_diag_v1.py (8d50d30e651bd702640ec3df90879ba6bf01641d016b9295afb7c5ce774c9c9a), a2_batch-1.1.1
(35339f673f351f43315ad3c7010ba733b6fb8990a6a41feb1ef20de324de58c6), cloud script tools/bbgq/diag_plumbing.py, test
tests/diag_a2_smoke.py (48 checks, in tests/run_tests.py). gm/ unchanged, so engine_ref.json is unchanged. Gates: k = 0
reproduction 24 of 24, difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-27e_gm-2.2.1.txt); truncation PASS at
all 8 cut dates, 21 k = 0 and 37 feature stages (results/engine_trunc_cloud_2026-11-27e_gm-2.2.1.txt); run_tests ALL
TESTS PASSED (results/run_tests_gm_2026-11-27e_gm-2.2.1.txt; a2_batch_smoke 44 checks with the frozen 1.1.0 copy for the
gm_a2_v1 job); free-panel identities PASS (results/diag_plumbing_cloud_2026-11-27.txt: D2 rebuild = book.run positions
difference 0; income + price = total 6.9e-18; theme parts = held Economic trend position 2.2e-16 and theme scores
reproduce E exactly; 62 Trend book markets, 61 without cm_aqr_ew). Closed while coding (no rule change): a D2 market-month
counts in the scores-held share under the same exclusion as in item 4 D2 c; the cost drag's per-market costs must sum to
the book's cost (printed check); the A2 facts parser reads only the incumbent's BOOK (costs x1, 1975-2010), POD and P4
lines of gm_a2_v1.txt. NOT RUN: queue in docs/research/batches/DIAG_A2_BUILD_2026-11-27.md.
Corrections after the independent check (CHECK_DIAG, APPROVED WITH CORRECTIONS; registered 2026-11-27 BEFORE the
diag_a2-1.0.1 code and BEFORE any run; the items above are not rewritten; none chosen from a result):
- M1 (item 5, printing): a D3 split whose named state or other group has fewer than 60 months prints its difference and
  its one-sided 90% bound as sign only (with the other group's mean printed, the difference would give the small
  group's mean); the gate still uses full precision.
- M2 (item 4 D2 a): if the rebuild fails, the gate line reads "D2 GATE | not gated (rebuild FAIL) | no A3 buffer item
  decision" and the recorded outcome is "not gated (rebuild FAIL)", never "closed".
- W1 (item 4 D2 d, closed while coding): the decision month 2010-12 is left out of D2's trade months (its trade is never
  made: holding cut of 7.3 item 5), so the eras are trade months 1975-01..1989-12 and 1990-01..2010-11.
- W2 (item 4 D2 e, closed while coding): the cost drag charges a decision month's cost in the next month, as book.py
  charges it against the net return (tc.shift(1)); means over the months 1975-01..2010-12 whose held position (the one
  decided the month before) is non-zero, so the 2010-12 decision's cost falls outside the window.
- W5: diag_a2.rebuild refuses a panel with alternative-commodity columns (their 30% cap depends on vol(t), which the
  held forms of item 4 D2 b assume away); E1 keeps them off today.
- W6: D3 prints how many bootstrap resamples held no state month or no other month (left out of the bound).
- W7 (item 4 M1 b): each M1 era's three Sharpe ratios are over the common months of the book return and both specific
  returns, and that count is printed.
Left for the outcomes paragraph (CHECK_DIAG can-wait, unchanged): W3 the job and the build note say "nothing is written
to work\", but the free-input check refreshes work\free\inputs_manifest.json (free-data metadata; nothing derived from
Bloomberg is written); W4 diag_plumbing computes the D2 shares on the free panel in memory without printing them; W8
the lib modules are imported before their sha256 check (the A2 pattern); W9 the trial-row config also hashes timing and
window; W10 D3 split (b) reads Trend's book markets including cm_aqr_ew, D1 excludes it.
Code 1.0.1 (2026-11-27, commit aa96955; corrections 5510e4e before it): tools/bbgq/lib/diag_a2.py 1.0.1 (sha256 3264a5381c13b124d2566d02f263e21905f4e901680c1af7c2134f0bd558be1b;
replaces 1.0.0 b811df2b... in the paragraph above), job tools/bbgq/jobs/gm_diag_v1.py (sha256 15b42eef009ee9e9181eae22791a558a87472f2bfd544a37704881267a890054;
replaces 8d50d30e...), a2_batch-1.1.1 unchanged; smoke cases for M1, M2, W1, W2, W5, W6, W7 (tests/diag_a2_smoke.py 55
checks). Gates rerun: run_tests ALL TESTS PASSED (tools/bbgq/results/run_tests_gm_2026-11-27f_gm-2.2.1.txt); free-panel
identities PASS (results/diag_plumbing_cloud_2026-11-27b.txt); gm/ unchanged, so the k = 0 reproduction (24 of 24) and
truncation (8 of 8) results of the paragraph above stand. NOT RUN: queue and hashes in
docs/research/batches/DIAG_A2_BUILD_2026-11-27.md.

DIAGNOSTICS RUN (2026-11-27, PC job gm_diag_v1, report tools/bbgq/results/gm_diag_v1.txt; every hash, pin, A1 panel id and
as-run check PASS; check CHECK_DIAG APPROVED WITH CORRECTIONS, must-fix applied in 1.0.1 before the run). OUTCOMES:
D2 CLOSED (non-signal share 0.038 / 0.031, rebuild exact) -> no-trade buffer item dropped. D3 CLOSED -> faster book
scaler item dropped. D4 CLOSED for Trend and Carry -> no SPEC_Trend line, no Carry stop state. D6 CLOSED (z -2.01). X2:
price part > 0 in EQ, FI, FX -> no "paid by income" entry. M1: P4 uses the S&P 500 alone. D5 YES: Economic trend
alone 0.53 at no delay, 0.23 at 3 months (< half) -> spec wording "slow reaction" (falsifier: no fading). D1
structural: first factor 0.20 of variance, Trend pod / mean market Sharpe 2.86 (baseline for H4). D1 candidate half
and S1 Fung-Hsieh part BLOCKED (entry item 6). Every falsifier line: does not hold (T1, T2, C1-C5, V1, E1, E3). So this
pass opens NO A3 item (7.6 step 5). Ten diag trial rows appended.
## gm-2.2.1 fix: cm_aqr_ew a Trend market in CM only (registered 2026-11-27, BEFORE the code change; found while building A2)
Registered fix of the existing engine (TESTING_PROTOCOL 7.4: a found defect gets a registered engine version, as C1-C4,
gm-1.2.2 and E1-E5). Found while coding A2 (gm/CHANGES.md "A2" item 13, commit d0ecdc7), BEFORE any A2 statistic was
computed anywhere (the A2 job has not run on the PC; the cloud computed positions only). Decision by the coordinator
(2026-11-27): fix now, before A2 runs; not a decision for the user.
1. Defect. gm/book.py family_positions (lines 127-128, old path) and family_positions_v (257-258, version path) build a
   class block's market list as
   `[k for k in X.columns if k.startswith(pre) and k in R and k != "cm_aqr_ew" or (k == "cm_aqr_ew" and f in ("trend",) and k in X.columns)]`.
   `and` binds tighter than `or`, so the second clause holds in EVERY class: cm_aqr_ew (AQR Commodities for the Long
   Run, equal weight, to 2000-12, gm/panel.py:550) is a Trend market in all four class blocks (EQ 19, FI 15, FX 14, CM
   17 columns on the free panel), where SPEC_Trend s4 lists it in CM only ("CM (16 + 1) ... cm_aqr_ew 1970-01 to
   2000-12") and book.py's own comment says "trend only". Its Trend position entered the EQ, FI and FX blocks too (and
   the count n of each), so the class blocks before 2001 were not what the spec says. No other family is affected (the
   second clause needs f = trend); gm/signals.py:476 has the same shape but its `or` is the intended reading.
2. Fix (the spec's reading, nothing else): cm_aqr_ew is in a class block only when the class is CM and the family is
   Trend: `(k.startswith(pre) and k in R and k != "cm_aqr_ew") or (k == "cm_aqr_ew" and c == "CM" and f == "trend" and
   k in X.columns)`, in both places. No other rule, weight, threshold, cost, market or date changes.
3. Scope: every config alike (BASE, CANDIDATE, A1_INCUMBENT, A2_CHALLENGER, and every parts / Core / shadow / tranche /
   placebo path, which all read these two functions). Version names (the convention of every number-changing fix,
   gm-1.2.2 and gm-1.2.3): engine gm-2.2.1 (config.ENGINE_VERSION); BASE gm-1.2.3 -> gm-1.2.4 (gm/run.py VERSION too);
   CANDIDATE gm-2.0.3-candidate -> gm-2.0.4-candidate; A1_INCUMBENT -> gm-2.0.4-candidate-x1; A2_CHALLENGER ->
   gm-2.2.1-a2-challenger. The config hashes change with the names (each printed in the result paragraph); the
   hashes 465b5ecd4f / a5b83bdf45 of the A2 entry are superseded by them (the A2 entry's rules are unchanged).
4. Consequences, stated before the code:
   a. Design numbers move for BASE and CANDIDATE (Trend before 2001). Gate (7.4 "Gate for E1-E5", a fix): truncation
      test at 8 dates; tests pass; design statistics before / after reported once (BASE and CANDIDATE, 1975-2010 and
      1990-2010, net Sharpe, mean, volatility, worst drawdown; free data, cloud, as for E4); one gm/trials.csv row per
      config, family "fix". New reference tools/bbgq/engine_ref.json made by tools/bbgq/engine_ref.py (the old file kept
      as engine_ref_gm-2.2.0.json); then the k = 0 reproduction 24 of 24 against the NEW reference.
   b. A1 is rerun as PC job tools/bbgq/jobs/gm_a1_v2.py: identical to gm_a1_v1 apart from its name and the registered
      sha256 of the engine files (gm code checked against the new engine_ref.json, whose free arm is the new
      reference). Same A1 rule, same LOCK_v2, same candidates and a1_panel-1.1.0 (unchanged): the A1 panel id is
      computed from the a1_panel version, LOCK_v2, the free-inputs digest, the blocks and the admitted list only, so it
      stays e7f98d4439fccf91f3451bc4b9e78079e3bc2cc2452931363b28520460b6cb43 unless the admission changes (the
      admission reads the free panel return, the EIA contracts and the dividend yields, none of which this fix touches;
      if gm_a1_v2 printed another id, that is a finding and A2 stops). The A1 report numbers change (the book changes);
      gm_a1_v2's TRIAL ROW (family "data") is logged as the A1 row of gm-2.2.1, the gm_a1_v1 row stays as history.
   c. A2 (amending its entry item 7, registered here before the job change): the incumbent's as-run values are no
      longer the hard-coded A1-report numbers; gm_a2_v1 reads them from local\results\gm_a1_v2.txt, the three lines
      "all blocks (A1 panel) | k1 / k0 / d1 | 1975-2010 | ..." (net Sharpe, 3 decimals), and STOPS if that file is
      missing, has no "A1 JOB DONE", lacks one of the three lines, or names another A1 PANEL ID than the registered
      one. The trial log hash of A2 item 4l changes (the two "fix" rows; book / pod rows unchanged, so N 39 and the
      inflation 0.26 stay). Queue: gm_repro_v7 -> gm_a1_v2 -> gm_a2_v1.
5. Test (registered with the fix): a smoke check that every class block's columns carry that class's prefix, except
   cm_aqr_ew, which may appear only in the CM block of Trend (both code paths, BASE and the A2 challenger).
6. Live paper ledger: untouched (workflow disabled); the next live run restates under gm-1.2.4. Holdout not run.
Code (2026-11-27, commit 0dadb20; entry afdcadc before it): gm/book.py both class lists as item 2; gm/config.py names and
ENGINE_VERSION gm-2.2.1; gm/run.py VERSION gm-1.2.4; tests/gm_class_smoke.py (in tests/run_tests.py; it FAILS on the old
code: cm_aqr_ew in trend/EQ, FI, FX, and passes on the fix). Config hashes: BASE f1d682c384 (was 7651ea6ebc), CANDIDATE
438a092b53 (a9466df18b), A1_INCUMBENT 77374d7bef (465b5ecd4f), A2_CHALLENGER 1faa343535 (a5b83bdf45).
Result (2026-11-27, free data, design months only; inputs = the repo cache, the same 239 files as the gm-2.2.0
reference): new reference tools/bbgq/engine_ref.json made by tools/bbgq/engine_ref.py at gm commit 0dadb20 (sha256
cebd4932e8643f14c541258abe68809a4e3c119f0c384beaa3d656b44c955e39; old file kept as engine_ref_gm-2.2.0.json); k = 0
reproduction against it 24 of 24, difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-27d_gm-2.2.1.txt);
truncation test PASS at all 8 cut dates, 21 k = 0 stages and 37 feature stages, 0 failing end-to-end or alone
(results/engine_trunc_cloud_2026-11-27d_gm-2.2.1.txt); tests/run_tests.py ALL TESTS PASSED
(results/run_tests_gm_2026-11-27d_gm-2.2.1.txt); bbgq_engine_smoke OK; a1_panel, gm_bloomberg, gm_x1, gm_feature, gm_seal,
gm_class and a2_batch smokes passed. On the free panel the Trend class blocks now hold EQ 18, FI 14, FX 13, CM 17 columns
(positions only). Design statistics, net of costs, before (gm-2.2.0 reference) -> after (gm-2.2.1), reported once:
| Config | Period | Sharpe | Mean %/yr | Vol %/yr | Worst drawdown % |
|---|---|---|---|---|---|
| BASE gm-1.2.3 -> gm-1.2.4 | 1975-2010 | 1.226 -> 1.220 | 12.46 -> 12.65 | 10.17 -> 10.37 | -21.0 -> -22.4 |
| BASE gm-1.2.3 -> gm-1.2.4 | 1990-2010 | 1.469 -> 1.474 | 14.47 -> 14.52 | 9.86 -> 9.85 | -12.3 -> -12.4 |
| CANDIDATE gm-2.0.3 -> gm-2.0.4 | 1975-2010 | 1.461 -> 1.464 | 14.38 -> 14.97 | 9.84 -> 10.22 | -16.8 -> -17.6 |
| CANDIDATE gm-2.0.3 -> gm-2.0.4 | 1990-2010 | 1.620 -> 1.631 | 16.38 -> 16.65 | 10.11 -> 10.21 | -16.8 -> -17.6 |
Trial log: two rows, family "fix" (fix gm-2.2.1 gm-1.2.4, fix gm-2.2.1 gm-2.0.4-candidate; one per config, not a
selection trial); book / pod rows unchanged (N 39, selection inflation 0.26). gm/trials.csv sha256 now
2b80e2f9b255b05e839f6a6edcafa844aa67c161423d4966d99a141e4e178a36 (a2_batch TRIALS_SHA). Jobs: tools/bbgq/jobs/gm_a1_v2.py
(= gm_a1_v1 + name + REF_SHA check of the new engine_ref.json); gm_a2_v1.py reads the as-run values from
local\results\gm_a1_v2.txt (a2_batch-1.1.0 as_run_from_a1; the hard-coded AS_RUN is removed). No A1 or A2 statistic was
computed in the cloud. The PC is not yet redeployed (queue: docs/research/batches/A2_BUILD_2026-11-27.md).

## A2: Batch A2, version grids, hygiene H1-H4 (registered 2026-11-27, BEFORE the A2 code and the A2 run): TESTING_PROTOCOL 7.6 step 3, 7.7
Registered batch entry (no rule, weight, threshold or cost changes; no gm/ code changes; no statistic of the A2
challenger, of any grid version or of any A2 report line has been computed on real data, cloud or PC). Nothing has to
be built between A1 and A2: REGISTRATION_3.4 part (c) entries 1-4 are done (gm-1.2.3, gm-2.1.0, data entry A1 with its
panel id, X1 outcome / E13); entry 5 is due before A3, entry 6 before B1 / B2; the E3 metadata listing ran 2026-11-24;
the diagnostics of 7.5 order item 2 run AFTER A2 on the A2-final book (step 4). The A1 panel holds Bloomberg values, so
every A2 statistic is computed by one PC job (tools/bbgq/jobs/gm_a2_v1.py, library tools/bbgq/lib/a2_batch.py).
1. The registered text, word for word. 7.6 step 3: "Batch A2, grids (hygiene, 7.7 H1-H4). Challenger = CANDIDATE with
   Trend 16 versions, Economic trend 2, Carry 2, Value 2 (version counts: SPEC_Trend s6, SPEC_Economic_trend s6,
   SPEC_Carry s6, SPEC_Value s6; Carry's two versions reproduce today's half-and-half exactly, so A2 tests averaging,
   not a new Carry rule). Incumbent = CANDIDATE gm-2.0.3, k = 1, A1 data. Value version 2's bond leg is already seen
   (batch-1 V1, protocol_batch1.md; SPEC_Value s12): it is counted as a seen leg (7.8). Reported with A2: Sharpe by
   version, by tranche (weekly check), by class and era; Trend's split into class-average and relative parts (register
   B12, T12); Trend's carry and price parts; Value next to Trend. If A2 fails, the incumbent stays without averaging; no
   cell of a grid is picked." 7.7: "Hygiene items (A2, A3): H1 one-sided 95% lower bound of dSR (paired stationary
   bootstrap of section 2, pooled design window) > -0.10; H2 dSR at twice the costs, reported; H3 tail test 5 between
   the two books; H4 (A3 only) ... Pass = H1, H3 and, in A3, H4. No Holm across hygiene items (a margin test, not an
   adoption claim; error at the margin measured 0.06-0.09, power s3.7)." 7.1 F9: "A2 and A3: incumbent = CANDIDATE
   gm-2.0.3 (7.4) as run at k = 1 on the A1 data; the 0.23 is printed beside the result, not subtracted." 7.1 F2: eras
   "Reported, not decisive, for pods, rule layers and hygiene items"; F4: "'improves its own target' decisive only for
   items with a written target (A3), reported for A1 and A2"; F5: "Hygiene: dSR at twice the costs reported". 7.3 item 1:
   "Decisive timing is k = 1 ... Reported beside it: k = 0 ... and the one-period (one-month) delay of WORKFLOW s5."
2. Arms (closed by the A1 and X1 entries, which say every later run uses A1_INCUMBENT and the A1 panel): incumbent =
   A1_INCUMBENT (gm-2.0.3-candidate-x1, config hash 465b5ecd4f = CANDIDATE a9466df18b + E13) as run, on the old code path
   (no grid); challenger = A2_CHALLENGER (gm-2.2.0-a2-challenger, config hash a5b83bdf45 = A1_INCUMBENT + config key
   "grid" = Trend 16 (config.TREND_GRID), Economic trend tanh / sign, Carry dir / cs, Value 1 / 2), version path of
   gm-2.1.0 E7. Both on the A1 panel, A1 PANEL ID e7f98d4439fccf91f3451bc4b9e78079e3bc2cc2452931363b28520460b6cb43
   (rebuilt on the PC by a1_panel-1.1.0 from LOCK_v2 and the free inputs, its id checked; the saved panel file, if
   present, must equal the rebuild), engine gm-2.2.0, CANDIDATE shares 45 / 15 / 25 / 15 (7.1 F8), the same costs,
   design months only (every loader cut at 2010-12-31, holding cut of 7.3 item 5).
3. Decisive (the verdict): at k = 1, on the pooled design window = the months 1975-01 .. 2010-12 in which both books
   have a net return (gm.stats.noninferiority, gm-2.1.0 E10): H1 = the one-sided 95% lower bound of dSR (challenger
   minus incumbent net Sharpe) from gm.stats.paired_sr_test (10,000 resamples, mean block 6, seed 20261101) > -0.10
   (identical books pass); H3 = gm.stats.tail_test (challenger's maximum fall not worse by more than 2 points, worst
   month not worse by more than 1 point). PASS = H1 and H3: the A2-final book is the A2 challenger (grids averaged).
   FAIL: the A2-final book is A1_INCUMBENT, without averaging; no cell of any grid is picked. H2 (dSR with every cost
   doubled, both books at cost multiple 2) is printed, not decisive. H4 does not apply (A2 has no written target).
   No Holm. The selection inflation of 7.8 item 2 is printed beside, never subtracted.
4. Reported (not decisive), the 7.6 step 3 list plus the lines 7.3, 7.7 and 7.8 require on every book result:
   a. each book at k = 1, k = 0 and the one-month delay (config key delay_months = 1 on the k = 0 path, as the A1
      report), each at single and double costs: months, net Sharpe, mean, volatility, maximum drawdown, skew, Lo-adjusted
      Sharpe (gm.stats.lo_sharpe), for 1975-2010, 1975-89 and 1990-2010; H1 / H2 / H3 at k = 0 and the one-month delay
      beside (reported); per era (1975-89, 1990-2010) dSR with its lower bound and standard error (7.1 F2);
   b. by version: each challenger version of each pod as a complete pod alone = a one-part equal-risk book of gm-2.1.0
      E9 (parts = {version: [(pod, "*", v)]}: class blocks, part scaler, 10% book scaler, caps, costs) at k = 1;
      net Sharpe 1975-2010 and by era; share of versions with net Sharpe > 0 (1975-2010) per pod and over all 22; each
      pod alone (mask (pod, "*", "*")) for both books, and the incumbent's Carry versions 1 and 2;
   c. by class and era: family x class contributions at k = 1 (held family positions x k = 1 returns, before costs:
      a1_panel.contrib_k1, the A1 report's convention), family totals and class totals, both books, 1975-2010 and eras;
   d. by tranche (weekly check, 7.3 item 6, 1990-01 .. 2010-12 only): gm.execution.tranches for both books; net Sharpe
      of each tranche j = 0..3 and of the tranche form; dSR of the tranche form with its lower bound (reported);
      coverage = share of gross position held in market-months flagged for lack of daily data, per tranche;
   e. Trend's split (SPEC_Trend s14, closed there): per version and class, the score w (clipped to [-1, 1]) is split
      into its class mean over the markets of the class with a position that month and w minus that mean; each part x
      0.40 / vol_v / n_v / V gives a class-average and a relative position; summed over versions; each is scaled to the
      book by the same factor that turns Trend's unscaled class position into its held family position (block scaler x
      family share x book scaler x cap shrink, book.run), so the two parts add up to Trend's contribution exactly;
      return = held part x k = 1 return, before costs; Sharpe 1975-2010, by era and by class; both books;
   f. Trend's carry and price parts (SPEC_Trend s10): carry part = held Trend position x carry / 12 at the prior month
      end (the Carry pod's carry values, gm.signals.carry_values of the A1 panel, bonds and currencies only); price part =
      Trend's bond and currency contribution minus the carry part; k = 1, before costs; Sharpe and mean, 1975-2010 and
      eras; both books;
   g. Value next to Trend (SPEC_Value s14 "A2 reads version 2 with Trend's old and new grids"): correlation of Value's
      and Trend's contributions (k = 1, before costs), Newey-West (6 lags) t of Value's intercept on Trend's
      contribution (gm.stats.nw_alpha_t), correlation of Value with Trend's relative part (SPEC_Value s10, 1.3b (iii));
      for incumbent Value v1 / incumbent Trend, challenger Value v1 + v2 / incumbent Trend (old grid) and challenger
      Value / challenger Trend (new grid); 1975-2010;
   h. Economic trend next to Trend (SPEC_Trend s14, SPEC_Economic_trend s14 "A2 report"): Pearson correlation of the two
      pods' held equity positions, pooled over equity market-months 1975-2010 where both are non-zero; both books;
   i. k = 1 flagged share (7.3 item 2): share of gross position in flagged market-months, 1975-2010 and by year, both
      books;
   j. P4 (7.7): w = r - b x m, m = the A1 panel's eq_us_spx monthly excess return, b by least squares with intercept
      over all months from 1975-01 to the month before, first value in month 37 (1978-01); annualised Sharpe of w beside
      r, 1978-01 .. 2010-12, both books at k = 1. S&P alone: M1 (which may add the US 10-year) runs after A2 (7.5 order
      item 2), so until it has run the line uses its "S&P alone" form;
   k. fragility (7.7): the largest loss of the pooled k = 1 dSR when one calendar year (its months dropped from both
      return series), one market or one asset class (removed from the A1 panel, both books re-run) is removed, and
      which; flagged when one calendar year gives more than 40% of the summed monthly net-return difference (challenger
      minus incumbent), if that sum is positive;
   l. trial count and selection inflation (7.8 item 2): rows of gm/trials.csv with family "book" or "pod" and a 1990-2010
      Sharpe, by the stats_audit method of gm/audit.py s2: N rows, z = (1 - g) x Phi^-1(1 - 1/N) + g x Phi^-1(1 - 1/(N e)),
      g = 0.5772156649, inflation = z x sd(ddof 1). On the trial log shipped with this entry (gm/trials.csv sha256
      dd10359e3c1cec49640f3df054df8c2da28baf81ec887d2db258c72b2ea81198; 39 book rows, 0 pod rows): N = 39, mean 1.481,
      sd 0.118, z 2.18, inflation 0.26 (computed now from the logged rows only; 32 variants gave 0.23 in stats_audit,
      which left out the batch rows); the job recomputes it from the shipped file and stops if the file differs;
   m. tuned-knob counts (7.8 item 4), as registered: Trend 4, Economic trend 3, Carry 3, Value 3 + 1 seen leg (Value
      version 2's bond leg, 7.8 item 3), book level 3 (pod share vector, no risk scaler, no scenario limit).
5. Not reported at A2 (closed here, with the reason): untouched markets (the held-back markets are sealed and not in
   the A1 panel; WORKFLOW 0.4 "untouched markets named and sealed"); the specs' falsifier lines other than the splits
   named in 7.6 step 3 (they are read on the A2-final book, which exists only after the A2 verdict, with the 7.5 order
   item 2 diagnostics, family "diag"; X2 and D4 supply their inputs); the combined-book lambda line (pods only); the
   martingale test and the deflated Sharpe (dropped, 7.1). Worst-month levels are not printed (export whitelist names
   drawdowns, not single months): H3 is printed as its two margins (challenger minus incumbent, points) and pass / fail.
6. Trial count (7.8 item 1, family "book": "a change that could alter the book: A2"): one gm/trials.csv row for the
   challenger at k = 1 on the A1 panel (columns as gm/trials.py; note: panel id, LOCK_v2, engine, parent A1_INCUMBENT
   465b5ecd4f, verdict and the H1 bound), written by the coordinator from the job's TRIAL ROW line. The incumbent's run
   is the A1 row already logged (same config hash, same panel): not logged again. The by-version, pod-alone, tranche
   and fragility runs are report lines of this one trial, not trials (none can be adopted).
7. Job (tools/bbgq/jobs/gm_a2_v1.py on the PC; the A1 pattern): stops (prints STOP, reads no Bloomberg value) unless
   the gm .py files equal engine_ref.json's code block; a2_batch.py, a1_panel.py, gm_engine.py, bbg_panel.py and
   bbgdata.py have the sha256 registered in the job; lib\gm\trials.csv has the sha256 of item 4l; the store's lock id is
   LOCK_v2 d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9; the free inputs match the reference; the
   free arm matches engine_ref.json (E, C, V signal sums 1e-6, market months exact). Then it rebuilds the A1 panel
   (a1_panel evaluate + build, all blocks), asserts extension-only and the registered A1 PANEL ID, compares the rebuild
   with work\a1\a1_panel_e7f98d4439fc.pkl when that file exists (stop on any difference), and checks the incumbent as
   run against the A1 report (net Sharpe 1975-2010 at 3 decimals: k = 1 1.439, k = 0 1.480, one-month delay 1.052;
   stop on a difference). Prints summary statistics over at least 60 months only, pass / fail, ids; exception text as
   type and code frames, numbers scrubbed. Writes nothing to work\ (A2 saves no panel).
8. Cloud: no A2 statistic is computed on the free or the A1 panel. Cloud work = the code, synthetic-data tests (mock
   stores, synthetic panels with known answers: tests/a2_batch_smoke.py in tests/run_tests.py), the gates of the engine
   (k = 0 reproduction 24 of 24, truncation 8 of 8; gm/ is unchanged, so engine_ref.json is unchanged), and
   positions-only plumbing on free data (the Trend split parts add up to the Trend held positions; no return).
Amended by "gm-2.2.1 fix" (registered above, before its code): engine gm-2.2.1, arm hashes 77374d7bef (incumbent) and
1faa343535 (challenger) replace 465b5ecd4f / a5b83bdf45; item 7's as-run values are read from gm_a1_v2's report
(gm-2.2.1 item 4c), not the gm_a1_v1 numbers; item 4l's trial-log hash is 2b80e2f9...e178a36 (N 39 and 0.26
unchanged); item 13 is fixed by gm-2.2.1. Every other item stands.
Closed while coding (2026-11-27, before any A2 run; simplest reading, none from results):
9. Carry / price (item 4f): both parts and the total are taken over the bond and currency market-months that have a
   held Trend position and a carry value, so total = carry + price exactly; the covered share of Trend's FX + FI gross
   position is printed. The incumbent's Carry versions and pod-alone runs use the version path (gm-2.1.0 E9), which
   reproduces the old path's Carry (gm-2.1.0 result item 2).
10. Weekly coverage (item 4d): tranche 0's flag is the k = 1 flag (no daily price on a first trading day), tranches 1-3
    the no-daily-data flag of gm.execution.tranches.
11. Fragility (item 4k): markets tried = every column of the A1 panel (cm_aqr_ew included); a class = the columns with
    its prefix (gm.signals.CLASSES); the loss is of the dSR point estimate (no bootstrap); "largest loss" = full dSR
    minus the smallest dSR after a removal.
12. As-run check (item 7): equality at 3 decimals of the three registered values (tolerance 5e-4).
13. Code fact found while coding, NOT changed (any change needs its own registered fix entry and a new reference):
    book.py family_positions (lines 127-128) and the version path family_positions_v (257-258) build a class's market
    list as `k.startswith(pre) and k in R and k != "cm_aqr_ew" or (k == "cm_aqr_ew" and f in ("trend",) ...)`; by
    Python precedence the second clause holds in every class, so cm_aqr_ew (to 2000-12) sits in all four Trend class
    blocks (EQ 19, FI 15, FX 14, CM 17 columns on the free panel), not only in CM as SPEC_Trend s4 lists it ("CM (16 +
    1)"). It is the same in both A2 arms, in BASE and CANDIDATE and in engine_ref.json; a2_batch's Trend split
    replicates it (its parts add to the held position). Not fixed here: A2 is built on the registered engine gm-2.2.0.

A2 RUN (2026-11-27, PC job gm_a2_v1, report tools/bbgq/results/gm_a2_v1.txt; every hash, lock, A1 panel id and
as-run check PASS; check CHECK_A2 APPROVED WITH CORRECTIONS, none before the run): A2 VERDICT FAIL. Decisive (k = 1,
1975-2010, 432 months): dSR -0.104, lb95 -0.165 (H1 margin -0.10: FAIL), H3 PASS (max fall -0.1 pt, worst month -0.1 pt).
Incumbent gm-2.0.4-candidate-x1 (77374d7bef) net SR 1.439 vs challenger gm-2.2.1-a2-challenger (1faa343535) 1.335. Same
sign at k = 0 (-0.113) and at the one-month delay (-0.079, H3 FAIL there); both eras negative (1975-89 -0.140, 1990-2010
-0.071). 21 of 22 versions alone have net SR > 0 (Value v2 does not). A2-final book = the incumbent, unchanged: no
averaging, no grid cell picked (7.6 step 3). Fragility (C5 of the check): market and class removals keep the signals as
built, so Economic trend themes that read a removed market still see it. Trial rows appended after the run: the A1
rerun gm_a1_v2 (its job's 'when' is the run time; the earlier A1 row's 'when' 2026-11-27 23:55 was a PC-local stamp
written later than its commit, kept as written, C3) and the A2 challenger.

## data: A1 data rule (registered 2026-11-27, BEFORE the A1 code and the A1 run): TESTING_PROTOCOL 7.6 step 2, 7.4 E15
Entry 3 of docs/research/registration/REGISTRATION_3.4.md part (c): "Data entry A1 (before the A1 run): the
extension-only rule of 7.6 step 2 with LOCK_v2 id d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9; the
A1 panel id recorded after the run." Registered data entry (no rule change; no statistic of any A1 path has been
computed; Bloomberg values stay on the user's PC, rule 7).
1. The rule, word for word (TESTING_PROTOCOL 7.6 step 2): "Rule for each Bloomberg series (LOCK_v2, lock id
   d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9): it may only extend a market's free history
   backwards, never replace an overlapping free month (live runs on the free source, rule 7); it must be the same
   instrument (same index family or contract root) with status ok in LOCK_v2 (not a copy, not cut); and its monthly
   returns must correlate at least 0.95 with the free series over the overlap months up to 2010-12 (just below the
   lowest agreement our own bond returns showed against CRSP, 0.965, gm/CHANGES.md gm-2.0). A series failing a
   condition is not used and is listed. The A1 panel (its id recorded) is the panel of every later run, B2 included
   (CHECK_3.2_C s4 item 1); cm_aqr_ew is not a stand-in for card 1 R4-B's basket."
2. Lock: LOCK_v2, lock id d85a46cb2853646b24796f294f3ccab1d1507188c402e978fd59f5196ea41fc9 (docs/research/bbg/LOCK_v2.json;
   store on the PC in local\work\bbg, read only through tools/bbgq/lib/bbgdata.py 1.2.0 and bbg_panel 1.0.0). The A1
   job stops before reading any value if the store's lock id differs.
3. The A1 panel id is recorded after the run (appended to this entry and, at the freeze, in the 7.9 item 1 record).
4. Candidate series (registered here, from the specs' own A1 lines and the engine's Bloomberg map with E1 off and E2
   applied; nothing chosen from data):
   Block 1, commodity returns (SPEC_Trend s16 "Bloomberg only as the registered A1 data swap of the same series";
   gm-1.2.3 closed here item 1: "The Bloomberg excess-return indexes of the 16 panel commodities ... are the A1 data
   swap (7.6 A1, E15)"): for each of the 16 panel commodities, the excess-return indexes of gm/bloomberg.py COMMOD_ER
   (S&P GSCI, then BCOM), sheet Returns, field PX_LAST. Instrument: the index rolls the futures root whose front
   contract or ETF the free series holds (same contract root). Market history extended: the panel return R.
   Block 2, energy carry inputs (SPEC_Carry s3 "Allowed at A1: Bloomberg or LSEG contracts 1 and 2 of the same four
   markets as a data swap of the same formula"): the generic contracts 1 and 2 of CL, NG, HO, XB (gm/bloomberg.py
   CURVE_ROOT; cm_wti, cm_natgas, cm_heatoil, cm_gasoline), field PX_LAST, any sheet of LOCK_v2 (the primary series
   id). Instrument: same contract root and position as the EIA NYMEX contract 1 / 2. History extended: the EIA
   contract-n month-end price, used by the Carry signal 12 x (F1 / F2 - 1) only (the panel return keeps its free
   sources; block 1 is the return route).
   Block 3, Value's equity dividend yield (SPEC_Value s3 "Allowed at A1: the same 12-month dividend yield from Bloomberg
   or LSEG as a data swap"; 7.4 E2: "every remaining mapping (a local index to the MSCI index of the same country) is
   used only if the A1 rule of 7.6 step 2 admits the series"): EQY_DVD_YLD_12M of the gm/bloomberg.py EQ_INDEX MSCI
   index of the market's country, sheet EquityValuation. History extended: the market's 12-month dividend yield
   before the lag of E4 (both Value versions read it).
   Report line R (TESTING_PROTOCOL 7.1 F7: "bond futures against yield-built returns = an A1 report line"): the 1st
   generic bond futures of sheet BondFutures (TU, FV, TY, US, DU, RX, G, JB, CN, YM, XM) against the yield-built bond
   returns of the same market: overlap months and correlation of monthly returns up to 2010-12. Reported only, never
   used (a bond future is not the same instrument as the par bond the free series prices).
   Not candidates: no registered spec reads them and the engine has no Bloomberg route for them (a new route would be
   its own data entry): EquityTR total-return indexes, generic government yields and 3-month rates, FX spot and
   forwards (U07-T4's block 4 would replace overlapping months), first-release economics (U07-T4 block 3; overlapping
   months cannot be replaced, and register T37 dropped first-release growth), every non-panel commodity (E1 keeps
   the alternative commodities off), curve points beyond contract 2 (E1 curve carry off), valuation fields other than
   the dividend yield (E1 composite off).
5. How each condition is applied (closed here, the simplest reading):
   a. "status ok in LOCK_v2 (not a copy, not cut)": the (ticker, field) has a primary series id in the lock's catalog
      (status ok; a copy block has no series id), its file name has no _CUT tag, and it is not a held-back (untouched)
      market (invisible in the design panel). The catalog status of a failing row is listed.
   b. "same instrument": by the candidate map of item 4 (contract root and position; index family; for block 3 the
      same-country MSCI index named by E2).
   c. "only extend a market's free history backwards, never replace an overlapping free month": the extension fills
      only months strictly before the free series' first month with a value; interior gaps of the free series are not
      filled; a market or input with no free history at all has nothing to extend (and no overlap), so it fails.
   d. "monthly returns must correlate at least 0.95 with the free series over the overlap months up to 2010-12":
      Pearson correlation over the months where both have a monthly return, up to 2010-12; at least 24 overlap months
      (gm's C4 convention for a Bloomberg series), else the series fails ("too few overlap months"). Monthly return:
      block 1 the index's month-on-month change as gm/bloomberg.py commodity_return serves it (the engine's own route,
      with its C4 gate of more than 24 levels up to each month) against the panel return; block 2 the month-end price
      change of contract n against EIA contract n; block 3 (a yield, no return) the monthly change of the yield
      against the monthly change of the free 12-month dividend yield (lag-0 form). Correlation values are printed only
      over at least 60 months (export whitelist); with fewer the pass / fail is printed.
   e. As of: every Bloomberg series is read through bbg_panel.Source(asof="2010-12-31") (bbgdata as-of guard; market
      data carry a one-day live delay, so their last usable month-end is 2010-11); the sealed tables are never opened;
      every free input is cut at 2010-12-31 (gm_engine.Cut); outputs are checked by gm/seal.py.
   f. Which admitted series fills a month: block 1 month by month the first index in the registered preference order
      (config.BBG_ER_PREFERENCE: GSCI, then BCOM; gm-1.2.1 C4) that is admitted and has a return; block 2 contract n
      from its admitted Bloomberg series; carry recomputed where the free carry has no value and both (extended)
      contracts exist; block 3 the admitted yield / 100, lagged as E4 (12 months for the 7 non-US markets, 0 for the US).
6. Report (7.6 step 2, "report, no adoption test ... differences explained"): A1_INCUMBENT (CANDIDATE gm-2.0.3 + E13,
   gm/CHANGES.md "X1 outcome") at k = 1 on the A1 data against the same config at k = 1 on free data, one block at a
   time (free + block b alone, for each block with an admitted series), then all blocks together (= the A1 panel);
   design window 1975-01 .. 2010-12; eras 1975-89 and 1990-2010 and the whole window. Per arm: net Sharpe, mean,
   volatility, worst drawdown; difference to the free arm and dSR with its one-sided 95% lower bound (gm.stats
   paired_sr_test, section 2 bootstrap); Sharpe of each family x class block (unit-volatility blocks); market-months
   added by market; share of k = 1 market-months flagged; k = 0 beside (7.3 item 1). The A1 panel is the panel of
   every later run whatever the sign (U07-T4: "a correction enters the incumbent whatever its sign").
7. Trial count (7.8 item 1, family "data"): one gm/trials.csv row for A1 (the all-blocks arm, k = 1), written by the
   coordinator from the job's TRIAL ROW line, with the config hash, engine version, LOCK_v2 id and the A1 panel id.
8. Metadata listing (7.6 step 2, "A metadata job at each lock (free inputs, LOCK_v2, any LSEG lock) lists the first
   date of every series a spec reads"): free inputs and LSEG lock v5 now, from file metadata only
   (tools/bbgq/meta_first_dates.py -> docs/research/batches/META_first_dates_2026-11-27.txt and
   META_lseg_v5_2026-11-27.csv); 13 named series are not in the free inputs (GS1, GS2, GS5, GS10, FEDFUNDS, BAA,
   TWEXMMTH, DTWEXBGS, WALCL and the ALFRED first vintages of CPILFESL, M2SL, PCEPILFE, UNRATE: card inputs, fetched
   before B2). LOCK_v2: the first design date, status and design count of every candidate series and report-line
   series, printed by the A1 job on the PC.
9. Writes: the A1 panel values only to local\work\a1 on the PC (never to the repo or chat); the job prints metadata
   and the registered summary statistics only (tools/bbgq/README.md export whitelist).
Code (2026-11-27, commit 854b724; entry 56729b0 before it): tools/bbgq/lib/a1_panel.py 1.0.0 (candidates, Store over
bbg_panel.Source, free_inputs under gm_engine.Cut, evaluate, build, assert_extension_only, report, trial_row,
save_panel), PC job tools/bbgq/jobs/gm_a1_v1.py, packaged by tools/bbgq/build_engine.py; tests on mock bbgdata stores
and synthetic free inputs (tests/a1_panel_smoke.py, in tests/run_tests.py: extension only, correlation gate, copy /
cut / held back / missing, seal, panel id, no raw value printed, the job in the PC layout stops on a non-LOCK_v2
store before reading a value). Closed while coding: a series that passes every condition but has no month before the
free start is "rejected: nothing to extend" (it is not used); the job stops (prints STOP, reads no value) if the gm
code differs from engine_ref.json, the lock id is not LOCK_v2 or the free inputs differ; when no series is admitted
the report has the free arm only and the A1 panel equals the free panel. NOT RUN: the A1 report needs the Bloomberg
store on the PC (queue: docs/research/batches/A1_BUILD_2026-11-27.md). A1 panel id: to be recorded here after the run.
Corrections after the independent check (docs: CHECK_A1, APPROVED WITH CORRECTIONS; registered 2026-11-27 BEFORE their
code and BEFORE any A1 run; appended, the items above are not rewritten):
- Item 5b, correction ("same instrument" decided per series, not by one template; a registered table in
  a1_panel.py NOT_SAME / NOT_SAME_BEFORE; a listed series stays in the output as REJECTED with the reason):
  | Market | Series | Decision | Reason |
  |---|---|---|---|
  | cm_copper | SPGSICP Index | rejected | S&P GSCI copper rolls LME copper (GSCI contract IC); the free series is COMEX HG (HG=F, CPER) |
  | cm_copper | BCOMHG Index | candidate | BCOM copper rolls COMEX HG, the free series' contract |
  | cm_gasoline | SPGSRBP Index, BCOMRB Index | months before 2006-01 not the same instrument | before 2006 both rolled NYMEX HU (unleaded), not RBOB (RB); the LSEG entry treats gasoline before 2006 as another contract identity (HU). Every month they could add lies before the free start (2000-12), so neither can extend anything |
  | cm_gasoline | XB1 Comdty, XB2 Comdty (block 2) | months before 2006-01 not the same instrument | same reason, applied to the generic RBOB contracts for consistency (closed here; EIA rb starts 2005-10, so this changes nothing in practice) |
  | cm_brent | SPGSBRP Index, BCOMCO Index | candidate (same instrument) | both roll ICE Brent futures (CO); the free series (BNO ETF, NYMEX BZ=F, stooq co.f) holds or settles on the same ICE Brent futures, so it is the same reference contract |
  | eq_us_spx | MXUS Index (dividend yield) | rejected | MSCI USA is not the S&P 500, whose dividend yield the free series is (SPY minus ^GSPC) |
  | eq_de_dax, eq_gb_ftse, eq_fr_cac, eq_jp_nikkei, eq_ca_tsx, eq_au_asx, eq_hk_hsi | MSCI country index (dividend yield) | rejected | the free yield is the Ken French country 'Mkt' portfolio (value-weighted, with minus without dividends; gm/panel.py french_country_usd, gm/signals.py equity_dy); neither the repo, its source notes (macro/fetch_research.py) nor the file header states that this portfolio is an MSCI index, so the same index family is not established and the series are rejected (checked 2026-11-27) |
  Every other block-1 and block-2 candidate: the index or generic contract on the same exchange contract as the free
  series (per-market instrument text in a1_panel.py INSTRUMENT). Block-3 candidates for the 10 equity markets with
  no free dividend yield stay rejected for "no free history to extend". Consequence: block 3 admits nothing.
- Item 4, "Not candidates", addition (LSEG): the source of A1 is LOCK_v2. TESTING_PROTOCOL 7.6 step 2 writes the rule
  "for each Bloomberg series (LOCK_v2, lock id d85a46cb...)", REGISTRATION_3.4 part (c) item 3 registers "the
  extension-only rule of 7.6 step 2 with LOCK_v2 id ...", and 7.4 E15 names "the A1 data rule (7.6 A1) and the LOCK_v2
  reader path; later, the LSEG source (7.10 item 3) ... as data entries" as separate items; LSEG was not a registered
  source when A1 was registered. So LSEG series (LOCK_LSEG_v5), including LSEG contracts 1-2 and dividend yields that
  SPEC_Carry s3 and SPEC_Value s3 allow "from Bloomberg or LSEG", are not A1 candidates. No later run adds an LSEG
  backward extension to the existing pods' A1 panel (it would be a data change made with sight of A1); the A1-style
  exception in the LSEG data entry's item 4 applies only to the inputs that entry names (Curve carry legs, Strip
  reversion strips, T10 strip markets if admitted, card 3 R4, card 5 R1, card 3 R1 cross-check): LSEG enters only
  where its own registered data entry names it, i.e. the new pods and markets.
- Item 6, addition (report lines of TESTING_PROTOCOL 7.3 items 1-2): beside k = 1 and k = 0, the one-month delay
  (config key delay_months = 1, book.py) for every arm and era; the k = 1 flagged share by year 1975-2010 per arm;
  the family x class block table from the k = 1 books (decisive timing) as well as the k = 0 books, each labelled.
- Job hardening (no rule change): the job stops (prints STOP, reads no Bloomberg value) unless a1_panel.py,
  gm_engine.py, bbg_panel.py and bbgdata.py have the sha256 registered in the job (the values in A1_BUILD); it asserts
  the Store's lock id = LOCK_v2; before the Bloomberg candidates it compares the free arm with engine_ref.json
  (per-market sums of |signal| for E, C, V within the reproduction tolerance 1e-6, market months exact) and stops on a
  difference; exception messages are printed with the type and code frames only, numbers with 3 or more decimals
  replaced by <num>. The trial row's note names its parent (CANDIDATE a9466df18b; A1_INCUMBENT 465b5ecd4f).
  Code: c61e6dd (a1_panel 1.1.0 sha256 eb9ef3f7...22ebb5; job gm_a1_v1.py 8955c4e6...14e54ed), smoke cases added
  (well-correlated SPGSICP rejected, BCOMHG admitted, HU months unused, MXUS and MSCI-vs-French rejected, free-arm check,
  scrub, report lines). Reruns: k = 0 reproduction 24/24 difference 0, truncation PASS 8/8 (21 + 37 stages), run_tests
  ALL TESTS PASSED, smoke tests passed, free arm vs engine_ref difference 0 (cloud). gm/ unchanged in this round.
A1 RUN (2026-11-27, PC job gm_a1_v1, report tools/bbgq/results/gm_a1_v1.txt; every hash, lock and free-arm check PASS):
A1 PANEL ID e7f98d4439fccf91f3451bc4b9e78079e3bc2cc2452931363b28520460b6cb43 (LOCK_v2 d85a46cb2853646b, free inputs
378d65b09c23d234, a1_panel-1.1.0). Admitted 4 of 54 candidates; panel changed by 3: corn return 1971-12..2000-07
(SPGSCNP, corr 0.958), gold return 1980-01..2000-08 (SPGSGCP, 0.996), WTI contract 2 1984-11..12 (CL2). NG1 admitted
but adds nothing (NG2 is a first-pull copy). Most first-pull commodity indexes are copies (unusable); copper rejected
(SPGSICP = LME). Block 3 admits nothing. Report (CANDIDATE-x1, net, 1975-2010, k = 1): free SR 1.427, A1 panel 1.439
(dSR +0.012, lb95 -0.028); k = 0 1.469 -> 1.480; one-month delay 1.043 -> 1.052. k = 1 flagged share 0.21 (free) /
0.23 (A1). A1 is a data step, not a test (7.6): the A1 panel is the panel of every later design run from here on.

## X1 outcome (registered 2026-11-27, after the X1 run and BEFORE the E13 code and A1's design run): E13 for natgas, gasoline
Entry 4 of docs/research/registration/REGISTRATION_3.4.md part (c): "X1 outcome (after X1, before A1's design run): for
each energy market whose gate opens, E13 seasonal adjustment; if none opens, an entry saying so." TESTING_PROTOCOL 7.5
row X1 (order of running item 1: "X1 (signals only), before the A1 design run"); 7.4 row E13 "X1 seasonal adjustment of
a market's energy carry, coded only if X1's gate opens for that market (SPEC_Carry s3)".
Run: gm/diag_x1.py (diag_x1-1.0.0), free data (repo cache = the gm-1.2.3 reference inputs), every loader cut at
2010-12-31; output docs/research/batches/X1_2026-11-27.txt. SIGNALS ONLY: no return, no Sharpe, no month after 2010-12.
Signal = the Carry pod's input for each energy market, gm.signals.carry_values = 12 x (F1 / F2 - 1) from the EIA NYMEX
contracts 1 and 2 at month end (the input of both Carry versions: v1 its sign, v2 its rank in class). Window: design
month-ends 1975-01 .. 2010-12 from the first month the signal exists. Gate (registered, 1.3b s5, SPEC_Carry s13): share
of the signal's variance explained by its 12 calendar-month means >= 0.25.
| Market | Signal months | Smallest calendar-month count | Share | Gate |
|---|---|---|---|---|
| cm_wti | 1985-01..2010-12, 312 | 26 | 0.012 | closed |
| cm_natgas | 1994-01..2010-12, 204 | 17 | 0.403 | OPEN |
| cm_heatoil | 1994-02..2010-12, 203 | 16 | 0.178 | closed |
| cm_gasoline | 2005-10..2010-12, 63 | 5 | 0.564 | OPEN |
Rule from now on (E13, registered text of SPEC_Carry s3): for cm_natgas and cm_gasoline, "that market's carry in both
versions becomes carry minus the mean, over all earlier same-calendar month-ends (at least five; no signal before), of
(carry minus its trailing 12-month mean, the 12 month-ends up to and including that month-end)." cm_wti and cm_heatoil:
no change.
Where it applies: E13 sits in the 7.4 feature group (gate: "BASE and CANDIDATE at k = 0 reproduce the fix version's
reference exactly"), so it is a registered config key, "x1_seasonal" = (cm_natgas, cm_gasoline) (gm/config.py
X1_MARKETS), held by A1_INCUMBENT = CANDIDATE + the key (name gm-2.0.3-candidate-x1) and by the A2 challenger (built on
A1_INCUMBENT). BASE (the live paper book, 7.1 item 6) and CANDIDATE (the gm-2.0.3 reference) do not hold it and are
unchanged at k = 0. Both arms of the A1 report (7.6 step 2, CANDIDATE on A1 data against CANDIDATE on free data) and
every later run of the programme (A2 incumbent and challenger, Core book v1, B batches) use A1_INCUMBENT. Engine
version gm-2.2.0 (gm/config.py ENGINE_VERSION).
Closed here (details the registered text leaves open; simplest reading, none chosen from results):
1. The share is the plain (unadjusted) share, 1 - SS_within / SS_total over the window's months, i.e. the R^2 of a
   regression on 12 calendar-month dummies. The "five" of the spec's knob line ("X1 gate 0.25, five months") belongs to
   the adjustment (at least five earlier same-calendar values); the gate statistic is also computed only when every
   calendar month has at least 5 observations (else 'insufficient', gate closed). All four markets meet it (gasoline
   exactly 5).
2. Window from the first month the signal exists (cm_gasoline: EIA contract 2 from 2005-10) to 2010-12; months
   without a signal inside it are skipped, not filled.
3. E13: the trailing 12-month mean needs all 12 month-ends present; "earlier" = strictly before t (s(t) reads only
   months before t, so the rule is point in time); no adjusted value (missing, no position) where the carry or the
   seasonal mean is missing.
4. Consequences (signal facts, stated before the code from the rule itself; confirmed below): an adjusted value needs
   12 months for the first d plus five earlier same-calendar values of d, so cm_natgas's adjusted carry starts about
   six years after its raw start (1994-01) and cm_gasoline's (raw start 2005-10) lies after 2010-12: in design runs
   cm_gasoline holds no Carry position and the CM class has fewer markets with carry (version 2 needs 3).
5. Trial count: X1 is one gm/trials.csv row, family "diag" (7.5: "Each is logged as a design-data run (7.8)"), with
   no Sharpe (signals only).
Code and result (2026-11-27; X1 run and entry c5e8b60, E13 code d8253b2; no performance statistic computed): gm/signals.py
x1_adjust / x1_seasonal (SPEC_Carry s3 formula; synthetic test tests/gm_x1_smoke.py: equals the formula by hand, point
in time, removes a pure calendar pattern, only the keyed markets change); gm/book.py applies it in both the old and the
version path when the config holds "x1_seasonal"; gm/config.py X1_MARKETS, A1_INCUMBENT (config hash 465b5ecd4f, name
gm-2.0.3-candidate-x1), A2 challenger now built on A1_INCUMBENT (name gm-2.2.0-a2-challenger); ENGINE_VERSION gm-2.2.0.
Signal facts (signals only, design months): cm_natgas adjusted carry from 1999-12 (133 months; raw from 1994-01);
cm_gasoline none before 2011 (raw from 2005-10), as item 4 says. Gates: k = 0 reproduction of the reference 24 of 24,
difference 0 (tools/bbgq/results/engine_repro_cloud_2026-11-27_gm-2.2.0.txt; BASE 7651ea6ebc and CANDIDATE a9466df18b
unchanged); truncation test PASS at all 8 cut dates, 21 k = 0 stages and 37 feature stages including the E13 stages
(adjusted carry, A1_INCUMBENT positions and k = 1 book) (results/engine_trunc_cloud_2026-11-27_gm-2.2.0.txt);
tests/run_tests.py ALL TESTS PASSED (results/run_tests_gm_2026-11-27_gm-2.2.0.txt), tests/gm_bloomberg_smoke.py PASSED, tests/bbgq_engine_smoke.py OK. Reference: engine_ref.json numbers unchanged, code block rehashed (old file
engine_ref_gm-2.1.0.json).

## data: LSEG registered as a source for history (registered 2026-11-27, BEFORE first use): TESTING_PROTOCOL 7.10 item 3
Registered data entry (no rule change; no performance statistic of any LSEG-sourced path has been computed). LSEG
Workspace / Datastream workbooks L1a-L16f saved on the user's PC become a registered HISTORY source. Steps of 7.10 item 3:
(1) reader with as-of access: lsegdata-1.0.0 (tools/lseg/lsegdata.py, sha256 0d1b500d...16198de) + config CSVs (hashes
in the lock); (2) data check and contract identity: jobs lseg_check_v3, lseg_ident_v1-v4, lseg_contract_v3 (reports in
tools/bbgq/results), status docs/research/lseg/IDENTITY_STATUS.md; (3) lock: docs/research/lseg/LOCK_LSEG_v5.json, lock
id 90322681b9f989cc24393ae7de4fe24bf5af2f32074ffa6400b1cbed09c4074c (job lseg_build_v5, 2026-11-26), 2011+ sealed;
(4) weekly refresh job: lseg_weekly_v1 (continuous series; see item 6 for contracts); (5) licence statement:
docs/research/lseg/LICENCE_STATEMENT.md (user, 2026-11-24).
1. History and seal: observations dated <= 2010-12-31 are the design part; later ones are sealed (holdout key or live
   flag only; every attempt logged). As-of: an observation is known at its date plus the delay of lseg_live_sources.csv
   (market closes and settlements 0 days; economic series 45 / 60 / 90 days).
2. Contract identity (closed here: LSEG returns no contract calendar on this licence, L11; the calendar is not pulled):
   a. Contract-level prices carry their identity in their code. Pulled for the roots that need contracts beyond position
      2: CL, LCO, RB, SI, HG, PL, C, W, S, SB, CT, LC (monthly month-end settlements, Datastream "<RIC>" form; Brent in
      the HistoricalPricing form) and the strips ED (1982-2012), FEI (1999-2012), daily. Check (lseg_contract_v3):
      continuous c1/c2 month-ends match one contract whose delivery agrees with LSEG's TR.ExpiryDate identity in 99-100%
      of matched months (sugar 95%). Design deliveries only (to 2012); contracts delivering 2013 and later are pulled in
      the same forms after the freeze, for the holdout and live record.
   b. Positions 1-2 of every HistoricalPricing root: identified per month-end by the TR.ExpiryDate dated series of c1 /
      c2 (L11/L12), except platinum (no series).
   c. Continuous positions of NG, HO, GC, KC (not pulled as contracts): lseg_rules-1.1.0 (tools/lseg/lseg_rules.py,
      sha256 56869991...cc42da9) LISTING models, fitted by lseg_ident_v4 on design evidence (agreement 100 / 99.5 /
      100 / 100% at every observed depth); a contract is held through its expiry day; expiry = observed TR.ExpiryDate
      where shown, else the exchange rule. The fit is an identity fact read from prices and expiry dates, not a
      performance choice; no return was computed.
   d. Not identified (hold nothing where a spec needs identity, SPEC_Curve_carry s3, 7.6 step 8): short sterling and
      Euroswiss strips (no expired-contract codes on LSEG), gasoline before 2006 (HU), copper before 1988, cotton and
      cattle contracts of the 1970s (L16f probe: none in either form), Euribor before 1999 (did not exist).
3. Coverage facts (data availability, not results): Curve carry design months with both legs priced (front >= 3 months
   out and the same month a year later): HG 100% (from 1988-07), CT 96%, SB 86%, CL 80%, C 79%, SI 78%, RB 76%, S 64%,
   W 40%, LCO 37%, PL 19%, LC 13% (the far leg is mostly not yet listed); strips: all eight quarterly contracts priced
   on 5,475 of 5,480 Eurodollar days 1990-2010 and 3,149 of 3,149 Euribor days 1999-2010.
4. Scope: LSEG serves the inputs the specs list as LSEG (Curve carry legs, Strip reversion strips, T10 strip markets if
   admitted, card 3 R4 forward EPS, card 5 R1 fronts, card 3 R1 deposit-rate cross-check). It never replaces a free-data
   series the engine already uses, except by the A1-style rule of 7.6 step 2 (same instrument, extend backwards only,
   overlap correlation >= 0.95 up to 2010-12), applied per series and listed in the run that uses it.
5. Excluded series: lseg_exclusions.csv (wrong series CEDCS00, LSSCS00, MBACS00, LESCS00, GSPTTOT; Moody's after 2019).
6. Live (not yet open): LIVE_START is set in a later data entry, after the weekly file adds the current contract codes of
   every LSEG-sourced leg (lseg_weekly v2) and its first ingest; until then no LSEG-sourced pod runs live.
Usage: not separately measured (done in the coordinator session, no subagent).

## gm-2.1.0 feature version (registered 2026-11-24, BEFORE the code): E6-E11, E14
Feature version (no change to BASE or CANDIDATE at k = 0). Registered in docs/research/global_macro/TESTING_PROTOCOL.md
section 7.4 rows E6-E11 and E14 with 7.3 items 1-3, 5, 6 and 7.7 (step 3.4, 2026-11-23); this is entry 2 of
docs/research/registration/REGISTRATION_3.4.md part (c). The fix version gm-1.2.3 (E1-E5, entry 1) is done (afca6b2,
d68c0d6, c27d9d2). Each item below is the registered text (quoted where possible); none is chosen from results, and none
is revisited after them. Not in this version: E12, E13, E15, the LSEG source, the pod builds (Curve carry, Strip
reversion, the card rule-layer engine of part (c) item 6), and every diagnostic run (7.5).
1. E6 "k = 1 return form of 7.3 item 2 with flags" (7.3 item 1: decisive timing is k = 1). 7.3 item 1: "a position
   decided at the close of month-end t is traded at the close of the first trading day after t and held to the close of
   the first trading day after month-end t+1. Reported beside it: k = 0 (the engine's same-close form, book.py run,
   timing.py k = 0) and the one-period (one-month) delay of WORKFLOW s5." 7.3 item 2: "k = 1 return of market m for the
   holding decided at t: the panel's monthly excess return of month t+1, plus the price return of m on the first trading
   day of month t+2, minus the price return of m on the first trading day of month t+1 (carry and dividends accrue
   monthly, as timing.py assumes). It applies where a daily price of m exists on both days. Where it does not, the k = 0
   monthly return is used and the market-month is flagged; the result sheet reports, by year, the share of gross position
   flagged. Costs are charged as today."
2. E7 "Version-grid machinery: each version computed as a complete pod, pod position = equal-weight mean of version
   positions at the unscaled stage, a missing version counted as 0 (SPEC_Trend s3 step 6); Trend 16, Economic trend sign
   shape, Carry versions 1/2 as separate signals, Value version 2". Grids as the approved specs fix them (section 6 of
   each): Trend v1-v4 lookback 1/3/6/12 months, sign, hybrid volatility; v5-v8 the same with m36; v9-v12 graded (cap 2),
   hybrid; v13-v16 graded, m36 (SPEC_Trend s3 steps 1-6). Economic trend v1 f(z) = tanh(z / 2) (today), v2 f(z) =
   sign(z) (SPEC_Economic_trend s3 step 8). Carry v1 directional w = sign(carry), v2 cross-asset w = rank in class
   (SPEC_Carry s3; "this reproduces today's half-and-half exactly"). Value v1 as coded; v2 bonds yield(t) - yield(t-60
   month-ends), currencies minus the deviation of q(t) = ln USD value(t) + cumulative (local CPI yoy - US CPI yoy) / 100
   / 12 from its expanding mean (at least 60 months of q), equities as v1 (SPEC_Value s3). Each version: position = w x
   0.40 / vol, divided by the count of markets in the class with a position that month; Trend versions use their own
   volatility (vol_v), every other pod the CANDIDATE hybrid estimate. 7.6 step 3 defines the A2 challenger ("CANDIDATE
   with Trend 16 versions, Economic trend 2, Carry 2, Value 2"): its config is written here; it is not run.
3. E8 "Weekly tranche engine of 7.3 item 6" (registration part (c): "NYSE calendar, offsets 0/5/10/15, k = 1 trades,
   cut"). 7.3 item 6: "tranche j = 0, 1, 2, 3 decides on trading day 5 x j after the month's last trading day. Trading
   days = days the New York Stock Exchange is open; a market without a price that day uses its last price ... Each
   tranche holds a quarter of the pod from the close of the trading day after its decision day (k = 1) to the same point
   after its next decision day. Decisions dated after 2010-12-31 do not exist (tranches 1-3 of month-end 2010-12 decide
   in January 2011); holdings of tranches 1-3 decided in December 2010 end at the 2010-12-31 close. Monthly design runs
   use tranche 0 only. The tranche form runs only in the weekly-implementation check (1990-2010, reported). In it, a
   market without daily data holds its tranche-0 position all month and is flagged ... coverage is reported." Card 4
   R1-R4 and Curve carry have no tranches (registered exceptions).
4. E9 "Component masks (pod x class x version) so that the Core book holds only Core parts and the shadow book the
   rest; Core book at equal risk: each Core part's summed scaled-block return is rescaled to unit volatility (trailing
   36-month realised volatility, lagged one month, as the block scaler) and weighted 1/n before the book scaler (book.py
   family weights alone give a 4-block part up to about twice the risk of a 1-block part)". Core parts (7.2 item 5, 7.6
   step 6): Trend (all classes and versions); Carry currencies version 2 plus energy versions 1 and 2; Value equities
   (both versions). Shadow: Economic trend; Carry currencies version 1 and bonds (both versions); Value bonds and
   currencies (both versions). "Core book v1 = the Core parts at equal risk as defined in 7.4 E9, 10% target, the
   engine's caps."
5. E10 "Test code: alpha bootstrap (7.7 T1) in gm/stats.py; placebo engine (7.7 T3) for monthly signals, rule states
   and date rules; non-inferiority decision for hygiene (7.7 H1-H4)". T1: "Intercept of the least-squares regression of
   the pod's monthly net return on the Core book's monthly net return over the window. One-sided p for H0 alpha <= 0
   from the centred stationary bootstrap: whole months, mean block 6, 10,000 resamples, seed 20261101, the regression
   re-fitted in every resample; p = share of resamples with (alpha_b - alpha_hat) >= alpha_hat"; Holm-adjusted p < 0.025
   over the Core-eligible systematic pods. T2: alpha of T1 with every cost doubled > 0. T3: "1,000 placebos, seed
   20261101. Monthly pods and state rules: the score array (before division by volatility) of all markets moved jointly
   in 12-month blocks in random order (blocks aligned to the window's first month, the last part-block kept), then
   re-sized with each month's own volatility, scalers and caps, same costs. Card 4 R1-R4: each window moved to a random
   start in the same calendar year (R1, R3) or month (R2, R4), same length in trading days, gates re-read at the new
   dates"; pass: "share of placebos with net Sharpe >= the pod's < 0.05". T4: test 5 on the combined book (Core book +
   pod at lambda 0.5, rescaled to 10% by its trailing 36-month realised volatility, lagged one month) against the Core
   book alone. H1 "one-sided 95% lower bound of dSR (paired stationary bootstrap of section 2, pooled design window) >
   -0.10; H2 dSR at twice the costs, reported; H3 tail test 5 between the two books; H4 (A3 only) the item's own target,
   point estimate ... Pass = H1, H3 and, in A3, H4."
6. E11 "Spread pods: joint caps (a currency's whole Strip contract vector multiplied by the smallest ratio cap_j /
   abs(x_j); Curve carry's two legs share one cap from the front leg's hybrid volatility); per-instrument gross weight
   (3-month contracts at 0.25/1.9 of notional)". Why (7.4): "book.py clips each column alone, which breaks level
   neutrality (SPEC_Strip_reversion s5; SPEC_Curve_carry s5; CHECK_3.2_B s4)". Machinery only: no spread pod is built.
7. E14 "Daily S&P excess return for card 4 (spec s3: ^GSPC daily price return + the panel's monthly carry part spread
   over trading days)". SPEC_Card4 s3: "e(d) = ^GSPC price return of day d + c(m) / N(m), where c(m) = panel eq_us_spx
   monthly excess return minus the ^GSPC monthly price return ... and N(m) = trading days in m. So a rule held all month
   earns exactly the panel's monthly excess return."
8. E5 in every new path (part (c) item 2: "E5's seal and holding cut are built into each new path in this entry"):
   7.3 item 5, every holding of the k = 1, tranche and daily paths ends at the close of 2010-12-31 at the latest; no
   price or statistic dated after 2010-12-31 is read; "under k = 1 the decision at month-end 2010-12 is never traded; the
   holding decided at month-end 2010-11 ends at the 2010-12-31 close (the move to 2011-01-03 is not read)"; card 4
   windows that would run into 2011 end at the last trading day of 2010. Each new path's output passes gm/seal.py
   check_output.
Version names: the engine version is gm-2.1.0 (gm/config.py ENGINE_VERSION). BASE stays gm-1.2.3 and CANDIDATE
gm-2.0.3-candidate (nothing changes at k = 0; gm/run.py VERSION stays the BASE name gm-1.2.3). The A2 challenger config
is named gm-2.1.0-a2-challenger. No rule, weight, threshold or cost of BASE or CANDIDATE changes.
Gate (7.4 "Gate for E6-E14", part (c) item 2): BASE and CANDIDATE at k = 0 reproduce the gm-1.2.3 reference
(tools/bbgq/engine_ref.json) exactly, 24 of 24 items, difference 0; the truncation test passes at all 8 cut dates,
including the k = 1, tranche and daily paths (and the grid, Core and shadow positions) cut at each date; tests pass
(tests/run_tests.py with a new synthetic-data test of every item). NO PERFORMANCE STATISTIC OF ANY NEW PATH IS COMPUTED
IN THIS VERSION: no return, Sharpe, drawdown, hit rate, alpha, p-value or placebo result of any k = 1 form, version,
grid, tranche, Core or shadow book or pod, on real data, in any period. On real data only the k = 0 reproduction and
the truncation test (positions, signals and value differences across cut dates) are run. Every test of the new
statistics runs on synthetic data with known answers. No gm/trials.csv row (nothing is a trial). The live paper ledger
and the holdout are untouched.
Closed here, before the code (details the registered text leaves open; simplest reading consistent with the specs):
1. NYSE calendar (E6, E8, E14): the NYSE open days are the dates of the daily ^GSPC closes in the free daily file
   (gm/daily.py EQ_DAILY, from 1970-01-02), the engine's only record of NYSE days; it includes the special closures
   (e.g. 2001-09-11 to 09-14). "Month-end" = the month's last NYSE day; "first trading day" = its first NYSE day.
2. E6 price return of m on a day = gm/daily.py build()'s daily return of m on that day turned into a price return
   (bonds and notes: -duration x yield change, already a price return; every other market: exp(log return) - 1); a day
   without a value (no price, or removed by daily.py's 25% filter) has no price, so the market-month is flagged and
   earns the k = 0 return. Positions, signals, scalers, caps and costs are the same under k = 0 and k = 1: only the
   return a holding earns changes (the block and book scalers keep reading the k = 0 returns, which are known at the
   decision close; the k = 1 return of the last holding is not). Cost timing as today (the same cost series, same
   lag). Holding cut: where the first trading day of t+2 lies after the seal (or after the last day of a truncated run),
   the holding ends at the close of month-end t+1: return = R(t+1) - price return of the first trading day of t+1, not
   flagged. Months whose first trading day is missing from the calendar (before 1970) are flagged.
3. E7 configs: a config key "grid" ({pod: versions}); absent = today's single form, so BASE and CANDIDATE are unchanged.
   A missing version adds 0; a market-month where no version has a position holds no position (missing, as today), so
   block starts are unchanged. Each version counts its own markets with a position (n_v). The alternative-commodity
   30% cap (inactive while E1 is off) applies to the averaged pod. Trend vol_v: "hybrid" = CANDIDATE's vol parameters,
   "m36" = vol.py m36; the per-market cap uses the config's engine volatility (SPEC_Trend s5: CANDIDATE hybrid). Economic
   trend sign shape: f is applied where tanh(z / 2) is applied today (FX: to local minus US theme; commodities: to the
   four-country mean); both shapes come from one pass over the themes. Value v2 currencies: CPI as v1 (carried at most
   18 months, lagged 1 month); the cumulative inflation gap starts at the first month both CPIs exist and a month
   without a gap adds nothing; q is missing where the USD value is missing; the expanding mean is over all q values up
   to and including t. Carry: v1 = sign of carry through the "dir" form, v2 = cs_rank; whenever components or a grid are
   used, Carry is computed as these two versions (equal to the half-and-half form; checked on synthetic data, and on
   real positions in the result commit).
4. E8: decision day d_j(t) = the (5j)-th NYSE day after month-end t (j = 0: month-end t); the holding runs from the
   close of the NYSE day after d_j(t) to the same point after d_j(t+1). Tranche j's decision panel X_j(t) = R(t) - pr(m,
   month-end t-1 -> d_j(t-1)) + pr(m, month-end t -> d_j(t)) and its earned return Y_j(t+1) = R(t+1) - pr(month-end t ->
   d_j(t)+1 day) + pr(month-end t+1 -> d_j(t+1)+1 day), where pr(a -> b) = the ratio of m's last daily price at or before
   b to its last daily price at or before a, minus 1 ("uses its last price"); carry accrues monthly, as for k = 1.
   Tranche 0 is exactly the E6 monthly k = 1 path (its flags included), so the monthly design run is tranche 0. Price
   trend, cross-sectional momentum and every volatility estimate of tranche j read X_j and the daily EWMA at d_j(t)
   (the last daily value at or before it); Economic trend, Carry and Value use their month-end t values (all published
   by d_j(t)). A market has daily data for label t if its first daily price is at or before month-end t-1 (decided by
   the past only, so the rule is truncation-safe); a market without daily data uses R(t) in X_j, earns tranche 0's k = 1
   return and holds tranche 0's final position (overwritten after the caps), flagged. Each tranche is a full book run
   with its own costs; the tranche form's return = one quarter of the sum of the four tranche returns (a tranche without
   a return that month adds 0). Decision days after the seal do not exist (no position); holding ends are capped at the
   seal close.
5. E9: a component = (pod, class, version), versions numbered as the grids (a config without a grid has one version per
   pod, except Carry, always split into v1 and v2 for masks). Component position = its term p_v / V in the pod average,
   so the Core and shadow components partition the pod. Masked block = the sum of a class's masked components, scaled
   by the block scaler (36 months, at least 24, lagged, multiplier capped at 50). Part return = the sum over its blocks
   of the scaled block position's return r_b(t) x k_b(t-1) (book.py's blocks table records r_b(t) x k_b(t); the part
   scaler needs the return of the position it scales); part scaler = the block scaler's convention (36 months, at least
   24, lagged one month, capped at 50); weight 1/n with n = the number of parts in the book (3 for the Core book),
   constant. Then the book scaler, the per-market cap, the gross cap and costs exactly as book.run; family shares are not
   used. Shadow book: the same construction over the shadow parts (Economic trend; Carry shadow; Value shadow). BASE's
   cross-sectional momentum is not a component.
6. E10: the bootstrap index matrix is gm.stats._stationary_idx(T, 10000, 6, 20261101) (the registered section 2
   bootstrap); p = (number of resamples with alpha_b - alpha_hat >= alpha_hat) / 10,000, as registered ("share"); the
   count is returned too (tools/power used (count + 1) / 10,001, as paired_sr_test does; the test checks the counts
   agree). A zero Core book (7.6 step 6: "alpha against a zero book (the pod's own mean)"): beta 0, alpha = mean. The
   window is the common months of the two series. Placebo: the window's months are cut into 12-month blocks from its
   first month (the last part-block kept), the blocks are put in random order by numpy default_rng(20261101).permutation,
   drawn in sequence, 1,000 placebos; the permuted array is every version's score or rank weight (before x 0.40 / vol),
   rows inside the window only, all markets jointly; p = (placebos with net Sharpe >= the pod's) / 1,000 on the window;
   pass p < 0.05. Date rules: each window's entry is redrawn uniformly among the NYSE days of its calendar year (R1, R3)
   or month (R2, R4), length kept in trading days, cut at the seal close; the caller re-reads the gates. H1-H3: H1 = the
   lb95 of gm.stats.paired_sr_test on the common pooled window > -0.10; H3 = check 5 of gm.protocol.decide (max fall not
   more than 2 points worse, worst month not more than 1 point worse); identical books pass. T4: the combined book is
   rescaled; the Core book is taken as run (its own book scaler is the same convention); common months.
7. E11: config key "cap_groups" = list of {"members": [...], "cap_from": None or a member}; a group's ratio = min(1,
   min over members with a position of cap_j / abs(x_j)), cap_j = the per-market cap of j (or of cap_from for every
   member); all members are multiplied by it; columns outside a group clip as today; no group = today. Gross weight:
   config.STRIP_GROSS_WEIGHT = 0.25 / 1.9 through the existing "gross_weights" config key.
8. E14: price return of day d = ratio of consecutive ^GSPC closes minus 1; c(m) = panel eq_us_spx(m) minus the SUM of
   the daily price returns of m (the reading that makes "a rule held all month earns exactly the panel's monthly
   excess return" true); N(m) = number of ^GSPC days in m; no value in a month without a panel return or without daily
   closes; no day after 2010-12-31.
9. Truncation horizons for the new stages: positions and signals compare months <= T; a k = 1 or tranche return or a
   tranche position whose holding or decision day falls after T in the full run is cut at T in the cut run (the holding
   cut rule), so these compare months <= T - 1 (all months at T = 2010-12-31, the seal); daily e(d) compares days <= T.
Closed while coding (before any real-data run of a new path; simplest reading, none from results):
10. E9 active months of an equal-risk book: months with a scaled part return r_P(t) x k_P(t), the convention of
    book.py's blocks table (r x k) for the old book. Found on synthetic data: counting months from the first scaled
    BLOCK return let the book scaler read about 24 warm-up months of exact zeros (while the part scalers warm up), so
    its 36-month volatility was 0 and the first positions were infinite (then clipped to every market's cap).
11. E8 labels before the calendar's first month (before 1970) or whose month-end lacks a neighbour: X = R, the market
    earns tranche 0's return and holds tranche 0's position, flagged (as "no daily data"). Tranches 1-3 of a label whose
    decision day lies after the seal hold no position (their positions are missing at 2010-12).
12. E7 the version path builds the components of the four pods even where a config's family share is 0 (a parts book
    can hold them); the ordinary book still drops a family with share 0 (BASE xsmom 5%, CANDIDATE xsmom 0). Trend
    version "m36" = gm/vol.py m36 whatever the config's own model; "hybrid" = CANDIDATE's vol parameters (equal to the
    config's estimate when the config uses them, then reused).
13. E10 the placebo runner (gm/book.py placebo_net_fn) runs the pod itself on the same version path with the identity
    map, so pod and placebos share one code path; a date map covers the months from the window's first month to the
    last design month.
14. Code layout: gm/execution.py (calendar, E6, E8, E14), gm/book.py (E7 version path family_positions_v, E9
    mask_components and the parts book, E11 cap_positions; run() keeps today's code path when no new option is used),
    gm/stats.py (E10), gm/signals.py (econ_versions, value_v2), gm/vol.py (daily volatility sampled at a given day),
    gm/config.py (grids, A2_CHALLENGER, CORE_PARTS, SHADOW_PARTS, STRIP_GROSS_WEIGHT, test constants,
    ENGINE_VERSION). Engine runner tools/bbgq/lib/gm_engine.py 1.2.0 (feature paths and their truncation stages);
    tools/bbgq/engine_repro_cloud.py (k = 0 reproduction in the cloud, PASS / FAIL and differences only);
    tools/bbgq/engine_ref.py --rehash (rewrites the reference's code block only after a 24 of 24, difference 0 run).

Result (2026-11-24/25, free data, design months only; code commit 9efa371; inputs = the repo cache, the same files as
the gm-1.2.3 reference). No performance statistic of any new path was computed, printed or logged; on real data only
the two gate runs below were made.
1. k = 0 reproduction (tools/bbgq/engine_repro_cloud.py -> tools/bbgq/results/engine_repro_cloud_2026-11-24_gm-2.1.0.txt):
   BASE and CANDIDATE reproduce the gm-1.2.3 reference 24 of 24 items, largest difference 0.0 (statistics, per-year
   book returns, positions, volatility, family positions, signals, market months). REPRODUCTION PASS.
2. Truncation test (tools/bbgq/engine_trunc.py --features -> tools/bbgq/results/engine_trunc_cloud_2026-11-24_gm-2.1.0.txt):
   PASS at all 8 cut dates (1980-06 ... 2010-12): the 21 k = 0 stages (BASE, CANDIDATE) 0 differing cells end-to-end
   and alone; the 34 feature stages (NYSE days; Economic trend sign shape and Value v2 signals; k = 1 returns and flags;
   k = 1 book returns of BASE, CANDIDATE and the A2 challenger; the challenger's positions, volatility and family
   positions; positions, part returns and k = 1 returns of the equal-risk Core and shadow books; panel, holding
   returns, positions and flags of tranches 1-3 and the tranche form; card 4 daily excess return) 0 differing cells
   end-to-end and alone, every input cut at the loader. Control: for the stages compared up to T - 1, month T itself
   differs between the full and the cut run (the holding cut bites; e.g. 1998-06: 38 k = 1 return cells, 44-65 cells
   per tranche panel / holding return / position), except the tranche flags, which depend only on when daily data
   start. Positions only, real data: Carry v1 + v2 averaged equals the half-and-half family position of CANDIDATE
   (largest difference 1.4e-14, no missing-pattern mismatch), as SPEC_Carry states.
3. Tests: tests/run_tests.py ALL TESTS PASSED (420 checks; tests/gm_feature_smoke.py adds 67 synthetic-data checks:
   tools/bbgq/results/run_tests_gm_2026-11-24_gm-2.1.0.txt); tests/gm_bloomberg_smoke.py PASSED;
   tests/bbgq_engine_smoke.py BBGQ ENGINE SMOKE OK (packaged engine reproduces the reference 24 of 24, truncation at
   1995-12 PASS, Bloomberg adapter on mocks, output whitelist clean).
4. Reference: every number of tools/bbgq/engine_ref.json is unchanged (made 2026-11-24 by gm-1.2.3); only its code
   block (gm file hashes, gm commit 9efa371, engine helper gm_engine-1.2.0) was rewritten by engine_ref.py --rehash
   after a 24 of 24, difference-0 run; the previous file is kept as engine_ref_gm-1.2.3.json.
5. Version strings: gm/config.py ENGINE_VERSION = gm-2.1.0; BASE name gm-1.2.3 and CANDIDATE gm-2.0.3-candidate
   unchanged (config hashes 7651ea6ebc / a9466df18b, as in the reference); gm/run.py VERSION stays gm-1.2.3 (the BASE
   name, nothing changes at k = 0); tools/bbgq/lib/gm_engine.py VERSION gm_engine-1.2.0. No gm/trials.csv row.
Not built here (as registered): E12, E13, E15, the LSEG source, the Curve carry and Strip reversion pods (E11 is the
cap machinery only), the card rule-layer engine (rule states, entry versions, netting; E10's mover and move_rows are
its placebo tools), every diagnostic of 7.5. The PC engine is not redeployed in this version (the packaged copy is
built and checked by tests/bbgq_engine_smoke.py; a PC run of gm_repro with the new lib is the next PC step).

## gm-1.2.3 and gm-2.0.3 candidate (registered 2026-11-24, BEFORE the code change): E1-E5
Fix version (may change design numbers). Registered in docs/research/global_macro/TESTING_PROTOCOL.md section 7.4 rows
E1-E5 and 7.3 item 5 (step 3.4, 2026-11-23); this is entry 1 of docs/research/registration/REGISTRATION_3.4.md part (c).
Each item is the registered text; none is chosen from results, and none is revisited after them.
1. E1 gm/config.py (flags), read by gm/signals.py and gm/panel.py: Bloomberg switches OFF by default, by registered
   config flags: Value's Bloomberg equity composite; Carry's farthest-contract commodity curve carry; the alternative
   commodity columns (until charter D1 admits a market through A3); Bloomberg growth surprise. Why: different measures
   on different markets, switched on by which tickers load (register D4-D6, D16); a Bloomberg-only input cannot run
   live (rule 7). With no Bloomberg file present (the cloud and free-data case) E1 alone changes no number; this is
   shown before the other items are coded.
2. E2 gm/bloomberg.py EQ_INDEX: remove the mappings eq_eu_stoxx50 -> "MXEM Index", eq_us_ndx -> MSCI USA, eq_us_r2k ->
   MSCI USA; every remaining mapping (a local index to the MSCI index of the same country) is used only if the A1 rule
   of 7.6 step 2 admits the series. Why: code defect (NOTES_3.1_agent_A item 3; CHECK_3.2_A s4 item 12). Inactive on
   free data.
3. E3 gm/signals.py: CPI as-of rule: a country whose OECD CPI series is quarterly enters a quarter's value at the end
   of the month after the quarter ends; oecd_sdmx raises an error instead of returning an empty table when the csv
   cannot be parsed; a metadata job lists, per country, monthly or quarterly and the first date (metadata only, design
   rows only). Why: look-ahead (SPEC_Economic_trend s3; CHECK_3.2_A s4 item 7: a parse error silently moves every
   country to FRED). Found while reading the code before this entry: the current parser reads a quarterly period
   "YYYY-Qn" as the FIRST month of the quarter (pandas), so a quarterly value would enter before its quarter ends.
4. E4 gm/signals.py, Value, the 7 non-US equity markets (Germany, UK, France, Japan, Canada, Australia, Hong Kong; Ken
   French country files): the trailing 12-month dividend yield used at month t is the one ending at t-12 (design and
   live alike); US (SPY) unchanged. Why: the live Ken French file can be up to 12 months stale (ffill limit 12) while
   the design run used month t (CHECK_3.2_A s4 item 5); using the bound means live is never staler than the backtest.
   Reported: the lag-0 form, kept as a flag (default = the registered lag-12 form).
5. E5 seal and holding cut (7.3 item 5): every holding period of every pod, tranche, rule and diagnostic ends at the
   close of 2010-12-31 at the latest. No price, settlement or statistic dated after 2010-12-31 is read, printed or used
   before the holdout. Under k = 1 the decision at month-end 2010-12 is never traded; the holding decided at month-end
   2010-11 ends at the 2010-12-31 close (the move to 2011-01-03 is not read). Why: sealed days were reachable through
   k = 1, tranches and forward windows (checks A item 9, C item 3; register D15). This entry covers the paths that exist
   now: the monthly k = 0 book (gm/book.py), the existing trade-delay diagnostic (gm/timing.py) and the engine runner
   (tools/bbgq/lib/gm_engine.py); the k = 1, tranche and daily paths are built in entry 2 with the cut built in. A guard
   and a test fail if any design output has a date after 2010-12 or uses an input dated later. The live run
   (gm/run.py) and the one-shot holdout run (gm/holdout.py) are not design runs and say so explicitly.
VERSION gm-1.2.3 in gm/run.py; config names gm-1.2.3 (BASE) and gm-2.0.3-candidate (CANDIDATE). No other rule, weight,
threshold or cost changes.
Gate: the truncation test passes at all 8 cut dates for BASE and CANDIDATE on free data; tests pass
(tests/run_tests.py, tests/bbgq_engine_smoke.py, tests/gm_bloomberg_smoke.py); the current reference (gm-1.2.2) is
reproduced 24/24 before the change. Reported once: design-period statistics before and after (net Sharpe, mean, vol,
worst drawdown; BASE and CANDIDATE; 1975-2010 and 1990-2010). Logged in gm/trials.csv as family "fix" (one row per
config, not a selection trial). New reference tools/bbgq/engine_ref.json (old one kept as engine_ref_gm-1.2.2.json).
Live paper ledgers: untouched (workflow disabled); the next live run restates under the new version name. Holdout not
run. The PC engine is redeployed when PC jobs that import pandas run again (7.4 precondition).

Result (2026-11-24, free data, design months only; inputs = the repo cache, the same 239 files as the gm-1.2.2
reference, which the cloud reproduced 24/24 before the change; code commit d68c0d6): truncation test PASS at all 8 cut dates
(1980-06 ... 2010-12), every stage (21 of 21), BASE and CANDIDATE, 0 differing market-months
(tools/bbgq/results/engine_trunc_cloud_2026-11-24_gm-1.2.3.txt). Which item moves numbers (engine fingerprint, 24
items, vs the gm-1.2.2 reference): E1 + E2 + E3 with E4 at lag 0, unsealed engine 24/24 identical (E1 alone changes no
number on free data, nor do E2 and E3); the same sealed (E5) 24/24 identical; gm-1.2.3 sealed vs unsealed 24/24
identical. Only E4 changes numbers: Value's signal for the 7 non-US equity markets and everything that follows from
it (other signals, volatility estimates and market months identical). So the reported lag-0 form of E4 has exactly
the gm-1.2.2 statistics (the "old" column). Net of costs, old -> new:
| Config | Period | Sharpe | Mean %/yr | Vol %/yr | Worst drawdown % |
|---|---|---|---|---|---|
| BASE gm-1.2.2 -> gm-1.2.3 | 1975-2010 | 1.222 -> 1.226 | 12.34 -> 12.46 | 10.10 -> 10.17 | -19.9 -> -21.0 |
| BASE gm-1.2.2 -> gm-1.2.3 | 1990-2010 | 1.452 -> 1.469 | 14.27 -> 14.47 | 9.83 -> 9.86 | -12.5 -> -12.3 |
| CANDIDATE gm-2.0.2 -> gm-2.0.3 | 1975-2010 | 1.456 -> 1.461 | 14.27 -> 14.38 | 9.81 -> 9.84 | -16.9 -> -16.8 |
| CANDIDATE gm-2.0.2 -> gm-2.0.3 | 1990-2010 | 1.608 -> 1.620 | 16.23 -> 16.38 | 10.09 -> 10.11 | -16.9 -> -16.8 |
E3 metadata (tools/bbgq/cpi_freq_meta.py -> tools/bbgq/results/cpi_freq_meta_2026-11-24.txt): the cached
oecd_cpi_yoy.csv holds monthly rows only (19 countries, 0 quarterly; macro/fetch_research.py requests frequency M), so
the quarterly as-of rule is built and tested on synthetic rows but INACTIVE on this file; it acts if quarterly rows ever
arrive. Australia has OECD rows only after 2010-12 and New Zealand none, and neither has a FRED fallback file, so
neither has CPI in design months (unchanged; a new CPI source would be a data entry). Every other country: OECD monthly
from 1990-01, FRED monthly before.
Closed here (details the registered text leaves open; simplest reading, not chosen from results):
1. E1: the four switches are module-level registered constants (gm/config.py BBG_SWITCHES), not keys of the BASE /
   CANDIDATE dicts, because the panel and the signals are shared by both configs. Growth surprise off = an empty series
   (the theme is unused anyway: ECON_THEMES has no growth and GROWTH_SOURCE stays 'off'). The Bloomberg excess-return
   indexes of the 16 panel commodities are not an E1 switch: they are the A1 data swap (7.6 A1, E15).
2. E3: a quarterly value sits on the quarter's last month and is carried two more months; with the callers' existing
   one-month publication lag (Economic trend lag 1, Value shift 1) it enters at the end of the month after the quarter
   ends and stays until the next quarter enters. Where a country has both, its monthly value wins month by month. A
   period that is neither YYYY-MM nor YYYY-Qn, or any read error, raises OECDParseError; a MISSING file still gives an
   empty table (the registered text names the parse error only). The metadata listing counts rows up to 2010-12 only
   and shows a first date only if it is in the design period; it also lists the FRED fallback's spacing.
3. E4: the lag-12 value at t is exactly the 12-month sum ending at t-12, with no carry-forward (the old 12-month
   carry-forward stays only in the lag-0 form), so a file that does not reach t-12 gives no value. Only Value changes:
   equity carry (not in the book) keeps the lag-0 form; the Bloomberg-composite path (switched off) ranks the same
   lagged yield. Flag: gm/config.py VALUE_DY_LAG (12); value_values(dy_lag=0) gives the reported form.
4. E5: a design run is every run except gm/run.py (live) and gm/holdout.py (the one-shot holdout), which pass
   seal=None; gm.book.run seals by default (inputs after 2010-12-31 are dropped, not masked; outputs end at 2010-12 and
   are checked by gm/seal.py check_output). Under k = 0 the decision at month-end 2010-12 is computed but earns
   nothing, and its trading cost (charged in 2011-01) is not charged. The engine runner (gm_engine 1.1.0) cuts every
   loader at 2010-12-31 in a design run and stops if an input dated later reached the engine; the truncation test's
   full run is therefore sealed and its 2010-12-31 cut passes by construction (the unsealed comparison above, 24/24,
   stands in for that cut's old meaning). gm/timing.py (delay diagnostic, an existing path): days after 2010-12-31 are
   dropped and a delayed holding ends at the 2010-12-31 close at the latest; this changes only that diagnostic's
   2010-12 month for delays k > 0 (it used to read k days of January 2011).
5. gm/trials.csv rows: from the sealed engine books with gm.stats.summary, as for the gm-1.2.2 rows.
Tests: tests/run_tests.py ALL TESTS PASSED (incl. the new tests/gm_seal_smoke.py);
tests/gm_bloomberg_smoke.py PASSED; tests/bbgq_engine_smoke.py OK (packaged engine reproduces the new reference
24/24, truncation at 1995-12 PASS, curve carry only with its switch on). Logged in gm/trials.csv as family "fix" (two rows). Reference: tools/bbgq/engine_ref.json (old
one kept as engine_ref_gm-1.2.2.json). Not built here (registered for entry 2): the k = 1, tranche and daily paths and
their cut. PC engine not redeployed (pandas blocked on the PC).

## gm-1.2.2 and gm-2.0.2 candidate (registered 2026-11-22, BEFORE the code change): doubled US 2-year market removed
Found by code reading in the systematic charter (docs/research/fable/CHARTER_1.2.md section 9 item 2; confirmed by its
independent Opus check): `st_us_2y` and `bd_us_2y` are the same series (the 2-year par note priced from DGS2, less the
same US 3-month rate) wherever DGS2 exists, in monthly returns, daily volatility and every signal; `bd_us_2y` also
carries any stooq months before DGS2. So the book has 61 distinct markets, not 62, and the US 2-year note holds 2/15 of
the fixed-income block instead of 1/14 and can reach twice the per-market cap. The charter fixed the remedy before any
number: drop `st_us_2y` (the subset), keep `bd_us_2y`; registered as a design change before the run.
1. D1 gm/panel.py: "st_us_2y" leaves SHORT (the other short-end notes stay).
2. D1 gm/signals.py: "st_us_2y" leaves BD.
3. gm/variants.py, archived batch-1 variant S1 (US 3-month rate market): its signs are taken from `bd_us_2y` (the same
   series), so S1 is unchanged wherever it can be rebuilt.
No other rule, weight, threshold or cost changes. Which id goes is set by the data (the superset stays), not by results,
and is not revisited after them. Batch A1 (data swap) therefore stays a pure data swap.
Gate: the truncation test passes at all 8 cut dates for BASE and CANDIDATE on free data; tests pass; the PC engine is
redeployed and reproduces the new reference. Reported once: design-period statistics before and after (1975-2010,
1990-2010), as for C1-C4. Logged in gm/trials.csv as family "fix" (one row per config, not a selection trial). Live
paper ledger: untouched (workflow disabled); the next live run restates under the new version name. Holdout not run.
Texts that still say 62 markets (TESTING_PROTOCOL.md) are corrected at registration step 3.4.

Result (2026-11-22, free data, design months only; inputs = the PC's gm_free_inputs.zip, the same 239 files as the
gm-1.2.1 reference, which the cloud first reproduced 24/24 before the change): truncation test PASS at all 8 cut dates
(1980-06 ... 2010-12), every stage, BASE and CANDIDATE (tools/bbgq/results/engine_trunc_cloud_2026-11-22_gm-1.2.2.txt).
Net of costs, old -> new:
| Config | Period | Sharpe | Mean %/yr | Vol %/yr | Worst drawdown % |
|---|---|---|---|---|---|
| BASE gm-1.2.1 -> gm-1.2.2 | 1975-2010 | 1.236 -> 1.222 | 12.49 -> 12.34 | 10.11 -> 10.10 | -20.5 -> -19.9 |
| BASE gm-1.2.1 -> gm-1.2.2 | 1990-2010 | 1.474 -> 1.452 | 14.41 -> 14.27 | 9.77 -> 9.83 | -12.3 -> -12.5 |
| CANDIDATE gm-2.0.1 -> gm-2.0.2 | 1975-2010 | 1.464 -> 1.456 | 14.33 -> 14.27 | 9.78 -> 9.81 | -16.8 -> -16.9 |
| CANDIDATE gm-2.0.1 -> gm-2.0.2 | 1990-2010 | 1.629 -> 1.608 | 16.34 -> 16.23 | 10.03 -> 10.09 | -16.8 -> -16.9 |
Logged in gm/trials.csv as family "fix" (two rows). Reference: tools/bbgq/engine_ref.json (old one kept as
engine_ref_gm-1.2.1.json).

## gm-1.2.1 and gm-2.0.1 candidate (registered 2026-11-11, BEFORE the code change): input-layer look-ahead removed
Found by the block 3 truncation test (docs/research/bbg/BLOCK3_engine_2026-11-11.md; 8 cut dates 1980-2010, loader-level
cuts, stricter than the gm-1.2.0 audit). Signals, volatility, positions and book code are clean; four places in the
input layer read the whole sample. The fixes below are the point-in-time form of each existing rule. They were fixed
here before any number was produced and are not to be tuned after the results.
1. C1 gm/panel.py, pre-total-return dividend proxy: the yield added in month t is the mean gap between total-return
   and price-index returns over overlap months up to t only, used when more than 60 such months exist (same
   threshold), otherwise the registered constant per market. (Before total-return data exist this is the constant.)
2. C2 gm/panel.py, local-rate stand-in for equity excess returns: `gap = rl.isna() & (GRID >= 1990-01) &
   rl.notna().cummax()` (the stand-in is used only after the local rate has first appeared, decided month by month).
3. C3 gm/daily.py: the whole-sample "more than 500 days" gate is dropped (the volatility estimate already needs its
   own minimum of observations).
4. C4 Bloomberg paths (gm/panel.py commodity_return, gm/signals.py carry_values and growth_surprise, gm/bloomberg.py
   index choice): "more than 24 / 36 observations" is counted on observations up to each month; a choice between two
   series is a fixed preference order written in gm/config.py, not a comparison of sample lengths. Inactive on free data.
Gate: the truncation test passes at all 8 cut dates for BASE and CANDIDATE on free data (and the Bloomberg-input cut
on mock data). Reported once: design-period statistics before and after (1975-2010, 1990-2010). Logged in
gm/trials.csv as one fix run per config (not a selection trial). Live paper ledger: untouched; the next live run
restates under the new version name. Holdout not run.

Result (2026-11-12, gm-1.2.1 / gm-2.0.1-candidate, free data, design months only): truncation test PASS at all 8 cut
dates (1980-06 ... 2010-12), every stage (panel, daily, the four signal families, volatility, family positions,
positions, book returns) for BASE and CANDIDATE, 0 differing market-months; with Bloomberg inputs from mock workbooks
(245 tickers through the adapter) PASS at 1984-12, 1995-12 and 2007-06. Only C1 changes design numbers: 631 equity
market-months in 8 markets (eq_us_ndx 170, eq_us_r2k 152, eq_fr_cac 106, eq_br_ibov 45, eq_cn 41, eq_kr_kospi 41,
eq_in 41, eq_tw 35; 1985-02 to 2000-12), largest monthly return change 0.33 percentage points (eq_cn); C2 and C3, run
alone, change no design number; C4 is inactive on free data. Net of costs, old -> new:
| Config | Period | Sharpe | Mean %/yr | Vol %/yr | Worst drawdown % |
|---|---|---|---|---|---|
| BASE gm-1.2.0 -> gm-1.2.1 | 1975-2010 | 1.235 -> 1.236 | 12.48 -> 12.49 | 10.10 -> 10.11 | -20.5 -> -20.5 |
| BASE gm-1.2.0 -> gm-1.2.1 | 1990-2010 | 1.475 -> 1.474 | 14.40 -> 14.41 | 9.77 -> 9.77 | -12.3 -> -12.3 |
| CANDIDATE gm-2.0 -> gm-2.0.1 | 1975-2010 | 1.464 -> 1.464 | 14.32 -> 14.33 | 9.78 -> 9.78 | -16.8 -> -16.8 |
| CANDIDATE gm-2.0 -> gm-2.0.1 | 1990-2010 | 1.630 -> 1.629 | 16.34 -> 16.34 | 10.03 -> 10.03 | -16.8 -> -16.8 |
C4 preference order (gm/config.py BBG_ER_PREFERENCE): S&P GSCI before BCOM, decided by the ticker's index family only.
Logged in gm/trials.csv as family "fix" (two rows, not counted as book trials). Reference: tools/bbgq/engine_ref.json
(old one kept as engine_ref_gm-1.2.0.json).

## gm-2.0 candidate (2026-11-01, NOT frozen: waits for the Bloomberg data)
Framework rebuilt to be config-driven and statistics-driven: gm/config.py (every rule), gm/vol.py, gm/daily.py,
gm/timing.py, gm/stats.py (decade table, bootstrap, deflated Sharpe, marginal alpha), gm/trials.py (every trial
logged to gm/trials.csv with its config hash), gm/bloomberg.py (adapter; synthetic smoke test passes).
Decision rule fixed before the tests: adopt a component only if it raises net Sharpe in BOTH 1990-2010 and 1975-89.
| Trial (logged) | SR 1990-2010 | SR 1975-89 | Verdict |
|---|---|---|---|
| gm-1.2 base | 1.48 | 0.93 | reference |
| continuous vol-normalised trend | 1.43 | 0.76 | rejected |
| hybrid volatility (daily EWMA 35d + 10y, floor) | 1.58 | 1.06 | ADOPTED |
| cluster weights within class | 1.48 | 0.94 | rejected (no gain, deeper drawdown) |
| trend on spot moves only | 1.39 | 0.92 | rejected (carry inside trend helps) |
| scenario limit 3% | 1.32 | 0.93 | rejected as a rule; diagnostic |
| family shares 45/25/15/15 (trend/carry/value/econ) | 1.56 | 1.09 | ADOPTED |
| hybrid + shares = candidate | 1.63 | 1.22 | candidate |
| candidate with slow trend 6/12 / 12 | 1.43 / 1.40 | 1.03 / 1.10 | rejected |
| candidate + scenario limit 5% / 3% | 1.56 / 1.41 | 1.22 / 1.20 | rejected (drawdown/vol 1.55 vs 1.68 only) |
| risk theme credit-only (removes trend overlap) | 1.57 | 1.20 | rejected |
Trade timing (daily, price moves only, 1990-2010): 1/3/12 trend Sharpe 0.95 at k=0, 0.85 at 1 day late, 0.64 at 5,
0.61 at 10; slow 6/12 0.57 / 0.52 / 0.42 / 0.42. The fast blend beats the slow one at every delay. Rule: trade on the
first trading day after month end.
Candidate statistics 1990-2010: net SR 1.63, bootstrap 90% interval 1.26-2.02, deflated-Sharpe probability ~1.00
with 32 logged book trials (expected best of unskilled trials 0.21); every family adds (marginal alpha t: carry 4.9,
trend 3.3, value 3.1, econ 2.8); family correlations -0.16 to 0.26.
WRDS (statistics only): our yield-built US bond returns vs CRSP Treasury indexes: corr 0.985 (2y), 0.989 (5y),
0.965 (10y), 0.990 (30y); tracking error 0.6-2.1%/yr. Daily-vol study on 20 MSCI country indexes 1990-2010: daily
EWMA R2 0.46 vs 0.07 for the 36-month estimate (QLIKE 0.29 vs 0.60); blend keeps vol-scaled returns at 1.05 x target.
Holdout pass criteria changed BEFORE any holdout run (user decision 2026-11-01): net SR >= 0.3, worst fall > -25%,
corr S&P <= 0.3, 2022 positive.

## gm-1.2.0 (2026-10-31): independent look-ahead audit fixes
Audit by a separate agent (truncation test: rebuilding with data cut at 1998-06, 2003-11, 2008-09, 2010-12 gives
identical signals and positions up to each cut, apart from item 1). Verdict: no material look-ahead. Fixes:
1. Pre-ETF dividend proxy estimated on design data only (overlap up to 2010-12), not the full sample.
2. Excess returns subtract the 3m rate known at the start of the month (rate3m.shift(1)), for equities, bonds,
   notes and FX.
3. Monetary theme lags the OECD 3m-rate fallback by one month.
4. The |r| >= 60% filter was outcome-based; replaced by an explicit BAD_POINTS list plus a warning. The only large
   moves left are real (RBOB 2020-03, WTI roll 2020-05). The KRW spikes 2015-17 came from Yahoo, so FX now uses Fed
   H.10 daily first.
5. Yahoo files in cache/macro/raw are now read too, so the US equity uses SPY (1993+) and the US dividend yield exists.
6. book.main reports positions at the last complete month.
Known and documented (not fixed): hand-picked surviving universe; EM FX limited to MXN/BRL/KRW/ZAR (no TRY, RUB, THB,
IDR, ARS), which flatters carry; families dropped after design-period results; latest-vintage CPI and BIS data.
Design 1990-2010 net SR 1.47 (2x costs 1.36), maxDD -12%; 1975-89 net SR 0.93.

## gm-1.1.0 (2026-10-31)
- Econ trend: growth theme (OECD CLI, latest vintage, heavily revised) left out until first-release vintages exist.
  Themes now inflation (CPI, rarely revised), trade (BIS FX), monetary (yields), risk appetite (markets, credit spread).
  Design net effect: econ family SR 0.71 -> 0.60.
- Equity value: dividend yield (Ken French country market with minus without dividends, 1975+; US from SPY minus
  S&P 500 price, 1993+) replaces the 5-year reversal (which failed: -0.46). Design SR 0.28, corr with AQR equity-index
  value 0.51. Emerging-market equities have no value signal yet.
- Equity carry (dividend yield minus 3m rate, half directional / half cross-sectional): design SR 0.02; left out.
- Book design 1990-2010: net SR 1.55, maxDD -13%; 1975-89 net SR 0.95.

## gm-1.0.0 (2026-10-30)
- First combined book. Families: trend 30, econ 30, carry 20, value 15 (FX PPP + bond real yield), xs-momentum 5.
- Design 1990-2010 net SR 1.50; 1975-89 0.96.

## Trial log (design-period variants, all seen)
1. Price trend 1/3/12 blend and 12-month only (plumbing vs AQR).
2. Econ: five themes (v1); four themes without growth (v1.1); each theme alone (diagnostic, 5 runs).
3. Carry: half/half (chosen), directional only, cross-sectional only; equity carry half/half.
4. Value: 5-year reversal + real yield + PPP (v1); equity dividend yield (v1.1).
5. Cross-sectional momentum 12-1; value + momentum 50/50 pairing.
6. Risk scaler: credit-spread jump, cross-asset correlation jump, drawdown brake (none adopted).
7. IMF WEO forecast revisions: cross-sectional and directional, equities and bonds (exploratory, not adopted).
8. Family ablations of the book (diagnostic, 5 runs).
9. Trend lookbacks (2026-10-31, after reading Solovis "Momentum vs trend following": 6/12 months explain CTA returns
   best): 1/3/12 (kept), 3/6/12, 6/12, 12. Design 1990-2010 book net SR 1.48 / 1.35 / 1.28 / 1.27. With positions
   applied one month late, gross SR is 1.10-1.16 for every variant: the extra Sharpe of 1/3/12 is the fast part,
   which needs trading within days of month end. Rule unchanged; noted as an execution dependency.
10. Point-in-time growth theme (2026-10-31): industrial-production growth change and unemployment change as first
    published (Dallas Fed vintages 1962-98, OECD revisions editions 1999+; plus CLI editions from 2001). Design
    1990-2010, growth theme alone: PIT 0.29 vs revised CLI 0.42 (commodities 0.05 vs 0.68: the revised CLI's commodity
    result was mostly hindsight). Econ with PIT growth 0.64 vs 0.59 without; 1975-89 0.24 vs 0.37. Book net SR
    1990-2010 1.47 either way; 1975-89 0.84 vs 0.93. Not adopted (GROWTH_PIT stays False).
Total: about 37 variants before the trial log; 32 book-level trials in gm/trials.csv since (2026-11-01).

## 2026-11-01: statistical adoption protocol (docs/research/global_macro/TESTING_PROTOCOL.md)
Replaces "raise net Sharpe in both eras" with a pre-registered test: paired stationary bootstrap of the Sharpe
difference (Holm across each batch, p < 0.05), dSR >= 0.05, non-inferiority per era (95% lower bound > -0.10;
eras without new data identical), dSR > 0 at 2x costs, tail checks. Code gm/protocol.py, gm/variants.py, gm/stats.py.
- Batch 0 (re-test of gm-2.0 adoptions): hybrid vol dSR +0.12 (Holm p 0.004) PASS; family shares 45/25/15/15
  dSR +0.11 (p 0.037) PASS. gm-2.0 candidate unchanged.
- Batch 1 (free data): all rejected. Econ theme x class blocks -0.01; US 3m short-rate market -0.02; bond value
  composite +0.00; FX value skip 12m +0.01 (p 0.17); bond carry per duration +0.00.
- Diagnostics (protocol_diagnostics.md): trend family SR 1.22 vs AQR TSMOM 1.34 (corr 0.66) on 1990-2010, so the
  trend leg is not inflated; book Lo-adjusted SR 1.49 / 1.32; no single market or 2008 drives the result
  (1.35-1.48 with any top market removed; 1.44 without 2008). 1987 loss came from trend long equities (-6.4%) and
  short bonds (-2.1%).

## 2026-11-02: statistical audit (gm/audit.py -> docs/research/global_macro/stats_audit_2026-11-02.md)
- Bootstrap: gm-2.0 1975-2010 SR 1.46, 90% interval 1.17-1.79, stable for mean blocks 3-24 months; batch-0 p-values
  stable across block lengths.
- Selection inflation among 32 logged variants (sd 0.11): about 0.23 Sharpe (0.28-0.31 if 100-300 variants).
  Deflated Sharpe is 1.000 at every trial count, so it is uninformative here and is no longer cited as evidence.
- CSCV over 20 rebuildable variants: PBO 0.04 (in-sample winner 1.50 -> 1.45 out of sample).
- Holdout power (block bootstrap, 189 months): pass-all probability 0.04 if true SR 0, 0.22 at 0.3, 0.41 at 0.5,
  0.66 at 0.8; the -25% max-fall criterion is the binding one (61% at SR 0.5).
- EM currencies and equities removed before 2000: 1990-2010 SR 1.63 -> 1.51; 1975-2010 1.46 -> 1.43.
- Trial log fix: batch rows had the pooled 1975-2010 SR in the 1990-2010 column and signal-only challengers
  shared the incumbent's hash; corrected (era columns recomputed, fingerprint includes the challenger name).
