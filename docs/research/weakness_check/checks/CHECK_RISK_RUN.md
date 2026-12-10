APPROVED WITH CORRECTIONS

# Independent run check: risk candidate gm-3.0.0-risk, the deciding run (7e step 6)

Checker: a separate Opus agent, 2026-12-10. I did not build, run or review the code before this check. Own clone at
cb99b14 (= origin/main HEAD), in my scratch folder (risk_runcheck/repo), with `cache/` copied from the shared tree.
Read-only on the repo; this file is the only file written. No commit, no push.

What I checked: the run of commit cb99b14 (RISK_RUN_REPORT.txt, deciding_run_stdout.log,
candidate_net_2011-01_2026-09.csv, 10 new rows of gm/trials.csv), against the entry "risk candidate gm-3.0.0-risk" in
gm/CHANGES.md (items 1-8, consequences 7a-7g), CHECK_RISK_CODE.md (M1, M2) and RISK_BUILD_NOTE.md.

Result in one line: every deciding number is reproduced to the printed digits by my own measure code. The decision is
7b and nothing else. The run is clean under 7f, so no re-run is needed. The corrections below are about wording and
about what must be registered before the 7b live line is built. None of them changes a number or the consequence.

---------------------------------------------------------------------------------------------------------------------

## Job 1. The run used the checked code and the pinned inputs: PASS

- `git diff 74649e6 cb99b14 --stat -- tools/gm_risk gm` shows only `gm/CHANGES.md | 14` and `gm/trials.csv | 64`.
  Nothing under tools/gm_risk/*.py changed. The CHANGES.md change is the D2 fourth-attempt STEP 1 RESULT paragraph
  (lines 32-45), not the risk entry. Between 74649e6 and 4171beb only tests/gm_risk_smoke.py changed (1 line, M1).
  `git log -- tools/gm_risk/risk.py tools/gm_risk/run.py` stops at 74649e6. The manifest was last changed at 0a19ebc,
  before the code.
- In the report: `MANIFEST ... ce51b176...0b76 | registered ce51b176...0b76 | PASS`, `MANIFEST CHECK PASS | 239 files
  in the store, 239 listed, 0 differ or unlisted, 0 missing`, and `GM CODE vs freeze record FREEZE_2026-11-28.json:
  IDENTICAL (21 files) | engine_ref.json IDENTICAL | A1_INCUMBENT hash 77374d7bef (frozen 77374d7bef)`.
- In my clone, `python3 tools/gm_risk/run.py --check-only` printed the same three PASS / IDENTICAL lines, the same
  five config hashes (77374d7bef, ed349d7609, 9ee5692249, 820d8febbc, 496069c9e3), and 239 `INPUT ... ok` lines. These
  are byte-identical to the report's 239 INPUT lines (diff empty apart from the report's own "INPUTS built" line).
  `sha256sum` of the manifest is ce51b1769668a4487562daceb312556ed5fa322970016c32f65318823b7b0f76.
- My own input build reproduces `agree {'R': 0, 'D': 0, 'S.E': 0, 'S.C': 0, 'S.V': 0, 'days': 0}`, as the report
  printed.
- deciding_run_stdout.log equals RISK_RUN_REPORT.txt line for line, except the last stdout line "report written: ...".
- M2 asked for `--check-only` to be run first. That printout is not in the run record. The main run prints the same
  checks and they passed, and my `--check-only` on the same store passes, so nothing depends on it (note only).

## Job 2. Independent recomputation of the deciding numbers: AGREE to every printed digit

Method (scratch script risk_runcheck/recompute.py). What I reused from the builder: `run.build_inputs` (input
construction only, as live.py builds them) and `risk.installed()` (the wrappers checked cell by cell in
CHECK_RISK_CODE), to produce the books with `gm.execution.run_k1(..., seal='design')` and `seal=None`. I ran only the
incumbent (gm.config.A1_INCUMBENT), the candidate (RISK_CANDIDATE) and F3 alone. No F1 or F2 run came between them, so
order effects between runs are excluded too. Every measure was computed by my own code from the returned
`pos`, `R_earn`, `gross`, `net` and `vol`. run.py's measure functions were not called.

| measure (design months 1975-01..2010-12, sealed run, k = 1) | report | mine |
|---|---|---|
| (i) largest single-market loss, incumbent | -0.09893 (fx_brl 1999-01) | -0.09893 (fx_brl 1999-01) |
| (i) largest single-market loss, candidate | -0.04490 (eq_au_asx 1987-10) | -0.04490 (eq_au_asx 1987-10) |
| (i) five largest, both books | as printed | identical markets, months and values |
| (ii) 1975-1989 limit share, incumbent / candidate | 0.2000 (36/180) / 0.0778 (14/180) | 0.2000 (36/180) / 0.0778 (14/180) |
| (ii) 1990-2010 limit share, incumbent / candidate | 0.2619 (66/252) / 0.0079 (2/252) | 0.2619 (66/252) / 0.0079 (2/252) |
| (iii) cost per unit of risk, incumbent | 0.10946 (1.130%/yr) | 0.10946 (1.130%/yr) |
| (iii) cost per unit of risk, candidate | 0.09541 (1.011%/yr) | 0.09541 (1.011%/yr) |
| RETURN paired_sr_test n / dSR / lb95 / p | 432 / -0.1457 / -0.2634 / 0.9574 | 432 / -0.1457 / -0.2634 / 0.9574 |
| my own Sharpe difference (no bootstrap) | - | -0.1457 (1.4292 -> 1.2835) |
| H2 dSR at twice the costs (printed, not gating) | -0.1328 | -0.1328 |

How each was built, and the internal checks:
- (i): contributions = pos.shift(1) x R_earn, over earning months (net present). The sum of contributions equals the
  engine's gross in every month (largest difference 0.0). Taking the minimum over all months 1975-2010, not only
  earning months, gives the same values.
- (ii): built from the definition without the capture wrapper. The final engine positions satisfy final = after-cap
  x min(1, 5 / weighted gross), so a decision month was cut exactly when its final own-weighted gross equals 5.0.
  Weights: 1.0 for the incumbent, the F3 weights for the candidate and F3 alone. The months left uncut stay clearly
  below 5: their largest final gross is 4.9362 / 4.9673 (incumbent) and 4.9395 / 4.7711 (candidate). As a
  cross-check, the builder's captured pos_after_cap gives the same cut months (0 decision months disagree), and no cell
  of it exceeds the per-market cap I rebuilt from the returned vol (0.1 x 0.1 x 3 / vol).
- (iii): the cost charged is gross minus net. I also rebuilt it from the positions with gm.book.cost_bp: trade cost,
  roll cost and EM borrow, lagged one month. It matches gross minus net to 1.3e-17.
- F2 spot check: I recomputed h from the candidate's returned v* (2c(n+1) / 12-month mean, at least 6 months present).
  The exclusions per era (163 / 421) and per market match the report exactly, and no excluded cell holds a position.

## Job 3. Decision mapping: 7b, and only 7b

- (i) -0.04490 > -0.09893 holds strictly. (ii) 0.0778 < 0.2000 and 0.0079 < 0.2619 hold strictly. The incumbent's
  share is not 0 in either era, so the "not applicable" clause is not used. (iii) 0.09541 <= 0.10946 holds. So RISK
  holds. No comparison is near a tie: the smallest margin is (iii)'s 0.014.
- RETURN: not 'identical' (the series differ), and lb95 -0.2634 is not > -0.10 (NI_MARGIN). So RETURN does not hold.
- 7a needs RETURN, and 7c needs a RISK failure, so neither applies. The entry's text gives 7b only.
- Could the 2011-2026 block or the F1 / F2 / F3-alone lines enter the decision? No. In run.py, `report()` builds `m`
  only from `runs_d["incumbent"]` and `runs_d["candidate"]` (lines 388-416). `decide(m)` (lines 347-369) reads
  m["i"], m["ii"] (two ERAS keys), m["iii"] and m["ret"] only. The F lines are printed after `decide` (lines 450-469),
  and the late block after that (471-486). The seal=None runs are separate objects built from separate inputs.
  The sealed and uncut nets agree on every design month except 2010-12, where the sealed run ends its holding at the
  2010-12-31 close (incumbent 0.00051, candidate 0.00077); positions through 2010-11 are identical. My reproduction
  without any F run gives the same numbers, which rules out cross-run state.

## Job 4. Reported lines: AGREE

| line | report | mine |
|---|---|---|
| incumbent 1975-1989 | 180, 12.48%, 10.24%, SR 1.219, wm -17.90%, fall -17.9% | identical |
| incumbent 1990-2010 | 252, 16.34%, 10.35%, SR 1.578, wm -9.56%, fall -16.9% | identical |
| candidate 1975-1989 | 180, 11.51%, 10.34%, SR 1.113, wm -17.53%, fall -17.5% | identical |
| candidate 1990-2010 | 252, 15.07%, 10.75%, SR 1.401, wm -6.76%, fall -10.6% | identical |
| incumbent 2011-2026 (seal=None) | 189, 2.70%, 7.22%, SR 0.373, wm -5.96%, fall -16.1% | identical |
| candidate 2011-2026 (seal=None) | 189, 3.30%, 10.49%, SR 0.315, wm -9.20%, fall -20.4% | identical |
| F3 alone 1990-2010 (spot check) | 17.11%, 10.92%, SR 1.567, wm -9.56%, fall -16.9% | identical |
| F3 alone 2011-2026 (spot check) | 3.50%, 10.10%, SR 0.346, wm -7.50%, fall -20.8% | identical |
| F3 alone (i) / (ii) / (iii) | -0.09893 / 0.0222, 0.0238 / 0.11142 | identical |

GATE R csv: 189 rows with the same months as my seal=None candidate net. The largest absolute difference is 4.97e-11,
which is the 10-decimal rounding of the file. Its sha256 is
7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4, the one printed in the report.

## Job 5. Trial log: PASS

- The 10 new rows (lines 147-156) all have family 'risk'. Trial names are risk:<book>:design and
  risk:<book>:2011-2026; the hashes are the five config hashes.
- tests/holdout_smoke.py on the committed file prints `HOLDOUT SMOKE OK`. diag_a2.trial_rows_digest gives
  6c3d104ee2c7e3a29fb664ba6e775dfded0f8ff3a5456b0993cb7c134a341f48 (103 rows) both before (cb99b14^) and after.
- Before vs after, parsed with the csv module, all 145 old data rows (not only the 103 book / pod rows) and the header
  are identical field by field (0 differences). The only other change is bytes: 27 rows (file lines 51-77) ended in
  CRLF before and now end in LF (87,017 -> 104,197 bytes, the rest being the new rows). No field holds an embedded
  newline. The commit message says so (CHECK_RISK_CODE S2 met).
- Note: the five "2011-2026" rows hold the statistics gm.stats.summary computes from the seal=None run, which are
  sr_9010, t_9010, maxdd_9010 (1990-2010) and sr_7589 (1975-1989). They match the design rows except F2 alone
  (sr_9010 1.422 vs 1.421: the 2010-12 month differs, see job 3). No 2011+ statistic is in the trial log. The row label
  could be read as a 2011-2026 statistic, but the note field says "seal=None run (2011-2026 lines)".

## Job 6. Wording

- "IN PLAIN WORDS: the three rules did what they are for on risk, ..." is stronger than the record allows.
  - The entry says (i) and (ii) "are implementation checks: they were expected to hold before the run ... and they are
    not evidence".
  - Only (iii) was an open question.
  - The described 2011-2026 lines go the other way on the same kind of measure. Largest single-market loss is -2.75%
    vs -1.99%, worst month -9.20% vs -5.96%, worst fall -20.4% vs -16.1%, cost 1.441% vs 1.244% a year. This is partly
    because the candidate runs at higher volatility (10.49% vs 7.22%) now that the 5x limit binds less (9.5% vs 65% of
    months).
  - Under 7g these lines change nothing, but they rule out a plain claim of better risk.
  - A fair wording: "the three registered risk checks held (two of them only confirm that the rules work as written)".
  - The report is a run record and is not edited. The text given to the user and shown on the site must not repeat the
    stronger phrase (MUST 1).
- "they lowered the 1975-2010 Sharpe by more than the allowed 0.10": true of the point estimate (-0.146, 1.429 ->
  1.284). The registered test is the one-sided lower bound: -0.263 < -0.10, p 0.957. The 7b label is fixed by the entry
  and should be used word for word.
- Nothing in the report, the commit message or the CHANGES.md diff calls the candidate tested on history (7d). The 7a
  text in run.py says "untested live line". This holds.
- F1 / F2 counts include the three sp_ columns, which never hold a position (max |position| 0.0 in both runs). Of the
  candidate's 584 design-era F2 exclusions, 123 are sp_ cells (sp_de_2s10s 66, sp_us_2s10s 45, sp_us_breakeven10 12).
  CHECK_RISK_CODE S1 was not made. The counts are described only, but any text quoting them should say "incl. the three
  spread columns, which hold no position" (SHOULD 2).
- For the write-up, described only, with no choice implied: the described single-rule lines put the fall in the
  1975-2010 Sharpe mainly on F2, the cost ceiling.

  | book | 1975-1989 Sharpe | 1990-2010 Sharpe |
  |---|---|---|
  | incumbent | 1.219 | 1.578 |
  | F2 alone | 1.113 (-0.106) | 1.421 (-0.157) |
  | candidate | 1.113 (-0.106) | 1.401 (-0.177) |
  | F1 alone | 1.211 (-0.008) | 1.510 (-0.068) |
  | F3 alone | 1.256 (+0.037) | 1.567 (-0.011) |

  This is consistent with Q15: the markets above 0.10 had netted +2.29% a year in 1990-2010. The entry forbids choosing
  between the rules: item 5 says "never chosen between", and 7g says these lines "change no consequence". So no
  "drop F2" or "keep F1 and F3" version may be proposed from these lines without a new entry under 7.14 item 6, counted
  as a rule change made after a result.

## Job 7. What 7b requires, and in which order

From the entry (7a, 7b, 7d, 7e step 6, the item 'Running count') and the strategy-record entry (items 1-4, 8-10,
amendments A1-A8) with tools/gm_live/record.py:

1. This check is approved. 7b then applies (7e step 6): RISK holds and RETURN does not.
2. Record the result under the risk entry in gm/CHANGES.md. It names the run (commit cb99b14, code 4171beb / 74649e6,
   report path), this check, consequence 7b, the GATE R reference (path and sha256 7582128610d1...0bf4), and the running
   count of rule changes made after a result, now 9 (the 7b live line is "a change made in sight of results (as D3)").
   Amendment A8 says the strategy-record entry is "where the count is kept", so the count goes there as well.
3. Tell the user the measured cost (7b): 1975-2010 Sharpe 1.429 -> 1.284 (dSR -0.146, one-sided 95% bound -0.263,
   margin -0.10), by era 1.219 -> 1.113 and 1.578 -> 1.401, and at twice the costs -0.133. Use the wording of MUST 1,
   and say that nothing changes for the headline book.
4. Before any code, register an addendum to the strategy-record entry. That entry defines "the ten lines"
   (record.py `LINES` is a fixed 10-tuple; GATE R reads `series.csv`, which has no 'risk' column; the bands of item 9(b)
   read a design-era column of series.csv). A line "risk" outside it is not defined, so the addendum fixes the details
   7a / 7b leave open:
   a. Definition: RISK_CANDIDATE (hash ed349d7609) at k = 1, seal=None, net, run inside `tools.gm_risk.risk.installed()`
      around the risk run only. The other ten lines must stay bit-identical. The same live data entries apply as for
      the book: E1 euro splice, the D2 fallback (fx_gbp, bd_gb_10y, st_gb_5y hold nothing from the 2027-02 decision,
      which also changes F1's group medians) and the D3 fill.
   b. GATE R for 'risk': against candidate_net_2011-01_2026-09.csv (sha256 pinned), the same thresholds as item 3
      (corr >= 0.99 with >= 24 non-zero months, else within 0.0005). Status "held, not verified" until a live run passes.
      The reference was made on the 2026-11-22 cached store, and the live record refetches free data, so passing is not
      guaranteed. Say what happens if it never passes (the rows stay "held, not verified").
   c. The first live month: strategy-record item 2 records live months from 2026-10, while 7a says "from the next run".
      The rules were written on 2026-12-10, after the 2026-10 and 2026-11 results were known and during the 2026-12
      earning month. The addendum must state which earning month is the first live month of 'risk' and how earlier
      months are shown.
   d. Label "shadow: lowered the 1975-2010 Sharpe by more than the 0.10 margin". No planning Sharpe. The headline and
      book of record are unchanged. The site sentence under the line, word for word: "Rules written in December 2026
      after seeing 1975-2026; these months are not a test." Say which earlier months are shown under it. Only
      2011-2026 is saved; the sealed 1975-2010 candidate series is not in the run record, so it would have to be saved
      by a logged re-run of the same code and inputs, or not shown.
   e. Health bands (item 9(b) band A needs a design-era series), weekly estimate (item 8), lines.json and the pages:
      include 'risk' or not, said explicitly.
   f. Whether this addendum is itself a further rule change. In my reading it is not, because it only carries out a
      consequence written before the result. The addendum must say so, under 7.14 item 6 (c): the lead proposes, a
      referee approves.
5. Build: tools/gm_live/record.py (version bump, 'risk' line, GATE R reference), week.py if included, and the site
   (gm_site) label and sentence. Add tests showing the ten existing lines are unchanged with the wrappers installed
   around the risk run only.
6. Get an independent check of that code before it runs in a workflow (the strategy-record convention: "the new code
   runs only after an independent check").
7. Then the next monthly live run: the 'risk' rows are "held, not verified" until GATE R passes against the reference.
   The frozen book stays the headline. Any later switch needs 7a's route: 120 live months plus the user's yes, or a
   new numbered sub-section of section 7 with a referee and the user's yes.

## Job 8. Is the run clean under 7f? Yes

- No gate of steps 2-4 failed and no SealBreach was raised.
- The design inputs cut at the seal agree with the uncut inputs on every design month.
- The F1, F2 and F3-alone lines exist (7f's condition for publishing).
- Every deciding number reproduces exactly.
- I found no error that requires a fix and a re-run.

The items below do not make the run unclean:
- The `--check-only` printout of M2 is not in the record (job 1).
- The sp_ columns are counted in the described F2 totals (S1, job 6).
- The trial-row labels (job 5).

---------------------------------------------------------------------------------------------------------------------

## Corrections

MUST, before the consequence is applied:
1. The text given to the user and any site or CLAUDE.md text must not say the rules "did what they are for on risk".
   Say instead: "the three registered risk checks held; two of them, (i) and (ii), were implementation checks expected
   to hold and are not evidence; on the 2011-2026 months (described only) the candidate's largest single-market loss,
   worst month and worst fall were larger". Use the 7b label word for word. Never call the candidate tested on history
   (7d). The run report itself stays as it is (run record).
2. Before any code of the live line, register an addendum to the strategy-record entry that defines the eleventh line
   'risk'. It must cover job 7 item 4 a-f: definition and wrapper scope, GATE R reference and sha256, first live month,
   label and site sentence and which earlier months are shown, bands / weekly / pages, and whether it counts as a rule
   change. Then get an independent check of the code before it runs. Without the addendum, record.py's ten-line
   definitions and series.csv-based GATE R and bands do not cover the line.
3. Record the result (consequence 7b, this check, GATE R sha256) under the risk entry in gm/CHANGES.md and raise the
   running count to 9 where it is kept (strategy-record entry, A8), before the live line is built.

SHOULD:
1. When telling the user the cost, add that the described single-rule lines put the fall mainly on F2 (1975-1989
   -0.106, 1990-2010 -0.157 alone), and that the entry forbids choosing between the rules.
2. Any quoted F2 or F1 count should say it includes the three sp_ columns, which hold no position (123 of 584 design-era
   F2 exclusions).
3. If the site is to show 1975-2010 under the line, save the sealed candidate series by a logged re-run of the same code
   and inputs (my reproduction shows it is exactly reproducible). It is not in the run record now.
4. Next time, keep the `--check-only` printout in the run record (M2's evidence).

## In plain words

I rebuilt the deciding run myself and got the same numbers to the last printed digit. The run used the checked code
and the pinned data. The three risk checks passed, but two of them only confirm that the rules work as written. The
new version lowered the 1975-2010 Sharpe by about 0.15, well past the allowed 0.10, so it can only be a "shadow" line
next to the frozen book. That is consequence 7b, and the rules allow nothing else. Most of the loss comes from the
cost ceiling, but the rules forbid picking rules by that. The summary line in the report sounds better than the
evidence: in 2011-2026 the new version's worst losses were bigger, not smaller. Before the shadow line is built,
three things are needed: say how it is defined in the live record, record the result, and raise the count of after-
the-fact changes to 9.
