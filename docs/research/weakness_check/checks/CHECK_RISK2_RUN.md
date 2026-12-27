THE RUN STANDS, WITH CORRECTIONS (consequence 8e checked; it waits for MUST 1)

# Independent run check: risk version gm-3.1.0-risk2, the deciding run (entry item 7)

Checker: a separate Opus agent, 2026-12-27. I did not propose, referee, build, code-check or run this version. Own clone
of haing-dev/stock-screener at ceaa958 (origin/main HEAD at the start), scratch in agents/risk2_runcheck/scratch (not in
the repo). This file is the only file I wrote in the repo.

Checked against: gm/CHANGES.md entry "risk version gm-3.1.0-risk2" items 1-14, its ADDENDUM 2026-12-21 and the NOTE
2026-12-27 (job names v2 for v1); REFEREE_RISK2_NO_CEILING.md with its ADDENDUM RULING; CHECK_RISK2_CODE.md with its
RECHECK; risk2_run/BUILD_RISK2_CORRECTIONS.md; for the form, CHECK_RISK_RUN.md and risk_run/RISK_RUN_REPORT.txt.

Material checked: tools/bbgq/results/gm_risk2_gate_a_v2.txt (fb67749), tools/bbgq/results/gm_risk2_v2.txt,
docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv and the two new rows of
gm/trials.csv (all three in ceaa958).

Limits set by the lead and kept: no PC access; no engine run on real data (the cloud cache is not the registered store);
numbers computed only from the committed csv and the two reports; no workflow started.

Result in one line: the reports are complete, every pin and input check passed, the reproduction gate reproduces all 22
figures and the csv digit for digit, the printed measures give 8e and nothing else, and everything I could recompute
agrees. One registered requirement is not met by this check: item 7 asks for every deciding number to be recomputed
with the checker's own code, and the RISK2 design-period series exist only on the PC (MUST 1).

---------------------------------------------------------------------------------------------------------------------

## The consequence, as checked

| check | RISK2 | incumbent | rule (entry item 6) | result |
|---|---|---|---|---|
| (i) largest single-market loss 1975-2010 | -0.04508 (eq_au_asx 1987-10) | -0.09893 (fx_brl 1999-01) | RISK2 strictly above | holds |
| (ii) months cut by the 5x limit, 1975-1989 | 0.0333 (6 of 180) | 0.2000 (36 of 180) | strictly lower (incumbent not 0) | holds |
| (ii) months cut by the 5x limit, 1990-2010 | 0.0198 (5 of 252) | 0.2619 (66 of 252) | strictly lower (incumbent not 0) | holds |
| (iii) cost per unit of risk | 0.10340 (1.105%/yr) | 0.10946 (1.130%/yr) | not higher (a tie holds) | holds |
| RETURN paired_sr_test, n 432 | dSR -0.0440, lb95 -0.1184, p 0.8144 | | identical, or lb95 > -0.10 strictly | does not hold |

RISK holds and RETURN does not, on a clean run with n = 432 and series that are not identical: consequence **8e**, the
twelfth live line 'risk2' with label B. Label B in the report equals the entry's text character for character (checked
by script, whitespace of the entry's line breaks folded):

"Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it earned less per unit of risk
than the main book, by more than the 0.10 we allow. We picked it in December 2026 after seeing how the first version
and each of its three rules did on old data. Not tested."

8d needs RETURN; 8f needs a failed or missing RISK check; 8g needs a stop, n other than 432, identical series or an
error found by this check. None applies, subject to MUST 1. The smallest margins are (iii) 0.006 and RETURN 0.018
(lb95 -0.1184 against -0.10), both far above the printed rounding (5 and 4 decimals).

---------------------------------------------------------------------------------------------------------------------

## Item 1. The reports are complete and as the jobs write them: PASS

Completeness
- gm_risk2_gate_a_v2.txt: 70 lines (CRLF, as written on the PC), header to "=== END === 384s". Ends with
  "GATE (a) PASS | 24 of 24 reference items PASS at difference 0 with the wrappers installed and the keys off | wrapped =
  unwrapped in 24 of 24". All 24 reference lines say "max abs diff 0.0e+00 | required: difference 0" (M1 of the code
  check met).
- gm_risk2_v2.txt: 175 lines (CRLF), from "=== gm_risk2_v2 === gm_risk2_v2 1.1.0 ... started 2026-12-27 18:55:55 UTC" to
  "gm_risk2_v2 DONE 398s", in the order of Job.run(): pins, platform, engine and freeze, trial-log preflight, input check,
  configs, inputs, names, reproduction gate, recheck, design block, decision, reported lines, 2011-2026 block, GATE R,
  trial rows, GATE R kept, running count, plain words, DONE. No STOP line.
- The only "FAIL" anywhere in either report is the word in "RETURN FAILS" on the DECISION line.
- The times fit together. The start (18:55:55) plus 398 s gives 19:02:33. The trial rows carry 19:02. The commit ceaa958
  is at 19:07:28. "RUNS done ... (396s)" and "INPUTS built (372s)" are both read from the same start clock (t0), as the
  code prints them.

Pins and checks: every line PASS or IDENTICAL
- Gate (a) job: 19 of 19 pin lines.
  - JOB FILE x5, IMPORTED risk.py and inputs2.py.
  - gm code vs engine_ref.json: 21 files, none differing.
  - FREEZE e0a9c597...: PASS.
  - LIB gm_engine.py ac43a33c... = freeze: PASS.
  - gm\data: PASS.
  - TRIAL LOG PREFLIGHT 6c3d104e... (103 rows): PASS.
  - INPUT CHECK (a)-(g): PASS.
- Deciding job: 58 of 58 pin lines.
  - JOB FILE x8: each with its registered sha256.
  - IMPORTED x6: "from the job's copy".
  - FREEZE: PASS. GM CODE vs freeze, vs engine_ref.json and gm\data: IDENTICAL.
  - LIB gm_engine.py and diag_a2.py = freeze: PASS.
  - TRIAL LOG PREFLIGHT: PASS. INPUT CHECK (a)-(g): PASS.
  - STORE: 239 of 239 copies equal the accepted sha256.
  - RISK2 DEFINITION and hash 3c0890a465 (registered): PASS. RECHECK right before RISK2's books: PASS.
  - NAMES x5: PASS. REPRO x23: PASS.
- The repository files match the hashes the reports print:
  - jobs: gm_risk2_gate_a_v2.py 2f628e64...6474eac5 and gm_risk2_v2.py ecabee5e...b9900d56 (= the NOTE 2026-12-27).
  - tools/gm_risk: risk.py 5b99b67f..., run.py 51ca76ce..., risk2.py 3e10c873..., inputs2.py b8da755b...,
    __init__.py 925bdf9b..., INPUT_MANIFEST_2026-12-10.txt ce51b176....
  - `git log` on risk.py and run.py stops at 74649e6 (2026-12-10): byte-identical, as item 2 requires.
  - tools/__init__.py does not exist in the repo. The job ships it as an empty file: e3b0c442... is the sha256 of
    zero bytes.

Input record (S8 of the code check)
- INPUT RECORD DIGEST 90a5a44fcf4d095b44595c8667617dd2474c1221de00f0d1b668ad4b5bd3e4e9 is in both reports.
- The zip sha256 95a201dd2cb602f2e27848881d249e68813f69f9dd22e30492ddacc6bc518343 is in both reports.
- The 17 "converted by record" lines are identical in both reports: same names, same on-disk sha256.
- The original digest 378d65b0... = the freeze record's, in both reports.
- Exact 222 / converted 17, as the addendum expects.

Order (entry item 13, addendum item 2)
- Gate (a) report committed: fb67749, committer time 2026-12-27 18:53:35 UTC.
- The deciding job started at 18:55:55 UTC: printed in its header and in the GATE R file name ..._20261227T185555Z.csv.
  That is 2 min 20 s after the commit.
- The gate (a) run itself (384 s) therefore ended at or before about 18:53. Its report is in fb67749, so it ended before
  that commit.
- So the times show the order the entry requires: gate (a) passed, then its report was committed, then the deciding job
  started.
- Two caveats.
  - The two times come from two clocks: the lead's git client and the PC.
  - The gate (a) report prints no start or end time.
  - So the order rests on the clocks not differing by more than 2 min 20 s. Nothing suggests they did.
- The gate (a) job also printed its TRIAL LOG PREFLIGHT PASS for the deciding job, as the recheck asked.

Platform line (addendum item 5)
- Now: python 3.15.0, numpy 2.5.4, pandas 3.1.1, scipy 1.18.1.
- First risk run: "not recorded".
- engine_ref.json's versions (made 2026-11-27): 3.13.18 / 2.5.3 / 3.0.5 / 1.18.1, labelled as such. As required.

## Item 2. Reproduction gate: 22 of 22 figures and the csv, digit for digit: PASS

Each figure was parsed by script from three places: RISK_RUN_REPORT.txt (or, for the two 1975-2010 Sharpes, the RESULT
paragraph of the first risk entry, with CHECK_RISK_RUN.md's 1.4292 / 1.2835), the report's "2026-12-10" column, and its
"now" column. All three agree for every figure.

| figure | RISK_RUN_REPORT / RESULT | job's 2026-12-10 | reproduced |
|---|---|---|---|
| Sharpe incumbent 1975-1989 / 1990-2010 | 1.219 / 1.578 | 1.219 / 1.578 | 1.219 / 1.578 |
| Sharpe gm-3.0.0-risk 1975-1989 / 1990-2010 | 1.113 / 1.401 | 1.113 / 1.401 | 1.113 / 1.401 |
| Sharpe F1 alone 1975-1989 / 1990-2010 | 1.211 / 1.510 | 1.211 / 1.510 | 1.211 / 1.510 |
| Sharpe F3 alone 1975-1989 / 1990-2010 | 1.256 / 1.567 | 1.256 / 1.567 | 1.256 / 1.567 |
| (i) incumbent | fx_brl 1999-01 -0.09893 | same | same |
| (i) gm-3.0.0-risk | eq_au_asx 1987-10 -0.04490 | same | same |
| (ii) incumbent 1975-1989 / 1990-2010 | 0.2000 / 0.2619 | same | same |
| (ii) gm-3.0.0-risk 1975-1989 / 1990-2010 | 0.0778 / 0.0079 | same | same |
| (iii) incumbent / gm-3.0.0-risk | 0.10946 / 0.09541 | same | same |
| RETURN n / dSR / lb95 / p | 432 / -0.1457 / -0.2634 / 0.9574 | same | same |
| Sharpe 1975-2010 incumbent / gm-3.0.0-risk | 1.429 / 1.284 | same | same |
| gm-3.0.0-risk seal=None net 2011-01..2026-09 vs candidate_net csv (7582128610d1...) | - | - | 189 months, 0 differ, largest 5.0e-11 (the file's 10-decimal rounding) |

The entry's own list agrees as well: incumbent 1.219 / 1.578, i.e. 1.429; RETURN n 432, -0.1457, -0.2634, 0.9574.

Beyond the gate, also identical to RISK_RUN_REPORT.txt, character for character:
- all 12 era lines of the four reproduced books (1975-1989, 1990-2010, 2011-2026);
- F1 alone's and F3 alone's described (i) / (ii) / (iii);
- the 2011-2026 limit-binding and cost lines of the four books;
- the gross-notional lines;
- the F1 floor counts (272 / 434 / 402);
- the 2011-2026 largest single-market losses.

So the PC reproduced the first run in full, not only the 22 gated cells.

## Item 3. The decision, re-derived from the printed measures: 8e

- (i): -0.04508 > -0.09893, holds strictly.
- (ii): 0.0333 < 0.2000 (1975-1989) and 0.0198 < 0.2619 (1990-2010). The incumbent's share is not 0 in either era, so
  the "counts as held" clause is not used. Holds in both eras.
- (iii): 0.10340 <= 0.10946, holds.
- RETURN: n 432 = 432 expected. Not 'identical': "identical no". The csv and the era lines differ from the incumbent's
  (e.g. 1990-2010 Sharpe 1.494 vs 1.578). lb95 -0.1184 is not > -0.10 (NI_MARGIN), so it does not hold.
- Item 8 then reads as follows.
  - d: needs RETURN to hold. Not met.
  - e: RISK holds and RETURN does not (lb95 at or below -0.10). Met.
  - f: no RISK check failed or was missing. Not met.
  - g: no stop, n is 432, the series are not identical. Met only if this check finds an error, and I found none.
- So the consequence is **8e**. The job's DECISION line and its letter() say the same.

The decision does not read the 2011-2026 block (item 8 (h)). In gm_risk2_v2.py, `deciding()` builds `m` only from the
sealed design books:
- `rd[INC]` and `r2d[R2L]` (lines 614-657);
- `letter()` calls run.py `decide(m)`, which reads m["i"], m["ii"], m["iii"] and m["ret"] (run.py lines 347-369),
  plus n and the identical flags;
- the letter is fixed (line 674) and printed (line 676) before any seal=None book (`books_l`) is measured.

The 2011-2026 block comes after it and only prints. The design inputs and the uncut inputs agree on every design month
("R 0, D 0, S.E 0, S.C 0, S.V 0, days 0").

## Item 4. What I recomputed in the cloud, and what I could not

GATE R csv (risk2_net_2011-01_2026-09.csv)
- The sha256 is 40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036, the one printed twice in the report.
- 189 rows, 2011-01..2026-09 without a gap, no empty value, LF endings.

My own code (scratch recompute.py; pandas formulas for skew and excess kurtosis):

| 2011-01..2026-09, RISK2 | report | mine (unrounded) |
|---|---|---|
| return | 3.51%/yr | 3.5118% |
| volatility | 10.38% | 10.3806% |
| Sharpe | 0.338 | 0.33830 |
| worst month | -8.21% | -8.2136% |
| worst fall | -20.4% | -20.449% |
| skew / excess kurtosis | 0.04 / 1.33 | 0.0365 / 1.3327 |

The same code on the committed gm-3.0.0-risk csv gives 3.30 / 10.49 / 0.315 / -9.20 / -20.4 / -0.05 / 1.40 = the
report's line. So the code agrees with the job's measure on a known series. The RISK2 and gm-3.0.0-risk csvs differ in
all 189 months: correlation 0.9951, largest difference 0.0152.

Design block, internal consistency (from the printed lines only)

| check | result |
|---|---|
| Sharpe = return / volatility per era | RISK2 12.89/10.50 = 1.228, 16.12/10.79 = 1.494, 3.51/10.38 = 0.338: as printed |
| 1975-2010 Sharpe pooled from the two era lines (rounded inputs) | incumbent 1.4293 (gated 1.429); gm-3.0.0-risk 1.2840 (gated 1.284); RISK2 1.3849 |
| implied dSR RISK2 minus incumbent | -0.0443 from rounded era lines, against the printed -0.0440 (the difference is rounding: the same method gives -0.1452 against the first run's exact -0.1457) |
| H3 rescaling factors 0.10 / pooled volatility | incumbent 0.970 (printed 0.970); RISK2 0.937 (printed 0.938; rounding) |
| (iii) = cost / gross volatility | gross volatility implied 10.32% (incumbent), 10.69% (RISK2): next to the net volatilities 10.31% / 10.67%, as expected |
| shares = counts / months | 6/180 = 0.0333, 5/252 = 0.0198, 36/180 = 0.2000, 66/252 = 0.2619; 2011-2026 24/189 = 0.1270, 123/189 = 0.6508 |
| H3 tail line | wm_cha / dd_cha -0.1785 = RISK2's 1975-1989 worst month -17.85%; incumbent -0.1790 = -17.90% |
| trial row, design | sr_9010 1.494 = the 1990-2010 era Sharpe; t 6.85 = 1.494 x sqrt(252/12) = 6.846; maxdd -0.127 = the 1990-2010 worst fall; sr_7589 1.228 = the 1975-1989 era Sharpe |
| bootstrap plausibility (rough, not a recomputation) | lb95 - dSR = 0.0744, so se about 0.045; a normal approximation gives p about 0.83 against the printed 0.8144 (the first run's figures show the same kind of gap: 0.979 vs 0.9574) |
| F1 floors | RISK2's floored market-months (272 / 434 / 402, same markets) = F1 alone's and gm-3.0.0-risk's, as they must be: the floor depends on volatility only |
| limit | RISK2's own weighted gross largest 5.00 in each era (the 5x limit holds) |

What I could NOT recompute
- RISK2's 1975-2010 monthly series, the incumbent's, and so the six deciding numbers. These are (i), (ii) in both eras,
  (iii), dSR, lb95 and p.
- Those series exist only on the PC, built from the 239-file store with the licensed MSCI file. They were not saved to
  the repository; the entry asks only for the 2011-2026 csv.
- The cloud cache is not the registered store (67 Yahoo files differ, RBI and MSCI files missing), and the lead's limits
  forbid an engine run on it.

What that leaves resting on the job's code as checked
- The measures are run.py's `largest_loss`, `limit_share` and `cost_per_risk` (gm_risk2_v2.py lines 624-651). run.py is
  byte-identical to the code that CHECK_RISK_RUN.md (2026-12-10) recomputed with its own code, to every printed digit, on
  the incumbent, gm-3.0.0-risk and F3 alone.
- RETURN is the frozen gm.stats.paired_sr_test, with the same call as the first run.
- This run's reproduction gate shows that the same functions, on this PC and these bytes, still give those figures.
- RISK2's book is A1_INCUMBENT run through risk.py's wrappers, with the vol_floor and gross_weights keys and no
  cost_ceiling key. These wrappers were code-checked on 2026-12-10 and again in CHECK_RISK2_CODE (19 plants, 16 caught by
  the smoke, 3 by the checker).
- They produced F1 alone (vol_floor only) and F3 alone (gross_weights only), which reproduced exactly in this run.
- tests/gm_risk2_smoke.py S4 recomputes RETURN, (ii) and the GATE R csv independently on a synthetic run. Plants P13-P15
  are caught.
- The definition and hash were checked twice in the run (RISK2 DEFINITION, RECHECK).
- What is not covered by an independent computation on real data: RISK2's own 432-month design series, and the measures
  read from it. This is the gap MUST 1 closes.

## Item 5. Trial rows: PASS; the 1.495 is the registered row form, not a defect

- The two TRIAL ROW lines, after the prefix "TRIAL ROW for gm/trials.csv (the lead appends it): " and without the
  report's CR line ending, equal gm/trials.csv lines 157 and 158 byte for byte (3,056 and 3,079 bytes). gm/trials.csv
  has no CR, ends with LF, and ceaa958 adds exactly these 2 lines and removes none (numstat 2 / 0).
- Book / pod digest by diag_a2.trial_rows_digest: 6c3d104ee2c7e3a29fb664ba6e775dfded0f8ff3a5456b0993cb7c134a341f48,
  103 rows, at ceaa958~1 and at ceaa958. That equals FREEZE_2026-11-28.json "trial_log". Unchanged.
- tests/holdout_smoke.py: HOLDOUT SMOKE OK.
- tests/gm_risk2_smoke.py: GM RISK2 SMOKE OK | 139 passed, 0 failed | invented data, 63 s. I did not run `--full`: it
  needs a store and was run at the build and the code check.
- Note: the PC's lib\gm\trials.csv (sha256 25d57e763296d2ec) is the repository file as of 22c775d (2026-11-28, 145
  lines, before the freeze), not today's file. The job appended to a temporary copy of it, as the addendum says. Its
  book / pod digest equals the freeze's, so nothing depends on this.
- The second row ("risk:risk2:2011-2026") carries sr_9010 1.495 where the design row carries 1.494, with t, maxdd, sr_7589
  and turnover equal. This is what the registered row form produces.
  - The job's `trial_rows` is run.py `trial_rows` (gm.stats.summary over 1990-2010 and 1975-1989) applied to the
    seal=None run.
  - The seal=None run equals the sealed run on design months except 2010-12. There the sealed run ends its holdings at
    the 2010-12-31 close, while the seal=None run's k = 1 return runs into January 2011. CHECK_RISK_RUN.md job 3 measured
    exactly this difference for the first run.
  - The first run's rows show the same pattern: F2 alone 1.421 (design) and 1.422 (2011-2026).
  - So the row named "2011-2026" holds design-window statistics of the seal=None run, not a 2011-2026 statistic. Its
    note says "seal=None run (2011-2026 lines)". No 2011+ statistic is in the trial log.
  - Not a defect. It changes nothing. The RESULT paragraph should say it in one clause (SHOULD 1).

## Item 6. No other RISK2 number in the history; no third risk version opened: PASS

- I searched every branch of the clone (1,169 commits) with `git log --all -S` for the strings 0.10340, 0.8144, 0.0440,
  0.1184, 1.105%, "0.0333 (6 of 180)", 40d3bab1, 1.3849 and "risk2_net_2011".
  - Every hit for a RISK2 figure is ceaa958.
  - The other hits for the short numbers (0.1184, 0.8144, 0.0440, 1.3849, 1.385) are raw data commits: macro, monitor,
    price store, site exports, dated before the run or unrelated. I opened the 2026-12-27 18:26 "store copy" (6ebfdcd):
    forecast-bot data files.
  - "risk:risk2" appears before ceaa958 only as the template string in the job code and its smoke test (a8703bd,
    248a5ab).
  - "risk2_net_2011" appears before ceaa958 only as the registered path (fa3f5c1, ee67c9a, a8703bd, 248a5ab).
- risk2_run/build_gates_cloud_2026-12-21.txt holds positions PASS/FAIL, cell counts and the 22 old figures only.
- `git grep` finds no "risk3" and no gm-3.2 or later risk version.
- The reports name only incumbent, gm-3.0.0-risk, F1 alone, F3 alone (reproductions) and RISK2, and open no further
  version. Item 10 holds.

## Item 7. What the lead must now do (8e; items 9, 11-14)

Before anything else
1. MUST 1 (below): an independent PC recomputation of the six deciding numbers. If it agrees, the consequence applies. If
   it disagrees, that is "the run check finds an error": the consequence waits and 8 (g) applies.
2. Tell the user, in plain words, the measured cost (8e), worded as MUST 2.
   - 1975-2010 Sharpe 1.429 -> about 1.385 (point estimate dSR -0.044).
   - By era: 1975-1989 1.219 -> 1.228, 1990-2010 1.578 -> 1.494.
   - One-sided 95% lower bound -0.118 against the allowed -0.10. p 0.81.
   - At twice the costs, dSR -0.038 (printed, not gating).
   - Nothing changes for the headline book.

RESULT paragraphs to append under the entry (item 14). None is written yet; the entry ends with the NOTE 2026-12-27.
- (a) Build:
  - commits a8703bd (build), bb28ee7 (addendum code) and 248a5ab (code-check corrections);
  - new files tools/gm_risk/risk2.py (gm-3.1.0-risk2, code 1.0.0, 3e10c873...), tools/gm_risk/inputs2.py (1.0.1,
    b8da755b...), the jobs gm_risk2_gate_a_v2.py (2f628e64...) and gm_risk2_v2.py (ecabee5e...), tests/gm_risk2_smoke.py;
    the v1 jobs (a9a0d9c9..., f32b4495...) were never queued;
  - risk.py 5b99b67f... and run.py 51ca76ce... unchanged; config hash 3c0890a465;
  - gate (a): cloud form 24/24, PC job 24/24 at difference 0 (fb67749);
  - gate (b): truncation 8/8 cut dates with the cell counts;
  - gate (c) as addendum item 4: only the named tests fail;
  - smoke 139/139 and --full 152/152.
- (b) Code check: CHECK_RISK2_CODE.md 537b1d3, APPROVED WITH CORRECTIONS.
  - M1: gate (a) must demand difference 0. M2: the trial log is checked before any input is built. S1-S9.
  - All applied in 248a5ab. RECHECK c38754b APPROVED, no MUST.
  - Planted defects: 19 code plants, 16 caught by the smoke and 3 by the checker's end-to-end run; P20 and P21 not caught
    (closed by M1 / S8); recheck plants 7 of 7.
- (c) PC run. Print:
  - both job names, gate (a) 384 s, deciding run started 2026-12-27 18:55:55 UTC, 398 s;
  - the platform beside "not recorded" and engine_ref.json's versions;
  - the input check as the addendum reads item 4: (a)-(g) PASS, exact 222, converted by record 17, zip sha256 95a201dd...,
    input record digest 90a5a44f... equal in both reports. This replaces "239 / 239 / 0 / 0", which the addendum
    superseded;
  - gm code vs freeze: IDENTICAL;
  - the reproduction table of item 2 above (22 figures + csv, all PASS);
  - the consequence table at the top of this file, incumbent beside RISK2, with gm-3.0.0-risk as "old";
  - DECISION 8e;
  - the reported lines, old beside new, including RISK2 1975-1989 12.89% / 10.50% / 1.228 / -17.85% / -17.9% and
    1990-2010 16.12% / 10.79% / 1.494 / -6.19% / -12.7%;
  - the 2011-2026 lines (described only), including RISK2 3.51% / 10.38% / 0.338 / -8.21% / -20.4%, against the
    incumbent's 2.70% / 7.22% / 0.373 / -5.96% / -16.1%;
  - GATE R path docs/research/global_macro/review_2026-12-10/risk2_run/risk2_net_2011-01_2026-09.csv, sha256
    40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036;
  - the two trial rows (risk:risk2:design 1.494 / 6.85 / -0.127 / 1.228 / 28.5; risk:risk2:2011-2026 1.495, with SHOULD 1's
    clause);
  - the digest 6c3d104e... (103) before and after;
  - running count 13;
  - a plain summary per MUST 2.
- (d) Run check: this file, its commit, verdict, the recomputation tables of items 2 and 4. When MUST 1 is done: that
  job's name, sha256, report and its comparison table.
- (e) Consequence applied: label B as it appears on the site, word for word. Written when the line is shown.
- (f) Live line: written step by step, as below.

The live line (item 9, only after item 7 is complete, i.e. after MUST 1)
1. Build: a new version of tools/gm_live/record.py.
   - Twelfth line 'risk2' = RISK2 (hash 3c0890a465) at k = 1, seal=None, net.
   - Same inputs and the same live data entries as 'risk': E1, the D2 fallback, D3, D4, D5. If D6 is switched on later,
     it applies to 'risk2' exactly as to 'risk'; keep the two lines in step.
   - D5 item 6's list of engine lines becomes "book, base, trend, carry, econ, value, risk, risk2" (not counted).
   - The gm_risk wrappers are installed only around this run and removed after it.
2. Tests:
   - The eleven existing lines must be bit-identical with 'risk2' added, on real data (allowed only now, after item 7).
   - The full suite must print ALL TESTS PASSED with no exception (addendum item 4). Today gm_sources_smoke T6 fails
     without a cache, and gm_store_smoke T2 and gm_sources_smoke T9 fail with the restored cache. Their cause (D4 / D5
     code) must be found and fixed in a separate piece of work first. This is a blocker for the live line, not for 8e.
3. An independent code check of that build.
4. A dry run: `gh workflow run gm_live_d4_dry.yml --ref main` (it carries --store --d5). Read origin/gm-live-dry:status.md.
5. Switch-on: three identical copies of each changed workflow (.github/workflows/X.yml, tools/gm_live/X.yml.draft,
   tools/gm_live/workflows/X.yml.d4), one commit with "[skip actions]".
6. The first monthly run, by hand or by schedule (cron 17 22 4,10,13).
7. GATE R:
   - Strategy-record item 3, the same thresholds, against the csv above (189 months).
   - Rows stay "held, not verified" until a run passes.
   - After three failing monthly runs, the user is told. A fix is a data entry for that line with a referee. The reference
     is never re-made, and RISK2's rules never change.
   - A pass is not guaranteed: the reference used the PC store with the licensed MSCI file, while the live run uses
     refreshed free data with the country-fund path for the 14 MSCI markets.
8. First live month: 2027-01, decided at the 2026-12 month-end.
   - The entry was on origin/main at fa3f5c1 (2026-12-21 03:36 UTC), before 2026-12-31 21:00 UTC.
   - Code and runs after that do not move it.
   - 2026-10..2026-12 rows are computed only after item 7 and shown as "before the rules were written".
9. Shown:
   - always beside the frozen book and 'risk', never alone;
   - months from 2011-01 under the sentence "Rules written in December 2026 after seeing 1975-2026; these months are not a
     test. Leaving out the rule that cost the most on old data makes this history look better than it would have been.";
   - its worst month and worst fall beside the main book's over the same months;
   - 1975-2010 not shown; no planning Sharpe, no health bands, no weekly estimate;
   - label B word for word.

Deadline
- There is no hard deadline. The first live month (2027-01) is fixed whatever the build date.
- The natural target is the monthly run of 2027-02-04 22:17 UTC, the first run that records earning month 2027-01.
  If the line is switched on later, its first live row is still 2027-01, computed by the first run after switch-on.

Standing rules to carry into CLAUDE.md and every later report
- Item 8 (i): never called tested. The frozen book stays the headline. A switch of the headline needs a registered live
  checkpoint (at least 120 live months, then the user's yes) or a new numbered sub-section of section 7 with a referee
  and the user's yes. At any checkpoint 'risk' and 'risk2' are two tries (Holm over both).
- Item 10: no further risk version on 1975-2026 data. Neither line is dropped, relabelled or hidden because of the other.
- Item 11: if the user allows B3 and it reports either risk line, it reports both plus the incumbent, described only.
  The F1 group and F3 weight of each new market are fixed by class in B3's registration before any B3 number.
- Running count:
  - RESULT paragraphs print 13, this entry's place in the count (item 12). 8e adds nothing.
  - gm_site/web/record.html already says "14 so far" (the repo-wide count since D6). Leave it at 14 for this consequence;
    do not lower it to 13.
  - Item 12's sentence that the page "states 13" was true at registration and is superseded by D6's +1.
  - D6's switch-on would make it 15.

---------------------------------------------------------------------------------------------------------------------

## Corrections

MUST, before the consequence is applied:
1. Close item 7's own-code recomputation of the deciding numbers on the PC.
   - Item 7 asks the run check to recompute "every deciding number with its own code, BEFORE any consequence is
     applied". The first risk run's check did that in the cloud on the then-registered store. Here the RISK2 and
     incumbent design series exist only on the PC, so I could check the decision only from the printed measures (items 3
     and 4).
   - I found no error. The margins are clear, and the measure code is the independently verified run.py.
   - What is missing is an independent computation of RISK2's own 432-month series and of the six numbers read from it.
   - Fix: one small PC job, written by an agent that neither built nor ran gm_risk2_v2 (this checker may write it if the
     lead asks), checked by reading it back and comparing its sha256 before queuing. It:
     - runs the addendum's input check (a)-(g) and prints the same INPUT RECORD DIGEST;
     - builds inputs with run.build_inputs;
     - runs the incumbent and RISK2 at k = 1, costs x1, seal='design' and seal=None, inside risk.installed(), and nothing
       else;
     - computes (i) with its five largest, (ii) both eras, (iii) and the plain Sharpe difference with its OWN code, as
       CHECK_RISK_RUN.md job 2 did: contributions = pos.shift(1) x R_earn; the cut month = final own-weighted gross equal
       to 5.0; cost = gross - net;
     - calls gm.stats.paired_sr_test (n 10000, block 6, TEST_SEED) for n, dSR, lb95 and p;
     - compares RISK2's seal=None net with the committed GATE R csv (1e-10);
     - prints each number beside the report's;
     - appends no trial row and writes no GATE R file.
   - This is a check, not a repeat of the deciding job. If every number agrees to its printed digits, 8e applies. If any
     disagrees, it is "an error found by the run check" under 8 (g).
2. Word the measured cost exactly, in the message to the user and in the RESULT paragraph.
   - Label B ("earned less per unit of risk than the main book, by more than the 0.10 we allow") is registered and is
     shown word for word.
   - But the measured point loss is 0.044 (1.429 -> about 1.385). Only the one-sided 95% lower bound (-0.118) lies beyond
     the -0.10 margin.
   - So the plain text must say: "the Sharpe difference was -0.044; the rule needs its 95% lower bound above -0.10, and
     it was -0.118". It must not say the Sharpe fell by more than 0.10.
   - It must also say that (i) and (ii) are implementation checks, not evidence.
   - It must not claim better risk: on 2011-2026 (described only) RISK2's worst month -8.21% vs -5.96%, worst fall
     -20.4% vs -16.1%, largest single-market loss -2.71% vs -1.99%, cost 1.675% vs 1.244% a year, at 10.38% vs 7.22%
     volatility.
   - The job's own "IN PLAIN WORDS" line already gives the bound and the point estimate correctly. Use it, not a
     paraphrase of the label.

SHOULD:
1. In RESULT (c), say in one clause that the "risk:risk2:2011-2026" trial row holds 1990-2010 / 1975-1989 statistics of
   the seal=None run (1.495 vs 1.494, the 2010-12 seal difference, as F2 alone 1.421 / 1.422 in the first run).
2. Future PC jobs should print their start and end time in UTC in the report. The gate (a) report has neither, so the
   order check rests on a commit time against the PC clock.
3. Fix the D4 / D5 test failures (gm_sources_smoke T6, T9; gm_store_smoke T2) before the live-line build: item 9 needs
   ALL TESTS PASSED with no exception.

Notes (no action):
- The PC's lib\gm\trials.csv is the 2026-11-28 file (sha256 25d57e763296d2ec, = 22c775d). Its book / pod digest equals the
  freeze's, so the temporary-copy procedure is unaffected. A redeploy is not needed for this entry.
- Label B's wording was fixed before the result and may not be edited. Changing it now would be a registered change made
  after a result, counted. MUST 2 handles the risk of misreading it in the text around it.

## In plain words

I checked the one deciding run of the second risk version (the one without the cost limit). The PC used the registered
code and data, and it rebuilt every number of the first risk run to the last digit. The new version passed its three
risk checks. Two of those checks only confirm that the rules work as built.

On return, the new version earned a little less per unit of risk than the main book on 1975-2010. The Sharpe ratio was
about 1.385 against 1.429, a gap of 0.044. The rule asks that even the pessimistic end of the estimate stays within
0.10. Here that end is 0.118, so the rule is not met. That gives consequence 8e: a "shadow line" shown beside the main
book, with the registered label B, never called tested. The main book stays the headline.

Every figure I could recompute from the saved files agrees, and the 2011-2026 monthly file is the one the run printed. I
could not rebuild the 1975-2010 monthly series myself, because they exist only on the PC. So before the line is built,
one short independent job on the PC should recompute the six deciding numbers. When the user is told, she should hear
the real gap (0.044, with the pessimistic bound at 0.118), not "more than 0.10".

---------------------------------------------------------------------------------------------------------------------

## MUST 1 job reviewed (2026-12-27)

Reviewed: tools/bbgq/jobs/gm_risk2_recheck_v1.py, sha256 18bc45211a22d2009dc23a3d9c775e2e3152a805b192e2779083edf8760cf028
(commits 278988d, b9e4a1f). Also its note risk2_run/BUILD_RISK2_RECHECK.md and tests/gm_risk2_recheck_smoke.py. I ran
the smoke: GM RISK2 RECHECK SMOKE OK, 73 passed, 0 failed, invented data. I computed no real-data figure.

**Verdict: MAY BE QUEUED AS IT IS. No MUST.**

1. **Does it meet my MUST 1 text? Yes.**
   - The input check (a)-(g) runs with pinned inputs2.py. The INPUT RECORD DIGEST and the 222 / 17 counts are compared
     with gm_risk2_v2's.
   - Inputs are built with run.build_inputs.
   - Exactly the incumbent and RISK2 are run, at k = 1, costs x1, seal='design' and seal=None, inside risk.installed().
   - The job uses its own code for:
     - (i) with its five largest;
     - (ii) in both eras, with counts;
     - (iii);
     - the plain Sharpe difference.
   - It calls the frozen gm.stats.paired_sr_test (n 10000, block 6, TEST_SEED) for n, dSR, lb95 and p.
   - It compares the GATE R csv: pinned sha256, 189 months, 1e-10 tolerance, a month missing or set on one side counts
     as a difference.
   - Every figure is printed beside the report's.
   - It writes no trial row and no GATE R file.
   - I checked the embedded REPORT values against gm_risk2_v2.txt: all equal. The pinned report sha256 af950167... is
     that file as committed.
   - The 26 "MUST 1" keys are 3 input, 2 (i), 10 five-largest, 4 (ii), 2 (iii), 4 RETURN and 1 plain difference.
   - My rulings on the six departures:
     - (a) Frozen RETURN plus an own re-implementation that takes the draws in the frozen order: accepted. MUST 1 asked
       for the frozen call. The re-implementation is an extra cross-check of the bound and the percentile code, not an
       independent resample. The bootstrap stays the one part that rests on the frozen gm.stats code. That code is
       registered, and CHECK_RISK_RUN reproduced it on 2026-12-10.
     - (b) "Equal to 5.0" within 1e-9: accepted. The engine scales to exactly 5.0, and the METHOD check against the
       after-cap gross (> 5.0, computed in the job) guards the tolerance.
     - (c) 12 "also" figures count towards the last line: accepted. They are stricter, and the COUNTS line separates
       MUST 1's 26.
     - (d) RISK2's 1975-2010 Sharpe shown as INFO only: correct. gm_risk2_v2 never printed it.
     - (e) The incumbent's seal=None run is made but not read: harmless.
     - (f) The temporary folder (job copy of tools/gm_risk, store copy) is removed in `finally`: accepted. gm_risk2_v2
       does the same.
2. **Is the measure code independent? Yes, for the six deciding numbers.**
   - own_contributions, own_largest, weighted_gross, own_limit, own_cost_per_risk, own_sharpe and own_era are written in
     the job with numpy on pos / R_earn / gross / net.
   - grep finds no call to run.py's largest_loss / limit_share / cost_per_risk / era_stats / net2x / decide, to
     risk.limit_cut, or to gm.stats' sharpe / summary / noninferiority. The smoke enforces this statically.
   - What it reuses: run.build_inputs, risk.installed / capture, risk2's definition checks, gm.execution.run_k1 and
     gm.stats.paired_sr_test. These are all allowed by MUST 1.
   - So the books themselves still come from the same engine and wrappers. That is the point of the recomputation: the
     measures are independent, the books are rerun.
3. **Does it write only its report and refuse unless the hashes hold? Yes.**
   - It STOPs before any book unless:
     - the RISK2 hash is 3c0890a465 (checked in print_configs and again in recheck_risk2, which also refuses a
       cost_ceiling key or a config that is not risk2.RISK2);
     - A1_INCUMBENT's hash is 77374d7bef and equals the freeze record's (check_engine).
   - The smoke plants each of these, plus a store difference, another freeze record and a damaged payload. Each one
     refuses with no book run.
   - Its only file activity is the temporary folder. Output is stdout, which the runner saves as the report.
4. **May it be queued as it is? Yes.**
   - Use the procedure of the build note: new unique outputs name, write to local\jobs, read back, compare the sha256
     with 18bc4521...8760cf028.
   - It needs nothing deployed beyond what gm_risk2_v2 used.
5. **How to read the report.**
   - Last line **AGREES**, with every pin, INPUT CHECK and METHOD line PASS: MUST 1 is met. Consequence 8e applies.
     Record this job, its sha256 and the report in RESULT paragraph (d).
   - **DOES NOT AGREE** because a gm_risk2_v2 figure differs (any of the 26 MUST 1 keys, the era lines, the cost lines,
     the 1975-2010 Sharpe, the H2 line) or the csv differs: an error found by the run check, entry item 8 (g). The
     consequence waits, the error is found and fixed without a definition change, and the deciding job is repeated once.
   - **DOES NOT AGREE only because of the "own paired" lines**, while the frozen RETURN lines PASS: a fault of the
     cross-check (its draw order), not of gm_risk2_v2. The same goes for a **METHOD line failing** while all figures
     PASS. In both cases the recomputation is not valid as built: a new job version under a new name, checked again;
     8e still waits.
   - **STOP**: the recomputation was not made, MUST 1 is open, 8e waits.
   - The METHOD lines show that the job read the engine's output the way the definition means:
     - the contributions add up to the engine's gross in every month;
     - the cut months from the final positions equal the cut months from the after-cap gross > 5.0;
     - the config's limit is 5.0.
   - The INFO lines (largest uncut / smallest cut gross, RISK2's 1975-2010 Sharpe, common months) are context only and
     decide nothing.

In plain words: the check job does what I asked. It reruns the two portfolios on the PC, measures them with separately
written code, refuses to run anything but the registered versions, and saves nothing but its report. It can be queued
now. If it says AGREES, the shadow line's label B stands.
