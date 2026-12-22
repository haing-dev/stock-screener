# Independent code check: MONITOR_PROTOCOL part 4 (monitor-3.0.0), code forecasts-1.0.0

Checker: Opus, 2026-12-22. I neither proposed, wrote, checked the registration of, nor built what I check. Step 4.16
item 5: this check comes before the dry cycle (step 6) and before any switch-on (step 7).

Checked: the builder's commits 6725d03, 9cc1b74, dfa7dbd, b80a45f, a5cdeb1, bc8e8af, e1bc2a0, e7ec3e5 (tree at 852c1c5)
against MONITOR_PROTOCOL.md "# Part 4" (4.0-4.19), CHECK_PART4_REGISTRATION.md (M1-M10, S1-S17, R1-R4, S-R1, S-R2),
EVENT_SOURCES.md, POWER_PART4.md, events_v1.json (sha256 44348ca37914ddd1d15a8765914902f1db443f652eff97d57509a35c1582816c,
verified, unchanged since 5ae04bb) and BUILD_PART4.md.

What I ran, and on what: INVENTED stores and the builder's stub CLI only, plus (for the truncation of the board block)
the real monitor raw store with future rows planted, reporting PASS / FAIL and counts only. No forecast, no AI analyst
run, no outcome, no score and no base rate on real data; no workflow started; no FRED request made. My scripts are kept
under tools/forecast_power/check/ (each says what it does in its first lines):
`indep_resolver.py` (my own resolver of all 42 events and of the 4.7 rates), `indep_labels.py` (my own 4.8 labels),
`h10_and_edges.py` (demonstrations D1-D3), `board_truncation.py`, `remake_check.py`, `planted_defects.py`.

## 1. Verdict

**APPROVED WITH CORRECTIONS.** The dry cycle may start as written (section 8; mind its start window): it can write only
to forecast-dry and forecast-dry-status, and every MUST item below is needed **before switch-on** (4.16 step 7), not
before the dry cycle. Two of them (M1, M2) need a short registered clarification by the lead (written before any
forecast or outcome exists, so not a rule change after a result) plus a small code change; M3 is code and workflow only.

The core is sound and I could not break it: my own resolver agrees with the code on all 42 events (70,965 comparisons,
0 differ), on every trend reading and on 40 usual / trend rates (8 events, every horizon, at origins in 2014 and 1996); my own label code agrees on 24
constructed ledgers and 4 unit cases (0 differ); the sheet, rates and frozen values do not move when a future row is
planted in every one of the 54 files of both stores (4 cut dates), and the real board block does not move when future
rows are planted in 847 CSV files of the real raw store (3 cut dates); frozen choices are kept at resolution (M3); the
CLI runs with a clean environment; the dry workflow cannot push anywhere else. tests/forecasts_smoke.py: 127 checks pass.
Full tests/run_tests.py: 1,319 ok, 1 FAIL = the known gm_sources_smoke T6 without a cache.

## 2. MUST (before switch-on)

**M1. Weekly-published Fed H.10 series have no value at o, so three trend readings and one frozen choice silently
degrade (4.6 item 1, 4.6 item 3, 4.7).** DEXUSEU, DEXJPUS and DTWEXBGS are daily series published weekly (Monday). On
the Saturday run o is Friday and their last observation is the previous Friday (monitor-data of 2026-12-19: ^GSPC ends
2026-12-18, DTWEXBGS 2026-12-11, dates only read). By the 5-day value rule X(o) is missing at every live origin.
Consequences in the code, none registered:
(a) the frozen trend sign of C1_USD_DOWN, C2_EUR_UP and C2_YEN_UP is NaN; baselines.rates then sets t = u ("fell back"),
the ledger's trend_sign is blank and the question line reads "(today: None)": comparison 1's trend baseline is the usual
rate for these three events in every cycle;
(b) C3_MOVE_EXTENDS can never choose a currency live (their 127-day window has a hole at o), while at past origins of
its usual rate the same code does choose them (store cut at o holds X(s) for every past s).
Demonstration (invented store, H.10 files ending 7 days before o, exactly as on the real branch):
`python3 tools/forecast_power/check/h10_and_edges.py` prints D1: frozen trend sign nan, sheet 'today' None, fell back
True, trend rate = usual True for all three; qualifying markets at o = SPY TLT IEF GLD EFA DCOILWTICO HG_F; currencies
chosen at 23.6% of past origins.
Fix: the lead registers ONE of the two readings, then the code follows it.
- Option A (keeps the 5-day rule; recommended, smallest change): add to 4.7: "If today's trend reading cannot be computed
  at o because a value it reads is missing by the value rule of 4.6 item 1, today's sign is 'none', t = u, and the row
  is logged 'trend rate fell back: no reading at o'; the question line says 'today: no reading'." Add to 4.6 item 3:
  "C3_MOVE_EXTENDS: a market qualifies only if it has a value by the value rule on each of the 127 NYSE days to o. At
  live origins a series published with a lag of more than 5 days (the Fed's H.10 rates) cannot qualify; at past origins
  the store holds those values, so the usual rate of C3_MOVE_EXTENDS includes choices a live cycle cannot make (a limit,
  stated in 4.17)." Code: the prompt and sheet print 'no reading' instead of None; frozen.json records why.
- Option B: add to 4.6 item 1: "DEXUSEU, DEXJPUS and DTWEXBGS are published weekly; their maximum age is 8 calendar days,
  as for WALCL and WTREGEN." Code: MAXAGE by series (data.py, resolve.Ctx.maxage). This restores the trend readings and
  the C3 choice live (X(o) then = the previous Friday's rate on a Saturday run).
Either way the dry cycle must list every series whose last date is more than 5 days before o (section 8 check 5):
DCOILWTICO's publication lag is not known from here and may add C5_WTI_UP, C5_WTI_TREND_GOES_ON and C3's WTI to the list.

**M2. The history half of the release rule is not implemented (4.6 item 1 (b)); builder reading 3 belongs here.**
4.6 item 1: month m counts on d when its lag has passed AND it had been published by d, "history: the date of its first
vintage in ALFRED where ALFRED has one, else (a) alone". ALFRED holds vintages of CPI and of UNRATE, but data.py and
resolve.py apply (a) alone at every past origin (the module docstring says "where no ALFRED vintage date is held",
which is not the registered wording). So past origins of C1_CORE_CPI_UP, C2_CORE_CPI_GE3 and C5_JOBLESS_GAP treat a
month as known before it was published whenever a release came later than the lag (e.g. the 2013 and 2025 shutdowns:
CPI two weeks late; jobs reports on the 8th-10th against a 7-day lag): a small look-ahead in their usual and trend
rates. Live origins are safe ((b) = the month is in the store). Demonstration: none needed (by inspection:
data.counting_month(s), resolve.freeze m0 / _counting_months_a, baselines.past; no vintage file is fetched or read).
Fix, one of:
- code: fetch the first-vintage dates (FRED API fred/series/vintagedates for CPILFENS and UNRATE, in the fetch step,
  key in that step only) into forecast-data, and at past origins count month m on d only if its first vintage date
  <= d (and its lag has passed); or
- register (lead): "History (4.7): month m counts by rule (a) alone; ALFRED's first-vintage dates are not used. Past
  origins at which a release came after its lag therefore count that month a few days early (a limit, stated in 4.17)."
And in both cases register builder reading 3 (text in section 4, reading 3), because m_h cannot be frozen at o by (b).

**M3. Secrets per step and the late rule at the actual push (4.5 item 10, 4.3 item 5, 4.15 ledger row).**
(a) The step "Ledger checkout" writes `REC_URL=https://x-access-token:<GITHUB_TOKEN>@...` into $GITHUB_ENV (draft and
dry workflow). Every later step then holds the token, including the AI steps (cycle, probe, read), against "the AI steps
receive CLAUDE_CODE_OAUTH_TOKEN only; the push steps GH_TOKEN". The CLI itself is safe (ai.run_once passes only PATH,
HOME and the OAuth token; checked: `own('env')` in planted_defects.py prints CLEAN on the real code), so this is a
breach of the registered rule, not a leak to the model. (b) The cycle step both runs the AI and pushes. If its two
pushes fail, the commit stays in `led` and the later step "Push the weekly rows" pushes it, possibly after the
deadline, with late = no on every row and no "late" row (step_cycle appends that row only when its own push succeeded):
4.15 says such rows are "not written this week ... late or skipped". Fix: (1) never put a token in $GITHUB_ENV; build the
URL inside each push step from its own `GH_TOKEN: ${{ github.token }}`; set `persist-credentials: false` on the job's
checkout and give step (9) its token explicitly; (2) split the cycle: the AI step writes and commits locally only; a new
step right after it (GH_TOKEN only) pushes the cycle commit and decides late from the time the push completed (append the
"late" row there); the weekly-rows step must not push a cycle commit whose own push step failed (e.g. reset `led` to the
remote head plus the weekly files, or push only when the cycle push step reported success).

## 3. SHOULD (not blocking; S6 before switch-on because the first read runs in cycle 1's run)

- **S1 Run start time (4.3 items 3-4).** step_cycle takes `now` when the cycle step starts (1-2 hours after the
  workflow run started) for the window, the origin and started_utc; the protocol uses the run's start. A run started on
  Tuesday 23:00 UTC can reach the cycle step after 23:59 and be told "not in a cycle window". Fix: capture the run start
  in the monitor job (job output) and pass it as `--now`.
- **S2 A cycle is not written atomically.** write_cycle writes pack files, then ledger rows, then the cycles row; an
  exception in between leaves a partial cycle in `led`, which the weekly push step commits; a later run then cannot log
  the cycle (pack files are write-once) and resolve ignores the orphan rows. Fix: write the cycle into a temporary
  folder and move it in only when complete, or let the push step drop part-4 files of a cycle that has no cycles row.
  Also: a cycle whose AI step failed in every run of its window is later written "skipped" with the reason "no
  successful run in the cycle's window"; 4.15 names it "skipped: AI step failed" (keep the reason of the last attempt).
- **S3 Validity: absent keys pass (4.5 item 5).** check_run stops on a non-empty `tools` or `mcp_servers`, but a record
  without these keys passes. Require both keys present and equal to [].
- **S4 Scenario run: tools or another model do not skip the cycle (4.5 item 5, 4.15).** ToolsPresent / ModelChanged in
  the scenario run is caught and the cycle is still logged. Either skip the cycle as written, or register: "a tools or
  model failure in the scenario run voids only the scenario box of that cycle; the analysts' rows stand (each analyst
  run was checked on its own)".
- **S5 C1_LEADERS_DOWN past origins before the look-back exists (4.7).** `_leaders_count` takes the 252-day high over a
  partial window, so past origins start on the first day all three funds have a value, not 251 NYSE days later.
  Demonstration: h10_and_edges.py D2 (251 of 8,296 past origins in the invented store; on real data mid-2006 to mid-2007).
  Fix: require a value on the first day of the window for each fund.
- **S6 Monthly read pack (4.11 items 2-3).** Missing or fixed where the registration asks for data: the newest cycle's
  logged means of the six analysts are not in the pack (only scenario names and p); the views' live scores are the
  fixed sentence "no live call has come due yet" (wrong once the first views calls come due in 2027); "what changed
  since the last read" is week-over-week situation states; "the views nearest to changing E1's lean" is absent; the
  record line says "the target fell in H" also for opportunity situations; the script's own sentences carry bare digits
  ("reached 65", "fell below 55") although every number in the pack must be a token. Fix before switch-on.
- **S7 Banned words (4.11 item 5).** Whole-word match only: "buying", "sells", "sold", "bought" pass. Match the forms.
- **S8 forecasts_manifest.json (builder reading 19).** A rewritten file on an append-only branch, and a CSV edited
  together with the manifest passes the check. Register reading 19 (text in section 4) and add a history check: before
  each step, the bytes of each part-4 CSV at the previous commit of monitor-record are a prefix of the current file and
  no pack / read / checkpoint file changed (git show HEAD~1:file).
- **S9 Tests the build lacks (section 5):** C4_ROTATION_REVERSES outcome, trend readings (C2_YEN_UP), the 500 minimum of
  the trend group, Holm, "both baselines", the CLI's environment, dry push targets in the refs/heads form, frozen values
  at resolution. My scripts catch all but the 500 minimum; add them (or equivalents) to forecasts_smoke.py.
- **S10 Live push paths are first run at cycle 1.** The dry workflow exercises none of: clone of monitor-record, resolve
  push, cycle push, weekly push to monitor-record, forecast-data push, site commit. Switch on with
  switch_on_saturday = 2027-01-09 before Saturday 2027-01-02: that run has no cycle (not in a window) but runs resolve,
  situations, weekly push, forecast-data push and site data live, one week before cycle 1.
- **S11 model_changes.csv has no writer.** Fine as long as the lead writes its row in the logged code version that
  changes the pin (4.15); say so in that version's entry.

## 4. Rulings on the builder's 22 readings (BUILD_PART4.md)

| # | Reading | Ruling |
|---|---|---|
| 1 | Tile lags: tiles whose source reads CPI +15, UNRATE +7, others the board's rule | Acceptable (S-R2); board truncation PASS |
| 2 | C4_CURVE_M3_STEEPER end day = day after M+3 ends; resolves when both files hold M+3 | Acceptable |
| 3 | m_h frozen at o by rule (a) on the projected o+h; resolution waits; not scorable after 8 weeks | Needs a registered clarification (with M2), text below |
| 4 | Projected NYSE holidays after the file's last date | Acceptable (no grid Saturday to 2030 gives X or J <= o; checked) |
| 5 | Past origins need the trend reading as well as the outcome | Acceptable ("every input ... and its look-backs") |
| 6 | C3: own observations before o; full 126-day window; sd ddof 1 | Acceptable; its live consequence is M1 |
| 7 | C2_Y10_UP25 change rounded to 6 decimals | Acceptable |
| 8 | Dark monthly source: counting month > 3 months old | Acceptable (open answers still turn "not scorable" after 8 weeks) |
| 9 | Item without a usual rate: the blank stays | Acceptable (such items are "no baseline") |
| 10 | One ```json fence tolerated | Acceptable (lenient, cannot help an answer) |
| 11 | One assistant turn = one message id and num_turns 1 | Acceptable; verify in the dry cycle (check 3) |
| 12 | Late = written within 15 min of the deadline; second row if the push completes late | Acceptable as the rule; the code path is incomplete: M3 |
| 13 | Scenario run inside the cycle step, one commit | Acceptable; S4 for its stop cases |
| 14 | Odds over counted episodes with complete windows; switch-on week rule | Acceptable |
| 15 | Behaving: log returns, relative = difference, sd ddof 1 | Acceptable |
| 16 | Record line: both halves added, usual rate weighted | Acceptable, but "fell" is wrong for opportunity situations: S6 |
| 17 | Read: close / near from full-grid legs; E1 level A lean; split; views' scores fixed text | Acceptable for close / lean / split; the fixed text is wrong once views calls come due: S6 |
| 18 | Dry status to forecast-dry-status | Acceptable |
| 19 | forecasts_manifest.json on monitor-record | Needs a registered clarification, text below (and S8) |
| 20 | CFTC line "not held in any store" | Acceptable (state it in 4.17's list of stand-ins) |
| 21 | S17 "not computed" | Acceptable (R3's registered fallback) |
| 22 | Forecasts page not built; site JSON only | Acceptable as scope; the page lines of 4.12 must be on the page before any forecast is rendered |

Clarification texts for the lead (to be written into the protocol before switch-on):
- Reading 3 (4.6 item 3, after "m_0, m_h"): "m_h is frozen at the cycle by rule (a) of 4.6 item 1 applied to o+h as
  projected by the NYSE holiday rules (rule (b) cannot be known at o). The answer resolves when month m_h is in the file;
  if it is still missing 8 weeks after the end day the answer is 'not scorable'. Past origins (4.7) use the same rule."
- Reading 19 (4.12, after the table): "forecasts_manifest.json on monitor-record holds the sha256 of every part-4 file as
  last written by the code. It is the one part-4 file that is rewritten (at every write). A part-4 file that differs from
  it, is missing, or is not listed in it stops every step ('LEDGER CHANGED')."
- M1 and M2: the texts in section 2.

## 5. Planted defects (24; each one text change in a scratch copy, then the builder's tests and my checks)

| Id | Defect | Builder's tests | My checks |
|---|---|---|---|
| P01 | store cut keeps 3 days after o (look-ahead) | caught (guard raises in t_truncation) | caught (D3) |
| P02 | CPI lag 15 -> 0 (release rule) | caught (3 checks) | - |
| P03 | C2_Y10_UP25 ">= 0.25" -> "> 0.25" | caught | - |
| P04 | C3_VIX_ABOVE25 window includes o | caught | - |
| P05 | C4_ROTATION_REVERSES groups swapped | NOT caught | caught (resolver) |
| P06 | C2_YEN_UP trend sign reversed | NOT caught | caught (resolver) |
| P07 | trend-rate minimum 500 -> 50 | NOT caught | caught (resolver, early origin) |
| P08 | MCP server in init no longer stops | caught | - |
| P09 | 80% answered -> 50% | caught | - |
| P10 | missing answer -> 0.5 not the usual rate | caught | - |
| P11 | Holm left out | NOT caught | caught (labels, unit case) |
| P12 | comparison 1 "shown" on one baseline (min p) | NOT caught | caught (labels, unit case) |
| P13 | late ledger rows enter the deciding answers | caught | not caught (cycle filter still holds) |
| P14 | Newey-West lag term dropped | caught (cross-check with power_part4) | not caught |
| P15 | changed ledger row no longer stops | caught | - |
| P16 | card cut runs into section 5 | caught | - |
| P17 | CLI gets the whole environment | NOT caught | caught (env) |
| P18 | AI token also in the fetch step | caught | - |
| P19 | dry workflow also pushes monitor-record (refs/heads form) | NOT caught | caught (dry push targets) |
| P20 | banned words not refused | caught | - |
| P21 | class L tiles in the board ledger | caught | - |
| P22 | late deadline at 09:30 on o itself | caught | - |
| P23 | frozen choices re-made at resolution (M3) | NOT caught | caught (remake_check) |
| P24 | CPI board tiles shown before their month counts | caught | - |

Builder's tests: 16 of 24 caught. Builder's tests plus my checks: 24 of 24 caught. P07 is caught only by my rate check at an early origin (1996-03), where some
trend groups hold 246-478 past origins; at later origins every group exceeds 500, so a test of the 500 rule needs a short
history.

## 6. Results by item of the brief

1. **Look-ahead.** Data(cut=o) drops every observation dated after o before any computation; my D3 plants future rows
   (and the current month's row in monthly files) in all 54 files of both invented stores: sheet fingerprint, both rates
   and every frozen value identical at 4 cut dates. Board block on the real raw store: identical with future rows in 847
   CSV files at 2026-11-13, 2026-06-12, 2025-09-19 (67/66/69 tiles, classes A and B only). JSON / xlsx files of the raw
   store were not planted (the board's own truncation test covers them). Monthly publication rule: live = month in the
   store and lag passed (correct); history = lag only (M2). Late rows: excluded from every deciding comparison by cycle
   (on_time_cycles) and by row (answers). Resolution reads values on or before each end day plus X(o) as published later;
   frozen choices are read from frozen.json, never re-made (remake_check: FROZEN KEPT with a restated history that moves
   a re-made choice from HG_F to GLD).
2. **Events.** indep_resolver.py implements all 42 comparisons, every trend reading, the asked rules (CPI m_h = m_0,
   season, C3 >= 5 markets, C4 >= 16 funds), the expiry windows, the FEDTARGET join, the value rule with 6-day publication
   gaps, late-starting funds, the 0.25 / -0.04 / -0.10 boundaries, weekly and daily correlations: 70,965 comparisons, 0
   differ. Rates of 4.7 recomputed by plain loops for 8 events (incl. the level events, the seasonal and the trend-goes-on
   events) at two origins (2014-11, 1996-03, where several trend groups fall below 500): counts, u, t, fall-back and
   "no baseline" identical. Clipping to [0.02, 0.98] is applied to
   both baselines in score.answers (not on the sheet, as written). Residual: M1, M2, S5.
3. **The AI call.** Command = 4.5 item 3 exactly (test and inspection); model id pinned; working folder and HOME fresh under
   $RUNNER_TEMP, removed after the run; environment PATH, HOME, token only (CLEAN). Valid run, three runs, one re-run per
   invalid run within a budget of 6, < 2 valid = missing, replacement by the clipped usual rate, clipping, mean over valid
   runs: as registered (S3 for absent keys). Prompt: TASK and PLAYBOOK words match 4.5 item 3; card cut by the S11 rule at
   the registered hashes (all five match); control without playbook and free questions; all six get the same sheet.md;
   the scenario run sees the sheet and a table of logged means only. Stored CLI output = the fixed subset (RAW_KEYS +
   init lists, model, version, seconds, rc). Free text ("why", free answers, writer text) goes only to forecast_packs /
   reads on monitor-record (registered as public record), never to forecasts.json or a log line (logs hold counts,
   reasons from fixed strings, model ids). Prompt-injection surface: only repository text (cards pinned by sha256,
   registry names, events_v1.json, situations_draft.json) and numbers reach a prompt; store files are parsed as dates and
   floats, so a hostile string in a store file cannot reach a prompt (a value "inf" parses but can only distort numbers);
   the read's pack also carries AI-written scenario names from an earlier run. With no tools a hostile prompt could only
   distort that run's JSON answer.
4. **Scoring and tests.** score.py = 4.8 as corrected (Brier, cycle means, Newey-West lag 1, N-1 df, skill and interval,
   "skill >= 0.02" test, comparison 1 twice with max p for "shown" and Bonferroni x2 for "shown not to work", Holm over 1
   and 3 at 0.05/3, precedence, single playbooks only at 52 at 0.05/5, N < 13, looks after N on-time cycles once every
   4-week answer is resolved or not scorable, level events out of comparison 1, pooled across model ids). indep_labels.py
   (scipy t, plain loops): 24 ledgers (12-52 cycles, late, skipped, missing analysts, no baseline, not scorable) + 4 unit
   cases: 0 differ; every label kind seen except the precedence label, which the builder's test covers directly.
5. **Ledgers.** Append-only with an unchanged-prefix assertion, write-once packs, idempotent re-runs (resolve, weekly
   rows, read, report), one commit per cycle (plus the declared "late" row), views_ledger.csv never read for writing nor
   checked, no class L tile in board_ledger.csv (test + P21), model_changes.csv has columns but no writer (S11). The
   manifest is a rewritten file (reading 19, S8).
6. **Soft-fail and isolation.** The draft = the live monitor_week.yml plus only the header comment, the forecast_dry
   input, the raw_pushed output (echo after the push, under bash -e) and the forecasts job (diff checked). The forecasts
   job: needs monitor, always() && raw_pushed, continue-on-error, 240 min, every step continue-on-error or always(); the
   monitor job never waits for it; concurrency group monitor-week (no overlap with next week's views push). Secrets: FRED
   key in step 2 only, OAuth token in cycle / probe / read only, SEC_USER_AGENT nowhere; but M3 (token URL in
   $GITHUB_ENV). Dry workflow: hand-started only, DRY hard-wired, Python never pushes with --dry, its only pushes are
   HEAD:forecast-dry (a fresh `git init` folder) and forecast-dry-status; the checkout's persisted credentials are used
   by no step; no `gh`. I found no path to monitor-record, monitor-data, forecast-data, main or the site. Note: a dispatch
   of the DRAFT monitor_week.yml with forecast_dry=true still runs the full live monitor job (board commit, views step);
   use forecast_dry.yml for the dry cycle. At switch-on the one commit under macro/ needs "[skip actions]" (said in the
   draft's header); step (9)'s commit carries it.
7. **Parts 1-3 untouched.** The eight commits touch only macro/forecasts/**, tests/forecasts_*.py, tests/run_tests.py
   (+8 lines, the forecasts block), .github/workflows/forecast_dry.yml, the draft workflow and BUILD_PART4.md; the only
   other commits on these paths since a70f92a are the lead's (adaa1a8: run_tests +7 lines for D6; 78b948f: record page
   text). Nothing in macro/monitor, macro/views, gm/, gm_site/, tools/gm_live imports macro.forecasts. Full run (2 cores,
   45 min, no cache): 1,319 ok, 1 FAIL = gm_sources_smoke T6 (known without a cache); monitor smoke ok, monitor views
   smoke ok (pin branches present in the clone), gm_site checks ok, monitor forecasts smoke ok (127). Blocks that SKIP
   without the frozen cache: gm_store_smoke T1, T2, T10, T11, T12 (5), gm_sources_smoke 13 SKIP lines, the D6 block's
   K5, R1-R3 (4). The forecasts block needs no cache.
8. **Situation ledger and read.** S01-S14 in both versions + one S17 row "not computed", odds (H + 5u) / (E + 5), only
   the deciding version's main claim of a live counted switch-on week scored, other cells logged, behaving state, 60/40
   rows, once per week: as 4.10 (S14 / R3). Read: token pack, script check (digits, tokens, headings, quotes, banned
   words, word limits, behind rows, standing sentence verbatim), AI check, script fallback with "written by script this
   month", plan 3.6's order with the views block, risk / opportunity by kind (S-R1); gaps in S6, S7.
9. **Cost guard and usage limit.** 26 per cycle (18 + 6 re-runs + 2 scenario), 4 per read, 30 per workflow run by a
   counter file, 3 at once, 15 min each: as 4.14. At the usage limit the CLI returns errors -> invalid runs -> re-runs ->
   analysts missing; if none has 2 valid runs nothing is written and a later run in the window retries; if all fail the
   window's close writes a "skipped" row (reason wording: S2). Rows are never half-written by an AI failure; S2 covers a
   crash inside write_cycle. In the dry workflow the probe takes one run, so the read can meet the 30 cap after 3 runs.

## 7. What only the dry cycle can verify

The real CLI under the subscription token (account connectors in mcp_servers, modelUsage field names, one message id
at effort high), the npm package 2.1.353 installing on the runner, FRED and Yahoo fetches (first and last dates of the 20
new and the refetched files), publication lags of every daily series at o (M1), real sheet size and tokens / minutes per
cycle, the situations runner and the read on the runner, the YAML at GitHub. The live push paths are not exercised by the
dry workflow at all (S10).

## 8. The dry cycle plan (BUILD_PART4.md, "Dry cycle, for the lead")

Safe to start as written: it writes only forecast-dry and forecast-dry-status, and nothing it produces is ever read by
a live step. One condition the note does not state: **start it within 4 calendar days (New York date) of the last ^GSPC
date on branch monitor-data**, otherwise the origin waits ("origin waiting") and no cycle, AI run or probe happens. With
the 2026-12-19 store (last bar 2026-12-18) that means by Tuesday 2026-12-22 New York time; the next window is after the
Saturday 2026-12-26 run (last bar Thursday 2026-12-24) until Monday 2026-12-28.

What the lead reads first, in this order, with the pass conditions:
1. `forecast-dry-status:status.md`: no Python traceback; a line "cycle dry: origin <date>, sheet <sha>..., N events
   asked"; one line per analyst "cardK: M items, R runs, V valid". FAIL if "origin waiting", "SKIPPED" or a traceback.
2. `forecast_packs/probe/probe.json`: init_tools == [] AND init_mcp_servers == [] AND tool_use_block == false AND
   model == "claude-opus-5-5". (Unverified point 1: if init_mcp_servers lists account connectors under the subscription
   token, every cycle would be skipped "tools present": stop, add a registered code change that disables them, e.g. an
   environment setting the pinned CLI documents, and re-run the dry cycle.)
3. `forecast_packs/dry/raw/*_run*.json`, every run: init_tools == [] and init_mcp_servers == []; modelUsage has the key
   "claude-opus-5-5" whose output-token field is named outputTokens or output_tokens and is > 0 (unverified point 2: if
   neither name is there, main_model picks an arbitrary key and status shows "model change: main model ..."); num_turns
   == 1 and valid == true in at least 2 of 3 runs per analyst (unverified point 3: if the reason reads "not exactly one
   assistant turn (2 ids ...)" for most runs, thinking at effort high streams under several message ids: register the
   reading of "one assistant turn" before switch-on).
4. `forecasts_cycles.csv` (row status dry): discards, ai_calls <= 26, tokens_in + tokens_out <= 1.5 million, and the sum
   of `seconds` over raw/*.json <= 180 minutes; else tell the user (4.14).
5. The fetch log in status.md / `store/manifest.json`: every file ok; no "LATER THAN REGISTERED"; then list every daily
   series in sheet.json's series block whose last_date is more than 5 days before o (expected DEXUSEU, DEXJPUS,
   DTWEXBGS; check DCOILWTICO, T5YIFR, DFEDTARU): this list decides M1.
6. `forecast_packs/dry/sheet.md`: CPILFENS and UNRATE_FR last months = m_0 by the lag rule; no tile of class C or L;
   the events whose line says "today None" equal the list of step 5.
7. `forecast_packs/dry/frozen.json`: every rate with usual_n >= 1,260 (else "no baseline" - report which); the fell-back
   list; trend_n per item.
8. `prompts/*.txt`: card packs contain "=== PLAYBOOK ===" and no "## 5."; control.txt has neither PLAYBOOK nor FREE
   QUESTIONS; all six contain the same sheet.md text.
9. `situations_ledger.csv` (29 rows, S17 "not computed"), `board_ledger.csv` (no class L), `monitor_portfolio_ledger.csv`
   (60/40); `reads/YYYY-MM.md` and its source (writer / script; the cost guard may cut the read after the probe).

## 9. Plain summary

The code that will run the AI forecasters is built carefully, and my own independent copy of its rules gives the same
answers on every question, every base rate and every pass/fail label I tried; future data planted in the files never
changes what the forecasters are shown. Three things must be fixed before it is switched on: (1) the Fed's weekly
currency data arrive a week late, so for three questions the "rate after a move like today's" quietly becomes the plain
usual rate and one question can never pick a currency; the lead must write down which way to handle it; (2) for past
dates the code assumes inflation and jobs figures were known on a fixed day after the month, while the rules say to use
their actual first publication date; (3) the GitHub access key reaches more workflow steps than allowed, and a cycle
whose upload fails could later be uploaded late without being marked late. The trial run (dry cycle) is safe to start
now, as long as it starts within four days of the last market close in the data store.
