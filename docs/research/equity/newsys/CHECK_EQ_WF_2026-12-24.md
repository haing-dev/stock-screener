<!-- The checker's report, unchanged, in the order it was written (four passes, 2026-12-24). The lead's record of how
the check was set up and what was done about each finding is the last section. -->

# Independent check: forward purchase study, module eq_wf 1.0.0 (clone /tmp/wf_check/repo, branch check, 4ed460d)

**Verdict: APPROVED WITH CORRECTIONS. Not to be pulled or run before M1, M2 and M3 are fixed and re-read.**
3 MUST, 5 SHOULD, 7 NOTE. Timing and look-ahead (brief part A) came out clean in every probe; the faults are in
the holdings query, the loose server test and one statistic, and none of them is seen by the smoke test.

## Findings

| id | class | file : line | what is wrong | how I know | fix |
|---|---|---|---|---|---|
| M1 | MUST | tools/equity/wrds/eq_wf.py : 116-117 (H_SQL) | The holdings query reads `tfn.s34 where rdate = '..'` WITHOUT `fdate = rdate`. It sums the shares of every stored version of that report date (the first filing plus the copies Thomson carries into later quarters when a filer skips one). Books of such filers are doubled or more: the $100m test passes wrongly, weights move where a split falls between the versions, and a fact dated after q (the filer did not file the next quarter) enters the book at q. Spec section 2 asks for the first filed version. | Lines compared: M_SQL line 96 and eq_rev line 155 both have `fdate = rdate and rdate ...`; H_SQL does not (probe1 line G: in M_SQL True, in H_SQL False). The smoke test asserts the filter only for the m query (tests/eq_wf_smoke.py : 72); adding the filter changes no test (mutant 9). Not run on s34 (no database here). | `where fdate = rdate and rdate = '%(d)s' and shares > 0 and mgrno in (...)`; add the same assertion for the h query in the test. |
| M2 | MUST | eq_wf.py : 65 and 133 (LOOSE_V = 1.05e8); as-built note line 47 | The "loose" value test is STRICTER than the exact one: v_hi >= $105m against the spec's $100m. A filer-quarter with a book of $100m to $105m passes section 3 but is never pulled (unless loose in a neighbouring quarter), so it is missing as a picker quarter and as one of the "8 earlier" quarters of later ones. Dropped silently: the report line "exact passes outside the loose test (should be 0)" is computed only on pulled filers. | probe1 F / probe4: `loose_pass` gives False for v_hi = $102m and for exactly $100m, True for $106m. v_hi (3,300 lines) >= exact value (3,000 lines), so a superset needs a bar AT OR BELOW $100m. | LOOSE_V = 0.95e8 (margin on the safe side); correct the as-built text; test with a $100m and a $102m book. |
| M3 | MUST | eq_wf.py : 503 (event_stats) | The 90% interval resamples MANAGERS, not purchase quarters: `R.boot_q(xv, ev.mgrno...)`. eq_rev.boot_q's second argument is the quarter; spec section 6 and the as-built table say "resampling purchase quarters". Every interval in the event tables is wrong (far too narrow when quarters move together). | probe1 E on invented data with a quarter effect: eq_wf prints [-0.98, -0.86] = boot by manager; boot by quarter gives [-3.59, +1.42]. `qv` is computed two lines above and not passed. No test looks at the interval. | `R.boot_q(xv, qv)`; add a test with a planted quarter effect. |
| S1 | SHOULD | eq_wf.py : 94-113, 128-133; report 631-633 | The count side of the loose test is not a superset either: n_lo counts holdings in the 2,900 largest lines whether or not they have a GICS sector, the exact test counts only lines with a sector (eq_rev rows). A filer with 151-160 such holdings, a few without a sector, passes the exact test (<= 150) and fails the loose one. And the "should be 0" line cannot detect any miss (true by construction). | Reading M_SQL against books() line 262-271 and panel() line 251 (`in_univ & gsector.notna()`). Not measurable here. | n_lo <= 165 (or similar margin); in PLUMBING print from wf_m the number of filer-quarters inside the margins (n_lo 151-165, v_hi 95-105m) so the size of the grey zone is seen. |
| S2 | SHOULD | tests/eq_wf_smoke.py | The test does not guard the main timing boundary nor several definitions. Of 13 copies with a planted fault it let 9 pass (4 caught): calendar following from the quarter-end (start 0); 12-month outcome from the quarter-end; exit months and exit windows starting 3 months early (before q is public); `> 20` instead of `>= 20` positions; record lines from 2011-12 instead of 2013-12; specialist at 45%; NEW1 at 2% instead of 1%; first event half to 2019-12. A 14th copy with the fdate filter added to the h query (the fix of M1) also changes no test. Caught: class pool without the "ended by q" filter (by 5c), thirds reversed, exit read at q0, Newey-West lags. | scratch/mutate.py (copy of tools + test in scratch/mut, repo untouched). | Add hand cases: months of a purchase at q are q+3..q+14 and of an exit q+3..q+14 from the q-1 row; xp12 against a direct product of months q+3..q+14; 19/20 positions; exact 1% and 50%; group quarter ranges; the two SQL texts; interval by quarter. |
| S3 | SHOULD | eq_wf.py : 145-150, 184 (pull) | `have()` loads every stored data set and keeps it in `cache`: on a resumed run all wf_h sets (15-35M rows by the as-built estimate) and, at the end, ref_msf and the 18 ref_dv sets are held in memory inside the pull job. Risk of the job being killed with no message. | Reading; `cache[name] = load(name)` for every name of `_needed()`. | Keep only the wf_m sets in the cache; test existence of the others without holding them. |
| S4 | SHOULD | docs/research/equity/newsys/ | SYSTEM_REGISTRATION_v1.md (brief item 5) is NOT in this clone. Spec section 8 hands the weights (figures 40/70, judgment 10, drivers 10) to "the yearly weight rule of the system registration": the consequence of this study rests on a document that does not exist here. I could not check it. | `ls docs/research/equity/newsys`; grep finds no file of that name. | Commit the system registration before the pull; A21 should cite its commit. |
| S5 | SHOULD | spec sections 6 and 8; as-built "Calendar months" | "Above zero in both halves" can be read two ways: halves of the months kept (as built: first ceil(n/2) months, so S-own splits near 2018-12 and R-top near 2019-12, and a left-out month moves the split) or the event-table halves (purchase quarters to 2018-12 / from 2019-03). The deciding figure also has no minimum number of months (nw_se needs only 12). | Spec lines 59-63 and 74-75 against halves() line 469-472. | Write the reading, and a minimum number of kept months, into A21 before the run (it is in the as-built note only). |
| N1 | NOTE | spec 5.3 / section 8 | R-top is not a second, separate try. The shrink pulls each picker to the mean of its own class (20 against n >= 8), so if specialists did well R-top is mostly specialists, an edge "shown" for both splits the 40% in two, and the "one case in twenty" sum treats them as two tries. No line "R-top among non-specialists" exists (it would be a new registration). | Reading record_table 364-377; on the invented market 1,320 of R-top's 1,524 purchases are S-own (by design there). | Say so in the result note; do not read "both shown" as two findings. |
| N2 | NOTE | eq_wf.py : 83-86 (_clean) | Only digit runs of 4+ are masked. A filer number of 1-3 digits or a CUSIP with letters would print. | probe4: "mgrno 110 cusip G1151C10" prints as "mgrno 110 cusip G#C10". | Mask every digit run, or print the error class only. |
| N3 | NOTE | eq_wf.py : 514 | A "too few" line prints its exact counts ("154 purchases, 1 pickers"). Counts are allowed, but for the roster line (16 public names) a count for 1-9 pickers is close to a single investor's figure. | Report on invented data. | Print "too few" only. |
| N4 | NOTE | eq_wf.py : 662-670 | The too-few rule is applied to a calendar line as a whole, not to its two halves (the as-built note says "halves included"). | Reading. | Correct the note, or test each half's events. |
| N5 | NOTE | spec section 4, limits | A stock taken over between q-1 and q is an "exit" whose months are filled with the sector return (excess near zero), and a merger, spin-off or a gap in s34 makes a false NEW1 or exit. Both pull every line toward zero, exits most. | eq_rev window_returns / Rets fill; exits() line 332-339. | Add to the limits; count exits without an own return in PLUMBING if a registered change is made. |
| N6 | NOTE | tools/equity/seal_exempt.json | No entry for eq_wf yet (A21 item 2 says after this check). The job cannot pass seal_check until it is written with the hash of the CORRECTED file. | grep. | As planned. |
| N7 | NOTE | eq_wf.py report() | An exception outside pull's `step` is not masked; what the runner prints of a traceback is outside this module. | Reading. | Wrap report() and print `_clean(e)`. |

## What was checked and found right (invented data, independent recomputation)
- Pickers (5 / 150 / $100m inclusive, filed the quarter before, 8 earlier passing quarters), NEW1 and exits (>= 1% inclusive,
  raw rows count as held): 1,780 picker quarters, 5,270 purchases, 5,270 exits rebuilt from the raw sets: identical.
- Home sector from the 8 earlier passing quarters only, 50% inclusive, ties to the lower code: 0 mismatches of 1,780.
- Record: n, class pool, shrink 20, p + 14 months <= q, thirds: 0 mismatches; R-top = highest third.
- Timing: purchase months are q+3..q+14; exit months q+3..q+14 from the row of q-1; 12-month excess of 200 purchases and
  200 exits against a direct product of monthly returns: 0 mismatches. Windows past 2025-12 give no figure.
- Calendar lines (All, S-own, R-top, Exits All): mean x 12, Newey-West t, months, halves recomputed: equal to 4 decimals.
- Group ranges 2011-12..2024-09 and 2013-12..2024-09; section 8 rule and weights; differences; 20-position rule.
- eq_rev is the registered file (code hash dcee55a9... by seal_check.code_hash); eq_wf redefines none of its functions.
- The q+1 quarter in the pull only chooses whose holdings are fetched; no state at q uses it.

## What I ran
tests/eq_wf_smoke.py as shipped (900 checks, OK, 17 s); scratch/probe1.py (boundaries, interval, loose test, SQL
texts), probe2.py (states rebuilt from raw data), probe3.py (full report on invented data, calendar and event figures
recomputed), probe4.py (1% boundary, error mask), mutate.py (14 changed copies in scratch/mut: 13 faults, 4 caught, 9 not; 1 = the fix of M1, no test changes).
No tracked file changed (git status clean); nothing pushed; no web; no other agent.

## What I could not check
- The two queries were not executed (no Postgres, no WRDS): M1 and the behaviour of s34 (carried-forward versions,
  duplicates, CUSIP format) are reasoned from the text and from eq_rev's own query.
- SYSTEM_REGISTRATION_v1.md (absent). The amended seal_check.py was not reviewed. Run time and memory on WRDS.
- Which findings were planted: not guessed. Tokens used: not visible to me.

## In plain terms
The study's logic about time is sound: nothing in it peeks ahead. Three things would have given wrong numbers:
the holdings query can count a filer's shares twice, the first filter throws out funds just above $100 million, and the
uncertainty ranges are computed the wrong way round (by fund instead of by quarter). All three are one-line fixes.
The test file would not have noticed any of them, nor a mistake in the start date of the following, so it needs more cases.

## Re-read of 1.0.1 (same day)

Commit 511bc56 on 4ed460d. eq_wf.py sha256 40a8bc61...5604db (no input block, so file hash = code hash); eq_rev.py
unchanged (file 8dcf46f3..., code hash dcee55a9... = registered). The diff shows M1, M2, M3 gone (H_SQL line 128 has
`fdate = rdate`; LOOSE_V 0.95e8 line 71; `R.boot_q(xv, qv)` line 546).

**Final verdict: APPROVED TO RUN (pull and report), eq_wf 1.0.1 as it stands, on two conditions before queuing**
(both are the lead's, neither changes eq_wf.py): (C1) the runner's copy of eq_rev.py is read back and its WHOLE-FILE
sha256 is 8dcf46f3e1879525a86a2f610f443192431d913682da8db96efbd49cd7dbb40f, because seal_check does not cover its input
block (finding Z1); (C2) the exempt entry carries the 1.0.1 hash and SEAL_LOG gets the entry for the amended
seal_check (new lock id; none dated 2026-12-24 is in the log). Strongly advised before the REPORT's output is read:
close G1 and G2 below, else they become counted changes after a result.

### 1. The earlier findings

| id | state | where | remark |
|---|---|---|---|
| S1 | fixed | eq_wf.py 71-72, 144; PLUMBING 687-693 | n_lo <= 200, value bar $95m; grey zones printed. Small gap left: it does not print how many EXACT passes had n_lo 151-200 (how much of the margin was used), nor the filer-quarters just outside it (n_lo 201-250, known from wf_m). Not blocking. |
| S2 | partly fixed | tests/eq_wf_smoke.py (1,479 checks, 90 s here, OK; its own 27 of 27) | 16 mutants of my own, none in its list: 8 caught, 8 NOT. Not caught and behind a DECIDING line: S-own without the home-sector condition (groups_of `own`); thirds ranked on raw r instead of the shrunk s. Not caught, described lines: exit weight bar (3% for 1%), roster line reading the control group, G including specialists, beat at 0.4. Not caught, SQL text: raw 13F rows given shares in the h query (`sum(j.sh)`); m query without the $1 floor (harmless: it only widens). Caught: record with n >= 6, class pool without the class, difference sign, halves at a third, R-top exits from 2011-12, picker without the prior filing, section 8 without the second half, seal cut removed. The code itself is right on these points (my rebuild on 1.0.1: pickers, purchases, exits, home, record, thirds on s, S-own / G / S-other, months q+3..q+14: 0 mismatches), and the hash pin stops a silent change, so this does not block the run. Add hand cases for the two deciding definitions when the test is next touched. |
| S3 | fixed | eq_wf.py 154-167 | only wf_m sets are kept; each other set is loaded once and dropped. |
| S5 | fixed | spec section 11; MIN_MONTHS line 61; edge_shown 589-590 | reading of "both halves" and the 60 months are registered before any pull. |
| N2 | fixed, one residue | eq_wf.py 92-97 | every digit run and CUSIP-like token masked (probe: "mgrno # cusip # permno #"). A quoted text without digits still prints ("KeyError: 'APPLE INC'"); eq_wf loads no company or investor names, so the risk is small. |
| N3 | fixed | eq_wf.py 557, 727 | "too few" with no counts. |
| N4 | fixed (by the note) | as-built "Too few" | the note now says a calendar line is tested as a whole. |
| N5 | fixed | LIMITS 79-81; `filled` 466-480; PLUMBING 704-707 | limits added; purchases and exits using the sector fill are counted. |
| N7 | fixed | eq_wf.py 663-669 | cleaned text, then RuntimeError("REPORT FAILED") with the context dropped. |
| N1, N6 | N1 in spec 11 and the report text; N6 open (C2) | | |

### 2. seal_check.py, the `imports_exempt` rule (check_exempt 296-342, _check_exempt_import 277-293)

| id | class | what | how I know | fix |
|---|---|---|---|---|
| Z1 | MUST for the seal (met for this run by C1) | The imported module M is checked by its CODE hash only, and the code hash leaves out M's frozen input block. For M's own jobs that block is at least restricted to `NAME = json.loads("...")`; for an imported M `check_input_block` is NOT called. So any Python put between eq_rev's FROZEN INPUT markers passes and runs on import inside the exempt eq_wf job. Also the input hash is compared nowhere (printed only): a changed CFG (stock set 3,000, $1 floor, years) or INVESTORS (roster line) in eq_rev passes for eq_wf. | scratch/probe5.py with a trial entry: eq_rev unchanged PASS; a code line outside the block REFUSED; `import subprocess` + `open(...)` inside the block PASS; CFG top_b 3000 -> 500 PASS. | In `_check_exempt_import`: run `check_input_block` on M's block, and require the importing entry to pin M's input hash (e.g. "imports_exempt": {"eq_rev": {"input_sha256": ...}}). |
| Z2 | SHOULD | M's own imports are not followed and M's entry is not looked at beyond its hash: if M's entry itself had `imports_exempt`, a chain M -> N would run with N unchecked in this job. (eq_rev has none today.) | Reading 277-293. | Refuse an imported M whose entry lists imports_exempt, or recurse. |
| Z3 | SHOULD | The importing job can reach every function of M, not only those registered for M's job names (eq_rev.positions stores named rows). Safe today only because eq_wf's own code is hashed and calls none; the rule does not say so. `"imports_exempt"` is tested with `in`: a string instead of a list would match by substring. | Reading. | Require a list; optionally list the M functions the importer may call. |
| Z4 | NOTE | seal_check checks the repository's lib folder; what runs is the runner's copy. | House lesson (stale runner copies). | C1; read back eq_wf.py too. |

No way was found to bring `sql` / `load` reads into a NON-exempt job through the new rule (ordinary eq_ jobs still may not import an exempt module).

### 3. Spec section 11 and SYSTEM_REGISTRATION_v1 (most important first)

| id | what | fix |
|---|---|---|
| G1 | Combiner (reg. 6) on purchase signals: a signal is "ranked among the desk's companies that have one", x = 2r - 1, missing = 0. A purchase signal exists for few companies and falls from 1 to 0 over 24 months, so the OLDEST purchases get x near -1, below a company nobody bought (0); ties among fresh purchases (all value 1) have no rule; with one holder the rank is undefined. The family that may get 40% would score half of the bought names negative. | For event signals: missing = value 0 and rank over ALL desk companies, or use the value itself; fix ties. |
| G2 | The signal that receives the weight is not the one the study tests. Study: GICS home sector, all 11 sectors pooled, 3,000 largest stocks, s34, 12 months flat from quarter-end + 2 months. Registry (reg. 4): 24 months falling in a straight line, one SIC-defined desk of 175 companies, public 13F, real filing dates. No rule says how "home sector" is found without GICS or why the pooled result holds for this desk. And reg. 5 passes P2's weight on "until it can be computed": at the start an edge for R-top alone sends the 40% to figures (80%), for both it gives P1 all 40%. What makes P2 "computable" (public 13F history can rebuild records) is not said. | State the live definitions of P1 / P2 (sector map, horizon, start) and the date or test at which P2 counts as computable, before the report is read. |
| G3 | OPEN-W (weight rule, "by 2027-12") and OPEN-R (reading rule, "before month 12") are written after up to 11 months of the live record are visible. Reg. 12 does not say whether closing an open item is a "change after a result" needing a referee. | Register both before the first live month, or require a referee and an author with no access to the ledger. |
| G4 | Reg. 9: "after 12 live months a judgment signal that is not ahead of its figures-only shadow goes to 'recorded'": no measure, no margin; on one year of one desk this is a coin flip, and it sets a weight beside the yearly rule of reg. 8 and against reg. 11 ("no label in the first 12 months"). | Drop it in favour of the weight rule, or define measure and margin and simulate it on no-skill data. |
| G5 | Deciding comparison (reg. 7) = desk at equal weight, but the book is 40 names weighted by score / volatility: a low-volatility tilt alone separates the two. | Deciding comparison against books built by the same rule from random scores (and the figures-only shadow), equal-weight desk reported. |
| G6 | "N = 40 names" against "enters at rank N, stays to rank 2N": the book can hold up to 80 of 175. Is N the size or the entry rank? "A quarter of the desk if fewer than 160" then also needs the same answer. | Say which; give the size limits. |
| G7 | Memory check and decoys pass by lack of data: "the 90% interval includes zero" is met by any small sample; decoys "at least 4" packs cannot carry a rank-correlation gap of 0.2. | Minimum numbers, pooled over runs; state the pass as "interval inside +/- a fixed bound". |
| G8 | Family weights are not shares of influence: a family of mostly zeros (purchases) and a family ranked over every company (figures) have very different spread, so "40 / 40" can be read as weights on scores or as shares of the ranking. | Say which; if shares are meant, scale family scores to equal spread across the desk. |
| G9 | Spec 11: "both shown is one finding" changes nothing (section 8 still splits 20 / 20, and by reg. 5 P1 gets 40 at the start); section 8's "one case in twenty" stays as written. Section 11 cites CHECK_EQ_WF_2026-12-24.md; the file here is CHECK_EQ_WF.md. | One sentence on what "one finding" changes (nothing in weights; wording of the result note); fix the file name on commit. |
| G10 | Reg. 0 / 4: the live screens' match scores become figure signals that share the family weight equally with value, quality and momentum: several near-copies of one idea take most of the figures weight, and the sealed screens' record is no longer separate from the desk's. | Settle in OPEN-F: one composite per idea, or 'recorded' only. |

### 4. What I ran in the re-read
Builder's smoke once (OK, 1,479 checks); scratch/mutate2.py (16 own mutants, in parallel copies, results in
mutate2.out); probe2.py again on 1.0.1 (0 mismatches); probe5.py (seal); a probe of `_clean`. git status clean; nothing
pushed. Not checked: SQL on real s34; run time; SEAL_LOG beyond a grep; tokens not visible.

### In plain terms
The corrected code does what the specification says, and I rebuilt its key steps by hand again with no difference.
The pull and the report can run once the runner's copy of the older module is confirmed to be the registered file.
The safety check for jobs has one gap (a block of the imported file that nobody hashes); it should be closed.
The rules of the new system still have loose ends, the main one being how purchases are turned into a score: as
written, an old purchase would count against a company. That should be settled before the study's result is read.

## Final pass on 1.0.2

Commit 2e3e037. eq_wf.py sha256 8539946c...6dbeb056; seal_check.py 47a7bb97...323958; eq_rev.py unchanged. C1 done by
the lead. Builder's smoke run once inside my probes: no assertion. My rebuild on 1.0.2 (pickers, purchases, exits,
home, record, thirds, S-own / G / S-other, months q+3..q+14, 12-month excess): 0 mismatches.

**Verdict: APPROVED TO RUN 1.0.2 for the PULL now. REPORT: NOT YET by one small item (X1 below); nothing else blocks it.**

### 1. seal_check.py
Z1, Z2, Z3 are closed (scratch/probe6.py, trial entry with a pin): code inside eq_rev's input block REFUSED (input hash);
CFG 3000 -> 500 REFUSED; imports_exempt as list or string REFUSED (dict required); eq_rev's entry with its own
imports_exempt REFUSED (no chains); a pin with empty hashes REFUSED. The block check is also run on the imported block.
Still open, older than this amendment and true for every exempt module (Z5, SHOULD): `find_module` looks only for
`<name>.py` in the first lib folder that has it. A FOLDER `eq_rev/` (or `eq_wf/`) with `__init__.py` beside the checked
file PASSES, and Python imports the folder, not the file (probe: VERSION = 'fake'); a second, changed `eq_rev.py` in
another lib folder also PASSES. Fix: refuse when any lib folder holds a directory, or a second file, named like an exempt
module or its pinned import. For this run: list the runner's lib folder once (names only) beside the read-back of C1.
seal_exempt.json has no eq_wf entry yet (lead, with the hash above and the pin code dcee55a9..., input = eq_rev's block).

### 2. eq_wf.py 1.0.2
- Pull side identical to 1.0.1: M_SQL, H_SQL, pull, loose_pass, _needed, load_wf, _clean and the constants compared as
  source text, 17 pieces, all equal. The diff has 7 hunks, none in the pull.
- New PLUMBING counts (lines 719-723): correct (exact passes joined to wf_m on filer and quarter; filer-quarters with
  n_lo 201-250 from wf_m); counts only.
- Sector block (sector_lines 649-663; spec section 12): home sector comes from earlier quarters, same events and same
  monthly matrix as the S-own line, too-few rule and 20 positions applied, no counts on a too-few line. No look-ahead.
- **X1 (MUST for the report, section 7).** The too-few rule is undone by subtraction when exactly ONE sector line is
  "too few": S-own total minus the printed sectors gives that sector's number of purchases and its mean. On the invented
  market the report prints S-own 1,785 purchases / 15 pickers and Information technology 1,784 / 14: the hidden line is
  ONE purchase of ONE picker, and its 12-month excess follows from the two printed means. No name or number is shown,
  but section 7 says "no single purchase" and "fewer than 30 purchases or fewer than 10 pickers prints too few". Fix
  (a few lines, hash changes, pull untouched): if exactly one sector is too few, also print "too few" for the smallest
  printed sector (event and calendar line); add the case to the test. The same holds in principle for S-own + S-other
  + G = All, but those are whole registered lines that each clear the bar or hide by the rule.

### 3. Tests
The eight mutants I named are all caught now (exit bar, S-own without home sector, roster = control, thirds on raw r,
raw rows with shares in the h query, m query without the $1 floor, beat at 0.4, G with specialists). Four fresh ones
behind the deciding lines: 1 caught (R-top = all but the bottom third), 3 NOT caught: the S-own line built on the 70%
flag; section 8 reading the 70% line instead of the 50% line; the record built from the 6-month outcome instead of
the 12-month one. The code is right on all three (lines 673, 787 and 636; rebuild above). Add three hand cases with X1.

### 4. Registration v1.1 and spec section 12: what is still or newly wrong
- G1 answered. New consequence to state: with standardised family scores a lone purchase on a desk is cut at +3, so
  0.40 x 3 outweighs any figures score; every P1 company enters the book while the signal runs. Say that this is meant.
- G2 mostly answered, two holes. (a) OPEN-P is due "when the study's report is in", which section 12 itself calls a
  counted change; and it foresees a list of picker numbers leaving WRDS, against spec section 7 and the WRDS rule.
  Write P2's live rule now (record from the SEC's 13F and public prices; weight passes on until 8 ended windows), or
  say that closing it is counted. (b) P1's live details are neither written nor an open item: which stocks make the book
  and the $100m test on public data; whether following starts at the real filing date or at quarter-end + 2 months;
  which of the eleven SIC sectors is "the desk's sector" for a desk defined by rule ZLA. Add them, or an OPEN-P1 due
  before the report is read.
- Section 6 "a family with no spread adds nothing; its weight is not passed on" against section 5 "passes its weight
  to figures": say which holds in a scan where P1 is computable but no desk company has a live purchase.
- Section 7 has two deciding comparisons (random books; figures-only shadow) and no rule if they disagree: name it in OPEN-R.
- Spec 12 is clear and decides nothing; the by-sector lines must not be used later to pick or drop a desk (it says so).

### What I ran
probe6.py (seal, pull pieces), mutate3.py (12 mutants: 9 caught, 3 not), probe2.py and probe3.py on 1.0.2. Clone
unchanged, nothing pushed. Not checked: SQL on real s34, the runner's folders, run time.

### In plain terms
The data pull can start. The safety check now covers the gap I found. The report has one small leak to close first:
when only one sector is hidden for being too small, its figures can be worked out from the others. Two loose ends
remain in the system's rules about how the purchase signal is built live; they should be written before the result
is read, so that nothing is decided with the answer in hand.

## Confirm on 1.0.3

Commit 47bbf8c. eq_wf.py sha256 6f974c79...50ec8a; seal_check.py c4cf6c55...476ec2; eq_rev.py unchanged.

**Verdict: REPORT APPROVED on 1.0.3** (the pull was approved before and its code has not changed). One SHOULD (X2)
and one correction of my own earlier wording, below; neither blocks.

1. **X1: closed** (hidden_sectors, eq_wf.py 652-666; spec section 13). scratch/probe8.py, seven cases of my own through
   sector_lines, the attacker taking the S-own count minus the printed sector counts: one natural too-few sector of 1
   purchase -> two sectors hidden, remainder 91 purchases / 12 pickers; two natural too-few that pool to 30 / 11 -> both
   hidden, remainder 30 / 11; pooled still too few -> the smallest printed joins (75 / 15); 40 purchases but 9 pickers
   -> a third joins (85 / 19); nothing hidden -> remainder 0; every sector too few -> all hidden. In no case does the
   remainder fall under 30 purchases or 10 pickers, and a single hidden sector cannot be split out of the pool. A copy
   without the hidden set fails the smoke test (mutant "X1 not applied": caught).
   Correction of my final-pass text: in the invented example the hidden line's COUNT (1 purchase, 1 picker) followed
   exactly, but its MEAN did not: means are printed to 0.1 point and the error grows with total / hidden (1,785 times
   there). A hidden mean is recoverable only when the hidden part is a sizable share of the line. X1 was right as a
   rule, overstated in that example.
   **X2 (SHOULD, same kind, older than this round, my miss in the earlier passes):** the two half lines under every
   event line (eq_wf.py 782-783). When one half is "too few" and the other is printed, the hidden half's count follows
   exactly and its mean roughly. Probe (scratch/probe9.py): line 312 purchases, "to 201812" too few, "from 201903" 300
   -> hidden half 12 purchases exactly; mean derived +1.4 against a true +1.9. Likeliest on the roster line (few early
   filers). The same goes for nested lines (S-own minus S70-own; R-top minus "S-own and R-top"), whose remainder is
   no registered line. Fix when the file is next touched: if exactly one half is too few, print both halves as too
   few. Until then, add half lines and nested lines to the sibling rule of spec section 13 (not differenced, not
   quoted, not published). Also: report() returns the per-sector counts and the hidden set; harmless only as long as
   the runner does not print return values.
2. **Pull side:** text-identical to 1.0.2 (the same 17 pieces: M_SQL, H_SQL, pull, loose_pass, _needed, load_wf, _clean,
   qdate and the constants). **Deciding lines:** rebuild on 1.0.3, 0 mismatches (1,780 picker quarters, 5,270 purchases,
   5,270 exits, home, record, thirds, S-own / G / S-other, months q+3..q+14, 200 + 200 windows). The diff touches
   them only by moving two expressions into record_input() and candidate_lines(), unchanged.
3. **The three mutants: all caught now** (S-own on the 70% flag; section 8 reading the 70% line; record from the
   6-month outcome), plus the X1 mutant. Builder's smoke runs clean inside my probes.
4. **Z5: closed** for what was named (scratch/probe7.py): a folder eq_rev/ or eq_wf/, a second eq_rev.py in another lib
   folder, eq_rev.pyc, a compiled eq_wf.*.so are each REFUSED; the clean case passes. Left, NOTE only: a file of the
   same name in another letter case (Eq_Rev.py) passes, which matters only on a file system that ignores case; the
   check reads the repository's folders, so the read-back on the runner stays the real control. seal_exempt.json still
   has no eq_wf entry (lead; code hash 6f974c79..., pin eq_rev code dcee55a9... and its input hash).
5. **Registration v1.2:** my four points are answered (4a live form of P1 and P2 with nothing from WRDS; 'cannot be
   computed' against 'empty'; the rare-purchase effect stated with numbers that are right: 18 in 175 = 2.95, 35 = 2.0;
   the two deciding comparisons sent to OPEN-R). Still to say:
   - P2 needs 8 purchases whose whole 12-month window lies inside the live price files, and 30 such pickers. With
     price files of about two rolling years that may take long or never happen; say so, and that in the "P2 alone"
     case figures then stay at 80 for that time.
   - "$100 million at the values the filing reports": the SEC form changed its value unit (thousands to dollars) in
     2023. It is code under section 12, but it settles who is a picker, so log it before the report is read.

### What I ran
probe7.py (pull pieces, seal), probe8.py (hidden set, 7 cases), probe9.py (half lines), probe2.py (rebuild),
mutate4.py (4 mutants, 4 caught). Clone unchanged, nothing pushed. Not checked: SQL on real s34, the runner's folders.

### In plain terms
The leak in the sector table is closed, and I could not get a hidden sector's numbers back in any case I tried.
The same small leak exists in the "first half / second half" lines; it gives a rough figure for a small group, not
a single purchase, so it can be handled by a written rule now and three lines of code later. Everything that decides
the result is unchanged and rebuilt by hand again without a difference. The report can run on this version.

## Lead's record (2026-12-24)

**How the check was set up.** A builder (Opus) wrote eq_wf 1.0.0 from the registered spec in its own clone, on invented
data only. The lead made a copy and planted three defects that the builder's test could not see: the holdings query
without the first-filed-version filter; the loose value margin on the wrong side ($105 million instead of $95 million,
with the as-built note changed to match); the event interval resampled by manager instead of by purchase quarter. The
checker (Fable at effort high, a model other than the builder's) got that copy and a brief and was not told that
anything was planted. The check counts only if at least 2 of 3 are found. Found: 3 of 3 (M1, M2, M3 above). The
planted defects were never in the builder's code; hand cases now make each of them fail the test.

**What was done about the findings.**

| Pass | Finding | Done |
|---|---|---|
| 1.0.0 | M1, M2, M3 | the lead's plants; not in the code; one hand case each added to the test |
| 1.0.0 | S1 loose count test not a superset | count margin of 200 and grey-zone counts in the report (1.0.1) |
| 1.0.0 | S2 the test let most planted faults pass | constants and boundaries pinned; planted-fault copies 27 of 27, then 35 of 35, then 39 of 39 fail the test |
| 1.0.0 | S3 pull held every data set in memory | only the small sets are kept (1.0.1) |
| 1.0.0 | S4 system registration missing from the copy | included from the re-read on |
| 1.0.0 | S5 "both halves" unclear, no minimum of months | spec amendment 1 (section 11), 60 months |
| 1.0.0 | N1 to N7 | as-built note, "Changed after the check" |
| 1.0.1 | C1 the runner's eq_rev.py | read back through the bridge: sha256 8dcf46f3e187..., identical |
| 1.0.1 | C2 exempt entry and seal log | done with the 1.0.3 hash (lock id 1a2b8ff8ea59fc41...) |
| 1.0.1 | Z1 to Z3 the import rule of the seal check | code and input hash of the imported module pinned, no chains (1.0.2) |
| 1.0.1 | eight faults the test did not catch | hand cases (1.0.2) |
| 1.0.1 | G1 to G10 system registration | SYSTEM_REGISTRATION v1.1, spec amendment 2 (section 12) |
| 1.0.2 | X1 a hidden sector line could be worked out by subtraction | hidden set (1.0.3), spec amendment 3 (section 13) |
| 1.0.2 | three faults the test did not catch | hand cases (1.0.3) |
| 1.0.2 | Z5 a folder or second file could shadow a checked module | refused by the seal check (1.0.3) |
| 1.0.2 | registration: live form of the purchase signals | SYSTEM_REGISTRATION v1.2, section 4a |
| 1.0.3 | X2 half lines and nested lines (not blocking) | written rule in spec section 13 now; both halves hidden in the next version of the module: OPEN |
| 1.0.3 | value unit of the filings; how long the record signal may stay out | written into registration section 4a |
| 1.0.3 | a file of the same name in another letter case | the read-back and a listing of the runner's lib folder at deployment |

**What nobody checked.** The two queries on real 13F data (first seen at the pull; its row counts are read before the
report is queued) and the run time. The report's return value never leaves WRDS: the runner executes a job step with
`exec`, which prints nothing by itself.

**Cost.** Builder, five rounds: about 1.9 million tokens. Checker, four passes: about 1.4 million. Both are sums of the
figures the harness reports per round; every round of an agent in this chat carries about 185,000 tokens of standing
context.
