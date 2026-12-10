# Build note: the view system (monitor-2.0.0; MONITOR_PROTOCOL.md part 3, 3.11 steps 2 and 3)

Written 2026-12-10 with the code, BEFORE any outcome. On the real data only readings, dials, sub-rule states, stances,
E1, call counts and the presence of returns were computed (census, truncation test, site JSON). No return after a stance,
hit rate, edge, score, rank correlation, portfolio return, forecast table, B1 / B2 stance or E2 weight was computed on
real data. The scoring code (score.py, paper.py, forecast.py) ran on synthetic data only (tests/views_smoke.py).

## Needs the checker (readings the text supports best; each changes a stance)

1. **Months before 1975-01.** board_history.json starts at 1975-01, but the dials need t - 6 (growth direction), V04 and
   V14 look back 12 months (FF 12 months earlier, tails), V06 looks back 11 months and V14 R2 needs spx(t - 12). Built:
   months before 1975 come from the runner's full grid (macro.monitor.board.compute on the pinned raw store, rounded
   exactly as board_history.json stores it), as 3.12 item 10 says for B2 ("the runner's full grid before 1975") and as the
   check's job 2 assumed ("V01-V03 1975-01 if the runner's grid has the groups at 1974-07"). The full grid equals
   board_history.json in every score, group score, used value and S&P level from 1975-01 (checked at every run; 0
   mismatches). Alternative: no reading before 1975-01. Effect (CENSUS.md section 1, second table): V02, V03 first
   stance 1975-07 instead of 1975-01, V06 1975-12 instead of 1975-01; months of 1975-1976 that differ: V01 6, V02 6,
   V03 6, V04 9, V06 11. Code: `inputs.readings(..., pre1975='none')`.
2. **Tails and look-backs: "read" needs every month looked back.** 3.12 item 4 says a sub-rule with a tail is read when its
   readings are available "at the months looked back". Built: the base condition must be readable at EVERY month t-12..t
   (V04 R1-R3, V14 R2; V06: val(curve) at t-11..t). Alternative: read when readable at t, on if on at any readable month.
   Effect on the pinned board: V04 R1 is unread 1983-12..1984-11 (12 months; dollar_12m is scored from 1983-12); nothing
   else differs (every other tail reading is present from before 1975).
3. **V03 "Late: no level-A tilt".** Built literally from 3.12 items 4 and 8: V03's phase sub-rule has level-A tilts in its
   other branches, so in Late months V03 HAS a level-A stance, 0 on every item, and counts in E1's mean at level A.
   Alternative: no level-A stance in Late months. Effect: 130 Late months; E1 level A differs in 41 item-months (34
   months).
4. **V08a "all 10 needed".** Built: the 10 levels t-9..t need the returns of months t-8..t (the level at t-9 is the base).
   Alternative: also a return in month t-9 (10 returns). Effect: the first V08a stance of DM, EM, HY and GOLD moves one
   month later (DM 1975-09 -> 1975-10, EM 1990-03 -> 1990-04, HY 1985-10 -> 1985-11, GOLD 2005-08 -> 2005-09), and with
   DM's the V08a CASH line and E1 level A in 1975-09; the scored series have no gaps inside. (Wording corrected after
   CHECK_VIEWS_CODE S4, which found the DM month and the CASH / E1 effect missing here.)

## The three source points left to the build's check (NOT resolved here)

1. Moskowitz and Grinblatt (1999): the set-up written into V08b (20 value-weighted industries, ranked on 6-month returns,
   top and bottom three) is the checker's recollection; confirm it against the paper.
2. Marks, "Mastering the Market Cycle": publication month 2018-10 (V05a's date; the checker's knowledge).
3. Fisher and Statman (2000): whether the individual-investor sentiment series is the AAII survey (V12 reads S(aaii)); if
   not, AAII is a stand-in and the note must say so.
4. The Investment Clock's Table 6 numbers (sector minus market by phase) as read by the check from the fetched copy: V02's
   sector cells rest on them (+1 at +2.0 points or more, -1 at -2.0 or less).

## Files

- macro/views/__init__.py: VERSION = "monitor-2.0.0".
- registry.py: the 17 views as data (protocol sentence per sub-rule, exact rule-cell fragment per branch, tilts), menu,
  series map (M4), constants of 3.5-3.7, pins of 3.12 item 12.
- inputs.py: pin check, assembly of the pinned raw store / situations inputs with git, Readings (S, G, val, FF, spx,
  V15 states), the full grid before 1975, cut dates.
- dials.py: growth level, growth direction, inflation direction (3.3, 3.12 item 5).
- stance.py: sub-rule evaluators, tails, V08a / V08b, view stances, E1.
- series.py: the scoring series (M4: T10 / T20 par bonds from month-end DGS10 / DGS20 / DGS30 before IEF / TLT, GOLD from
  2004-12, HY from 1985-02) and the splice table of both versions.
- score.py: windows, medians, U, the edge as count-weighted sums (base rates inside each draw), samples, spells, M6,
  stationary bootstrap (situations engine's index generator), Romano-Wolf, Holm, clean months, placebo, B1, B2, E2
  as-of weights, the replay of one level. Never run on real data here.
- paper.py (3.8 paper portfolio through run_portfolio), forecast.py (3.8 table), ledger.py (3.9 append-only ledger).
- census.py (3.11 step 3), runner.py (`python3 -m macro.views.runner --step census|replay|site|ledger`).
- tests/views_smoke.py (+ entry in tests/run_tests.py).
- docs/research/monitor/views_2026-12/CENSUS.md, census.csv, truncation_real.txt, this note.
- macro/site_data/views/views.json (mode "stances": stances, sub-rule states, dials, E1, census facts; scores null).

Commands used: `python3 -m macro.views.runner --step census --out docs/research/monitor/views_2026-12 --truncation` and
`python3 -m macro.views.runner --step site`.

## Choices the spec left open (none changes a stance on the pinned data)

Stances and readings:
- FF differences (V04: "above", "at least 0.25 above / below") are compared after rounding the difference to 6 decimals
  (FEDFUNDS has 2 decimals; 1.38 - 1.13 = 0.2499999... in floating point). On the pinned data raw and rounded
  comparisons agree in every month.
- FF = Store.monthly("FEDFUNDS") on the pinned raw store, exactly as fed_gate reads it (lag 0, the board's carry of 2).
- Growth direction compares the SUMS of the same members' stored whole-number scores at t and t - 6 (equal sets, so the
  same as the means, without float noise). "Previous month" = the dial's own value at t - 1 (itself possibly carried);
  the chain starts at the first month of the full grid.
- V04 R2 with fewer than two readable warnings is unread (never happens: curve and baa_speed are scored throughout); the
  m2 warning needs val(m2) at t and t - 24 (both scored), so it is readable from 1993-01.
- V08b ties at the bottom cut also go to the earlier menu item (that item gets the -1).
- V15: grey ('') = the situation's sub-rule unread; S04 has no level-A tilt, so it never gives V15 a level-A stance.
- Month-end yield = the last daily observation dated in that month (no carry from an earlier month). DGS10 is read from
  monitor-data d28d93a (monitor/DGS10.csv), DGS20 and DGS30 from macro-data 264d0a2 (research/); branch situations-data
  c264bb9 (not pinned by 3.12) is not read.
- Values read with val(): the full grid's recomputed values equal board_history.json for every reading a view uses; 31
  stored values elsewhere differ at the 4th digit (aaii, skew, vvix, yields_abroad: half-way rounding), none read by val().

Scoring (synthetic only so far):
- Bootstrap axis = start months 1975-01 .. last return month - 6 (2026-05); start months whose 12-month window has not
  ended hold no 12-month call. The same count matrix serves every member at a level and both families.
- Clean months: the same draws, counts restricted to clean start months. 90% intervals: basic (centred percentile)
  intervals from the block-24 draws.
- A draw in which a member has no call gives a NaN score: left out of sd*, and in Romano-Wolf it never reaches the max.
- Spells are counted over calls (non-zero stance, full window, M exists); a change from +1 to +2 starts a new spell; M6 is
  applied at each horizon in each half (calls >= 60 start months AND spells >= 3).
- B2, E1, E2 join the Romano-Wolf families without the M6 gate (3.7 adds them by name); their M6 counts are printed.
  Placebo printed for the views, B1 and B2 (seed 20261101; a permutation may be the identity).
- E2: "fewer than three views have w > 0" counts views with w > 0 whether or not they have a stance; if no view with
  w > 0 has a stance at t, E2 = E1. As-of start months from 1975-01.
- B1 counts windows from each series' first month (before 1975 too); an item with fewer than 60 windows gets 0 while
  another item of the level has 60; no B1 stance while no item has 60.
- B2: standardisation and the target's standard deviation with ddof 0; group scores before 1975 from the full grid.
- Paper portfolio: minus tilts are clipped at the baseline holding first, then plus and minus totals are scaled to the
  smaller; an item without a return in month t + 1 gets no tilt; HY has no first-day return (month-end execution,
  tallied by run_portfolio); run_portfolio is reused by swapping its target-weight function in a context manager.
- Forecast table: start months from 1975-01; "ahead" = strictly above the yardstick's return over the same window.

## Places where two builders could differ

The four items at the top; FF float comparisons; the pre-1975 chain start of "previous month" dials; the month-end yield
definition; spell counting (value vs sign; per horizon); the bootstrap axis end; the clean bootstrap (restricted draws vs
a fresh bootstrap of clean months); NaN draws in Romano-Wolf; ddof in B2.

## Open points for the lead

- macro/CHANGES.md has no monitor-2.0.0 entry (1.6 asks for one); not written here (outside this task's files).
- TRIAL_LOG T08 must be written before `--step replay --i-am-the-logged-run T08`.
- step_ledger writes the views and E1 for the latest month; B1, B2 and E2 rows (3.9 "every view, baseline and
  combination") need their as-of stances, which read outcomes: add them at step 5 with the weekly board, the live V15
  states and the allowed weekly board hashes.
- Dark sources (CENSUS.md section 9): V07 has no stance since 2025-03 (cape); V09's oil sub-rule unread since 2024-07;
  V13's ey_gap since 2025-03; V15's S03, S07, S08, S11, S12 grey since 2025-03 and S14 since 2024-07.
- From the counts alone (no outcome): V15 at level B fails M6 in the second half (41 start months with a 6-month call,
  40 with a 12-month call; 60 needed), so it will read "too few calls" there. Every other view and level meets the M6
  counts in both halves.
- The full test (`python3 tests/views_smoke.py`) builds the board 9 times for the real-data truncation (about 2-3
  minutes); it prints SKIP for that part where the pinned commits are not fetched.

## Test results at the commit

- `python3 tests/views_smoke.py`: 75 PASS, 0 FAIL, "VIEWS SMOKE OK" (synthetic checks (b)-(h), the registry against the
  parsed 3.4 table, the replay driver end to end on synthetic data, and (a) on the real pinned inputs: PASS at all eight
  monitor dates 1979-06-30, 1987-09-30, 1994-12-31, 2000-02-29, 2007-06-30, 2012-08-31, 2019-12-31, 2024-03-31; the cut
  month itself also unchanged). Planted synthetic skill: "ahead of chance (replay)"; planted anti-skill: "behind";
  six no-skill views: "undecided".
- `python3 tests/run_tests.py`: ALL TESTS PASSED (exit 0), including "monitor views smoke".

## Corrections after the code check (CHECK_VIEWS_CODE, APPROVED WITH CORRECTIONS; applied 2026-12-10, no outcome)

- Tests after the corrections: `python3 tests/views_smoke.py` 92 PASS, 0 FAIL, "VIEWS SMOKE OK" (real-data truncation PASS
  at all eight dates with the cut month gated); run_tests' views entry (the same command and token) passes.
- C1: the truncation gate now includes the cut month (`compare(full, b, pd.Period(c, "M") + 1)`, runner.py); the real-data
  re-run passes at all eight dates (truncation_real.txt).
- C2: replay pre-flight (`runner.replay_preflight`): refuses if <out>/replay.json exists; records `git rev-parse HEAD` and
  requires a clean `git status --porcelain -- macro/views tests/views_smoke.py`; assembles the pinned inputs into a new
  `tempfile.mkdtemp()` folder; runs the truncation test first and stops on FAIL with its lines written to replay.json.
  step_replay also refuses an existing replay.json.
- S1: registry test parses each pair fragment's threshold and branch name; hand cases for V06, V09 oil, V11, V14 R2,
  V04 R3 and R4. S2: the replay's default --out is docs/research/monitor/views_2026-12. S3: the replay writes 3.10's
  plain-words flags per level (B2 above every view; B1 above E1 / every view; E2 vs E1) and, per member and horizon,
  the count of non-zero stances on items without a full window. S4: item 4 above. S5: the synthetic truncation check
  uses two cut dates (1987-03, 1999-06), gates the cut month and catches a planted one-month look-ahead in S(baa).
- No stance or scoring rule changed; C3 (protocol 3.13), macro/CHANGES.md and TRIAL_LOG are the coordinator's.
