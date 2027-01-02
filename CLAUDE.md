# Stock screener: handoff for new sessions

Read this first. User preference: be concise and direct; use only context from the current chat + this repo.
From 2026-10-22 Claude handles GitHub and Cloudflare (push, runs, deploys); the user only chats for adjustments.
Control without a gh token: commit to `triage/` or `triage/settings.json` (step, history_years, per_minute) -> the
Triage workflow runs; read results with `git fetch origin triage-status && git show origin/triage-status:status.md`.

THIS FILE IS THE SHORT CURRENT STATE (rewritten 2026-12-29 to cut what every run and agent costs). The complete
earlier text, every status with its numbers, run ids, hashes and lessons, is
`docs/handoff/CLAUDE_HISTORY_to_2026-12-29.md` (same headings and date labels); the open items of 29 to 30 Dec:
`docs/handoff/CLAUDE_HISTORY_2026-12-30.md`. BEFORE you say something was or was
not done, change anything registered, or repeat a run, grep that file (a date label such as "STATUS 2026-12-25", a
run id, a file name, a rule number). New notes go here, short; when one is superseded, move its text to a history file.

## Hard rules (security)
- Twelve Data key and SEC user agent (name/email) are PRIVATE. Locally they live only in `local_settings.json` (never in repo, outputs, artifacts or chat).
- Online they are GitHub repository secrets: SEC_USER_AGENT, MASSIVE_API_KEY, TWELVEDATA_API_KEY, PORTAL_PASSWORD, CLAUDE_CODE_OAUTH_TOKEN (user's subscription; no ANTHROPIC_API_KEY set).
- Never ask the user to paste keys/tokens into chat. Never drag the PC project folder into GitHub.
- Other secrets the USER sets and nobody asks for: SCREENER_PASSWORD, MACRO_BOOK_PASSWORD, OWNER_PASSWORD (fund
  tracker), FRED_API_KEY, OPENFIGI_API_KEY, BARGO_API_KEY, CLOUDFLARE_API_TOKEN / ACCOUNT_ID. `gh secret` is blocked
  in the sandbox. The SEC user agent leaked once into a public branch (2026-12-07): never write it to any branch.
  On 2027-01-01 its first eight characters stood for about two minutes on branch `ut-probe` (a client error quoted
  the header; replaced, told to her). THE SECRET ENDS IN A LINE END: join its words before use, and never print or
  write the TEXT of an error from a request that carries it (the kind of the error only).
- BOTH REPOSITORIES ARE PUBLIC (`haing-dev/stock-screener`, `haing-dev/crash-triage`). Never commit: WRDS reports that
  name filers or companies; per-investor results, quotes or verdict tables; anything that names a company together
  with one of our signals, lists or returns; LSEG, Bloomberg or MSCI values or files. Those go to PRIVATE project
  docs and the user's drive folders only. Statuses and logs hold counts and pooled figures.
- WRDS policy: no WRDS data into AI tools. Claude writes jobs; they run on WRDS Cloud through the PC runner; only
  metadata and results (statistics) come back. Never ask for the WRDS password (the user types it on her PC). Never
  read `Documents\Screenerdata\data` or exported position files (her eyes only).
- No computer use on the user's PC (revoked 2026-11-21): only the bridge's file tools. She refreshes LSEG / Bloomberg
  files herself; she HAS LSEG access (her word of 31 Dec; the note of 2026-12-20 that she had none is superseded);
  Bloomberg needs a campus visit.
- Private keys that exist ONLY in this session's sandbox (never in the repo, an output or chat):
  `/home/claude/newsys/tm_keys/tm_private_key.pem` (time-machine reports), `/home/claude/newsys/feed_keys/
  feed_private_key.pem` (screens feed for the artifact). If the sandbox is wiped: make a new pair, commit the new
  public key, re-run the step that seals.

## The user's standing rules
- Concise, plain language. Every result report ENDS with a short summary in simple, plain terms (2026-11-27).
- No "decisions / routes" handed to her: pick the default, say so, go on. Ask only where her yes is registered as
  needed (below) or a step cannot be undone.
- Every file for her goes to a dedicated subfolder of `G:\My Drive\Screener project` (2026-11-20). Macro research
  notes also go to the Obsidian vault (branch `macro-vault`; PC copy by a `vault_sync` job).
- LSEG workbooks are chopped small (2026-11-26: about 360 monthly or 60 daily series a file, one block a formula).
- Models: Opus builds, corrects, merges; Sonnet re-reads corrections (and must plant faults of its own); Fable at
  effort HIGH (never max) only for the first independent check of unchecked code and for a referee's ruling on
  registered text ("use Fable with certain control", 2026-12-25). Tell her what a run will use of her allowance, in
  terms of her 5-hour window, BEFORE it runs; heavy runs when she is not working. Her limit was hit on 25 and 28 Dec.
- Equity: "investors with materials" means top performers by the record rule who have material (rule v4 since
  2026-12-29, A22). Never Mohnish Pabrai. Terry Smith is out. End product = a private dashboard; since 2026-12-29
  she wants the screens' output as a CLAUDE ARTIFACT.
- DASHBOARDS FOLLOW HER HOUSE RULES (2026-12-30; private project doc `claude/dashboard_house_rules_2026-12-30.md`):
  one tab one role, total first with chevrons, no text under tables (units only), a dash for missing, Title Case,
  negatives in parentheses, yellow input boxes, hand-over reply in its section 9 form. Read it before any page work.
- Her explicit yes is needed and NOT yet given for: D6 (UK 3-month rate; asked twice, "ok continue" was not taken as
  a yes); the B3 run on the 45 set-aside markets; any further risk version; a change of a reading rule of the desk
  system after a result.

## What runs by itself (do not break; names of workflows in `.github/workflows/`)
| What | Workflow, when | Branches it writes |
|---|---|---|
| Quality Triage (three event screens, `triage/` v1.0.0) | `triage.yml` weekdays 23:43 UTC, push to triage/ | `site` (Worker "stock-screener", PORTAL_PASSWORD), `triage-record`, `triage-status` |
| Investor screens (`screens/`, ten screens) | `screens.yml` after every Triage run | `screens-site` (Worker "investor-screens", SCREENER_PASSWORD), `screens-record` (sealed ledger, never force-pushed), `screens-status`, `screens-feed` (sealed feed of the artifact) |
| Macro book live record (`tools/gm_live`, 12 lines) | `gm_live.yml` 4th, 10th, 13th 22:17 UTC; `gm_week.yml` Tue | `gm-price-store` (append-only), `gm-live-record`, `gm-live-status`; then `gm_site.yml` -> `gm-site` (Worker "macro-book") |
| Monitor board, views ledger, forecasts (Part 4) | `monitor_week.yml` Sat 13:23 UTC | main (board), `monitor-data` (force), `monitor-record`, `monitor-status`, `forecast-data`, `forecast-status` |
| Fund tracker (repo crash-triage) | `funds.yml` daily 14:17 UTC, `fundsite.yml` | Worker "fund-tracker" (OWNER_PASSWORD) |
| Congress tracker | `congress.yml` weekdays 13:37 UTC | `congress-data`, `congress-status` |
Paused or off: `macro.yml` weekday schedule (paused 2026-11-02; a push under macro/ still starts it), `gm.yml`
(disabled 2026-10-31). The Macro Compass page is its own Worker "macro-compass" (branch `macro-site`); never publish
it onto the stock-screener site.

## Rules that prevent damage
- Commit as `Claude <noreply@anthropic.com>`; messages start with `[skip actions]` unless a run is wanted;
  `git pull --rebase origin main` before pushing (other sessions push; every Saturday run commits the board).
- A push under `macro/**` WITHOUT `[skip actions]` starts `macro.yml`, which force-pushes `macro-data`. Never move or
  delete the pin branches `monitor-data-2026-12-07`, `macro-data-pin-264d0a2`, `situations-inputs-pin-8a941ad`.
- NEVER start `monitor_week.yml` by hand unless needed: it runs the forecasts job live (first cycle Sat 2027-01-09).
- Macro book: the monthly run is always `record.py --store --d5`; never run it against the `gm-live-record` ledgers
  without both; `gm-price-store` is append-only, never force-pushed, pushed BEFORE the ledgers; each workflow of
  `tools/gm_live` exists in three identical copies (keep in step); rehearse with `gm_live_d4_dry.yml` (main's copy
  carries `--d6` for the D6 rehearsal). `gm/` is hash-pinned: new code lives outside it. The 2011-2026 holdout is
  SPENT; no further risk version on 1975-2026 data; count of rule changes after a result: 14 (15 if D6 is switched
  on; the sentence on `gm_site/web/record.html` follows the count). Never re-run `gm_d2_check.yml` (its one run is
  spent); commits under `tools/gm_d2_check/**` carry `[skip actions]`.
- PC stores: `local\work2` = locks of record (Bloomberg v3, LSEG v6) for every NEW job; `local\work` and the lists
  in `local\lib` = reproduction only. Job files marked v1 that were superseded are never queued. No request file
  for LSEG / Bloomberg goes to the user before `tools/bbgq/seal_coverage.py` has passed it (condition C1).
- Equity code with pinned hashes: `desks/*` (`python3 -m desks.engine_cli registry-check` must print 0 differences;
  from the first sealed scan the registry is append-only), `screens/ver.py`, `kan.py`, `base.py`,
  `screens/verx.py`, `screens/data/verified.json`, `verified_x.json` and `criteria.json` (built by `tools/equity/verified/make_spec.py` / `make_text.py`,
  never by hand; pins in `tests/screens_smoke.py`), `tools/equity/wrds/eq_rev.py` and the other seal-exempt WRDS
  modules (`tools/equity/seal_exempt.json`, `seal_check.py`, `SEAL_LOG.md`).
- RULE 24.6 of the desk system, in force from 2026-12-31 until part 1 of the hard-technology desk's first scan is
  sealed: nobody who writes, checks or settles that code reads or adds up a return of a desk company that ended
  after 2026-12-31. An aggregate counts. Do NOT open the screens' replay or record lines of `v_zla`, T008's scoring,
  or any status that shows them. The screens feed holds those values back (A22 item 9).
- Registered work is changed only by its own procedure: equity = `docs/research/equity/V04_REGISTRATION.md`
  addenda (latest A23) + `TRIAL_LOG.md` (latest T011 = the unusual-trades test, which has its own registration
  `docs/research/unusual_trades/UT_REGISTRATION_v1.md` and its own count of looks) + protocol P1-P8 of `CORRECTIONS_2026-12-08.md` (every try
  counts: 30 before A22; history can only reject; no back-test of a new screen); desk system =
  `docs/research/equity/newsys/SYSTEM_REGISTRATION_v1.md` (v1.7) + `newsys/CHANGES.md` (running count 2; every
  change that touches purchases is a counted change with a referee's note first); macro book = `gm/CHANGES.md` +
  `docs/research/global_macro/TESTING_PROTOCOL.md`; monitor = `docs/research/monitor/MONITOR_PROTOCOL.md` (parts
  1-4) + `macro/CHANGES.md` (count 0).
- Tests: `python3 tests/run_tests.py` ends "ALL TESTS PASSED (n checks not run: need the frozen input store)"; it
  takes well over an hour: run single smoke tests while building, the full suite once, never several at a time.
  Known flaky: `tests/screens_smoke.py` line 192 (about 3% of runs).

## Working with the PC and with agents (lessons that still hold)
- Bridge: stage files BY NAME; never list a large folder (runner results about 120 files; `G:\My Drive\Transcripts\
  Investor Materials 2026-12 - Transcripts` about 350 files, flat: pass `name_contains`). `device_commit_files` can
  write a STALE copy when the outputs name was used before: copy under a fresh unique name, wait, commit, stage
  back, compare sha256.
- Runners on the PC (its clock is UTC-7; a pass every 10 minutes; a sleeping PC pauses jobs): WRDS jobs in
  `C:\Users\admin\Documents\Screenerdata\runner\{jobs,lib,results}` (status line `Documents\WRDS results\
  runner_status.txt`; her WRDS login must be alive; WRDS jobs take minutes); local jobs (Bloomberg, LSEG, engine,
  vault sync) in `Documents\WRDS results\local\{jobs,results,lib,work2}`. After writing a lib file READ IT BACK.
- Agents: each carries a large standing context; they die about 30 minutes after the lead's reply ends, so the lead
  stays in its turn (short sleeps) until they report; builders commit after every step and push their branch; one
  private scratch folder or clone per agent (`/tmp/...`; `isolation: worktree` is denied); a check counts only with
  planted defects the checker was not told about; never put a date or number into a brief from memory: quote the
  registered line; a referee gets a reading list and a call budget; join pieces early. Bulk model calls run from a
  tool-less workflow on the runner (`tm.yml`, `desk_judge_dry.yml`), not from chat agents.
- Check a job's result before explaining a stall; never write a cause into a spec from the size of a number; check
  every number of a note against its source before pushing; say what was looked for and where before writing
  "nothing had been seen".
- Artifacts: a page cannot fetch other hosts; a Whiteboard / Data type keeps content in its database
  (`describe_type` first, create only when the material is ready). `Projects project_write` with `local_path` needs
  ONE whole-file Read after the file's last change.

## State by area (details and numbers: history file, by the date labels given)

### Triage, Macro Compass, monitor
- Triage: live; WRDS tests of 2026-10-31 passed no bar (Avoid is a useful warning). Massive free plan = 2 years.
- Monitor board (85 indicators) and time machine live; situations S01-S17: none shown, monitor portfolio = 60/40;
  views system (17 views + E1 headline): every view undecided in the one replay, live ledger on `monitor-record`
  (2026-11 appended; December expected Sat 2027-01-09). Part 4 forecasts SWITCHED ON 2026-12-27 (six AI analysts,
  40 scored events, every 28 days; first cycle Sat 2027-01-09; looks after 26 / 39 / 52 cycles). Site gm_site-6.1.1.
  ["STATUS 2026-12-27 (a)", "PART 4 REGISTERED", "(4) VIEW SYSTEM"]

### Macro book (paper research; `gm/`, live record `tools/gm_live`)
- Frozen book: design Sharpe 1.44, holdout 2011-2026 0.37 (planning figure 0.37, 90% 0.03-0.74); Core empty; watch
  list of four card rules; shadow lines `risk` and `risk2` (two tries at any live checkpoint; first live month
  2027-01). Live: Oct 2026 -2.36%, Nov +1.08% (a re-run since 28 Dec would restate Nov to +1.13%; cause in the
  free downloads, not traced). Data entries D4 (price store) and D5 (late-data rule) in force.
- UK 3-month rate: fallback in force (UK markets hold no position from the 2027-02 decision). D6 (BoE 3-month OIS)
  passed its one check run (0.096 / 0.070 against a 0.25 mark); switch-on commit 9b97849 is PARKED on branch
  `agents/d6-switch-on-prepared` and must be REBUILT on main if she says yes.
- B3 (45 set-aside markets): stage 1 data check done; seal lists widened (locks v3 / v6); the run needs her yes.
  For a referee, not started: `docs/research/b3/PROPOSAL_LIST_LOCAL_RATES.md` + three LME codes.
  ["STATUS 2026-12-28", "STATUS 2026-12-29 UTC", "(7) STRATEGY RECORD", "(8) DATA ENTRY D5", "RISK2"]

### Equity 1: investor screens (site + the A22 build in progress)
- TEN screens run (`screens/`, screens-1.4.0): `kan` (Kantesaria's frozen recipe), and the says-and-does
  screens `v_kan` (10 rules), `v_nyg` (6), `v_rob` (6), `v_zla` (5 + field), `v_hoh` (3 + exclusions), and since
  2026-12-30 `v_blo` (Bloomstran, 6) and `v_grb` (Greenblatt, 7) through `screens/verx.py` (verx-live-1.0.0: forms
  roe, lev, sp; specs in `screens/data/verified_x.json`), and since 2027-01-01 `v_dav` (Davis, 5: ep +, roe +, gr3 +,
  c04q -, p03 -; through `verx.py`, merge f045256f, live run 53160773770). NEVER CHANGE `screens/ver.py`: the desk system pins its
  sha256 and its eighteen forms (`desks/figures.check_engine`); a new form goes into `verx.py`. Tries under P1: 34.
  Since 2026-12-31 `v_pil` (Pilecki, VERSION 3: the 4 rules of version 2, field without health plans SIC 6324) runs
  on the panel PLUS the financial companies of `screens/fin.py` (fin-1.1.0: banks, brokers and asset managers,
  insurers of its field, built for this screen only from the SEC facts and price bars already in the Triage cache;
  a guard stops the screen for a scan day that could not be read; `holders.py` and `filings.py` read those rows
  through `fin.on_file`). A screen new to a ledger that already holds sealed lists starts at the next quarter-end
  (`run.first_list_from`).
  Paper portfolio = first 20, equal weight, quarterly, first lists as of 2026-12-31. NO PROVEN EDGE: screens capture
  style; judged on the live record only. Method = A20 (blind Sonnet readers + Opus second reader on documents;
  purchase profile T2 from the WRDS purchase study; three verified computable criteria = a screen).
  Private per-investor notes: project doc `claude/equity_verified_criteria_v2_2026-12-23.md`; work folders
  `/home/claude/said_work` (readers), `/home/claude/rev_private` (private WRDS reports, reconcile.py).
- A23 (2026-12-30, her seven points): TWELVE STRATEGIES = the eight + `v_pil` + `nyg` on LSEG estimates + two more
  investors. READING ROUND 4 IS DONE (run record (k), 2027-01-01): Davis -> `v_dav`; Begg no screen; Baker out for
  lack of documents, Spier for lack of purchases. THE LIST IS AT ITS END: ten run + `nyg` waiting on LSEG = eleven;
  a twelfth needs new documents in the library (told to her 1 Jan).
- A22 (2026-12-29, her "ok run it"): TEN SCREENS + comparison with each investor's 13F filings + a private Claude
  artifact. Record rule v4 admitted Einhorn (no screen), Bloomstran, Greenblatt (reserves Greenberg, Davis, Stahl,
  Spier, Begg, Russo, Baker). NINE RUN since 2026-12-31 (A22 run record (l)); feed, comparison and artifact live; see
  "Open now".
  ["STATUS 2026-12-22", "STATUS 2026-12-23 (VERIFIED", "STATUS 2026-12-29, SECOND", "THIRD"]
- Earlier results that frame it: purchase study (roster's new 1%+ buys +7.5 points over 12 months against matched
  stocks, not out of sample; look-alike stocks did not beat peers); forward study over all concentrated 13F filers
  (specialists buying in their home sector +2.77% a year, t 2.69 = the one edge shown; record-picked funds not
  shown). ["STATUS 2026-12-15", "STATUS 2026-12-25 (THE FORWARD STUDY"]

### Equity 2: the new desk system (hard-technology desk first; `desks/`, registration v1.7)
- Signals P (purchases, count form P1n, weight 40), F (figures 40), J (judgment 10), S (sector drivers 10); paper
  book of 40 names; ledger branch `desk-record`; judge store `desk-judge-store`; feed-1.3.2, engine-1.0.4,
  judge-1.0.3 merged on main (c6e6143); rehearsals of 26 Dec found no fault. Nothing is sealed yet.
- ORDER FROM HERE: (a) ONE Fable-high read of main on a copy with three planted defects + a referee's word on the
  open points (reminder trig_013dxZwHmt2Gn4LGXQyGyG9Q fires 2027-01-02 16:00 UTC); (b) correction round (Opus,
  Sonnet re-read): the read's items + FREEZE of the three judge texts (registry `frozen_texts` + CHANGES) + the
  business-section reader in `desks/packs.py` (17 of 164 packs fail on it); registry hashes and test pins rewritten;
  (c) from about 5 Jan (panel of 2026-12-31 on file): `desk_feed_dry.yml -f scan=2026-12-31` (read its status
  against feed spec 13.16), `desk_pack_cover.yml`, the judge's round (`desk_judge_dry.yml -f step=round`; finished
  by 2027-01-10 to count; about 2.8M tokens of her allowance), `desk_scan_dry.yml`; (d) ONE sealing run
  (`desk_scan.yml`, first=yes) BEFORE Friday 2027-01-29 00:00 UTC, else the first reading moves from January 2028
  to 2029; (e) clean-window test T008's calls (about 3.5M tokens) and its scoring only after part 1 is sealed.
  ["STATUS 2026-12-25, FOURTH", "STATUS 2026-12-26 (FIRST RUNS"]
- Not started, awaiting her word: shorter-horizon tracks (results board, biotech catalyst ledger, chain board),
  foundation maps; a Whiteboard draft of the chain map exists (slug 4bfb1277-cdde-49de-a87c-7e8676f8f595; read it
  before any change; her edits are hers). ["STATUS 2026-12-26, SECOND", "THIRD", "STATUS 2026-12-27"]
- UNUSUAL TRADES (her asks of 31 Dec: detect that someone knew something and acted on it, the Dikshit option case
  and any other footprint; replay it in history; a first try WITHOUT paid option data). Plan v1 = six families,
  twelve metrics, the same outcomes and one scoreboard; registered as its own test before any result; thresholds on
  2010-2017, one test on 2018-2025 (private project doc `claude/unusual_trades_feasibility_2026-12-31.md`; sandbox
  `/home/claude/newsys/unusual_trades/`). HER "ok run it" of 1 Jan: STEP 0 (probes) DONE except the LSEG answer;
  record `docs/research/unusual_trades/STEP0_PROBES_2027-01-01.md`. Found: full history for the stock tape (CRSP
  daily; the published informed-trading series 1993-2024, a 1.16 GB file that must reach WRDS through the PC since
  WRDS jobs cannot download), insiders (SEC data sets 2006 on), short sellers (`comp.sec_shortint` 2006-07 on; FINRA
  daily files 2009-09 on), bonds (TRACE 2002-07 on), 13D (form index; the form's name changed end of 2024). OPTIONS:
  the free sources (OCC's query with the customer / firm / market-maker split; the price vendor's free plan) hold
  only about the last two years. THE LSEG PROBE IS ANSWERED (she refreshed both files 1 Jan 04:28 UTC; reader
  `tools/bbgq/jobs/ut_lseg_probe_v1.py` on the PC's local runner, result `local\results\ut_lseg_probe_v1.txt`; the
  record's last section): the deals screen works with the filters US target, public target, completed, and gives
  day announced, status, attitude, day effective / withdrawn, price offered, target's SEDOL and organisation number
  (which works as an instrument: ISIN, CUSIP, last day listed); NO rumour date exists; implied-volatility fields
  hold nothing on a stock (they need LSEG's volatility instrument); insiders by ISIN work for bought companies;
  short interest comes back by the Workspace field with a past date. WAITING ON HER: the four DEAL-LIST files
  `LSEG_unusual_deals_<years>_v1.xlsx` + `README_deals.md` in `G:\My Drive\Screener project\LSEG\13_unusual_trades`
  (2010 to 2026, US public targets of $100m or more, every status; 51 formulas; builder
  `docs/data_requests/build_lseg_unusual_deals.py`; C1 passed; read back 1 Jan 15:21 UTC). When she says they are
  saved: a metadata-only reader (adapt `ut_lseg_probe_v1.py`: the file pattern), then in round 1 a PC job that
  turns the deal list into the outcomes table (LSEG values stay on the PC; how the list meets CRSP on WRDS is a
  design point of the registration).
  LSEG's single-stock option codes DO NOT PASS C1 (outside its allow-list): held back until the check is extended by
  a registered change (builder + independent re-read, pins; told about 0.4 to 0.6M tokens; a blanket rule for `.U`
  codes would let in options on commodity and currency funds: write the rule narrowly); never build such codes by
  joining cell texts.
  REGISTERED 2027-01-01 (her "Do next step"): `docs/research/unusual_trades/UT_REGISTRATION_v1.md` = trial T011
  (commit fd8c4b1e, BEFORE any flag, outcome or result; re-read twice by a Sonnet reader on copies with planted
  faults, five of five found, about 40 real findings worked in; the last changes were not read a third time).
  Ten labelled tests (A1-A3, B1-B3, C1-C2, D1-D2), E1-E2 described only, Schedule 13D days as calibration;
  cut-offs = 99th percentile of 2010-2017; one test a metric on 2018-2025; Holm at 5% with TWELVE in the count;
  labels only when all ten p-values exist. READ THE REGISTRATION BEFORE WRITING ANY CODE: public dates (4.1), the
  order of the rules (4.3), controls (7), the announcement day of a bid (3).
  ADDENDUM 1, PART A (2027-01-02, before any flag or outcome): `docs/research/unusual_trades/UT_ADDENDUM_1.md` (SEC
  index and insider files: joint filings = one trade, a 4/A only when it is the first record of a trade, the index
  lists a filing under every company named on it; FINRA's facility files; TRACE; CRSP v2 fields; the SEC files come
  from a GitHub runner, not the PC). PART B (values of CRSP's delisting codes, link fields, the index file) is
  written from `ut_meta_v2` BEFORE the panel job is queued. Build notes, run record and the core's open readings:
  `docs/research/unusual_trades/UT_BUILD_NOTES_v1.md`.
  ROUND 1, STATE OF 2 JAN 09:05 UTC (the firing of 2 Jan 08:00 UTC; nothing has run on WRDS, no result exists):
  (a) SEC RECORDS ARE PACKED: `tools/unusual/sec_pack.py` 1.0.2 + workflow `ut_sec.yml` (by hand) on main, checked
  twice by Sonnet readers on copies with planted defects (second copy without history: 2 of 2 found); full run
  53274424307: branch `ut-sec-data` holds `lib/ut_in_forms.py` (1,985,773 rows, 5.2 MB) and `lib/ut_in_insider_1.py`
  (1,894,693 rows, 20.2 MB), no quarter missing. They are public SEC records as numbers (no flag, no name).
  `tests/ut_sec_pack_smoke.py` (437 checks) is NOT yet registered in `tests/run_tests.py`.
  (b) THE WRDS CORE, PART 1 IS BUILT BUT UNCHECKED: branch `agents/ut-core` at 6619ca59 (`tools/unusual/wrds/
  ut_core.py` 1,236 lines: stages panel, cutoffs, flags_a, test_a; `tests/ut_core_smoke.py` 82 checks; jobs
  `ut_pull_v1`, `ut_panel_v1`, `ut_cutoffs_v1`, `ut_flags_a_v1`, `ut_test_a_v1`). NOT merged, never run. It took
  18 readings where the registration was silent (listed in the build notes; reading 8, the first form's day ON its
  filing date, conflicts with rule 4.1 and must be settled) and assumes values of `delactiontype`.
  (c) `tools/wrdsq/jobs/ut_meta_v2.json` is written (seal check passes) but NOT on the PC: the bridge was off at
  08:05 and 08:50 UTC on 2 Jan.
  NEXT, IN THIS ORDER: (1) FIRST INDEPENDENT CHECK OF THE CORE = one Fable read at effort HIGH on a copy WITHOUT git
  history (`git archive`, never a clone: the first packer check saw the plants in the last commit) with three
  planted defects the test does not notice, plus its ruling on the 18 readings against the registration; then Opus
  corrects, Sonnet re-reads, merge with `[skip actions]`. A reading that changes a registered rule's meaning is an
  addendum BEFORE the stage runs. (2) WHEN THE PC IS ON: write `ut_meta_v2.json` to `runner\jobs` (fresh output
  name), read its result, write Part B; copy `ut_core.py` and the two `ut_in_*.py` files (from `origin/ut-sec-data`)
  to `runner\lib` (read back, compare sha256); queue `ut_pull_v1` (data only, may go before the check), then, only
  after (1) and Part B, `ut_panel_v1` -> read counts -> `ut_cutoffs_v1` -> `ut_flags_a_v1` -> `ut_test_a_v1` (each
  metric's test runs ONCE). (3) Part 2 of the core: families B and F from the insider and 13D records (addendum 1
  sections 2 and 3), section 8's prints. (4) A3: the authors' fitting years are NOT found yet (their data page gives
  none; the series now runs 1993 to 2024 in one zip): read them from the paper before any A3 run, then bring the
  file to WRDS through the PC. (5) The extension of C1 for LSEG's single-stock option codes (narrow rule, registered
  change, independent re-read). Every WRDS run needs her PC on with the WRDS login alive.
  WHEN: the firing of 3 Jan 08:00 UTC (trig_013JswBsAvPSiZZf6jfEYNHm) does (1) and, if the PC is on, (2): told to
  her 2 Jan: about 0.5 to 0.7M tokens. (3) to (5) on later nights, about 1.0 to 1.4M more: ROUND 1 WILL COME TO
  ABOUT 2.3 TO 2.8M, NOT THE 1.2 TO 1.6M told on 1 Jan (told to her 2 Jan). A "stop" cancels. Workflows
  `ut_probe.yml`, `ut_sec.yml` (by hand); WRDS job `ut_meta_v1` (used). Private plant notes:
  `/home/claude/newsys/checks_private/ut_sec_check_plants.md`.

### Time-machine test T009 (`tools/equity/timemachine/tm.py`, workflow `tm.yml` by hand)
- Chain part done 2026-12-29: old models replayed from a stand of 2025-09-30; the method "reports -> tight steps ->
  names not yet risen" showed NO predictive power; not independently checked (a re-read of tm.py with planted
  faults is still due). Names only in the private project doc and `G:\My Drive\Screener project\Time machine test`.
- BIOTECH PART: done 2026-12-30, no predictive power shown (numbers: `docs/handoff/CLAUDE_HISTORY_2026-12-30.md` item 6; note
  `newsys/timemachine/TIME_MACHINE_BIOTECH_RESULT_2026-12-30.md`).
  ["STATUS 2026-12-28 (TIME-MACHINE", "STATUS 2026-12-29 (TIME-MACHINE"]

### Fund tracker, Congress tracker (repo crash-triage)
- Fund tracker: seven tabs, fixes of 9 and 24 Dec applied; still open: dividends, non-US holder notices, 13D / 13G /
  Form 4 feed, a registered WRDS test. Congress tracker runs daily. ["2026-12-24 FUND TRACKER"]

## Open now (state of 2027-01-02 09:05 UTC: TEN screens run; unusual trades: SEC records packed, WRDS core built but UNCHECKED, nothing run; PC off; LSEG deal files wait on her)
1. FEED + 13F COMPARISON + HOLDERS: live in `screens.yml` (branch `screens-feed`, sealed; steps soft-fail), all on
   main and LIVE since run 52947189691 (31 Dec 10:21 UTC): screens-1.4.0, fin-1.1.0, feed-1.0.3, holders-0.2.1
   (each holding's FIFTH FIGURE = the part of the book added in the quarter; knows the financial rows of `v_pil`),
   filings-1.0.4 (names with "&" resolve; `v_pil`'s comparison knows the financial rows). `screens.yml` and the two
   rehearsal workflows keep a cache of their own for the financial rows (`screens-fin-v1-` / `screens-fin-dry-v1-`);
   the Triage cache stays read-only. `screens_feed_dry.yml` now also runs `tools/equity/verified/ledger_compare.py`
   (main's `record()` against the branch's on a copy of the real ledger; prints yes/no). Test gaps left (all in
   descriptive code or tests): a replay quarter without members and without a period end; other HTML entities on a
   list page of the SEC's search; nothing checks the version step that makes the filer cache resolve again; holders
   with two scan days of different financial rows; financial rows without a market value in the comparison; a
   third screen in the comparison test; the old-code comparison of the filings test is skipped in a shallow clone.
   The full test suite was not run on 31 Dec (single smoke tests only). The page does not show the filings block.
2. THE ARTIFACT (private to her): "Investor screens", slug 68916118-fea4-4ec6-918d-695331e2f2c3
   (https://claude.ai/artifact/DuvcUTCYMybQ4s4Csyv1GN), version 1798818952-1836 (2027-01-01 15:55 UTC, from the
   LIVE feed of 15:51 UTC: ten screens, 429 companies pass at least one; only app.js and payload.json changed;
   check.js 8,005 checks failed 0; Summary tab seen in the viewer: at a 1,200-pixel window the strip's last button
   sits off the right edge with ten tags, told to her), built to HER DASHBOARD HOUSE RULES (private project doc, saved again 31 Dec; how each is applied:
   `docs/research/equity/screens_feed/ARTIFACT_HOUSE_RULES_2026-12-30.md`, "Round 3" to "Round 7"). FOUR TABS:
   Summary (first; one row a company that passes at least one screen, ranked by the funds that hold it with HIGH
   CONVICTION = 2% of a book or more, then by the funds adding; screen tags on each stock, filter tags in the strip),
   Picks (every company that misses at most two rules, grouped; column groups Criteria and Top Funds fold; fund cells
   read `20.0% (+5.0% Q3/26)`; no share on total or group rows), Criteria, Track Record (one table by calendar year;
   2024 is empty: prices start 2024-12-31). The screens carry DESCRIPTIVE SHORT NAMES (her correction of 31 Dec: say
   what the screen looks for, never the investor; `SHORT` in `screens/artifact/engine.js`: Compounders, Cash Cows,
   Small Value, Quality Tech, Quality Growth, Moats, Cheap Financials (`v_pil`), Deep Value, Good and Cheap, Growth On
   Sale (`v_dav`; the smoke test now fails when a running screen has no entry), and for
   the one not running Big Discounts; a new screen needs an entry). TOP FUNDS = the 25 of
   `screens/data/top_filers.json` IN RANK ORDER (A23 items 9 and 10 i): job `eq_top_v1` (module
   `tools/equity/wrds/eq_top.py` 1.0.0, seal-exempt `top_funds`) ranked 2,525 filers by the four-year return of
   their 20 largest holdings; the first 50 were classed; left out among the first 28: one venture firm, one
   private-equity firm, one index-fund house (a judgement call, named to her); two crossover biotech investors kept
   though doubtful; one of the 25 has an empty 13F since August 2026 and so no column. Only part of the classing
   rests on a firm's own words (marked in the note). PRIVATE NOTE with every figure and reason: project doc
   `claude/top_funds_ranking_2026-12-31.md` (sandbox copy `/home/claude/rev_private/a23/`); its Drive copy is in
   `G:\My Drive\Screener project\Top funds ranking\` since 2026-12-31 15:05 UTC (read back, same sha256).
   HOW TO REFRESH: `git show origin/screens-feed:feed.bin > F` -> `python3 screens/feed_open.py F
   /home/claude/newsys/feed_keys/feed_private_key.pem OUT.json` -> `python3 screens/artifact/build.py OUT.json DIR --funds
   /home/claude/newsys/feed_private/funds_perf_top25.json` (PRIVATE: key, rank, r4 of the 25; every investor of the
   feed must be in it; if the sandbox is wiped rebuild it from the private note: the 25 in order with the column "20
   largest") -> `node screens/artifact/check.js DIR` must end "failed 0" (also without DIR) -> a look in the viewer (for
   the track record a look-only build with `v_zla`'s replay figures replaced: the lead does not read them) ->
   list_files, then publish_files with slug and base_version (payload.json; index.html, app.js, style.css when the
   page code changed). The hand-over reply follows the rules' section 9. STILL TO BUILD: the scheduled refresh (a
   fresh session has no private key: it passes its own public key to `screens_feed_dry.yml` as input `feed_key`).
   Awaiting her word on the choices of the earlier hand-overs and of 31 Dec (the index-fund house left out; the two
   crossover biotech investors kept; the fund with the empty 13F kept in the list; the screens' names; only the
   field's companies added for `v_pil`).
3. WRDS MODULES: `eq_top.py` 1.0.0 is ON THE PC since 2026-12-31 04:07 UTC (`runner\lib`, read back, sha256
   6680bb98...3673); job `eq_top_v1` ran 04:12 UTC (`runner\results\eq_top_v1.txt`; private). Also: `eq_reva` 1.0.2 merged (144c4e04) and ON THE PC since 2026-12-30 16:33 UTC (`runner\lib\eq_reva.py`
   read back, sha256 205911c4...8f58). `eq_rec.py` 1.1.0 with the frozen list of 37 is ON THE PC since 2026-12-31
   16:08 UTC (read back, sha256 cf9e0cfe...c969; the pin in `eq_top`'s seal entry follows the list). Job names used on
   31 Dec: `eq_reva_pull_v2`, `eq_reva_v2`, `eq_reva_v3`, `eq_rec_v3`; a new run takes fresh ones.
4. READING ROUND 3: done (Bloomstran -> `v_blo`, Greenblatt -> `v_grb`, Einhorn no screen); the private tables are in
   the project doc and, since 2026-12-30 16:33 UTC, in `G:\My Drive\Screener project\Investor verified criteria`.
5. A23 = TWELVE STRATEGIES (NINE run). THE PC WORK IS DONE (31 Dec 15:45 to 16:30 UTC, her "run it pls"; A23 run
   record (g), (h), (i)). (c) THE LSEG REQUEST FILE for `nyg`: `LSEG_large_and_discounted_2026-12-31_v1.xlsx`, the
   company list and a README in `G:\My Drive\Screener project\LSEG\12_large_and_discounted` (builder
   `docs/data_requests/build_lseg_nyg.py`; 587 companies = a superset from the scan of 2026-11-30, the local job
   applies B1; 21 formulas; C1 passed). After her first refresh: the PC reader job (marks and places sealed to the
   feed's key) and the engine's hook, then one try under P1. (d) RECORD JOB `eq_rec_v3` (six entries added to
   `eq_rec`'s frozen list, code unchanged, re-read with three planted defects, all found): Spier and Begg pass
   rule v4, the four counted from the library for item 2 (e) do not. PURCHASE PROFILES on file: Baker and Davis
   (`eq_reva_v2`), Begg (`eq_reva_v3`); Spier has too few purchases for a profile, so no reading. Six library
   investors were left out of the record job by the lead's reading (their 13F is not their own stock book):
   her word can reverse it. PRIVATE: project doc `claude/next_investors_record_check_2026-12-31.md`, Drive
   `Screener project\Next investors`, the four WRDS results in `/home/claude/rev_private/a23/` (on the PC:
   `runner\results\eq_reva_v2.txt`, `eq_reva_v3.txt`, `eq_rec_v3.txt`; stage by name if the sandbox is wiped).
   READING ROUND 4 IS DONE (2027-01-01, her "keep going now"; A23 run records (j), (k)): Baker not read (one
   document of his own, entry bar three); Davis -> `v_dav` (five criteria); Begg no screen. Private tables: project
   doc `claude/equity_verified_criteria_a23_2027-01-01.md` and Drive `Investor verified criteria` (read back); work
   folders `/home/claude/said_work/v4`, `/home/claude/rev_private/a23` (`reconcile_a23.py`); check notes
   `/home/claude/newsys/checks_private/v_dav_check_plants.md`. The staging task fired empty on 1 Jan 17:00 UTC. NIGHT 3's firing (2 Jan 08:00 UTC) built round 1 of the
   unusual-trades test instead of reading Begg again: see Equity 2. Test gaps of `v_dav`: a wrong filer NAME on the right entry of
   `filers.json`; each rule's text belonging to its rule (whole-text pin only); the two checks added on 1 Jan were
   not re-read. TEST GAP, open: nothing automatic ties
   `eq_rec`'s frozen list to the inventory or to the list before.
6. FIRST LISTS: all TEN screens form their first paper list on 2026-12-31 (`v_pil` entered the ledger on 31 Dec and
   `v_dav` on 1 Jan, before any list was sealed). The lists are sealed by the first live run whose replay holds the scan of
   2026-12-31 (NOT the run of 1 Jan 04:02 UTC, 53085816919: scan still 2026-11-30, formations 0), in the first days
   of January: then
   read `origin/screens-status:status.md` by its count lines (formations 1 for each of the ten) and refresh the
   artifact. A screen switched on after that run starts at 2027-03-31 (the ledger keeps the date:
   `first_list_from`). Rule 24.6 is in force: do not open `v_zla`'s record or replay lines.
7. T009 (time-machine test): both parts done, no predictive power shown; the chain part's scoring code never had its
   own re-read (spec section 12). [`docs/handoff/CLAUDE_HISTORY_2026-12-30.md` item 6; notes under `newsys/timemachine/`]
8. Usage: night of 30 Dec about 2.9M tokens by the agents' counters (told 2.5 to 3M). Run of 31 Dec 04:00 UTC (top
   funds and additions): about 0.9 to 1.5M (told 1 to 1.4M). Night 1 of 31 Dec 08:00 UTC (Pilecki's screen: two Opus
   builders, three Sonnet readers): about 1.1 to 1.45M by the agents' counters (told 1.2 to 1.6M).
   Afternoon of 31 Dec (LSEG file, record job, profiles): one Sonnet re-reader 0.11M, the rest the lead's own turn
   (told 0.5 to 0.8M; no builder was needed because the change was to a list, not to code).
   1 Jan 15:10 to 16:00 UTC (reading round 4, `v_dav`, artifact; her "keep going now"): about 1.37M by the agents'
   counters (five Sonnet readers 0.83M, two Opus second readers 0.24M, Opus builder 0.18M, Sonnet checker 0.12M)
   plus the lead's turn (told 1.4 to 2.1M).
   2 Jan 08:00 to 09:05 UTC (unusual trades, round 1's build): about 0.76M by the agents' counters (Opus builder of
   the packer with its corrections 0.22M, Opus builder of the core 0.26M, two Sonnet readers 0.15M and 0.13M) plus
   the lead's turn (told 0.6 to 0.9M; the core's own check did not fit and moved to 3 Jan).
9. LSEG, WAITING ON HER REFRESH (she has access, her word of 31 Dec; reminded 31 Dec and 1 Jan): the four deal-list
   files of the unusual-trades track in `G:\My Drive\Screener project\LSEG\13_unusual_trades` (see Equity 2), the request file for `nyg` in
   `G:\My Drive\Screener project\LSEG\12_large_and_discounted` (see 5 c; she was told where it is on 31 Dec), and
   the monitor's four workbooks in `G:\My Drive\Screener project\LSEG\11_monitor` (MON1-3 once, MONW weekly).

## Dated to-dos (other areas)
- After Sat 2027-01-02 (weekly run): read `origin/forecast-status:status.md` and `monitor-record` (29 situation rows,
  manifest present, no forecasts_cycles rows); if that weekly push failed, fix it before 9 Jan. After Sat 2027-01-09:
  forecast cycle 1 and the first monthly read (reading lists in `part4/CHECK_PART4_CODE.md`, second recheck).
- 2027-01-02 16:00 UTC: reminder for the held Fable read of the desk code (see Equity 2).
- After the macro book's run of 2027-01-04: append its run id, GATE R of `risk2` and the line's status under RESULT
  (f) of the risk2 entry in `gm/CHANGES.md`; it will also record the November restatement. The run of 2027-01-13 is
  expected to make December official (rule D5). A dry run in the registered form (`--store --d5`) is started from a
  branch whose `gm_live_d4_dry.yml` is the file of commit a70d124~1.
- UK markets leave the macro book at the 2027-02 decision unless D6 is switched on (her explicit yes).
- The desk feed's Actions cache (`desk-feed-v2-`) dies after 7 days without use: a run on an empty cache rebuilds it
  in about 29 minutes.

## Where things are
- Registrations: see "Rules that prevent damage". Plans and results: `docs/research/` (equity/, equity/newsys/,
  global_macro/, monitor/, b3/, weakness_check/). Data requests: `docs/data_requests/`.
- Private project docs (Project "Screener coding", `claude/...`): time-machine names, verified criteria v2,
  purchase study, new system plan and statuses, forward study result, top funds ranking (2026-12-31), next
  investors record check (2026-12-31), unusual trades feasibility (2026-12-31), verified criteria of reading round 4
  (`equity_verified_criteria_a23_2027-01-01.md`). Drive: `G:\My Drive\Screener project\`
  (New system 2026-12, Time machine test, Investor purchases, Investor verified criteria, Top funds ranking, Next
  investors, LSEG\...).
- Sandbox work folders (not in the repo): `/home/claude/newsys` (keys, tm_private, checks_private),
  `/home/claude/said_work`, `/home/claude/rev_private`, `/home/claude/research_store` (clone of branch `research`).

## WRDS (tools/wrdsq)
- User ttdlisa (UBC): Compustat, CRSP (stock months end 2025-12 = seal end), IBES, 13F (tfn.s34), Fama-French and
  others; no Datastream, OptionMetrics, Markit, insiders. The user does not code and Windows blocks .bat files: give
  ONE PowerShell paste line (`tools/wrdsq/mkjob.py`) when she must start something. Pulls are resumable.

## Deployment
- Repo `haing-dev/stock-screener` (PUBLIC). Branches: `main` (code), `site` (triage site, force-pushed),
  `triage-record` (append-only), `triage-status`, `research` (transcript store, 397 transcripts; the newer library of
  2,257 documents is on the PC: `G:\My Drive\Transcripts\Processed Transcripts`), and those of the table above.
- Cloudflare Workers via Workers Builds: "stock-screener" (branch `site`), "investor-screens" (`screens-site`),
  "macro-compass" (`macro-site`), "macro-book" (`gm-site`), "fund-tracker" (crash-triage).
- In the cloud sandbox blob log downloads are forbidden; `scripts/run_logged.sh` puts the last 60 log lines in
  check-run annotations. `gh workflow run` works; right after a new workflow file is pushed it can answer 404: look
  at `gh run list` before trying again. GitHub keeps one pending run per concurrency group.
- Transcripts: use the device bridge, not the Drive connector. New transcripts: ingest and fact-check in the
  research store first. Criteria workbook: `docs/criteria/Screener_Criteria.xlsx` (`build_criteria.py`).
