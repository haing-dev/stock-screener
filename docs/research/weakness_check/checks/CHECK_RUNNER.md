# CHECK_RUNNER: independent check of the situations runner (MONITOR_PROTOCOL 2.1 step 2b, 2.22 M1; TRIAL_LOG T01c)

Checker: separate agent (Opus), 2026-12-07. I did not build the runner. No outcome was computed: --run-outcomes was
never passed; no forward return, hit, usual rate, placebo or move test was computed on real data. The only real-data
numbers read are input series (units, splices, first-day values of two worked months) and indicator coverage.

Material: MONITOR_PROTOCOL part 2 (2.5, 2.9, 2.10, 2.13, 2.15, 2.22, 2.23), TRIAL_LOG, CHECK_STEP3_REGISTRATION,
RECHECK_STEP2_BOARD, macro/monitor/situations/{inputs,runner,engine,portfolio,spec}.py, macro/monitor/{board,store,
fetch,registry}.py, tools/wrdsq/lib/mon_s17.py, tools/wrdsq/build_mon_s17_inputs.py, tests/monitor_situations_smoke.py;
runner outputs on branch situations-inputs (85153ad); raw = macro-data 264d0a2 + situations-data 753aaf2, restored as
the workflow does into a private scratch folder (no monitor-data branch exists).

## Verdict: APPROVED WITH CORRECTIONS

The runner code is sound: it reproduces the committed outputs byte for byte, passes the truncation test (also on the
S17 inputs the runner's own test leaves out), and two months worked by hand from the raw files equal run_portfolio
to 1e-8. But the board it reads (board_history.json, sha 249e743f...) was built without the monitor fetch, so three
registered indicators (claims, core_cpi, y10_ngdp) and the infl_priced stand-in are absent over the whole history.
That changes what S03, S05, S06 and S13 test and removes S05's design half. That must be fixed before step 3 (M1).
One splice error in the long-Treasury series must be fixed before step 4 (M2). Step 3 may run once M1 is closed.

## Must-fix

**M1. The board is incomplete: the monitor store was never fetched (blocks step 3).**
- The branch monitor-data does not exist. The board, and board_history.json with it, was built from macro-data alone
  (the runner matched it with 0 mismatches, which only shows they are the same incomplete build). The monitor fetcher
  (macro/monitor/fetch.py:27-50: ICNSA, CPILFENS, RTDSM files, Shiller, EIA cl1/cl2, fresher FRED series) has never
  written <raw>/monitor. RECHECK_STEP2_BOARD (R-S notes, N2) expected this only for gdp and y10_ngdp, "until the first
  weekly fetch". .github/workflows/monitor_week.yml is in place, and its install line already has the library the
  recheck asked for. It runs on Saturdays (13:23 UTC) or by dispatch, and it has not run yet.
- Consequences in the scores the history test would read (scores.csv.gz = board_history.json):
  - claims (ICNSA), core_cpi (CPILFENS) and y10_ngdp (RTDSM) have 0 scored months, 1950-2026.
  - infl_priced starts 2012-12 instead of about 1968. Its stand-in segment (GS10 minus CPILFENS, board.py:937-948)
    needs CPILFENS. Protocol 2.9 already names this case ("unless the stand-in segment is in the store").
  - cape, ey_gap and erp end 2025-02, and oil_curve ends 2024-06 (stale Shiller and EIA files in macro-data).
- What that does to the situations, under the half rule of 2.3 item 2:
  - S03, leg 2 [realyield, y10_ngdp]: realyield alone.
  - S05, leg 1 [core_cpi, cpi_speed, expect]: needs 2 of 3, so the leg is unscored until expect starts (1987-12).
    The deciding "with" version is grey until 2012-12 because infl_priced is. S05 therefore has no design-half
    episodes: "too few cases", caused only by a fetch that never ran.
  - S06, leg 1 [sahm, claims, payrolls]: average of 2 indicators, not 3.
  - S13, leg 2 [sahm, claims]: sahm alone.
  - S07, S08, S11, S12 and S16 (cape or erp legs) go grey from about 2025-03, and S14 (oil_curve alone) from
    2024-07. That shortens the second half.
- Required, before step 3:
  1. Run monitor_week.yml once, so the branch monitor-data exists: wait for the Saturday run, dispatch it, or give it
     a push-path trigger (the sandbox cannot dispatch).
  2. Rebuild the board with the unchanged monitor-1.0.1 code. This is a data refresh, not a code change. Commit the
     new board_history.json and record its sha256.
  3. Re-run the board truncation script on the rebuilt board.
  4. Re-run the situations_inputs workflow. It restores monitor-data when the branch exists. The run needs 0
     mismatches and truncation PASS.
  5. Log all of it in TRIAL_LOG before T01b.
- If one of those sources cannot be fetched, record the gap before step 3 as a known limit in 2.19, with the
  consequences listed above. Do not leave it silent.
- Do not rebuild the board after step 3 has run. Trigger facts and outcomes on two different boards would be a
  forking path.

**M2. Long-Treasury stand-in mixes two yield series inside one monthly return (fix before step 4).**
inputs.py:461-464 (`_par20`) splices the yields (GS20, else GS30) and then prices returns, so the two junction
months price a GS20 bond off a GS30 yield or the reverse:

| month | runner value | same-series value (GS30 both months) | error |
|---|---|---|---|
| 1987-01 | -0.53% | +0.41% | -0.94 pt |
| 1993-10 | -0.30% | +1.20% (GS20 has no 1993-09) | -1.50 pt |

- Which series are affected:
  - tsy_long, the main target of S05 and S13.
  - The other cells of S02, S03, S04, S06 and S16.
  - The behaving-as-expected item of S03, S05 and S13.
  - The menu asset tsy_20 (S03, S05, S13 moves).
- Fix: compute par_monthly on GS20 and on GS30 separately, then take the GS20 return where it exists and the GS30
  return otherwise. Each return then uses one series for both months.
- Line starts are unchanged, because they read only whether a return is present. So step 3 is unaffected. Make the
  fix in the same re-run as M1.

## What was checked and passed

**(a) Truncation: PASS at all 8 registered dates, re-run independently.**
- My scratch rebuild from the restored raw store reproduces every committed output byte for byte (targets, menu,
  menu_first, fund_start, foreign scores and returns, compass_line, s17_monthly, s17_first_day, runner_facts, and
  scores.csv.gz). mon_s17_inputs.py decodes to identical tables; only the build time and gzip headers differ.
- `runner --truncation` gives PASS at 1985-06-30, 1990-12-31, 1995-06-30, 2000-12-31, 2005-06-30, 2008-09-30,
  2010-12-31 and 2018-06-30.
- The runner's test does not compare the S17 inputs (see S1). I compared them with my own script:
  - s17_monthly with credit_leg, using a board.compute(raw, cut) build at each cut;
  - s17_first_day: mkt, rf, us_stocks, tsy_7_10 and the 49 industry first days;
  - rf.
- Result: PASS at all 8 dates, 21,312 to 42,300 non-missing first-day cells compared per cut.
- The cut is effective: the cut store's grid ends at the cut month.
- Limit, not a defect: French and Yahoo files are single snapshots, so revisions inside them cannot be seen by any
  truncation test.

**(b) Splice table and line starts, read against 2.5 and 2.13.**
- Segments, sources and first months agree with the registration. Fund first months follow "the first full month
  after the first trading day" for all 23 funds. I checked each one against its daily file, for example SPY
  1993-01-29 -> 1993-02, IEF 2002-07-30 -> 2002-08, GLD 2004-11-18 -> 2004-12, XLRE 2015-10-08 -> 2015-11.
- Monthly Yahoo returns equal the month-end ratios of the daily adjusted closes for every fund in every month
  (largest difference under 1e-5). That means total return, as 2.5 requires, and the monthly and first-day sources
  agree.
- Units: every target and menu series is a decimal monthly return. The large values are real events, for example
  WTISPLC 1974-01 +135%, UK 1975-01 +55%, gold 1980-01 +48%. T-bills are monthly RF.
- The French 49-industry returns in the board file (FR_IND.json) equal the situations' French file in spot months.
- The international .Dat parser reads the "Value-Weight Dollar Returns" Mkt column, which I checked by eye on the
  Japan file. The equal-weighted stand-in uses the 21 countries in the file.
- Line starts are consistent with the 120-window rule, counted from each series' first level. For example, spx's
  first start is 1950-01, so its 3-month line starts 1960-03; tsy_long's first start is 1953-04, so its 3-month
  line starts 1963-06.
- S11 confirmed with my own parser and FR_FF.json: the weights in row t+1 reproduce the French market return of
  t+1 better than row t (0.00044 vs 0.00071). Row t+1 is better in every decade from the 1930s on. The builder's row
  t+1 choice is right.
- Exceptions: M2 above, and S2-S6 below.

**(c) One month by hand at k = 1: PASS.**
- Case: S10's alone move assumed ON. I recomputed every term from the raw files without the runner's code:
  - drift through month t from the 60/40 baseline;
  - SPY monthly and first-day returns from Y_SPY and D_SPY;
  - before IEF, the 10-year par bond from GS10, and its first day from DGS10 (8/31 -> 9/1/1998, coupon over the
    calendar days);
  - IEF Y and D files in 2020;
  - RF and RF/21;
  - era cost.
- Results:
  - 1998-09: drift 0.559631 / 0.440369; first day SPY +4.2317%, 10-year bond +0.0138%; total 0.05113750.
  - 2020-03: first day 2020-03-02, SPY +4.3306%; total -0.02745889.
- Both equal `--explain-month` and run_portfolio exactly. The first trading days (from the French daily dates, then
  ^GSPC) are right in the months I spot-checked (2001-09-04, 1987-11-02, 2020-03-02, 2026-10-01).

**(d) S17 dry runs: PASS.**
- `python3 tests/monitor_situations_smoke.py` ends "SITUATIONS SMOKE OK":
  - the mon_s17_v1 dry run prints trigger facts first, then the k = 1 decisive test, backfill, the two bridge lines
    and the quarterly version, with no identifiers;
  - the mon_s17_port_v1 dry run prints 12 lines, and "nothing to do" when S17 is not selected;
  - the WRDS combined portfolio equals run_portfolio at k1, k0 and m1.
- I also decoded the real mon_s17_inputs.py with mon_s17.inputs(). IND_RET and IND_W columns equal the Siccodes49
  names, every IND_W row sums to 1 (within 2e-6), FIRST_DAY carries all 49 industries plus mkt, rf, us_stocks and
  tsy_7_10 for 1950-01..2026-10, and META weight_row is t+1. I computed no statistic on these real inputs.

## Should-fix (do not block; best done in the M1 re-run)

- **S1. Truncation scope.** runner.py:153-155 compares targets, menu, first_day and the foreign tables only. 2.22 M1
  (a) also names the S17 inputs. Add s17_monthly (with credit_leg from a cut board build) and s17_first_day. My
  script above shows they pass today.
- **S2. Gold stand-in is a monthly average, not month-end.**
  - The GOLD file is datahub's monthly-average London price (macro/fetch.py:173-176). 2.5 says "month-end gold
    price", and the splice label in inputs.py:433-434 does not say "average".
  - Gold is now only a descriptive other target (S05, S09, S13), because S15 was dropped.
  - Either record a clarification before step 4 ("monthly average before GLD, like WTISPLC for oil") or source a
    month-end series.
- **S3. Australia realyield is empty, and foreign CPI ends early.**
  - FRED returns HTTP 400 for every CPALTT01..M661N/Q661N series. These appear to be discontinued; that is not
    proven, since the 400 only shows the series are not served.
  - The registered fallback M659N exists for GB, DE, JP and CA (research store). Those copies end 2025-03, and JP's
    ends 2021-06. So realyield is missing for GB, DE and CA from 2025-07 and for JP from 2021-10.
  - Australia has no monthly series, so its realyield is empty and its S03 outside check is grey in every month.
    A synthetic run confirms the code returns 0 episodes without crashing. The pooled S03 check then covers 4
    countries. S10 (vol) is unaffected.
  - Fix: fetch CPALTT01AUQ659N (quarterly rule) or another free OECD source. Print per-country coverage of the
    foreign scores in runner_facts (today it prints only "20 columns").
- **S4. non_us first-day holiday mismatch.** first_day_from_returns (inputs.py:358-367) keeps a month only when the
  file's first row is the NYSE first trading day. The French developed file has rows on US holidays (Labor Day,
  1 or 2 January), so 14 months from 1990-09 to 2001-01 are tallied as month-end execution although a value exists.
  Compound the rows from the day after month-end through the NYSE first trading day. Small effect: non_us is only a
  source in S09's move.
- **S5. hy could start in 1980.** D_VWEHX (Yahoo daily adjusted close) runs from 1980-01-02, but the monthly Yahoo
  file starts in 1985-01, and the runner uses only the latter (inputs.py:432). 2.5 says "VWEHX ... where Yahoo has
  it". Month-ends of the daily file would add 1980-1984: the hy 12-month line would start 1990-12 instead of 1995-12,
  and S01's behaving-as-expected item (hy vs 7-10 yr) would gain those years.
- **S6. tsy_1_3 has a one-month gap at 1976-06.**
  - Where: inputs.py:560 keeps the GS1-priced return only before 1976-06, but the first GS2 return needs GS2 for
    1976-05, which does not exist.
  - Fix: use `>= 1976-07`.
  - No effect today: tsy_1_3 is only a source of S12's move and is never held. run_portfolio would set a month to NaN
    if a held leg had no return.

## Notes

- **N1. First-day tally oddity: XLK 186, XLV 234 and XLP 162 months without a first-day return, against 0 for XLF,
  XLE and XLY.**
  - This is a code inconsistency, not a missing data value. The monthly stand-in uses the board proxy, which
    averages whichever industries have data (board.py:168-169, mean with skipna). The first-day stand-in requires
    every industry to be present (inputs.py:597, `mean(axis=1, skipna=False)`).
  - Softw, Hlth and Soda are -99.99 in both French files until 1965-06, 1969-06 and 1963-06 (verified). Those
    months are exactly the tallied ones: 1950-01..1965-06, ..1969-06 and ..1963-06.
  - No registered number is affected, because everything ends before 1975-01. For consistency, drop skipna=False at
    inputs.py:597.
  - XLF, XLE, XLY and the rest have no early -99.99 industry, so they show 0.
- **N2. The remaining first-day gaps inside 1975-2010 are the registered ones:**
  - non_us 1975-01..1990-06 (no daily stand-in before the French developed daily file), plus the 14 months of S4;
  - em 1989-07..2003-04;
  - tsy_20 1975-01..1977-02 (DGS30 starts 1977-02);
  - gold before 2004-12;
  - commod before 2006-03.
  - All are month-end execution and tallied, as 2.13 says.
- **N3. Data end.** The board and the runner end at 2026-10 (macro-data fetched 2026-11-01). The French daily files
  end 2026-09-30, so the S17 first day of 2026-10 is missing (tallied).
- **N4. One-month-delay S17 line (beside only).** move_series(delay=2) weights "US stocks without the ON industries"
  with the row of t1-2 rather than t1-1 (mon_s17.py:415-445). This is an approximation in a reported line only.
- **N5. explain_month re-uses P.target_weights**, so on its own it is not an independent check. The independence
  here comes from the raw-file recomputation in (c).
- **N6. The CPI fallback is the registered one.** M659N (12-month growth of the NSA index) is the same quantity as
  the 12-month change of M661N, so the fallback changes no definition.

## Plain summary

The program that prepares the data for the history test works. Rebuilt independently, it gives the same files.
Cutting the data at eight past dates never changes an earlier month, so it does not look ahead. Two sample months
worked by hand from the raw downloads match it to the last digit.

Two things must be fixed first. The indicator board it reads was built before the monitor's own data download ever
ran, so three of the registered indicators (jobless claims, core inflation, the yield against growth) are missing
for the whole history. The early stand-in of "inflation priced in bonds" is missing too. Because of that, four
situations would be tested on fewer indicators than registered, and the inflation situation would have no
1975-2010 record at all. Run that download once, rebuild the board, then count the episodes.

Separately, the long-Treasury return series has two wrong months (1987 and 1993) where two different yield series
are mixed. That is a simple fix before any results are computed.

The odd count of missing first-day returns for the tech, health and staples funds is a small inconsistency limited
to 1950-1969. It does not touch the 1975-2026 test. Australia's real-yield reading is empty because the free price
data ran out, which only affects a descriptive side check.
