# Macro Compass changes

## monitor-3.0.0 (2026-12-21) - scored forecasts, scenario box, situation ledger, monthly read (monitor protocol part 4), registered before code and before any forecast
Source: plan v1.1 step 5 (adopted by the user 2026-12-06) and the user's go of 2026-12-20. Protocol:
docs/research/monitor/MONITOR_PROTOCOL.md part 4 (4.0-4.19). Parts 1-3 are unchanged: the board, the situations, the
views, their labels, the live views ledger and the 60/40 monitor portfolio stand; rule changes after a result
(monitor): 0.
- Every 28 days, on the Saturday run: six AI analysts (one per playbook card + one control with no playbook; Opus,
  no tools, three runs averaged) give the chance of 42 frozen yes/no events (macro/forecasts/events_v1.json, sha256
  44348ca3...816c; 27 more logged only) at 4, 13 and 52 weeks from one dated data sheet; a script resolves and scores
  them (Brier) against the usual rate and a trend-conditional rate.
- Deciding: 4-week answers only, a t-test on cycle means with Newey-West lag 1, looks after 26 / 39 / 52 cycles (about
  2028-12, 2029-12, 2030-12), Holm for "shown" over comparison 1 (control vs base rates) and comparison 3 (five
  playbooks pooled vs control); single playbooks carry no label before 52 cycles and then only "shown not to work".
  Three level-readable events do not count in comparison 1. Cycles are pooled across model ids; a model change is logged.
- Also: scenario box (sets of scored 52-week events), the weekly situation ledger of 2.16 (record only), a monthly
  read in plan 3.6's order whose every number is a token from data (script check + AI check, script fallback).
- Declared departures from plan 3.6 (4.19 W21): review dates by cycles replace "every 200 answers"; scenarios cover
  one year, not 12-18 months.
- Order: proposal -> writer draft 8de64b9 -> independent check CHECK_PART4_REGISTRATION (95af266; 10 MUST, 16 SHOULD
  applied in 5ae04bb) -> recheck 0cf5527 (R1-R4 pasted in) -> THIS registration -> build -> independent code check ->
  dry cycle -> switch-on. Nothing is built at this entry.
- 2026-12-22, section 4.20 (clarifications with the code check 3ef9b80 and the dry cycle 51161347372, before any logged
  forecast; count 0): trend reading missing at the origin = "no reading" and the usual rate; history uses the fixed
  release lag alone; m_h frozen by the lag rule; the manifest file; the two cocoa events VOID from the start (cocoa is
  one of the 45 set-aside markets: no rate of it may be computed); first dates by month. 40 scored events.
- 2026-12-23, section 4.20 item 9 and item 5's last sentences (recheck 08c0347 of forecasts-1.1.0 and 4.20, APPROVED FOR
  THE SECOND DRY CYCLE AND SWITCH-ON, WITH CORRECTIONS; before any logged forecast; count 0): limit line names copper
  only; the monitor job's 'Run start' step; ledger column trend_note; the read pack carries the board as the sheet shows
  it (code R5, before 2027-01-09); the board tile em_fx holds the rupee (set-aside list): a note for part 1 / the B3
  registration, nothing computed by part 4. Second dry cycle required before switch-on.
- 2026-12-27, PART 4 SWITCHED ON (commit 1d546fb, "[skip actions]"): forecasts-1.1.1 (930fee8: board in the read pack,
  banned forms in the writer prompt, limit line, workflow header); second recheck 8bc9d1c (approved for switch-on; its
  M1 = the test of the workflow pair, in the switch-on commit); second dry cycle run 52151201898 (origin 2026-12-24, 40
  events, 20 AI calls, one re-run, no tools, 544,917 tokens in / 80,617 out, read written by the writer) read clean;
  .github/workflows/monitor_week.yml = macro/forecasts/workflows/monitor_week.yml.part4 byte for byte;
  switch_on_saturday = 2027-01-09. First weekly run with the forecasts job Sat 2027-01-02 (no cycle), cycle 1 Sat
  2027-01-09. Monitor rule-change count 0.

## monitor-2.0.0 (2026-12-10) - the view system (monitor protocol part 3), registered before code and before any outcome
Source: the user's request of 2026-12-09 (a dashboard with reads and 6-12 month views from asset classes to sectors;
several investor views, all tested). Protocol: docs/research/monitor/MONITOR_PROTOCOL.md part 3 (3.0-3.13). Parts 1 and
2 are unchanged: the board, the situations, their labels and the 60/40 monitor portfolio stand; rule changes after a
result (monitor): 0.
- Seventeen fixed views (V01-V15, with V05a/b and V08a/b) read the board as known at each month-end and give every item
  of a fixed menu (9 asset classes, 12 items inside US stocks) a stance for the next 6 to 12 months; two baselines (B1
  standing ranking, B2 regression machine) and two combinations (E1 equal weight = the headline lean; E2 weighted by
  each view's record so far, no future data).
- Score = how much more often a view's calls were right than a standing stance on the same items (6- and 12-month
  edges averaged); labels by Romano-Wolf at 5% within a level, a minimum of calls and spells, and "clean months" after
  a source's publication date. The replay is not a clean test (tables written in 2026); the live ledger is.
- Order: registration fe79a3a -> independent check CHECK_VIEWS_REGISTRATION (13 MUST, 10 SHOULD written in, 0edd71b) ->
  build macro/views/ + tests/views_smoke.py + census, no outcome (3b1bc38) -> independent code check CHECK_VIEWS_CODE
  (stances rebuilt independently: 0 differing cells; corrections C1-C4) -> clarification 3.13 -> ONE replay run
  (TRIAL_LOG T08) -> dashboard pages, ledger, weekly refresh.
- Never used by a view: class L and class C readings. Card 4 (windows of days) and the Macro Compass (tuned on the
  whole history) are shown as context and never scored.

## monitor-1.1.1 (2026-12-07) - corrections of the independent check of step 3 (CHECK_STEP3_REGISTRATION), registered before any outcome
Source: docs/research/weakness_check/checks/CHECK_STEP3_REGISTRATION.md (APPROVED WITH CORRECTIONS). Protocol text:
docs/research/monitor/MONITOR_PROTOCOL.md section 2.22 (new; wins over earlier sections) with pointers in 2.1, 2.8,
2.13, 2.14, 2.15, 2.17 (rows G1-G10), 2.19, 2.20, 2.21. Written before any outcome, return of a situation, hit rate,
forecast score or placebo on real data; corrections before a result, so the rule-change count stays 0.
- M1 runner (inputs.py + runner.py, one command that stops before outcomes unless --run-outcomes) and its independent
  check (truncation at 8 dates, splice table and line starts, one k = 1 month by hand, S17 dry runs) BEFORE step 3.
- M2 S17's move test at one-trading-day-late execution (decisive) from French daily 49 industries, daily market, SPY /
  IEF daily (par-bond DGS10 before) and daily RF; k = 0 and one-month delay beside. 2.21's month-end clarification
  withdrawn.
- M3 Galt inputs pinned: macro-vault a09a036, ledger.csv sha256 355d5deb...3aab, 2,102 rows, 239 who = John Galt
  (source MT228); filter who AND source_id; score.py / scorecard.py hashes recorded; galt_admit.py refuses on any
  mismatch (outcome G1).
- M4 "shown not to work" = exact one-sided 95% Clopper-Pearson upper bound of the hit rate minus the usual rate below
  +0.10; S17 also needs >= 10 counted episodes and the year-cluster bootstrap upper end below +0.10.
- M5 Galt counted only if, in addition, start months span >= 36 months and the 2.5th percentile of the block bootstrap
  is above 0 (90% interval reported). Foreseeable: not counted at step 1 (record too short); quarterly re-score stays.
- M6 2.17 rows G1-G10 written; zero selected -> out-of-sample reading "not applicable".
- Should-fix: S1 usincflg = 'Y'; S2 one counted-episode definition (complete window AND a line); S3 placebo offsets
  without an episode dropped from numerator and denominator; S4 live-mimicking bridge line sets the 70% flag; S5 smoke
  test; S6 backfill line; S7 power and S8 grey deciding versions in 2.19; S9 quarterly gaps dropped; S10 text 1959-2025;
  S11 industry weight row confirmed from the file; S12 k = 1 old holding = drifted weights.
- Code (after the registration commit): macro/monitor/situations/inputs.py (fetch of the extra free files; targets,
  menu, first-day returns, foreign scores, Macro Compass frozen line, S17 inputs) and runner.py (one command; stops
  before outcomes unless --run-outcomes; --truncation, --explain-month, --facts, steps history / select / portfolio);
  engine (exact bound, one counted-episode definition, placebo offsets, pooled outside checks), portfolio (drifted old
  holding, 'not applicable' for zero selected, port_stats), galt_admit (pins, span and 2.5th percentile),
  mon_s17-1.1.0 (k = 1 move test, cluster label, S1, S3, S4, S6, S9, combined portfolio job), build_mon_s17_inputs
  (first-day file, weight row, port inputs); draft workflow situations_inputs.yml.draft; tests monitor_runner_smoke.py
  (new) and monitor_situations_smoke.py (strengthened). Runbook: MONITOR_PROTOCOL 2.23. Synthetic data only.

## monitor-1.1.0 (2026-12-07) - market monitor: situations history test registered (plan v1.1 step 3), before any outcome
- Registration: docs/research/monitor/MONITOR_PROTOCOL.md part 2, written before any outcome, return, hit rate or
  forecast score of any situation was computed. The user's answers of 2026-12-07 are in part 2 section 2.0.
- 17 situations (cap 17): the draft's 16 (none struck) plus S17 "Borrowed-money boom in one sector" (49 French
  industries; capital spending and debt growth from Compustat on WRDS, statistics only; live legs from SEC company facts,
  never spliced with the WRDS series). S15 and S16 are admitted only if John Galt's forecast record counts (>= 20
  resolved pool A/B rows from >= 6 start months, hit minus base rate with its 90% interval above 0; SCORING_RULES v1),
  scored and committed before any situation outcome; otherwise dropped before the history test.
- History test: real time, unit = counted episode (re-triggers within the horizon not counted), main claim per
  situation, hit lines = 25th / 75th percentile of the target's own completed past windows (>= 120), usual rate and
  10-month-average yardstick, date-shift placebo, episode bootstrap, Holm at 5%, labels shown / undecided / shown not
  to work (upper end of the interval below +10 points) / too few cases (< 5); both halves; outside checks S03, S10 on
  five countries; behaving-as-expected line reported only; deciding version = with the priced-in leg (grey until it is
  scored).
- Moves: decided on 1975-2010 only: main claim not "shown not to work", >= 5 counted design episodes, move improves the
  60/40 baseline's Sharpe (paired stationary block bootstrap, block 12, one-sided, Holm at 5% across S01-S17).
  2011-2026 = out-of-sample check of the selected set and of the monitor portfolio, never re-selects. Live rule for
  "too few cases". Monitor portfolio: 20% per move, at most 60% in all, one-day-late execution, costs by era,
  investable-month marking.
- Settled draft points: mirror scores allowed; a leg averages its scored indicators and needs at least half of them;
  S06 / S12 approximations as written; horizons from the draft; licensed versions not run at this version.
- Run order: Galt scoring -> board monitor-1.0.1 (M1-M5) built and re-checked -> trigger-only facts -> history test S01-S16 -> S17 WRDS job
  -> Holm and selection -> monitor portfolio -> independent check. Trial log: docs/research/monitor/TRIAL_LOG.md.
- Code (new files only; macro/monitor/*.py of part 1 unchanged): macro/monitor/situations/, tools/fcast/galt_admit.py,
  tools/wrdsq/lib/mon_s17.py + jobs mon_s17_*; tested on synthetic data only.

## monitor-1.0.1 (2026-12-07) - corrections of the independent check (CHECK_STEP2_BOARD), registered before code
Source: docs/research/weakness_check/checks/CHECK_STEP2_BOARD.md (APPROVED WITH CORRECTIONS). Protocol text changed in
the same commit: docs/research/monitor/MONITOR_PROTOCOL.md 1.2, 1.3 (items 4b, 6, 9), 1.5, 1.9 (new) and the rows gdp,
y10_ngdp, mcap_gdp, hh_equity. No indicator is added or dropped (85), no direction, class, window or registered delay changes.
Definitions changed (they change readings):
- M1 gdp: where no RTDSM vintage covers a month, the reading is the ALFRED FIRST RELEASE of A191RL1Q225SBEA (real GDP,
  percent change at an annual rate, as BEA published it: computed inside one vintage), no longer the ratio of two
  first-release GDPC1 levels (two vintages: e.g. 8.4% for Q3 2024 after the annual revision). New fetch (FRED key).
- M1 y10_ngdp: nominal GDP growth over 4 quarters from RTDSM NOUTPUT only (inside one vintage); where RTDSM has no
  vintage the reading is missing (grey). The ALFRED first-release GDP fallback is dropped (it mixed vintages).
- M2 unit rule (1.3 item 4b): the Fed financial-accounts and GDP level series used by mcap_gdp and hh_equity are read in
  their source's first unit (declared per series); a one-step change of x1000 (log10 within 0.5 of +-3) between
  consecutive first releases is a unit change and the later values are rescaled to the first unit (later data never
  changes an earlier reading). After that, any one-step change of more than x10 in a class B level input stops the build
  (no board is written). hh_equity and mcap_gdp are shown in % (registered meaning unchanged; mcap_gdp ranks unchanged,
  hh_equity ranks corrected: TFAABSHNO switched from billions to millions at the 2025-07 observation).
- S3 putcall: the 21 readings of the average must fall within 35 calendar days, else the reading is missing (no average
  across a gap in the stored file); the fetch fills missed days from the last stored date (at most 90 days back).
- S5 tech_capex, tech_debt: each company's change is computed inside one XBRL concept (the first in the registered list
  with figures at both dates: PaymentsToAcquirePropertyPlantAndEquipment before PaymentsToAcquireProductiveAssets;
  LongTermDebt before LongTermDebtNoncurrent); concepts are never mixed inside one company's change.
Code brought to the registration (no definition change):
- M3 mcap_gdp, hh_equity enter 3 months after the quarter (code had 1).
- N1 credit_priced value = Baa spread / (vol / 100) as registered (code divided by vol in %; ranks unchanged).
- N2 em_fx, yields_abroad store the OLDEST input month as data month (1.3 item 3).
- (added with the code, found by the new delay test S11) RTDSM readings use only quarters at least 2 months old at the
  month-end, as registered (real vintages already respect this; invented test vintages did not).
Licensed fifths (M5; protocol 1.5): the LSEG fifths never reach git in readable form. The PC job (mon_lseg-1.1.0)
encrypts them (gzip JSON, AES-256-GCM, key PBKDF2-SHA256 250,000 iterations with a random salt in the file header: the
scheme of the site payload) with the site password that the user saves once in a text file on her PC
(G:\My Drive\Screener project\LSEG\11_monitor\site_key.txt); without that file it writes no fifths. The report carries
counts, dates, formula texts and the ciphertext only (no BUCKET lines; the report parser refuses them). The ciphertext
goes to macro/site_data/monitor/lseg_buckets.enc; the site build (gm_site, secret MACRO_BOOK_PASSWORD) decrypts it
and merges the fifths into the encrypted site payload only. board_now.json / board_history.json on main never hold
LSEG fifths (placeholders only). lseg_buckets.csv is git-ignored.
Operational (no reading changes): S4 the fetch refuses to replace a stored file when the new download has fewer rows,
starts later, ends earlier, or (FRED and other date,value files, not Yahoo adjusted prices) an overlapping value differs
by more than x10 (old file kept, manifest marks it); N7 stored fetch errors drop query strings; N8 Treasury MSPD request
sorted newest first; M4 draft weekly workflow: bash with pipefail, raw-store commit with its own identity; S6/S7/S8 page
text (no refresh claim before switch-on; episode bands only up to the chosen month; flows grey before about 2000);
S9 PC job prints exception type and line only; S10 weekly LSEG template: SOFR blocks run from 90 days before the build
day to 31-Dec-2030.
Known limits recorded, not fixed in this version (protocol 1.9): S1 monthly averages with delay "none", S2 vintage
mixing in other class B changes, N3 weekdays for trading days, S8 per-group coverage target not met before 2000.

## monitor-1.0.0 (2026-12-06) - market monitor: board and time machine (plan v1.1 step 2), registered before code
- Registration: docs/research/monitor/MONITOR_PROTOCOL.md part 1 (85 indicators in 12 groups with definition, direction,
  source, release delay, real-time class A/B/C/L, score window, data start; real-time reading rules; score rule = rank in
  the indicator's own real-time past with 10 years minimum, two windows for drifting levels; group colour from A and B only;
  time machine from 1975-01; truncation test at eight dates; weekly refresh draft; LSEG fifths computed on the user's PC).
- New code lives in macro/monitor/ (own version string monitor-1.0.0) and writes macro/site_data/monitor/. Nothing of
  Macro Compass changes: registry.py VERSION stays 5.0.2, engine.py, its site (branch macro-site) and its paused workflow are
  untouched. Macro Compass 5.0.2 is kept frozen as a comparison line for step 4.
- No outcome table, return after a reading, hit rate or situation is computed in this version (part 2, step 3).

## 5.0.2 (2026-10-29) - page only (user request)
- Analysis: label "<Month Year> Analysis"; subtitle removed; story step 1 headline = what the three groups say (count
  moved to its text, year-ago count removed). Recommendation: "Recommendation 1: Hold ... in Q4 2026" and
  "Recommendation 2: Within stocks, overweight ..."; chart title/units line, the big-number line and the tilt subline removed.

## 5.0.1 (2026-10-29) - page only: McKinsey-style redesign + story-led Analysis (user request)
- Visual language from the user's style guide: white page, black text, Georgia Bold titles and stats, Arial body,
  Deep Blue data, one highlight colour per section, thin rules instead of cards, action-sentence titles, chart title +
  units line. Light theme only.
- Analysis: action first (title + mix stats), then a five-step "Why" story linking to the evidence; eight numbered
  sections (1 economy, 2 inflation, 3 market stress, 4 the Fed, 5 growth and trend, 6 bonds as a hedge,
  7 commodities, 8 sector leadership), each with an action title and a so-what paragraph; sub-points numbered 1.1,
  1.2 ... with "This chart measures X. It is currently Y, versus Z a year ago, meaning W." Warning-share chart removed.
- Recommendation: action titles for the mix and the sector calls; status squares instead of pills.

## 5.0.0 (2026-10-29) - package P1 (user choice) + Analysis rebuilt around the six checks
- Rule (SETTINGS.derisk): 4.1 exposure unchanged; plus 10% of the book in a commodity index (DBC; AQR commodity futures
  index + T-bill before 2006) while it is up over 12 months and above its 10-month average (Gromen; the only one of
  731 transcript hypotheses to pass placebo + FDR); plus sector momentum tilt (top/bottom 5 of 20 by 12-1 month
  return, 1.5x/0.5x) while fully in stocks. Backtest now charges 0.2% per 100% traded. Since 1975: 14.5%/yr, worst
  -18%, Sharpe 0.81 (4.1 without costs 14.3%). Research: docs/research/hf_macro (audit, 731 hypotheses, packages).
- Page: Analysis = hero with today's mix and six checks (warning signals, the Fed, growth and trend, bonds as a hedge,
  commodities, sector leadership), each a section with its chart; the 28 core indicator boxes sit under check 1.
  Economy-stage hero and the macro-playbook sector calls removed. Recommendation: mix incl. commodities; sector calls
  = momentum tilts with a logical reason (horizon toggle removed). Ledger columns reset (no rows yet).
- Fetch: AQR commodity index (raw AQR_COMMOD).

## 4.1.0 (2026-10-29) - what to hold outside stocks + simpler recommendation chart (user request)
- Tested for the non-stock share (docs/research/macro_combos/assets.py): T-bills, 10y (IEF), long (TLT), short (SHY)
  Treasuries, gold, defensive sectors; rules by correlation, inflation, cause of the cut, walk-forward, momentum.
  Adopted: growth-trend cut while stocks and bonds move opposite -> long Treasuries (TLT; synthetic 30y/10y before);
  any other cut -> T-bills. Since 1975 14.2%/yr (4.0.0: 13.9%), worst -20%, Sharpe 0.78. Gold instead of bills when
  inflation is hot: 1966-74 15.2% vs 7.7%, but 1975-2026 13.8% and worst -27% -> not adopted.
- Page: section 1 = current mix (equity / cash / bond), stacked portfolio bars by quarter, growth of $100 below; hover
  shows the mix and the quarter's performance vs the S&P 500. Scoreboard, footnote, shading and labels removed.
  Data: derisk.alloc {equity, bond, cash}. Fetch adds GS30/GS5/GS1/TB3MS, TLT/SHY/TIP/GLD/DBC/GC=F, gold history.

## 4.0.0 (2026-10-28) - Fed-gated de-risking + growth-trend cut + conditional Treasuries (user choice)
- From the 5,637-rule combination test (docs/research/macro_combos/README.md). Rule (SETTINGS.derisk): the same
  track-record-weighted warnings cut stocks only while the Fed is tightening (funds rate >= 1 pt above its 24-month
  low); share <= 15% -> 100% stocks, >= 35% -> 0%, linear between. Separately, S&P 500 below its 10-month average AND
  unemployment above its 12-month average -> 0% stocks. The rest in 7-10y Treasuries (IEF; synthetic 10-year before
  2002-08) while the 12-month stock-bond correlation < 0, else T-bills.
- Since 1975: 13.9%/yr vs S&P 12.4%, worst fall -20% vs -51%, Sharpe 0.78 vs 0.58, average 81% stocks. 1966-74
  (untouched): 7.8%/yr vs -0.6%. Search-adjusted p 0.25: expect about half the gain live. Today: 100% stocks.
- Sector-momentum tilt from the test not adopted: it would replace the sector calls section. Page format unchanged
  (the non-equity share is labelled Treasuries or cash). Ledger: + defensive, fed_gate, growth_cut.

## Research note (2026-10-23, no rule change) - trend confirmation (macro/research_trend.py)
- Current 3.2 (graded + track-record): 11.3%/yr since 1975, worst -29%, protected +36 pts / lost -102 pts; 2006+ 10.0%.
- Graded, cut only while the S&P is below its 10-month average: 12.0%, -31%, +37 / -64 pts; 2006+ 10.5%, -30%.
- Switch at 30% of weighted warnings -> 80%, + S&P below 10-month average -> 50%: 12.1%, -31%, +36 / -64; 2006+ 10.9%.
- Switch 30% AND S&P below its 6-month average -> 50%: 12.2%, -34%, +41 / -58; 2006+ 11.4%, -33%.
- S&P 500: 12.4%, -51%; 2006+ 11.2%. Confirmation roughly halves the cost of false alarms; their number stays 16-20.

## 3.2.1 (2026-10-23) - page only (user request)
- Recommendation chart reworked: scoreboard (points protected / lost / worst fall), growth of $100, quarterly bars of
  the gain or loss vs the S&P 500 (green / red) with each cut shaded and labelled, portfolio exposure bars.
- Tabs renamed Analysis / Recommendation. Recommendation 1: current-quarter call (latest reading, updated as data
  arrive) + one chart by quarter: growth of $100, recommended exposure vs S&P 500, S&P falls of 15%+ and costly false
  alarms marked with the difference (+x% / -x%), portfolio exposure bars; hover snaps to quarters. The rule itself
  still updates monthly. Checked: calls made 1 or 2 quarters ahead keep most of the protection on average
  (11.2% / 11.6%/yr, worst -30% / -33% vs -29% now) but miss sudden shocks; quarter-end-only rebalancing 11.0%, -31%.
- Analysis: last-2-years panel and sector chips removed from each indicator box.

## 3.2.0 (2026-10-23) - de-risking: track-record weights + graded cut (user choice, ideas 1 + 2b)
- Rule (SETTINGS.derisk): warnings = core indicators in their worst fifth, each weighted walk-forward by how much
  more often than normal a 15%+ S&P fall followed within 12 months (shrink 24); weighted share <= 15% -> 100% stocks,
  >= 35% -> 50%, linear between; cash earns the 3-month T-bill rate. Variant 'graded 0.15-0.35, lift 15/12, core28'
  from the research grid (not the best-scoring one). Since 1975: 11.4%/yr vs S&P 12.4%, worst fall -29% vs -51%,
  Sharpe 0.62 vs 0.58, average 85% in stocks. Today: 68% stocks (28% of weighted warnings).
- Page: two tabs. The reading (state + sections 1-3, recession key on each chart, no chart key panel). The calls:
  one master chart (S&P and rule falls from peak, cuts marked dodged / cost, share held in stocks) and sector calls
  as sector / call / why now (registry.WHY, logic not numbers). Ledger: stock_exposure, warning_share.

## Research note (2026-10-23, no rule change) - can de-risking warn earlier and more precisely?
macro/research_derisk.py: 523 monthly rules (walk-forward track-record weights 'lift'/'edge' on 15%-in-12m or
10%-in-6m falls; one switch / two steps / graded / with market trend AND, OR, two-step; fast re-entry; 28 or 43
indicators), judged 1975-2000 and 2001-2026 separately, like-for-like pairs per idea; weekly checks via daily data
(step 'derisk_weekly', Actions). Headline (1975-2026 monthly; S&P 500 12.4%/yr, worst -51%, Sharpe 0.58):
- live rule 11.5%/yr, worst -39%, Sharpe 0.58, 4/8 falls of 15%+ cut before the S&P was 10% down, 14 false alarms;
- trend only (S&P below 10-month average -> 50%) 11.7%, -30%, 0.61, 6/8, 24 false alarms;
- indicators 0.25 (track-record weights) OR trend: 11.4%, -29%, 0.64, 7/8, 36 false alarms (better than live in both halves);
- one switch 0.30 + track-record weights + fast re-entry: 12.3%, -32%, 0.64 (best overall, but picked with hindsight).
Per idea: track-record weights small consistent gain (+0.1-0.2%/yr, Sharpe better in ~2/3 of pairs in both halves);
two steps worse after 2000 (worst falls 4.5 pts deeper, median); graded smaller worst falls (~3-4 pts) but -0.5%/yr
after 2000; fast re-entry helped before 2000, hurt after; 43 vs 28 indicators no difference; weekly checks (1990-2026)
no material change (live 10.6 vs 10.5%/yr, worst -38.5 vs -39.7%) with twice the trades. Rules picked on 1975-2000
only did not beat the live rule's 2001-2026 Sharpe (0.56-0.67 vs 0.62) but had smaller worst falls.

## 3.1.0 (2026-10-23) - main action: de-risking (user request)
- Rule (SETTINGS.derisk): at each month end, count the core indicators (growth, market health, inflation, market
  stress; 28) scoring in their worst fifth (>= 80). If at least a third are, hold 50% S&P 500 / 50% T-bills next
  month; otherwise 100% S&P 500. Chosen as proposed in the research note (not the best of the variants tested).
- Backtest (engine.derisk), seen before publishing: since 1975 11.6%/yr vs S&P 500 12.4%, worst fall -39% vs -51%,
  Sharpe 0.59 vs 0.58, stocks cut in 18% of months, 25 episodes (7 protected, 18 missed gains); since Aug 2006
  11.3% vs 11.2%, worst fall -29% vs -51%, Sharpe 0.80 vs 0.67. Variants seen earlier (stress flag; >= 1/4;
  stress or >= 1/3): 10.1-11.3%/yr since 2006, worst falls -29% to -31%.
- Page: stock-exposure section after the reading (signal, indicators in their worst fifth, count history, backtest
  since 1975 / 2006, every episode); sector calls now marked secondary. Ledger gains derisk_on, derisk_count.

## Research note (2026-10-23, no rule change) - more sensitive instruments
- Bigger bets on the same calls (1.5x/0.5x up to 4x/-2x, i.e. leveraged instruments): excess vs equal weight grows
  to +0.5 to +1.2%/yr but the information ratio stays at 0.05-0.14 and relative drawdowns grow to -15% to -32%.
- Most sensitive stocks (macro/research_stocks.py, run via step 'stocks'; today's large holdings, survivorship-biased,
  compared basket vs basket): +0.4%/yr (12m) / +0.8%/yr (6m) vs equal-weight baskets, but the same stocks with no
  tilt give +0.5 / +0.7 and with the calls reversed +0.5 / +0.5 -> the gain is from holding high-beta survivors,
  not from the calls (value of the calls alone -0.1 / +0.1%/yr). Long/short spread of called sectors via
  sensitive stocks: -1.0 / -0.8%/yr. Not adopted.

## 3.0.0 (2026-10-23) - act only on extreme readings; benchmark = 20-sector average (user request)
- Calls are made only in months when a reading is extreme (SETTINGS.extreme): economy indicators' 6-month average
  score >= 60 (clearly weak) or <= 40 (clearly strong), market-stress score >= 70, or inflation 6-month average >= 70.
  Otherwise all 20 sectors stay at equal weight. Extreme in 52% of months since 1960.
- Benchmark for the history check, odds, sector history and relative charts: equal-weight average of the 20 sectors
  (was the S&P 500). Live ledger scored the same way; ledger gains an 'extreme' column (no rows written before).
- Tested before choosing (in sample, documented): every month vs dial extremes vs >= 1/4 or >= 1/3 of the 28 core
  indicators in their worst/best fifth, against both benchmarks. All within +-0.5%/yr of equal weight (IR <= 0.3);
  dial extremes chosen as the simplest with hit rates at or above base. Result: +0.2%/yr since 2006 (ETFs) and
  0.0%/yr since 1971 (industry indexes) vs equal weight.
- Also tested, not built: cutting stocks to 50% (rest T-bills) when >= 1/3 of core indicators are in their worst
  fifth: since 2006 11.3%/yr vs S&P 500 11.2%, worst fall -29% vs -51%; since 1975 11.8% vs 12.7%, -39% vs -51%.

## 2.2.1 (2026-10-23) - page only (user request)
- Per-chart notes replaced by one sticky chart key on the right (floating, collapsible on small screens); warning
  level moved into each summary sentence.
- Removed from the page: trade test, state x sector table, track record, background indicators, method. The engine
  still computes them and the live ledger still records every month.

## 2.2.0 (2026-10-23) - page layout + trade test (user request)
- Indicator boxes stacked full width, numbered 1.1, 1.2 ... with official names and one naming convention
  (vs L12M / L6M / L3M); each has a generated summary (what it measures, zone, change vs a year ago, what it
  indicates), a long-history chart and a last-2-years chart marking the reading a year ago vs now, round axis
  levels, and footnotes instead of explanatory text. Section headers show a warning/normal/supportive bar.
- New trade test (engine.entry_test): every past month the economy entered today's situation, $100k in that
  month's calls (long/short equal amounts, no leverage; and long only) vs $100k in the S&P 500, after 1, 2, 3
  years. Descriptive; no effect on the calls.

## 2.1.0 (2026-10-23) - page shows the data, not scores (user request)
- Page rebuilt: conclusion + points A (economy), B (inflation), C (market stress), each with real-unit time series
  of its signals (warning zone = worst third of the signal's own history, recessions shaded), what each signal means
  in plain words, and which sectors did best/worst after past months in the same zone; sector calls with the logic
  and the history check; state x sector table (average next 6/12-month return vs S&P 500); no 0-100 scores and no
  investor names on the page (sources stay in registry.py).
- Data fix: first-published (ALFRED) values that switch units between vintages (billions vs millions) are rescaled
  (engine._unit_breaks); this corrected 'share of household savings in stocks' (froth, background only). Calls unchanged.
- registry.DISPLAY: unit, decimals and plain explanation per indicator (display only).

## 2.0.0 (2026-10-23) - user request: one decision flow from transcript/Galt logic
- Indicators: 38 -> 43. Added Galt's market-stress signals (VIX via Yahoo ^VIX same-day + FRED VIXCLS, S&P 500
  below its 10-month average, junk bonds vs Treasuries 3-month, dollar breakout, chip stocks 12-month drawdown),
  staples vs discretionary, home builders drawdown, stocks-bonds correlation, dollar/oil/rates squeeze.
- New pillar "Market stress" (replaces "credit"); pillars: growth, internals, inflation, stress, liquidity, froth.
- State = three dials: economy stage (mean of growth + market health, same stage rule as 1.0.0), inflation hot
  (6-month average, on 60 / off 50) -> Overheating (expansion/late) or Stagflation (contraction), market stress
  high (on 65 / off 55) as an overlay.
- Industry calls: per-industry drivers and quintile odds removed. Investor playbook per state (registry.RULES, cited
  to Druckenmiller, Karniol-Tambour, Calderini, Eisman, Galt) + stress overlay (registry.STRESS) -> +1/-1 tilt;
  a tilt stands only if past months of the same situation (state+stress, else state; >= 24 months; outcomes
  finished by t) had a mean return vs SPY with the same sign. Backtest adds a "playbook only" curve.
- Seen before publishing (in sample): ETF backtest Aug 2006 - Oct 2026, calls +10.9%/yr vs equal weight +10.4%,
  SPY +11.2%; call hit rates close to base rates. Tested and rejected: adding Money and rates and/or Froth to the
  economy dial or the stress dial (calls 0.1-0.4%/yr worse, fewer recession months marked); they stay as background.
- Ledger columns now record state, inflation_hot, stress_high, six pillars and the investor tilt (no rows had been
  written under 1.0.0).

## 1.0.0 (2026-10-23) - pre-registered
- Indicators, pillars, industries, drivers, thresholds as in registry.py.
- Design choices made while building, before publishing:
  - stage settings (6-month average, 12-month direction +-8, level 45/55, 3-month confirm) were picked for a
    steady stage that marks past recessions as Contraction, checked on 1970-2026 data (in sample). The stage does
    not feed the industry odds or the backtest.
  - the first full build's backtest (calls ~ equal weight, Aug 2006 - Oct 2026) was seen before publishing; no
    rule was changed after it.
- 2026-10-23: FRED_API_KEY added; builds use first-published values from here on (no rule change).
- 2026-10-23: Cloudflare secrets added; the workflow deploys the Worker itself.
- 2026-10-23: page moved off the stock-screener site to its own Worker "macro-compass" (branch macro-site); no rule change.
- 2026-10-23: password removed (user); page and data public. No rule change.
- Known gaps: household-equity indicator needs the next download (series id fixed); FRED_API_KEY not yet set,
  so the first builds use revised data (first-published values once the key is in).
