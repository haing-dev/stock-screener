# CHECK_REPAIRS_V2: independent check of PC job gm_repairs_v2 (before it runs)

Checked: gm/CHANGES.md "Weakness-check repairs, part 2" (registration items 1-5, addendum 2026-12-03, "Code and cloud
gates"), the v1 entry and CHECK_REPAIRS_V1.md; code at main f094378: tools/bbgq/lib/repairs2.py (sha256 2b802fe7...,
= the note), tools/bbgq/jobs/gm_repairs_v2.py (ea7bc605..., = the note), tests/gm_repairs2_smoke.py, the build_engine
change; reused: repairs.py (d7a675ca..., = pin), holdout.py (build, run, same, criteria), diag_a2 (as_run, book_k1,
pod_book), gm/book.py cost_bp + _finish, gm/execution.run_k1, gm/seal.cut_inputs, gm/signals.py (cpi_yoy and its five
uses), gm/panel.py (Y, _csv, COMMOD splice), gm/daily.py (yahoo_daily, CM_DAILY), tools/lseg/lsegdata.py (Panel,
monthly, duplicate ids), b1_curve.ymd / lseg_lock_of, card_inputs.fr_change, LOCK_LSEG_v5.json (TR.ExpiryDate ids).
Runs: `python3 tests/gm_repairs2_smoke.py` -> GM REPAIRS2 SMOKE OK (19 s, all PASS); `tests/bbgq_engine_smoke.py`
-> BBGQ ENGINE SMOKE OK (package builds with the CPI step; repro 24/24). Own probe on the real CPI files, design
months only: card-rule US yoy vs the engine's OECD yoy corr 0.9994, mean abs diff 0.075 pt (units right: percent);
registered form corr 0.26 over 1975-2010 (the 1988 break), 0.998 over 1989-2010; only break 1988-01; FR starts 1972-07.

## Verdict: APPROVED (no must-fix; 6 can-wait items, mostly wording for the write-up)

## What holds

Safety
- No marker write: unlock = repairs.RepairsUnlock (mark() raises); no call to holdout.Unlock or mark; lsegdata.Panel
  in default mode writes nothing (its _log fires only on holdout-key / live attempts); find_cpi reads only.
- STOP order: v1's gates unchanged, then the new cost gate (sealed, end of section 3), cost gate (unsealed), variant
  path gate (h cut at 2010-12-31 = sealed book, <= 2010-12), 1.439 / 0.3734 print gate, all before the item header;
  every failure calls stop(). Item-level checks (R13 CHECK, R18 CHECK, R09 CHECK, R10 GATE) end only their item
  ("NOT COMPLETED"), and print nothing but metadata before them.
- No new verdict words: book lines end "bars met n of 6 (descriptive, no verdict)"; FILL / UNFILLED and "free data
  doubtful: yes/no" are the registered readings; PASS / FAIL only on gates.
- Print rules: book / pod aggregates over >= 60 months (RP.cell guards); R18 prints counts, dates and match rates;
  R10 prints per market only n, correlation (3 dp), mean abs difference (2 dp) and identity counts; no LSEG or
  Bloomberg value, no per-market return; smoke confirms no number > 4 dp.

Correctness vs the registration
- R13: ERA_MULT x 6 <= 1992-12, x 2 1993-01..2002-12, x 1 after, applied to tc(t-1) by the charge month t (closure
  as stated); form c x 1. HOP table EQ 6 / FI 1 (bd_ and st_) / CM 10 / FX 3 bp; EM ratios 5/2 (EQ) and 8/2 (FX) ->
  15 and 12 bp. Roll counts kept (roll term uses the replaced one-way, as the engine's formula does); EM borrow x 1,
  lag 1. engine_costs repeats _finish line for line; positions do not depend on costs (the scaler reads gross), so
  re-forming net from pos is exact; at x 1 the path equals the engine bit for bit (1.0 x tc is exact). %/yr = mean
  x 1200. Correct.
- R18: missing bar = strictly between the Y file's first and last bar; fill value = last daily close of that
  calendar month (gm.daily.yahoo_daily), so no fill uses data after the month it fills; match |d - m| <= 0.5% x |m|,
  fill only at rate >= 0.95; y_filled writes only where the Y bar is NaN; CHECK refuses any change outside cm_*.
  Only the 12 CM_DAILY futures have D_ files (energy via EIA, ETFs unfilled), as noted. A1 extension cells (corn,
  gold to the month before the free start; WTI carry 1984) cannot collide with fills (fills sit after each Y file's
  first bar). Fill effects flow through gm.panel's splice as coded (ETF > future > stooq), so "cells changed" may
  exceed "months gained"; both are printed.
- R09: yoy = 100 x (FR(t) / FR(t-12) - 1) on a full monthly range (gaps safe); card rule = card_inputs.fr_change at
  k = 12 (break if |FR monthly change - latest monthly change| > 0.02; window t-11..t; latest-vintage yoy there or
  where no FR yoy); no lag added here because the engine lags downstream (lag(..., 1) / shift(1) in all five uses,
  US CPI of month t used at t+1, after its first release); swap via module attribute catches every call (themes,
  value v1 / v2, FX_MACRO keeps EZ -> DE); index = GRID (reindex works); panel returns gated unchanged.
- R10: lsegdata.Panel(work).asof(2010-12-31) (design part only); expiry rows filtered to status ok and primary ids,
  so 'CLc1|TR.EXPIRYDATE#L11...' duplicates are skipped and the full L12 series (1975/80/83/88/90 to 2010) is used;
  PL / FEI expiry rows are empty -> rule identity (as noted). Roll logic: contract c1 holds at t, base = c1(t-1) if
  the same expiry, else c2(t-1); months without identity / match / price counted, not guessed. Statistics on
  overlapping months 1975-01..2010-12; doubtful only with n >= 60.
- ALL: R13 form (a) on the run with fills + card-rule CPI; the engine's cost gate re-checked on both combined runs.
- Windows: design 1975-01..2010-12 from sealed runs; holdout 2011-01..E (E = 2026-09 gate) from unsealed runs;
  variant design runs use the same sealed `days`; no off-by-one found.

## Corrections (all can wait; none changes a number the job prints)

1. Can wait (write-up). repairs2.py 289 (fill_plan): the FILL decision pools the match rate over ALL months with both
   bars, holdout and post-2026-09 months included, so a design-period repair is admitted partly on later agreement.
   The fill VALUES are same-month only, and the registration does not restrict the window, so this is as registered.
   Cheap add if the job is touched again: print the design-only and 2011+ match rates beside the pooled one.

2. Can wait (write-up). R09 "what was known at the time": the registered form uses FR(t-12), the first print of a
   year ago, not the vintage of t-12 current at t+1 (CPIAUCSL is seasonally adjusted; seasonal factors are revised).
   No later information enters, but it is "first-release levels", not a full real-time vintage yoy. The card-rule
   form uses the 2026 latest vintage in 1988 and before 1973-07; through zchg's 120-month window that pre-1973
   history still shapes the US inflation theme to about 1983. State both in the write-up.

3. Can wait (wording). R10 registration says "rolled as lsegdata does"; lsegdata's Calendar is empty for these roots
   (LSEG gives no contract dates, lock v5 calendar_listed 0), so the code rolls on TR.ExpiryDate with lseg_rules as
   fallback (closed in the code paragraph). Platinum is rule-only (~92% agreement in IDENTITY_STATUS) and gasoline
   before 2005-10 is rule-only on an HU/RB splice: if either is flagged "doubtful", the write-up must say the LSEG
   side may be the cause.

4. Can wait (cosmetic). gm_repairs_v2.py 514-519 (R09 INPUT): n_break_window is printed twice (once as "windows that
   hold a break", once as "break-window months"); both are 12. Fine as is.

5. Can wait. The registered R09 form's 1988 break also enters the value signals' 60-month inflation-gap sums and, in
   value v2, a cumulative sum that never forgets; the registered line is therefore broken well beyond 1988 (not only
   "about -65% for 1988"). The addendum already makes the break-rule form the one read; say so in the write-up.

6. Note. The new 0.3734 print gate is redundant with the CRITERION gate (C1) and, on failure, would print a recomputed
   holdout Sharpe before STOP (an aggregate, allowed; v1's gate printed only line indexes). Unreachable once the
   CRITERION gate has passed.

## Plain summary
The job is safe: it cannot touch the holdout marker, gives no new pass/fail verdicts, and stops before any result if
the engine's costs, the variant path or the registered figures are not reproduced exactly. The cost re-run, the
commodity gap fill, the first-release inflation swap and the LSEG comparison all match what was registered, use only
information available in the month concerned (apart from the stated fallbacks), and the tests pass. A few points
should be stated when the results are written up (how the fill decision and the inflation fallback work, and that
platinum's LSEG side is less certain), but nothing needs changing before the run.
