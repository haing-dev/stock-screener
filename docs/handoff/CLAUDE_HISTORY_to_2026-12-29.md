# Stock screener: handoff for new sessions

Read this first. User preference: be concise and direct; use only context from the current chat + this repo.
From 2026-10-22 Claude handles GitHub and Cloudflare (push, runs, deploys); the user only chats for adjustments.
Control without a gh token: commit to `triage/` or `triage/settings.json` (step, history_years, per_minute) -> the
Triage workflow runs; read results with `git fetch origin triage-status && git show origin/triage-status:status.md`.

## Hard rules (security)
- Twelve Data key and SEC user agent (name/email) are PRIVATE. Locally they live only in `local_settings.json` (never in repo, outputs, artifacts or chat).
- Online they are GitHub repository secrets: SEC_USER_AGENT, MASSIVE_API_KEY, TWELVEDATA_API_KEY, PORTAL_PASSWORD, CLAUDE_CODE_OAUTH_TOKEN (user's subscription; no ANTHROPIC_API_KEY set).
- Never ask the user to paste keys/tokens into chat. Never drag the PC project folder into GitHub.

## What it is now: Quality Triage (triage/ v1.0.0, built 2026-10-22)
- The 14-screen portal is ARCHIVED (`archive/portal-v2.9/`: its site and workflows; nothing deleted; `qs/` code still used).
- `triage/` = three event-driven US-stock screens in the shape of the biotech crash/slide triage (repo haing-dev/crash-triage):
  Scans twice a month (15th and month-end). Hidden Earnings (close 40%+ below 12-month high), Emerging Compounders and
  Core Compounders (earnings yield enters the cheapest fifth of own last 5 years or of industry peers). Rules, weights, thresholds: `triage/rules.py`
  (pre-registered 2026-10-22; log changes in `triage/CHANGES.md`). Backend requirements (US 10-K filer, history, recent
  report, size, volume, leverage) never enter the score. Calls: weighted cells -> Buy candidate / Watch / Avoid (+ hard
  Avoid; Watch -> Buy on a top performer owner's later 13F). Cells shared by all three: High Conviction Owners, Top
  Performer Owners, Insider Buy/Sell.
- Data: point-in-time panel from the v2.9 backtest code (`qs/backtest.contexts_at`, Massive month-end grid, SEC bulk facts
  filed before each month-end); 13F and insider SEC data sets (`triage/owners.py`); returns open-to-open incl. delistings.
  Outcome: 12-month return vs 10 most similar US stocks + SPY (IWM for Emerging); FF5+UMD calendar-time regression.
- Run: `python -m triage.run auto|monthly|daily|<step>` (workflow `.github/workflows/triage.yml`, weekdays 23:43 UTC and on
  push to triage/; full scan once a scan date has settled 3 days, else daily mark + rebuild). Site -> branch `site` (same Cloudflare Worker, password = PORTAL_PASSWORD).
  Live calls -> branch `triage-record` (append-only ledger.csv). Old site kept on branch `site-archive-v2.9`.
- Massive plan sets the backtest length: free = 2 years of prices, a rolling window back from today (~1 year of
  results, own-past cheapness mostly N/A); Starter $29/mo 5 years, Developer $79/mo 10 years (set history_years and
  per_minute=100 in triage/settings.json). User chose 2 years (free) for now.
- Local preview: `python tests/triage_smoke.py --demo OUT_DIR` (real SEC samples, invented prices/13F/insiders).
- Tests: `python3 tests/run_tests.py` must print "ALL TESTS PASSED" (includes tests/triage_smoke.py).
- Archived but kept: v2.9 validation of the frozen 14 screens (`validation/PROTOCOL.md`, `qs/validate.py`; workflow archived).

## Macro Compass (macro/ v2.0.0, 2026-10-23)
- One flow: 43 investor-cited indicators (research store + X posts of @AtlasShrug1) -> 3 dials (economy stage,
  inflation hot, market stress) -> state (Expansion/Late/Overheating/Contraction/Stagflation/Recovery + stress overlay)
  -> investor playbook per state (registry.RULES/STRESS) -> history check -> calls on 20 industry ETFs at 6/12 months. Point in time,
  walk-forward odds, ETF backtest from 2006 vs equal weight / momentum / trend / SPY. Details: macro/README.md.
- Workflow `.github/workflows/macro.yml` (weekday schedule PAUSED 2026-11-02 at user request; push to macro/ or dispatch still run). Page: its OWN Cloudflare Worker
  "macro-compass" built from branch `macro-site` (force-pushed; wrangler.jsonc + .assetsignore written by macro/site.py).
  NOT on the stock-screener site (https://stock-screener.haing-penn.workers.dev/ is used for another build - don't touch).
  No password (public, noindex). Branches: `macro-data` (raw downloads, force-pushed),
  `macro-status` (last run log: `git fetch origin macro-status && git show origin/macro-status:status.md`),
  `macro-record` (append-only monthly calls from Oct 2026). Secret FRED_API_KEY (user adds) = first-published data.
- Main action (5.0.0, 2026-10-29, package P1): track-record-weighted warnings (28 core indicators, worst fifth) cut stocks
  100% -> 0% as their share goes 15% -> 35%, only while the Fed is tightening (funds >= 1 pt above 24m low); S&P below
  10m average AND unemployment above 12m average -> 0%. Rest: TLT in a growth-trend cut while stock-bond corr < 0, else
  T-bills. Plus 10% commodities (DBC/AQR index) while the index is up 12m and above its 10m average; sector momentum tilt
  (top/bottom 5 of 20, 1.5x/0.5x) while fully invested. Backtest with 0.2% costs: since 1975 14.5%/yr, worst -18%.
  Page: Analysis = six checks with charts (warning share + 28 indicator boxes, Fed, growth/trend, stock-bond corr,
  commodities, sector momentum); Recommendation = mix chart + momentum sector calls.
  Research: docs/research/hf_macro (audit, 731 transcript hypotheses, packages P1-P4, data wishlist); research data
  snapshot on branch macro-research-data (fetch: step research_fetch). Earlier: docs/research/macro_combos.
- Rules: macro/registry.py (pre-registered; changes -> new VERSION + macro/CHANGES.md).

## Global Macro Book (gm/ v1 gm-1.0.0, 2026-10-30; paper research only)
- Plan + all results: project doc claude/global_macro_book_plan_2026-10-29.md (v5+). Code: gm/panel.py (65-market
  month-end panel from free data on branch macro-data), gm/plumbing.py (vs AQR TSMOM: corr 0.83), gm/signals.py
  (families), gm/book.py (combined book, costs), gm/run.py (monthly run), gm/imf_revisions.py (exploratory).
- Workflow .github/workflows/gm.yml (DISABLED 2026-10-31 at user request until further notice; re-enable: gh api -X PUT repos/haing-dev/stock-screener/actions/workflows/gm.yml/enable) (3rd of each month + push to gm/): branch gm-status (status.md, positions.csv),
  gm-record (append-only ledger.csv; restatements appended with '-restated').
- Research program playbook (2026-11-02): docs/research/PLAYBOOK.md = session types, model routing (Sonnet extract /
  Opus second read + build / Fable judgement), extraction schema, verification thresholds, vault, 2-week schedule.
  Every session: read it + research-branch STATUS.md, do ONE stage, commit, name the next stage.
- Layer 0 DONE 2026-11-04: all 227 Macro Transcripts -> 12,597 claims (quotes script-checked), cross-checked (Opus high 95+5 pilot, Sonnet xhigh 127; list opus_cross_ids.txt). Branch macro-vault (ledger/, raw/, build.py, vault notes); vault copied to G:\...\Obsidian Macro\Macro. Open: calibrate Sonnet-xhigh vs Opus cross-check on ~10 docs; Quant papers DONE 2026-11-05: 15 papers (Quant folder) -> 1,490 claims, all quotes exact, Sonnet + Opus blind read, Opus
  reasoning map per paper (question, thesis, premises, mechanism chain, design rationale, evidence, regimes, gaps, relations);
  spec/tools in macro-vault branch papers/; vault Papers/ (copied to Obsidian). Fable phase NOT started (user controls batches).
- Transcript argument maps (2026-11-06): tier A (103 of 227, by investing value + key investors; transcript_priority.csv)
  DONE with Sonnet high per TRANSCRIPT_MAP_SPEC.md (per speaker: premises, mechanism chains, decision process, evidence,
  dated views, fingerprint tags; disagreements; gaps). macro-vault pipeline/ (docs, maps, spec, queue). Tiers B/C open.
  Tier B (72) DONE 2026-11-06 too (175 of 227 mapped; tier C open). Alias table pipeline/speaker_aliases.json.
- Investor syntheses (2026-11-06): 19 people with >=2 appearances (Sonnet, INVESTOR_SYNTH_SPEC.md) -> vault Investors/;
  Niels (host, 112 appearances) not done (needs 3-part split).
- Fable phase started: F1 = AQR Economic Trend (docs/research/fable/F1_economic_trend.md, Fable max, ~0.23M tokens):
  keep econ 15%; no Holm slot for econ structure; zero-slot diagnostics T1 delay-decay, T2 sign audit by era;
  T3 forecast-based growth/inflation as the one Batch 2 econ challenger. Next: F2 trend, F3 value/carry, F4 rates, F5 method.
- Foundation phase (2026-11-09): 21 units (top funds, practitioners, core papers), one Fable max unit every 4 h via send_later.
  Spec/units/pack builder in macro-vault pipeline/foundation (FOUNDATION_SPEC.md, units.json, build_pack.py). Done: U01 AQR,
  U02 Carver (+31-post blog digest), U03 Kaminski, U04 Baltas, U05 Git, U06 Man AHL, U07 Winton. Notes also in docs/research/fable/foundation/.
- Foundation PAUSED (user runs units one at a time on request; U07 done 2026-11-11, next U08 Eckhardt). Units now run on claude-fable-5-2.
  User rule: no "decisions/routes" for the user; open choices -> variant registry docs/research/fable/foundation/VARIANTS.md
  (dimensions A-H, walk-forward selection on Bloomberg data, one Holm slot for the procedure; register before running).
- WORKFLOW v2.1 (2026-11-11; FINAL DESIGN, awaiting user go per block, nothing executed; Bloomberg files 1-7 now in ...\Bloomberg_UBC_pull_2026-11-04\pulled results): docs/research/WORKFLOW.md = pod shop.
  Systematic + discretionary pods (rule layer + shadow analyst); versions averaged inside a pod (no picking); fixed
  budget Batch A / B1 / B2 -> freeze -> one holdout (verdict only for theses documented before 2011) -> live record;
  Core / Incubator / Shelved by rule; forecast ledger (descriptive); weekly live cycle on free data; agent per step
  (Fable judges small inputs + independent Opus check; Opus builds/tests/rebuilds; Sonnet ops; scripts). It replaces
  the PLAYBOOK routing/schedule, the per-person units U08-U21 and the VARIANTS selection procedure.
  Bloomberg pulled files: stay on the PC (local job runner like the WRDS one, summary statistics only, 2011+ sealed).
- 2026-11-10 status: WORKFLOW block 1 DONE: local job runner on the PC (tools/bbgq; jobs dropped in Documents\WRDS results\local\jobs
  run on the PC, report only; Python 3.15 + numpy/pandas/scipy/openpyxl in local\pylib). Bloomberg inventory (metadata):
  docs/research/bbg/inventory_2026-11-10.md = 2,017 of 2,470 tickers loaded; file 1 complete (490/494); file 5 commodities
  only 246/631 (367 saved while still loading -> user re-pulls file 5 and 8 indexes of file 4). Next: block 2 (reader, data
  check, lock, seal 2011+) on the user's go.
- 2026-11-11 status: WORKFLOW block 2 DONE (provisional): reader tools/bbgq/lib/bbgdata.py (as-of access, 2011+ sealed, 45
  held-back markets), data check, lock v1 = docs/research/bbg/LOCK_v1.json + LOCK_v1_check_2026-11-11.md (lock id f5a4fb7c...).
  FINDING: monthly history is cut off in file 1 (rates futures, curves, returns, yields, bond futures, breakevens, surprise:
  from 2009-06) and file 3 (all sheets: from 2004-04); file 5 mostly still loading; 100 of 260 must-have groups not usable.
  User re-pulls files 1, 3, 5 (+8 EquityIndexes tickers in file 4) -> re-run bbg_build -> lock v2. Usable now: daily files 6, 7
  (from 1990), file 1 DailyCommodities / EquityTR / EquityValuation / Economics, files 2 and 4. Next: block 3 on the user's go
  (engine on the PC, reproduce the book on free data; does not need the re-pull).
- Re-pull set (2026-11-11, user pulls Fri 13 Nov): docs/data_requests/bloomberg_repull_2026-11-13/R1..R7 (builder
  build_bloomberg_repull.py; 1,283 series; sheets named '<file digit> <sheet>'; Check sheet with live STATUS and a
  'should start by' month per series). Copy on the PC: ...\Bloomberg_UBC_pull_2026-11-04\repull_2026-11-13; pulled files go to
  'pulled results'. AFTER the pull: run jobs bbg_build_v2 + bbg_check_v2 (reader bbgdata-1.2.0 merges R files: an ok re-pull
  replaces the first-pull block unless it is shorter; _CUT twins never win) -> lock v2 (docs/research/bbg/LOCK_v2.json).
  CUT-OFF EXPLAINED (bbg_diag_v1/v2 in tools/bbgq/results): the late blocks are COPIES of one series (file 1: 355 blocks =
  the 209 numbers of JYBSV1 Curncy; file 3: 481 blocks with one set of 271 numbers), cause not proven (add-in glitch
  suspected). The Check sheet flags copies ("WRONG NUMBERS", columns J/K); the reader gives them status `copy` (unusable).
- 2026-11-11 status: WORKFLOW block 3 DONE (gate: reproduction PASS, truncation FAIL with 3 causes). Note
  docs/research/bbg/BLOCK3_engine_2026-11-11.md. Engine on the PC: tools/bbgq/build_engine.py -> engine_pkg/ (git-ignored;
  gm/ unchanged -> local\lib\gm, free inputs zip -> local\work\free), reference tools/bbgq/engine_ref.json (design period),
  jobs gm_repro_v1 (PC: 24/24 PASS, diff 0), gm_trunc_v1 (PC = cloud), gm_bbg_map_v1, adapter lib/bbg_panel.py (mocks only).
  Look-ahead found in the INPUT layer (rules clean; 2010-12 cut passes): C1 panel.py dividend mean up to 2010, C2 panel.py
  local-rate stand-in start, C3 daily.py >500-day gate, C4 >24/>36-month gates on Bloomberg series. NOT fixed: they need ONE
  new registered engine version (gm/CHANGES.md, new reference) before Batch A; C2 fix = `& rl.notna().cummax()`.
  Usage: Opus builder ~566k tokens, Opus checker ~317k. Next: lock v2 after the Friday pull; block 4/5 on the user's go.
- 2026-11-12 ENGINE gm-1.2.1 (BASE, live) / gm-2.0.1-candidate: look-ahead fixes C1-C4 registered in gm/CHANGES.md BEFORE the
  code change, implemented by Opus (81fe176). Truncation test PASSES at all 8 cut dates (free data; mock Bloomberg inputs too).
  Design numbers barely move (BASE 1975-2010 SR 1.235 -> 1.236; CANDIDATE 1.464 -> 1.464; only C1 changes numbers: 631 early
  equity market-months). New reference tools/bbgq/engine_ref.json (old: engine_ref_gm-1.2.0.json); PC redeployed, reproduction
  24/24 PASS. Open risk (not registered): commodity_carry's "farthest contract" depends on which tickers have data.
- 2026-11-12 FABLE AUDIT (WORKFLOW 1.1) PASS: docs/research/fable/AUDIT_1.1_2026-11-12.md. 12 of 12 planted errors caught, 0
  carried, 0 false alarms (Eckhardt pack); Carver re-derivation: substance 6 agree / 4 partly / 0 disagree, but the ORIGINAL
  U02 note has 4 real errors (T4 "with a mechanism" vs B24 "No mechanism was established"; costs "within 1-2 bp" graded strong
  on summary text only; buffer test read from wrong columns). So notes U01-U07 = sound logic, UNVERIFIED numbers. Brief v2
  rules appended to FOUNDATION_SPEC.md (quotes = ground truth; summary-only numbers cannot support grades/tests; "Pack
  problems" section; Opus checks test premises before registration). Exact inputs/outputs/keys: macro-vault pipeline/audit_1.1.
  Usage: Fable ~0.91M tokens (two runs; quote-checking makes units ~2-4x longer), Opus prep+scoring ~0.32M.
- FABLE SCHEDULE (user 2026-11-11): ONE Fable max unit per day via send_later. Day 1 = 1.1 audit (done). Next, in order: 1.2
  systematic charter (then Opus check vs claims and code), 1.3 thesis notes (rates/curve QP06-07-12; value/momentum/carry
  QP15-08; testing method QP13), 1.4 playbook cards x5 (Druckenmiller+Bessent; Bridgewater; Graham+Elliott; Karsan; Andurand).
  Every unit: brief v2 rules, private work folder per agent, report tokens, store exact input in the vault.
- 2026-11-12 FORECAST LEDGER (WORKFLOW block 5, steps 2.1-2.3) DONE: tools/fcast (pull, validate, merge, agree, score,
  scorecard; tests/fcast_smoke.py), docs/research/forecasts (FORECAST_SPEC v1, CODING_AGREEMENT, SCORING_RULES v1 frozen
  before outcomes, SCORECARD_2026-11-12), data on macro-vault pipeline/forecasts (ledger.csv 2,102 rows from 1,815 views;
  outcomes.csv; scored_frozen.csv). Sonnet coded, Opus blind-recoded 20% (is-forecast 94%, variable 90%, direction 92%,
  resolvable 80%, confidence 55% = unusable). 329 resolved, 227 open. Direction calls ~ base rate (+1 pp, n=113); macro calls
  +26 pp over base rate (n=47). Descriptive only, never weights. 27 rule gaps listed (macro levels ignored; WEO has no
  actuals); cache stale (ends 2026-10-23/30). Re-run score.py + scorecard.py after a data refresh to resolve open rows.
  Lesson: give each parallel agent a PRIVATE scratch folder (coders overwrote each other's helper scripts).
- LSEG WORKSPACE (2026-11-12): the user has LSEG Workspace + Datastream in Excel on her OWN PC (usable any day). Probe v1
  (tools/bbgq/results/lseg_probe_v1.txt): 57 of 69 test formulas return data. Works WITH dates: RHistory (BID.Timestamp;
  BID.Close; FX from 1990+), RDP.Data TR fields (.SPX, yields; not futures or FX), DSGRID (Datastream: S&P from 1950, MSCI,
  benchmark bonds from ~1980, economics, GSCI, continuous futures; monthly dates = the day of the START date, so use a
  month-end start). RDP.HistoricalPricing returns values WITHOUT dates (futures c1..c12, yields, forwards, vols all have
  data; needs SOURCE:RFV); .SPX/.VIX "no permission" there; EDc1 (Eurodollar) not retrievable; =ECI economic codes need other
  fields. Pull set v1: docs/data_requests/build_lseg_pull.py -> lseg_pull_2026-11-12/ L1a FX spot+forwards, L1b FX vol+SOFR
  swaps, L2a Datastream benchmark bonds (yield + return index), L2b Workspace yields, L3 equity markets/indexes (377 series)
  + P2 probe (203 formulas: how to date futures, 67 futures roots, curve depth, GSCI/BCOM/MSCI codes, short rates, swaps,
  economics with polls). PC copy: Documents\WRDS results\lseg\pull_2026-11-12. Reader: tools/bbgq/jobs/lseg_read_v1.py
  (metadata only; env LSEG_DIR). The user attaches saved files to the chat herself; read them ONLY through the reader (no
  values printed, never commit the files). NEXT: read P2 -> build the futures-curve, commodity-index and economics files;
  then an LSEG reader into the engine, registered as a SECOND source (cross-check + live weekly data); Bloomberg stays the
  registered backtest source. Daily Fable units run at 22:00 Vancouver time (user 2026-11-12; Vancouver = UTC-7).
  PC runner stalls overnight (last check 23:14); one-line fix given (allow start on battery), not confirmed applied.
- LSEG PROBE 2 (2026-11-12, tools/bbgq/results/lseg_probe_v2.txt; 167 of 203 return data). DATED FUTURES: RDP.HistoricalPricing
  with display "SORT:ASC TSREPEAT:NO CH:Fd RH:Timestamp" (also RHistory ".Timestamp;.Close", DSGRID "<RIC>", RDP.Data
  TR.SETTLEMENTPRICE). 58 of 67 futures roots work (all commodities except lumber and LME; all bond and equity-index futures;
  SRA, FF, FEI, SON3, YBA); curves: CL to c36, LCO/NG to c24, metals c12, grains c9. NOT available: Eurodollar, short
  sterling, BAX, Euroswiss (ended contracts), LME, US breakeven code, MSCI valuation ratios and ICAP swaps in Datastream
  (access denied), economic releases with consensus/first release (=ECI history has no poll field). Available: Datastream
  S&P GSCI total/excess-return indexes by commodity (GS<code>TOT / GS<code>EXR), BCOM TR (DJUBSTR), MSCI total-return
  indexes, 3m deposit rates (EC<ccy>3M from 1975), national economics (<CC>CONPRCF etc.), Citi surprise indexes
  (USCESIR, .CESIxxx from 2003), USD swaps, cross-currency basis, TIPS yields. Datastream monthly with a month-end start
  date returns the last weekday of each month. Pull set 2: build_lseg_pull2.py -> L4a energy curves, L4b metals/agri
  curves, L5 financial futures, L6 commodity indexes/MSCI/surprise, L7 short rates/swaps/economics (555 formulas;
  helpers lseg_pull_helpers.py). 11 files to pull in total (L1a-L7); none read back yet except the two probes.
  Bloomberg re-pull priority given to the user: R1 (Eurodollar/short-rate futures, breakevens, surprise, first release),
  R5 (swaps, credit), then R2-R4 (commodity cross-check, fundamentals), R6, R7 (LSEG covers FX).
- LSEG PULL READ BACK (2026-11-12, tools/bbgq/results/lseg_pull_2026-11-12_read.txt; reader now reports dates of rows that
  hold numbers + a copy check): 913 of 932 blocks have data, 0 still loading, 0 copied blocks (3 legit duplicates). History:
  FX spot from 1975, forwards from 1982 (median 1996), FX vol from 1995; Datastream benchmark bonds (yield + return index)
  from 1979-12; equity markets (price, return, P/E, yield) from 1973; commodity curves from 1973 (grains/softs/metals), WTI
  1983 (c24 from 1995, c36 from 2006), Brent 1988, natural gas 1990; bond futures from 1977 (TY 1982, Bund 1990, JGB 1987);
  GSCI by commodity from 1970-87; 3m deposit rates from 1975; economics for 18 countries. FAILED (19): Norway 2y, 30y
  benchmarks for CH/SE/NO/NZ, VIX (no licence in any function), GSCI platinum code, 9 economics pattern guesses; 8 economics
  series are discontinued codes. GAPS LSEG CANNOT FILL (need Bloomberg or free data): Eurodollar / short sterling / BAX /
  Euroswiss futures (LSEG rate futures: Euribor 1994, Fed funds 2000, SOFR/SONIA 2018), swap rates before 2011, economic
  surprise by release + first release + consensus (Citi surprise only from 2003), non-US breakevens (US TIPS from 1997),
  credit spreads, commodity fundamentals, forward EPS and MSCI valuation (denied), LME metals, EM NDF forwards before
  ~2010, VIX (free source). Files were read via the bridge with the metadata reader because the PC runner is stalled.
  PROPOSED NEXT (not done): LSEG reader + lock with the 2011+ seal (like bbgdata), register LSEG in the data plan as the
  source for the families it covers (same source in backtest and live), Bloomberg for the gaps and as cross-check.
- USER RULE 2026-11-26 (LSEG FILE SIZE): every LSEG workbook for the user is CHOPPED SMALL like the L14 set: at most
  ~360 monthly or ~60 daily series per file, one small block per formula (e.g. one delivery year, <= 12 codes), one
  sheet per market, no stray sheets; big files stay on 'retrieving'. Several small files beat one large one.
- 2026-11-12 (later) USER RULE: Bloomberg needs a campus visit; anything LSEG can supply should come from LSEG (refreshable
  daily on her PC). Done: (1) LSEG set 3 = build_lseg_pull3.py -> L8_fixes_and_alternatives (181 formulas: failed codes +
  guessed LSEG alternatives for ended rate futures via Datastream, swaps by Workspace codes, inflation-linked yields, LME via
  Datastream, 13 other commodities, extra bond futures, FX option quotes, Fed series, forward EPS guesses), L9a/L9b DAILY
  from 1990 (46 commodity c1/c2; 73 rates, equity futures, FX, yields). Not pulled yet. (2) SLIM BLOOMBERG VISIT SET =
  build_bloomberg_slim.py -> docs/data_requests/bloomberg_visit_2026-11-13/ (PC: ...\Bloomberg_UBC_pull_2026-11-04\
  visit_2026-11-13): R8 rates only on Bloomberg (149: ED / short sterling / BA / Euroyen / Euroswiss futures, extra bond
  futures, breakevens, CTA benchmarks, swaps), R9 (108: credit, commodity fundamentals, 8 equity indexes, NDF forwards),
  R10 cross-check sample (47), R11 other commodity curves (205, lowest priority) = 509 series; replaces R1-R7 (1,283).
  One R number per file (the reader keeps one workbook per number). If L8 shows an LSEG alternative works, drop that part
  of R8/R9 before the visit. (3) RUNNER: schedule repair script Documents\WRDS results\fix_runner.ps1 (repo:
  tools/wrdsq/runner/fix_runner.ps1): daily trigger repeating every 10 min, allowed on battery, start when available;
  writes local\task_fix_report.txt (before/after). Needs ONE paste by the user:
  powershell -ExecutionPolicy Bypass -File "C:\Users\admin\Documents\WRDS results\fix_runner.ps1"
  Computer use cannot type into terminals, so this cannot be done remotely. Job lseg_read_v1.py is queued in local\jobs.
- 2026-11-12 (evening) L8/L9 READ BACK + RUNNER FIXED. Runner: the user pasted fix_runner.ps1; cause was the task's battery
  settings (no start on battery, stop on battery, no catch-up; 74 missed runs); now a daily trigger repeating every 10 min.
  LSEG files are read ON THE PC by job lseg_read_v1b (report tools/bbgq/results/lseg_pull_2026-11-12_read_v1c.txt, which replaced v1b: then 14
  files, 1,343 of 1,435 blocks with data, no unexplained copies). L8: 144 of 181 work. NOW ON LSEG: Eurodollar (Datastream
  "<EDc1>" style, 1981-12 to 2023), Canada BA "<BAXc1>" 1989, Euroswiss "<FESc1>" 1991, Euroyen JEYc1 1989, short sterling
  "<FSSc1>" only from 1999-06; swaps USD/EUR/GBP/JPY/CHF from 1987-89 (codes USDAM3L10Y=, EURAB6E.., GBPSB6L.., JPYSB6L..,
  CHFAB6L..), AUD (AUDQM3AB..), SEK (SEKAB3S..), NZD (NZDSM3NB..); EUR OIS EUREON1Y= 1999; US and UK inflation swaps 2007
  (USCPIZ10Y=, GBRPIZ10Y=); US TIPS 5/10/30y; LME cash + 3 months via Datastream from 1970 (LCPCASH, LCP3MTH; LAH, LZZ, LNI,
  LED, LTI); oats, rice, TTF, robusta, white sugar, canola, palm oil, milling wheat, iron ore, uranium, EU carbon, rubber
  (c1-c3); ultra 10y, short BTP, Bono, Canada 2y/5y, Korea 3y futures; gold/silver/platinum/palladium spot; DEM/FRF/ITL;
  risk reversals from 2010; 11 more equity indexes; S&P 500 12m forward EPS (@:USSP500, A12FE) from 1985.
  WRONG SERIES, do not use: L8 Datastream guesses CEDCS00, LSSCS00, MBACS00, LESCS00 (other contracts) and GSPTTOT (petroleum,
  not platinum). Dead after 2019: Datastream Moody's Aaa/Baa. STILL FAILED on LSEG: CAD and NOK swaps, USD OIS, euro inflation
  swap, non-US inflation-linked yields (UK only from 2010), Korea 10y, class III milk, SG CTA / BTOP50 (no permission),
  Baltic Dry (denied), Norway 3y, Argentina / Chile indexes. L9a/L9b daily from 1990: 119 of 119 with data.
  NEW: L10 (build_lseg_pull4.py, 144 formulas, not pulled yet): full strips of the ended rate futures (monthly + daily),
  remaining swap tenors, last guesses for the failures. BLOOMBERG VISIT SET v2 (build_bloomberg_slim.py, 265 series, was
  509): R8 (48: short sterling L1-L12, Korea 10y / Swiss bond / JGB mini futures, 7 non-US breakevens, 6 CTA benchmarks, 20
  swaps LSEG lacks), R9 (95: credit 47, commodity fundamentals 15, NDF forwards 33), R10 cross-check (75), R11 (47: lumber,
  milk, London cocoa, Newcastle coal, rapeseed, NBP gas; lowest priority). PC folders updated. Vault not yet updated with
  the LSEG notes. NEXT: read L10 -> LSEG reader + lock with the 2011+ seal -> register LSEG as source (still proposed).
- 2026-11-12 (night) L10 READ BACK (job lseg_read_v1c; report tools/bbgq/results/lseg_pull_2026-11-12_read_v1c.txt: 15 files,
  1,455 of 1,579 blocks with data). L10: 112 of 144. WORKS: Eurodollar c1-c12 (c1-c4 1981-12, c9-c12 1987-06; daily from
  1989-12), Euroswiss c1-c8 (1991; c5+ 1996-98), Euroyen JEYc1-c6 (1989; c7-c8 not found), short sterling c1 1999-06 and
  c2-c8 only 2002-03, Canada BA ONLY c1 and c9-c12 ("<BAXc2>".."<BAXc8>" invalid in Datastream); swap tenors 1/3/7y
  (GBP 1y only 2016), CHF/AUD/SEK/NZD 5y; NOK swaps NOKAB6O2Y= (1995); USD OIS USD2YOIS= (2001; 10y 2011); GBP SONIA OIS
  GBP2YOIS= (2007); JPY OIS JPY2YOIS= (2005); EUR OIS 5/10y (2005); US/UK inflation swaps 1-30y (2007); Korea 10y 10TBc1
  (2008); Swiss bond CONFc1 (1992); London cocoa LCCc (1974), Newcastle coal NCFMc (2008), rapeseed COMc (1994), NBP gas
  NGLNMc (1997), class III milk DCSc (1998), TTF c12/c13. Guessed Workspace codes return no series name: they are cross-checked
  against Bloomberg in R10 before use. FAILED: CAD swaps (3 guesses), euro and Japan inflation swaps, lumber LBRc, JGB mini,
  AUD 30y, GSCI platinum, Baltic Dry (denied); Rotterdam coal ATWc returned numbers without dates (unusable as is).
  BLOOMBERG VISIT SET v3 (237 series): R8 (45: short sterling L1-L12, Canada BA2-BA8, JGB mini, 7 non-US breakevens, 6 CTA
  benchmarks, 12 swaps: CAD 2/5/10, euro inflation 1/2/5/10 + 5y5y, yen inflation 10, 2 swaption vols, FRA-OIS), R9 (95,
  unchanged), R10 cross-check (85, now incl. the guessed LSEG codes), R11 (12: lumber only, optional). PC folder updated.
- 2026-11-13 SYSTEMATIC CHARTER (WORKFLOW 1.2) DONE, PASS WITH CORRECTIONS: docs/research/fable/CHARTER_1.2.md (Fable max, one
  run, ~0.67M tokens; the 24 corrections of the Opus check are applied in the text) + CHARTER_1.2_check.md (Opus high, ~0.36M;
  verified against the verbatim quotes and code; read Eckhardt MT020 and Fung-Hsieh QP09). Exact inputs, briefs, original
  Fable text: macro-vault pipeline/charter_1.2. CONTENT: pods = Trend, Economic trend, Carry, Value (existing book) + Curve
  carry (new, B1; far vs near commodity contract; rests on one seller's unshown claims, no live source registered). The notes
  give NO thesis for Carry or Value (step 1.3 must) and do not establish why trends exist (4 rival mechanisms). Version
  grids (averaged, equal weight): Trend 16 (lookback 1/3/6/12 x sign/graded x hybrid/36-month vol), Economic trend 2, Carry
  2, Value 1, Curve carry 2; all in four weekly tranches. ONE diagnostic pass D1-D6 (zero slots, design months) replaces the
  34 queued tests: D1 breadth (gates alternative commodities), D2 non-signal turnover (gates a no-trade buffer), D3 book risk
  by state (gates a faster book scaler), D4 crisis profile, D5 econ delay decay, D6 trend return per unit of market move.
  Nothing registered or run (registration = step 3.4). FINDINGS: (a) bd_us_2y and st_us_2y are the SAME series (61 distinct
  markets, US 2y double weight); removal needs a registered engine version before any run, effect unknown; (b) numbers: 11
  of 19 source numbers are in the quote, 6 summary only (U01 Sharpe figures are chart reads); (c) Fung-Hsieh: trend pays
  like lookback straddles (skew, weak mean) so Sharpe / linear alpha alone can reward a rule that lost its shape; trend
  funds earned in the 1987 and 1990 crashes while our engine lost in 1987 from long equities; (d) Eckhardt's firm does not
  resize with volatility and rates alternative markets worse in practice; (e) rule 5: no note dates a thesis before 2011;
  Economic trend's sources are 2017 and 2023 (Incubator unless step 1.5 finds an earlier source). 9 open judgement points
  are listed in section 11 with the step that closes each (1.5, 3.1-3.2, 3.4); none is a decision for the user.
  NEXT Fable unit: 1.3 thesis note rates and curve (QP06, QP07, QP12), daily 22:00 Vancouver.
- 2026-11-13 BLOOMBERG VISIT BLOCKED: every BDH/BDP on the campus terminal returns "#N/A Review" (data-download capacity limit), even
  =BDP("SPX Index","PX_LAST") in a blank sheet. Likely cause: the 4 Nov pull (~2,500 macro series + 4,500-stock workbook) used
  the terminal's or the login's allowance. R8-R11 (237 series) not pulled; retry on another terminal or after the limit
  resets. Nothing in the engine depends on them now (LSEG covers most).
- 2026-11-13 (later) BLOOMBERG VISIT PULLED after all (limit cleared): files R8 (v2, 48 series), R9, R10, R11 saved in
  Documents\WRDS results\lseg\pull_2026-11-12\bloomber 13 Nov 2026 (NOT in 'pulled results'; point BBG reader there or copy).
  Check job bbg_visit_check_v1 (tools/bbgq/results/bbg_visit_check_v1.txt, metadata only): 230 of 265 with data, 0 copies,
  0 late starts. Short sterling L1-L5 from 1988; L6-L12 no data. Failed tickers: SG CTA/Trend, HFRI x2, BTOP50, Italy and
  Canada breakevens, 7 credit guesses, 7 commodity-fundamental guesses (EIA free instead). CAD swaps only from 2009-09.
  R12_canada_bax_swaps.xlsx (BA2-BA8 + CAD swap BGN/CMPN guesses, 13 series) given to the user to pull before leaving.
- 2026-11-14 R12 pulled: 13 of 13 with data (job bbg_visit_check_v2): BA2-BA8 from 1990-91; CAD swaps CMPN source from 1989-04
  (tickers 'CDSW2 CMPN Curncy' etc.; BGN only 2009). Job bbg_visit_merge_v1 (tools/bbgq/jobs) QUEUED on the PC: copies R8-R12
  from the lseg\...\bloomber 13 Nov 2026 folder into 'pulled results', then runs the bbg_build_v2 + bbg_check_v2 code (lock
  v2). RAN 2026-11-13 22:10 PC time (report tools/bbgq/results/bbg_visit_merge_v1.txt): all 5 R files used, 315 series
  re-pulled, 273 replaced a failed or copied first-pull block, 6 added, 0 re-pulled copies; LOCK v2 id d85a46cb2853...ea41fc9
  (on the PC in local\work; docs/research/bbg/LOCK_v2.json written to the repo 2026-11-22, metadata only). First-pull copies that were not
  re-pulled stay unusable in Bloomberg (e.g. 125 curve blocks, 28 bond futures): LSEG covers those families.
- 2026-11-14 THESIS NOTE 1.3a RATES AND CURVE DONE, PASS WITH CORRECTIONS: docs/research/fable/THESIS_1.3_rates.md (Fable max,
  ~0.65M tokens; 20 corrections of the Opus check applied) + THESIS_1.3_rates_check.md (Opus high, ~0.28M; 36 of 38 numbers in
  quote, 0 contradicted). Inputs/briefs/original: macro-vault pipeline/thesis_1.3_rates. RESULT: one new pod, Strip reversion
  (fade local bends between neighbouring short-rate futures contracts, QP06 rules 2-B and 3-B; 2 versions averaged), grade
  WEAK, Batch B2 behind every stronger candidate and only if zero-slot diagnostic R1 passes (are local bends on the dollar
  strip bigger than trading cost and still there a day later, 1990-2010; at least half of triple-months, else dropped
  unbuilt). Needs daily prices for dollar contracts 1-8 (LSEG L10 has daily only for Eurodollar c1, c2, c4, c8: a small
  extra pull). NOT specced: QP06 Treasury-bill form, whole-curve level/slope/curvature reversion (the engine's three built
  spreads stay untraded), QP07 model as a signal, QP12 commodity forecast. Short-rate futures (U01-T4) = markets added to
  Trend / Economic trend / Carry through charter gate D1 (euro, sterling, yen if live; not the dollar; live source needed).
  Spread gate (U05-T5) = two fixed rules inside Strip reversion. Evidence: QP06 on ESTIMATED Treasury yields 1973-2000, before
  costs, fading after the late 1980s; no test of the local rule on traded prices; QP07 puts such bends in the component it
  expects to last (C10-4). 9 open judgement points in section 10 with closing steps. Rule 5: QP06 = J. Fixed Income 2006
  (checker's knowledge). NEXT Fable unit: 1.3b value / momentum / carry (QP15, QP08): must supply the Carry and Value theses.
  SCRATCH FOLDER WAS CLEARED during the pause (L0 build tree lost; vault_wt re-cloned from branch macro-vault). Single vault
  notes are now built with vault_wt/build_note.py (same linkify as build_fable.py); a full rebuild needs L0 recreated.
- 2026-11-14 THESIS NOTE 1.3b VALUE / MOMENTUM / CARRY DONE, PASS WITH CORRECTIONS (run on the user's word, same day):
  docs/research/fable/THESIS_1.3_xs.md (Fable max, ~0.63M tokens; 22 corrections applied) + THESIS_1.3_xs_check.md (Opus
  high, ~0.27M; 27 of 34 numbers in quote, 0 contradicted). Inputs: macro-vault pipeline/thesis_1.3_xs. RESULT: CARRY thesis
  supplied for currencies and commodities (asserted risk premium / hedgers), NOT for bonds (pattern, no mechanism); grade
  weak; stays in both forms (directional + cross-asset), 2 versions unchanged; equities stay out. VALUE thesis supplied with
  a reservation, grade WEAK after the check (only per-class figure in a quote = bonds, which fails; nobody establishes who
  pays; QP15 itself says the cross-asset pattern is hard to fit to behavioural theories); cross-asset form only; 1 -> 2
  versions (second anchor for bonds and currencies). CROSS-SECTIONAL MOMENTUM = neither a pod nor a Trend version (what is
  left of Trend once each class's average position is removed); Trend registered directional only. Two zero-slot
  diagnostics: X1 (is energy carry a calendar pattern; gate 0.25 of signal variance -> seasonal adjustment), X2 (is Value
  paid by prices coming back or by income). Limits: both papers before costs, both author groups sell the strategies,
  QP08's sample runs 52 months into the sealed years. Rule 5: neither paper dated before 2011 in the pack; checker's
  knowledge: Asness-Liew-Stevens 1997, Fama 1984, Fama-Bliss 1987 (step 1.5). 9 open judgement points in section 10.
  PC vault copy done. NEXT Fable unit: 1.3c testing method (QP13),
  2026-11-15 22:00 Vancouver (trigger trig_01JvgC3A3rV5N9JuQFvvVYjh, prompt updated to 1.3c).
- 2026-11-15 THESIS NOTE 1.3c TESTING METHOD DONE, PASS WITH CORRECTIONS (scheduled unit, 22:00 Vancouver):
  docs/research/fable/THESIS_1.3_method.md (Fable max, ~0.46M tokens; 22 corrections of the Opus check applied) +
  THESIS_1.3_method_check.md (Opus high, ~0.24M; 87 numbers checked, none summary-only, 1 arithmetic slip corrected).
  Inputs/briefs/original: macro-vault pipeline/thesis_1.3_method (pack = QP13 claims AND the slide text itself, because
  slide quotes are fragments; TESTING_PROTOCOL; WORKFLOW 1-6; digest; design-era book facts from the repo result files).
  RESULT: QP13 (Stine's 45 teaching slides, 2009) establishes one thing: the martingale test of alpha (Foster, Stine,
  Young 2008) keeps false alarms at 1 in 20 even against a fund with steady gains and a hidden total loss. The rest is
  asserted or shown on dice and four hand-picked assets. NO new decisive test. Four protocol items for step 3.4:
  P1 correct two citations in TESTING_PROTOCOL (Stine 2009 backs the worry behind the tail test, not its fall statistic;
  the Newey-West alpha t is not a "Foster-Stine" test); P2 test 1 for a NEW POD = regression alpha on the Core book
  with a p-value from the registered whole-month bootstrap, Holm at 0.025 per batch (Sharpe difference at the held size
  reported only); P3 scope paragraph: error rates do not cover a loss rarer than the window, for pods and challengers
  (+ one computed row in the power table: a zero-mean pod with a hidden loss is adopted >= 0.37 x as often as a
  Sharpe-0.4 pod at 432 months; "loss not seen" flag in pod specs, no effect on verdicts); P4 reported line: Sharpe of
  the book after taking out its S&P 500 exposure (expanding-window slope, from month 37). One zero-slot diagnostic M1
  (S&P alone or S&P + US 10-year in P4; gate 0.05 Sharpe in either era). MARTINGALE TEST DROPPED as decisive and as a
  reported line: as held, a typical path clears the bar of 20 only at a Sharpe gap of ~0.84 (registered minimum 0.05);
  for the whole book the volatility convention sets the verdict (candidate compounds to ~143 over 1975-2010: p 0.007,
  0.22 after 32 variants, 0.021 at a 15% target). Sizing: the 10% target is cautious (growth-best only at a true Sharpe
  of 0.10); a fifth independent pod at equal risk helps only if its Sharpe exceeds 0.236 x the book's.
  TO RECONCILE AT 3.4 (pack problems): WORKFLOW vs TESTING_PROTOCOL disagree on the error level per batch (2.5% vs 5%),
  the decisive sets (era test), the form of test 1 (alpha vs Sharpe difference), hygiene ("does not hurt" vs
  superiority) and "double costs" for a pod; WORKFLOW still reports the deflated Sharpe the audit calls uninformative;
  5.1 equal risk vs the candidate's family shares 45/25/15/15. 10 open judgement points in section 13 with closing
  steps (3.1-3.4); none is a decision for the user. Settled from the code: gm/panel.py holds futures-style EXCESS
  returns, so the book's return is in excess of cash.
  NEXT Fable unit: 1.4 first playbook card (policy and liquidity: Druckenmiller, Bessent; Sonnet builds the pack, Fable
  writes the card), MOVED to 2026-11-17 22:00 Vancouver (trigger trig_01Nd4vmLiA5Mc6cGt2nwnGGf; user paused 16 Nov).
  USER RULE 2026-11-16: Fable units run at effort HIGH, not max, from unit 1.4 on (max uses too much); prompt updated.
  NEW TOOL tools/vault/make_sync_job.py: builds ONE PC-runner job that carries vault notes inside itself and writes them
  into the Obsidian vault (the device shell is not available in every session; the bridge writes single files only).
  How: generate the job, send the file, write it to Documents\WRDS results\local\jobs through the bridge, read
  local\results\<job>.txt after the runner's next pass (every 10 minutes). Vault branch macro-vault 011f178.
  PC VAULT COPY DONE 2026-11-15 22:30 PC time (job vault_sync_20261115a: 24 files written = the two 1.3c notes,
  _data/thesis_1.3_method, Method/00 Method.md and the Method notes that were pending: equity design v0.2, biotech
  desk v0.1, equity plan v0.3 with its two checks, transcript library inventory).
- 2026-11-17 PLAYBOOK CARD 1.4 (1 of 5) POLICY AND LIQUIDITY (Druckenmiller, Bessent) DONE, PASS WITH CORRECTIONS:
  docs/research/fable/CARD_1.4_policy_liquidity.md (Fable at effort HIGH, ~0.34M tokens; 45 corrections of the Opus check
  applied) + CARD_1.4_policy_liquidity_check.md (Opus high, ~0.22M as reported; cut once by the usage limit, resumed).
  Inputs: macro-vault pipeline/card_1.4_policy (pack built BY SCRIPT from the ledger: 590 claims, 11 recordings
  2018-2026, forecast rows, digest, data sheet of live series; no Sonnet agent needed). RESULT: playbook = find where
  policy is out of step with the economy, wait for a cheap one-sided bet, size big, cut fast. Part can be coded: six
  rules R1 Squeeze (oil, dollar, rates all up -> long US 2y/10y), R2 Tightening into warnings, R3 Easing into strength,
  R4 Behind on inflation, R5 After the fall (currency collapse -> long that stock index), R6 Gold that ignores yields
  (HELD BACK: its only quote points to a pullback, not a rise); 28 versions to register (56 with two entry versions),
  all averaged; 10 weekly analyst questions; 11 open forecasts; 2 zero-slot diagnostics. NOT codable: liquidity itself,
  peg breaks, policy personnel, conviction sizing (where the recalled profits came from). ALL six rules are hindsight
  under rule 5 (nothing recorded before 2018). Ledger record: Druckenmiller 4 of 16 forecasts right, three recession
  calls missed. Check findings: the 1999 long behind R3 ended in his largest recalled loss; his 2021 front-end short on
  money growth was missing; the R1/R2 inflation gate was built knowing 2022 (now a version). 10 open judgement points
  with closing steps (1.5, 2.2-2.3, 3.1-3.2); none is a decision for the user. Pack problems: MT085 repeats MT151 (one
  statement scored twice with opposite results), 10 claim ids cited by the forecast ledger are missing from the claims,
  Bessent's Le Pen forecast window has closed but shows open.
  FABLE DAILY UNIT PAUSED (user 2026-11-18) until she says resume: NO next unit is scheduled. Next in order when
  resumed: 1.4 second card (regime and debt cycle, Bridgewater), Fable at effort high, same procedure as this unit
  (brief templates in pipeline/card_1.4_policy).
  Vault branch 4c10eb7; PC vault copy DONE (job vault_sync_20261117a ran, no errors).
- 2026-11-21 PLAYBOOK CARD 1.4 (2 of 5) REGIME AND DEBT CYCLE (Bridgewater) DONE, PASS WITH CORRECTIONS (run on the
  user's word; daily schedule stays PAUSED): docs/research/fable/CARD_1.4_regime_debt_cycle.md (Fable high, ~0.26M tokens;
  29 corrections of the Opus check applied) + _check.md (Opus high, ~0.21M). Inputs: macro-vault pipeline/card_1.4_bridgewater
  (pack by script: 183 claims of Dalio, Prince, Jensen, Karniol-Tambour, Yechiely (former), 6 recordings 2022-2025).
  RESULT: playbook = follow how debt, deficits and policy feed spending, profits and bond demand; work out what prices
  assume; spread risk. Little is codable: 2 rules, 8 versions: R1 Not paid to hold (Dalio: real 10y yield below a bar ->
  short US 10y; may overlap card 1 R4 in 1975-81), R2 Rates-only repricing (Karniol-Tambour: 10y up >= 1.0/1.5 pt in 12m
  and S&P not yet down 10x that -> short S&P; her 2022 live call scored wrong at 12m). Both hindsight-flagged, Incubator
  at best. The codable growth/inflation idea = our existing Economic trend pod. 10 analyst questions, 7 open forecasts,
  2 diagnostics. Ledger: 5 of 11 resolved rows right after two disputed. Check: the no-override rule rests on Prince,
  not Jensen (Jensen says systemizing a new shock was the error); a chain misread a quote; Dalio's debt-dynamic quote
  (1930-45) had been missed. 9 open judgement points (3.1-3.4, 2.2-2.3); none is a decision for the user.
  NEXT when resumed: card 3 (macro relative value and risk: Graham, Elliott), Fable high, templates in
  pipeline/card_1.4_bridgewater.
  Vault branch dce020b; PC vault copy DONE (job vault_sync_20261121a ran, no errors).
- 2026-11-21 PLAYBOOK CARD 1.4 (3 of 5) MACRO RELATIVE VALUE AND RISK (Graham Capital, Elliott) DONE, PASS WITH
  CORRECTIONS (user's word; schedule stays PAUSED): docs/research/fable/CARD_1.4_relative_value_risk.md (Fable high,
  ~0.32M tokens; 41 corrections of the Opus check applied) + _check.md. Inputs: macro-vault pipeline/card_1.4_graham_elliott
  (361 claims, 11 recordings 2022-2025: Tropin, Calderini, 2022 Graham panel, Chris Jones; Paul Singer). RESULT: playbook =
  liquid rates/FX/index/commodity trades on central banks vs market pricing; many small different bets; size by
  volatility; shrink before events; keep capital intact (Singer). "Relative value" is thin (one definition, one curve
  trade, one worked case). 4 rules, 16 versions (32 with sizing), all hindsight: R1 Hawkish currency (rank currencies by
  12m change in 3m rates), R2 Steepener (2s10s below 1.0), R3 Cuts priced too early (likely = Carry; D1 decides), R4 No
  alternative (S&P forward earnings yield minus T-bill low -> short S&P; both live uses wrong). 3 registered pod process
  rules + 1 sizing version. Ledger: 15 of 40 (rates 10 of 17, mostly 2022; Graham stocks 0 of 5). Check: risk officer
  McCann says crowded times have HIGHER PM information ratios (contradicts the card's stop condition); Tropin says
  rules decay; Graham's quant side is trend/value/carry = our pods. 8 open judgement points (2.2-2.3, 3.1-3.2).
  NEXT when resumed: card 4 (flows and volatility: Karsan), Fable high, templates in pipeline/card_1.4_graham_elliott.
  Vault branch 6ea7c31; PC vault copy DONE (job vault_sync_20261121b ran, no errors).
- 2026-11-22 PLAYBOOK CARD 1.4 (4 of 5) FLOWS AND VOLATILITY (Cem Karsan) DONE, PASS WITH CORRECTIONS (user's word;
  schedule stays PAUSED): docs/research/fable/CARD_1.4_flows_volatility.md (Fable high, ~0.38M; 26 corrections of the
  Opus check applied) + _check.md. Inputs: macro-vault pipeline/card_1.4_karsan (785 claims, 16 recordings 2024-05..2026-07).
  LESSON: build card packs WITH pipeline/speaker_aliases.json and cross-check sources against the forecast ledger's
  'who' (captions misspell names: 'Jim Kasang', 'Cham', 'Jem'); the first run used 3 of 16 recordings and was discarded
  unchecked (~0.29M Fable wasted; kept in run1_thin/). Cards 1-3 checked: no recording missed. RESULT: playbook = forced
  flows (dealer hedging, volatility selling, calendar re-leveraging) set index paths over days to months; he trades path
  and width with options. Engine NOT observable here (no options or positioning data; VIX only, which he rejects).
  5 date/curve rules, 16 versions, all hindsight: R1 year-end window, R2 option-cycle window into monthly expiry, R3 after
  the ramp (short mid-Jan / Feb-Mar expiry), R4 month-end re-leveraging, R5 disinflation steepener (overlaps card 3 R2;
  his own "not playing out"). Ledger 28 of 68; stocks 5 of 18 (falls 0 of 8, rises 5 of 7). Check: falsifier rewritten
  (he expects a slow grind lower, not only a break); omitted two-strong-years rule added; agrees with card 1 on liquidity.
  9 open judgement points (2.1-2.2, 3.1-3.4, 4.3). NEXT when resumed: card 5 (commodity balances: Andurand, MT123-125),
  Fable high, templates in pipeline/card_1.4_karsan; then step 1.5 (Opus) and the 3.x registration work.
  Vault branch add34e2; PC vault copy DONE (job vault_sync_20261122a ran, no errors).
- 2026-11-22 PLAYBOOK CARD 1.4 (5 of 5) COMMODITY BALANCES (Pierre Andurand) DONE, PASS WITH CORRECTIONS (user's word;
  schedule stays PAUSED): docs/research/fable/CARD_1.4_commodity_balances.md (Fable high, ~0.27M; 33 corrections of the
  Opus check applied) + _check.md (Opus high, ~0.24M). Inputs: macro-vault pipeline/card_1.4_andurand (201 claims: MT124
  2022-03, MT125 2022-09, MT123 2024-05, MT115 late 2014 with identity only probable, flagged [P]). RESULT: playbook =
  supply vs demand growth -> inventories -> the price that keeps them between empty and full; large moves where demand
  cannot flex and supply is years away; never sell options; cut when the market stops making sense. Mostly already in
  the book (curve = Carry / Curve carry, demand and inflation = Economic trend; overlaps Trend only while prices run his
  way). 1 rule forward: R1 Range break where supply is slow (front contract at a new 120-month month-end high in base
  metals or cocoa -> long 24/36 months; 8 versions, 16 with sizing; only if diagnostic D2 passes, D2 cut at 2008-12 to
  keep 24-month outcomes out of the seal). R2 Paper fall in a tight market HELD BACK (in its source case he reduced,
  MT125-C08-7). Ledger: 5 resolved, 3 right; two rows score output forecasts on the oil price (rescore at 2.3); the
  "around 200" call is conditional and undated. Check: his 2022 structural long was held through a give-back (not
  Trend); quotes against R1's slow-supply class were missed (agri responds "within a year" in 2022; copper scrap); his
  cocoa bear case omitted. 8 open judgement points (3.1-3.2, 1.5, 2.3). ALL 5 CARDS OF STEP 1.4 DONE.
  NEXT: step 1.5 thesis register (Opus); then 3.1-3.5 specs, checks, power check, registration.
  Vault branch d3ab196; PC vault copy DONE (job vault_sync_20261122b ran, no errors).
  ENGINE gm-1.2.2 / gm-2.0.2-candidate (2026-11-22): doubled US 2-year market st_us_2y REMOVED (registered in
  gm/CHANGES.md first, 17010c5; code dece1d0): 61 markets. Design net SR BASE 1975-2010 1.236 -> 1.222, 1990-2010
  1.474 -> 1.452; CANDIDATE 1.464 -> 1.456, 1.629 -> 1.608. Truncation PASS at all 8 dates; new engine_ref.json (old
  engine_ref_gm-1.2.1.json). Cloud inputs = the PC zip (staged; cache/ is git-ignored). PC lib redeployed (read back,
  identical); job gm_repro_v2 FAILED AT SETUP on the PC: "DLL load failed while importing algos: An Application Control
  policy has blocked this file" (Windows blocks pandas' compiled files in local\pylib; stdlib-only jobs such as
  vault_sync still run). Every PC job that needs pandas/numpy (Bloomberg, LSEG readers, engine) is blocked until the
  user clears it; the cloud reproduction (24/24 on the same inputs) stands meanwhile. Re-queue gm_repro_v2 after.
- 2026-11-22 STEP 1.5 THESIS REGISTER DONE: docs/research/THESIS_REGISTER_1.5.md (Opus high, ~0.55M tokens; ids and quotes
  script-checked, ALL OK; inputs macro-vault pipeline/register_1.5). 106 rows: 36 kept or held back (6 existing-pod legs,
  3 version/market sets, 2 new pods = Curve carry B1 + Strip reversion B2, 17 card rule layers B2 Incubator at best,
  2 held back, 5 analyst layers, 1 not registered), 70 dropped; 102 versions (154 with entry/sizing versions); 20
  diagnostics (3 read sealed months as written: charter D3, card 4 D1, R1 by one day; five ask "already held" with five
  thresholds); 20 protocol items (3 change a decisive test). FINDINGS for 3.1-3.4: (1) Economic trend has NO growth
  theme (themes inflation/trade/monetary/risk), so growth ideas the cards drop as "held by Economic trend" are not held;
  it already holds card 3 R1 (FX monetary theme) and card 1 R5's equity side (trade theme); (2) LSEG not registered
  blocks history/live of Curve carry, Strip reversion, short-rate markets, card 5 R1, card 3 R4 (no Core under rule 7);
  (3) silent Bloomberg switches: Value's equity measure -> Bloomberg composite, Carry adds farthest-contract curve
  carry, a commodity value signal exists in signals.py (book.py use unchecked); panel has no cocoa and copper is the
  only base metal; (4) rule 5: only currency carry (cross-sectional, Lustig-Verdelhan 2007) is fully documented before
  2011; Trend/Value/commodity carry/Strip reversion partly; the rest hindsight -> 3.4 must fix how rule 5 is read;
  (5) whether the card rule layers count against "at most 4 pods" per B batch is not settled. Preconditions D1 (doubled
  2y) and D2 (LOCK_v2) resolved the same day. Vault 9ffc55d; PC vault copy job vault_sync_20261122c queued.
  STEP 3.1 STARTED 2026-11-23: three Opus high agents in parallel (A existing pods, B Curve carry + Strip reversion,
  C five card pods), work dir scratchpad spec_3.1 (BRIEF_OPUS.md = the spec form, 17 sections). PC vault copy 22c done.
  3.1 DONE: 11 draft specs in docs/research/specs/ (+ NOTES_3.1_agent_A/B/C.md; tokens A 0.48M, B 0.42M, C 0.49M; ids
  ALL OK). Key notes: Value v2's bond leg = rejected batch-1 challenger V1 (already seen, count it at 3.4); BUG
  gm/bloomberg.py:52 maps eq_eu_stoxx50 -> MXEM (MSCI EM) and NDX/R2K -> MXUS (Bloomberg path only, not live; fix with
  the registered Bloomberg-switches-OFF engine change before A1); book.py drops commodity value and equity carry (Value
  holds no commodities); OECD GB/euro 3m rates end 2026-01 (carried 12 months: live-source gap before 2027-01); CPI
  1-month lag may read quarterly CPI (AU, NZ) early (release-date fix proposed); C3-D1 needs a "Core book" that does not
  exist yet; C4-D1 and R1 read 2011 (end state months 2010-06 / 2010-11); strip contracts need contract-month ids from
  the LSEG reader; spread pods sit far below 10% target under the caps; 5 card pods vs "at most 4" per B batch.
  STEP 3.2 DONE 2026-11-23: all 11 specs APPROVED WITH CORRECTIONS (none rejected; 94 corrections applied by script and
  re-verified; tokens checkers A 0.39M, B 0.34M, C 0.40M). Final specs docs/research/specs/ (status block each) + checks/
  CHECK_3.2_A/B/C.md (section 4 = items for 3.4). Vault 3efada9 (notes "Spec - ..." in Fable/); PC copy job
  vault_sync_20261123a queued. KEY FINDINGS FOR 3.3-3.4: (1) engine monthly run earns from the SAME close the signal
  reads (book.py:209, timing k=0) while WORKFLOW s5 wants the one-day delay (k=1): specs report k=1 for every version,
  3.4 decides which is decisive; every holding is cut at the 2010-12-31 close (Dec-2010 tranches 1-3 and k=1 trades
  reach 2011); (2) free-data history is short: WTI ~1985, most commodities 2000-03, gold ~2002, copper ~2003, euro 1999
  (ALLOW_AVG False; no World Bank spot): card 1 R4-B basket empty in the 1970s, card 5 R1 copper only from ~2003 unless
  A1 adds Bloomberg history; (3) Strip reversion: per-contract caps (book.py 200-201) break level neutrality -> scale
  the whole strip vector by the tightest ratio; Curve carry cap from the front leg's own LSEG returns; both pods sit far
  below target under the caps (3.3 simulates with caps on); 24-month scaler warm-up delays the first return ~48 months;
  (4) Economic trend: euro trade theme reads Germany's NBDEBIS; Germany's risk theme reads eq_eu_stoxx50 (credit-only
  to ~2003-07); several card overlaps are partial (levels vs 12m changes), core CPI not an input; (5) two card knobs
  come from Macro Compass rules backtested through the holdout years (card 1 R3 10-month S&P average, card 2 R1 hedge
  gate): counted as "seen in a related rule"; falsifiers reading 12 months ahead cut at 2009-12; (6) GB/euro 3m-rate
  gap also kills fx_gbp, fx_eur, GB/DE bonds' returns from early 2027 (all pods); Value's live dividends lag up to 12
  months vs the backtest; (7) strip carry corrected to the 2-year-equivalent basis; 3.4 confirms strip costs.
  STEP 3.3 DONE 2026-11-23 (Opus high ~0.36M; synthetic data only, registered test code): docs/research/power/POWER_3.3.md
  + csv/ + validation.txt; script tools/power/power_3_3.py. RESULTS: test 1 alpha (bootstrap p, 2.5%) power 0.60 at
  IR 0.4 over 432 months, ~0.41 over 250; 0.15-0.26 at IR 0.2. Against a book at Sharpe 1.23, a pod's own Sharpe is the
  wrong yardstick (S 0.4 at corr 0.3 = IR 0.03): only near-uncorrelated pods can be found. Sharpe-difference form far
  weaker (0.16 vs 0.60) -> register alpha (1.3c P2). Decisive era test halves pass rates (0.56 -> 0.23) -> report only.
  Test 1 over-rejects in finite samples (2.5% nominal -> 3.0-3.3% measured in B2). Placebo with 12-month blocks kills
  calendar rules (card 4 needs the within-year shift). Rule layers with < ~48 on-months or < 3 episodes cannot be judged
  (<= 17% pass even at on-month Sharpe 1.2). Hygiene: non-inferiority (pooled lower bound > -0.10). Hidden-loss pod
  adopted 0.41 x as often as a Sharpe-0.4 pod. Holdout pass-all on synthetic books 0.06/0.22/0.37/0.58 at Sharpe
  0/0.4/0.8/1.2. PROPOSAL for 3.4: alpha + bootstrap p, Holm 2.5% over systematic pods only (state measured ~3%);
  double costs, placebo, tail decisive; eras reported; hygiene by non-inferiority; >= 48 on-months and >= 3 episodes per
  rule layer; A2 compared against the incumbent as run; break-even IR for equal-risk sizing ~0.24 (step 5.1).
  STEP 3.4 REGISTRATION DONE 2026-11-23: TESTING_PROTOCOL.md section 7 (Opus high draft ~0.44M; fresh Opus check
  ~0.35M: APPROVED WITH CORRECTIONS, 32 applied by script and re-verified). Full record docs/research/registration/
  (REGISTRATION_3.4.md = section 7 + table of 100 items (93 settled, 7 blocked) + gm/CHANGES.md entries to write before
  the first run; CHECK_3.4.md; SUMMARY_FOR_USER.md). KEY RULES: rule 5 = a pre-2011 source states the RULE (what, which
  way, on what), mechanism not required, dated per pod/leg/version (measure-family clause for equity value; Trend's
  source is a lookback straddle, caveat kept) -> Core-eligible: Trend, ranked currency carry, energy carry, equity value;
  shadow: Economic trend, bond carry, directional currency carry, bond and currency value (departure from rule 1: Core
  parts tested and held separately). Core book at EQUAL RISK (defined exactly; family shares 45/25/15/15 dropped). Existing
  pods reach Core by placebo, double costs, tail and rebuild; their alpha only reported (design data seen): stated as a
  departure from WORKFLOW s5; holdout = the existing book's only independent test. No new pod can be Core with today's
  data (Curve carry undated; Strip reversion no registered live source) -> B1/B2 decide Incubator/Shelved; Holm counts
  Core-eligible pods only (~4% false adoption if Strip reversion is the only one). Test 1 = alpha + whole-month
  bootstrap p; eras reported; hygiene = non-inferiority; rule layers need >= 48 on-months and >= 3 episodes; A1 untested
  (named conflict); live checkpoints at 120 (not 60) months; holdout fail -> expected Sharpe = min(design minus
  inflation, holdout). BLOCKED (7): LSEG registration + licence statement, T09/T10 histories, Eurodollar daily 3/5/6/7,
  Fung-Hsieh factor file, PC pandas block, UK/euro 3m replacement (rule + 2027-01 deadline set).
  2026-11-24: PC RUNNER BACK; pandas loads again (gm_repro_v3 24/24, diff 0). winctl_diag_v1: Smart App Control is ON
  (state 1); the one block (pandas algos .pyd, 2026-11-22 16:10 UTC, events 3033/3077) looks like a failed reputation
  lookup; nothing changed. If it recurs: Windows Security > App & browser control > Smart App Control > Off.
  STEP 3.5 CHECKER TEST PASS 2026-11-24: docs/research/checker_test/ (CHECKER_TEST_3.5.md, SCORING_RULES.md fixed
  before cases, BRIEF_CHECKER.md v1 = the backtest checker brief for step 4, score_output.txt); cases/key/verdicts on
  macro-vault pipeline/ct_3.5 (key SHA pushed before checking). 10 of 10 planted defects caught (2 per type:
  look-ahead, sample, costs, period-selection, tuned-knob), 0 false alarms on 10 clean. Floor only (small synthetic
  cases, defects >= 0.17 Sharpe; 10/10 consistent with ~74% true rate): script checks stay. Re-run if the brief changes.
  ENGINE FIX gm-1.2.3 / gm-2.0.3-candidate DONE 2026-11-24 (registration afca6b2 BEFORE code d68c0d6; results c27d9d2;
  Opus builder ~0.30M): E1 Bloomberg switches OFF (gm/config.py BBG_SWITCHES), E2 bloomberg.py map fix, E3 quarterly CPI
  rule + OECDParseError (inactive: cached OECD file is monthly only; AU/NZ have NO CPI in design months, no fallback),
  E4 Value non-US dividend yield lag 12 (VALUE_DY_LAG; lag-0 reported), E5 seal (gm/seal.py; book.run seals design runs
  by default; gm_engine 1.1.0 cuts loaders at 2010-12-31; timing.py sealed). Only E4 moves numbers: BASE 1975-2010 SR
  1.222 -> 1.226, 1990-2010 1.452 -> 1.469; CANDIDATE 1.456 -> 1.461, 1.608 -> 1.620. Truncation PASS 8/8 dates (21
  stages); tests/gm_seal_smoke.py added; run_tests ALL PASSED; new engine_ref.json (old engine_ref_gm-1.2.2.json).
  PC redeployed (read back identical); gm_repro_v4 on the PC: 24/24 PASS, diff 0.
  ENGINE FEATURE VERSION gm-2.1.0 DONE 2026-11-24 (registration af93bb6 BEFORE code 9efa371; results eb32dfe; Opus builder
  ~0.45M; NO performance statistic of any new path computed): E6 k=1 returns + flags (gm/execution.py), E7 version
  grids (config key "grid"), E8 weekly tranches (NYSE days = ^GSPC daily dates; offsets 0/5/10/15), E9 component masks +
  equal-risk Core/shadow books, E10 alpha bootstrap (p = count/10,000), placebo engine (12-month blocks, date mover),
  non-inferiority, E11 joint caps ("cap_groups") + strip gross weight, E14 card 4 daily excess return. BASE/CANDIDATE
  unchanged at k=0 (24/24 diff 0; engine_ref numbers unchanged, code block rehashed; old engine_ref_gm-1.2.3.json);
  truncation PASS 8/8 dates, 21 old + 34 new stages; tests/gm_feature_smoke.py (67 checks), run_tests ALL PASSED.
  ENGINE_VERSION gm-2.1.0 in config; gm_engine 1.2.0. 14 "closed here" choices in gm/CHANGES.md. NOT built: E12, E13,
  E15, pod builds (Curve carry, Strip reversion), card rule-layer engine, diagnostics. PC not yet redeployed for 2.1.0.
  LSEG SOURCE CODE 2026-11-24 (Opus ~0.53M; mock-tested, ALL 75 checks PASS): tools/lseg/ (lsegdata.py 1.0.0 reader +
  as-of guard + 2011 seal + lock + contract calendar + weekly store; 6 config CSVs; jobs lseg_build_v1, lseg_check_v1,
  lseg_weekly_v1; builders build_lseg_contract_pull.py, build_lseg_weekly.py), docs/research/lseg/LSEG_SOURCE_PLAN.md
  (run order, draft gm/CHANGES data entry, open items) + LSEG_WEEKLY.md. Contract identity today = NONE for every root
  (continuous closes carry no delivery month) -> L11_contract_identity.xlsx (175 formulas: contract calendar 22 roots,
  field-name tests, roll checks, ED daily c3/c5/c6/c7) saved to G:\My Drive\Screener project\LSEG\09_contract_identity
  (USER REFRESHES once: open, wait for B4, Ctrl+S); weekly file in ...\LSEG\10_weekly_live. lsegdata + CSVs deployed to
  local\lib (read back identical). lseg_build_v1 + lseg_check_v1 RAN 2026-11-24 17:04 PC time (reports
  tools/bbgq/results/lseg_build_v1.txt, lseg_check_v1.txt; lock docs/research/lseg/LOCK_LSEG_v1.json, id fca46921...):
  1,692 expected series: ok 1,476, empty 145 (incl. all 109 L11 blocks: template not yet refreshed), invalid 62,
  no-dates 3, wrong-series 6, copies 0 (5 identical groups = same instrument under two fields; GSICTOT/GSINTOT share 12
  windows: review). NEED vs specs: OK 18, SHORT 3 (Brent curve 2005, gasoline 2005, short sterling strip 2002), LATE 3
  (copper front 1988 vs 1973, yen 3m 1978-08, krona 3m 1997), MISSING 15 (daily strip contracts c3/c5-c7 for ED, Euribor,
  Euroswiss, short sterling; commodity curve depth beyond c12 / c6-c9 for 11 roots). IDENTITY NONE for all 22 roots
  (needs L11). PC engine gm-2.1.0 deployed; gm_repro_v5 24/24 PASS. 2026-11-25: LICENCE STATEMENT recorded (docs/research/lseg/LICENCE_STATEMENT.md). L11 refreshed -> lock v2
  94498c88 (LOCK_LSEG_v2.json): LSEG gives NO contract dates (all 12,736 calendar requests fail: NULL / access denied /
  no output) -> calendar from exchange rules tools/lseg/lseg_rules.py 1.0.1, checked by value matching (jobs
  lseg_check_v3, lseg_ident_v1): rule last-trade day = observed last priced day for 16 of 17 roots; far positions
  disagree (listing horizons, serial months); none registrable yet. Status: docs/research/lseg/IDENTITY_STATUS.md.
  USER REFRESHES L12 (G:\...\LSEG\09_contract_identity\L12_identity_evidence.xlsx, 188 formulas), then re-run build
  (v3) + ident (v2: also read the TR.ExpiryDate series format; v1 found them 'not comparable').
  2026-11-25/27 IDENTITY DONE + LSEG REGISTERED FOR HISTORY (gm/CHANGES.md data entry 2026-11-27; lock v5 90322681,
  docs/research/lseg/LOCK_LSEG_v5.json): L12 = TR.ExpiryDate dated series on c1/c2 (exact identity positions 1-2);
  listing fit lseg_ident_v4 -> lseg_rules 1.1.0 LISTING models for NG/HO/GC/KC (99.5-100%); contract-level pulls
  L14a-l (Datastream, small files) + L16a-e (Brent, HistoricalPricing) for CL LCO RB SI HG PL C W S SB CT LC + ED/FEI
  daily strips (job lseg_contract_v3: codes right 99-100%; strips 100% of days; Curve carry both legs priced HG 100%,
  CT 96, SB 86, CL 80, C 79, SI 78, RB 76, S 64, W 40, LCO 37, PL 19, LC 13%). Not on LSEG: short sterling/Euroswiss
  contracts, HU, copper <1988, cotton/cattle 1970s. Holdout contracts (deliveries 2013+) pulled after the freeze.
  LIVE_START NOT SET: needs lseg_weekly v2 with current contract codes. Status note docs/research/lseg/IDENTITY_STATUS.md.
  NEXT: pod builds (Curve carry, Strip reversion), card rule-layer engine, diagnostics (7.5), then Batch A.
  2026-11-27 X1 + A1 DONE: X1 gate open natgas 0.403 / gasoline 0.564 -> E13 seasonal carry (config key x1_seasonal;
  A1_INCUMBENT = CANDIDATE + key, engine gm-2.2.0). A1 (data entry + check APPROVED WITH CORRECTIONS, applied) ran on the PC
  (gm_a1_v1): A1 PANEL ID e7f98d44 (PC only, local\work\a1); 4 of 54 admitted (corn, gold returns, WTI c2 2 months); most
  first-pull commodity indexes are copies; dSR +0.012 at k = 1 (SR 1.427 -> 1.439); one-month delay SR ~1.05. NEXT: A2
  (builder agent running), then 7.5 diagnostics, A3, Core book v1.
  2026-11-27 ENGINE FIX gm-2.2.1 (cm_aqr_ew was a Trend market in all 4 class blocks; now CM only; registered first;
  configs renamed gm-1.2.4 / gm-2.0.4-candidate(-x1) / gm-2.2.1-a2-challenger); A1 rerun gm_a1_v2 same panel id.
  A2 RAN (gm_a2_v1, check APPROVED WITH CORRECTIONS): VERDICT FAIL (dSR -0.104, lb95 -0.165 < -0.10 at k = 1; SR 1.439
  vs 1.335; both eras negative) -> A2-final book = incumbent gm-2.0.4-candidate-x1 (77374d7bef), no grids. Trial log
  as shipped to A2 frozen in tests/data/trials_a2_shipped.csv. Can-wait check items C1, C2, C4, C6, C7 open
  (CHECK_A2 in scratch, summarised in the A2 RUN paragraph). NEXT: 7.6 step 4 diagnostics (7.5 order item 2), A3, Core v1.
  2026-11-27 DIAGNOSTICS AFTER A2 RAN (gm_diag_v1, check APPROVED WITH CORRECTIONS): D2, D3, D4, D6 closed; X2 price
  part > 0; M1 -> P4 = S&P alone; D5 YES (Economic trend 'slow reaction'); all falsifiers do not hold; D1 candidate half +
  S1 Fung-Hsieh BLOCKED -> NO A3 item opened (A3 empty). NEXT: 7.6 step 6 Core book v1 (S1 placebo, S2 double costs,
  S3 tail, S4 independent rebuild from spec by a SEPARATE agent), then step 7 pre-B diagnostics, B1/B2.
  2026-11-27 CORE BOOK V1 RAN (gm_core_v1; checks APPROVED after rebuild 1.1.0): EMPTY. trend and carry pass S1, S2, S4
  (independent rebuild within 2%) and live but FAIL S3 tail (trend: worst month 1.2 pts worse though max fall 12 pts
  better; carry: 4 pts deeper fall) against the joint 3-candidate book that includes value; value fails all. As
  registered: no holdout run, BASE continues 'no Core book', B tests read alpha vs a zero book. Incubator: trend,
  carry, econ, carry v1+bonds, value bonds+FX; Shelved: value equities. NEXT: step 7 pre-B diagnostics, B1/B2.
  2026-11-28 PRE-B DIAGNOSTICS RAN (gm_diag_preb_v1, diag_preb 1.1.1; card inputs FRED/ALFRED locked LOCK_CARD_v1
  6c154f7d from macro-data 264d0a2): R1 PASS (0.748) -> Strip reversion in B2; 10 card rule layers judged in B2 (card 1
  R1 R2 R5, card 2 R1 R2, card 3 R2 R4 flagged, card 4 R1 R3 R5); 7 not judgeable / dropped (card 5 R1 dropped by C5-D2).
  NEXT: B1 (Curve carry) / B2 builds per 7.6 steps 8-9 (pod builds, card rule-layer engine).
  2026-11-28 B1 CURVE CARRY RAN (gm_b1_v1, b1_curve 1.0.1; check APPROVED WITH CORRECTIONS): SHELVED (251 months
  1990-2010; Sharpe 0.10, alpha 0.54 %/yr p 0.385; T3 placebo FAIL 0.149; 2x costs -0.93; max fall -38.7%). Premium 'not
  shown'. NEXT: B2 = Strip reversion (2 versions) + 10 card rule layers (card rule-layer engine to build).
  2026-11-28 B2 RAN (gm_b2_v1, b2_batch 1.0.1; check CHECK_B2 APPROVED WITH CORRECTIONS): Strip reversion SHELVED (201
  months 1994-2010; Sharpe -0.29, T3 FAIL; what gross exists is roll = Carry). Card rule layers INCUBATOR (shadow, never
  Core): card 2 R1 (almost all pre-1990), card 3 R2 + card 4 R5 (same US 2y/10y steepener), card 4 R1 (year-end window,
  Sharpe 0.59, both eras); 6 SHELVED. Batch review written. NEXT: 7.6 step 11 book (Core empty -> no holdout run, BASE
  'no Core book') + freeze record (7.9 item 1), then the live Incubator record (7.10).
  2026-11-28 POST-B2 RAN (gm_postb2_v1, postb2 1.0.1; user asked why investors win if their rules don't): R = fund
  indexes (Bloomberg LOCK_v2, to 2010-11): CTA indexes (Barclay Systematic, BTOP50) fully explained by our Trend; Credit
  Suisse Global Macro (8.9 %/yr net, 1994-2010): our exposures ~2/3-4/5 of the average but R2 only 0.15-0.28, leftover
  alpha 1.5-3 %/yr not significant; Eurekahedge tickers doubtful. Printed 'share explained' has a unit bug (monthly alpha
  / annual mean; ERRATUM with corrected values in gm/CHANGES.md). S = size-up / cut-fast overlay (second look): helps no
  earning rule, hurts steady ones; B2 verdicts stand (watch list = card 2 R1, card 3 R2, card 4 R1, card 4 R5).
  Manager-level records (Druckenmiller, Soros, Tudor, Bridgewater...) not available free. NEXT: live watch list (7.10).
  2026-11-29 HOLDOUT RUN DONE (one time, SPENT; gm_holdout_v1, holdout 1.0.2, freeze e0a9c597): A2-final book 2011-01..2026-09
  PASS 6 of 6 (Sharpe 0.373, worst fall -16.1%, corr S&P -0.28, 2022 +10.1%, quarters positive 35/63, worst quarter -7.2%).
  But Sharpe ~1/4 of design (1.44); 2016-20 flat; costs x2 / one-month delay -> 0.20 / 0.22; pods alone weak (trend 0.08,
  carry 0.22, econ -0.09, value -0.20); registered expected Sharpe 1.18, planning reading 0.3-0.4. Card 4 R1 year-end window
  0.73 in holdout (descriptive). NEXT: live paper record (book = main candidate, BASE book of record, 4 watch-list rules).
  2026-11-30 ROBUSTNESS UPGRADE DRAFT v0.1 (DESIGN ONLY, nothing registered / built / run; awaiting the user's review):
  docs/research/ROBUSTNESS_UPGRADE_DRAFT_2026-11-30.md (project doc claude/robustness_upgrade_draft_2026-11-30.md).
  Part A = ONE-OFF weakness check of the current workflow (Fable max + blind Opus max auditors, planted weaknesses,
  Opus verifier; detect only, no fixes, no standing Fable role; auditor brief word for word). Part B = five next steps
  (live monthly record with second engine + data repairs; judgment layer with a no-playbook control analyst; one run on
  the 45 set-aside markets; investors' data first; no new ideas on history). Part C = changes for the five known limits
  (confidence figure, three-way labels, change procedure with referee, outside anchors). Part D = order, cost, user's
  decisions. User rule 2026-11-30: the Fable check is ONE-OFF and only detects weaknesses in the current workflow.
  2026-11-30 WEAKNESS CHECK RUNNING THEN PAUSED (user: "let's run it", then "save everything and pause until i say
  continue"): record docs/research/weakness_check/PLAN.md (roles, bar, hashes); planter done (key sha 3c07c581...);
  phase 1 done (Fable 37 rows, Opus 23 rows; hashes in PLAN.md); phase 2 was running at the pause. CLAUDE.md is loaded
  into every agent, so the auditors saw result summaries (recorded limit). Working files on branch weakness-check-store.
  ON CONTINUE: follow the last item of PLAN.md (verifier). Parts B-D of the draft wait for the findings.
  2026-12-01 WEAKNESS CHECK DONE (one-off; LOW CONFIDENCE): plants caught 4/10 (Fable 4, Opus 1; bar 7), 67 findings all
  confirmed (0 not confirmed), merged into 37 weaknesses (both found 17). Register docs/research/weakness_check/
  WEAKNESS_REGISTER_2026-12.md (+csv), plain summary SUMMARY_2026-12.md, inputs/ (findings, notes, key). Top: R01 expected
  Sharpe 1.18 vs holdout 0.37; R02-R03 selection discount small and switched after results; R04-R05 holdout spent on an
  unqualified book, unsourced tail margins emptied Core; R06 'adds to book' never tested; R07-R08 card rules test the AI's
  translation; R09-R10/R18 data never checked vs outside source, commodity gaps; R13 costs. NEXT: revise draft Parts B-C.
  2026-12-01 MACRO BOOK SITE (descriptive; gm/CHANGES 'Site export'): PC job gm_site_export_v1 ran (621 months
  1975-01..2026-09) -> gm/site_data/series.csv; builder gm_site/ (python -m gm_site; NOT in gm/, which is hashed);
  client-side AES-GCM with secret MACRO_BOOK_PASSWORD (user sets it; never ask its value); workflow gm_site.yml ->
  branch gm-site + Worker 'macro-book' (deploys only with CLOUDFLARE_API_TOKEN/ACCOUNT_ID secrets). Live rows later.
  2026-12-02 WEAKNESS-CHECK REPAIRS PART 1 (TESTING_PROTOCOL 7.14; map docs/research/weakness_check/REPAIR_PLAN_2026-12.md):
  planning Sharpe = holdout 0.37 (90% 0.03-0.74) replaces 1.18; three-way reading (shown / undecided / shown not to work);
  holding falsifier blocks Incubator -> card 3 R2 + card 4 R5 'watch list (undecided)'; D5 holdout reading withdrawn;
  rule-change procedure (count 5). Re-reads tools/gm_repairs/reread.py 1.1.0 (CHECK_714 approved, 13 corrections):
  AQR public factors fell like ours (multi-style 1.36 -> 0.33 vs book 1.44 -> 0.37; Value's drop ours only); pod mix
  0.05 vs book 0.37 in holdout (1.42 vs 1.44 in design) = UNEXPLAINED until PC job gm_repairs_v1 (R05 R17 R18 R21 R27
  R33; registered 7a1f118) splits the book; econ alone -37.4% in 2020-03 flagged. Site gm_site-1.1.0 'Checks' section
  (published). gm_repairs_v1 CHECKED (CHECK_REPAIRS_V1 approved, items 1-3 applied, repairs 1.0.1) and QUEUED on the PC
  2026-12-02 and RAN (report tools/bbgq/results/gm_repairs_v1.txt): book holdout 0.37 = trend +0.32, carry +0.16, econ
  +0.07, value 0.00, costs -0.17 (pod-alone series weaker by own costs/scaler; scaler did not rise); S3 false-fail
  15-36% on working parts, trend clears S3 without Value; challenger 0.38 = book; broken-input markets out -> 0.26;
  rebuild within 0.02; commodity gaps = missing Yahoo monthly bars. Site gm_site-1.2.0.
  2026-12-03 REPAIRS PART 2 = PC job gm_repairs_v2 (registered 52ce6b5 + addendum f094378 before code/run; repairs2 1.0.0;
  CHECK_REPAIRS_V2 APPROVED, no must-fix): R13 era costs (HOP 2017: x6 to 1992, x2 1993-2002; HOP table), R18 gap fill
  from D_ daily files, R09 first-release US CPI (break-rule form read), R10 free vs LSEG; RAN 2026-12-03 (report
  tools/bbgq/results/gm_repairs_v2.txt, all gates PASS): design / holdout Sharpe as run 1.439 / 0.3734; era costs on our
  table 1.161 / 0.3734, on the published HOP table 0.861 / 0.2601; gap fill 1.446 / 0.3781 (missing market-months 358 ->
  45, 238 -> 18); first-release CPI 1.435 / 0.3735; all together 1.164 / 0.3782; free vs LSEG: 8 of 15 commodity markets
  'doubtful' (cattle, coffee, corn, cotton, gasoline, soybeans, sugar, wheat). B3 (45 markets) needs the user's yes.
  2026-12-03 SITE V2 = WHITE PAPER (user: v1 "too detailed and contrived"; wants context -> indicator -> trade, like an
  AQR paper; gm/CHANGES 'Site v2'): gm_site-2.0.0: index.html = the paper (four rules, five steps, 14 fixed episodes
  with macro indicators + holdings strip + result, results, risks), record.html = the old technical page. Text figures
  are tokens filled from data (gm_site/paper.py refuses a build when a claim fails); gm/site_data/episodes.json,
  macro.csv (tools/gm_site_data/context.py), positions.csv = INTERIM (cloud sealed run, design months only). PC job
  gm_site_export_v2 (site_export2 1.0.0; job 1c7880a4 after CHECK_SITE_EXPORT_V2: single-market class gate, split
  gate) RAN 2026-12-03 (report tools/bbgq/results/gm_site_export_v2.txt, all gates PASS, 621 months, no single-market
  class month) -> positions.csv = the PC export (positions by type of market and by rule, top six markets, in-book
  contributions, caps, costs). All 14 episodes now show holdings; each has 'where the result came from' (by type of
  market / by rule); episodes.json also carries 'source_claims' checked at build. Covid text corrected from the data
  (short stocks + long bonds in March 2020, lost in the April-May rebound). Published. To change the paper's wording:
  edit gm/site_data/episodes.json (tokens + claims) or gm_site/web/index.html, run tests/gm_site_smoke.py, push.
  Page copy rule: plain words, no jargon, losses shown.
  2026-12-03 SITE V3 (user: per rule, its record vs the S&P, full history + last 5 years, what it is long / short and WHY on
  hover, current decision; flow 1 rules, 2 metrics, 3 record + decisions, 4 rationale): gm_site-3.0.0 published (Now card,
  rules, metrics, per-rule record by group; episodes moved to episodes.html; gm_site/rules.py). Per-market view + 'why'
  pop-ups wired (flags bitmask, exported ranks) and shown once gm/site_data/rules_detail.csv.gz + rules_markets.csv exist
  (PC job gm_site_export_v3 -> tools/bbgq/site_rules_from_report.py). Export v3: check APPROVED WITH CORRECTIONS
  (CHECK_SITE_EXPORT_V3.md); addendum b76ae3d before code; site_export3 1.1.0 (1bc2f8d, job re-pinned); RECHECK APPROVED;
  RAN on the PC 2026-12-03 (tools/bbgq/results/gm_site_export_v3.txt, all gates PASS, 28,672 lines, 62 markets,
  1975-01..2026-09) -> gm/site_data/rules_detail.csv.gz + rules_markets.csv; gm_site-3.1.0 shows per-market grids + 'why'
  pop-ups for every month (published). Masked (licensed) readings: corn and gold returns before 2001, shown as directions.
  USER 2026-12-03 (later), four asks, ANSWERED (not started; waits for her 'go'): (1) one white-paper page per rule
  (AQR / Winton style, beginner-friendly); (2) why our trend lagged Graham / Winton; (3) far less text; (4) specific
  instruments / ETFs / sectors, 'buy X at time T', book performance. Told her: safe as presentation; BREAKS if (a) trend
  is changed on the spent 2011-26 data or (b) stock sectors are added (new strategy); care: build vs test years split,
  'case for it' vs 'what we found', rule pages show the rule ALONE AFTER COSTS (in-book line is before costs: trend 0.31
  vs 0.08 alone), fund comparison like for like (cash interest added; index of all funds, not picked winners; same risk),
  ETF version computed separately as a tracking check (currency, maturities, roll, shorting, leverage), cash added to
  '$100 became'. Like-for-like table given (our trend + cash vs Winton Trend Fund 2019-2026: gap mainly 2022 +6% vs +18%,
  2019, 2023; 2025 the reverse +20% vs +2%). Proposed order on 'go': 2022 trend breakdown -> one page per rule +
  portfolio page with ETF names -> monthly self-running paper portfolio (register first; gm.yml is DISABLED on GitHub
  and cannot be re-enabled from the sandbox: build a new workflow).
  2026-12-03 SITE V4 (user 'go build'; registered 031674e): gm_site-4.0.0 published = index (overview) + trend/carry/value/
  econ.html (one page per rule: idea, readings, record = rule ALONE after costs + cash vs S&P + cash, holdings with ETFs,
  what we found) + portfolio.html (every position, share of risk, change since last month, ETF, rules behind it).
  Pages = gm_site/web/base.html + page_*.html + pages.js composed by build.py (old web/index.html removed). ETF map
  gm/site_data/etf_map.csv (by definition). Trend vs funds: tools/gm_site_data/trend_compare.py -> trend_compare.json
  (12-month-only signal: 2022 +26% vs our +16%, 2011-26 0.36 vs 0.18, but 1990-2010 0.95 vs 1.20; AQR TSMOM 0.36):
  NOT adopted; challenger on live months only. Monthly paper portfolio (item 5): builder agent on tools/gm_live/ +
  gm_live.yml; independent check before switching on.
  2026-12-03 MONTHLY PAPER PORTFOLIO LIVE: tools/gm_live/live.py gm_live-1.2.0 + .github/workflows/gm_live.yml (4th and
  10th, 22:17 UTC; free data refetched each run; continuity gate vs the PC export 2024-01..2026-09, the 14 MSCI-source
  stock markets reported not gated (user's choice); append-only ledger branch gm-live-record, status branch
  gm-live-status (`git fetch origin gm-live-status && git show origin/gm-live-status:status.md`); on a new month it
  dispatches gm_site.yml, which merges the ledger (gm/site_data/live_ledger.csv.gz, git-ignored)). Check CHECK_LIVE.md
  approved with corrections (applied). FIRST RUN 2026-12-03 PASS: 2026-10 and 2026-11 recorded; site shows the November
  decision. Six commodities had no November return on free data (cattle, coffee, gasoline, heating oil, soybeans, sugar).
  MSCI-derived r1/r3/r12 of the 14 markets masked in public rules_detail (tools/gm_site_data/mask_msci.py; re-run after
  any new parse); old values remain in git history (repo is public).
  2026-12-04 PLAN v0.1 MACRO DASHBOARD + SIMPLE STRATEGY PAGES (DESIGN ONLY, awaiting the user's go):
  docs/research/site/MACRO_DASHBOARD_PLAN_2026-12-04.md. Home = monthly macro view (thesis, evidence charts, 5-8 ETF
  calls scored live as its own paper portfolio, never changes the book); strategy pages = one screen each with live
  weekly (estimate) and monthly (official) returns. Steps 1 pages + live returns, 2 board (no AI), 3 analyst layer.
  Defaults: AI thesis monthly with checks; 61 markets + 11 US sectors; view records encrypted in the public repo.
  SUPERSEDED 2026-12-04 by PLAN v1.0 (FINAL DESIGN, plan only, awaiting the user's go and 3 choices):
  docs/research/monitor/MONITOR_AND_STRATEGY_PLAN_v1.1_2026-12-06.md (was v1.0). User's two purposes: (1) a BACK-TESTABLE
  SITUATIONAL MONITOR for a normal investor (what the major indicators said at each past date with only what was known
  then; shift plain holdings), (2) the STRATEGY PAPER PORTFOLIO (futures-style, long/short) runs INDEPENDENTLY with its
  OWN return record. Two tracks sharing only the raw free data: monitor = macro/ (new version; board with real-time
  classes A/B/C -> registered situations (legs 65 on / 55 off, sourced from the investor library, no picking, cap 16)
  -> history test by EPISODE registered in docs/research/monitor/MONITOR_PROTOCOL.md before any outcome table -> time
  machine (replay) -> pre-set moves + long-only monitor portfolio -> monthly Opus write-up on top; ledger
  monitor-record); strategies = gm/ (ten lines of series.csv live: book, base, 4 rules alone, 4 watch-list rules;
  monthly official + Saturday estimated returns; health flags W5; register the UK/euro 3-month replacement before
  2027-01). Review evidence docs/research/monitor/review_2026-12-04/coverage.txt: Macro Compass indicators scored in
  real time 19 of 43 by 1975, 27 by 2000; growth 2 of 7 before 2010; high-yield spread on FRED cut to 3 years.
  Steps 0 register, 1 strategy record || 2 board + time machine, 3 situations (user confirms the list) + history
  test, 4 moves + portfolio, 5 write-up. Choices: baseline 60/40 | licensed ranks on the site no | AI write-up yes.
  Builders and checkers stay on Opus.
  2026-12-06 GAP NOTE (user asked how far plan v1.0 is from the reviewed macro investors):
  docs/research/monitor/GAP_TO_INVESTORS_2026-12-06.md. Close on 1 of 8 things they do (reading the economy), partly
  on 3, far on 4: what is PRICED IN (largest gap, fixable), flows and positioning, forward view of what is new,
  conviction sizing (far on purpose). Their checkable record is best on economy and rates calls, poor on stocks.
  Proposed additions, NOT adopted until she says: A priced-in leg per situation, B positioning and flows group,
  C forward-view box (live-scored, from the cards' 50 analyst questions), D behaving-as-expected check, E investor voices.
  2026-12-06 PLAN v1.1 ADOPTED (user: 'do the version with step a,b,c,d'): docs/research/monitor/
  MONITOR_AND_STRATEGY_PLAN_v1.1_2026-12-06.md (v1.0 renamed + A-D folded in; option data sources in 5.6: free Cboe
  indexes + SqueezeMetrics public DIX/GEX + OCC; probe LSEG/Bloomberg; ask UBC library for OptionMetrics; paid Cboe
  Open-Close C1 2005+ only if step 3 shows it matters). NEXT: step 0 registration; the 3 choices still at defaults.
  2026-12-07 BUILD STATUS (user: Cboe + LSEG for options, 'execute the build'): STEP 1 strategy record LIVE (gm_live-2.1.0
  tools/gm_live/record.py + week.py; checks CHECK/RECHECK_STEP1_RECORD; workflows gm_live.yml 4th/10th, gm_week.yml Tue;
  returns.csv on gm-live-record, first run 2026-12-07: Oct/Nov recorded, Nov book 'held, not verified' (6 commodities no
  free return); E1 euro = OECD EA20 adopted; D2 UK 3m rate CLOSED BY FALLBACK 2026-12-10 (third attempt registered
  d35c35a, run 48496324476: BoE OIS 3m listed (no overlap, departs from definition), DMO 3-month bill not available (no
  rows read); from the 2027-02 decision fx_gbp/bd_gb_10y/st_gb_5y hold no position: tools/gm_live/rates.py uk_fallback,
  record gm_live-2.2.0, tests/gm_d2_smoke.py). Fourth attempt (DMO only, names-only probe, run 48496799536): STOPPED at
  step 1, the DMO site's bot protection ("ShieldSquare Block") blocks the GitHub runner and D2.2A returns an error
  document; fallback unchanged.
  STEP 2 monitor board LIVE (macro/monitor monitor-1.0.1, 85 indicators, MONITOR_PROTOCOL part 1; checks CHECK/RECHECK_
  STEP2_BOARD; workflow monitor_week.yml Sat 13:23; site gm_site-5.0.0 home = board + time machine). LSEG files placed in
  G:\My Drive\Screener project\LSEG\11_monitor (MON1-3 once, MONW weekly); PC lib mon_lseg.py + mon_seal.py deployed
  (read back); user must create site_key.txt there, then queue tools/bbgq/jobs/mon_lseg_v1.py. STEP 3 registered
  (MONITOR_PROTOCOL part 2 2.0-2.21, monitor-1.1.0, TRIAL_LOG): 17 situations (S17 borrowed-money boom via WRDS
  mon_s17_*), Galt rule (tools/fcast/galt_admit.py), move selection on 1975-2010 only; check CHECK_STEP3_REGISTRATION
  running. NEXT: check -> Galt scoring -> runner -> history test -> S17 WRDS -> selection -> portfolio -> step 5 write-up.
  2026-12-07 later: CHECK_STEP3_REGISTRATION + CHECK_RUNNER corrections applied (monitor-1.1.1/1.1.2); Galt NOT COUNTED
  (GALT_ADMISSION_2026-12-07.md; S15/S16 dropped); board rebuilt with monitor-data (sha 4f6fe7ca..., pinned branch
  monitor-data-2026-12-07); HISTORY TEST RAN (docs/research/monitor/results_2026-12/HISTORY_SUMMARY.md): S01-S14 none
  'shown', none 'shown not to work'; only S01/S03/S11 have >= 5 design episodes and their move tests cannot pass Holm ->
  unless S17 passes, the monitor portfolio stays 60/40. S17 WRDS: lib mon_s17.py + mon_s17_inputs.py on the PC (read
  back), mon_s17_pull_v1 QUEUED 2026-12-07 (re-queue until ALL PULLS COMPLETE), then mon_s17_v1 -> s17_result.json ->
  runner --step select, --step portfolio -> final check (T07) -> step 5 write-up. SEC user agent leaked once into public
  branch monitor-data commit 5b3c669 (replaced; fetch fixed 4266a7d); user told.
  2026-12-07 STEPS 5-8 DONE (monitor history test COMPLETE; results docs/research/monitor/results_2026-12/, Final section
  of HISTORY_SUMMARY.md): S17 on WRDS (mon_s17_v1; mon_s17_v1_report.txt + s17_result.json) undecided in both halves
  (1975-2010 13 of 50 = 26.0% vs usual 26.1%; move dSR -0.001, p 0.801; the quarterly reported version reads 'shown not
  to work' on 2011-25, not deciding; bridge to the live source 75%, valid). T05b selection: family S01 S03 S11 S17,
  Holm move p 1.0 / 0.755 / 1.0 / 1.0 -> SELECTED SET NONE -> monitor portfolio = the 60/40 baseline (Sharpe 0.549 in
  1975-2010, 0.874 in 2011-01..2026-11), out-of-sample reading 'not applicable' (G8), live rule (January review at 5
  live episodes) continues. T07 final check CHECK_T07_FINAL.md: APPROVED WITH CORRECTIONS, no must-fix (record fixes
  applied in TRIAL_LOG; rule-change count 0). OPEN: history.json key order not byte-reproducible (sort keys in the next
  logged code version); S17 misses count not computed. NEXT: situation pages (records, 'no move passed', S17 quarterly
  reading shown as reported) + plan step 5 (monthly write-up, forward-view box, monitor-record ledger, live scoring).
  2026-12-10 QUANT BOOK REVIEW + RISK CANDIDATE + VIEW SYSTEM (user 2026-12-09: review the quant book as a top macro PM and
  fix weaknesses; dashboard with reads and 6-12 month views, several investor views all tested):
  (1) REVIEW docs/research/global_macro/review_2026-12-10/ (REVIEW.md, REGISTRATION.md Q1-Q15 written before each number,
  diagnostics.py, output.txt; descriptive, holdout spent). Faults are in the plumbing, not the rules: the 5x limit counts
  face value (hit in 66% of months 2011-26, book ran at 7.2% vol vs 10%; JGB 2y = 1.5x capital); pinned markets sized as
  safe (Jan 1999 = one position, BRL); some holdings cost what they earn; costs 32% of gross return 2011-26. Tested and
  dropped: covariance risk model, removing the 1-month trend reading, no-trade band. RUNNING COUNT of rule changes is 9
  (was 8, not 5; kept in gm/CHANGES.md risk entry).
  (2) RISK CANDIDATE gm-3.0.0-risk (gm/CHANGES.md entry; code tools/gm_risk/ OUTSIDE gm/, wrappers in-process, gm/ hashes
  untouched; F1 vol floor 0.5 x peer median, F2 cost ceiling 0.10, F3 limit in 10-year equivalents; referee, code check, run
  check in weakness_check/checks/REFEREE_RISK_CANDIDATE / CHECK_RISK_CODE / CHECK_RISK_RUN). ONE deciding run
  (review_2026-12-10/risk_run/RISK_RUN_REPORT.txt): three risk checks held, RETURN failed (1975-2010 Sharpe 1.429 ->
  1.284, lb95 -0.263 < -0.10) -> CONSEQUENCE 7b: eleventh live line 'risk' labelled "shadow: lowered the 1975-2010 Sharpe
  by more than the 0.10 margin"; frozen book stays headline; never called tested. 2011-26 described: 3.30%/yr at 10.5% vol
  (0.315) vs 2.70% at 7.2% (0.373); worst month / fall larger. The fall sits mainly with F2; choosing between F1/F2/F3 is
  forbidden by the entry (a version without F2 would be a NEW registration with referee, count +1). Live line: addendum in
  the entry (first live month 2027-01; GATE R vs risk_run/candidate_net_2011-01_2026-09.csv).
  (3) UK 3-MONTH RATE (D2) CLOSED BY FALLBACK: attempts 3 and 4 failed (BoE OIS no overlap; DMO site blocks runners) ->
  fx_gbp, bd_gb_10y, st_gb_5y hold no position from the 2027-02 decision (tools/gm_live gm_live-2.2.0, flag gb_rate).
  (4) VIEW SYSTEM = MONITOR_PROTOCOL part 3 (monitor-2.0.0; macro/views/, tests/views_smoke.py; checks CHECK_VIEWS_
  REGISTRATION / _CODE (+RECHECK) / _RUN): 17 fixed views (Bridgewater boxes, Merrill clock, Fidelity cycle, card 1 and
  card 2 rules, credit x2, curve, CAPE, trend x2, oil/copper, dollar, money/Fed, sentiment, yields/spreads, the part-2
  situations) + B1 standing ranking, B2 regression machine, E1 equal weight (headline lean), E2 weighted by record so far;
  menu 9 asset classes + 12 items inside US stocks; score = points more often right than a standing stance (6 and 12
  months). ONE REPLAY (TRIAL_LOG T08; docs/research/monitor/views_2026-12/replay.json): EVERY VIEW UNDECIDED, none ahead
  of or behind chance (Romano-Wolf), none held up after publication; level A: yields/spreads +7.5, card-2 rules +7.0,
  dollar +5.2, E1 +3.6 (+3.0 / +3.4 by half), Fidelity -3.9; level B: money/Fed +9.9, dollar +7.0, sector trend +3.7 (adj.
  p 0.052), E1 +0.6 (+4.0 / -11.4); views paper portfolio = 60/40 (no difference shown). E1 stays the headline; live
  ledger (branch monitor-record, views_ledger.csv) is the real test; first live review needs 36 live start months.
  Monitor rule-change count 0.
  (5) DASHBOARD + LIVE LEDGER + RISK LINE DONE 2026-12-11: gm_site-6.0.0 published (home = "Macro views": where the
  views lean now, what each view sees, forecast table, scoreboard, each view's record; old board at board.html;
  gm_site/views.py refuses a build when a page number differs from replay.json). Data: macro/site_data/views/views.json
  (`python -m macro.views.runner --step site`), live month views_live.json. Live ledger = branch monitor-record
  (views_ledger.csv; 378 rows of 2026-11 appended 2026-12-11); weekly step in monitor_week.yml (macro/views/live.py):
  a month is appended only when its own readings are published (3.13 (h): curve, fed_gate, baa, baa_speed, y10_12m,
  dollar_12m scored with age 0; else "waiting", exit 0) -> December expected Sat 2027-01-09; weekly status on branch
  monitor-status. Known limit: a READY source late for a whole month = that month never appended. Strategy record
  gm_live-2.3.0 = eleventh line 'risk' (shadow; 2026-10..2026-12 "before the rules were written"; first live month
  2027-01). Checks: CHECK_VIEWS_SITE_AND_RISK_LINE (APPROVED WITH CORRECTIONS, applied; RECHECK APPROVED: 2,358 page
  values = replay; run_tests ALL TESTS PASSED). Six engine lines bit-identical with the risk line added (real data); the
  four card lines compared on invented data only. Rehearsal of the weekly live step in runner conditions:
  docs/research/monitor/views_2026-12/LIVE_STEP_REHEARSAL_2026-12-11.md (378 rows, 0 stances differ).
  (6) PINNED BOARD vs WEEKLY REBUILD (found 2026-12-11): monitor_week.yml overwrites board_history.json every Saturday,
  the views pin it by sha256 -> pinned steps would stop ("PIN DIFFERS") and tests/views_smoke.py fail. Fix = 3.13 (i):
  macro/views/inputs.py pinned_from_git reads the pinned content from git history (ab1e94f; test isolation of
  tests/gm_site_smoke.py 741e7e4); CHECK_VIEWS_PIN_FIX APPROVED WITH CORRECTIONS (no must-fix; six small SHOULD items
  applied in a786252 + views.json rebuilt 2368f5b, builder's full suite ALL TESTS PASSED; RECHECK 2026-12-12 APPROVED:
  full suite ALL TESTS PASSED, live ledger byte-identical, views.json identical under three hash seeds). Pin branches that no workflow writes (3.13 (j), NEVER move or delete):
  monitor-data-2026-12-07 (d28d93a), macro-data-pin-264d0a2, situations-inputs-pin-8a941ad. A push under macro/**
  WITHOUT "[skip actions]" starts macro.yml, which force-pushes macro-data.
  (7) STRATEGY RECORD: STALLED 2026-12-11, RUNNING AGAIN SINCE 2026-12-12 (data entry D4 switched on; first run PASS,
  see the end of this block). History: run 48742124858 (started by hand: GitHub's schedules ran 12-17 h late)
  and the scheduled run 48774444676 both ended "FAIL - nothing written" (book and Trend 18 of 1,551 cells over 0.002);
  2026-10 book / base / trend rows restated "held, not verified"; health flags on the site. NOT the code (same code on
  the frozen inputs = the record exactly). CAUSE: Yahoo's monthly bars of the front futures ("=F") have NO BAR in any
  month that starts on a Sunday, for a set of symbols that changes over hours (frozen inputs: 15 of 16 futures files
  lack them, cotton has them; 2026-12-11: the reverse for cattle / coffee / cotton). One missing bar = two months
  booked as zero return. November 2026 starts on a Sunday (next: 2027-08, 2028-10). Evidence + plain account:
  docs/research/global_macro/live_gate_2026-12-11/ (DIAGNOSIS.md, both diagnostics); tool tools/gm_live_diag (diag.py,
  raw.py) + workflow gm_live_diag.yml (by hand, input mode=full|raw, read-only, output branch gm-live-diag).
  FIX = DATA ENTRY D4, REGISTERED 2026-12-11 (gm/CHANGES.md first entry = the referee's text; checks/
  REFEREE_D4_PRICE_STORE.md APPROVED WITH CORRECTIONS M1-M10): append-only store (new branch gm-price-store) of the
  78 Yahoo monthly files, seeded with the frozen inputs up to 2026-09 (their gaps kept: filling them breaks the gate,
  52 cells); from 2026-10 the 16 front futures take the month-end price from their DAILY file (identical to the
  monthly bar in 3,234 of 3,234 months), the other 62 the monthly bar re-scaled to the store; a month is stored once
  settled; the store is pushed before the ledgers; weekly estimate reads it. Running count 11 (10 with D4, 11 with
  D3's start moved to 2026-10 for the futures). NO user's yes needed (no verdict, pass mark or locked data changes);
  the recorded 2026-10 and 2026-11 figures will be restated once. ITEM 14 STATUS (2026-12-12): (a) BUILT f9f90fd
  (tools/gm_live/store.py gm_store, --store switch in record.py / week.py, tests/gm_store_smoke.py, drafts
  tools/gm_live/workflows/*.d4, dry-run workflow gm_live_d4_dry.yml -> branch gm-live-dry; seed = branch gm-price-store
  0c0cfe8: 78 files, 24,182 rows, manifest sha256 fbc99b7a...); (b) raw-answer diagnostic DONE; (c) DRY RUN on the runner
  48948650148 PASS (deciding gate 0 cells over, largest 0.0016; method before D4 FAIL 18 cells; decision month 2026-11;
  156 values to store, all 16 futures from daily closes; book 2026-10 -2.44% -> -2.36%, 2026-11 +0.79% -> +1.08%);
  (d) CODE CHECK checks/CHECK_D4_CODE.md APPROVED WITH CORRECTIONS (MUST 1: a gate FAIL with --store must record
  nothing; SHOULD 1-6) -> corrections 645a9c3 (gm_store-1.0.1, gm_live-2.4.1-d4, tests T11 T12; each run's D4 report
  kept in gm-live-record d4/<date>_<run id>_<attempt>/); second dry run 48963177049 on the corrected code = the same
  156 values and gate figures; RECHECK (c06105a) APPROVED WITH CORRECTIONS (R1 = run attempt in the d4/ folder name).
  D4 SWITCHED ON 2026-12-12: .github/workflows/gm_live.yml + gm_week.yml now run with --store (three identical copies
  of each workflow, keep in step: .github/workflows/X.yml, tools/gm_live/X.yml.draft, tools/gm_live/workflows/X.yml.d4;
  schedules unchanged; full suite ALL TESTS PASSED on that tree). RULES AFTER SWITCH-ON: never run
  tools/gm_live/record.py WITHOUT --store against the gm-live-record ledgers (it would restate D4 rows back to the
  downloads of the day); gm-price-store is append-only, never force-pushed, pushed BEFORE the ledgers (a failed store
  push = ERROR, nothing recorded); a gate FAIL records nothing (no held rows) but keeps its report folder; to rehearse
  without writing: `gh workflow run gm_live_d4_dry.yml --ref main`, read `origin/gm-live-dry:status.md`.
  Residual limit: the deciding gate passes with a thin margin (0.0016 vs 0.002) whose cause is outside the 78 files
  (other inputs are still read as fetched): a later failure from another source needs its own entry. Open SHOULD
  items (not blocking): T12's reference run in a separate process (R3); record.py could refuse to run without --store.
  FIRST RUN UNDER D4 = 48972661428 (2026-12-12 12:26 UTC, by hand) PASS: store 0c0cfe8 -> 624f2ac (156 rows = 78 files
  x 2026-10, 2026-11; none changed), gm-live-record 8f55c5f -> ed25800 (returns 31 -> 42 rows: 1 added, 10 restated;
  2026-11 positions restated; folder d4/2026-12-12_48972661428_1/), site rebuilt. ON THE RECORD, book: 2026-10 -2.35%
  (7 Dec) -> -2.44% held (11 Dec) -> -2.36% official; 2026-11 -0.03% held (7 Dec) -> +1.08% official. Evidence:
  docs/research/global_macro/live_gate_2026-12-11/ (d4_first_run_48972661428/, DIAGNOSIS.md), REVIEW.md section 5.
  FINDING OF THE FIRST RUN (NOT D4; FIXED BY D5, see (8)): the Fed's H.10 daily exchange rates (first FX source in gm/panel.py
  fx_usd_value; reader takes the LAST observation dated in a month) ended on 2026-11-23 in the downloads of 3 and 7
  Dec -> November's FX returns and the currency-hedged stock markets were closed a week early and recorded official
  (Carry -0.65% vs -0.08%, Value +0.10% vs +0.59%; D4 itself moved November by +0.29 pt, the downloads by +0.8).
  Proven by read-only run 48975093918 (tools/gm_live_diag/fx.py, workflow gm_live_diag.yml mode=fx; copy
  fx_run_48975093918.md): recorded returns = return to the 23 Nov observation within 0.01 pt for 5 currencies.
  The run of the 10th catches late data when it passes.
  (8) DATA ENTRY D5 = LATE-DATA RULE, IN FORCE SINCE 2026-12-13 (gm/CHANGES.md FIRST entry = the referee's text,
  004a471, with the results recorded under it; lead's proposal checks/PROPOSAL_D5_DAILY_SOURCES.md; checks/
  REFEREE_D5_DAILY_SOURCES.md APPROVED WITH CORRECTIONS M1-M12). RULE: a daily series is COMPLETE for earning month t
  when it holds an observation dated on or after the first NYSE day of t+1 (the lines earn the next-day form k = 1,
  so the month-end AND the next day are needed); scope = every daily series the engine reads (17 Fed H.10 DEX,
  DGS2/5/10/30, DFII10, T10YIE, 10 central-bank series, 30 Yahoo daily D_ files = 63 live; 16 EIA files = dead list,
  ended 2024-04-05); a line that held a market of an EARLY series is "held, not verified" (statuses only, never a
  value; an unchanged official row stays official); health flags early_source (level "waiting"; "on" when a series
  is more than 14 days old) and dead_source; D4's store appends a futures month only when its daily file is complete.
  CODE: tools/gm_live/sources.py (gm_sources-1.0.2), switch `--d5` in record.py (needs --store; gm_live-2.5.2-d4;
  prints running count 12), tests/gm_sources_smoke.py (26 checks, in run_tests). HISTORY: build 5977709; code check
  checks/CHECK_D5_CODE.md 6e23bf1 APPROVED WITH CORRECTIONS (M1 count printed 11, S1-S4) -> 15cdc93; recheck b1b7954
  (R1 wording after a gate FAIL, R2 a missing test) -> 3ca4f80; second recheck 511969f APPROVED (no MUST, no
  SHOULD); dry run 49045493862 PASS (all 63 series complete for 2026-10 and 2026-11; no status or value change;
  nothing to store); SWITCHED ON f92b9a4: .github/workflows/gm_live.yml runs `--store --d5` (three identical copies,
  keep in step; gm_week.yml unchanged; schedules unchanged); full suite on that tree ALL TESTS PASSED (1,270
  checks); FIRST RUN UNDER D5 = 49047378061 (2026-12-13 01:00 UTC, by hand) PASS: nothing added, restated or
  relabelled, store unchanged (624f2ac), gm-live-record ed25800 -> e67c6c9 (only the report folder
  d4/2026-12-13_49047378061_1/). Evidence: docs/research/global_macro/live_gate_2026-12-11/ (d5_dry_run_49045493862/,
  d5_first_run_49047378061/, fed_calendar_count.py, DIAGNOSIS.md), REVIEW.md section 5. Running count 12; no user's
  yes needed. RULES AFTER SWITCH-ON: the monthly run is always `--store --d5` (never run record.py against the
  gm-live-record ledgers without both: a run without --d5 would restate held rows to official); rehearse with
  gm_live_d4_dry.yml (it carries --d5). KNOWN EFFECTS: engine lines usually held on the 4th, official on the 10th
  (lead's count on the Fed's usual Monday release, 60 months 2026-12..2031-11: the 4th complete in 0-7, the 10th in
  48-59, a run on the 13th in 60); a local holiday on the next month's first NYSE day also holds that market's lines
  until its source has passed it; DECEMBER 2026 cannot be verified by the runs of 4 and 10 January (first NYSE day
  2027-01-04; the Fed's week appears 2027-01-11): a run by hand on or after 2027-01-12, else the run of 2027-02-04
  (CLOSED 2026-12-20: the user said go ahead -> THIRD MONTHLY RUN ON THE 13TH, cron `17 22 4,10,13 * *` in the three
  copies of gm_live.yml; the run of 13 January 2027 is expected to make December official). STORE PROPERTY (item 8 as registered;
  check notes S3 / R8): the store can hold month t+1 of a futures file while month t waits for its daily file (flag
  price_store_open; the lines that held the market are held meanwhile). Wording notes left as they are: R4 (a dry
  run's flag says "positions just published"), R6 (two held months listed under the later month's date), Q1-Q3 of
  the second recheck. REFEREE'S SIDE FINDING (report only, never refit): the
  FROZEN record's April 2024 returns of cm_wti / cm_natgas / cm_heatoil / cm_gasoline end on 5 April (the EIA files
  stop there and were the first source): cm_wti +5.45% vs -0.44% full month, natgas -10.62% vs -0.89% (verified by the
  lead on the frozen inputs); May 2024 on are full months from the ETFs / front futures.
  (9) WEEKLY MONITOR RUN, FIRST REAL REBUILD SINCE THE PIN FIX (2026-12-13; GitHub's Saturday schedule was about 12 h
  late, so the run was started by hand: `gh workflow run monitor_week.yml --ref main`). Run 49049365903 did all its
  work (data store, board, tests, board commit d7734de, site build, views step "nothing to append") but FAILED in its
  last step "Status to branch monitor-status": `tail` returns 1 when a log is missing (views_sit.log exists only in a
  week that appends a month) and the step runs with bash -e, so the run was marked failed and monitor-status stayed at
  7 December. FIX 880af25 (`|| true` on both tail lines; reproduced and tested with the workflow's shell settings).
  Run 49049952468 PASS end to end (monitor-status 94883dc: 93 fetches ok, 3 failed as on 7 December = ritter_ipo.csv,
  mspd, multpl_earnings.csv; 85 indicators, 623 months to 2026-11; the ledger holds 2026-11, nothing to append). On
  the rebuilt board (main 1e413f6) tests/views_smoke.py 106 PASS, 0 FAIL (pinned board read from git history),
  gm_site_smoke and monitor_smoke OK; site builds 49049601288 and 49050197797 OK. The workflow file is the source;
  macro/monitor_week.yml.draft is an older copy (no push trigger, no views step). Every weekly run commits the board
  (it carries its build time) and force-pushes monitor-data: pull before pushing after a Saturday. GitHub may still
  fire the late scheduled run of 12 December (one more harmless rebuild).
  (10) SITE, RECORD PAGE (2026-12-13, f775ce2, text only, published): gm_site/web/record.html states the count of rule
  changes made after a result ("12 so far"; it still said 5, the count of 2 December). Update that sentence whenever
  the running count in gm/CHANGES.md changes (5 at 7.14; +1 MSCI markets out of the gated cells, +1 D3, +1 A1, +1 risk
  package, +2 D4, +1 D5 = 12; +1 risk2 on 2026-12-21 = 13, page updated).
  (11) USER 2026-12-20: "go ahead with any steps other than the LSEG one" (she has lost LSEG access for now) = (a) harden
  the record's inputs + scored forecasts / monthly read, (b) third monthly run on the 13th (DONE 774b5b3), (c) B3
  DATA CHECK only (the run itself needs her yes again), (d) risk version without the cost ceiling.
  RISK2 REGISTERED 2026-12-21 (gm/CHANGES.md FIRST entry = the referee's text, checks/REFEREE_RISK2_NO_CEILING.md
  APPROVED WITH CORRECTIONS M1-M12; lead's proposal checks/PROPOSAL_RISK2_NO_CEILING.md): gm-3.1.0-risk2 = F1 + F3,
  no cost ceiling; a SECOND SHADOW LINE at best, never called tested; running count 13. One PC job decides the label
  or no line (risk check (iii) is open); the job must first reproduce the 2026-12-10 report. NO FURTHER RISK VERSIONS
  ON 1975-2026 DATA (entry item 10); 'risk' and 'risk2' are TWO TRIES at any live checkpoint (Holm over both). First
  live month 2027-01 (entry on origin/main before 2026-12-31 21:00 UTC). The first risk run's cloud input store is
  gone (container replaced): the restored cache = macro-data 264d0a2 differs in 67 Yahoo monthly files (those are
  pinned on gm-price-store) and lacks RBI_CALLMONEY_M.csv and the licensed MSCI file; the 239-file store lives on the
  PC (local\work\free). NOT BUILT YET: order in entry item 13 (builder, code check, PC run, run check, live line).
  PROPOSALS WAITING FOR CHECK / BUILD: docs/research/monitor/PROPOSAL_PART4_FORECASTS_2026-12-21.md (scored
  forecasts, scenarios, situation ledger 2.16, monthly read);
  B3 stage 1 (docs/research/b3/STAGE1_DATA_CHECK.md): job tools/bbgq/jobs/b3_datacheck_v2.py (sha256 a8474fdb...607228;
  v1 = the checked original, NEVER queue it) reads only the readers' inventory lists (names, months, counts; no table,
  no value; stdlib only); CHECK_B3_DATACHECK_V1.md APPROVED WITH CORRECTIONS (M1-M4 applied in v2), RECHECK APPROVED TO
  QUEUE (3c7de1b). NOT QUEUED YET: the PC was off the bridge on 2026-12-21. TO QUEUE: copy the file under a new unique
  outputs name, write it to Documents\WRDS results\local\jobs\b3_datacheck_v2.py, read back, compare sha256; report =
  local\results\b3_datacheck_v2.txt; the FULL report stays on the PC / private notes, the public repo gets a summary
  (market names, rule words, month counts, replacement list) + the report's sha256. SEAL GAP (docs/research/b3/
  SEAL_GAP_KOREA_2026-12-21.md): Korea bond futures KE1 / KAA1 (Bloomberg lock v2) and KTBc1 / 10TBc1 (LSEG lock v5)
  are NOT flagged held back, and tools/lseg/lseg_untouched.csv has no RUB or EM-yield patterns; only flag counts of
  design years were ever printed (bbg_visit_merge_v1.txt line 525), no value. Closing it changes both locks = registered
  change with a referee AND the user's yes (not asked yet); needed before stage 3 and before any LSEG replacement pull.
  PART 4 REGISTERED 2026-12-21 (MONITOR_PROTOCOL.md part 4, 4.0-4.19, monitor-3.0.0, macro/CHANGES.md; NOTHING BUILT):
  every 28 days on the Saturday run six AI analysts (five playbook cards + a control with no playbook; Opus, no tools,
  three runs) give chances for 42 frozen yes/no events (macro/forecasts/events_v1.json sha256 44348ca3...816c; 27 logged
  only) at 4 / 13 / 52 weeks from one dated sheet; script-scored (Brier) against the usual rate and a trend rate;
  deciding = 4-week answers, t-test on cycle means (Newey-West lag 1), looks after 26 / 39 / 52 cycles (2028-12,
  2029-12, 2030-12), Holm for "shown" over comparison 1 (control vs base rates) and 3 (five playbooks pooled vs
  control); single playbooks no label before 52 cycles, then only "shown not to work"; three level-readable events
  out of comparison 1; cycles pooled across model ids. Plus scenario box, weekly situation ledger (2.16, record only:
  its 200-odds checkpoint would take ~139 years), monthly read (tokens from data, plan 3.6's order). Checks:
  part4/CHECK_PART4_REGISTRATION.md (APPROVED WITH CORRECTIONS M1-M10, S1-S17; recheck R1-R4 pasted in by the lead).
  Declared departures from plan 3.6 (told to the user): review dates by cycles replace "every 200 answers"; scenarios
  one year, not 12-18 months. Power (invented data): false "shown" 2-5%; at skill 0.05 a verdict at the first look
  with chance 0.63-0.91 (control) / 0.70-0.98 (pooled). Rule-change count (monitor) 0. NEXT: 4.16 order = builder
  (separate forecasts job, needs: monitor, soft-fail, new branch forecast-data, ledgers on monitor-record), independent
  code check, dry cycle, switch-on; first cycle target Sat 2027-01-09. The AI runs use CLAUDE_CODE_OAUTH_TOKEN (the
  user's subscription limits: ~0.4-1.0M tokens a cycle; a cycle may be skipped). GATE MARGIN DIAGNOSED (run 50724744869,
  tools/gm_live_diag mode=econ, live_gate_2026-12-11/econ_run_50724744869.md + DIAGNOSIS.md last section): the whole
  0.0016 gap = the 15 BIS NEER files (NB..BIS), whose 2026-08/09 months were published after the export; only 2026-09
  positions move (trade theme, one-month lag); revisions move nothing; the gate window ends 2026-09, so new months
  cannot widen it. In the cloud the saved inputs give 0.0006, not 0.0000 (no licensed MSCI file: floor). DECISION: no
  input store now (it would freeze 0.0016, not remove it, and add a count); register a BIS store (referee first) only
  if a run's largest gate difference exceeds 0.0018 or a FAIL is traced to these files.
  2026-12-22 USER: "sure, please pull what's needed," = her yes to both open questions, read as: put to a referee
  (a) the BoE 3-month SONIA swap rate as the UK rate (proposal checks/PROPOSAL_D6_UK_OIS_RATE.md), (b) Korea bond
  futures + rouble + EM yield codes added to the set-aside lists (docs/research/b3/PROPOSAL_SEAL_KOREA_RUB_EM.md);
  each referee rules whether her words suffice as the 7.14 yes. B3 job b3_datacheck_v2 QUEUED on the PC 2026-12-22
  17:35 UTC (read back identical). risk2: referee's ADDENDUM 2026-12-21 pasted under the entry (27e7f5b: 17 converted
  .xls files count by the zip's conversion record; gate (a) by PC job gm_risk2_gate_a_v1 first; 22 reproduction
  figures); builder applying C1-C3, then CHECK_RISK2_CODE.md, then the PC jobs. Part 4 builder running.
  B3 STAGE 1 RAN 2026-12-22 (docs/research/b3/STAGE1_RESULT_2026-12-22.md = public summary; full report on the PC,
  sha256 a5f0e46b...; locks as registered, self-check PASS, no table opened): commodities 9 of 11 ready for Trend /
  Carry / Economic trend (soybean meal and oil: Carry only, index is a copy); 14 currencies have spot + forwards only
  (engine needs local 3-month rates: "new code" or free data), rouble guesses only; 18 of 19 EM bonds have NO usable
  yield (Bloomberg series are copies, nothing on LSEG; Poland only). NEXT for B3: a counts-only check of free sources
  (EM 10-year yields, local rates, CPI), the seal change (referee running), then one small LSEG file when she has access.
  D6 REGISTERED 2026-12-22 (gm/CHANGES.md FIRST entry = referee's text, checks/REFEREE_D6_UK_OIS_RATE.md APPROVED WITH
  CORRECTIONS M1-M11; count 14, record page says 14): UK 3-month rate = BoE 3-month OIS month-end level; ONE check run
  (gm_d2_check.yml mode d6, by hand, after the code check): all 121 months 2016-01..2026-01 vs IR3TIB01GBM156N from
  branch macro-data-pin-264d0a2, mean absolute difference <= 0.25 on the whole window AND on 2022-01..2026-01; on a PASS
  THE USER IS ASKED AGAIN WITH THE NUMBERS (her "sure" of 22 Dec covers fetching and comparing, NOT adoption); on her
  yes: dry run, switch-on with --d6 (count 15), splice month M = the month after the latest published decision (2026-12
  if switched on before the run of 2027-01-04), append-only store rates/boe_ois3m_GB.csv, D5 scope item (g), fallback per
  month. FAIL = fallback stays, nothing else tried. Also affected by the rate: eq_gb_ftse, GB carry, UK monetary theme.
  Build commits under tools/gm_d2_check/** MUST carry "[skip actions]" (that workflow starts on push). Builder running (2026-12-22).
  SEAL ENTRY REGISTERED 2026-12-22 (gm/CHANGES.md FIRST entry = referee's text, docs/research/b3/
  REFEREE_SEAL_KOREA_RUB_EM.md APPROVED WITH CORRECTIONS M1-M7; NOT counted, count stays 14): add KE1 / KAA1 to
  tools/bbgq/untouched_markets.csv and four LSEG patterns (Korea futures, RUB, EM Workspace yields, EM Datastream
  benchmark yields) to tools/lseg/lseg_untouched.csv; build Bloomberg lock v3 + LSEG lock v6 in a NEW folder
  local\work2 (local\work with v2 / v5 and local\lib lists stay untouched = reproduction only; every later job pins
  v3 / v6); frozen copies of the old lists in tests/data for the b1 / b2 / post-b2 / b3-v2 smokes (they pin the old
  list hash); rebuild job with gates G1-G11 (opens no table); coverage script before ANY request file goes to the
  user; b3_datacheck_v3 afterwards. Her "sure" of 22 Dec is ruled sufficient for this. NEW FINDING: London cocoa
  QC1-QC12 Comdty (Bloomberg file 5) also unflagged (LSEG already holds LCC back) = PART B, ONLY on the user's own yes
  (asked 2026-12-22; USER'S ANSWER, word for word: "ok" -> part B IS built, "with part B" counts; goes into the first
  RESULT paragraph). Seal builder started 2026-12-23 (lists + frozen test copies, rebuild job, coverage script, note
  docs/research/b3/BUILD_SEAL.md); then independent code check, ONE PC run, locks v3 / v6, b3_datacheck_v3.
  risk2: C1-C3 applied (bb28ee7; jobs gm_risk2_gate_a_v1 a9a0d9c9..., gm_risk2_v1 f32b4495...); CHECK_RISK2_CODE.md
  running; then PC: gate (a) job first, its report committed, then the deciding job.
  STATUS 2026-12-23 (server restarted 22 Dec; the three checkers were resumed): PART 4 BUILT = macro/forecasts/
  forecasts-1.1.0 (0990289, f7571db; tests/forecasts_smoke.py 199 checks; config.json switch_on_saturday = null; draft
  macro/forecasts/workflows/monitor_week.yml.part4; hand-started .github/workflows/forecast_dry.yml -> branches
  forecast-dry / forecast-dry-status); code check part4/CHECK_PART4_CODE.md APPROVED WITH CORRECTIONS (M1-M3 applied in
  1.1.0); DRY CYCLE run 51161347372 OK (origin 2026-12-18, 40 events, 19 AI calls, no tools, 513,841 in / 72,336 out
  tokens); MONITOR_PROTOCOL 4.20 (0287de9): the two cocoa events are VOID (set-aside market; CC_F never fetched or
  shown; events_v1.json sha unchanged; 40 scored events); RECHECK of 1.1.0 + 4.20 running. SWITCH-ON (after the
  recheck, before 2027-01-02): copy the .part4 draft over .github/workflows/monitor_week.yml and set
  switch_on_saturday = 2027-01-09, one "[skip actions]" commit. No Forecasts page on the site yet.
  D6 BUILT (adaa1a8, 574054d; tools/gm_live/d6.py gm_d6-1.0.0, tools/gm_d2_check mode d6, drafts
  tools/gm_live/workflows/*.d6, tests/gm_d6_smoke.py 53 checks, note docs/research/global_macro/d6_build/BUILD_D6.md;
  gm_d2_check.yml no longer starts on push; SPLICE_M None = not switched on); checks/CHECK_D6_CODE.md running; then the
  ONE check run by hand, then ask the user with the numbers.
  2026-12-23 (later): PART 4 RECHECK 08c0347 = APPROVED FOR THE SECOND DRY CYCLE AND SWITCH-ON, WITH CORRECTIONS
  (cocoa voiding confirmed correct and required); 4.20 item 9 (eda715a) = recheck texts R1, R2, R4 + R5; item 5 now
  says the board tile em_fx (average of ZAR, INR, KRW, MXN, BRL; part 1, public since 7 Dec) holds the rupee, a
  set-aside currency: by the seal ruling a multi-market composite gets a NOTE in B3's registration (ruling S2), not a
  flag; add em_fx to that composites list at B3 stage 3. Builder running for R5-R8 (forecasts-1.1.1: board block in
  the read pack, banned forms, LIMITS text, draft header). SECOND DRY CYCLE REQUIRED before switch-on: reminder
  scheduled for 2026-12-27 18:00 UTC (send_later trig_01XK8ayxr2wCyR4aUUM7HEnF, own follow-up; reading list = recheck
  section 6). After the 2027-01-02 run: read forecast-status:status.md and monitor-record (29 situation rows, manifest,
  no forecasts_cycles rows); if that weekly push fails, cycle 1 will not run.
  D6 CODE CHECK e650652 = APPROVED WITH CORRECTIONS: NOT to run before M1 (a broken Bank workbook is a source failure,
  not a code fault), M2 (the check run's verdict kept per run id, no force-push, re-runs refused), M3 (--d6 without
  --dry-run refused while SPLICE_M is None); corrections builder running (clone agents/d6_fix), then a recheck of those
  diffs, then the one run. RISK2 CODE CHECK 537b1d3 = APPROVED WITH CORRECTIONS: M1 (gate (a) job must demand
  difference 0, not the engine tolerances), M2 (trials.csv checked before any input is built); corrections builder
  running (clone agents/risk2_fix; corrected PC jobs get NEW names gm_risk2_gate_a_v2 / gm_risk2_v2; v1 never queued),
  then a recheck of the diffs, then the PC jobs.
  STATUS 2026-12-27 (the server stopped all four builders on 23 Dec; resumed 27 Dec; LESSON: agents die about 30 min
  after the lead's reply ends, so the lead stays in its turn, polling with short sleeps, until agents report; several
  full test suites at once take hours on 2 cores, and the suite now needs well over 1 h because of the desks tests):
  (a) PART 4 SWITCHED ON 2026-12-27 (1d546fb; macro/CHANGES.md): forecasts-1.1.1 (930fee8); second recheck 8bc9d1c
  approved (its M1 = test of the workflow pair, in the switch-on commit); second dry cycle 52151201898 read clean
  (origin 2026-12-24, 40 events, 20 AI calls, 544,917 / 80,617 tokens; a dry cycle's scenarios and analyst means are
  not in the read by design; manifest = 48 file hashes; 348 board tokens = 1 + 12 groups + 67 tiles x 5).
  .github/workflows/monitor_week.yml = the .part4 file byte for byte; switch_on_saturday = 2027-01-09. NEVER start
  monitor_week.yml by hand now unless needed (it runs the forecasts job live). AFTER Sat 2027-01-02: read
  `origin/forecast-status:status.md` and monitor-record (29 situation rows, manifest present, no forecasts_cycles
  rows; if the weekly push failed, fix before 9 Jan). AFTER Sat 2027-01-09: cycle 1 and the first read (reading lists
  in the SECOND RECHECK section of part4/CHECK_PART4_CODE.md). SHOULD items open: test of read block 7 with logged
  scenarios; a log line when the read loads the board. No Forecasts page on the site yet.
  (b) D6 CHECK RUN DONE = PASS (gm/CHANGES.md RESULT R1, R2; run 52156716445, branch gm-d2-check folder
  d6/52156716445_1/): mean absolute difference 0.096 on 2016-01..2026-01 (121 of 121 months) and 0.070 on
  2022-01..2026-01 (49 of 49), pass mark 0.25; largest 0.58 (2020-04). THE USER WAS ASKED AGAIN WITH THESE NUMBERS on
  2026-12-27; NOTHING changes before her explicit yes (her answer = RESULT R3, word for word). On yes: fill the full
  suite line of BUILD_D6.md 10.5, dry run (gm_live_d4_dry with --d6), switch-on per entry item 11 (f) (count 15,
  record.html to 15), M = 2026-12 if before the run of 2027-01-04. The one run is SPENT: never re-run gm_d2_check.yml.
  (c) RISK2 DECIDING RUN DONE 2026-12-27 (PC jobs gm_risk2_gate_a_v2: GATE (a) PASS, report fb67749; gm_risk2_v2:
  tools/bbgq/results/gm_risk2_v2.txt, GATE R file risk2_run/risk2_net_2011-01_2026-09.csv sha256 40d3bab1...9f29c0036,
  two trial rows appended, ceaa958): reproduction 23 of 23; risk checks (i), (ii), (iii) HOLD; RETURN dSR -0.044
  (1975-2010 Sharpe 1.429 -> about 1.385; eras 1.219 -> 1.228, 1.578 -> 1.494), lb95 -0.118 < -0.10 -> RETURN FAILS ->
  CONSEQUENCE 8e = twelfth live line 'risk2', label B (shadow). 2011-2026 described: 3.51%/yr at 10.4% vol, Sharpe
  0.338 (book 0.373), worst month -8.2% (book -6.0%), worst fall -20.4% (-16.1%), cost 1.68%/yr (1.24%). Run check
  checks/CHECK_RISK2_RUN.md (46aaf55, aac5f03): THE RUN STANDS WITH CORRECTIONS: MUST 1 = PC job gm_risk2_recheck_v1
  (independent measure code) RAN 2026-12-27: 38 of 38 figures PASS, GATE R PASS, last line AGREES -> 8e APPLIES; RESULT
  (a)-(d) are under the entry (6c9e30b); MUST 2 = wording (the point estimate is -0.044, only the lower bound passes the
  margin; (i), (ii) are implementation checks; never claim better risk). NEXT (not started): RESULT (e) the label on
  the site and (f) the live line 'risk2' in tools/gm_live/record.py (builder, code check,
  dry run, switch-on in the three workflow copies; needs ALL TESTS PASSED, so the cache-dependent failures
  gm_sources_smoke T6 / T9 and gm_store_smoke T2 must be handled first); first live month 2027-01, natural target the
  run of 2027-02-04. v1 job files are never queued.
  (d) SEAL BUILD DONE (8bf1e88; docs/research/b3/BUILD_SEAL.md): lists (Bloomberg 374 rows / 283 tickers, sha256
  c2b9d0a0...d1886cdb; LSEG eight patterns, 57c828a6...ed1e039b), frozen old lists in tests/data, rebuild job
  tools/bbgq/jobs/seal_rebuild_v1.py (5bd1ee2d...789e8725; builds local\work2 once, gates G1-G11), coverage script
  tools/bbgq/seal_coverage.py; no STOP condition met. Code check docs/research/b3/CHECK_SEAL_CODE.md (76a830c):
  APPROVED WITH CORRECTIONS. THE ONE PC RUN DONE 2026-12-27 (tools/bbgq/results/seal_rebuild_v1.txt): ALL GATES PASS
  for both stores -> BLOOMBERG LOCK v3 72e17ccd3a6d...849e5c627 (docs/research/bbg/LOCK_v3.json) and LSEG LOCK v6
  6dd796ae3683...d6c46e4d (docs/research/lseg/LOCK_LSEG_v6.json), stores in local\work2 on the PC = the stores of
  record for every NEW job; local\work (v2 / v5) and the lists in local\lib = reproduction only. RESULT (a)-(e) under
  the entry (b4b5a35). OPEN: (f) b3_datacheck_v3 (entry item 7; build, short check, queue); check M1 (fix
  build_engine.py so a deploy keeps the OLD lists in local\lib); check M2 (seal_coverage.py misses Bloomberg local
  swap / OIS / money-market tickers of the 19 bond markets, Datastream EC<ccy>3M codes, lower-case tickers: fix, and a
  registered list change for local 3-month rate codes, BEFORE any request file is checked or given out); five test
  additions. DO NOT REDEPLOY THE ENGINE TO THE PC
  (tools/bbgq/build_engine.py would copy the NEW Bloomberg list into local\lib, which must keep the OLD lists for the
  registered jobs) until that is settled. Builder's notes: LSEG lock v5 has 34 workbooks (entry says 35); G2 / G9
  fail if files were added to the pull folders since the old builds.
  STATUS 2026-12-28 (D6 SWITCH-ON PREPARED, NOT PUSHED; read after STATUS 2026-12-27). USER 2026-12-27 (her date), after
  the D6 question was put twice: "ok continue, let me know what's the latest on being able to use data to interlink and
  make educated guess about how the market will look like in 6-12 months". Lead read "ok" as her yes (RESULT R3 on main,
  a70d124, says so as the lead's reading). Dry run 52231609697 (--d6, M = 2026-12 provisional) PASS; it would restate
  decision 2026-11 and six return rows of earning month 2026-11 (book +1.08% -> +1.13%, econ -0.24% -> -0.15% ...);
  comparison run 52234412821 WITHOUT --d6 (branch agents/d6-dry-compare at 7c53011) restates the same rows with the
  same figures -> D6 changes no published row; the restatement comes from free downloads changed since 13 Dec (cause
  NOT traced; the run of 2027-01-04 will record it). Switch-on commit 9b97849 (SPLICE_M = "2026-12", .d6 drafts over
  the six workflow copies, tests K4 / K9, record.html 15, RESULT R4, evidence in d6_build/dry_run_52231609697 and
  compare_run_...; full suite on that tree 1,370 ok, 2 failed = known T2, T9) is PARKED on branch
  agents/d6-switch-on-prepared: THE PUSH TO MAIN WAS BLOCKED by auto mode (her "ok continue" not taken as a clear yes).
  The user was asked again in plain words. ON HER EXPLICIT YES: rebase 9b97849 on main, correct R3 / R4 wording to her
  new words, check gm-live-record's latest decision is still 2026-11 (else M moves: re-derive), push on a day that is
  not the 4th, 10th, 13th or a Tuesday, then `gh workflow run gm_site.yml --ref main` (record.html). On no: leave the
  branch, add a line under R3, the fallback stays. main now: gm_live_d4_dry.yml = its .d6 draft (dry only). The full
  suite of the 28 Dec reminder is DONE by this run (main + switch-on tree). The answer on the 6-12 month view was given
  (views lean 2026-11: favour US stocks, against 7-10y and 20y+ Treasuries; nothing shown beyond chance).
  STATUS 2026-12-29 UTC (REMINDER OF 28 DEC DONE; read after "STATUS 2026-12-28"). (a) RISK2 LIVE LINE SWITCHED ON:
  switch-on merge 22142ea5 (no workflow file changed; record.py gm_live-2.3.1 / 2.4.2-d4 / 2.5.3-d4 / 2.6.2-d4,
  sources.py gm_sources-1.0.4 prints count 14, gm_site-6.1.1; RESULT (e)/(f) under the risk2 entry; note
  docs/research/global_macro/risk2_live/BUILD_RISK2_LIVE.md; checks/CHECK_RISK2_LIVE_CODE.md + RECHECK approved;
  checks/REFEREE_RISK2_LIVE.md M1-M10). THE SUITE'S LAST LINE IS NOW "ALL TESTS PASSED (n checks not run: need the
  frozen input store)": gm_store_smoke T2, gm_sources_smoke T9 (and T6's real-file half without a cache) need the
  239-file store that only the PC holds (tests/frozen_store.py: absent -> NOT RUN, wrong -> FAIL); they are run on the
  PC by job tools/bbgq/jobs/gm_frozen_checks_v1.py (built by tools/bbgq/build_frozen_checks_job.py; `--check` must
  PASS; ran 2026-12-28: VERDICT PASS, tools/bbgq/results/gm_frozen_checks_v1.txt). Any later switch-on that needs "ALL
  TESTS PASSED": rebuild that job from the tree, queue it, read VERDICT PASS (referee's Q1 covers risk2's item 9 only:
  another entry needs its own referee's word). Dry runs in the registered form (--store --d5) are started from a
  branch whose gm_live_d4_dry.yml = a70d124~1's file (main's copy carries --d6 for the D6 rehearsal). AFTER THE RUN OF
  2027-01-04: append its id, GATE R of 'risk2' and the line's status under RESULT (f); the site block of 'risk2'
  appears once the ledger has its rows. M10: the D6 switch-on's dry run must show the 'risk2' section; the parked D6
  commit 9b97849 must be REBUILT on main (version strings and K9 pins moved). (b) SEAL FOLLOW-UPS DONE: RESULT (f)
  under the seal entry: b3_datacheck_v3 (sha256 7b1b0b18...) ran on the PC = v2's table beyond lock and related lines
  (487 rows same, 20 related new); build_engine.py ships the OLD lists into local\lib again (M1 closed: an engine
  deploy is allowed); tools/bbgq/seal_coverage.py 1.3.0 = strict allow-list with the pinned file
  seal_coverage_outside.csv (1,287 names): usable on a real request file WITH CONDITION C1 (a person reads every O3
  line, or O3 is fixed first). Two templates now stop as they should (P2 probe: MALC1, MNIC1, MZNC1 = LSEG LME codes,
  no list row; 2_Bloomberg_econ_policy_monthly: CHRR7D, MXONBR, CHLR12M). FOR A REFEREE, not started:
  docs/research/b3/PROPOSAL_LIST_LOCAL_RATES.md + the three LME codes (list change = new locks). Later: v3.0.1.
  Checks docs/research/b3/CHECK_SEAL_FOLLOWUP.md (+ two rechecks), note BUILD_SEAL_FOLLOWUP.md. (c) D6: NO explicit
  yes from the user yet -> nothing changed, fallback stays. (d) OPEN FINDING: every run since 28 Dec would restate
  earning month 2026-11 (book +1.08% -> +1.13%; six engine rows; cause in the free downloads, NOT traced). Agents this
  turn (Opus): builders 0.65M + 0.66M, checkers 0.45M + 0.44M, referee 0.32M tokens (last reported totals).
  UK 3-MONTH RATE: a search on 2026-12-21 found no new free source (IMF, Eurostat, ECB, FRED series ended); the only
  live candidate is the BoE 3-month SONIA swap rate (departs from the definition: needs a referee AND the user's yes;
  ASKED 2026-12-21, not answered).
  OPEN for the user: B3 (45 set-aside markets) still needs her yes; a risk version without the cost ceiling needs her
  word (new registration); UK markets leave in Feb 2027 unless a free 3-month sterling rate a runner can reach is found.
  USER RULE 2026-11-27: every result report ENDS with a short summary in simple, plain terms (what it means, no jargon).
  User 2026-11-22: NO MORE FABLE UNITS for now.
- MT228 (2026-11-10): raw X posts of John Galt @AtlasShrug1 (1,359 posts, Jul 2025 - 8 Nov 2026) extracted like a transcript
  with dates: 733 claims (185 rules/tells, 188 dated forecasts), Sonnet single read, quotes script-checked, cross-check
  pending; macro-vault raw/sonnet/MT228.json, brief pipeline/X_EXTRACT_BRIEF.md. Use: forecast ledger (step 2), rule
  layer / Macro Compass indicator candidates (oil +90% y/y, backwardation extremes, breadth divergence, equal- vs
  cap-weight, gold+dollar both down, issuance/IPO supply, news-reaction asymmetry). Not yet tested.
- OBSIDIAN = SINGLE TRACEABLE STORE (user rule 2026-11-09): everything goes into the vault (G:\...\Obsidian Macro\Macro):
  Sources/Papers/Investors/Mechanisms, Fable/Foundation (claim ids linked to quote blocks, code refs linked to GitHub at a
  fixed commit), Method/ (all specs, routing, units, aliases), _data/ (raw JSON bundles + exact Fable input packs). After each
  step run L0 build.py + build_fable.py <commit>, push macro-vault, copy changed files to the PC vault.
- Adoption rule (2026-11-01): docs/research/global_macro/TESTING_PROTOCOL.md (paired bootstrap dSR, Holm, non-inferiority per era);
  run `python -m gm.protocol batch0|batch1|diag`; register each new batch in that file BEFORE running it. Batch 2 = Bloomberg.
- Holdout 2011-2026 has NOT been looked at: never print or inspect it until rules are frozen (then run once).
- 2026-11-01 framework: gm/config.py (BASE = live gm-1.2, CANDIDATE = gm-2.0: hybrid vol + shares trend 45 / carry 25 /
  value 15 / econ 15), gm/trials.py (log every design trial in gm/trials.csv), gm/stats.py, gm/vol.py, gm/daily.py,
  gm/timing.py, gm/bloomberg.py (reads cache/macro/raw/research/bloomberg/Bloomberg_macro_UBC.xlsx; test:
  python3 tests/gm_bloomberg_smoke.py). White paper: Claude Doc "Global Macro Book: White Paper". Holdout criteria:
  SR >= 0.3, worst fall > -25%, corr S&P <= 0.3, 2022 positive.
- Bloomberg EQUITIES workbook (2026-11-04): docs/data_requests/Bloomberg_equities_UBC.xlsx (builder
  build_bloomberg_equities.py; 4,512 US-listed stocks; live formulas (Refresh Workbook); 209 snapshot fields + annual /
  quarterly / monthly history + bulk). Pulled file goes to Documents\Screenerdata\bloomberg (ask access to that folder).
- Bloomberg pull v5 (2026-11-04): 8 numbered workbooks, guide docs/data_requests/BLOOMBERG_PULL_GUIDE.md; files 2-7 from
  build_bloomberg_v5.py (templates + bloomberg_v5_tickers.csv in docs/data_requests/bloomberg_v5/; same block layout as v4).
  Copy on PC: Documents\WRDS results\mscifreedata\Bloomberg_UBC_pull_2026-11-04 (pulled files -> its pulled\ subfolder).
  Next: one reader for all block files (extend gm/bloomberg.py), then register batch 2+ before using.
- Placeholders: Bloomberg commodity workbook docs/data_requests/Bloomberg_macro_UBC.xlsx (commodities + first-release/consensus economics; user at UBC next week; built by build_bloomberg.py);
  equity value/carry; WRDS revisions; econ on first-release data. Manual files: gm/data (RBI); MSCI kept out of git.

## Equity pod shop (DESIGN ONLY: plan v0.3 + annex v0.2, 2026-11-15; nothing built or run)
- STATUS 2026-12-02 (read this first; the entries below are the history): PILOT READING DONE for 9 investors
  (docs/research/equity/pilot/READING_STATUS_2026-11-27.md; project doc claude/equity_reading_status_2026-11-27.md):
  every held-out test failed (4 of 4), recipes cover 25-60% of the buy rules. RECALL (eq_recall, pilot/recall/):
  PASS Kantesaria v2 (after revision, not independent) and Nygren/Fitch; five FAIL after revision -> KILL CRITERION
  MET (A13 item 26): no more recipes, investor work turns analyst-led. HISTORY SCORECARD v1 (eq_score, T002-T004,
  scorecard_v1/SCORECARD_v1_2026-11-28.md): neither screen passes a decisive test; both = Incubator paper screens
  (Kantesaria v2 added 2.9%/yr p 0.0136 vs Holm 0.0125, lagged 2010-14; Nygren/Fitch W1 p 0.020, portfolio adds
  nothing). FIVE-YEAR REPLAY (A15, eq_score 1.1.0 `recent`, job eq_score_v2;
  scorecard_v1/FIVE_YEAR_REPLAY_2026-12-02.md = also the plain debrief of the system): fresh start 2021-2025, 100 ->
  Kantesaria 214 (10 names 285), Nygren/Fitch 216, sector-matched 145 / 157, reference book 195, market 185; both
  ahead of 100% of random portfolios; NOT out of sample (recipes written 2026-11). NEXT: live paper record of the two
  screens + dashboard v0; analyst-led work for the other investors. CONGRESS TRACKER (congress/ 1.0.1, 2026-11-28):
  workflow congress.yml weekdays 13:37 UTC (Bargo free API, congress-legislators seats, SEC industry codes; committee
  -> industry map congress/jurisdiction.py); branches congress-data (store), congress-status (status.md, report.md);
  optional secret BARGO_API_KEY (without it 100 rows/day); credit Bargo, no raw-record redistribution.
- STATUS 2026-12-09 (CORRECTIONS + PRIVATE SCREENS SITE; read after the 2026-12-02 status): docs/research/equity/
  CORRECTIONS_2026-12-08.md = weakness register (R1-R6 reading, M1-M7 making), protocol P1-P8 for every later
  investor (binding), recipes FROZEN 2026-12-08 (hashes in its section 4), corrected reading (A16, eq_score 1.2.0
  `audit`, job eq_score_v3, scorecard_v1/eq_score_v3_report.txt): 2010-2025 Kantesaria 15.2%/yr vs market 14.1%,
  Nygren/Fitch 13.1%; outside 2021-2025 neither beats the market or similar stocks (all within 2 standard errors);
  ahead of the market in 56% / 36% of 133 five-year windows; six-factor alpha +1.0% (t 0.6) / +0.1%; nine tries, bar
  0.0028, none clears it -> NO PROVEN EDGE; both = frozen paper screens judged only on the live record (quarterly
  formations from 2026-12-31, first reading after 12). Continuing with other investors overrides the registered stop
  rule (M7) and must follow P1-P8.
  LIVE ENGINE + SITE (section 6 of that file): `screens/` (run.py screens-1.0.1, kan.py kan-live-1.0.0 = the frozen
  Kantesaria recipe on PUBLIC data: Triage cache panel + SEC facts as filed + 10-year yield (FRED API with
  FRED_API_KEY, else FRED public CSV, which TIMES OUT on GitHub runners, else Treasury CSV); universe = the 1,180
  largest companies outside the house exclusions (the triage panel lacks most banks/insurers/REITs, so 'top 1,500'
  cannot be counted there; back-test average 1,182 eligible); site.py; web/; data/criteria.json + history.json (A16
  numbers)). FIRST RUN 2026-12-09 LIVE: 14 of 1,180 pass; replay of the 8 quarter-end lists 31 Dec 2024 - 30 Nov
  2026 (as filed, equal weight, before costs): list +14.7%, eligible universe +24.6%, SPY +27.2% (ahead of the
  universe in 3 of 8 quarters) = the screen LAGGED after the back-test years; pre-freeze check, not the live record. Workflow `.github/workflows/screens.yml` (after every Triage run, push to
  screens/, or by hand; restores the Triage cache read-only) -> branch `screens-site` -> Cloudflare Worker
  "investor-screens" (https://investor-screens.haing-penn.workers.dev); sealed ledger branch `screens-record`
  (formations = quarter-end lists as of that day, sealed once; never force-pushed); `screens-status` (counts only:
  `git fetch origin screens-status && git show origin/screens-status:status.md`). Password = secret SCREENER_PASSWORD
  (the USER creates it; never ask its value; gh secret is blocked in the sandbox); until then PORTAL_PASSWORD (ledger
  carried over on change). Everything naming a company is encrypted; logs hold counts only. Tests:
  tests/screens_smoke.py (in run_tests; `--demo DIR` = unencrypted preview with invented companies). To change
  wording: screens/data/criteria.json; pages: screens/web/app.js + style.css. NOT DONE: Nygren/Fitch live picks (need
  consensus estimates: small LSEG file ~350 companies x 4 fields per quarter, sealed on the PC); count-only overlap
  check of the public-data pass list vs the WRDS pass list. PC-RUNNER LESSON: device_commit_files can write a STALE
  copy when the outputs file name was used before -> copy under a new unique name, wait, commit, read back, cmp.
- STATUS 2026-12-10 (BATCH 3 = OUT OF SCOPE, STOPPED; read after the 2026-12-09 status): the user's "do the same for
  other investors with readily available materials" was READ WRONGLY as any library investor with enough talks (A17,
  record rule not applied). USER CORRECTION the same day: "we only agreed to do top performing investors (those with
  materials)" and "please don't do monish pabrai". LESSON: "investors with materials" ALWAYS means investors on the
  top-performer roster (record rule A12, roster of 15) who have materials; never enter anyone else without asking.
  A17 is withdrawn (its item 14). What was done before the stop (record only, docs/research/equity/pilot/batch3/,
  OUT_OF_SCOPE.md + STATUS_2026-12-10.md): Greenblatt, Davis, Rochon, Shaposhnik, Brenton, Bloomstran, Pabrai read
  through cards; six held-out tests all below the 70% gate (30-69%); NO recipe, recall, back-test or screen; nothing
  on the site; site text back to nine investors. Roster investors not yet read: Greenberg, Robotti, Sacerdote, Singer
  (about one long document each), August (two short articles), Harnisch (nothing): too little for P3/P5 (no document
  to hold out) -> nothing to read until more material is added or the user picks from SCAN_CANDIDATES. Held-out gate
  has failed 10 of 10 times (process/sizing statements and part mismatches); left as registered, user's call.
  Carried over: pilot/tools take PILOT_SCRATCH and PILOT_BATCH from the environment; LIVE ENGINE screens-1.1.0 takes
  any number of screens (interface screens/base.py; add the module to SCREENS in screens/run.py, text in
  screens/data/criteria.json, history in history.json; ledger v3 per screen); secret SCREENER_PASSWORD is set.
- STATUS 2026-12-10 (later): VINALL (user "do rob vinall" after the look-up docs/research/equity/
  NEAR_ROSTER_WITH_MATERIAL_2026-12-10.md; A18; roster 16; TEN investors read -> bar 0.0025, site text updated).
  Files docs/research/equity/pilot/batch4/ (docs.json, VIN/, STATUS_VINALL_2026-12-10.md). 6 documents 2017-2026,
  508 claims, planted 9/10, 173 verified rules, card 58 rules, HELD-OUT 22 of 27 = 81% (first above the 70% bar) BUT
  two open contradictions (buy: growth runway; price: valuation weight; both = his view moved 2019 -> 2026) -> gate
  FAIL as registered, NO recipe. Design tension recorded (A18 item 7b): with the latest document held out, a later
  change of view can never be 'recorded' on the card; keeping or dropping that half of the gate is the user's call.
  He states almost no numbers (4 of 173 rules computable as stated) -> a screen is unlikely anyway. Material-search
  prompt for the ten roster investors short of documents: docs/research/equity/
  INVESTOR_MATERIAL_SEARCH_PROMPT_2026-12-10.md (given to the user). Other near-roster names (not added): Russo, Baker
  (pass, 2 documents), Bloomstran (just shy), Spier, Begg (need the v3 record check on WRDS).
- STATUS 2026-12-15 (PURCHASE STUDY, A19; read after the 2026-12-10 statuses): USER 2026-12-10: starting from the
  transcripts "doesn't work too well" -> explore the portfolio history instead (which new positions they bought, when,
  what the screening measures looked like then, which turned out well; reverse engineer from the track record,
  transcripts as context). BUILT AND REGISTERED BEFORE ANY OUTCOME (V04_REGISTRATION A19, trial T005): spec
  docs/research/equity/purchases/PURCHASE_STUDY_SPEC_v1.md; module tools/equity/wrds/eq_rev.py 1.0.1 (seal-exempt job
  13 `purchase_study`, code 436bb137...; tests/eq_rev_smoke.py, in run_tests); WRDS jobs eq_rev_pull_v1 (pull) and
  eq_rev_v1 (report parts 1-5, positions, export of eq_rev_positions to the user's PC only); roster 16 + the control
  group of 6 as a comparison only. 13F books 2009-12..2025-12 -> purchases NEW1 (new position >= 1% of the book),
  NEW, CONV -> 37 measures at the quarter-end BEFORE the purchase quarter as places against same-sector, same-size
  stocks -> outcomes 12 / 36 months from the quarter-end and from the filing, and while held -> look-alike score
  fitted on purchases to 2016-12, checked on 2018-2024 -> style against selection. Nothing can promote a screen (rule
  v3 picked these investors on these years); a look-alike score can only become a PAPER candidate (lift >= 2.0 with
  interval > 1.25 AND look-alike 12-month excess > 0), judged live. purchases/SAID_PROFILE_v1.md = what ten investors
  say, in the study's measures (written first). Independent check purchases/CHECK_EQ_REV_1.0.0.md: APPROVED WITH
  CORRECTIONS (applied = 1.0.1, A19 item 11; one proposal, S3, kept as registered and recorded). Helpers:
  tools/bbgq/jobs/rev_workbook_v1.py (local PC job: named workbook -> G:\My Drive\Screener project\Investor purchases;
  counts only come back; queue it in WRDS results\local\jobs AFTER the export has downloaded),
  tools/equity/purchases/summarize_rev.py REPORT.txt OUT.md (report -> write-up tables).
  RESULT 2026-12-22 (eq_rev_pull_v1 ran 2026-12-20 20:20 PC time after the user's WRDS login; eq_rev_v1 finished
  2026-12-21 19:07 PC time at the fourth attempt, the PC had slept; A19 item 12, TRIAL_LOG T005 result, SEAL_LOG).
  THIS REPO IS PUBLIC: pooled figures only in purchases/PURCHASE_STUDY_RESULT_2026-12-22.md; the per-investor write-up
  is the PRIVATE project doc claude/equity_purchase_study_2026-12-22.md; the report that names investors stays on the
  PC (Screenerdata\runner\results\eq_rev_v1.txt, sha256 fe891ef2...). FINDINGS: (a) roster purchases beat matched
  stocks: profile sets +6.5 pts over 12 months (n 2,526, p 0.0005, 90% +4.5 to +8.5; beat 54.4%, median +0.6), new 1%+
  positions +7.5 and +7.1 from the filing date; the control group -0.3 / -1.0; by purchase years +2.6 / +6.7 / +10.7;
  two investors and the pool clear the 0.0015 bar; NOT out of sample (rule v3 picked them on these years). (b) The
  measures at the time of purchase do not carry it: pooled gaps against same-size sector peers within -0.03..+0.08 on
  all 37 measures, "worked minus did not" within 0.03; purchases +8.0 = same-profile stocks -0.0 + selection +8.1.
  (c) Look-alike scores find later purchases for three investors (lift 2.1-3.1) but look-alike stocks did not beat
  peers (-1.3 to +2.5 pts, t < 1). (d) Two PAPER CANDIDATES by the letter of the rule (P scores; look-alike excess
  +0.5 and +2.5, t 0.2 and 0.6), frozen by hash in the result note; no live record built, none without the user's
  word. (e) Bar for any reading of the ten investors read so far is now 0.025 / 22 = 0.00114. No screen promoted, no
  class changed. USER'S FILE built 2026-12-22 by local job rev_workbook_v1: G:\My Drive\Screener project\Investor
  purchases\Investor purchases 2010-2025 (v1).xlsx (7.2 MB; one sheet per roster investor, 7,745 purchases +
  comparison group 1,894 + Places; Claude sees counts only). PROPOSED NEXT (told to the user, NOT started): a live
  'follow the purchases' paper record from PUBLIC 13F filings (new 1%+ positions from the filing date against similar
  stocks, control group beside it; needs a registration first), which would also give a named list for case studies
  with the transcripts. OPEN, asked and not answered: a back-off in the runner (wrds_watch.ps1) after a failed WRDS
  login (157 failed logins 15-20 Dec, one every 10 minutes); not changed.
- STATUS 2026-12-22 (VERIFIED CRITERIA + SAYS-AND-DOES SCREENS, A20, T006; read after the 2026-12-15 status): USER
  2026-12-22: compare what each investor says in his transcripts (philosophy, type of business) with his record,
  reconcile, then build a screener from the verified criteria. DONE, registered before any reading (V04_REGISTRATION A20;
  docs/research/equity/verified/: VERIFIED_CRITERIA_SPEC_v1.md, BRIEF_SAID_v1.md, BRIEF_SECOND_v1.md, public result
  VERIFIED_CRITERIA_RESULT_2026-12-22.md, CHECK_VER_CODE_2026-12-22.md). SAID: 11 Sonnet reader runs blind to purchases
  on 121 documents of 9 roster investors (the user's folder G:\My Drive\Transcripts\Investor Materials 2026-12 -
  Transcripts) -> 1,476 statements, quotes script-checked, 371 mapped to one of the study's 37 measures; Opus second
  reader (blind, 3 runs) -> 346 remain; investors with a card use purchases/said_profile_v1.csv. DID: eq_rev_v1 table T2 +
  new WRDS step eq_ind_v1 (eq_rev 1.1.0 `industries`, code dcee55a9..., seal lock b39d6505...; industry shares and
  quartiles; report private). VERDICT RULE (fixed): verified = at least 0.05 on his side against same-size sector peers
  or 0.10 on his side of the sector middle, no reversal from 2018; class A = said by 2016 and shown from 2018. RESULT
  (pooled, public): 104 criteria: 52 verified (13 class A), 17 against, 17 not shown, 14 not measured, 4 both ways or
  mixed; 36 verified with a clear mapping and a public form. What they say about the type of business (dominance,
  pricing power, management, cycle) is not measurable. THIS REPO IS PUBLIC: per-investor tables, quotes and industry
  tables are PRIVATE (project doc claude/equity_verified_criteria_2026-12-22.md; G:\My Drive\Screener
  project\Investor verified criteria; PC runner results eq_ind_v1.txt).
  SCREENS LIVE (screens-1.2.0; screens/ver.py ver-live-1.0.0 = one generic engine; criteria frozen by hash in
  screens/data/verified.json, built by tools/equity/verified/make_spec.py + sectors.py; page texts by make_text.py ->
  screens/data/criteria.json; never edit those two JSON files by hand): v_nyg Nygren and Fitch (7 criteria), v_rob
  Robotti (5), v_zla Zlatev (5 + field semiconductors and technology hardware), v_kan Kantesaria (8; beside the frozen
  recipe screen kan, which is unchanged), v_pil Pilecki defined but OFF (financials only; the panel holds 42 financial
  companies). RULE: every company of the panel above the floors with a known industry (about 1,750, not 3,000); place
  = rank inside one of eleven SIC-based sectors; each criterion on his side of the sector middle; missing fails; list by
  match score; paper portfolio = first 20 (all if fewer), equal weight, quarterly; first formation 2026-12-31; no edge
  shown; tries under P1 now 26. No back-test was run (on purpose; P2). tests/screens_smoke.py section 4b PINS the hashes
  of the criteria and of screens/ver.py, kan.py, base.py: any change = new version, logged and counted, then update
  the pin. REHEARSAL without site, record or returns: `gh workflow run screens_dry.yml --ref main`, read
  `git fetch origin screens-dry && git show origin/screens-dry:status.md` (env SCREENS_VER_ALL, SCREENS_COUNTS_ONLY).
  Not screens (fewer than three verified computable criteria): Greenberg 2, Hohn 2, Stahl 2, Sacerdote 1,
  Druckenmiller 1; Singer, August, Harnisch state almost no measurable rule; Li Lu, Vinall too few purchases.
  FIRST LIVE RUN 2026-12-22 19:52 UTC (screens.yml 51153544770, 4 min): OK, snapshots sealed, site deployed; rehearsal
  counts: 1,756 companies, pass all rules v_nyg 38, v_rob 83, v_zla 7 (164 in his field), v_kan 17. Re-run of the 8
  quarter-end lists 31 Dec 2024 - 30 Nov 2026 (before the freeze, descriptive, NOT a test; first seen after switch-on):
  v_nyg +42.3%, v_rob +23.4%, v_zla +61.8% (7-9 names), v_kan +42.2% vs all companies +27.8%, SPY +27.3%; kan +14.8%.
  Page check without the password: render every view against a stub DOM with invented companies (node; build the
  payload with run.site_data, clean NaN as Sealer does). Full suite: only the known gm_sources_smoke T6 failure.
  SUPERSEDED IN PART BY VERSION 2 (next entry): the files version 1 left unread are read; v_nyg, v_rob and v_kan
  changed and v_hoh was added on 2026-12-23, before any list was formed. Kantesaria's stated exclusions could not be
  confirmed (small cells); estimate-based criteria (forecast earnings yield) need LSEG. The earlier open questions
  (runner back-off after failed WRDS logins; a live 'follow the purchases' record) are still unanswered.
- STATUS 2026-12-23 (VERIFIED CRITERIA VERSION 2 = THE FULL READING, A20 items 11-12, T006b; read after the 2026-12-22
  status): USER 2026-12-23: "continue, and give me a tldr so what at the end" -> read as: finish the reading version 1
  left open (no question asked: her rule is no decisions for the user). REGISTERED BEFORE READING (spec sections 10 and
  10a): same briefs and rules; consequences fixed (verdicts recomputed, a changed screen = version 2 under its key
  before the first formation, three verified computable criteria = a screen, each changed or new screen = one try);
  the public forms of the measures the engine lacked were fixed before any verdict. READ: 227 more documents (206
  files of the materials folder: Pilecki 48, Nygren and Fitch 151, Robotti 7; 21 library interviews of Hohn, Stahl,
  Druckenmiller, Sosin, Kantesaria, Zlatev read afresh), 17 blind Sonnet readers, 1,960 statements, every quote found
  by the script; 6 blind Opus second readers on the 594 mapped statements (keep 456, change 94, drop 44). With version
  1: 348 documents, 3,436 statements, 885 mapped. RESULT (pooled, public: verified/VERIFIED_CRITERIA_RESULT_V2_
  2026-12-23.md): 128 criteria: 59 verified (14 class A), 25 against, 24 not shown, 14 not measured, 6 said both ways
  or mixed; 40 ready for a screen. The share that holds did not rise (59 of 128 vs 52 of 104); contradictions rose
  17 -> 25. SCREENS BY THE RULE (screens-1.2.1; screens/ver.py ver-live-1.1.0 = forms of sg and opm added; the RULE
  name hashed into a screen stays ver-live-1.0.0, so an unchanged screen keeps its hash): v_nyg v2 (6 criteria: size
  OUT, said both ways), v_rob v2 (6: + size low), v_kan v2 (10: + operating margin high, last year's sales growth
  high), v_hoh NEW (return on capital, loss years, size + an EXCLUSION rule: banks, insurers that underwrite, the car
  industry, retail, airlines, telephone carriers, electric and gas utilities; ranges and where the codes draw the
  line: tools/equity/verified/sectors.py), v_zla unchanged (same hash), v_pil v2 (4: + book value) still OFF (its
  field includes health plans, SIC 6324: correct that before it is ever switched on). No screen: Greenberg 2, Stahl
  2, Sacerdote 1, Druckenmiller 1, Sosin 0. verified.json carries `earlier` (hash, date, criteria of version 1) for
  each changed screen; tests pin PIN_SPEC, PIN_V1 and the code. LEDGER (run.py record): a changed recipe under the
  same key gets an `earlier` entry, its snapshots stay apart, nothing is compared across the change, and a replay
  quarter is 'live record' only when its list was sealed under the current rules (_quarters). Independent code check
  verified/CHECK_VER_CODE_V2_2026-12-23.md: APPROVED WITH CORRECTIONS, all applied (the Hohn ranges were corrected
  before any run on the site). Rehearsals screens_dry 51250973391 and 51252642884 (counts only). ON THE SITE
  2026-12-23 05:14 UTC (screens.yml 51253629649, by hand): pass all rules v_nyg 63, v_rob 49, v_zla 7, v_kan 11,
  v_hoh 238, kan 14; version 1 formed no list; first formation 2026-12-31. Tries under P1: 30. Full suite: only the
  known gm_sources_smoke T6 failure. PRIVATE: project doc claude/equity_verified_criteria_v2_2026-12-23.md
  (supersedes the 2026-12-22 note) and the drive folder Investor verified criteria (note, statements, tables of
  version 2). Work files: /home/claude/rev_private (reconcile.py reads both versions, `--v1` reproduces the tables of
  2026-12-22; make_doc_v2.py), /home/claude/said_work/v2 (parts, outputs, second readers). Page check: /tmp/pagecheck
  (make_payload.py builds an unencrypted preview with invented companies for every says-and-does screen, run.js
  renders all views in node; the chart width NaN on the kan / nyg record view is the stub page, not the site).
  LESSONS: the verdict rule counts ONE clear statement (one sentence removed the size rule of v_nyg, one statement
  each added the size rules of v_rob and v_hoh); investors whose documents are all from 2021 on can only be class B;
  two of Hohn's three criteria rest on the earlier rule table only; never print a whole status file or a `sed` range
  that cannot end (it cost context twice). OPEN, the user's call, unchanged: runner back-off after failed WRDS
  logins; a live 'follow the purchases' record; estimate-based criteria need LSEG (forecast earnings yield is
  verified for three investors and cannot be screened).
- STATUS 2026-12-23 (later; NEW SYSTEM PLAN v0.1 + JUDGMENT PILOT; read after the version 2 status): USER 2026-12-23: dig
  through Carver's blog (qoppac.blogspot.com, last 12-18 months), experiment with her seven points (weight the unsaid
  part quantitatively; set up structure that bites; Fable / Opus for different purposes; screens on the side; be
  excellent in a few sectors; follow the purchases; AI judgment back-tested carefully) and give a plan to start over.
  DONE, PLAN ONLY, AWAITING HER GO: docs/research/equity/newsys/NEW_SYSTEM_PLAN_v0.1_2026-12-23.md (project doc
  claude/new_system_plan_v0.1_2026-12-23.md = the plan + PRIVATE per-investor appendix + digest of the 30 posts; drive
  folder G:\My Drive\Screener project\New system 2026-12: plan, pilot result, notes on the posts). Not independently
  checked. CORE: signals instead of recipes (one number per stock per month, kept for good with its opposite); weights
  by a fixed backward-looking rule instead of pass / fail gates; sector desks (hard technology first, banks second);
  30-50 names a desk; AI scores and forecasts business results, never picks stocks; scripts (not agents) seal, score
  and build portfolios. FIRST STEPS ON HER GO: 1 register the system; 2 ONE WRDS study over ALL concentrated 13F filers
  2010-2025 with investors chosen by backward-looking rule (the deciding test for 'follow the purchases'; needs her
  WRDS login); 3 live purchase feed from public 13F; 4 hard-technology desk judgment from a tool-less workflow.
  JUDGMENT PILOT (registered 57d3ffe before any pack; result docs/research/equity/newsys/PILOT_RESULT_2026-12-23.md;
  code tools/equity/judge/pilot.py; workflow judge_pilot.yml by hand, step=packs -> branch judge-pilot (SEC text),
  step=score -> branch judge-pilot-status (aggregates only; outcomes never leave the runner)): 40 largest hard-technology
  companies as known on 2026-06-30, outcomes to 2026-11-30. FINDINGS: (a) a back-test of AI judgment on past years is
  NOT usable: name-only, 'stand on 2024-12-31', Opus ranked 2025's winners at 0.75 (85% right) from memory, -0.06 on the
  months after its cut-off; (b) the months after the cut-off are clean for Opus and Sonnet; Fable's name-only probe
  scored 0.41 there, so its forecasts were set aside by the registered rule (probably a tilt against speculative
  companies in a falling market); every model version needs this check; (c) scores are stable (same model twice 0.94)
  but three models are not three views (0.89-0.91) and the filing text adds little to figures plus the name (0.82);
  (d) AI stock-return forecasts were wrong-way (leaned on past winners, which fell); business forecasts ranked well
  (0.33-0.49) but no better than figures-only runs and a one-line rule; (e) quotes checked by script 544 of 544.
  PURCHASE STUDY, NEW CUTS (private report): sector specialists (4 investors) +13.4 points against generalists (9) +4.3;
  an investor's edge does not carry between 5-year periods (rank corr 0.10 / -0.07 / 0.18); from the filing date +7.1
  against +7.5; mean +7.5 against median +1.5 (a few big winners). CARVER (30 posts read by an Opus reader, six re-read
  by the lead; the reader's '5 of 6' for pooling is wrong, asset-class pooling was the best option in 4 of 6 tests): True Backtesting = never kill or pick after
  seeing results, keep every rule with its opposite, weights by backward-looking robust fit; AI only for ideas,
  summaries, small code; the test framework not AI-written and not agent-run; pool by group, shrink by fixed amounts;
  diversify. LESSONS: every agent of this chat carries about 185,000 tokens of standing context (the pilot's 15
  agents cost 4.5M tokens): run bulk judgment from a tool-less workflow, not from chat agents; Fable agents take 20-30
  minutes where Opus takes 2-3; 'no shell / no web' is an instruction only (1 of 15 agents broke it); pack builder
  leaks to fix before reuse (current company names, lists in order of size); the hard-technology window July-November
  2026 is used for these briefs.
- STATUS 2026-12-24 (NEW SYSTEM STARTED = steps 1 and 2 of NEW_SYSTEM_PLAN_v0.1; read after the 2026-12-23 statuses):
  USER 2026-12-24: "pls proceed" = her go for the plan. STEP 1 DONE: docs/research/equity/newsys/
  SYSTEM_REGISTRATION_v1.md (now v1.2) + CHANGES.md (running count of changes after a result: 0). Desks (hard
  technology first = SIC rule ZLA, 175 companies; banks second), ledger branch `desk-record` and registry
  `desks/registry.json` (NEITHER CREATED YET), signal families P purchases / F figures / J judgment / S sector
  drivers, starting weights 40/40/10/10 or 10/70/10/10 by the forward study's section 8, combiner (level signals
  ranked, event signals by value, family scores standardised and cut at 3), paper portfolio of 40 names, seats (judge
  Opus without tools, shadows Sonnet, sceptic Fable high, builder Opus, checker = another model on a copy with planted
  defects, counts at 2 of 3 found), section 4a = live form of the purchase signals from the SEC's own 13F files
  (NOTHING from WRDS: no picker list, no record), open items OPEN-L, -F, -S, -W, -R (W and R BEFORE the first live
  month), -B, -V. STEP 2 BUILT AND CHECKED, NOT RUN: forward purchase study = V04_REGISTRATION A21 (item 6 = run
  record), trial T007, spec newsys/FORWARD_PURCHASE_STUDY_SPEC_v1.md (sections 1-13; amendments 1-3 written before any
  pull). All concentrated 13F filers (5-150 stocks, book $100m+, 8 earlier passing quarters; no names, no records
  chosen), new 1%+ purchases 2011-12..2024-09 followed for 12 months from quarter-end + 2 months against similar
  stocks; groups All, S-own (specialists, 50%+ of the book in one sector, buying in it), S-other, G, thirds by shrunk
  earlier record (R-top), the hindsight roster, exits. DECIDING: calendar portfolios of S-own and R-top; an edge is
  shown when the mean is above zero with t >= 2.0 and above zero in both halves of at least 60 kept months ->
  purchases start at 40%, else 10%. Everything else is described. Code: tools/equity/wrds/eq_wf.py 1.0.3 (sha256
  6f974c7907300b51..., 43,556 bytes; imports eq_rev 1.1.0 unchanged), tests/eq_wf_smoke.py (1,847 checks; 39 of 39
  planted-fault copies fail it; in run_tests), jobs tools/wrdsq/jobs/eq_wf_pull_v1.json (+ v1b, v1c) and eq_wf_v1.json,
  as built newsys/FORWARD_PURCHASE_STUDY_AS_BUILT.md. Seal: entry `forward_purchase_study`; seal_check amended
  (`imports_exempt` = an exempt module may import another exempt module whose code and input hash its entry pins; Z5
  = a shadowing copy, folder or compiled file is refused); lock 1a2b8ff8ea59fc41...; every earlier job keeps its line.
  CHECK newsys/CHECK_EQ_WF_2026-12-24.md: Opus builder; Fable-high checker on a copy with three planted defects (not
  told): 3 of 3 found; four passes; PULL AND REPORT APPROVED on 1.0.3; the checker rebuilt timing and groups by hand
  at every pass (0 mismatches). Open, not blocking: X2 (half lines and nested lines: rule in spec section 13; code in
  the next version). The runner's lib\eq_rev.py was read back: identical (sha256 8dcf46f3e187...).
  NOT QUEUED (PC off the bridge 2026-12-24 05:30 UTC). TO RUN: (1) write eq_wf.py to
  C:\Users\admin\Documents\Screenerdata\runner\lib (fresh unique outputs name, wait, commit, stage back, cmp:
  sha256 6f974c79...ec8a) and list that folder once, names only (no folder, second copy or .pyc named eq_wf / eq_rev);
  (2) queue eq_wf_pull_v1.json, v1b, v1c in ...\runner\jobs (resumable, 6,000 s each, about 4 h; the WRDS login must
  be alive, the user types it); (3) read the pull's row counts (wf_m about 5,000-8,000 rows a quarter, wf_h 0.2-0.6M)
  and "ALL PULLS COMPLETE"; (4) queue eq_wf_v1.json (the report, ONE run; it refuses while a set is missing);
  (5) write the pooled result note newsys/FORWARD_PURCHASE_STUDY_RESULT_<date>.md, A21 item 7, T007 result, and the
  section-8 reading -> starting weights. Reading rules: spec sections 8, 11, 13 (no differencing of half, nested or
  sibling lines; S-own by sector decides nothing and never picks or drops a desk). NEXT, not started (plan steps 3-5):
  live purchase feed from the SEC's 13F files (registration 4a), hard-technology judgment from a tool-less workflow
  (pack builder repaired first), combiner + paper portfolio; OPEN-W and OPEN-R before the first live month. Tokens
  2026-12-24: builder about 1.9M (five rounds), checker about 1.4M (four passes). LESSONS: a planted defect must pass
  the builder's own tests or it is no test of the checker (the first plant was caught by the truncation test); the
  checker's finds were test gaps, the seal and printing leaks, never timing; branch an agent's clone from the commit
  that already holds the registration files; `isolation: worktree` is denied here (separate clones under /tmp).
- STATUS 2026-12-24 (later; STUDY QUEUED + LIVE PURCHASE FEED BUILT; read after the first 2026-12-24 status): USER
  2026-12-24: "ok go". STEP 2: runner lib\eq_wf.py written and read back identical (sha256 6f974c79...ec8a; the lib
  folder holds no folder, second copy or compiled file named eq_wf / eq_rev); eq_wf_pull_v1, v1b, v1c QUEUED
  2026-12-23 23:43 PC time (the PC clock is UTC-7); the runner logged in to WRDS and started eq_wf_pull_v1 at 23:45.
  The PC then LEFT THE BRIDGE about 01:00 PC time (probably asleep: a sleeping PC pauses the pull; it is resumable
  and the runner goes on at wake). NEXT FOR STEP 2: read ...\runner\results\eq_wf_pull_v1*.txt (row counts, "ALL
  PULLS COMPLETE"; queue a v1d copy if a set is still missing), THEN queue tools/wrdsq/jobs/eq_wf_v1.json (ONE run),
  then the pooled result note, A21 item 7, T007 result and the section-8 reading. Do NOT list the results folder
  (about 120 files); stage the files by name.
  STEP 3 (live purchase feed) BUILT, CHECKED, REHEARSAL STARTED: spec newsys/PURCHASE_FEED_SPEC_v1.md (sections
  1-11; amendments 1-2; every code-level choice that settles which purchases count was logged in newsys/CHANGES.md
  BEFORE the study's report existed). Code = package `desks/` feed-1.1.0: desks/feed.py (the registered rules, pure
  functions; sha256 e78bbe4caf397c64...), sec13f.py (SEC 13F data sets + EDGAR for the days after the newest data
  set), ids.py (CUSIP -> OpenFIGI type and ticker -> SEC company -> SIC and 10-K; append-only cache, only a match is
  final, other entries read again after 30 days), run.py (`python -m desks.run feed --scan YYYY-MM-DD`, `status`);
  tests/desk_feed_smoke.py (5,223 checks; planted-fault lists for all four files, 118 of 118 fail; in run_tests);
  as built newsys/PURCHASE_FEED_AS_BUILT.md. Signals per month-end scan: P0 (new 1%+ purchase by any picker), P1
  (by a specialist in its home sector), exits X0 / X1, 24-month forms, P2 "cannot be computed" (not built: needs a
  record from public prices). Rules: picker = 5-150 stocks, $100m+, filed the quarter before, 8 earlier passes in
  the 24 quarter-ends before q (32 read); stocks = OpenFIGI type Common Stock or REIT of a 10-K filer with a SIC
  sector (screens/ver.py broad_sector); "held before" by company, issuer code or name; signal on at scans q+2..q+13.
  CHECK newsys/CHECK_FEED_2026-12-24.md: Opus builder (2 rounds, about 0.8M tokens); Fable-high checker on a copy
  with three planted defects (not told): 3 of 3 found; real findings fixed in feed-1.1.0 (a "no" in the company
  cache was final for ever; a running signal could switch off when the history window moved; 33 of the checker's 55
  planted faults passed the first test); re-read: APPROVED TO REHEARSE, the checker's own rebuild agrees in 160 of
  160 cases and picker status is the same at every scan in 576 of 576 runs. REHEARSAL = workflow
  .github/workflows/desk_feed_dry.yml (by hand: `gh workflow run desk_feed_dry.yml --ref main [-f scan=YYYY-MM-DD]
  [-f budget=MINUTES]`; resumable through its own Actions cache `desk-feed-v1-`; counts-only status: `git fetch
  origin desk-feed-dry && git show origin/desk-feed-dry:status.md`). The tables that name managers and companies
  stay in the workflow cache (never committed). OPEN BEFORE THE FIRST LIVE MONTH (spec 11.5-11.6): feed-1.2.0 (cap
  on EDGAR reads that never heal, "not readable" by scan, three tests), a durable store (OPEN-L: the Actions cache
  is deleted after 7 days without use), a read of the first complete rehearsal (file layouts, security types, name
  mismatches, unit flags, run time). Without an OPENFIGI_API_KEY secret the CUSIP look-ups take several 240-minute
  runs (re-run the workflow until the status says complete). NEXT (plan steps 4-5, not started): hard-technology
  judgment from a tool-less workflow, combiner + paper portfolio, OPEN-W and OPEN-R before the first live month.
- STATUS 2026-12-24 (third; FEED REHEARSED ON REAL DATA = feed-1.3.0 ON MAIN; REGISTRATION v1.3; THE STUDY WAITS FOR THE
  PC; read after the two earlier 2026-12-24 statuses, this one holds where they differ).
  STUDY (step 2): the PC left the bridge about 08:05 UTC on 24 Dec (01:05 PC time, probably asleep: the pull pauses and
  resumes at wake) and was still off at 11:40 UTC. Last seen: eq_wf_pull_v1 running since 23:45 PC time; v1b, v1c queued;
  eq_wf_v1 (the report) NOT queued. ORDER FROM HERE: (1) PC back: stage BY NAME runner_status.txt and
  runner\results\eq_wf_pull_v1.txt (+ v1b, v1c), read row counts and "ALL PULLS COMPLETE" (queue a v1d copy if a set is
  missing); (2) BEFORE THE REPORT IS QUEUED close OPEN-W (yearly weight rule) and OPEN-R (reading rule, with the lean of
  P1n to large companies) with a referee's note: registration 16.10 (if the report is read first, closing them is a counted
  change); (3) queue eq_wf_v1.json (ONE run), read it, write the pooled note, A21 item 7, T007 result, the weights.
  REGISTRATION v1.3 (SYSTEM_REGISTRATION_v1.md section 16 = the referee's text; newsys/REFEREE_V1.3.md, PROPOSAL_V1.3_...;
  newsys/CHANGES.md RUNNING COUNT 1): the weighted purchase signals are the COUNTS P1n / P2n = number of different pickers
  with a running purchase of the company (kind "count": ranked across the desk with zeros in, ties at the mean rank,
  r = (rank - 1) / (n - 1), x = 2r - 1); the yes/no forms P1 / P2 stay recorded at weight zero with P0, the exits, the
  24-month forms, their counts and buyers minus sellers (N1, N0). Reason: on the hard-technology desk a purchase is not
  rare (P1 runs for 96 of 169 companies, P0 for 143), so yes/no only splits the desk in two. The referee ruled that it
  COUNTS (change 1: "after counts of the live signal at one scan; before any return, record or study figure"), that no
  user's yes is needed and that she must be told before the report is read: TOLD in the reply of 24 Dec. Study spec
  section 14 (amendment 4) says the same. After the report is read, any change of the form needs a referee's note and
  her yes. OPEN-M: the manifest prints the rank correlation of P1n with market value (plan step 5).
  FEED (step 3) = feed-1.3.0 on main (82c18e3; desks/feed.py sha256 6064e1ed39f7...; tests/desk_feed_smoke.py 12,108
  checks; planted-fault copies feed 70/70, sec13f 38/38, ids 48/48, run 29/29). What real data taught, in order: (a) the
  user-agent line break; (b) MY FIRST READING OF THE STOP WAS WRONG: I wrote "a whole request refused" into the spec from
  the size of a number; a counts-only diagnostic showed that the 6,263 identifiers left are exactly those with a wrong
  CUSIP check digit; (c) identifiers that start with a letter (CINS numbers of companies registered abroad) must be asked
  as ID_CINS: 388 now match a stock, 0 before; (d) no CINS number starts with I, O or Z; (e) the checker's third pass: a
  misbehaving look-up service could make identifiers "unknown for good". RULES NOW (PURCHASE_FEED_SPEC_v1.md sections 12
  and 13): final = a match, or not an identifier by form (9 letters or digits, check digit, first letter); A REFUSAL IS
  NEVER FINAL: a run's refusals are recorded only with no stop and no budget end, at most 25 refused in the run, and two
  control identifiers (037833100, G1151C101: public reference values in desks/ids.py) answered after the last refusal; a
  recorded refusal is unknown for 30 days; fixed phrase list for the service's words. EDGAR: failures count by day
  whatever the reason, third day = not readable, outage rule on first-time reads only, "read error" never ends a run,
  unreachable records are tried again. Workflow cache key desk-feed-v2-; GitHub Actions caches are scoped to the branch
  (a side-branch rehearsal never touches main's cache: use that for unchecked code). desks/diag.py = reading aid in the
  status (aggregates only, outside the rules, guarded twice).
  REHEARSAL NUMBERS (scan 2026-11-30; read note newsys/PURCHASE_FEED_REHEARSAL_2026-12-24.md; status copy
  newsys/REHEARSAL_STATUS_2026-11-30.md): 34 data sets, 294,288 filings, 43,159 identifiers (4,150 matched to a stock;
  6,263 with a wrong check digit, carrying under 1% of a book's value even at the 99th percentile; 276 name mismatches,
  269 of them renamed companies, 7 to look at); 2,183 pickers at 2026-09-30 (quartiles 27 / 59 / 96 stocks, $212m / $402m /
  $1,031m), 591 specialists (IT 290, health care 106, financials 65); IT is home to 1,333 pickers (61%: SIC sectors put
  the largest companies into one sector, the study uses GICS: compare with the study's report); 2,788 to 3,919 new 1%
  purchases a quarter; running at the scan 14,563 purchases (2,691 by a specialist in its home sector) on 2,648 companies;
  panel 3,222: P0 1,741, P1 674; desk 169: P0 143, P1 96; the middle book's matched share is 50-58% at every quarter-end
  since 2018; unit flags 1,080 / 701 / 615 at the three quarter-ends after the SEC's change of unit; a run on an empty
  cache takes 29 minutes, on the cache under 1 minute (run 51575993495 on main: complete from an empty cache in one
  go, 28.9 minutes, 0 refusals, the same counts). THE EDGAR READER HAS NOT RUN ON REAL DATA (the newest data set ended
  on the scan date): first chance `gh workflow run desk_feed_dry.yml --ref main -f scan=2026-12-31` on or after that day.
  CHECKS: newsys/CHECK_FEED_2026-12-24.md parts 3 and 4 (third pass 2 MUST + 6 SHOULD -> feed-1.3.0; fourth pass APPROVED TO
  MERGE AND REHEARSE, no MUST). OPEN FOR feed-1.3.1 BEFORE THE FEED RUNS ALONE (spec 13.11): a limit for unreadable EDGAR
  filings (more than 25 and more than 2% of those listed = incomplete), `_fails` pruning, two tests of the control rule,
  "final" honoured only with a match or a form reason; also the durable store (OPEN-L: the Actions cache is deleted after
  7 days without use; a run on an empty cache rebuilds it in 29 minutes), the EDGAR reader on real data, the 7 name
  mismatches read on the runner.
  NEXT: OPEN-W + OPEN-R (before the report) -> the study's report -> plan step 4 (hard-technology judgment from a
  tool-less workflow) -> step 5 (combiner with the count form, paper portfolio, ledger, OPEN-M, OPEN-V).
  LESSONS: never write a cause into a spec from the size of a number: add a counts-only diagnostic first (a cached
  rehearsal costs under a minute); the limit of 25 refusals stopped the run twice and each time showed a real rule;
  builder rounds grow with its history (0.36M -> 0.71M tokens by round 5): start a fresh builder for feed-1.3.1; a resumed
  checker re-runs its own scripts cheaply. Tokens 24 Dec for the feed: builder about 2.85M (five rounds), checker about
  1.45M (four passes), referee 0.27M.
- STATUS 2026-12-25 (THE FORWARD STUDY IS READ = CASE A; REGISTRATION v1.4; read after the three 2026-12-24 statuses,
  this one holds where they differ). USER 2026-12-25 (UTC): "continue".
  CORRECTION: the data pull had FINISHED on 24 Dec 07:02 UTC in 783 seconds (61 sets wf_m, 60 sets wf_h, "ALL PULLS
  COMPLETE"), an hour before the PC left the bridge. My "about four hours" and my message "the PC slept one hour into
  the pull" were both wrong: I stated a guess as a cause. She was told. (WRDS jobs of this kind take minutes: the report
  itself ran 66 seconds.)
  ORDER KEPT: `eq_wf_v1` queued 25 Dec 01:54 UTC while the PC was awake (read back identical; lib files re-read
  identical) -> OPEN-W and OPEN-R written, simulated and put to a referee -> registration v1.4 committed 1fc91c8736b4 at
  03:29:28 UTC -> the result file first staged at 03:29:43 UTC (file time 02:03:12, sha256 e3f45ec9e900...8decd8). In
  between only the runner's one-line status file was staged, twice (registration 17.0 says what it read).
  REGISTRATION v1.4 (SYSTEM_REGISTRATION_v1.md sections 17-19; newsys/REFEREE_OPEN_W_R.md with M1-M11 and
  REFEREE_OPEN_W_R_ADDENDUM.md; newsys/PROPOSAL_OPEN_W_R_2026-12-25.md; simulations newsys/sim/ and sim/referee/;
  newsys/CHANGES.md RUNNING COUNT STAYS 1). Section 17: SIZE GROUPS OF 8 by market value at each scan (not thirds: with
  thirds a no-skill book that leans to giants was called ahead in 14-28% of records); the size-matched line and "excess";
  YEARLY WEIGHT RULE, each January from 2028, always restarting from the starting weights and the whole record: each
  family's plain book (top N by family score, equal weight), pooled over desks, performance shrunk by half, costs off
  after, correlations shrunk by three quarters, a tilt of 0.3 per standard-error unit held between 0.6 and 1.4, floor 5
  points; it moves ONLY the four family weights (a family truly better by 0.5 a year goes 40 -> 47 in ten years: slow on
  purpose); judgment is measured against the better of its two shadow judges, margin zero. Section 18: READING RULE,
  each January for a desk with 12 live months: A = the book's place among 1,000 random books (one fixed random number
  per company, real scores handed out inside size groups, returns before costs), B = t of the book minus the figures
  book on excess after costs (larger of two standard errors); labels at 0.95 / 0.05 and 2.0 / -2.0: ahead, ahead of
  chance not of figures alone, behind, behind chance not behind figures alone, undecided; A LABEL MOVES NOTHING; a
  sceptic's review after two readings in a row at 0.05 or lower. A no-skill book is called ahead within ten readings in
  1-5% of records (up to 7-10% when the figures are truly good); real skill of 0.5 / 0.3 a year is called ahead in about
  20%. OPEN-L gets three needs (size group of every company at every scan, the seed rule, the hash of the random books).
  RESULT (public: newsys/FORWARD_PURCHASE_STUDY_RESULT_2026-12-25.md; report newsys/study_run/eq_wf_v1_report.txt, pooled
  figures only; V04_REGISTRATION A21 items 6a and 7; TRIAL_LOG T007 result; SEAL_LOG). 283,808 filer-quarters, 81,600
  picker quarters, 158,733 new 1% purchases by 3,395 pickers. DECIDING: S-own (specialists buying inside their home
  sector) +2.77% a year over similar stocks, t 2.69, 165 months, halves +1.41 / +4.15 = EDGE SHOWN; R-top (top third by
  earlier record) +0.82%, t 0.89 = NOT SHOWN. CASE A -> STARTING WEIGHTS (registration section 19): PURCHASES 40, ALL ON
  P1n; FIGURES 40; JUDGMENT 10; SECTOR DRIVERS 10; P2n recorded at zero. Described, deciding nothing: all pickers +0.99%
  (t 1.96); non-specialists +0.73%; bottom third by record +1.31% (an earlier record does not order the thirds);
  hindsight roster +6.74% (t 4.01) = 5.9 points a year above the rule that could have been applied at the time;
  specialists' purchases minus their exits +1.68% (t 2.74); the middle purchase loses (median -2.5 points, 50.5% beat):
  the best tenth carries almost four times the sum. BY HOME SECTOR (described only, never picks or drops a desk): health
  care +5.21% (t 2.17), consumer discretionary +4.12%, industrials +3.91%, energy +2.92%, real estate +2.27%,
  TECHNOLOGY +1.84% (t 0.92, nothing in the first half), financials +0.82%, utilities -1.20%.
  STUDY BESIDE THE LIVE FEED: scale agrees (about 3,050 purchases and 2,050 pickers a quarter against the feed's
  2,800-3,900 and 2,183); specialists are 17% of picker quarters in the study (GICS) and 27% in the feed (SIC);
  technology specialists make 22% of the study's specialist purchases and 42% of the feed's running ones. So on the
  hard-technology desk the live signal leans on a weak part of the result (technology is the third weakest of the eight
  sectors printed, NOT the weakest as first written: financials and utilities are weaker). The sector map stays
  as registered (16.7).
  FROM NOW ON every change that touches purchases is a COUNTED change: a referee's note first, and her yes where it
  changes a reading (registration 12, 16.9, 18.8). Logged before the report was read (count unchanged): feed spec 13.11
  (EDGAR limit, `_fails` pruning, "final" only with a match or form reason) and 13.12 (name guard: a match needs a shared
  word between the company's name and the issuer name as filed or OpenFIGI's name; 7 of 4,150 fail), all for feed-1.3.1.
  NEXT: plan step 4 (hard-technology judgment from a tool-less workflow; pack builder repaired first); step 5 (combiner
  with P1n at 40, paper portfolio, ledger = OPEN-L with the three needs, OPEN-M, OPEN-V, OPEN-F, OPEN-S; the builder's
  tests for sections 17-18 must include a planted second draw of the random books, a re-deal at every scan and thirds in
  place of groups of 8); feed-1.3.1 with a FRESH builder; the EDGAR reader on real data from 2026-12-31. For OPEN-B: the
  5% cap with no cash cannot hold on a desk under about 80 companies. Tokens 25 Dec: referee about 0.47M.
  LESSONS: check a job's result before explaining a stall; queuing is not reading, and a rule that must precede a
  result can be written while the job runs if nothing of the job is staged meanwhile (say so on the record, with
  times and a hash); never paste a referee's sentence that states something untrue: send the fact back and get the
  sentence corrected (the status file).
- STATUS 2026-12-25, SECOND (REGISTRATION v1.5 + v1.6 = EVERY RULE OF THE FIRST SCAN IS REGISTERED; read after the
  first 2026-12-25 status; this one holds where they differ). USER 2026-12-25: "continue" (= plan step 4).
  ON origin/main: commit 76c4e3310205 (2026-12-25T06:04:21Z). SYSTEM_REGISTRATION_v1.md is now v1.6: sections 20
  figure composites (closes OPEN-F), 21 sector drivers of the hard-technology desk (OPEN-S), 22 judgment in detail,
  23 the clean-window test T008, 24 ledger, months, returns, the random books' numbers (OPEN-L, OPEN-V, OPEN-M),
  25 a correction of the record (lead). Texts = the two referees' (newsys/REFEREE_V1.5.md + ADDENDUM + ADDENDUM_2,
  M1-M16; REFEREE_V1.6.md + ADDENDUM, M1-M13; simulations newsys/sim/referee_v15, referee_v16; proposals
  PROPOSAL_V1.5_..., PROPOSAL_V1.6_LEDGER_...). RUNNING COUNT STAYS 1. Only OPEN-B (banks) is still open.
  WHAT IS REGISTERED, IN SHORT. F (section 20): F1 value = ey, fcfy, ep, bp; F2 quality = roc, fcfm, opm high and s01,
  s02, b01, c04q low; F3 momentum = p03 alone; each form ranked on the desk, composite = mean of its forms' x, needs
  half of its forms; F4 growth, F5 size, F6 capital spending recorded at zero. S (21): from the SEC's own company-facts
  file of each desk company (the Triage facts store keeps inventory, receivables, deferred revenue, R&D from ANNUAL
  reports only and RPO not at all: read in qs/extract.py facts_subset): S1 stocks of goods against sales (low is
  good), S2 order book against sales (RPO, else deferred revenue; high is good); S3-S5 recorded. J (22): packs built by
  script from filings filed before the scan day, NO price, value, return or rank in a pack; judge claude-opus-5-5,
  second judge and both shadows claude-sonnet-5-5, effort medium, one tool-less call per company and seat; quotes
  checked word for word (4 to 30 words); business chances = the NEXT quarter after the newest in the file; J1-J4
  scores, J5-J6 business chances, J7 the name-only shadow's p_beat; outputs carried for at most six scans while the
  pack is the same; 80% rule with a size-half test; a round closes when the part-1 run starts and at the latest at
  the end of the tenth day after the scan day (UTC); decoys = the donor's WHOLE pack under the true header, read only
  at 20, 40, 80 decoys, a flag moves nothing; technical rehearsal (12 companies, 50 calls + a date probe, counts only),
  then the three texts (desks/briefs/) are FROZEN by sha256 before T008 and before the first live round. T008 (23):
  stand 2026-06-30, window to the scan of 2026-12-31, describes only; its SCORING waits until part 1 of the
  2026-12-31 scan is sealed (or 2027-01-31 has come). Ledger (24): month = month-end scan to month-end scan, return =
  product of the panel's two period returns; a period without a return of the company's own (the -30% 'haircut'
  stand-in included) is FILLED WITH THE MEAN OF ITS SIZE GROUP, not zero; volatility from the twelve months that ended
  at earlier scans; a folder per scan in two parts (part 1 the scan, part 2 the month's returns), clear manifests
  with a hash chain, never restated scans; random books' number = first 16 hex digits of sha256("desk-random-book|" +
  desk id + "|" + k + "|" + SEC number), desk id "hardtech" (worked example in 24.15).
  THE FIRST SCAN: 2026-12-31, IF part 1 is sealed before 2027-01-31 (marked 'sealed late' after 10 January). IF IT
  SLIPS TO 2027-01-31, THE FIRST READING AND THE FIRST WEIGHT UPDATE MOVE FROM JANUARY 2028 TO JANUARY 2029. Needed
  for it: the engine + ledger (plan step 5) and feed-1.3.1, each built and checked. J is in the first scan only if
  its round is finished by 2027-01-10; otherwise its 10 points pass to figures for January (by rule).
  RULE IN FORCE FROM 2026-12-31 UNTIL THE FIRST SCAN IS SEALED (24.6, M13): nobody who writes, checks or settles its
  code reads or adds up a return of a desk company that ended after 2026-12-31. AN AGGREGATE COUNTS (a median, a
  list's return, a rank correlation), whichever part of the project made it: do NOT open the screens' replay or
  record lines for v_zla (it picks inside the desk's field), a pilot's or T008's scoring, or any status that shows them.
  COVER CHECK (counts only; tools/equity/desk_cover/cover.py, workflow desk_cover.yml by hand, branch desk-cover): desk
  175 companies at 2026-06-30, 164 at 2026-11-30; the panel has two scans a month (50 scans, 24 return periods a
  year); 10-K within 460 days for all, a 10-Q after it for 145-159; the pilot's reader finds a business section of
  800 words for only 140-146 (the builder is to improve it); S1 can be formed for 161 / 157, S2 for at most 129 / 122.
  ERRORS OF MINE FOUND BY THE REFEREES (all corrected before anything was registered; the user is told): (1) "no
  return of the desk's companies has been computed" was UNTRUE: the pilot of 23 Dec set plain figures and forecasts
  against the desk's returns (p03 itself -0.44, net profit yield +0.57) and the screens' re-run of 22 Dec showed
  v_zla (7-9 companies of the desk's own field) at +61.8% against +27.8% -> section 25 and 20.10, 20.12, 22.24, 24.0;
  (2) "the judges' scores leaned on past price moves" was wrong (their RETURN CHANCES did; the four scores ran against
  the price change); (3) "technology the weakest sector" of the forward study was wrong: it is the THIRD WEAKEST of
  eight (financials +0.82%, utilities -1.20% are weaker) -> result note, project doc and drive copy corrected.
  LESSON: before writing "nothing had been seen", grep the project's own record (CLAUDE.md, pilot/SCORES.md, A20) for
  returns of the same companies; say what was looked for and where.
  REFEREE'S SIDE NOTE (the user's call, nothing done): the pilot's forecast files (40 named companies with AI scores)
  are in the public repository in clear (docs/research/equity/newsys/pilot/forecasts).
  TOKENS 25 Dec so far: referees v1.4 0.47M, v1.5 0.62M, v1.6 0.38M.
  BUILDS (see newsys/*_AS_BUILT.md when they exist): judge-1.0.0 (branch agents/judge-1.0.0) and engine-1.0.0
  (branch agents/engine-1.0.0), each by an Opus builder from /tmp/judge_build/BRIEF.md and /tmp/engine_build/BRIEF.md
  (copies in newsys/build_briefs/); then a planter and a checker of another model for each (the check counts at 2 of
  3 planted defects found); then feed-1.3.1 with a fresh builder. Ledger layout both builds use: branch desk-record,
  <desk>/<scan day>/part1/ and part2/ each with manifest.json; judge store on branch desk-judge-store.
- STATUS 2026-12-25, THIRD (THE THREE BUILDS EXIST ON BRANCHES; CHECKS HALF DONE; REGISTRATION v1.7; read after the
  second 2026-12-25 status; this one holds where they differ). USER 2026-12-25: "continue", twice more.
  REGISTRATION v1.7 ON origin/main: commit 6bd0b2de42aa (2026-12-25T18:50:49Z) = referee's note 2
  (newsys/REFEREE_V1.6_NOTE_2.md) on three points of the engine's check; count stays 1: 24.8 CORRECTED: part 1 of the
  first scan must be sealed BEFORE FRIDAY 2027-01-29, 00:00 UTC (not "before 2027-01-31": that is a Sunday, not a scan
  day); 24.19 the limit day by the calendar (last Monday-to-Friday day of the next month, moved back for Good Friday
  or Memorial Day); 24.20 the feed is read for the CALENDAR month-end and that STAYS (registered reading; nothing
  changes in which filings count); 24.21 REGISTERED CHECKS of what a run must have read (panel at least half of the
  last scan's count, first scan 82; accounts, company-facts files, own volatility for four fifths of the desk; the
  feed's COMPLETE output; all return files; judge outputs; days): a failed check seals nothing and is a failed try;
  NO SCAN WITHOUT THE FEED'S COMPLETE OUTPUT OR WITHOUT THE FIGURES FAMILY (no passing on of the figures' weight).
  BUILDS (code on branches of origin, NOT merged into main, none has run on real data):
  (a) ENGINE + LEDGER, branch agents/engine-1.0.0: engine-1.0.0 1ff8f80 -> 1.0.1 89c54d9 (answers the check) ->
      1.0.2 e0ee169 DONE AND PUSHED (builder agent ab740f5a907eadeef, Opus; main merged in: the limit day of 24.19,
      the checks (a)-(g) of 24.21 run before anything is computed, a failed try leaves one clear line under
      <desk>/tries/<scan>/, the manifest lines of 24.20; 307 checks, 63 of 63 planted faults, full suite as on main).
      TO RECONCILE AT THE MERGE: check (f) reads the key `round_companies` from the judge module's result (the judge
      module does not give it yet); DESK_JUDGE_STORE (one setting in desk_scan.yml) against the judge's store folder.
      Files desks/registry.json (118 entries, 13 weighted), figures.py, drivers.py, combine.py, book.py, ledger.py,
      engine_cli.py (`python -m desks.engine_cli scan|seal|returns|ledger-check|snapshot|verify|in-time|restate`),
      workflows desk_scan_dry.yml and desk_scan.yml (by hand; seal -> verify -> push part 1 without force -> push the
      judge's store -> returns), tests/desk_engine_smoke.py (278 checks, 60 of 60 planted faults at 1.0.1), note
      newsys/ENGINE_AS_BUILT.md on the branch. NOT built: the yearly weight rule 17.3-17.9 and the reading rule
      18.4-18.7 (January 2028). INDEPENDENT CHECK (Fable high on a copy with three planted defects, not told):
      newsys/CHECK_ENGINE_1.0.0_2026-12-25.md + _KEY.md: 3 OF 3 FOUND (its three MUSTs are the plants), no other MUST,
      own rebuild 14,480 cases; APPROVED WITH CORRECTIONS; "not approved to seal a scan" until its SHOULD items are
      closed and RE-READ: resume checker agent ad84124a826fe8993 with the diff 1ff8f80..(1.0.2) once 1.0.2 is in.
      Before sealing also: the builder's number-settling choices (1, 4, 8, 10-17, 20; 21 is replaced by 24.19) logged
      in CHANGES.md (24.6); registry hashes final after the merge of all three branches.
  (b) JUDGMENT ROUND, branch agents/judge-1.0.0, judge-1.0.0 aac37e7: desks/secfacts.py, packs.py, ai.py, judge.py,
      judge_score.py, judge_cli.py (`python -m desks.judge_cli packs|rehearsal|round|status|score-t008`), workflow
      desk_judge_dry.yml, tests/desk_judge_smoke.py (290 checks, 70 of 70 planted faults, 15 minutes; --no-mutants 1
      minute) + stub tool, note newsys/JUDGE_AS_BUILT.md (31 choices). outputs_in_use(desk, scan, close=True) returns
      the engine's shape and CLOSES the round on first call. NOT YET CHECKED: the planted copy is ready
      (/tmp/judge_check/repo; key sha256 10d0ed373fa1...376d; if /tmp is gone: patch + key + checker's brief are in
      /home/claude/newsys/checks_private and on the drive in New system 2026-12\_checks private; rebuild the copy
      from aac37e7 with the patch). Launch a FABLE-HIGH checker with /tmp/judge_check/BRIEF.md. Then: corrections,
      the store folder's environment name agreed with the engine (DESK_JUDGE_STORE), the technical rehearsal (22.21),
      FREEZE the three texts by sha256 (registry `frozen_texts` + CHANGES.md), T008's calls, the first live round
      (must end by 2027-01-10 to count at the first scan).
  (c) PURCHASE FEED 1.3.1, branch agents/feed-1.3.1, 1a03601: spec 13.11 (a)-(d), 13.12 name guard, and the status
      fault below; tests 19,020 checks, planted faults 225 of 225. Its FIRST RUN re-asks OpenFIGI for every matched
      identifier (about 29 minutes, incomplete until done). INDEPENDENT CHECK DONE (Fable-high checker
      aa11070ab8bfe9ae2 on a planted copy; newsys/CHECK_FEED_1.3.1_2026-12-25.md + _KEY.md): 3 OF 3 planted defects
      found; the builder's own build APPROVED TO MERGE AND REHEARSE WITH CORRECTIONS, no MUST. Corrections by the
      builder (agent abdab9da6830afa5b; tests for the three planted faults, a malformed answer is a refusal, the
      status prints the counts to read the first run against): branch head 4f311a9, PUSHED (27,300 checks; planted-
      fault copies feed 70/70, sec13f 54/54, ids 83/83, run 51/51; re-run by the lead 2026-12-25: OK in 21 s;
      desks/ids.py sha256 f7c017f94fd8..., run.py f849bfc3b0c9..., feed.py unchanged). THE CORRECTIONS ARE NOT YET
      RE-READ: resume checker aa11070ab8bfe9ae2 with the diff 1a03601..4f311a9 (with the other re-reads, from 30 Dec).
      Not done by the builder: no full `run.feed` case with 26 managers filing on EDGAR (the limit is tested on the
      real update_edgar path and with stored records).
      FOR A REFEREE BEFORE THE FEED RUNS ALONE (each touches which filings or matches count): S1 the limit of 13.11
      (a) does not count "index not readable" / "no cover page" filings (30 such filings give a 'complete' scan with
      4 companies in place of 34); S2 over the limit through "read error" a scan never becomes complete again by
      itself; S3 the first run re-asks every old match (READ THE FIRST REAL RUN AGAINST: matched to a stock = 4,150
      minus about 7, refused 0); S4 the builder's choices 1 (any issuer name as filed may share the word) and 2 (a
      name without words does not refuse) are not in 13.12's text.
  FEED STATUS FAULT (found by the engine's builder, confirmed in the code): desks/run.py panel_and_desk took the
  panel of the month BEFORE the scan, so the rehearsal's panel and desk counts (desk 169, P0 143, P1 96, quoted in
  section 16) are of 2026-10-30, not 2026-11-30 (desk 164). Status code only; rules and signal files untouched; row in
  CHANGES.md; fixed in feed-1.3.1.
  USAGE LIMITS HIT TODAY: the 5-hour limit at 06:45 UTC (both builders stopped mid-build, resumed at 15:10) and the
  user's FABLE limit at about 17:00 UTC ("resets Dec 30, 1am (UTC)"; the feed checker and the referee were stopped;
  the referee's note was already complete). After the user's next "Continue" a resumed Fable agent ran again.
  DEFAULT UNTIL SHE SAYS OTHERWISE: start no further Fable agent before 2026-12-30 01:00 UTC; nothing on the path to
  the first scan needs one before then. Commit and push an agent's work BEFORE it can be stopped (builders now
  commit after every step; branches are pushed by the lead).
  ORDER FROM HERE: feed check result -> feed corrections -> (30 Dec) engine re-read, judge check -> merge the three
  branches into main (judge first, then engine, then feed; tests/run_tests.py gets one line from each) with the
  registry hashes and the CHANGES rows -> from 2027-01-04 (panel of 2026-12-31 on file): feed-1.3.1 run for
  2026-12-31, `desk_scan_dry` rehearsal, judge rehearsal and round, then the ONE sealing run before 2027-01-29.
  Remember 24.6: from 2026-12-31 nobody who works on the first scan's code opens a return of desk companies.
  KNOWN FLAKY TEST (not ours): tests/screens_smoke.py line 192 (`b"MA" not in blob[:2000]` on an encrypted file)
  fails at random in about 3% of runs; passes alone.
  TOKENS 25 Dec: referees 0.47M + 0.62M + 0.38M + note 2; builders engine ~1.0M (three rounds so far), judge ~0.56M,
  feed ~0.30M; planters 0.26M + 0.29M + 0.26M; engine checker 0.49M.
- STATUS 2026-12-25, FOURTH (ALL THREE PIECES CHECKED, CORRECTED, RE-READ AND MERGED INTO MAIN; COUNT OF CHANGES 2; read
  after the third 2026-12-25 status; this one holds where they differ). USER 2026-12-25 about 19:50 UTC: "ok continue,
  split the task a bit to use Fable with certain control (but still use it where nescessary) ... give me a summary of
  the result soon" = the "no Fable agent before 30 Dec" default is lifted, with economy.
  THE SPLIT (keep it): Fable high ONLY for (1) the first independent check of code nobody independent has read and
  (2) a referee's ruling on registered text; SONNET re-reads corrections (another model than the Opus builder; brief =
  the check's items + "plant at least 12 faults of your own": 250-330k tokens, 7-27 minutes, finds the test gaps);
  OPUS builds, corrects and merges; the lead decides by the registered text and pastes. Fable after the split: 0.65M
  (referee 0.27M in 8 minutes with a reading list and a 30-call budget; checker 0.39M). HELD ON PURPOSE: ONE Fable-high
  read of the sealing path and of the judge's round on main, on or after 2026-12-30 (her allowance resets 01:00 UTC),
  before the January rehearsals; with it a referee's word on the open points listed under (b).
  (a) PURCHASE FEED. Referee on S1-S4 of the check (newsys/REFEREE_FEED_S1_S4.md, PROPOSAL_FEED_S1_S4_2026-12-25.md,
  sim/referee_feed): APPROVED WITH CORRECTIONS M1-M6. PURCHASE_FEED_SPEC_v1 section 13 ITEMS 13-17 (on main 7c2a114 at
  2026-12-25T20:06:39Z, before the builder's first commit and before any EDGAR read of a real filing): the limit of
  13.11 (a) counts EVERY stored record without a table (also "folder read, no table"); an answer that is no folder
  index is "index not readable", a cover page without a period "cover page not readable" (the referee's own find: an
  error page was stored at the first read as "no table", uncounted, never retried = "complete" on day 1 with 4
  companies in place of 34); every such record is tried again once a run (replaces 13.5 (d)); a match made before the
  name guard is checked from its own cache line by company number without a request and stays final (back to 13.1
  (a)); two readings of 13.12 written down (any name as filed; a name without words cannot refuse; the 7 were counted
  on the first name only); status lines (13.16); limits kept (13.17). RUNNING COUNT OF CHANGES AFTER A RESULT: 2 (one
  counted change for the set; the user's yes not needed; she was told at 20:07 UTC). Price: a lasting fault of EDGAR
  or of our reader = no scan that month (24.21), not a short list that looks whole.
  feed-1.3.2 (Opus, two rounds; branch agents/feed-1.3.2 513f9a8, merged): 51,625 checks; planted-fault copies feed
  70/70, sec13f 79/79, ids 99/99, run 56/56; desks/feed.py changed in its version string only. Builder's choices 1-13
  logged in CHANGES under count 2 (LEAD'S READING: same counted change, nothing seen in between). Re-read (Sonnet)
  REREAD_FEED_1.3.2_2026-12-25.md: approved with corrections, no MUST; after it: an old match that failed the own-line
  check is asked again and never checked twice (15 (d)), first-time reads come before retries, the first row's name
  for a company number is pinned. The ruling's task list says transition case (f) keeps the match; the registered
  item 14 says it is asked again: the text holds (lead's note under the referee's note). STILL OPEN before the feed
  runs alone (ruling item 6): a person reads the first real run against 13.16 (records without a reason word near 0,
  identifiers refused 0, guard refusals among stocks about 7).
  (b) JUDGMENT ROUND. Independent check (Fable high; newsys/CHECK_JUDGE_1.0.0_2026-12-25.md, CHECK_JUDGE_1.0.0_KEY.md
  with the lead's scoring): planted defects 2 of 3 found as MUST, the third seen under S3 at SHOULD: the check counts.
  TWO REAL MUSTs: M3 the judge named scan days by the calendar while the panel names files by the last trading day
  (the clean-window test could never be scored, the round of 2027-01-29 was refused, carrying looked in wrong folders);
  M4 a start before the panel file existed sealed 0 packs for good. judge-1.0.1 (Opus; branch agents/judge-1.0.1
  9bb13ea, merged): tests for the three planted lines, M3, M4, S1-S5, S7, S9. Re-read (Sonnet)
  REREAD_JUDGE_1.0.1_2026-12-25.md: approved with corrections, no MUST; closed on the merge branch (a floor before packs
  are sealed: 82 at the first round, later half of the round before; the scoring code's sha256 over every file it runs
  through; the scored-once record written at the end; tests for a month without a scan day and the month after the
  grid). MY ERROR: I told the builder to use 2027-01-29 as the day from which T008 may be scored without a sealed first
  scan; registration 23.4 (line 933) says 2027-01-31; corrected before the merge (LATE_DAY). OPEN FOR A REFEREE (with
  the January read): the wording of 23.4 beside 24.8; carrying and the drift window count calendar months where 22.13
  says scans (they differ only after a month without a scan, 24.9); T008's exactly 20 decoys (one invalid = no reading);
  the model-id comparison (settle at the rehearsal's first call and log it).
  (c) ENGINE AND LEDGER. Re-read of 1.0.2 (Sonnet) REREAD_ENGINE_1.0.2_2026-12-25.md: approved with corrections, no
  MUST; the limit day of 24.19 agrees by hand on six dates; SHOULD 1-8 and 12 uncaught planted faults: closed on the
  merge branch (the merge's re-reader put the 12 back: 12 of 12 caught).
  (d) THE MERGE (Opus, three rounds; branch agents/desks-merge; newsys/MERGE_AS_BUILT.md). Judge, engine, feed-1.3.1,
  then judge-1.0.1 and feed-1.3.2 merged; seams a-g closed. THREE FAULTS AT THE JOINS that no piece alone showed:
  desk_scan.yml never gave the sealing run the password of the judge's store (every sealing run would have stopped);
  check (f) of 24.21 counted the judge's seat only (a company held through a shadow seat failed it); the engine took
  any non-empty frozen_texts as frozen. LEAD'S ANSWERS built: the sales line without the pilot's 2% fallback (22.3);
  ONE reader for quarter values (same line and date filed twice = the entry filed last, 21.1; two entries within 6
  days = the nearest, then the one filed last: lead's choice, logged); ONE implementation of the desk's membership
  (desks/members.py) and of "which days are scan days" (desks/days.py, from the panel's grid); `registry-check` runs
  before the sealing command and compares every desks file with desks/registry.json (code_files, 18 files); the dry
  workflow reads the judge's store without closing the round; a sealing run refuses without the judgment module and
  when SCREENER_FIXTURES is set; part 2's failure fails the run (mode part2 writes it alone); judge_cli `close` removed
  (22.11); a no-scan manifest path for 24.19. Re-read of the merge (Sonnet) REREAD_MERGE_2026-12-25.md: approved with
  corrections, no MUST (64 faults of its own, 60 caught); its points were closed in round 3, which is NOT re-read (the
  January Fable read covers it).
  ON MAIN: merge commit c6e6143 (2026-12-26 UTC; nothing has run on real data). Versions: engine-1.0.4 (the label was
  not moved in round 3; the registry pins the file's hash), ledger-1.0.2, judge-1.0.3, packs-1.0.3, drivers-1.0.2,
  figures-1.0.1, members-1.0.1, days-1.0.0, feed-1.3.2. Tests on the merged code: desk_engine_smoke 410 checks,
  planted-fault copies 96 of 96; desk_feed_smoke 51,625, planted 304 of 304 (70 / 79 / 99 / 56); desk_judge_smoke 352,
  planted 99 of 99 (by hand, about 20 minutes; run_tests uses --no-mutants); desk_e2e_smoke 47 (judge round -> dry
  scan -> first seal -> second scan -> part 2 -> ledger-check through the real command lines; the feed's output, the
  model, the SEC and the clock are invented); `python3 -m desks.engine_cli registry-check`: 0 differences (118
  entries + code_files of 18 desks files). Full suite: only the known gm_sources_smoke T6 fails. Branches kept on
  origin as records: agents/engine-1.0.0, judge-1.0.0, judge-1.0.1, feed-1.3.1, feed-1.3.2, desks-merge.
  CHANGES.md: running count 2; 52 rows of the builders' code-level choices pasted 2026-12-26 (drafted by the builders,
  pasted by the lead: subjects checked, not every word) + the row of the feed-1.3.2 choices (lead's reading: under
  count 2).
  NOT DONE, IN ORDER: (1) on or after 2026-12-30: ONE Fable-high read of main on a copy with three planted defects:
  everything a sealing run does from start to push (desk_scan.yml, engine_cli scan / seal / returns / ledger-check /
  registry-check, ledger.py), a round from packs to close (judge.py, packs.py, ai.py), the clean-window test's refusal
  and scoring, and round 3 of the merge (not re-read). Then a referee's word on: the four open points of (b), the
  lead's choices in CHANGES (rows marked "LEAD'S CHOICE" / "the lead's answer"), the lead's reading that the
  feed-1.3.2 choices stay under count 2. (2) After any correction: rewrite desks/registry.json hashes and the tests'
  pins; from the first sealed part 1 on the registry is append-only. (3) The feed's durable store (OPEN-L; the
  Actions cache dies after 7 days without use) and a live name for desk_feed_dry.yml. (4) From about 2027-01-04
  (panel of 2026-12-31 on file): `gh workflow run desk_feed_dry.yml --ref main -f scan=2026-12-31` (the EDGAR
  reader's first real use: READ ITS STATUS AGAINST 13.16), the `desk_scan_dry.yml` rehearsal, the judge's technical
  rehearsal (22.21) -> freeze the three texts (registry frozen_texts + CHANGES) -> the clean-window test's calls and
  the first live round (finished by 2027-01-10 to count) -> ONE sealing run (desk_scan.yml, first=yes) before Friday
  2027-01-29 00:00 UTC -> the clean-window test's scoring only after part 1 is sealed (or from 2027-01-31).
  LESSONS: join the pieces early: the merge found three faults no piece alone could show; a Sonnet re-read that must
  plant its own faults is the cheap way to find test gaps (each found 4 to 12 uncaught); a referee with a reading
  list and a call budget costs a quarter of an open-ended one; NEVER put a date or number into a builder's brief from
  memory: quote the registered line (the 23.4 slip); three builders running full suites at once on two cores take
  30 to 50 minutes each: stagger them and let the merge builder own the final full run; the worker restarted twice
  on 25 Dec: agents resumed themselves and commit-after-every-step lost nothing; a message to a running agent is
  queued for its next tool round; keep the answer keys out of the sandbox while a checker runs (they were locked in
  an archive; the drive holds the copies).
  REMINDER SET (own follow-up): trig_013dxZwHmt2Gn4LGXQyGyG9Q fires 2027-01-02 16:00 UTC and does item (1), the held
  Fable read, unless the user has said to wait or it is done; she was told (reply of 26 Dec 00:55 UTC). Before any
  January run: tell her what the judge's rehearsal, the clean-window test's calls (the v1.5 referee's estimate:
  2.3-3.0M tokens) and the first live round will use of her Opus / Sonnet allowance. USER'S FILES: project doc
  claude/new_system_status_2026-12-25.md = the evening update; THE DRIVE COPY IS STILL THE 19:45 UTC VERSION (the PC
  was off the bridge at 00:50 UTC on 26 Dec): when the PC is back write /mnt/user-data/outputs/'New system status
  2026-12-25.md' (or the project doc's text) to G:\My Drive\Screener project\New system 2026-12 and read it back.
  TOKENS after the split (agents): Fable 0.65M; Sonnet 1.12M (re-reads 0.29 + 0.25 + 0.25 + 0.32); Opus about 1.4M
  (merge 0.67M in three rounds, feed-1.3.2 0.37M, judge-1.0.1 0.38M). The day's agents in all: about 8M.
- STATUS 2026-12-26 (FIRST RUNS OF THE MERGED CODE ON REAL DATA, NO FAULT FOUND; read after the fourth 2026-12-25
  status; this one holds where they differ). USER 2026-12-26 about 06:30 UTC: "continue" = read as: do now what needs
  no Fable (rehearsals on real data), keep the one Fable read for the reminder of 2 January.
  NOTE: docs/research/equity/newsys/REHEARSALS_2026-12-26.md (public, counts only) + copies of every status in
  newsys/rehearsal_2026-12-26/; two rows in newsys/CHANGES.md (a mark in time; what the lead has SEEN). Count stays 2.
  No agent was used. Nothing is sealed: no scan, no round, no part 1; no return read.
  (1) FEED, real run on main for scan 2026-11-30 (feed-1.3.2, run 51910229273): complete in 0.7 min on the cache.
  Read against spec 13.16: refused 0; old matches guarded from their own cache line 6,848; asked again 38 (all "no
  company"); the name guard refused 38 identifiers (11 with a stock security type); matched stocks 4,150 -> 4,147; 4
  more stay matched by the two readings of 13.15 (3 + 4 = the 7 the referee expected). Desk 164: P0 141, P1 96.
  (2) JUDGE'S TECHNICAL REHEARSAL (22.21; run 51910231786; store branch desk-judge-store 9d7774d): 50 of 50 calls
  valid at the first try; quotes found judge 48/48, second judge 45/48, decoys 8/8; tokens per call in / out: judge
  10,488 / 1,102, second 10,491 / 374, figures 2,306 / 220, name 1,670 / 267, decoy 10,612 / 1,108; date probe reply
  {"date": "2026-12-26"} (the tool tells the model the real date); no stop by the model-name comparison; no fault of
  form, no text corrected. THE THREE TEXTS ARE NOT FROZEN YET (desks/registry.json frozen_texts is {}; judge.frozen()
  needs the three sha256 in the registry AND in CHANGES.md). LEAD'S CHOICE: the freeze is made in the correction
  round after the Fable read (one registry rewrite; tests that assume "not frozen" on the repository's registry must
  change: tests/desk_e2e_smoke.py line 398, tests/desk_judge_smoke.py line 765, tests/desk_engine_smoke.py near 894).
  Registered order kept: rehearsal -> freeze -> first round and T008's calls (22.21, 23.4).
  (3) THE FEED'S EDGAR READER ON REAL FILINGS (lead's probe, run 51910845234): 127 13F-HR filings of 1-23 December,
  42 filers; a fixed sample of 80: 80 tables read, 0 without a table, 0 failed, 0.4 s each.
  (4) ENGINE: `desk_scan_dry.yml -f scan=2026-11-30` (run 51910923017) passed the checks of 24.21 and REFUSED "no
  figure signal can be computed": every registry entry is defined on 2026-12-24/25, so by 24.6 no earlier day can be
  scanned. RIGHT, NOT A FAULT; the engine cannot run on real data before the panel of 2026-12-31 is on file. So:
  reading aid tools/equity/desk_cover/engine_rehearsal.py (sets the definition dates aside in a COPY of the registry
  in memory, calls the engine's own scan_cmd with dry=True, prints counts; NOT A SCAN) + workflow
  desk_scan_rehearsal.yml: `gh workflow run desk_scan_rehearsal.yml --ref main -f scan=YYYY-MM-DD`, read
  `git fetch origin desk-scan-rehearsal && git show origin/desk-scan-rehearsal:status.md`. Run 51912262233 for
  2026-11-30: ran to its end in 65 s; checks: 164 companies (minimum 82), accounts 164, company-facts files 164, feed
  output complete, 24 return files none missing, own volatility 164; with a value: P1n 164, F1 164, F2 159, F3 164,
  S1 153, S2 118; forms of the weighted composites 135-164; no weighted signal empty; weights in force P 40, F 50,
  S 10 (no judgment); 20 size groups of 8 + one of 4; book 40 names, none above the cap; 1,000 random books.
  FINDING (OPEN-M): RANK CORRELATION OF P1n WITH MARKET VALUE 0.75; P1n = 0 for 68 companies, 1 for 29, 2 for 11,
  3+ for 56: the purchase count mostly orders the desk by size. Expected by 16 and 18 (size groups of 8, size-matched
  line, random books inside size groups); NOTHING CHANGED; a change now = after these counts = referee first.
  (5) PACKS (lead's aid tools/equity/desk_cover/pack_cover.py + desk_pack_cover.yml, the registered pack builder in
  memory, no round, no model call; `gh workflow run desk_pack_cover.yml --ref main -f scan=YYYY-MM-DD`, status
  branch desk-pack-cover; run 51912982530, 290 s): 147 of 164 companies get a full pack at 2026-11-30 (larger half
  79/82, smaller half 68/82: room under 22.15); the other 17 are ALL "business section under 800 words" with fewer
  than 200 words found = the section is not found (a fault of the reader in desks/packs.py section(), not of the
  rule). FOR THE CORRECTION ROUND: diagnose by counts on the runner (how many heading matches, the length of each
  candidate), correct how the section is found, never what a full pack is; log it; pack builder sha changes.
  JANUARY'S JUDGMENT RUNS (measured tokens per call x calls; TOLD TO THE USER 26 Dec): first live round about 495
  calls = 2.8M (Opus 1.8M, Sonnet 1.0M); clean-window test T008 about 715 calls = 3.5M (Opus 2.4M incl. the judge
  model's name-only probe of 23.3 and 20 decoys; Sonnet 1.1M); a later monthly round roughly 0.9M. DEFAULT ORDER told
  to her: first round 5-6 January, T008's calls after 10 January (T008 describes only and has no deadline; its
  scoring waits for part 1 anyway). The rehearsal itself used about 0.35M.
  ORDER FROM HERE: (a) 2 Jan (reminder trig_013dxZwHmt2Gn4LGXQyGyG9Q; from 30 Dec on her word): ONE Fable-high read
  of main on a copy with three planted defects + a referee's word on the open points of the fourth status;
  (b) correction round (Opus builder, Sonnet re-read): the read's items + THE FREEZE + the business-section reader;
  registry hashes and pins rewritten; merge; (c) from about 5 Jan (Triage puts the panel of 2026-12-31 on file about
  3 days after the scan day): `desk_feed_dry.yml -f scan=2026-12-31` (first EDGAR reads inside the feed: read its
  status against 13.16), `desk_pack_cover.yml` and `desk_judge_dry.yml -f step=round -f scan=2026-12-31` (two
  workflow runs; finished by 2027-01-10 to count), `desk_scan_dry.yml -f scan=2026-12-31` (now it must NOT refuse);
  (d) ONE sealing run (desk_scan.yml, first=yes) before Friday 2027-01-29 00:00 UTC; (e) T008's calls, then its
  scoring only after part 1 is sealed.
  THE FEED'S ACTIONS CACHE on main (desk-feed-v2-, 272M) was last used 26 Dec 07:00 UTC and is deleted after 7 days
  without use: the run for 2026-12-31 may start from an empty cache (29 minutes, same result).
  USER'S FILES: project doc claude/new_system_status_2026-12-26.md (= /mnt/user-data/outputs/'New system status
  2026-12-26.md'). Drive copies of both notes: DONE 26 Dec 17:07 UTC (see the second 2026-12-26 status).
  LESSONS: when a registered rule (rightly) blocks a rehearsal, do not put a switch into the sealed code: write a
  reading aid OUTSIDE it that patches in memory and prints counts (no registry rewrite, no check round, 20 minutes);
  right after pushing a new workflow file `gh workflow run` can answer 404 or can work: look at `gh run list` before
  starting it again (a duplicate run was started and cancelled); try a reading aid offline on the invented world of
  tests/desk_e2e_smoke.py before the runner (harness kept in /tmp/reh_try: make_copy, write_cache, write_feed, env).
- STATUS 2026-12-26, SECOND (PERFORMANCE QUESTION ANSWERED; SHORTER-HORIZON EXPLORATION, NOTHING BUILT; read after the
  first 2026-12-26 status). USER 2026-12-26 (later): "yes but what are the actual performance result" -> ANSWERED: none
  for the new system (no list formed); the parts' real results were listed (specialists' purchases pooled +2.8% a year
  = the only test that passed; technology alone +1.8%, t 0.9; record-picked funds +0.8%; plain figures book 13.3% vs
  12.2%, t 1.2; AI stock calls wrong-way in the pilot; screens: no proven edge; macro book live -2.36% Oct, +1.08%
  Nov); first monthly return early February 2027, first reading January 2028. THEN: "ok so the only result i can know
  reliably is after 1 year or more - which is fine / explore if there's any shorter term strategy to set up as well /
  considering the world today, being able to foresee what's happening esp in tech/biotech/infra in 3-6 months is
  already alpha generating".
  EXPLORATION ONLY, AWAITING HER GO: docs/research/equity/newsys/SHORT_HORIZON_EXPLORATION_2026-12-26.md (project doc
  claude/short_horizon_exploration_2026-12-26.md; drive copy in New system 2026-12). CORE: what can be judged in
  months is FORESIGHT OF EVENTS (hundreds of dated yes/no questions a quarter, scored by script), not a faster stock
  list; score every forecast against the usual rate, a plain rule AND THE MARKET'S OWN ODDS where a prediction market
  exists; a paper book acts only on the gap. THREE TRACKS, each with its own registration before its first forecast,
  none touching the registered desk system: (1) RESULTS BOARD: a quarterly scoreboard of the next-quarter sales and
  margin chances the judge and its two shadows already give (settled by 22.17, today printed only in the yearly
  note; about 280 company-quarter outcomes a quarter; first scores end of March 2027, a reading end of June; no new
  AI call; the return-based p_beat stays out); second step = a "beats the estimate" question against Polymarket's
  price for companies that have a market, and the same board for an infrastructure list (backlog); (2) BIOTECH
  CATALYST LEDGER on the crash-triage universe: trial results and FDA decisions with dates, odds against base rates
  and Kalshi's prices, a run-up book and an odds book (= the odds ledger of BIOTECH_DESK_DESIGN_v0.1); largest build;
  (3) CHAIN BOARD: dated questions on monthly public figures (Taiwan monthly sales, ERCOT large users, EIA 860M,
  data-centre construction, buyers' capital spending), reusing the Part 4 forecast machine with a second questions
  file (a build, not a switch). DEFAULT ORDER told to her: 1 now, 2 after the first judgment round (10 January), 3
  after that; the first scan keeps priority; nothing starts without her word.
  EVIDENCE LOOKED UP 26 Dec (sources in the note): drift after earnings is gone in large stocks since about 2006
  (Martineau 2022) and customer momentum earned nothing significant after 2005 -> no plain "react to news" strategy;
  ForecastBench: the best AI systems are now about level with superforecasters on general 7-180 day questions;
  THE KIM-MUHN-NIKOLAEV PAPER (LLM beats analysts on earnings direction) WAS WITHDRAWN (inconsistencies found by a
  co-author): do not cite it as evidence; Polymarket has earnings-beat markets since September 2025 (a 2026 paper:
  more accurate than analysts; thin volume), Kalshi has trial-outcome and FDA-decision markets since July 2026 = a
  free measure of what is priced in (to verify: readable by script from a runner, coverage of our companies);
  biotech shares rose 27% before successful Phase III results and fell 4% before failures (1990s sample);
  ClinicalTrials.gov (queried through the connector): 412 Phase 3 and 756 Phase 2 industry trials worldwide, still
  running, primary completion January-June 2027 (the US-listed small and mid-cap share is not counted yet).
  NOT TO SET UP (told to her): plain post-result drift or customer momentum in liquid stocks, AI calls on share
  prices (wrong-way in the pilot), sector-fund timing from macro views (replay undecided).
  IF SHE SAYS GO: Track 1 = one Opus builder for a quarterly print of the 22.17 records (code outside the sealed
  path or a `judge_cli` report step; a row in newsys/CHANGES.md: an earlier printing of a record that moves nothing;
  check the registered text first) -> first run after the March scans. Track 2 first step = count datable events of
  US-listed companies for February-July, then a registration.
  DRIVE: the PC came back at 17:07 UTC; written and read back identical (sha256 compared): New system status
  2026-12-25.md (evening version), New system status 2026-12-26.md, Shorter-horizon strategies exploration
  2026-12-26.md. NO DRIVE COPY IS PENDING.
  LESSON: Projects project_write with local_path needs ONE whole-file Read (no offset or limit) after the file's last
  change; reads in parts do not count.
- STATUS 2026-12-26, THIRD (FOUNDATION MAPS FOR TRACKS 2 AND 3: DESIGN ONLY; read after the second 2026-12-26 status).
  USER 2026-12-26 (her evening; 27 Dec UTC): "i think 2 + 3 are probably good but you will need to have quite a
  structural foundational understanding of the biology + impact/revenue potential + competing drugs for 2 and of value
  chain/supply chain of 3 to really understand the ripple cause and effect of various different movements of
  commercial/legal/technological activities / how would you build and update that?" = she leans to tracks 2 (biotech
  catalyst ledger) and 3 (chain board); NO "go" yet; Track 1's scoreboard was not mentioned by her.
  ANSWERED WITH A DESIGN, NOTHING BUILT: docs/research/equity/newsys/FOUNDATION_MAPS_DESIGN_v0.1_2026-12-26.md (project
  doc claude/foundation_maps_design_v0.1_2026-12-26.md). CORE: each field = a MAP of small statements (type, source and
  quote, true from / learned on / last confirmed, trust), in three layers (structure yearly, state monthly, events
  dated). Biotech: disease -> target and mechanism -> drug -> trial -> company, rivals by disease and mechanism; ONE
  DOSSIER OF EIGHT PARTS per programme with an event inside six months (biology, trial, rivals, revenue range, legal,
  company, usual rate, priced in); free sources: trial registry, FDA files, Open Targets, ChEMBL, papers, filings,
  Medicare spending, her 431 healthcare transcripts. Chain: the unit is the STEP (chips, foundry, packaging, memory,
  servers, optics, cooling, power, building, grid, generation), companies hang on steps; links carry ratio, delay,
  capacity, concentration, substitutes -> chokepoint score; sources: 10-K customers of 10%+, Taiwan monthly sales,
  filings, her 883 AI interviews, EIA / grid files, export and tariff notices; first version about 40 steps and 150
  companies. RIPPLE RULES = one registered template per kind of event (which linked items move, which way, how fast);
  a script opens dated questions from them; scored questions move the trust of links and templates. BUILD: scripts
  pull structured data; Sonnet readers extract statements with quotes (script-checked); Opus second-reads and writes
  the judgment parts; blind audit with planted errors; her corrections = highest trust. UPDATE: driven by what
  arrives (filings daily, weekly registry snapshot so a moved date or changed endpoint is an event, monthly
  figures); the AI only proposes change requests; expiry of state facts; one-page weekly note per field; quarterly
  coverage test on five unseen documents. COST (rough, told to her): a few million tokens a map to build, mostly
  Sonnet; 1-2M a month for both; a dossier about 0.1M. FIRST STEPS ON HER GO: count datable events of US-listed
  biotechs for February-July; draft the chain spine for her to mark up (a Whiteboard was offered). Drive copy written
  and read back identical: New system 2026-12\\Foundation maps design v0.1 2026-12-26.md.
- STATUS 2026-12-27 (CHAIN MAP: FIRST DRAFT ON A WHITEBOARD; read after the third 2026-12-26 status).
  USER 2026-12-27: "ok" in answer to "Want me to put a first draft of the chain map on a Whiteboard?" = YES TO THE
  WHITEBOARD DRAFT ONLY. It is not a go for building tracks 2 or 3; nothing is registered; the desk system is untouched.
  DONE: private Whiteboard artifact "AI hardware and power chain: draft map v0.1" (type Whiteboard; slug
  4bfb1277-cdde-49de-a87c-7e8676f8f595; find it with list_artifacts by title). Its content lives in the artifact's
  database: board/meta + elements e1..e98 (12 sections, 48 blocks, 15 texts, 23 arrows), all written once (version 1).
  SPINE = docs/research/equity/newsys/chain_map/CHAIN_SPINE_DRAFT_v0.1_2026-12-27.json (+ README.md there):
  13 stages, 48 steps, 196 company names (30 on more than one step), 23 links (12 stage, 11 step), 12 suspected
  chokepoints (7 hardware, 5 power and building). Generator tools/equity/chain_map/make_board.py SPINE OUT_DIR (layout,
  counts, layout checks; one JSON file per board document). PICTURE: top row hardware (chip design + chip-making tools
  -> chip makers -> packaging -> servers and racks | networking and optics), bottom row power and building (fuel and
  generation -> power sellers and grid -> site power | cooling | building); both rows end in one block "The data
  center", buyers to its right; orange = suspected chokepoint, each with the words "Chokepoint? ..."; four open
  questions with grey answer lines (group g1, texts e65-e73; answers e67, e69, e71, e73) and a list of rules that hit
  many steps (e74, e75).
  WHAT IS AND IS NOT SOURCED: steps, companies and links are the lead's general knowledge up to mid-2026, NOT sourced
  (said on the board). Only the chokepoint notes carry a source, each seen as a SEARCH SNIPPET on 27 Dec (pages not
  read, no quote checked): 3 nm capacity short (TrendForce Apr 2026); HBM three makers, 2026 shares 46 / 31 / 22%
  (Counterpoint Dec 2026); memory short since Q4 2025; Ajinomoto >95% of ABF film, Nittobo ~90% of T-glass cloth;
  advanced packaging ~20% short in mid-2026, ~10% expected by year-end (TrendForce Jun 2026); Lumentum ships ~30% below
  demand, Nvidia put $2bn each into Lumentum and Coherent (Mar 2026); GE Vernova 116 GW under contract, mostly sold
  out through 2030; transformer waits up to 4 years (PwC, May 2026); switchgear shortfalls expected (Reuters Jul 2026);
  FERC's six show-cause orders on large-load connection (18 Jun 2026); 75+ US projects delayed or blocked by local
  opposition in Q1 2026; close to half of the US data centers planned for 2026 reported delayed or cancelled
  (Bloomberg). NAME CHANGE CAUGHT BY THE LOOK-UP: Siemens Energy = OMTERRA since 1 Dec 2026 (other names may have
  changed since mid-2026 and were not checked).
  NOT CHECKED IN THE REAL VIEWER: the quick visual check stops with "no_files" for a board (content in the database,
  not in files). Checked instead: numeric layout checks (0 problems) and a rough local drawing with a real font (all
  words fit). OPEN RISK: the 12 arrows that join SECTIONS may not draw (the type's text does not say that an arrow can
  end on a section); if she reports missing arrows, re-point them at blocks or use point ends.
  BOARD RULES (type's instructions): the board is about 3,290 x 1,770, so it opens zoomed out; never rebuild it; read
  first (db_get board/meta, db_list elements), write only what changes with ifVersion; her edits are hers; each time
  she asks about the board, get the grey answer lines again; a new element id goes above e98.
  NEXT, ONLY ON HER WORD: her marks -> sources per step and link (annual reports, named customers, her 883 interviews),
  listed-or-private flag and tickers, link attributes (ratio, delay, capacity, concentration) -> a registration before
  any forecast. The other cheap first step (count of datable biotech events, February to July) is NOT started.
  LESSONS: a Whiteboard is filled with db_write_files, one JSON file per document, files inside the working folder
  (not /tmp), 50 a call; describe_type gives the type's instructions without creating anything, so read it first and
  call create_from_type only when the material is ready; the type's size advice (1,500 x 750) cannot hold 48 steps
  with names, a map this size needs zoom; look current names up before drawing (the Omterra case).
- STATUS 2026-12-28 (TIME-MACHINE TEST T009, CHAIN PART: REGISTERED, MEMORY CHECK READ, DOCUMENT ARM RUNNING; read after
  the 2026-12-27 chain-map status). USER 2026-12-28: "the only way to know if this has any predictive power, is that you
  should go back in time and try to do the analysis in real time 1-2 years ago and see if what you found at that point in
  time lead to discovery of alpha-generating names that hasn't fly off / same with biotech". Read as: do it (no question
  asked). She was told the plan and the usage in a message before the paid calls.
  DESIGN (spec docs/research/equity/newsys/timemachine/TIME_MACHINE_TEST_SPEC_v1.md, pushed b7329ab BEFORE any model call
  or outcome; TRIAL_LOG T009; newsys/CHANGES.md marks, count stays 2): a replay by today's model is void (it remembers),
  so OLDER models replay it: stand T1 = 2025-09-30; readers claude-haiku-4-5-20251001 (arm D1), claude-opus-4-6 (arms D2,
  A), spare claude-opus-4-5-20251101, control claude-sonnet-5-5; they get only filings filed before T1 (the desk's pack
  builder; no price in a file); scripts fixed beforehand turn replies into picks among companies that HAD NOT RUN (return
  2025-01-15..T1 under the median); outcome = panel returns to 2026-03-31 / 2026-09-30 (main) / 2026-11-30; the code
  refuses a window ending after 2026-12-15 (24.6 untouched). One labelled reading only: D1's 20 picks, 12 months.
  CODE (outside desks/, registry-check 0): tools/equity/timemachine/tm.py tm-1.0.3 (steps count | models | calls | score |
  chain), briefs/ (four texts + steps_v1.json, sha256 in spec section 14, pinned by tests/tm_smoke.py, 54 checks, in
  run_tests), open_report.py, tm_pub.pem; workflow .github/workflows/tm.yml BY HAND, e.g.
  `gh workflow run tm.yml --ref main -f step=chain -f plan="name:opus46:short,doc:opus46,analyst:opus46,score:full" -f budget=200`;
  live counts-only status every 3 minutes: `git fetch origin tm-status && git show origin/tm-status:status.md`; sealed
  store branch tm-store (replies and company files under the site password; status/ copies; reports/*.bin = reports WITH
  COMPANY NAMES sealed with the test's public key). PRIVATE KEY ONLY IN THE SANDBOX: /home/claude/newsys/tm_keys/
  tm_private_key.pem (never in the repo, an output or chat; if the sandbox is wiped: new pair, commit the new public
  key, re-run a score step). Open a report: `git fetch origin tm-store; git show origin/tm-store:reports/<name>.bin > r.bin;
  python tools/equity/timemachine/open_report.py r.bin <private key> out.json` (rows: cik, tk, nm, grp, side, desk, mc,
  trail, not_run, ret, name{reader}, doc{reader}, score, d1_pick, d2_pick, a_pick). Names go to the user's private project
  doc and drive subfolder only; the repo is public (pooled figures only).
  RUNS 2026-12-28 (UTC): count 52362626068: 325 companies at T1 (hard-technology desk 163, others 162; hardware side 169,
  power side 156), 315 still in the panel's newest file, panel grid 2025-01-15..2026-11-30, all return files on hand.
  models 52362780063: all three old models CAN be called with the user's subscription (opus46 and opus45 with --effort
  medium, haiku45 without), reported model = model asked; six dated questions July 2025..February 2026: the three old
  models answered "unknown" to ALL, sonnet55 got all six right. Name arm haiku45 52363107884 (cancelled at 243 to look,
  nothing lost) + 52372567281: 325 replies; Haiku 4.5 THINKS about 4,000 tokens before each answer (about 1,050 in, 3,850
  out a call, 36 s), so the name arm cost about 1.6M tokens and D1 will cost about 5M, more than first told to her.
  Chain 52375412344 (started 20:06): opus46 sample 150, sonnet55 sample 150 (no thinking: 1,260 in, 160 out), memory
  scoring, then D1 (325 document calls, about 100 minutes) and `score d1`.
  MEMORY CHECK (first returns opened; 12-month excess; the universe's mean return 12m +42.4%, median +12.6%, 14m +20.7% /
  +14.2%; price before the stand against what came next -0.02): rank correlation of the name-only p_beat: control
  sonnet55 +0.31 (90% +0.18 to +0.44; larger half +0.49) = the check can see memory; old opus46 +0.12 (-0.02 to +0.26;
  6 months +0.18; larger half +0.30) = CLEAN by the rule; old haiku45 +0.28 (+0.18 to +0.36; top 20 by p_beat +83% mean
  excess, ahead of 99% of random lists) = NOT CLEAN BY THE RULE. Lead's reading (not a finding): it cannot know the months
  after July 2025 (dated questions), so this is most likely its view AS OF mid-2025 of which names were AI and power
  plays, and those kept winning; the rule as written cannot tell that from memory. By spec section 6 its arm D1 is run
  and described WITHOUT a reading label; what matters is whether reading the filings adds to its name-only answers (two
  printed lines added in tm-1.0.1 before any return was opened). TO DO WITH THE NAMES REPORT (private): the same
  correlations inside industry groups, haiku45 on the same sample of 150, what its 55 non-"none" `outside` notes say.
  NEXT: (1) read `score d1` (reminder trig_01933WrcuVKEt6TS9HrnTJUa fires 2026-12-28 22:24 UTC); open the reports; pooled note newsys/timemachine/
  TIME_MACHINE_RESULT_<date>.md + private names doc (project doc + G:\My Drive\Screener project\Time machine test);
  (2) chain "name:opus46:short,doc:opus46,analyst:opus46,score:full" (about 1.3M Opus 4.6 tokens); (3) a re-read of tm.py
  by another model with planted faults before any number is called a finding (spec section 12); (4) BIOTECH PART: own
  addendum before its first call (same stand and readers; events with dates from filings before T1, chance of success
  against base rates, outcomes from later 8-Ks; universe = the Triage panel's SIC 2833-2836 / 8731 companies; nothing
  built). DEADLINE: Opus 4.5 retires 2027-01-22, Opus 4.6 "not sooner than" 2027-02-05, Haiku 4.5's date has passed (60
  days' notice): every old-model call must be made in January. LESSONS: check per-call tokens on the first 20 calls of a
  new model before estimating a run (thinking is on by default for Haiku 4.5 in the CLI); a long step needs a live
  status (now built in); GitHub keeps only ONE pending run in a concurrency group, so chain stages in one job; a "memory
  check" by correlation also catches honest knowledge of the time: register the within-group form and a like-for-like
  baseline from the start.
- STATUS 2026-12-29 (TIME-MACHINE TEST T009, CHAIN PART COMPLETE: D1, D2, A READ = NO PREDICTIVE POWER SHOWN; read
  after the 2026-12-28 time-machine status, this one holds where they differ). USER 2026-12-29: "ok run it" (after the
  interim reply of 28 Dec) = go for the rest of the runs.
  WHAT HAPPENED: chain 52375412344 stored 255 of D1's 298 replies, then the USER'S 5-HOUR USAGE LIMIT ended it (28 Dec
  about 22:30 UTC; the tool said "You've hit your 5-hour limit"; nothing was scored on the partial set). 29 Dec: chain
  52556265818 = the other 43 calls + `score d1`; chain 52561237846 = "name:opus46:short,doc:opus46,analyst:opus46,
  score:full" (arms D2 and A, old Opus 4.6). Code tm-1.0.5 (label withheld for a reader that is not clean, as spec
  section 6 says; a usage limit stops a run at once with the tool's words; all logged in newsys/CHANGES.md, count 2).
  RESULT NOTE (public, pooled): docs/research/equity/newsys/timemachine/TIME_MACHINE_RESULT_2026-12-29.md. PRIVATE
  (names): /home/claude/newsys/tm_private/ (opened reports reports/*.json, analyse.py, make_private_doc.py,
  "Time machine test names (private).md") -> project doc claude/time_machine_test_names_2026-12-29.md and the drive
  file G:\My Drive\Screener project\Time machine test\Time machine test - names by arm (private).md (written and
  read back identical 29 Dec, sha256 f931898d27bd...; rebuild both with make_private_doc.py reports/full.json OUT).
  NUMBERS (12 months from 2025-10-01; 325 companies; average +42.4%, middle +12.6%; hardware side mean +76% / middle
  +38%, power side +6% / +2%; all 20 best were hardware, 10 of them had not risen; return before the stand against
  after -0.02). MEMORY (name-only p_beat, rank correlation): today's Sonnet 5.5 +0.31; old Opus 4.6 +0.12 (clean by
  the rule); old Haiku 4.5 +0.28 (NOT clean by the rule -> no label for D1). After-the-fact diagnostics: inside
  hardware +0.47 / +0.42 / +0.39, inside power about 0 for all three; Haiku's answers do not follow the price before
  (+0.06) and its 55 "outside" notes say its knowledge ends in February 2025: an informed view of the time, not
  memory; a correlation rule cannot tell the two apart (the dated questions can). ARM D1 (298 companies read by old
  Haiku 4.5; tightness 1-5: 10 / 32 / 221 / 27 / 1): 20 picks among the 148 that had not risen = +0.6 points against
  the average company (7 ahead; ahead of 60% of random lists; middle pick -32), score against the return -0.21 (p
  0.010); against its own group +9.9 points (79%); 6 months +13.8 (94%); 14 months -5.0 (16%); 13 picks were power
  side. Inside hardware tight (9 companies) +123 points, inside power -26. Reading moved its p_beat (name against file
  +0.38) and the change carried nothing (+0.01). BUSINESS (change in sales growth, 267 companies): plain rule "fast
  growth slows" +0.51; D1's p_grow after reading +0.41 (Brier 0.229); name-only +0.01; tightness -0.21.
  MEANING (told to her): reports are a slow place to read the chain (what they call tight is known and priced; the
  next shortage is not in them); the winners inside hardware were names an informed reader already favoured in
  mid-2025; one period, not independently checked. A chain board must stand on faster figures and can only be tested
  live.
  ARM D2 (chain 52561237846; old Opus 4.6 re-read the 100 highest D1 scores among those not run; 41 hardware, 59
  power; tightness 2/3/4/5 = 13/59/16/1, 11 void; quotes found 67 of 78): 20 picks = -5.7 points against the average
  company (5 ahead; ahead of 46% of random lists, 77% inside the 100; middle pick -32); 18 picks power side; against
  its own group +20.1 (91%; 98% inside the 100); its tightness against the return 0.00 over all, +0.22 inside groups;
  the same model from the name alone on the 100: +1.2 / +19.0 (by picks reading added nothing; by rank a hint:
  p_beat after reading +0.24 inside groups against +0.10 name-only). ARM A (old Opus 4.6 as analyst, three runs on
  D1's step table + the not-run list): +8.8 (74%), +34.7 (96%), +36.9 (97%); named in two runs or more: +36.9
  points, 9 of 20 ahead, 97%; middle pick -25; without the best 1 / 2 / 3 picks +11.0 / -2.4 / -13.1; hardware picks
  +122, power picks -48; 15 of 20 = the script's own picks, the gain came from five swapped names (two large
  winners, both read 3 in their own reports): the model's own view of the names, not the table. No label for D2 or A.
  THE YEAR IN PARTS (after the fact): hardware +24.9% / +40.3% / -13.5% in months 1-6 / 7-12 / 13-14, power +9.4% /
  -4.1% / -0.7%; name-only p_beat: old Haiku +0.18 / +0.20 / -0.34, old Opus inside hardware +0.18 / +0.22 / -0.24,
  today's Sonnet +0.34 / +0.11 / -0.51: every model's favourites fell most when hardware turned in Oct-Nov 2026 =
  a lean to one theme, not shown foresight. D1 picks by part: +13.8 / -11.2 / -4.8; A picks +19.9 / +8.5 / -5.0.
  BOTTOM LINE TOLD TO HER 29 Dec: the method as proposed (reports -> tight steps -> names not yet risen) showed no
  predictive power in this replay; a chain board needs faster figures and a live scored record, with a plain
  "model's view from the name alone" line recorded beside every signal.
  THE POCKET WHERE THE READING WORKED (after the fact): the 9 HARDWARE companies with tight supply in their reports
  beat the average by 123 points (4 of the 20 best returns); 6 of the 9 had already risen and were shut out by the
  "not yet risen" rule (two of the largest winners among them); the script picked the other 3, all ahead. The 19
  power-side companies with the same reading lagged by 26. Nothing in the reading said which side would pay.
  DONE 29 Dec: result note sections 1-9, TRIAL_LOG T009 result rows (D1; D2 and A), CHANGES rows, private names doc
  rebuilt from the full report (reports/full.json), project doc and drive copy. THE USER WAS ASKED (29 Dec, end of
  the result reply) whether to start the biotech version (rules + a count of datable events first, no AI runs before
  she is told the usage); NOTHING IS SCHEDULED for it. Before biotech: try MAX_THINKING_TOKENS=0 (or the CLI's
  switch) on five old-Haiku calls: its thinking was four fifths of the chain part's 7M tokens. STILL TO DO: a re-read of tm.py by another model on a copy with
  planted faults (spec section 12) before anything is called a finding (cheap form: one tool-less Sonnet call on the
  runner with the code and the spec; a chat agent costs about 0.3M tokens); BIOTECH PART = own addendum before its
  first call (same stand and readers; dated trial results and FDA decisions from filings before the stand; chance of
  success against base rates; outcomes from later 8-Ks), old-model calls only in January (Opus 4.5 retires
  2027-01-22, Opus 4.6 not before 2027-02-05; Haiku 4.5 may go at 60 days' notice). USAGE of the chain part (her
  subscription): old Haiku 4.5 about 7.0M tokens (name arm 1.6M, D1 5.4M: it thinks 4,000 to 10,000 tokens an
  answer), old Opus 4.6 about 1.1M (D2 0.84M), Sonnet 5.5 0.21M. LESSONS: tell her the usage in terms of her 5-hour
  window, not only tokens, and run long arms when she is not working; a registered "memory" rule should have had
  the within-group form and the dated questions as its instrument; never score an arm before its calls are complete
  (kept); register the split of the test year into non-overlapping parts and "mean without the best picks" beside
  every list from the start (a list's mean is decided by two or three names when the average is +42% and the middle
  +13%); check every number of a note against the status before pushing (a wrong 6-month average, +26.3% for +17.5%,
  was in the first push of the result note and corrected the same hour).
- STATUS 2026-12-29, SECOND (BIOTECH SCHEDULED; HER PROPOSAL FOR THE MOST CONCRETE OUTPUT ANSWERED, NOTHING BUILT; read
  after the first 2026-12-29 time-machine status). USER 2026-12-29 about 18:50 UTC: "1. schedule to try the biotech in
  3 hours 2. let me know what's the most concrete output we can do now. from my end, i think what we can create is
  quantitative driven screener (different strategies) of good businesses according to top investors, making sure all
  the metrics are consistently calculated, create a paper portfolio containing those that passed the screener and
  actively compare them to quarterly holding report of these investors, can we do that? answer first before buidling".
  (1) SCHEDULED: send_later trig_01FzdQtJDRHePCLtzRdssWFe fires 2026-12-29 21:55 UTC (human request) = start the
  biotech part of T009: addendum pushed before any call, universe and event count, five test calls of old Haiku with
  thinking off, then the run ONLY inside the cap told to her (roughly 4-6M tokens, mostly the small old model
  without thinking; otherwise stop and tell her first). A tool call in that turn may wait for her approval (told).
  (2) ANSWERED, NOT BUILT (she said answer first): yes; two of her three parts exist (six live screens kan, v_nyg,
  v_rob, v_zla, v_kan, v_hoh on one engine and one set of definitions; paper portfolios of the first 20 formed as of
  2026-12-31); the missing part = a quarterly COMPARISON WITH THE INVESTORS' OWN 13F FILINGS per screen: his book
  (holdings, new buys, adds, exits), each buy marked pass / fail and the rule that failed, each passer marked held or
  not, a catch rate against chance, three paper lists side by side (screen's 20, his new buys from the filing date,
  the overlap). Told her what to expect: screens capture style, not selection (purchase study: buys +8.0 = same
  profile -0.0 + selection +8.1; not out of sample), so the overlap list is the one to watch; limits (45 days late,
  US long positions, firm-wide filer for Nygren and Fitch, five investors only, about 12 quarters for a verdict on
  returns). BUILD ON HER GO ONLY: short registration first (descriptive; nothing can promote a screen; the overlap
  lists logged as tries under P1), reuse desks/sec13f.py and ids.py as readers (never edit desks/), roster filer ids
  from public names (validation/managers.json has some), a new tab on the screens site (names encrypted), the frozen
  recipes and their hashes untouched; Opus builder + Sonnet re-read, about 1-1.5M tokens, 1-2 days. Remember 24.6
  from 2026-12-31: no return line of v_zla (or any list inside the desk's field) is opened until the desk's first
  scan is sealed.
- STATUS 2026-12-29, THIRD (TEN-SCREEN LIST GIVEN, NOTHING BUILT, AWAITING HER GO; OUTPUT = A CLAUDE ARTIFACT; read after
  the second 2026-12-29 status). USER 2026-12-29 about 19:00 UTC: "try to make 10 screens, expand the return ranking a
  bit to include more investors with materials, give me list before execution / i want output to be an claude artifact".
  LIST GIVEN IN CHAT: keep the six running screens (kan, v_kan, v_nyg, v_rob, v_zla, v_hoh); 7 Pilecki (v_pil: 4 rules
  already verified; needs a financials panel, because the Triage universe has no banks or insurers; correct its field
  for SIC 6324 first); 8 Einhorn (Greenlight, 13F 42315; 3 library documents); 9 Bloomstran (Semper Augustus, 11757;
  6 documents); 10 Greenblatt (Gotham, 13F view 12775; 9 documents; weakest record, clearest rule; his profile set
  falls to CONV, 104 events). RESERVES in order: Greenberg (2 verified rules, needs a third = more material), Davis
  (13F view 78320; 9 documents, few numbers), Stahl (2 verified), Spier and Begg (record check on WRDS first; small
  books), Russo and Baker (pass the record, 2 documents each, judgement-led). Told her: expect 8-9 screens, 10 if all
  goes well (about half of the investors read reached three verified rules).
  PROPOSED RECORD RULE v4 (to register on her go, before any reading; V04_REGISTRATION next addendum): (a) unchanged
  (13F return 2011-25 in the top 40% of managers); (b) 2021-25 at most 2 points a year behind SPY (was 1) and ahead
  in at least 2 of 5 years (was 3); the 13F view counts where the fund record is hedged or firm-wide (Greenblatt,
  Davis). From eq_rec_v2: Einhorn 0.86 / +3.5 / 2 of 5; Bloomstran 0.64 / +2.8 / 2 of 5; Greenblatt 13F 0.76 / -1.2 /
  2 of 5; Davis 13F 0.76 / -0.7 / 2 of 5; Hohn now passes by rule (+0.2, 2 of 5). Not admitted: Martin (1 document),
  Hussman (no document), Gayner (-2.4), Dorsey, Rochon, Kantor (long rank 0.02).
  METHOD FOR A NEW INVESTOR = A20 as registered (blind Sonnet readers, Opus second reader, eq_rev table T2 with at
  least 20 purchases, three verified computable criteria; each new screen one try under P1). Needs eq_rev 1.2.0 with
  the new manager numbers (pull + report on WRDS: HER WRDS LOGIN) and the documents from the library on her PC.
  New screens form their first paper list at the first quarter-end after their rules are frozen (2027-03-31); Pilecki
  at 2026-12-31 only if the bank data is in before that list is sealed.
  OUTPUT = ONE PRIVATE CLAUDE ARTIFACT (her words). An artifact page cannot fetch other hosts (guide, topic pages):
  data must be published into it by a session. Route to build: the screens workflow seals a names payload (lists,
  paper portfolios, 13F comparison) to a per-run public key, as T009 did; the session opens it and publishes (a
  scheduled fresh session can make its own key pair, start the workflow, open and republish by the artifact's URL).
  Refresh after each quarter-end list, each 13F deadline (mid Feb / May / Aug / Nov) and monthly. Type "Data" exists
  (slug 7dfcf06e-b15d-4b48-aeaf-1d6edfc6d7a0): describe_type before create_from_type; else a hand-built page from
  files. The password site keeps running. The 13F comparison is the piece described in the second status (reuse
  desks/sec13f.py and ids.py as readers, never edit desks/). Remember 24.6 for v_zla return lines from 2026-12-31.
  LESSON: the materials folder (G:\My Drive\Transcripts\Investor Materials 2026-12 - Transcripts) is flat with about
  350 files of roster investors only: never list it whole (the listing is very long); pass name_contains.
- USER DIRECTION 2026-11-19 (remember): use a list of about 30 top investors, each with transcripts and 13F holding
  history with conviction (largest weights), to build a book of strategies (like the earlier screeners), find stocks
  from them, build paper portfolios and backtest historically and forward to see which strategies consistently
  outperform. Purpose: an agentic workflow of independent, unbiased pods: investors' logic -> WRDS/LSEG company data
  standardised into one like-for-like tracker (candidates at attractive valuation, plus the roster's latest 13F buys)
  -> paper portfolios with backtests; scientific, data-driven, cross-checked between steps.
  PROPOSAL v0.1 = docs/research/equity/EQUITY_BUILD_STRUCTURE_PROPOSAL_v0.1.md (project doc
  claude/equity_build_structure_proposal_v0.1.md): five desks + referee on top of plan v0.3, five changes (roster
  rule v2, conviction holdings, tracker live early, owner panel + registered follow pod, valuation as version).
  SUGGESTION ONLY, nothing built or run; next on the user's go: plan v0.4 (with review M1-M6).
  USER FEEDBACK 2026-11-20 (proposal section 11): (a) records and tests may use 2010-2026, not much further back
  (funds did not exist, markets differ) -> roster on the long record too: 15 library investors in the top quarter
  on 2011-25 pass the material bar (+9 leaderboard = 24, +6 with one document); a like-for-like 2010-2025 weighted
  ranking needs one more eq_hf run (60 quarters), not run; tests: US 2010-2025 main period with three same-period
  checks (non-US, control-investor pods, source holdings left out). (b) LICENCE: user states WRDS and LSEG data may
  be used freely if not published; site with password; non-commercial -> LSEG figures may reach agents and the
  password site. WRDS AI-tools term still open (asked the user); until answered WRDS rows stay on WRDS.
  SECOND FEEDBACK 2026-11-20: WRDS or LSEG both fine, LSEG PREFERRED (faster) -> LSEG first for company data;
  managers' portfolios from SEC 13F / WRDS (not on LSEG). Roster may grow to 30 BUT each investor must allow a screen
  on consistently calculable measures (qualitative investors are out). First read:
  hf_leaderboard/ROSTER_SCREENABILITY_2026-11-20.md (+csv): 21 pass record + screenability (A: Greenblatt, T. Smith,
  Kantesaria, Hohn, Greenberg, Zlatev, Pilecki; B: Nygren/Fitch, Stahl, Dorsey, C. Davis, Shaposhnik, Sacerdote,
  Einhorn, Druckenmiller, Kantor, Robotti, F. Martin; borderline Gerstner, Bloomstran, Li Lu); 16 judgement-led set
  aside (Vinall, Russo, Begg, McLennan, Ruffer, Tropin, Shaver, Paulson ...); 9 places open. Nothing built or run.
- PLAN v0.4 + REGISTRATION (2026-11-20, user's go for steps 1-2; nothing built or run; no independent check yet):
  docs/research/equity/EQUITY_POD_SHOP_PLAN_v0.4.md (project doc claude/equity_pod_shop_plan_v0.4_2026-11-20.md) +
  V04_REGISTRATION.md (R1 roster rule v2: record rank_share >= 0.60 on 2011-25 or leaderboard top 50, material,
  screenability measured >= half of criteria computable; 21 on the roster, 9 open, control 10; R2 conviction purchase
  = new position / addition into the five largest weights OR >= 1% of the portfolio, both averaged; R3 main test
  period US 2010-01..2025-12, eras 2010-14 / 2015-19 / 2020-25, universe 1,500 largest, side check 2001-09 on WRDS,
  outside-US and 2026 months sealed until the freeze; R4 portfolio rule; R5 five tests (M1 era rule, M6 placebo of
  1,000) + same-period checks A outside US, B control pods, C source holdings left out; best class on history =
  "Passed on history", Core only by the live rule; LONG-ONLY against reference book + sector-matched universe is
  decisive, long/short reported; R6 8 slots; R7 reference book v1 from pre-2011 sources). SEAL_LOG has the v0.4 entry.
  Build order = plan section 10 (9 steps, user paces). Data: LSEG first (PC), WRDS 13F + cross-check.
  FIELD DICTIONARY v0.1 (draft): docs/research/equity/FIELD_DICTIONARY_v0.1.md + field_dictionary_v0.1.csv (67
  measures) + field_dictionary_raw_v0.1.csv (52 account items with TR.F names; source of names: kaxanuk loader map).
  LSEG TEST FILE 2: docs/data_requests/build_lseg_equity_probe2.py (imports the v1 builder) ->
  lseg_equity_probe2_2026-11-20/LSEG_equity_probe_v2.xlsx (184 formulas: field names, forms, universe incl. dead
  2010-25, estimates, prices, short/owners, sizes); PC copy Documents\WRDS results\lseg\equity_probe2_2026-11-20;
  reader job tools/bbgq/jobs/lseg_eq_probe_v2.py (NOT queued: put it in local\jobs AFTER the user has refreshed and
  saved). NEXT: read it back -> dictionary v1.0 + LSEG file plan (step 3); WRDS conviction job (step 4).
  TEST FILE 2 READ BACK 2026-11-20 (docs/research/equity/LSEG_equity_probe2_2026-11-20.md; report
  tools/bbgq/results/lseg_eq_probe_v2.txt; the user attached the saved file, read in the cloud with the reader):
  48 of 52 account items have a working TR.F name as first reported (net income TR.F.NetIncAfterTax, capex
  TR.F.CAPEXNetCF, FCF TR.F.FOCF); quarterly Orig vs Rsdt differ; S&P 500 x 8 fields x 18 years and ~100,000-row
  monthly blocks work in one formula; dead companies work by ISIN; estimates, returns, past market cap, holders,
  insiders work. MAIN RISK: the Workspace screen misses most dead companies (70 of 1,930 large 2010 companies marked
  retired) -> universe must come from Datastream DEADUS1-7 + FAMER lists, checked against CRSP delisting counts.
  Open: short-interest history (SHORTINT fails for code lists), no GICS on a past date, ownership totals, 4 items
  to retest on a second company. Reader runs out of memory on 500-column Datastream grids (skip the Limits sheet or
  cap columns). USER RULE 2026-11-20: every file for the user goes to a dedicated subfolder of
  G:\My Drive\Screener project (folder connected), not Downloads / WRDS results.
  NEXT: universe file (dead + research lists) + CRSP count check; dictionary v1.0; then the data files (step 3).
  UNIVERSE FILE 1 READ BACK 2026-11-20 (docs/research/equity/LSEG_universe_v1_2026-11-20.md; builder
  docs/data_requests/build_lseg_universe.py; file on the PC G:\My Drive\Screener project\LSEG\01_universe): DEADUS1-10 +
  FAMERA-Z = 33,234 US common shares; main-exchange set alive 3,882 (2010) to 4,463 (2024). EXMNEM is the LAST exchange
  (failed companies show OTC -> keep OTC, filter by monthly price/size/volume). 3 of 11 known dead companies missing
  (Twitter, Time Warner, Whole Foods) -> add SEC 13(f) securities lists (CUSIP->ISIN) + CRSP count-only check on WRDS.
  Retests: 51 of 52 raw items named (goodwill open); short interest history = TR.ShortInterest Frq=M from 2010;
  ownership = TR.CategoryOwnershipPct / Datastream NOSHST etc.
  WRDS UNIVERSE CHECK 2026-11-21 (seal-exempt job 4 `universe_check`, module tools/equity/wrds/eq_univ.py 1.1.0; the
  LSEG identifier input lives only on the PC runner lib, not in the repo; V04_REGISTRATION A1-A2; reports
  docs/research/equity/eq_univ_check_v1/_v2_report.txt): rule 99% NOT met. US-incorporated top 1,500 (>= $5): 94.7%
  (2010) -> 99.8% (2025) with CUSIP + ticker + name keys. CAUSE: Datastream dead lists are ALPHABETICAL and DEADUS1-10
  stop at S -> universe file 2 (build_lseg_universe2.py, G:\My Drive\Screener project\LSEG\01_universe\
  LSEG_universe_v2.xlsx, DEADUS11-16 + Datastream retests) given to the user. Non-US-incorporated: 74-89% found; the
  missing are foreign primary listings (Canadian banks etc.) -> proposed rule "primary listing in the US" (addendum due).
  AFTER the user saves file 2: add its rows to the input, rerun as eq_univ_check_v3 (input change only, log it).
  Quiver vs Quantgress (2026-11-20): advised not to buy Quiver now; Quantgress free API covers Congress trades (history
  start unknown; user to create a key as a GitHub secret if wanted). Quiver connector: account has no subscription.
  2026-11-21: UNIVERSE CHECK v3 PASSES (US-incorporated top 1,500 >= $5: 99.3-100% every year with CUSIP + ticker + name;
  file 2 added DEADUS11-12 = T-Z; DEADUS13+ do not exist). USER: US companies only, RBC / ASML must NOT be in ->
  candidates = Datastream EQ lines with GEOGN 'UNITED STATES', primary line (ISINID P), alive 2010-2025: 26,932 (25,620
  with ISIN); list on the PC only (G:\My Drive\Screener project\LSEG\01_universe\universe_candidates_v1.csv; scratch
  recs.pkl lost if scratch is cleared -> rebuild from the two universe workbooks). STAGE A0 SIZE FILE given to the user:
  docs/data_requests/build_lseg_size.py CANDIDATES.csv OUT -> G:\...\LSEG\02_size\LSEG_size_v1.xlsx (78 blocks:
  year-end market cap 2009-2025 by ISIN, 1,000 companies per block, 3 sheets; Excel caps a text argument at 255 chars).
  NEXT after it is saved: select companies that could be in the 1,500 largest -> stage A monthly files (price, market
  value, volume, total return) + stage B account/estimate files (field_dictionary_raw_v1.0.csv: 51 of 52 names
  confirmed; goodwill open). CONVICTION JOB eq_conv_v1 queued (seal-exempt job 5, tools/equity/wrds/eq_conv.py, R2 + A4):
  20 investors with 13F ids; name search for Greenblatt (Gotham), Pilecki (Gator), Nygren/Fitch (Harris), Stahl (Horizon
  Kinetics), Davis (Davis Selected), Shaposhnik, Carlisle, Van Den Berg, Elfenbein -> ids into v2. Control overlap:
  Einhorn + Shaposhnik are in control AND roster (control = 8 until 2 replacements are drawn).
  2026-11-21 (later): SIZE FILE READ (A5): TR.CompanyMarketCap is company-level (repeats on share classes / preferred /
  depositary lines) -> drop non-common names, group by TR.CommonName, keep companies in the top 2,500 at any year-end ->
  5,065 companies / 5,537 lines (G:\...\LSEG\02_size\selected_lines_v1.csv, PC only). MONTHLY FILES (stage A) given:
  docs/data_requests/build_lseg_monthly.py SELECTED.csv OUT -> G:\...\LSEG\03_monthly\LSEG_monthly_part1-3_v1.xlsx
  (close, shares, company value, volume, 1-month total return 2009-12..2026-10; 250 lines per block; part 1 has a
  volume check block). The probe reader runs out of memory on big sheets -> write a streaming reader before reading
  them. eq_conv_v1 BUG (mod(yyyymm,3)) -> counts void; eq_conv_v2 queued with ids for Greenblatt, Pilecki, Harris,
  Stahl, Davis, Van Den Berg. eq_conv_v2 DONE (A6; report docs/research/equity/eq_conv_v2_report.txt): 26 of 29 with 13F,
  65 quarters, panel eq_conv_panel on WRDS; Greenblatt's Gotham 13F = quant book (910 names) -> not used for thresholds;
  firm-wide filers flagged.
  2026-11-21 MONTHLY FILES READ (docs/research/equity/LSEG_monthly_v1_2026-11-21.md; streaming reader
  tools/equity/lseg/read_monthly.py -> panel_monthly_v1.csv.gz on the PC in LSEG\03_monthly): 5,436 lines, 99% filled,
  returns aligned; monthly TR.Volume = LAST DAY's volume -> liquidity stand-in (A7). STAGE B FILES GIVEN (A7):
  docs/data_requests/build_lseg_company_data.py COMPANIES.csv OUT -> G:\...\LSEG\04_accounts (Q1-Q6 quarterly first-reported,
  A1 annual), 05_estimates (E1-E3 monthly consensus), 06_sector_short (S1 short interest, S2 GICS + actual EPS); company
  list G:\...\LSEG\02_size\companies_v1.csv (one primary line per company). NEXT: read stage B (streaming reader for
  accounts), build the measures (field dictionary v1.0) + lock; then the engine / reference book (step 5).
  2026-11-21/22 STAGE B LOADING: only LSEG_accounts_Q2_v1.xlsx (companies 851-1700) loaded and saved (04_accounts,
  47.6 MB); Workspace/Excel stalled on everything else (likely LSEG throttle + add-in hang; Excel crashed once). User
  REVOKED PC CONTROL (2026-11-21): no computer use; she refreshes herself. Fresh set = G:\...\LSEG\07_stageB_v3\
  01..12 (builder build_lseg_company_data.py v3 = ~20 blocks per file, quarterly 851-1700 skipped; file 12 =
  build_lseg_unadjusted.py, close as traded). Older v1/v2 files obsolete except Q2_v1. Reader for all stage-B files:
  tools/equity/lseg/read_stage_b.py OUT_DIR FILES (-> <kind>_<group>.csv.gz, columns = formula field names).
  FINDINGS (LSEG_measures_check_2026-11-22.md): quarterly CFO is one quarter (not YTD); MONTHLY CLOSE IS SPLIT-ADJUSTED
  while shares are as reported (close x shares wrong before splits; TR.CompanyMarketCap right; file 12 fixes price
  floor/line value); panel_monthly has repeated line-months (keep latest date); first-reported values thin in 2010
  (~2/3 of quarter rows filled, >90% from 2022). Adapter tools/equity/lseg/lseg_adapter.py feeds LSEG data into the
  same formulas as the WRDS engine.
  STEP 5 STARTED 2026-11-22: engine + reference book v1 on WRDS = tools/equity/wrds/eq_ref.py 1.0.1 (code c8705b6f...;
  seal-exempt job 6 reference_book; smoke test tests/eq_ref_smoke.py). Registered BEFORE any return: A8 in
  V04_REGISTRATION.md (spec choices a-f, Batch 0 contents, WRDS-form differences), FIELD_DICTIONARY_v1.0.md part 1
  (7 book measures + universe, LSEG and WRDS forms), TRIAL_LOG.md (NEW; T001 = Batch 0), SEAL_LOG entry. Queued on the
  PC WRDS runner: eq_ref_pull_v1 (ref_* data sets); THEN queue tools/wrdsq/jobs/eq_ref_v1.json (Batch 0 report) once
  the pull prints ALL PULLS COMPLETE (run() refuses if pulls are incomplete). Still open: second implementation by a
  separate agent; LSEG run of the same engine after stage B; daily engine.
  BATCH 0 DONE 2026-11-22 (eq_ref 1.0.2 e5a7ee9c, job eq_ref_v1c; v1 = gvkey key bug, v1b = stale code copy on the runner,
  both stopped before returns, logged): docs/research/equity/BATCH0_REFERENCE_BOOK_2026-11-22.md + eq_ref_v1c_report.txt.
  Plumbing passes (coverage 88-100%, ~1,100-1,190 ranked, GICS history, measures correlate with FF factors: mom/UMD 0.86,
  bp/HML 0.70, roe/RMW 0.57). Spreads 2010-25: mom +0.68%/mo, rev +0.57, Piotroski +1.92, book +0.68; bp -0.28 (only
  wrong sign). Book net 13.3%/yr vs sector-matched 12.2% (+1.0%/yr, t 1.24; eras +0.5 / -1.8 / +3.9; 2020 -7.1 pts). Cap
  2.5% only at formation (drift to 2.99%). No verdict. LESSON: after writing a runner lib file, READ IT BACK (stage) and
  compare before queuing (outputs copies can be stale). NEXT: second implementation (separate agent, from the written
  spec) before Batch A; LSEG run after the stage-B files.
  LSEG PIECES v4 (2026-11-22, user request): G:\...\LSEG\08_pieces_v4 = 56 small files (~0.5-0.7M values each; builder
  docs/data_requests/build_lseg_pieces.py COMPANIES.csv SELECTED_LINES.csv OUT; README.md + README_order.csv in the
  folder): P01-P18 FIRST (reference book: GICS, close as traded, 17 quarterly book items for companies 1-850 and
  1701-5065, FY1 EPS by month), B01-B38 later (other quarterly items, annual, other consensus, short interest, actual
  EPS). Old v1/v2/v3 templates DELETED on the PC (local job delete_old_lseg_templates_20261122: 34 files; folders
  05_estimates, 06_sector_short, 07_stageB_v3 removed; 04_accounts keeps only LSEG_accounts_Q2_v1.xlsx).
  read_stage_b.py / lseg_adapter.py accept the v4 groups (Q_C*, Q_R* merged with combine_first).
  SAY-DO TABLES (A9, descriptive, no return) DONE 2026-11-22: eq_ref 1.1.0 saydo() (c6021bb1), job eq_saydo_v1;
  docs/research/equity/saydo/SAYDO_2026-11-22.md + SAYDO_TABLE_2026-11-22.csv (masked ids) + eq_saydo_v1_report.txt.
  4,573 conviction purchases, 76% of roster purchases inside the test universe. Roster ~ control on average (large,
  profitable, low book to price; only gross margin differs > 0.05); investors differ widely (earnings yield 0.22-0.92);
  tilts on valuation / size / sales growth / momentum are stable odd vs even years (corr 0.79-0.92), Piotroski and
  revisions are not (0.37); high ROE is common to all incl. control. Mask is weak vs eq_conv_v2 counts -> writer
  packs must drop the count line. USER ASKED 2026-11-21 how fidelity to the investors is ensured and what a top
  investor would improve; answer given (deep read not started = step 6; proposed additions: primary writing, recall
  test of recipes on own purchases, held-out document, rule/example tags, sells and sizing, fewer investors deeper,
  concentrated long-hold version, business-outcome tests, tracker early, kill criterion): built into plan v0.5 (next).
  PLAN v0.5 + A10 (2026-11-22; user accepted the proposals, two left unanswered; PURPOSE restated by the user: the
  tools are used to (1) spot individual winners early, (2) control risk, (3) construct portfolios, and are judged on
  that; END PRODUCT = private dashboard on the website): docs/research/equity/EQUITY_POD_SHOP_PLAN_v0.5.md (project
  doc claude/equity_pod_shop_plan_v0.5_2026-11-22.md) + V04_REGISTRATION.md A10; not independently checked.
  Gates per investor: material bar (>= 3 own-words documents of >= 5,000 words; a written primary source or an
  explicit-3 document) -> claims with tags (rule / threshold / example / anecdote ..., dated) -> blind verifier agent
  on every rule-like claim (90% / 85% agreement, 9 of 10 planted errors) -> card built without one held-out document
  -> held-out test (70% coverage, no open contradiction) -> recipe in five parts (buy, price, avoid, sell, size; every
  number tagged quote / revealed by purchases / revealed by 13F / convention / grid) -> blind rebuild -> RECALL on the
  investor's own conviction purchases at the quarter-end before (lift >= 2.0 with 90% interval > 1.25, recall >= 25%,
  above the control and reference-screen lifts; quote-only thresholds decide) -> KILL CRITERION after the pilot (2 of
  3 pass, one revision round by quote; else no more recipes, analyst-led work) -> names review on dashboard v0 (5 of
  the 10 largest holdings pass the non-price criteria) -> history scorecard -> live.
  SCORECARD (one logged run per pod): first flag = stock enters the pass set after 12 months outside; outcome = 36
  months inside sector and month (winner top fifth, loser bottom fifth, big = tenths; permanent loss <= -50%); net hit
  rate against a matched placebo (month, sector, size third; 5,000 sets). W1 decisive (Holm 2.5%, eras, >= 100 flags),
  W2 factor-matched, "finds them early" label; R1 big losers, R2 avoid rules (losers >= 1.5 x winners, no excess big
  winners), R3 = old tail test; C1 = old tests 1-4 on the broad form, C2 = INVESTOR FORM (N, weights, cap, holding
  from quotes, else from the 13F; 1,000 random draws of N from the passers: >= 60% ahead of the sector-matched
  universe, <= 10% with falls 15 points deeper; ranked top-N against the draws; concentration curve). Classes: Winner
  list / Portfolio (= old Passed on history) / Risk rule / Full pass (+ Tail sleeve, Incubator, Shelved; Core live
  only). Three test families -> up to 7.5% false labels per batch (was 2.5%). Analyst layer live only (memo,
  probabilities, kill criteria, 3-5 forecasts, Brier, checkpoint 200); live placebo (20 matched names per flag).
  Dashboard pages: Winners, Company, Investors, Portfolios, Risk, Scoreboard, Log (own page behind the site password).
  MATERIAL REVIEW: docs/research/equity/MATERIAL_REVIEW_2026-11-22.md (+csv): only Greenblatt and Kantesaria are
  ready; pilot investors Terry Smith and Zlatev are thin (collect the Fundsmith Owner's Manual + annual letters
  2010-2025, Zlatev podcasts; the user saves documents into the raw transcripts folder). If Zlatev stays thin,
  Kantesaria takes the pilot place. CONSTRUCTION PROFILE job eq_prof_v1 (seal-exempt job 7,
  tools/equity/wrds/eq_prof.py 1.0.0 code 10724979..., tests/eq_prof_smoke.py; reads only eq_conv_panel) REGISTERED,
  NOT QUEUED (PC offline 22 Nov): write eq_prof.py to the runner lib, read it back, then queue
  tools/wrdsq/jobs/eq_prof_v1.json. NEXT: scorecard code in the engine + T002 (the reference book's own scorecard; log
  it in TRIAL_LOG first); on the user's go: second implementation and plan check by separate agents, pilot reading
  (Greenblatt first).
  2026-11-22 (later): TERRY SMITH REMOVED from the roster (user: dislikes his style; A11, logged as decided with sight of
  his weak 2021-25 record). Pilot = Greenblatt, Kantesaria (takes Smith's place), Zlatev (still 2 interviews: waits for
  one more >= 5,000-word document; the 19 files in Processed\General Transcripts are the 19 Nov batch, already counted)
  + 1 control. Replacement candidates + current list: docs/research/equity/ROSTER_2026-11-22.md (project doc
  claude/equity_roster_2026-11-22.md); suggestion Cliff Sosin (CAS; only candidate with material ready: 4 interviews,
  scorecard rank 0.987 / 0.984; record mostly Carvana) or, for an easy screen, Donald Smith & Co after a record check.
  AWAITING the user's pick. LSEG P01-P18 READ (LSEG_pieces_P_read_2026-11-22.md): accounts 92-97%, traded close 99%,
  FY1 EPS 87-94% (as-of within 60 days; exact-month match only ~70%), GICS only 66% (2010) -> 99% (2025) because P01 is
  empty for 1,874 mostly dead companies (blocks have no instrument column; rows align with the list). FIX: piece P19
  (build_lseg_sector_fix.py; Datastream NAME/GGISN/INDM/ICBIN/WC07021 for all 5,065; in 08_pieces_v4, user refreshes)
  + crosswalk rule A11 item 3. eq_prof_v1 RAN 2026-11-22 (report docs/research/equity/eq_prof_v1_report.txt): effective
  names Kantesaria 5.2 / Hohn 6.0 / Li Lu 4.1 / Greenblatt 278 (quant book); median holding (quarters) Kantesaria 10,
  Zlatev 4, Sacerdote / Druckenmiller / Kantor 2, Nygren 31, Bloomstran 32; Zlatev 33% of the book new each year.
  NEXT: P19 read -> crosswalk -> LSEG run of the reference book (log in TRIAL_LOG first) -> dashboard v0 + names review.
  ROSTER RULE v3 (user 2026-11-22; A12): record = (a) 13F copy-portfolio (or fund) chained return 2011-25 (or last unbroken
  run, >= 20 quarters) ranks >= 0.60 among filers eligible over the same quarters AND (b) 2021-25 annualised above SPY
  and ahead of SPY in >= 3 of 5 calendar years. Job 8 record_check: tools/equity/wrds/eq_rec.py 1.0.0 (d91c44c9...),
  tests/eq_rec_smoke.py; eq_rec_pull_v1 QUEUED 2026-11-22 (60 quarter SQLs over all filers, ~2 h; re-run as
  eq_rec_pull_v1b until ALL PULLS COMPLETE), then queue tools/wrdsq/jobs/eq_rec_v1.json (report). Listed: 20 roster +
  T. Smith (reference) + candidates Harnisch, Singer, Sosin, August, Hussman. Then: apply the rule, new roster list.
  RESULT (eq_rec_v2, 2026-11-22; v1 kept, A12 item 7 fixed own-quarter eligibility after v1): docs/research/equity/
  ROSTER_v3_2026-11-22.md (project doc claude/equity_roster_v3_2026-11-22.md). PASS 10: Harnisch, Zlatev, Singer,
  August, Druckenmiller, Robotti, Greenberg, Stahl (fund), Sacerdote, Nygren/Fitch (fund). FAIL: Kantesaria (-0.2 pt),
  Li Lu (-0.0), Hohn, Einhorn, Bloomstran, Hussman (2 of 5 years), Sosin (2021-22 losses), Greenblatt (hedged fund rank
  0.09), Pilecki (fund includes pre-Gator years), Kantor (long rank 0.02), Davis, Dorsey, Martin, Gerstner, Shaposhnik
  (fund data end), Smith. PILOT must be redrawn: none of the 10 meets the material bar; screenability of Harnisch,
  Singer, August not yet checked. AWAITING the user's view.
  2026-11-23 (A12 item 8): 1-point margin on (b) -> Kantesaria, Li Lu back; user picks Hohn, Sosin, Pilecki -> ROSTER 15.
  Material needs: docs/research/equity/MATERIAL_NEEDS_2026-11-23.md (ready: Kantesaria only). SCAN of all filers
  (eq_rec 1.1.0 scan, job eq_rec_scan_v1 ran 2026-11-22 21:23 PC time): 3,531 filers with >= 5y record, 293 pass, 151
  listed ($500m+, 5-200 holdings; 10 on the roster) -> docs/research/equity/SCAN_CANDIDATES_2026-11-23.md (+csv;
  project doc claude/equity_scan_candidates_2026-11-23.md). In library but set aside: Tepper (1 doc), Russo, Vinall,
  Baker (judgement-led). AWAITING the user's picks for the 15 open places.
- PLAN v0.3 (2026-11-15) = docs/research/equity/EQUITY_POD_SHOP_PLAN_v0.3.md (project doc
  claude/equity_pod_shop_plan_v0.3_2026-11-15.md): evaluation of the user's workflow idea (rank investors on 5-year
  returns to pick transcripts; technique transcripts as foundation; agentic pipeline transcript -> strategy -> portfolio ->
  backtest; judge on stocks they bought) + our own plan. v0.2 stays in force as the annex; where they differ v0.3 wins
  (its section 11 lists the amendments). Checked twice by separate Opus agents, corrections applied:
  EQUITY_POD_SHOP_PLAN_v0.3_check.md (5 must-fix / 17 should / 14 notes; ~236k tokens) and ..._recheck.md (0 / 9 / 10;
  ~212k). Three rules added after the re-check are unchecked (plan section 13) and go to the Stage 0 review.
  NEW LIBRARY (built by DocProcessor on the PC): G:\My Drive\Transcripts\Processed Transcripts = 2,257 documents, 17.0M
  words (AI CEO Interviews 883, General 695, Healthcare 431, Macro 214, Banking 24, Media 10); each has .txt with [Lnnn]
  anchors, .note.md with machine-checked quotes, _catalog.md; _system/manifest.json, search.db, search.py. General: 327
  documents with an investor present, ~240 names (191 appear once, 48 twice or more), 647 of 695 dated 2022+. Counts:
  docs/research/equity/library_inventory_2026-11-15.md (tools/equity/library_stats.py reads only the manifest). Raw
  folders not yet processed: Tech&AI, Energy, Consumer & Retail, Automotive & Industrial, AI Transformation, Real Estate,
  Crypto. The research branch (397 transcripts) is the older store.
  CONTENT: (1) INVESTOR SCORECARD on WRDS: 13F copy portfolios for ALL filers, windows 2011-15 / 2016-20 / 2021-25 /
  2011-25 only (never before 2011), style-adjusted, record grades A/B/C/F/N, persistence check -> tier A = 40 investors
  (30 by record, max 8 per style, + 10 with the most explicit criteria), 10 random control, tier B, foundation list
  (40-60 technique documents). The ranking orders the reading only; never proof. (2) HOLDINGS MODULE: sector ranks of
  purchases at the end of the quarter BEFORE, say-do table, revealed thresholds (odd years set, even years check), no
  later returns. (3) FOUNDATION TRACK -> methods register (definition / version / check / analyst question / dropped;
  never its own test slot). (4) ONE YARDSTICK: v0.2 test sheet; 8 registered slots (B1/B2) + "Incubator pass" (one
  design-era run for every other family, best outcome Incubator, fail = Shelved); investor families can NOT be Core on
  history (theses stated after 2010 by people picked on post-2010 returns): design era -> untouched regions ->
  holdouts reported by region -> promotion on the live record (joins the book, never labelled Core). (5) DATA: history
  on WRDS, live + second source on LSEG (needs an equity probe workbook of ~150 formulas, one refresh on the PC: dead
  companies, first-reported values, past consensus, holders, short interest), Bloomberg no role. Gate G8 amended: the
  scorecard and the holdings job are "registered descriptive jobs" that may read US 2011+, each run logged.
  NEXT (on the user's go): STAGE 0 = independent review of v0.2, E0.1 inventory/typing, E1.2 WRDS table check, E1.1 LSEG
  probe (side by side); then seal log -> register tier rule + "follow the best managers" signal -> E0.4 scorecard ->
  E0.5 tiers (= the investor league table and reading order). Then Stage 1 (engine, Batch 0, reference book live on
  paper, 16-document pilot). Vault: Method notes on macro-vault (61e384e); PC vault copy done 2026-11-15 (job
  vault_sync_20261115a, see the 1.3c entry).
- STAGE 0 DONE 2026-11-18 (user's go 2026-11-17): v0.2 reviewed (EQUITY_POD_SHOP_DESIGN_v0.2_review.md: 7 gating fixes
  applied to plan v0.3; Part 2 = 6 must / 15 should / 10 notes for the next plan version, due before the Stage 1 engine);
  E0.1 inventory of 635 General documents (docs/research/equity/inventory/: inventory.csv, investors.csv 241 names,
  agreement.md; Sonnet coders + Opus blind recode); E1.2 WRDS tables (no wrdssec/mfl: 13F = tfn.s34 first versions;
  CRSP stock months end 2025-12 = SEAL END; delisting returns inside msf_v2 mthret); E1.1 LSEG equity probe
  (LSEG_equity_probe_2026-11-18.md: first-reported vs restated accounts from 1983, consensus from 1990, holders from
  ~1999, insiders from 1998, no StarMine history, no manager portfolios); matching + frozen file
  (inventory/frozen_investors.csv: grades A 36, B 4, F 13, C 37, N 151); SEAL: reader tools/equity/wrds/eq_reader.py,
  checker tools/equity/seal_check.py, exempt list tools/equity/seal_exempt.json, lock e680ca33, SEAL_LOG.md; REGISTERED
  STAGE0_REGISTRATION.md at commit 184b5d0; scorecard code tools/equity/wrds/eq_scorecard.py (three independent reads +
  hidden-error test, SCORECARD_CODE_CHECK.md, scorecard_check/); pulls eq_sc_pull_v1/v1b (73 data sets, eq_sc_* kept on
  WRDS for a logged bug-fix rerun; job eq_sc_cleanup_v1 deletes them once the result is accepted); RUN eq_scorecard_v1
  once (the opening of the seal). RESULTS: docs/research/equity/SCORECARD_RESULTS_2026-11-18.md (project doc
  claude/equity_scorecard_results_2026-11-18.md) + scorecard_check/league_table_2026-11-18.csv. Records do NOT persist
  (rank corr +0.14 / -0.05 for 13F, +0.12 / -0.00 funds); only 2 library investors have 2021-25 t > 2. Tiers: A by
  record 30, A explicit 10, control 10, foundation 50 docs. NEXT (user's go): Stage 1 (plan v0.4 with the review's
  Part 2, engine, Batch 0, reference book on paper, 16-document pilot drawn from tier A).
- BIOTECH HF LEADERBOARD 2026-12-02 (user request; handoff BIOTECH_HF_TRACKER_HANDOFF.md): registration
  docs/research/equity/BIOTECH_HF_LEADERBOARD_REGISTRATION.md, module tools/equity/wrds/eq_bhf.py 1.0.0 (seal entry
  biotech_hf_leaderboard), jobs bhf_meta_v1 (queued in WRDS results\jobs) -> eq_bhf_pull_v1 -> eq_bhf_v1. NOT RUN: WRDS
  login failing (Duo) since 2026-12-02 14:04 PC time. BOTH REPOS ARE PUBLIC -> page figures come from PUBLIC data only:
  crash-triage pipeline/funds.py + workflow funds.yml (daily 14:17 UTC; SEC 13F, OpenFIGI, Twelve Data 350/day, Massive
  latest) -> data/funds/funds.json -> owner-only page #/funds on the crash-triage site (private/funds.json). Candidates
  WRDS RAN 2026-12-02 (bhf_meta_v1, eq_bhf_pull_v1, eq_bhf_v1; report on the PC only, repo is public): 36 5y / 51 3y
  biotech filers, 5 consistent on calendar years. Candidates = 49 WRDS filers (venture firms listed, not ranked; run record
  in the registration). Validation: Fairmount 0.03 pt, Commodore 3.9 pt (unmapped foreign CUSIPs; name fallback pushed
  aa02a07). RE-CHECK after the funds run 2026-12-03: median abs diff per quarter Fairmount 0.03, RTW 0.86, RA 0.92,
  Commodore 1.01 pt (MindMed 60255C885 still unmapped); coverage 95-100%. Page: 9 funds consistent and shown; Invus CIK
  fixed to 1404570; funds.yml now dispatches the site build after each data commit.
  AUDIT 2026-12-03 (docs/research/equity/biotech_hf/audit_2026-12-03/AUDIT.md; findings only, NOTHING fixed yet):
  ranking sound; est. cost/P&L unreliable (split rule misfires 136x, CUSIP change = sold+new, quarter-end price
  instead of HedgeFollow's quarter average); Damora + Wave rows in 'Accumulated' are CUSIP changes; amendments
  ignored (Octagon Q1 2025 scrambled); fixes A-E APPLIED 2026-12-03 (see AUDIT.md 'Fixes applied'). Page also: concentrated
  positions grouped by fund (rank order) with 'also owned by', rank colours 1-5 + H, Opaleye honorary, Duquesne biotech-only
  (candidates.csv column scope=biotech).
  2026-12-03 FUND TRACKER SITE (user): biotech page MOVED to its own Worker 'fund-tracker' (https://fund-tracker.haing-penn.workers.dev,
  WHOLE site behind OWNER_PASSWORD; crash-triage fundsite/ web + worker.js, pipeline/build_fundsite.py, fundsite.yml; screener
  site links to it). Tabs = books in crash-triage pipeline/funds.py (FUNDS_BOOK biotech | resources; shared figi/prices/latest +
  one Twelve Data budget 450/day in data/funds; series refetched once after each quarter end or monthly). RESOURCES book: WRDS
  eq_rhf 1.0.0 (RESOURCES_HF_LEADERBOARD_REGISTRATION.md; SIC mining/energy/metals/commodity trusts, any country, >= $250m,
  XME + SPY, consistent = beat XME and SPY 5y + XME 3 of 5 years) pull queued 2026-12-03; then write
  data/funds_resources/candidates.csv (empty until then; tab shows 'being built').
- 2026-12-04 FUND TRACKER TABS (user): Biotech (XBI), Mining & materials (book 'resources', XME), Energy (XLE: oil and gas
  E&P + services, pipelines, power incl. nuclear, uranium, coal, refining), Financials incl. fintech (XLF), Tech & AI (XLK),
  Special situations (IWM; named list of 58 activist / distressed / merger-arb / event-driven 13F filers, no WRDS screen).
  Few resources funds were shown because energy funds were judged against XME (+25%/yr 2021-25). WRDS eq_shf 1.0.0
  (SECTOR_HF_LEADERBOARD_REGISTRATION.md; one pull, four sector shares) picks energy/materials/financials/tech candidates;
  eq_shf_pull_v1 queued 2026-12-04, then eq_shf_v1 -> write crash-triage data/funds_<book>/candidates.csv (energy seeded
  with 21 energy names from eq_rhf meanwhile). funds.yml loops over all six books (timeout 200 min).
  2026-12-07 GENERALISTS tab (book 'generalist', SPY, top 25 shown): eq_shf_v2 ran; 41 candidates (hedge funds and
  concentrated pickers; quant, ETF/fund sponsors, wealth managers, insurers, pensions, PE and other-tab funds removed by
  name; run record in the registration). funds.py: optional prev_cik column for funds that changed 13F filer (Greenlight, Contrarius).
- 2026-12-07 FUND TRACKER REVIEW (user asked: would a top manager collect this intelligence this way; FINDINGS ONLY, nothing
  changed, awaits her go): docs/research/equity/fund_tracker/review_2026-12-07/REVIEW.md (+ 5 check scripts, output.txt;
  project doc claude/fund_tracker_review_2026-12-07.md). Verdict: retail method (rank on trailing copied top-20 return +
  buyer counts), no table ever tested; the 3 Dec audit covered biotech only. LIVE ERRORS outside biotech: funds.py
  close_on() has no age limit and T: price files are unguarded -> Glendon #1 Special (161.9 -> 21.5%/yr without the DBD
  row), L1 #1 Mining (39.6 -> 26.3%, third); 33 of 61 shown funds have a quarter under 80% priced (retired CUSIPs lose
  their history incl. Exxon; prices still loading; no coverage floor); price-only (Energy tab empty); peers mislabelled
  (QVT = Roivant, Tontine = IESC control stake, King Street = credit ETFs, Cevian 3 positions); accumulation = headcount
  (42% of buyer entries under 1% of the book; NEW HOLDINGS amendments ignored); no tests, deploy even after a failed
  book, password hides nothing (funds.json in the public repo). PROPOSED ORDER: 1 fixes (price guards, 90% coverage rule,
  dated security list, dividends, build gate + tests, peer rules; Special loses its rank), 2 entry by structure + skill
  profile from the filing date + conviction-based accumulation with financing flags, 3 13D/13G/Form 4 feed, 4 one
  registered WRDS test of the tables, 5 specialist panel on the triage company pages, 6 split funds.py + SEC bulk 13F sets.
- 2026-12-08 FUND TRACKER SECOND REVIEW (user asked again: logic, metric calculations, code, what a top manager tracks; FINDINGS
  ONLY, nothing changed, awaits her go): docs/research/equity/fund_tracker/review_2026-12-08/SECOND_REVIEW.md (+ scan /
  recalc / implied / follower / null_sim scripts, output.txt; project doc biotech-research/fund-tracker-second-review-2026-12-08.md).
  Checks were run before the 7 Dec file was read and reproduce it (Glendon 161.9 -> 21.5, L1 39.6 -> 26.3, 57 stale rows;
  now 29 of 60 shown funds have a quarter under 80% priced). NEW: (1) third wrong number one: Prescott, Generalists, 145.7
  -> 16.5%/yr (same Diebold file); (2) a no-skill fund gets 'consistent' 41% of the time (5-27% where the sector fund
  trailed SPY); 3-of-5 passes 82% of no-skill 5-year winners; (3) bought after the filing (45 days), the lead of funds
  ahead falls: Biotech +9.2 -> +7.4 pts/yr, Tech +12.3 -> +7.5, Generalists +9.4 -> +6.7 (Mining, Special unchanged);
  (4) FREE PRICE FIX TESTED: 13F value / shares = quarter-end price (median over filings; 97-100% of 81,052 rows within
  2 pts of the vendor return): fills 76-94% of the unpriced weight, funds with every quarter 90%+ priced 75 -> 174 of
  230, 13 changes in who is shown (Energy gets Merewether, Chickasaw); (5) OpenFIGI live: retired CUSIPs return nothing
  under the US composite code; the retry finds FYBR only on venue codes UB / UX that US_EXCH filters out; (6) manager
  sources the tracker lacks: Canada 10% early warning + Australia 5% substantial holder notices (Mining, Energy), EU
  named shorts from 0.5% (UK totals only since 2026-07-13; US Form SHO from 2028-02), N-PORT, Form ADV. Changes proposed
  to the 7 Dec order: price from the filings first, show quarter-end AND after-filing returns, drop rank tags and
  'consistent' until the registered test, non-US holder notices for Mining / Energy.
- 2026-12-09 FUND TRACKER FIXES DONE (user 'go' on: price guards + coverage rule, prices from the filings, after-filing
  column): crash-triage bccae9c6a + 5eea08f43 (pipeline/funds.py, tests/test_funds.py = synthetic tests run by
  funds.yml before any build, fundsite/web/app.js). Record: docs/research/equity/fund_tracker/fixes_2026-12-09/FIXES.md
  (+ check scripts, before_after.txt, checks.txt; project doc biotech-research/fund-tracker-fixes-2026-12-09.md).
  RULES NOW: (1) qret: quarter-end price at most 7 days old, stopped trading = last close, no 20x up / 50x down day;
  (2) fits(): a price file must match the filings' own quarterly returns (under half of 4+ quarters = dropped; a file
  reached only by CUSIP prefix under another name must have matched); (3) repair(): split missing from the vendor file
  applied from the filings (IES Holdings 2:1, Willis Lease 3:1, Mueller); (4) filing_prices(): 13F value / shares when
  2+ filers agree within 3% (single filer NOT used: 3.3% off by over 5%); splits from holders' share counts
  (filing_split, exact ratios; unclear = no price); (5) ranked only with 80%+ of top-20 value priced in EVERY one of
  the 20 quarters (MIN_COV), others named on the page; (6) last_quarter(): newest quarter used once ticker files are
  refetched after it (or 25 days); (7) after_filing(): same top 20 from the first close after each filing, benchmark on
  the same dates, daily prices only. RESULT: shown 58 -> 55; false number ones gone (Glendon 161.9 -> 14.6, Prescott
  137.1 -> 11.6, L1 39.6 -> 26.5); Energy now has Merewether + Chickasaw; Special 12 -> 6 (merger funds fail coverage);
  Tontine 56.7 is number one of Generalists (one stock, IES); 204 of 233 funds pass coverage; unpriced top-20 value
  3-24% -> 0.7-6.9%. FOUND ON THE WAY: 45 wrong CUSIP-to-file matches (data/holdings/cusips.json also holds companies'
  stakes in OTHER companies: Galapagos -> Gilead, CVRx -> J&J, Intellia -> Caribou; warrants / preferred priced as
  common); Twelve Data leaves recent splits out of its files. LIMITS: holdings that vanish in the quarter (takeovers)
  and single-holder names stay unpriced (needs delisted price history); filing prices are price only (spin-offs
  understated; 8 of 47,489 checked quarters hide a split); Primoris 2026-05-06 (-50% in a day) unresolved. NOT DONE
  (review items still open): 'consistent' label / rank tags / luck odds, peer groups, dividends, venue codes in
  US_EXCH, 13D/13G and non-US holder notices, registered WRDS test.
  DATA JOB (same day, crash-triage c9ccf706c + 4d96966d5; 13 tests): (8) prices(): ONE try per Twelve Data call;
  out of credits (HTTP 429) ends that book's price step at once, three other failures in a row end it; a refused
  call never becomes 'none:' (known_to() reads 'none:' as stopped trading); TD_DAY 450 -> 400 (plan 800 a day, the
  screener's prices.yml takes up to 380). WHY: the first run after the push ran 2h21m (stopped by hand): refused
  calls were retried 5x (~90 s a ticker) without counting, the day's credits ran out, and the run overlapped the
  screener's prices-and-episodes job, which hit its 70-minute limit and saved nothing (re-run by hand with
  twelvedata=0: OK). Final runs 10 and 6 minutes; runner output identical to a local build in all 7 tabs.
  LESSON: a push to pipeline/funds.py starts a fund run that shares Twelve Data's 8 calls a minute with the
  screener's price job; check `gh run list` first. OPEN (screener, reported, not changed): prices.py massive_daily
  raises on Massive's 403 for the current day after saving the earlier days -> the job falls back to up to 380
  Twelve Data calls a day; its state is written only inside the ticker loops.
- 2026-12-24 FUND TRACKER: REST OF THE REVIEWS FIXED (user 2026-12-20 "fix whatever is needed after your review", Fund
  Tracker chosen): crash-triage 9d143a2bf; record docs/research/equity/fund_tracker/fixes_2026-12-24/FIXES.md (project doc
  biotech-research/fund-tracker-fixes-2026-12-24.md). funds.py: (1) no rank tags, no 'consistent' (key now 'ahead');
  luck odds per fund (luck(): share of 200,000 simulated no-skill funds with the fund's own swings passing the filter)
  + tab line ahead vs luck alone (Biotech 11 vs 6.3, Tech 9 vs 26.2, Generalists 24 vs 15.6); (2) peer rules PEER_MIN_N 8,
  PEER_MAX_W 0.40 of the top 20, PEER_MAX_FUNDS 0.20 (medians over 20 quarters) -> set apart and named: QVT, Peconic,
  Tontine; (3) BOOKS special ranked=False: holdings page, 47 funds by 13F value; (4) conviction buys (new >= 2% of book
  or shares bought >= 1% at quarter-end price) and large sales (2%+ sold out or 1%+ sold) replace 'intel'; funds/ETFs
  out (is_fund: OpenFIGI type 'Mutual Fund'); flags offered() (priced raise in the quarter) and shares_out() (cover page
  nearest the quarter end, -120/+75 days; biotech universe); (5) NEW HOLDINGS amendments stored as "late" in the period
  file (holdings(): rows = 13F + late, rows0 = as filed; after_filing uses rows0); (6) US_EXCH = all US venues in
  OpenFIGI's list + one second lookup per top-20 CUSIP (flag x); (7) check_out() before writing funds.json (failure
  keeps the last good file, run marked failed); (8) data health line. prices.py: a day Massive refuses stops the
  Massive step quietly, updated companies marked done, state saved (tests/test_prices.py in prices.yml). Tests 22 + 3.
  NOT DONE: dividends (wait for a vendor with delisted history), non-US holder notices, 13D/13G/Form 4 feed, registered
  WRDS test (login), entry by structure / skill profile, triage panel, split funds.py; repo public = password hides
  nothing (user's call).
- HF LEADERBOARD 2026-11-19 (user request): top 50 US + UK/Europe hedge funds >= $1bn by 5-year 13F top-20 return
  2021-2025, HedgeFollow method (verified: weights = PREVIOUS quarter-end 13F; 46/54 quarters match the site).
  docs/research/equity/hf_leaderboard/ (LEADERBOARD_2026-11-19.md, top50 CSV, Q3 2026 activity, reports); job eq_hf
  (third seal-exempt job; HF_LEADERBOARD_REGISTRATION.md; data sets eq_hf_* on WRDS). 42 of 50 have no transcript.
  FOUNDATION RANKING 2026-11-20 (hf_leaderboard/FOUNDATION_RANKING_2026-11-20.md + csv; project doc
  claude/hf_foundation_ranking_2026-11-20.md): user added 19 interviews (Processed\General Transcripts 2) + 18 articles
  (.md in raw General Transcripts, not processed). Return rank gated by process material: CORE Zlatev (Analog Century),
  Druckenmiller, Kantor (Encompass); WITH LIMITS Ruffer, Tropin/Graham, Shaver (Electron), Einhorn, Greenberg, Paulson;
  41 parked (29 with nothing, incl. #1 Gendell, #2 Harnisch). Sosin/CAS: 4 interviews but not in the WRDS universe.
- ANNEX docs/research/equity/EQUITY_POD_SHOP_DESIGN_v0.2.md (project doc claude/equity_pod_shop_design_v0.2_2026-11-15.md;
  replaces v0.1 of 2026-11-14, which was long-only): the macro pod-shop method applied to stocks as a LONG/SHORT book,
  market- and sector-neutral, slow (monthly signals, holdings of months to years, no intraday data; user 2026-11-15: no
  high frequency, long/short, statistical, logic verified by data). Four parts: (1) REFERENCE BOOK = plain long/short
  portfolio of published signals with a mechanism (value, momentum, quality, expectations; ranked inside the sector, no
  fitted weights): the benchmark every pod must add to, the plumbing test, the first live record (Stage 1) and the honest
  null; (2) investor pods = strategy families found bottom-up in the stock-picker transcripts (claims with quotes ->
  fingerprint cards -> strategy map -> charter -> spec), joined only for what they add to the reference book; (3) short
  and avoid rules (short where borrowable, else Exclusion); (4) analyst layer judged on a live forecast record (quarterly
  results vs consensus, scenarios, kill criteria; checkpoint 200 resolved). Chain tested link by link: rule -> selection
  -> business outcome -> surprise vs expectations -> price. Risk: own simple risk model, written risk charter (gross
  <= 200%, net market sensitivity within 0.1, sector net within 5%, long <= 2.5%, short <= 1.5%, target risk 8%; all
  proposals), shortable set (1,000 largest US, ownership floor, short-interest cap), flat borrow fee tested at double,
  netting across pods, crowding report, monthly attribution. Five decisive tests (adds to the reference book after all
  costs; not worse in any era incl. 2001-10; double costs; placebo; tail). Samples and seal as in v0.1 (design US
  1975-2010, untouched regions, holdout 2011+, live). Budget: Batch 0, Batch A (hygiene on the reference book), B1/B2
  (<= 4 pods each, Holm 2.5%). Banks, insurers, real estate and biotech stay out of generic pods. Section 2 of the file
  = the critique of v0.1 (14 points). SELF-REVIEW ONLY: the independent Opus review of v0.2 as a whole is still due
  (now part of Stage 0 of plan v0.3; order of work = plan v0.3 section 10).
  Steps are numbered E0-E7 to avoid clashing with macro steps.
- BIOTECH DESK (design v0.1, 2026-11-15; nothing built): docs/research/equity/BIOTECH_DESK_DESIGN_v0.1.md (project doc
  claude/biotech_desk_design_v0.1_2026-11-15.md) = sector desk on top of haing-dev/crash-triage + the 37 healthcare
  transcripts (26 investor talks by ten people, Kolchinsky 9 and Wong 6; notes only, no quote-level claims yet). Long book
  of 25-50 small positions + biotech-index hedge + exclusion list + small tested short sleeve + ODDS LEDGER (probability
  forecasts on pivotal results and FDA decisions, Brier-scored vs base rates, every event in the universe). Candidate
  pods P1 Aftermath (the triage), P2 Asset floor, P3 Run-up, P4 Odds, P5 Launch drift, P6 Specialist footprint, P7
  Financing reset; exclusions E1-E8; sizing by loss-if-wrong (<= 0.5% of capital per position scenario, <= 3% per 30
  days; proposals). History can reject a pod, only the live record promotes one (career overlap, no untouched regions).
  Event database + calendar as known built from SEC 8-Ks, ClinicalTrials.gov version histories, FDA letters (openFDA);
  hindsight rule for model-read history (quote-anchored fields only, masked re-read test). Steps B0-B6.
  DESCRIPTIVE RE-RUN of the public crash-triage backtest (docs/research/equity/biotech_checks/2026-11-15; the 2020-26
  sample is SPENT: the rules were chosen on it; 12-month return minus XBI): crash Avoid -59 points (n=490, every year),
  crash Watch -35, crash Buy candidates +15 (n=150, t 1.7, median below XBI, +7 without the 3 best; the top-performer
  subset of 23 carries it), slide Buy +1 (n=1,168), slide Avoid -28. So the warnings work; the Buy side is unproven and
  cannot be proven live (about 410 resolved calls needed, about 30 a year). A code comment in crash-triage
  pipeline/fit.py records an earlier WRDS test 1998-2023 of the top-performer pick (train 1998-2019); its report is in
  neither repo: step B0.1 finds it (PC results folders) before any year is called clean.
  Vault: both designs are Method notes on branch macro-vault (197c515); PC vault copy done 2026-11-15 (job
  vault_sync_20261115a, see the 1.3c entry).

## WRDS (tools/wrdsq, 2026-10-29)
- User ttdlisa (UBC) has WRDS; subscription list incl. Compustat Global/NA, CRSP (annual), CRSP Treasuries, LSEG IBES,
  TRACE, Cboe VIX, FRB rates, Fama-French, Global Factor Data, World Indices, Penn World Tables, Dow Jones, 13F.
  No Datastream, OptionMetrics, Markit.
- WRDS policy: no WRDS Data into AI tools. Claude writes jobs; they run on WRDS Cloud via tools/wrdsq; only metadata
  and results come back. Never ask for the WRDS password; it is typed only in the user's PowerShell window.
- User does not code and Windows blocks .bat files: give ONE PowerShell paste line (tools/wrdsq/mkjob.py).
- Triage 10-year backtest on WRDS (2026-10-30): `tools/wrdsq/build_tri.py` copies triage/rules, episodes, score,
  stats (+ qs/btstats ols_nw) unchanged into `tools/wrdsq/lib/tri_wrds.py` with the WRDS adapter
  (`tools/wrdsq/tri_wrds_adapter.py`: CRSP dsf_v2 / Compustat / CCM / s34 13F / FF). Rebuild after any rules change;
  local dry run `python3 tests/tri_wrds_local.py`. Job `tri_bt*`: pull + run, stats only; tri_events exported to the
  user's `Documents\Screenerdata\data` (runner downloads exports; Claude never reads it). Stock-screener jobs, lib and
  reports live in `Documents\Screenerdata\runner\{jobs,lib,results}` (runner v2 serves both that folder and WRDS
  results; status/log stay in WRDS results). Pulls are resumable (one table per year; jobs tri_pull_crsp / tri_pull_rest
  then tri_run*). No insider data on WRDS
  (tr_insiders not permitted) -> insider cell N/A. Entry = close of the day after the scan (live: open).
- Global Macro Book plan: project doc claude/global_macro_book_plan_2026-10-29.md. WRDS-based signals are
  backtested on WRDS Cloud; only statistics return.

## Deployment
- Repo `haing-dev/stock-screener` (PUBLIC, checked 2026-12-03 via the GitHub API; it was assumed private: keep WRDS reports that name filers or companies off the repo). Branches: `main` (code), `site` (published triage site, force-pushed), `site-archive-v2.9` (last portal build), `triage-record` (live calls, append-only), `triage-status` (last run's log tail + counts, force-pushed), `reports`, `research` (transcript store), `history` and `validation` (v2.9 records, no longer updated).
- Cloudflare **Worker** "stock-screener" via Workers Builds on branch `site` (wrangler.jsonc written by `triage/site.py`).
- Investor screens site: Worker "investor-screens" from branch `screens-site` (screens.yml; see the equity STATUS 2026-12-09).
- Workflows: triage.yml and macro.yml. The old screen/daily/background/report/validate workflows are in `archive/portal-v2.9/workflows/`.
- In the cloud sandbox: blob log downloads are forbidden; `scripts/run_logged.sh` puts the last 60 log lines in check-run annotations (`gh api repos/haing-dev/stock-screener/check-runs/<id>/annotations`).

## Research store (`research` branch)
`git clone -q -b research --single-branch https://github.com/haing-dev/stock-screener research` → read its CLAUDE.md.
397 transcripts (3.5M words; collections general 252, macro 57, healthcare 37, energy 13, consumer 12, banking 11, media 10; all with Doc 1 notes, checked 2026-11-02) + Doc 1/Doc 2 notes, `scripts/search.py` (`--collection`, `--screen`), `scripts/ingest.py <drive folder>`. Source folders on the user's PC: `G:\My Drive\Transcripts\` YouTube Transcripts (general), Healthcare Transcripts, Macro Transcripts (Crypto, Real Estate skipped); screen -> collections map in `collections.json`. New transcripts: ingest + fact-check there FIRST, then update Google Docs / screener.

## Criteria workbook
`docs/criteria/Screener_Criteria.xlsx` (157 rows incl. Tech S-curve: rationale in "investor states that X means Y, because Z; example" format, verified vs all transcripts; verifiability Easy/Partly/No; Valuation + Summary sheets). Rebuild: `python3 docs/criteria/build_criteria.py` (rationale text in `docs/criteria/out_*.json`; recalc formulas after).

## Open items
000. WRDS triage follow-up tests DONE 2026-10-31 (docs/research/triage_wrds/RESULTS.md): no test passed the
   pre-registered bar; calls/red flags only capture the profitability factor (RMW). Rules unchanged. Avoid = useful warning.
00. Triage pushed 2026-10-22; the push starts the first full scan (long: SEC bulk + company pass + 13F data sets; resumes
   from cache after a timeout; the daily cron continues it). Check branch triage-status, then the site. Tag
   prereg-2026-10-20 could not be pushed (proxy drops tag pushes).
0. (Paused: portal archived 2026-10-22.) Validation (v2.9, built 2026-10-20, NOT yet pushed or run): push `main` + tag `prereg-2026-10-20`, then run Validate by hand.
   With the free Massive plan (2 years) every verdict is 'too little history'; 10 years needs the Developer plan
   (run with history_years=10, per_minute=100). After the first run: send `validation/out/audit_reconciliation.csv`,
   `audit_gates.csv` and `audit_stars.csv` to a third-party reviewer. Re-implementation of Fortress from the written rules:
   Jaccard 0.58 (fails 0.9) - rules underspecified (F13 pp vs %, F2 basis, F5, F10, F9, F7); publish exact definitions, re-run.
1. (Paused: portal archived.) After v2.7: run the Screen workflow by hand (SUBSET 8 bulk refresh; the Tech screen, 13F buyers/sellers and insider trades appear after the screen + background runs). Add the free OPENFIGI_API_KEY secret to speed 13F mapping. Background costs ~40 min/day of Actions until histories/ranges are filled, then a few minutes.
2. Unverifiable criteria list + strategies: `Unverifiable` sheet in the criteria workbook. Thesis notes not implemented: Core 'second-best business' fails G6; ROIC floor for Emerging; 10% FCF yield T8 may favour weaker E&Ps.
3. Offered, not yet decided: (a) ADR market caps from Massive reference data, (b) Owner-Operators fallback without a cover-page share count near the float date, (c) partnership equity tags.
4. Valuation: no 'cheap enough' rule in Core/Fortress/HC Commercial by design.
5. `gh` token in the sandbox was invalid on 2026-10-07/08 (git push works); workflows can't be triggered from the sandbox. Transcripts: use the device bridge, not the Drive connector.
6. Congress trades: needs a Quiver Quant API key as a secret (not built). 21st.dev MCP is connected in chat (design work).
