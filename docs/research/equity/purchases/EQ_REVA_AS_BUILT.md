# eq_reva as built (V04_REGISTRATION A22 item 4): 1.0.0 2026-12-29, 1.0.1 and 1.0.2 2026-12-30

The purchase profile of the investors added by record rule v4, for the verified-criteria method (A22 item 3 = A20):
table T2's profile columns and the industry table, per investor, for the added group only. No outcome table, no return
of their purchases, never pooled with the roster or the control group, no figure of A19 recomputed. Not queued.

## Form

- `tools/equity/wrds/eq_reva.py` (`VERSION = "eq_reva-1.0.2"`), seal-exempt entry `added_purchase_profile`.
  Whole file sha256 `205911c4421e101a6489f94a97121879b6fdccb56f34b11bfca79b4101008f58` (19,595 bytes); seal code hash
  `02b1f1bdb895bf77b5df1bc0873775d1ad5f7742aa9f1fff50d6e3af25422055`; input hash
  `ac8689a5b3472fc44c96bf3329413460719aaad836ddacf61b0bc6bdd340634c` (frozen block `ADDED`, unchanged).
- 1.0.1 (never run): whole file sha256 `1b082b61e653be0d268dc5f26dc4c838428db7e5fbfd560fcc357f868f18d53a`; code hash
  `22a1867e9fe3445c...` (under `code_history`).
- 1.0.0 (the version of the runs `eq_reva_pull_v1` and `eq_reva_v1` of 2026-12-29): whole file sha256
  `67ad8ff306307573506faf8c5be73e0b33a085ed3695049318f8e86b35f142b1` (15,675 bytes); code hash
  `7be18426c7d50ff56a2e63a27b138ed4850822ee957209669e5b61823f87d831` (now under `code_history` of the entry).
- It imports `eq_rev` 1.1.0 UNCHANGED (`tools/equity/wrds/eq_rev.py`, sha256 `8dcf46f3e1879525...`), pinned under
  `imports_exempt` exactly as eq_wf pins it (code `dcee55a9...`, input `e1fa79ce...`). The registered "eq_rev 1.2.0 =
  1.1.0 plus a third group" is this module; eq_rev.py is byte for byte as before.
- Every definition comes from eq_rev: the 13F query (`pull`), the books and the purchase sets NEW1 / NEW / CONV
  (`books`), the stock set (`base_panel`), the measures and places (`measure_panel`), the purchase table
  (`event_table`), the profile-set rule (`profile_set`), T2's rows (`profile_table`), the industry block
  (`industry_codes`, `industry_block`).
- Seal: `seal_check.py` unchanged (its `imports_exempt` rule of 2026-12-24 covers this). Lock with 1.0.2
  `10740864210a6b2b0d92e25a03663bf38546181510b7e730d9162947855eaa81` (1.0.1: `4f3c298e18a06784...`; 1.0.0:
  `a4155f6928a41247...`, before it `1a2b8ff8...`). SEAL_LOG lines of 2026-12-29 and 2026-12-30 (two).

## Entry points

- `pull(sql, save, load, out, budget=N)`: prints, by name, which stored data sets of eq_rev's report are present and
  which are missing, and for the missing ones the job that makes them; then stores ONE data set, `reva_s34`, with
  eq_rev's own 13F query for the nine added filer numbers; resumable; then `filer numbers with rows: n of m`; last
  line `ALL PULLS COMPLETE` only when every needed set is present and every filer number has rows, else `left for the
  next run, or stored data set missing: <names>; filer numbers without rows: k of m` (either part as it applies; a
  count, never a filer number).
- `report(load, save, out, names=[...])`: per investor named (and only those) a separator, `## <name>  [<note>; group
  added]`, one line of counts, then (20 or more profile-set purchases with measures) the profile-set line, the sectors
  line, T2 (37 rows) and the industry block (I1, I2, I3, Q); an investor whose filer numbers have no 13F row: `NO 13F
  ROWS FOR THESE FILER NUMBERS: nothing can be said`; else, below 20: `below 20: nothing can be verified`. `save` is
  never called.
- Jobs: `tools/wrdsq/jobs/eq_reva_pull_v1.json`, `eq_reva_pull_v1b.json` (same job, second name for a resumed run),
  `eq_reva_v1.json` (three steps: Einhorn, Bloomstran, Greenblatt). They pass the seal check with 1.0.1 as with 1.0.0
  (the entry pins the module's code hash, not the job). No new job was made in round 1; a run of 1.0.1 takes a fresh
  name the patterns allow (`eq_reva_pull_v2`, `eq_reva_v2`).

## Choices (numbered)

1. eq_rev reads its module-level investor list in `pull()` and `books()`. eq_reva replaces `eq_rev.INVESTORS` with the
   added list for the time of that one call and puts the original object back in all cases (`_Investors`); nothing
   else of eq_rev is set.
2. `pull()` calls `eq_rev.pull` itself (the query is written inside it): its `save` / `load` are wrapped so that
   `rev_s34` means `reva_s34` and every other eq_rev data set looks present, so it pulls nothing else even when
   `rev_fac` or `rev_names` are missing; eq_rev's own first and last status lines are dropped and eq_reva prints its
   own last line from what is really stored. The test checks that the query text equals eq_rev's for its own filers
   with only the filer list replaced.
3. Outcomes: `eq_rev.add_outcomes` is never called. `event_table` gets a copy of the measure panel whose outcome
   columns (R / x / pl of every `OUTC` window, and `pidx`, `ti`, `sec`) are empty, and `None` for the return and group
   objects: its "while held" loop skips every row before it reads a return. The report refuses when any outcome column
   of the purchase table holds a number. The return matrix (`Rets`) is built only because the measure panel needs the
   past 36-month price change (r36), as in eq_rev.
4. T2: eq_rev's `profile_table` runs on the profile-set purchases with `pl12` / `pl36` empty and no whole-set
   reference, so its five later-price columns (w-d12 and its fit / chk, w-d36, any stock) print `-`. eq_reva keeps
   eq_rev's row lines as printed (13 fields), so the lead's parser reads them unchanged (those five fields come back
   empty), and refuses if any of the five holds a number. eq_rev's header and footer (which name those columns) are
   replaced.
5. The profile-set line and the sectors line repeat eq_rev's format strings (they sit inside `investor_block`, which
   also prints T3-T5 and is not called). The stock-set counts of the industry block repeat the four lines inside
   `eq_rev.industries`. The test shows both equal eq_rev's own output for a roster investor.
6. Count line: filer-quarters = distinct (filer number, quarter-end) rows of `reva_s34` 2009-12..2025-12 after the
   seal cut; book quarters = eq_rev's coverage; purchases 2010-03..2025-12 by set, all and with measures; the profile
   set and its size by `eq_rev.profile_set`.
7. Below 20 = eq_rev's `MIN_N` for the profile-set purchases with measures (the line of counts is still printed).
8. eq_rev's plumbing lines from `books` are not printed (they can name an investor); only the seal-cut line is.
9. Names must be investors of the frozen added list, each once; otherwise REFUSED and nothing computed. The seal
   pattern allows the eight names (reserves may get a later job); `eq_reva_v1` names three. See "Seal pattern and
   A22 item 2" below (F11).
10. The imported eq_rev must report `eq_rev-1.1.0` and have the whole-file sha256 above; otherwise REFUSED.
11. Each report step rebuilds the panel (one step per investor, as the brief asks): roughly the time of one
    `eq_ind_v1` part (about 85 s on WRDS) per step.
12. Filer numbers: frozen_investors.csv (`known_mgrnos` where `mgrnos` is empty: Davis and Greenblatt are fund-ranked
    there) agrees with the brief for all eight. The one difference: `eq_conv_v2_report.txt` used Gotham 10969 AND 12775
    (both Gotham names from a name search); frozen_investors.csv has 12775 only, as do the brief and the 13F view of
    `eq_rec_v2` that rule v4 read. Used: 12775 only. Spier, Begg, Russo, Baker are not in eq_conv_v2. From 1.0.1 the
   test reads frozen_investors.csv itself and compares every added investor's numbers with the module's list (F7);
   no filer number is typed in the test.

## 1.0.1 (2026-12-30): correction round 1 (`EQ_REVA_CORRECTIONS_1_2026-12-29.md`; findings of `CHECK_EQ_REVA_1.0.0.md`)

No figure of table T2 or of the industry block changes: the test runs 1.0.0 (taken from git history at d727577a,
sha256 checked) and 1.0.1 on the invented data and every report line after the header is the same (432 of 432:
Einhorn, Bloomstran, Greenblatt, and a roster investor and Spier on the internal path; 148 T2 rows). `eq_rev.py` is
byte for byte as before (sha256 `8dcf46f3...b40f`).

- F4, pull: after the pull, `filer numbers with rows: n of m` (the added group's numbers with at least one row of
  `reva_s34`); `ALL PULLS COMPLETE` only when every number has rows and every needed set is present; otherwise the
  last line names the missing sets and a COUNT of numbers without rows (never a number). Note: a stored `reva_s34`
  is not pulled again; numbers without rows stay without rows on a re-run (a filer may simply have no 13F filing in
  2009-12..2025-12); the line says so in counts and the lead decides.
- F4, report: an investor whose filer numbers have no row of `reva_s34` (filer-quarters 0) prints the line of
  counts and `NO 13F ROWS FOR THESE FILER NUMBERS: nothing can be said` instead of `below 20`.
- F6: each needed set is loaded once per pull (before the 13F query); inside `eq_rev.pull` `reva_s34` is loaded once
  (its own step); after the pull only `reva_s34` is loaded again, once (it also gives the count of F4).
- Test gaps: each guard is triggered (a number, and a number as text, in each of the 27 outcome columns of the
  purchase table one at a time; in each of T2's five later-price columns, in the first and in the last row; inside
  `report()` a number in one column stops the report; an `eq_rev.py` with the right version string and one changed
  byte is refused by report and pull, an exact copy passes); every field of the counts line against a count made in
  the test (13F rows, eq_rev's books, eq_rev's full-path purchase table, the profile-set rule of spec section 3);
  the order of the profile-set line's two numbers; exactly 20 purchases with measures printed, 19 not; the share in
  R3 with missing values (missing = not in R3: 10 of 20 = 50%); the limits text (typed in the test); the budget
  (reaches eq_rev.pull; budget -1 pulls nothing). The guard on the purchase table is a named function
  (`outcome_guard`) so that it can be triggered column by column.

## 1.0.2 (2026-12-30): correction round 2 (`EQ_REVA_CORRECTIONS_2_2026-12-30.md`; findings of `CHECK_EQ_REVA_1.0.1_2026-12-30.md`)

No figure of T2 or of the industry block changes (1.0.0 and 1.0.2: 432 of 432 lines equal after the header).
- Test: an invented investor (Russo) has 198 profile-set purchases, 6 of them WITHOUT measures (a foreign line not in
  the stock set, bought in five spells; a stock bought the quarter after its listing). His counts line (also against
  eq_rev's own T1 line), profile-set line, sectors line, every T2 row and the whole industry block equal what eq_rev
  itself prints (`investor_block` on the full path; `industries` with the added investors read as roster). A spy
  shows eq_rev's `profile_table` gets only purchases with measures.
- Test: the T2 row-count guard (a row fewer, first or last); the investor list put back after an error inside the swap
  (in `pull` and in `_build`); the job named for a missing set of each prefix (`ref_`, `rc_s34sec_`, `rc_`, `rev_`,
  unknown), also in the pull's output; the seal-cut line once before the first block; the header's group label.
- Code: R3 line per investor; eq_rev's sha256 in the header (R8); a refusing guard prints its reason (R9).
- Planted faults: counted only when a behaviour check catches them. The faulted copy runs through the behaviour
  checks only (the seal section with its code-hash pin is not part of them), and the test shows that a faulted copy
  passes the seal check once its own code hash is written into a copy of the entry. Each fault prints the check that
  caught it.

## What the report prints beside T2 and the industry block, line by line (F8)

A22 item 4 says the WRDS step prints T2 and the industry table "and nothing else": no outcome table, no return.
Every other line `report()` prints, by name, with the reason (none holds an outcome, a return, a company, an
identifier or a single filing):

| line | when | why |
|---|---|---|
| `eq_reva-1.0.2 report   sha256 of this file: ...   (eq_rev eq_rev-1.1.0 imported, sha256 ...)` | first line | ties the report to the exact files, eq_rev's whole-file sha256 included from 1.0.2 (the run record of A22 says which version printed what) |
| `REFUSED: ...` | wrong eq_rev file, or names not of the group; from 1.0.2 also a refusing guard (an outcome column with a number; a later-price column of T2 with a number; `T2 rows: n of m read`), one line before it raises | says why nothing was (or nothing more was) printed; no figure |
| `Limits: ...` (the module's `LIMITS`) | once, before the first investor | the limits go with any profile (as eq_rev's report prints its own); names A22 items 1 and 4 |
| `PULLS INCOMPLETE (...): nothing computed` | a stored set missing | says why nothing was computed (set names only) |
| `seal: every input cut at 2025-12-31 on load (...)` | from eq_rev.load_inputs | shows the seal cut held; eq_rev's other plumbing lines from `books` are not printed (they can name an investor) |
| separator and `## <name>  [<note>; group added]` | per investor | the lead's private parser splits the report by investor |
| `counts: filer-quarters ... \| profile set X: a purchases, b with measures` | per investor | the floor of 20 is read on it; it tells "no rows" from "too few purchases" (F4); counts only |
| `filer numbers with rows: n of m` | several filer numbers, only some with rows (1.0.2, R3) | warns that part of his record is missing; counts, never a number |
| `NO 13F ROWS FOR THESE FILER NUMBERS: nothing can be said` | no row for his numbers | F4 (1.0.1) |
| `below 20: nothing can be verified` | fewer than 20 profile-set purchases with measures | A22 item 3 / spec section 3 floor |
| `profile set: X (a purchases, b with measures at the quarter-end before the purchase quarter)` | 20 or more | T2's first header line in eq_rev: which set T2 describes and its size (the verdict rule reads T2 for the profile set) |
| `T2 profile` | 20 or more | title |
| `sectors of the purchases: ...; in the registered test universe (R3) ..%; size fifth 5 (largest) ..%, fifths 1-2 ..%` | 20 or more | T2's second header line in eq_rev: sectors and sizes of the purchases at the measure date (the sector rule of the verdict reads the industry table; this line gives the reader the mix); shares only |
| `measure fam \| n \| buys peers \| gap fit chk \| (five columns of eq_rev's T2 not computed: - - - \| - \| -)` | 20 or more | T2's column header, replaced so that it names no later-price column |
| `buys = median place ...` | 20 or more | T2's footer, replaced: what the columns mean, and that the last five are empty for the added group |
| `I industries and quartiles (as eq_rev.industries)` | 20 or more | title of the industry block |
| `done N s` | last line | run time (for the runner's time budget) |

The industry block itself starts with eq_rev's stock-set count line (`profile-set purchases with measures: n`) and
holds I1, I2, I3 and Q as `eq_rev.industries` prints them. The departure from "and nothing else" (the counts line,
T2's two header lines, the limits) was recorded in A22 item 11 (d); this table is the full list.

## Seal pattern and A22 item 2 (F11)

The job-name pattern `eq_reva_v\d+[a-z]?` lets `report` name any of the eight investors of the frozen list (the three
new ones and the five reserves), each once per step. Code does not decide whether a reserve is taken: A22 item 2 does
(reserves are taken in order, only while fewer than ten screens run, Davis, Spier and Begg after one WRDS record check
under rule v4). A job that names a reserve is a step of that procedure and is written only after the lead has
recorded, under A22 item 11, that item 2 takes him. The seal check refuses every name outside the eight, any other
function or argument, and every other step.

## On the PC (the lead), in this order

(Written for 1.0.0; for a run of 1.0.2 read the steps with these changes: the file to compare is the whole-file sha256
printed in the report's header, for 1.0.2 `205911c4421e101a6489f94a97121879b6fdccb56f34b11bfca79b4101008f58`; the
job files take FRESH names the patterns allow (`eq_reva_pull_v2`, `eq_reva_v2`), because the v1 names were used by
the 1.0.0 runs; a stored but EMPTY or partial `reva_s34` is never pulled again by `pull` (eq_rev skips a stored set):
the lead deletes it on WRDS before a new pull. Never write a new lib file while a job is queued.)

1. Write `tools/equity/wrds/eq_reva.py` to `C:\Users\admin\Documents\Screenerdata\runner\lib\eq_reva.py` (fresh unique
   outputs name, commit, stage back, compare sha256: 1.0.0 `67ad8ff3...42b1`; 1.0.2 `205911c4...0f58`). Stage back `lib\eq_rev.py` too: it must still
   be sha256 `8dcf46f3...b40f`. List the lib folder once, names only: no second `eq_reva` / `eq_rev` copy, folder or
   compiled file (Z5).
2. Queue `eq_reva_pull_v1.json` in `...\runner\jobs` (the WRDS login must be alive). Read `results\eq_reva_pull_v1.txt`
   FIRST for the two lines `present:` / `missing:`. If anything is missing, re-queue a fresh copy of the job each line
   names (ref_* = eq_ref_pull_v1, rc_* = eq_recall_pull, rev_* = eq_rev_pull_v1; the eq_recall mapping by data-set
   prefix was not run here: check which eq_recall version made the set). Then the `reva_s34 rows ...` line (expect
   tens of thousands of rows: Gotham's book alone is about 900 names a quarter) and `ALL PULLS COMPLETE`. If it says
   what is left, queue `eq_reva_pull_v1b`.
3. Queue `eq_reva_v1.json` (ONE run; it refuses while a set is missing). Its report names investors and is read by the
   lead's private parser; it holds counts, places and shares only.

## Tests

`tests/eq_reva_smoke.py` (one line in `tests/run_tests.py`): 1.0.2: 12,940 checks; 63 planted faults (46 earlier, the
lead's 3, the reader's 2 described ones, 12 new of round 2), 63 caught by behaviour checks (60 by a named check, 3 by
an error raised in the run), none by the pin. 1.0.1: 7,996 checks on the invented world of
`tests/eq_rev_smoke.py` plus invented books for five added investors (six filer numbers, taken from
frozen_investors.csv; Begg, Russo and Baker have no rows); 46 planted faults (22 of 1.0.0, 24 new of round 1), 46
caught. (1.0.0: 1,784 checks, 22 of 22.)
`tests/eq_rev_smoke.py` and `tests/eq_wf_smoke.py` pass unchanged; the seal check passes for the three new jobs and for
eq_rev's and eq_wf's jobs. 1.0.1 (2026-12-30): eq_reva_smoke (7,996 checks, 46 of 46 planted faults), eq_rev_smoke and
eq_wf_smoke (1,847 checks, 39 of 39 mutants) pass; the seal check of every `eq_` job in `tools/wrdsq/jobs`: 58 PASS,
5 REFUSED (eq_match_v1-v3, eq_tables_v1-v2), the same lines as on main before the change.
