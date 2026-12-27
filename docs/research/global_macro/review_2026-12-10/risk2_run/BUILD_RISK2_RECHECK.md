# Build note: PC job gm_risk2_recheck_v1 (CHECK_RISK2_RUN.md MUST 1)

Builder: a separate Opus agent, 2026-12-27. I neither proposed, refereed, built, code-checked nor ran gm_risk2_v2.
Own clone, scratch outside the repository. Nothing was queued on the PC, no workflow was started, and no figure of RISK2
or of any book was computed on real data in the cloud. The tests use invented data only.

| file | what |
|---|---|
| tools/bbgq/jobs/gm_risk2_recheck_v1.py | the PC job, sha256 `18bc45211a22d2009dc23a3d9c775e2e3152a805b192e2779083edf8760cf028` (102,945 bytes) |
| tests/gm_risk2_recheck_smoke.py | smoke test, 73 checks on invented data (in tests/run_tests.py); `--write-payload` regenerates the job's PAYLOAD block |

## What the job does

One run on the PC. Its only output is its report (local\results\gm_risk2_recheck_v1.txt). It writes a temporary
folder and removes it at the end: the job's own copy of tools/gm_risk and a byte copy of the store in the first run's
layout, as gm_risk2_v2 does.

1. Pins.
   - The job carries risk.py, run.py, risk2.py, inputs2.py, the input manifest and the committed GATE R csv in its
     PAYLOAD. Each file's sha256 is checked after it is written and again after it is imported.
   - The registered values: risk.py 5b99b67f..., run.py 51ca76ce..., risk2.py 3e10c873..., inputs2.py b8da755b...,
     manifest ce51b176..., csv 40d3bab1...9c0036.
   - gm code against FREEZE_2026-11-28.json and engine_ref.json must be IDENTICAL. The freeze record's sha256 is
     e0a9c597.... lib\gm_engine.py and lib\diag_a2.py are pinned.
   - The trial log preflight is read-only.
   - The job refuses to run (STOP, no book run) unless RISK2's config hash is 3c0890a465 and A1_INCUMBENT's is
     77374d7bef. It checks again right before the runs, and refuses if the config about to run holds a cost_ceiling
     key.
2. The addendum's input check (a)-(g), with the job's pinned inputs2.py. The job prints the INPUT RECORD DIGEST and
   compares it with gm_risk2_v2's (90a5a44f...), and compares the counts with 222 / 17.
3. Inputs with run.build_inputs (unchanged).
4. Four books, and nothing else: the incumbent and RISK2, each at k = 1, costs x1, seal='design' and seal=None, inside
   risk.installed(). The incumbent's seal=None run is made only because MUST 1 lists it. No figure is read from it.
5. Its own measures (below). Each figure is printed beside the figure gm_risk2_v2.txt printed, with PASS / DIFFERS to
   the printed digits. Each line is marked "MUST 1" (26 figures) or "also" (12 figures).
6. GATE R: RISK2's seal=None net 2011-01..2026-09 against the committed csv.
   - The csv travels in the job, sha256 pinned.
   - It holds 189 months. Every month must be within 1e-10, and none may be missing or empty on one side only.
7. Last line: `AGREES`, or `DOES NOT AGREE (...)` naming every figure that differs, the csv, or a failed method check.

The 38 figures compared:
- MUST 1:
  - input record digest, exact 222, converted 17;
  - (i) of both books with their five largest (market, month, value);
  - (ii) both eras for both books (share and "k of n");
  - (iii) for both books;
  - RETURN n / dSR / lb95 / p;
  - the plain Sharpe difference, against the report's dSR.
- Also printed by gm_risk2_v2:
  - the cost in % a year beside (iii);
  - the era lines of both books (months, return, volatility, Sharpe, worst month, worst fall);
  - the incumbent's 1975-2010 Sharpe (1.429);
  - the dSR at twice the costs (-0.0384);
  - the own re-implementation of the paired test (n / dSR / lb95 / p).

The report's figures are embedded in the job (REPORT). The smoke test re-reads them from tools/bbgq/results/gm_risk2_v2.txt
with its own regular expressions, and the job prints that file's sha256 (af950167...).

## How the measure code is independent

Written from the entry's text (item 6 of the first risk entry, read for RISK2) and from MUST 1's three hints. It uses
numpy on the engine's output frames (`pos`, `R_earn`, `gross`, `net`). The job does not call or copy run.py's
`contributions`, `largest_loss`, `limit_share`, `cost_per_risk`, `era_stats`, `net2x` or `decide`, risk.py's
`limit_cut`, or gm.stats' `sharpe`, `summary` or `noninferiority`. A static check in the smoke test enforces this.

- (i): contributions = position held into m (the previous decision row) x R_earn of m, over earning months with net
  present. The five most negative are sorted by value, then market, then month.
- (ii): a decision month counts as cut when its FINAL own-weighted gross (|pos| x weight, weight 1.0 unless the config
  lists one) is within 1e-9 of 5.0. The engine scales any book above the limit down to exactly 5.0. The month counts in
  the earning month after it, over earning months with net present.
- (iii): mean(gross - net) x 12 / (sd(gross, n-1) x sqrt 12), over earning months.
- Sharpe: mean / sd(n-1) x sqrt 12. The plain difference is taken on the common earning months.
- Two METHOD checks of its own reading:
  - the contributions add up to the engine's gross in every earning month (1e-12);
  - the cut months from the final positions equal those from the captured positions after the per-market cap, using
    the definition's own form (own-weighted gross after the cap > 5.0, computed in the job, not by risk.limit_cut).

  The job also prints the largest uncut and the smallest cut final gross, and the config's gross limit (a limit other
  than 5.0 fails a method check).

Reused unchanged, because MUST 1 asks for it or allows it:
- the input check;
- run.build_inputs;
- the book runs (gm_risk2_v2's materialize / check_engine / check_store / print_configs / recheck / build_inputs /
  run_books sections, with only the job name, payload list, two books, no reproduction gate and no writing step
  changed);
- gm.stats.paired_sr_test for RETURN.

On invented data (smoke test part 5):
- the job's measures equal run.py's largest_loss / limit_share / cost_per_risk / era_stats and gm.stats' sharpe /
  paired_sr_test / noninferiority H2, on all 30 figures of a synthetic panel where months are cut in both eras;
- both method checks pass;
- the job ends AGREES when the reference equals its figures;
- a planted difference in each of the 38 figures gives DOES NOT AGREE naming that figure. The whole job is also run
  with a planted market, count, lb95 and digest;
- the csv gives DOES NOT AGREE at 2e-10 off, with a month missing, or when the file is not the pinned one, and passes
  at 5e-11;
- the job refuses (no book run) a planted RISK2 hash, a planted incumbent hash, a cost_ceiling key, a store file that
  differs, another freeze record and a damaged payload;
- its folder is unchanged after a run.

## What of MUST 1 could not be done exactly as written

1. RETURN uses the frozen gm.stats.paired_sr_test, because MUST 1 says to call it. Beside it the job prints its own
   re-implementation (`own_paired_sr`), built from the definition with n 10000, block 6 and TEST_SEED. The bootstrap
   index, the Sharpe rows, p and the bound are independent code. To get the same resamples, though, it must take its
   random draws in the frozen function's order (start points, then jump draws, then fresh points). That order can only
   be read from the frozen function. So the draws themselves are not independently chosen. On invented data the
   re-implementation equals the frozen function exactly: dSR, p and lb95, for 4 pairs and an identical pair.
2. MUST 1 asks for "the cut month = final own-weighted gross equal to 5.0". Exact float equality cannot be relied on,
   so the job uses a tolerance of 1e-9. The method check against the after-cap gross guards this tolerance.
3. The job compares 12 figures beyond MUST 1's list, all printed by gm_risk2_v2, and they also count towards the last
   line. The COUNTS line prints MUST 1's own count separately ("MUST 1's own k of 26"), so the lead can see which kind
   differed.
4. RISK2's 1975-2010 Sharpe is not printed by gm_risk2_v2, so it is shown as INFO only and not compared.
5. "Writes nothing but its report" is read as "nothing that persists". A temporary folder holds the job's own copy of
   tools/gm_risk and the store copy that run.build_inputs needs, and it is removed at the end, as in gm_risk2_v2.
   Nothing goes to local\lib, local\work or local\results except the runner's report.
6. There is no reproduction gate: MUST 1 says "and nothing else". The gm-code / freeze / lib pins, the input check and
   the input record digest tie the run to the same engine and bytes. The incumbent's figures (all printed by
   gm_risk2_v2) are compared too.

## PC steps (nothing queued by the builder)

1. Copy tools/bbgq/jobs/gm_risk2_recheck_v1.py under a NEW unique outputs name.
2. Write it to `Documents\WRDS results\local\jobs\gm_risk2_recheck_v1.py`.
3. Read it back and compare its sha256 with `18bc45211a22d2009dc23a3d9c775e2e3152a805b192e2779083edf8760cf028` (MUST
   1: "checked by reading it back and comparing its sha256 before queuing").
4. Needs on the PC exactly what gm_risk2_v2 used (lib\gm with trials.csv, lib\gm_engine.py, lib\diag_a2.py,
   lib\engine_ref.json, lib\FREEZE_2026-11-28.json, work\free). Nothing needs to be deployed. Run time should be about
   that of gm_risk2_v2: about 6 minutes for the inputs, plus four book runs and two 10,000-draw bootstraps.
5. Wait for the runner's pass (every 10 minutes). Read local\results\gm_risk2_recheck_v1.txt (+ .err.txt). The report
   should show:
   - every JOB FILE / IMPORTED / FREEZE / LIB / GM CODE / INPUT CHECK line PASS or IDENTICAL;
   - RISK2 config hash 3c0890a465 PASS;
   - 38 lines PASS;
   - six METHOD lines PASS;
   - GATE R PASS;
   - "NOTHING WRITTEN";
   - last line AGREES.
6. Commit the report to tools/bbgq/results/gm_risk2_recheck_v1.txt with "[skip actions]". It holds statistics, market
   names and months, and hashes, the same kind of content as gm_risk2_v2.txt.
7. Reading:
   - AGREES: MUST 1 is met, and consequence 8e can be applied (CHECK_RISK2_RUN.md item 7).
   - DOES NOT AGREE because a REPORT figure or the csv differs: "an error found by the run check" (entry item 8 (g)).
   - DOES NOT AGREE because of a METHOD check only: this recomputation is not valid as built. That is not by itself an
     error of gm_risk2_v2. The fix is a new job version under a new name, checked again.
   - A STOP: the recomputation was not made; the lead decides.

## In plain words

The second risk version was run once on the PC, and the run check found nothing wrong. But the six numbers that decided
its label had only been computed by the job's own code. This new job reruns the same two portfolios on the same data
on the PC and computes those numbers with code written separately. It prints each one next to the first run's figure
and ends with AGREES or DOES NOT AGREE. One part is not fully independent: the significance test uses the original
function, as the check asked, and the job's own copy of that test has to use the same random draws to give the same
numbers. The job saves nothing except its report. It has been tested only on made-up data and has not been queued.
