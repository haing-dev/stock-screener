# Build note: MONITOR_PROTOCOL part 4 (monitor-3.0.0), code forecasts-1.0.0 -> forecasts-1.1.0

Builder: Opus, 2026-12-21/22, from the registration at a70f92a (MONITOR_PROTOCOL.md "# Part 4", 4.0-4.19), the check
and recheck (CHECK_PART4_REGISTRATION.md), EVENT_SOURCES.md, POWER_PART4.md and the frozen event list
macro/forecasts/events_v1.json (sha256 44348ca3...816c, unchanged; the code stops with "EVENTS DIFFER" otherwise).
The builder neither proposed, wrote nor checked the registration. 4.16 step 4 only: NOTHING is switched on.

**What was run, and on what.** Every test runs on INVENTED data and a FAKE model command
(tests/forecasts_stub_claude.py prints canned stream-json). No forecast, no AI analyst run, no outcome and no score was
computed on real data. Two things touched real files, neither an outcome: (1) one `claude` call with NO credentials
(empty HOME, no token) to see the real init / result record format of Claude Code 2.1.353 (it ends "Not logged in";
no model was called); (2) the part-1 board (macro.monitor.board.compute) at a cut date on the real monitor-data store,
to check the sheet's board block (67 tiles of class A/B, CPI tiles shown at 2026-10 on 2026-12-11 as 4.6 item 1
requires). The baselines were NOT computed on real data (they are outcomes at past origins).

## Files and versions

| File | What |
|---|---|
| macro/forecasts/__init__.py | CODE_VERSION forecasts-1.0.0, PROTOCOL_VERSION monitor-3.0.0 |
| macro/forecasts/events.py | events hash check (EVENTS DIFFER), card hashes (full sha256 of the five cards), the card cut of 4.5 item 2 (S11), card titles, logged-only questions as worded in the card |
| macro/forecasts/cal.py | NYSE calendar (^GSPC dates; projected by holiday rules after the file's last date), X / X+5 / J / XM+1, cycle grid, window, origin, late deadline |
| macro/forecasts/data.py | the two stores (monitor-data, forecast-data), cut at o, value rule (5 / 8 days), monthly counting rule m_d, FEDTARGET = DFEDTAR to 2008-12-15 + DFEDTARU from 2008-12-16 |
| macro/forecasts/resolve.py | the 42 comparisons, frozen choices (4.6 item 3), trend readings (4.7), end days, readiness; ONE code path for live resolution and past origins |
| macro/forecasts/baselines.py | usual and trend-conditional rates as known at o (4.7), minimum history 1,260 / 500, joint share for scenarios |
| macro/forecasts/sheet.py | sheet-1.0.0: board block, series block, event block, calendar block; canonical sheet.json, sheet.md by a fixed template, fingerprint |
| macro/forecasts/prompts.py | task text of 4.5 item 3 word for word, playbook block, questions, free questions; fixed texts of the scenario run and the read's writer and AI check (registered with the code); pinned model id claude-opus-5-5; system prompt |
| macro/forecasts/ai.py | the CLI command, clean folder + fresh HOME + env holding only PATH, HOME, CLAUDE_CODE_OAUTH_TOKEN; validity (4.5 item 5); ToolsPresent / ModelChanged; cost guard (26 / 4 / 30 runs; 3 at once; 15 min); re-run once; fixed subset of the CLI output |
| macro/forecasts/cycle.py | prepare (truncated store, frozen values, rates, sheet), six analysts, logged means (clip, replacement, missing), scenario run, ledger rows + pack, resolve step (4.6), dark sources (4.15), void list |
| macro/forecasts/scenario.py | scenario script checks, comparators, resolution (4.9) |
| macro/forecasts/score.py | Brier, the seven comparisons, Newey-West t-test (lag 1, N-1 df; Student t written here, no scipy), Holm, labels with precedence, single-playbook rule, looks / report, report files |
| macro/forecasts/situations_ledger.py | situation ledger of 2.16 as 4.10 defines (states both versions, odds, other cells, behaving state, 60/40 rows, board rows without class L), "close" and "what would change" for the read |
| macro/forecasts/read.py | monthly read: token pack, script sentences for blocks 1-8, script check, writer + AI check runs, fallback |
| macro/forecasts/ledger.py | append-only files of 4.12 + forecasts_manifest.json (LEDGER CHANGED), write-once pack / reads / checkpoints |
| macro/forecasts/fetch.py | forecast-data fetch (20 new series + the refetched list), guard of macro/monitor/fetch.py, errors logged by type only, first/last-date report for the dry cycle |
| macro/forecasts/gitops.py | push to monitor-record: pull --rebase, never forced, two failures = ERROR |
| macro/forecasts/run.py | command line: check, fetch, resolve, cycle, situations, read, report, site, probe |
| macro/forecasts/config.json | switch_on_saturday = null (set by the lead at switch-on, 4.16 step 7) |
| macro/forecasts/void.json | voided event ids (none) |
| macro/forecasts/workflows/monitor_week.yml.part4 | DRAFT of the complete future monitor_week.yml (live file + raw_pushed output + forecast_dry input + soft-fail job "forecasts") |
| .github/workflows/forecast_dry.yml | hand-started dry cycle; DRY hard-wired; writes only branches forecast-dry and forecast-dry-status |
| tests/forecasts_smoke.py, forecasts_fixtures.py, forecasts_stub_claude.py | 127 checks on invented data; added to tests/run_tests.py |

## Section of part 4 -> code

| Section | Code |
|---|---|
| 4.2 frozen list, EVENTS DIFFER | events.load (every command calls it first) |
| 4.3 clock (grid, window, origin, late, skipped rows, looks by on-time cycles) | cal.py; run.decide; run.step_cycle (late); score.on_time_cycles |
| 4.4 sheet | sheet.py; cycle.prepare (Data(cut=o) before any computation) |
| 4.5 analysts, prompts, runs, validity, clipping, replacement, discard, record, model, secrets | prompts.py, ai.py, cycle.run_analysts / logged_rows; workflow env per step |
| 4.6 resolution, fetch, due, frozen, not scorable, CPI not asked, void | resolve.py, fetch.py, cycle.resolve_due, void.json |
| 4.7 baselines | baselines.py (same outcome code as 4.6) |
| 4.8 scores, comparisons, test, Holm, labels, looks, printed tables | score.py; run.step_report |
| 4.9 scenario box | scenario.py; cycle.run_scenario / write_cycle / resolve_due |
| 4.10 situation ledger | situations_ledger.py; run.step_situations |
| 4.11 monthly read | read.py; run.step_read / collect |
| 4.12 ledger files | ledger.py (columns exactly as the table) |
| 4.13 workflow, soft fail, dry mode | workflows/monitor_week.yml.part4, forecast_dry.yml |
| 4.14 cost guard | ai.Guard, ai.TIMEOUT_S, ai.PARALLEL, rerun budget 6 |
| 4.15 consequences | ToolsPresent / ModelChanged -> skipped row; LedgerChanged; EventsDiffer; dark sources; not scorable after 8 weeks |

## What is tested, and how (tests/forecasts_smoke.py, 127 checks, about 4 minutes)

- Events hash refusal; card cuts (start at "## 2. ", stop before "## 5. ", appendix never reached); logged-only counts.
- Clock on fixed dates: grid, window to Tuesday 23:59 UTC, numbering with skipped cycles, origin and its 4-day wait,
  late deadline across MLK day 2027-01-18, X when the third Friday is Good Friday (2025-04-17), J and XM; skipped rows
  written once when a window closes, never back-filled; an already logged cycle is not rerun; not switched on = no
  live cycle.
- Event comparisons on hand-made series: level events, the 0.25 threshold at exactly 0.25, value older than 5 days
  missing, TR comparison, net liquidity with weekly age 8, leaders count at exactly -20%, CPI m_0 / m_h by the 15-day
  lag and "asked exactly when m_h differs from m_0", weekly and daily correlations, VIX window (o, o+h] excluding o,
  falls, X / X+5, seasonal not asked in July, stocks and bonds, curve month M+3, trend-goes-on with a zero change,
  jobless gap, FEDTARGET join.
- Frozen choices: C3 and C4 choices survive JSON and give the same outcome; a value changed later moves a re-made
  choice while the frozen one is kept.
- Truncation (4.16 step 4a): at 8 cut dates the sheet, both rates and every frozen value from the full store cut at o
  equal those from a store physically cut there; planting wild future values changes nothing; a CPI month already in the
  store but not yet counting is absent from the sheet.
- Board block: class L and C left out; a CPI tile shows its last counted month; board ledger rows never hold class L.
- Runs on prepared CLI records: tools or MCP servers in the init record stop the AI step; another main model stops it;
  bad JSON, under 80% answered, error record, a tool_use block, two turns -> invalid and re-run once; command = the
  registered flags; parser, fence, clipping, replacement by the clipped usual rate, missing analyst below 2 valid runs;
  cost guard; dates after o counted.
- A full cycle with the stub (six analysts, scenario box, pack, ledger), then resolve twice (second appends nothing),
  outcome equals the comparison on the stored values, a changed ledger row stops every step, pack files written once.
- Scores: Newey-West test equal to tools/forecast_power's nw_test (cross-check only), t quantiles, Holm; on invented
  answers: no skill not "shown", planted skill "shown", late rows never decide, single playbooks no label at 26, at 52
  a harmful playbook "shown not to work", < 13 cycles "too little data", precedence ("shown, but below the useful size
  (0.02)"), comparison 1 needs both lower ends above 0, a look waits for every 4-week answer.
- Scenario checks; read script check (numbers not tokens, unknown tokens, banned words, quotation marks, behind rows,
  standing sentence, headings, word limits); writer + checks on the stub; fallback when the AI check fails.
- Situation ledger on invented scores: two versions for S01-S14 + S17 "not computed", odds formula, 60/40, once a week.
- Soft fail: nothing in macro/monitor, macro/views, gm/, gm_site/, tools/gm_live imports macro.forecasts; the draft's
  monitor job equals the live job except the raw_pushed output; forecasts job needs/if/continue-on-error/240 min;
  secrets per step; the dry workflow is dispatch-only and pushes no protected branch.

Parts 1-3 unaffected: tests/monitor_smoke.py, tests/views_smoke.py and tests/gm_site_smoke.py pass on this tree
(pinned branches fetched); no file of parts 1-3, gm/ or any live workflow was edited. Full tests/run_tests.py: see the
hand-back (run with the cache copied read-only into the clone).

## Not testable in the sandbox (the dry cycle checks these first)

- Network fetches (FRED, Yahoo): fetch.py is tested only for its guard and file writing by construction; the first
  fetch on the runner prints every file's first and last date and flags any later than events_v1.json (4.6 item 2).
- The real CLI with the token. Verified here: every flag exists in Claude Code 2.1.353's --help (-p, --model, --effort,
  --output-format stream-json, --verbose, --tools "", --strict-mcp-config, --disable-slash-commands, --system-prompt),
  and with --tools "" the init record lists `"tools":[]`, `"mcp_servers":[]` (credential-less call). NOT verified:
  whether account-level connectors appear in mcp_servers once the subscription token is used (that is what the
  validity check and the probe are for); the field names inside `modelUsage` per model (outputTokens assumed,
  output_tokens accepted); whether a high-effort answer streams as one assistant message id (thinking blocks); the
  npm package version 2.1.353 exists (checked with npm view).
- The workflow itself (YAML parses; job logic not run).

## Where the registered text was unclear, and what the code does (no rule was changed)

1. Board tiles and 4.6 item 1 (S-R2): lags are given only for CPILFENS (+15) and UNRATE_FR (+7). Tiles whose source
   reads CPI use +15, tiles reading UNRATE +7; other tiles follow the board's own rule.
2. GS10 / GS2 "count once the file holds it": the end day of C4_CURVE_M3_STEEPER is the day after month M+3 ends; it
   resolves once both files hold M+3.
3. m_h is frozen at the origin by rule (a) on the projected o+h (publication (b) cannot be known at o); resolution waits
   until m_h is in the file (or "not scorable" 8 weeks after the end day).
4. Dates after the ^GSPC file (X, X+5, J, XM+1, due dates, the late deadline) use projected NYSE holidays; an
   unscheduled closure cannot be projected.
5. Past origins (4.7) need the trend reading as well as the outcome ("every input of the event and its look-backs").
6. C3_MOVE_EXTENDS: "252 observations before o" = the market's own observations dated before o; the 126-day return
   window must have a value every NYSE day under the 5-day rule; sd with ddof 1 (also C4_WIDER_4W).
7. C2_Y10_UP25: the change is rounded to 6 decimals before ">= 0.25" (floating point).
8. Dark source (4.15) for monthly series: the counting month more than 3 months old.
9. An item with no usual rate (no history at all) cannot be replaced by it: the run's number stays blank for that item.
10. Reply parsing: a single ```json fence around the object is tolerated; any other text = not valid.
11. "Exactly one assistant turn" = one assistant message id and num_turns = 1.
12. Late rule: rows say late = yes if they are written within 15 minutes of the deadline; if a push completes after the
    deadline anyway, a second cycles row "late: push completed after the deadline" is appended. pushed_utc = the time
    the rows are written, just before the push.
13. The scenario run is done inside the cycle step (one commit after all the cycle's runs, 4.12), not a separate step.
14. Situation odds: H and E over counted episodes with complete windows across all months, u over the same span; the
    "switch-on week" = the first week whose board's last month equals the switch-on month (scored once).
15. Behaving state: log returns, relative = difference of log returns, sd ddof 1.
16. Record line for the read: both halves of history.json added; usual rate weighted by eligible months.
17. Monthly read: "close" situations and "what would change the picture" come from the weekly full-grid leg scores
    (the read step is given the raw store); the views' lean = E1 level A of the newest views_ledger month, a split = an
    item with both +1 and -1 among the views. The views' live scores do not exist yet ("no live call has come due yet").
18. Status in dry mode goes to forecast-dry-status (4.13 sends every dry write away from the live branches).
19. A new file forecasts_manifest.json on monitor-record (not in 4.12's table) records each part-4 file's sha256, so
    the code can tell "rows changed or missing" (4.15).
20. C5_WTI_TREND_GOES_ON's sheet line "CFTC net speculative length" is shown as "not held in any store" (no crude CFTC
    file is held).
21. S17's live source (2.15, SEC company facts) is not built: S17 rows read "not computed", no S17 odds scored (4.10).
22. The Forecasts PAGE is not built: the job writes macro/site_data/forecasts/forecasts.json (no "why", no free text,
    no story) and starts gm_site.yml; the page itself, the scenario stories (only after the read's checks) and the
    newest read on the home page are left for a later step.

## Dry cycle, for the lead (4.16 step 6)

1. `gh workflow run forecast_dry.yml --ref main` (or the Actions tab). About 1-3 hours.
2. Read `git fetch origin forecast-dry-status && git show origin/forecast-dry-status:status.md`.
3. Then `git fetch origin forecast-dry` and look at: `store/manifest.json` and the fetch log (every file's first and
   last date; "LATER THAN REGISTERED" lines must be reported before switch-on); `forecasts_cycles.csv` (tokens_in,
   tokens_out, ai_calls, discards; > 1.5M tokens or > 180 minutes = tell the user); `forecast_packs/dry/sheet.md`
   (no month that does not count yet; no class L / C tile); `forecast_packs/dry/frozen.json` (every usual and trend
   rate with its count of past origins); `forecast_packs/dry/prompts/*.txt` and `raw/*.json` (one full set of
   prompts and replies; init_tools and init_mcp_servers must be []; model = claude-opus-5-5);
   `forecast_packs/probe/probe.json` (the web-page probe: no tool use, no tools, no servers);
   `situations_ledger.csv`, `board_ledger.csv` (no class L), `reads/YYYY-MM.md` (if the run is on or after the 5th).
4. Unverified items above to look at first: mcp_servers with the subscription token, modelUsage keys, one message id.
5. Then the independent code check reads this note; switch-on (4.16 step 7) = copy
   macro/forecasts/workflows/monitor_week.yml.part4 over .github/workflows/monitor_week.yml and set
   switch_on_saturday in macro/forecasts/config.json, one commit with "[skip actions]" in the first line.

## Expected cost per cycle

From the stub run's pack sizes: about 11-15 thousand input tokens per analyst run (the control's list is the longest,
95 items) plus 3-4 thousand for the board block; output 2-8 thousand per run (one line per item with a short "why").
19-26 runs: roughly 0.35-0.6 million tokens a cycle, plus 0.05-0.1 million for a monthly read. Inside the registered
expectation (0.4-1.0 million); the dry cycle measures it.

## After the code check (forecasts-1.1.0, 2026-12-22)

Source: docs/research/monitor/part4/CHECK_PART4_CODE.md (3ef9b80, APPROVED WITH CORRECTIONS), the dry cycle (run
51161347372) and MONITOR_PROTOCOL 4.20 (0287de9). Code 0990289 + tests (see the commits of 2026-12-22). Still on
INVENTED data and the FAKE model command only; nothing switched on; no workflow started.

| Item | Change | Test (tests/forecasts_smoke.py) |
|---|---|---|
| 4.20 item 1 / M1 | baselines.rates: no trend reading at o -> trend_sign 'none', t = u, trend_note "trend rate fell back: no reading at o" (new ledger column trend_note); sheet and question line "today: no reading"; frozen.json no_reading = which series has no value at o and its last date (resolve.no_reading_why); score.py counts 'none' as neither with nor against. C3: qualification by the value rule on all 127 days was already the code; documented in resolve._move_choice. The limit is in score.LIMITS (page data) | t_m1_no_reading (H.10 files a week late: 3 events, sheet, prompt, frozen why, ledger row; C3 cannot pick a currency live, can at past origins) |
| 4.20 item 2 / M2 | data.py and resolve.py docstrings state the registered wording (history by rule (a) alone, ALFRED not used); limit in score.LIMITS | t_void_cocoa (limits list) |
| 4.20 item 3 | resolve._counting_months_a docstring = the registered text; the code already froze m_h by rule (a) and turns an answer 'not scorable' 8 weeks after its end day | existing CPI / jobs checks |
| 4.20 item 4 / S8 | ledger.MANIFEST_NOTE; Ledger.check_history(): at every step (run.main) the bytes of each part-4 CSV at HEAD and HEAD~1 of monitor-record are a prefix of the current file and no forecast_packs / reads / checkpoints file changed or vanished | t_push_and_history (a CSV and a write-once file edited together with the manifest stop the step) |
| 4.20 item 5 (cocoa) | void.json: C5_COCOA_UP, C5_COCOA_TREND_GOES_ON "void from the start", refused_series CC_F; events.effective() (40 events, card 5: four); data.Data refuses CC_F by name and never opens D_CC_F.csv / CC_F.csv (RefusedSeries); fetch.py no longer asks for CC=F and refuses it by name; first-dates report lists CC_F as void; no rule for the two ids in resolve.py; events_v1.json and its sha256 unchanged | t_void_cocoa (void file, 40 / four, refusal by name, planted garbage D_CC_F.csv changes nothing and is never opened, ids in no sheet, rate, frozen value or prompt, fetch never asks); t_cycle_end_to_end (ids and CC_F in no file of the ledger folder, frozen.json has 40 events) |
| 4.20 item 6 | fetch.as_registered: a first date in the registered month (first day of month given) is as registered | t_void_cocoa (ITB, IYT, XRT as registered; SMH a month later flagged) |
| 4.20 item 7 | sheet.CFTC_LINE constant; the CFTC line in score.LIMITS | t_void_cocoa |
| M3 | Both workflow files: checkout persist-credentials false; no token in $GITHUB_ENV (reads of the public repository need none; ledger cloned without a token); each push step builds its URL from its own GH_TOKEN; the AI steps hold CLAUDE_CODE_OAUTH_TOKEN only. Draft: cycle step `--commit --marker` (commits locally); new step (5b) `run push` (gitops.push_url from its own token, pull --rebase, push; 'late' from the time the push completed, then the 'late' row pushed; two failures -> the cycle commit is dropped from the checkout); (2b) forecast-data push and (3b) outcome push split from the fetch / resolve steps; the weekly push runs only when `run marker-ok` passes. forecast_dry.yml still pushes only forecast-dry and forecast-dry-status | t_workflow_security (both files: credentials, GITHUB_ENV, GH_TOKEN only in push steps, no AI step can push, step order, marker gate; P19 push targets incl. refs/heads and $B:$B forms, with a planted refs/heads/monitor-record caught); t_push_and_history (local bare remote: commit only, push on time, late after the deadline, failed push dropped, marker-ok); t_soft_fail (secrets per step) |
| S1 | --start (run start from the monitor job's output run_start; the dry workflow's first step) for window, origin and started_utc | t_push_and_history (S1); t_soft_fail (run-start step) |
| S2 | Ledger.transaction(): the cycle (and the read) are written whole or not at all; a failed AI attempt writes forecast_packs/<cycle>/attempts/<run>_<attempt>.json (committed and pushed); the window-close 'skipped' row reads "AI step failed: <last attempt's reason>" | t_push_and_history (crash inside the write leaves nothing; skipped row with the last reason) |
| S3 | ai.check_run: an init record without `tools` / `mcp_servers`, or not equal to [], is not valid | t_ai_more (stub mode nokeys) |
| S4 | ToolsPresent / ModelChanged in the scenario run skip the cycle ("... (scenario run)"), nothing else is logged | t_scenario_skip (stub mode scentools, through run.main) |
| S5 | resolve._leaders_count: each fund needs a value on the window's first day and on j (full 252-day look-back) | t_m1_no_reading (NaN 100 days after a fund starts, a count at 251) |
| S6 | read pack: the newest cycle's logged means of the six analysts (tokens fc_<analyst>_<event>_<h>, sentence in block 7); the views' scoreboard line from data (run.views_score_line: live months logged, windows ended); "what changed" against the states stored with the last read (reads/<month>.json "states"); the views nearest to changing E1's lean (run.views_near, block 6); record line "rose" / "fell" by the situation's main claim (kind as fallback); close / near facts carry their thresholds as tokens (no bare digit in the fallback) | t_read_pack (views_near by hand, views line, changed since the last read, rose, means as tokens, fallback passes the script check) |
| S7 | read.BANNED_FORMS: inflected forms refused (buying, sold, won't, certainly, headwinds, skewed ...), whole words only | t_read_pack |
| S9 | tests for every planted defect the build's tests missed: P05 rotation, P06 yen trend sign, P07 the 500 minimum, P11 Holm, P12 both baselines, P17 the CLI's environment, P19 dry push targets, P23 frozen choice at resolution | t_rates_and_labels_planted, t_ai_more, t_workflow_security, t_cycle_end_to_end (P23: a restated history moves a re-made choice; resolution reads the frozen market) |
| S10 | (switch-on note below) | - |
| S11 | ledger.record_model_change + `run model-change` (the lead runs it in the logged code version that changes the pinned model; never a workflow) | t_push_and_history |

Tests: tests/forecasts_smoke.py 199 checks pass, 0 fail (127 at forecasts-1.0.0). Parts 1-3: monitor_smoke, views_smoke and gm_site_smoke pass
unchanged.

**Switch-on (S10, 4.20 item 8).** After the recheck and a second dry cycle: copy
macro/forecasts/workflows/monitor_week.yml.part4 over .github/workflows/monitor_week.yml and set
`"switch_on_saturday": "2027-01-09"` in macro/forecasts/config.json in ONE commit whose first line carries
"[skip actions]", made BEFORE Saturday 2027-01-02. That Saturday's run has no cycle (not in a window) but exercises the
live push paths (clone of monitor-record, outcome push, weekly push, forecast-data push, site data commit) one week
before cycle 1. The dry workflow cannot exercise them.

**What the first cycle shows on the site.** Nothing visible: the Forecasts page is not built (reading 22). The run of
2027-01-09 writes macro/site_data/forecasts/forecasts.json on main (cycles, each answer's p with its usual and trend
rates and status, outcomes, scenario names and numbers, the page lines, the 4.17 limits, the void list; no "why", no
free text, no scenario story) and starts gm_site.yml, which does not read it. The read of 2027-01 is stored on
monitor-record (reads/2027-01.md); the home page does not show it yet. The page lines of 4.12 and the 4.17 limits are
in the data file for the page when it is built; no forecast is rendered before then.

**Set-aside markets in part 4 (grep of macro/forecasts and both workflow files against
tools/bbgq/untouched_markets.csv and the patterns of tools/lseg/lseg_untouched.csv).** Only cocoa was found as a
series: CC_F / CC=F (now void and refused). Not changed (words, not series): card 5's playbook text, which every card-5
prompt carries verbatim, names cocoa (its R1 "base metals or cocoa"); one of card 5's logged-only free questions
(events_v1.json logged_only, "the ratio and arrivals ... the price part is C5_COCOA_UP") asks about cocoa as free text,
with no rate or statistic computed. No other commodity of the list (hogs, feeder cattle, KC wheat, soybean meal / oil,
aluminium, zinc, nickel, lead, gasoil), no EM bond yield and no EM currency (CNY ... RUB) is read or fetched. EEM (an
EM stock ETF, read for the situation ledger and on the sheet) is not on either list.

**Not applied as written / left open.** (1) Late rows: the 'late' flag on the answer rows is still set at write time
(within 15 minutes of the deadline, reading 12); the push step adds the second 'late' cycles row when the push
completes after the deadline; pushed_utc in forecasts_cycles.csv is the write time (the push time is in the marker and
the step's log). (2) The marker file lives in $RUNNER_TEMP for the run only. (3) The board block of the read pack
(4.11 item 2 "the board (this run)") is still not in the read pack (not raised by the check). (4) The live monitor job's
own steps are unchanged except the added run-start step; its views step keeps its local REC_URL and job-level GH_TOKEN
(part 3, not part 4).

## After the recheck (R5-R8, forecasts-1.1.1, 2026-12-23)

Source: CHECK_PART4_CODE.md, RECHECK of forecasts-1.1.0 and 4.20 (08c0347), section 8, and MONITOR_PROTOCOL 4.20
item 9 (eda715a). Invented data and the FAKE model command only; no workflow started; nothing switched on;
events_v1.json unchanged (sha256 44348ca3...816c), void.json unchanged, CC_F still refused. Parts 1-3 untouched.

| Item | Change | Test (tests/forecasts_smoke.py) |
|---|---|---|
| R5 (4.20 item 9, 4.11 item 2) | read.board_tokens: the pack carries this run's board as the sheet shows it, as tokens only: board_asof (the date the board was read), board_group_&lt;group&gt; for the 12 groups ('n/a' where the sheet has no score), and for every tile of class A or B board_tile_&lt;id&gt; (the tile's sheet line: name, what, value and unit, score, fifth, data month, age, group) with its parts _value, _score, _fifth, _month. Class C and L tiles are dropped again in read.py even if a board block held one; no other board figure enters. The list of these names is the pack's "board_tokens"; the writer prompt says what they are. The board comes from run.read_board = sheet.board_block (the sheet's own function and rules) on the raw store cut at the run's UTC date; without a raw store, or if the board cannot be computed, the pack holds one token board_note ("the board could not be read in this run") and the read goes on. The number check needed no new rule: a board figure written bare is a digit outside a token, a board name not in the pack is an unknown token. The fallback is now checked too (record field fallback_check, script check without word limits) | t_recheck_r5: exact set of board tokens (12 groups, A-B tiles, nothing of C / L); token values; a writer text using board tokens passes, a bare board number and a token of a class C tile are refused; fill() shows the figures; no board -> board_note, fallback passes; RD.run fallback_check = []; read_board calls the sheet's function at the run's date; `run read` end to end on the stub stores the board tokens in reads/2027-01.json; a board that raises -> None |
| R6 | Chosen: the PROMPT lists every form (read.BANNED_ALL = BANNED with its forms from BANNED_FORMS, in order), and the refusal stays as it is (forms, check S7). Reason: S7 was a correction the first check asked for and the recheck accepted as enforced; narrowing the refusal to BANNED would let "bull", "bought", "uncertain", "risk on" through and undo it, while telling the writer the full list costs a few words and should cut fallbacks. The prompt line reads "Do not use these words or any of these forms of them: ...". read.writer_prompt() builds the prompt (one place) | t_recheck_r6: the prompt captured from RD.run lists every refused form; every listed form is refused by the script check |
| R7 (4.20 item 9, R1) | score.LIMITS line = 'Front-futures series (copper) jump on roll days; WTI spot is not a traded contract.' Other places with the old words: none in code (grep of the repository: only MONITOR_PROTOCOL 4.17 line itself, superseded by 4.20 item 9 and not edited here; PART4_DRAFT.md and the check file as history; card-5 spec / card text, which are words about the card, not part 4's limits). The cocoa void line in LIMITS (4.20 item 5) stays | t_recheck_r7_r8: the R1 line is in LIMITS, "copper, cocoa" appears nowhere under macro/forecasts |
| R8 | The header of macro/forecasts/workflows/monitor_week.yml.part4 no longer says "DRAFT ... NOT switched on"; it is written to be true both now and after the plain copy over .github/workflows/monitor_week.yml: what part 4 adds, the master copy's path, and that part 4 is in force from the copy commit that also set switch_on_saturday. The live workflow was NOT touched and switch_on_saturday stays null | t_recheck_r7_r8: no 'DRAFT' / 'not switched on' in the header comment; t_soft_fail still proves the monitor job = live job + the declared additions |

Tests: tests/forecasts_smoke.py 216 checks pass, 0 fail (199 at 1.1.0; the 17 new checks of t_recheck_r5, t_recheck_r6 and
t_recheck_r7_r8 each fail on 1.1.0: R5 crashes with no board token, R6 misses bought / bull / bear ..., R7 and R8 fail
on the old line and header); monitor_smoke, views_smoke and gm_site_smoke pass.

Code version forecasts-1.1.1 (macro/forecasts/__init__.py). Files changed: macro/forecasts/read.py, run.py, score.py,
prompts.py, __init__.py, workflows/monitor_week.yml.part4; tests/forecasts_smoke.py. The sheet (sheet-1.1.0) and the
cycle are unchanged; the analysts' prompts are unchanged (READ_WRITER is the read's prompt only).

Draft vs live workflow after this change: the draft equals the live file plus exactly the declared additions (header
comment block replaced, workflow_dispatch input forecast_dry, monitor job outputs raw_pushed and run_start, step 'Run
start', id rawstore and the raw_pushed echo, the forecasts job); `diff` shows no other line.

Unclear / for the lead:
- "the board (this run)": read at the run's UTC date (the read runs in the weekly run after the monitor job). A cycle in
  the same run shows the board at its origin o (an NYSE day up to a week earlier), so the read and the sheet of that
  cycle can differ by the readings of those days; both are "as the sheet shows it" (same function), at their own date.
- board_asof is a date token, not a board figure; it is in the pack so the writer can name the board's date.
- The fallback text is unchanged (4.11 item 3 fixes its blocks; none is the board), so a fallback read shows no board
  figure; the board tokens are available to the writer only. If the lead wants the board in the fallback, that is a
  new script sentence in a block and needs a 4.20 line.
- Size: on the restored raw store (cut 2026-12-23) the board gives 58 tiles of classes A-B with a reading and 12 group
  scores = 303 tokens; the read's pack grows by roughly 20-25 KB (a few thousand input tokens per writer and AI-check
  run; within 4.14).
- The tile em_fx (rupee) is carried as part 1 publishes it, as 4.20 item 5 says of the sheet; nothing is computed from
  it.

## Plain summary

The scoring machine for the AI forecasters is built and tested on made-up data only. It fixes each question's terms on
the day of the forecast, shows the forecasters only what was known that day, proves from each run's own log that the
model had no tools, keeps every record append-only, and scores answers by the registered rules when they come due. It
also writes the weekly record of the warning situations and a monthly read whose every number comes from data. Nothing
is switched on: the next steps are an independent check of the code, then one dry run on GitHub that uses the real AI
and real data but writes only to a separate test branch.

After the code check (forecasts-1.1.0): the fixes the checker asked for are in. When a data series is a week late (the
Fed's currency rates), the forecaster is now told "no reading" instead of being shown a misleading blank. The two cocoa
questions are switched off for good, and the code refuses to touch cocoa data, because cocoa is held back for a later
test of the strategy book. GitHub's access key now reaches only the steps that upload, and a cycle that could not be
uploaded in time is either marked late or dropped, never uploaded quietly later. Every fix has a test on made-up data.

After the recheck (forecasts-1.1.1): the monthly read can now quote the board's twelve group scores and its tiles,
always as figures filled in from data, never typed by the AI; the AI writer is told the full list of words it may not
use, so its text is refused less often; and the list of known limits no longer mentions cocoa, which is switched off.
Nothing is switched on yet.
