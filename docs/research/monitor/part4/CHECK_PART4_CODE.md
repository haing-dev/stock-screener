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

## RECHECK of forecasts-1.1.0 and section 4.20 (2026-12-23)

Scope: commits 0990289 (code and both workflow files), f7571db (tests, stub, BUILD_PART4 "After the code check") and
MONITOR_PROTOCOL part 4 section 4.20 (0287de9). Same limits as the first check: invented data and the stub CLI only,
no workflow started, no forecast and no outcome on real data. The only real data read was the dry-cycle branch
forecast-dry, to look for cocoa, and the raw monitor store, to trace which files the board computation opens.
Scripts in tools/forecast_power/check/: the five scripts from the first check, re-run (indep_resolver.py now uses
`effective()` and the S5 look-back), planted_defects.py (P18 and P20 plants re-aimed at 1.1.0; the builder's suite is
now run with all of its `t_` functions), and two new ones, cocoa_check.py and workflow_check.py.

### Verdict: APPROVED FOR THE SECOND DRY CYCLE AND SWITCH-ON, WITH CORRECTIONS

No code defect blocks the second dry cycle. Switch-on needs four short 4.20 lines first (R1-R4 below; text only, no
code, rule-change count stays 0). One code or text item (R5) must be closed before the first monthly read
(2027-01-09), not before switch-on.

### 1. Section 4.20

- Items 1-4: pasted faithfully. I compared them word for word with my texts for M1, M2, M3 and S1 in section 2 of this
  file. Items 6-8 (first dates by month, the dry-cycle reading of first dates, switch-on as one commit) are
  clarifications of rules already written. None of items 1-8 changes a registered rule after a result: no cycle, answer
  or outcome exists yet, so the monitor rule-change count of 0 is right.
- Item 5 (cocoa): **ruling: correct, but the text is incomplete.**
  - Voiding the two events is required, not optional. Cocoa (London and New York) is one of the 45 set-aside markets.
    A usual rate or a trend rate of CC_F is a statistic of its history, and STAGE1_DATA_CHECK.md says none may be
    computed before the B3 run.
  - Doing it through void.json (sha of events_v1.json unchanged) instead of an events_v2 is acceptable before any
    logged cycle. 4.2's rule for later event changes is untouched.
  - (a) No cocoa value is fetched, stored, opened or turned into a rate (cocoa_check.py, synthetic cocoa files planted in
    both stores):
    - A1 PASS: prepare opens no cocoa file, the sheet has no CC_F, 40 events, no cocoa rate.
    - A2 PASS: `Data.rows('CC_F')` is refused.
    - A3 PASS: fetch asks for 40 downloads, none of them cocoa, and writes no cocoa file.
    - A4 PASS: taking one void id out of void.json while CC_F stays refused stops the cycle.
    - A5: editing BOTH lists brings the event back. Only review and the test that pins void.json guard against that,
      which is acceptable for a file under review.
    - A6 PASS: the board computation, run on the real raw store with research/Y_CC_F.csv present, opens no cocoa file.
  - (b) Card 5's playbook text ("base metals or cocoa") and the cocoa free question are words, not values. Acceptable:
    no script resolves or scores a logged-only question (score.py reads only the scored events; resolve.py has no entry
    for logged-only ids). On forecast-dry, card5_free.json holds model-written cocoa answers to card5-Q7, Q9 and Q10.
    Their figures come from the model's memory, not from our data, so they are not a statistic computed by the project.
    They must stay unscored, which is the rule already.
  - (c) Other set-aside series. Checked:
    - the 46 series of events_v1;
    - data.EXTRA (FEDFUNDS, IWM, XLK, XLY, XLF, HYG, EEM);
    - every board tile shown on the sheet;
    - the fetch list.

    None is one of the 11 alternative commodities or 19 EM bond yields. HG_F (copper), DCOILWTICO (WTI), DEXUSEU and
    DEXJPUS are book markets. DTWEXBGS is the Fed's published broad index. EEM and HYG are not on either list. **One
    exception:** the sheet's board block shows part 1's tile **em_fx** (average 12-month change of ZAR, **INR**, KRW,
    MXN and BRL). INR is a set-aside currency, and the tile is also written weekly to board_ledger.csv. Part 4 computes
    nothing new here: it is part 1's public output, published on the board since 2026-12-07. But item 5's sentence "No
    other series ... belongs to a set-aside market" is not true of the sheet as a whole. Replace the last three
    sentences of item 5 from "Scored events: 40" on with:

    > Scored events: 40 (card 5: four). No other series of events_v1.json, and no series the forecast code fetches,
    > belongs to a set-aside market (copper and WTI are in the book). The sheet's board block repeats part 1's tiles as
    > published; one of them, em_fx, averages five emerging currencies including the Indian rupee, which is on the
    > set-aside list. Part 4 computes nothing from it beyond what part 1 publishes, and no event reads it; whether part 1
    > may keep the rupee in that tile is a question for part 1 and the B3 seal, not for part 4. The power check's ranges
    > (4.8 item 8) were computed with 42; two fewer events of one card do not change any rule, and the first
    > descriptive report (13 cycles) restates them.

    Flag for the lead: em_fx and the B3 seal (referee of the seal entry). This is not a part-4 defect.
  - (d) forecast-dry holds no cocoa value: the cocoa events were not asked, usual_n is 0, CC_F reads "no observation",
    and no ledger row names cocoa.
  - (e) No part-4 path reads macro-data research/Y_CC_F.csv. Data maps only the monitor and forecast directories, the
    board trace opened no cocoa file, and a grep of macro/monitor, situations and views finds no cocoa reader.

### 2. M1-M3 and S1-S11

All closed as written or as amended by 4.20:
- Builder's suite: 199 checks pass, 0 fail.
- My scripts, re-run against 1.1.0:
  - indep_resolver --quick: AGREES, 0 mismatches, 0 baseline differences. The first re-run differed on C1_LEADERS_DOWN
    only because my copy still lacked S5; after adding S5 it agrees.
  - indep_labels: 0 of 28 differ.
  - h10_and_edges: D1 "no reading" and fallback to the usual rate for C1_USD_DOWN, C2_EUR_UP and C2_YEN_UP; C3's choice
    set has no early currency; D2: 0 origins before the 252-day window is full; D3 truncation PASS at 4 cuts.
  - remake_check: FROZEN KEPT.
- S3: the strict init check (`tools == []` and `mcp_servers == []`) is in check_run.
- S7 is only partly met. BANNED_FORMS is enforced, but the writer prompt lists only BANNED, so the writer is told one
  set and refused on a larger one (bull, bear, uncertain, "risk on" ...). Cost only: more script-written reads. R6 below.
- The new ledger column trend_note follows from 4.20 item 1. It is not in the 4.12 table, so R4 adds a line.

Planted defects. P05, P06, P07, P11, P12, P17, P19 and P23 are now caught by the builder's own suite:
- P05, P06 and P07 by t_rates_and_labels_planted;
- P11 and P12 by its Holm and two-baseline checks;
- P17 by t_ai_more;
- P19 by t_workflow_security;
- P23 by t_push_and_history.

The re-aimed P18 (OAuth token added to the fetch step) and P20 (banned forms no longer refused) are caught too.
P01-P04, P08-P10, P13-P16, P21, P22 and P24 were already caught at 1.0.0 and still are (planted_defects.py, logs
planted4/pl_*). All 24 are now caught by the builder's suite alone.

### 3. The builder's five open points

1. Answer rows' late flag set at write time; the second 'late' cycles row written at push: **fine.**
   score.on_time_cycles drops every cycle with a 'late' cycles row, so a cycle pushed after the deadline never
   decides, whatever its answer rows say. When the page is built, it must take lateness from the cycles rows.
2. Marker file in $RUNNER_TEMP: **fine.** The marker only has to live for the run. A new run starts with no marker,
   and marker-ok then blocks nothing because no cycle commit is pending.
3. The read pack lacks "the board (this run)" (4.11 item 2): **must be closed before the first read (2027-01-09), not
   before switch-on.** R5: either add the board block (group scores and tiles as shown on the sheet) to the pack as
   tokens, or add a 4.20 line: "4.11 item 2: the read pack carries the board as the sheet shows it (12 group scores and
   tiles of classes A-B, as tokens); no other board figure." The second option still needs that code. Choosing to drop
   the board from the read instead would be a change to 4.11 and needs the change procedure.
4. The monitor job's views step keeps job-level GH_TOKEN: **fine.** 4.5 item 10 and M3 are about part 4's steps. The
   monitor job is part 3's and is unchanged apart from the run-start step (see R2).
5. LIMITS text "Front-futures series (copper, cocoa)": **needs a 4.20 line (R1)**, and the same words in
   score.py:254 when next touched (the text goes into forecasts.json).

### 4. M3 in both workflows

workflow_check.py: FINDINGS none.
- forecast_dry.yml pushes only to HEAD:forecast-dry and "$B:$B" with B=forecast-dry-status. Every push form was
  checked, including refs/heads/..., and the test now catches a planted monitor-record push.
- No step that holds CLAUDE_CODE_OAUTH_TOKEN also holds GH_TOKEN, and no token is written to $GITHUB_ENV. The
  forecasts job checks out with persist-credentials false.
- The draft equals the live monitor_week.yml plus exactly these declared additions:
  - header comment;
  - workflow_dispatch input forecast_dry;
  - monitor job outputs raw_pushed and run_start;
  - first monitor step "Run start" (echo run_start to GITHUB_OUTPUT);
  - id rawstore and `echo "raw_pushed=true"` at the end of "Save raw store to branch monitor-data";
  - the forecasts job.

  Nothing else in the monitor job differs.

### 5. Parts 1-3

git diff 3ef9b80..f7571db touches only macro/forecasts/**, tests/forecasts_*, the two workflow files, part-4 docs,
MONITOR_PROTOCOL 4.20 and macro/CHANGES.md. Nothing under macro/monitor, macro/views, situations, gm or gm_site is
changed. monitor_smoke, views_smoke and gm_site_smoke pass. Full tests/run_tests.py: 1,319 ok and 1 FAILED, the known gm_sources_smoke T6 (local holidays), as at the baseline; FORECASTS SMOKE OK.

### 6. Second dry cycle: REQUIRED before switch-on

The corrected path has never run on a runner:
- "no reading" lines and trend_note;
- 40 events;
- the strict init check;
- the scenario skip;
- the new read pack and its states;
- check_history in the manifest.

Start it by hand (`gh workflow run forecast_dry.yml --ref main`) within 4 New York days of the last ^GSPC date on
monitor-data, e.g. after the Saturday 26 Dec weekly run, by Mon 28 Dec. Read, besides the list in section 8:
1. status.md: SHEET_VERSION sheet-1.1.0, forecasts-1.1.0, 40 events, "void from the start: C5_COCOA_UP,
   C5_COCOA_TREND_GOES_ON", no fetch line for CC.
2. Every init record: tools [] and mcp_servers []. Every run valid. A single invalid run must give the reason text
   (the strict check must not fail on a key the CLI spells differently).
3. sheet.md / frozen.json: C1_USD_DOWN, C2_EUR_UP and C2_YEN_UP show "today: no reading", with trend rate = usual rate
   and trend_note filled. C3_MOVE_EXTENDS chooses only among markets with a value at o.
4. Ledger rows (dry): the trend_note column present. On real data, no cocoa row and no CC_F in sheet.json's series
   block.
5. The read: the pack contains the analysts' means, views_near and the views score line as tokens, and "changes since
   the last read" reads "first read". Source writer or script, with the reason when script.
6. forecasts_manifest.json on forecast-dry carries check_history with the ledgers' hashes.
7. Cost: ai_calls <= 26; tokens and minutes within 4.14. The first dry cycle used 0.59M tokens and about 5 minutes.

The push split and the weekly push cannot be exercised by the dry workflow. The weekly push is first exercised by the
2027-01-02 live run (no cycle). The cycle push and the late-at-push rule are first exercised at cycle 1. They are covered
meanwhile by the suite's bare-repository test.

### 7. Switch-on steps

**Safe as written** (BUILD_PART4 "Switch-on"), after R1-R4 are in 4.20 and the second dry cycle has been read:
- copy macro/forecasts/workflows/monitor_week.yml.part4 over .github/workflows/monitor_week.yml;
- set `"switch_on_saturday": "2027-01-09"` in macro/forecasts/config.json;
- make ONE commit with "[skip actions]" in its first line, before Sat 2027-01-02.

Why it is safe:
- "[skip actions]" stops macro.yml (which force-pushes macro-data on a push under macro/**).
- monitor_week's own push trigger fires only on tools/monitor_trigger/**.
- Cosmetic: the copied header still says "DRAFT ... NOT switched on". Edit that comment in the same commit, or leave it.
- Check before committing: `cmp` the two files after copying, so that nothing else rides along.

**What the 2027-01-02 run does** (and the run of 26 Dec, if switched on before it). The monitor job runs as usual and
adds run_start. Then the forecasts job:
- (2) fetch, then a force push to forecast-data (branch created; no CC file);
- (3) outcomes: nothing due;
- (4)-(5) cycle: "not in a cycle window";
- (5b) "nothing committed";
- situations: 29 rows;
- read: not due;
- weekly push to monitor-record: the first part-4 files plus forecasts_manifest.json;
- site data to main ("[skip actions]"), then a gm_site dispatch;
- (10) status to forecast-status.

**Read after it:**
- `git fetch origin forecast-status && git show origin/forecast-status:status.md`: every step ok, or its reason.
- On monitor-record:
  - situations_ledger.csv: 29 rows;
  - board_ledger.csv: no class L;
  - monitor_portfolio_ledger.csv: 60/40;
  - forecasts_manifest.json with check_history;
  - NO forecasts_cycles row.
- The forecast-data file list: the fetch list (40 downloads), no cocoa.
- views_ledger.csv unchanged by this job.
- The monitor job's own status unchanged (monitor-status).

If the weekly push fails, cycle 1 will not run (marker-ok and drop_head). Fix before 2027-01-09.

### 8. Remaining items

MUST before switch-on (text only, 4.20, count stays 0):
- **R1** "4.17: the limit line reads 'Front-futures series (copper) jump on roll days; WTI spot is not a traded
  contract.' (cocoa is void, item 5)."
- **R2** "4.13: the monitor job also gets a first step 'Run start' that records the run's start time as the job output
  run_start (check S1); nothing else in the monitor job changes."
- **R3** Item 5 replacement text as in section 1 (c) above, including the em_fx sentence.
- **R4** "4.12: forecasts_ledger.csv carries one more column, trend_note, which states why the trend rate equals the
  usual rate when it does (item 1); it is written once, like every other column."

MUST before the first read (2027-01-09):
- **R5** The board block in the read pack (open point 3).

SHOULD:
- **R6** Writer prompt lists BANNED_FORMS (or the refusal uses BANNED only).
- **R7** score.py LIMITS string per R1.
- **R8** Header comment of the live file after switch-on.

Flag (not part 4): em_fx contains the rupee, a set-aside currency (part 1 / B3 seal referee).

### 9. Plain summary of the recheck

The corrections are in, and they work. My separate copy of the rules again gives the same answers, and the builder's
own tests now catch the hidden errors they used to miss. Leaving out cocoa is right: cocoa is held back for a later
test, and computing how often it rose would use up that test. The code never downloads, stores or uses a cocoa price.
One small thing was missed: a board tile the forecasters see averages five emerging currencies, one of which (the
Indian rupee) is also held back. That tile belongs to the earlier monitor board, so it is a question for that part,
not for the forecasts.

Before switch-on, the rulebook needs four short added sentences. Run a second trial run between 26 and 28 December.
The switch-on commit can then be made before 2 January. The monthly read must show the board before its first issue
on 9 January.

## SECOND RECHECK of forecasts-1.1.1 and 4.20 item 9 (2026-12-27)

Scope: MONITOR_PROTOCOL 4.20 items 5 and 9 (eda715a), commit 930fee8 (forecasts-1.1.1, R5-R8), the parts that must not
have changed, and the second dry cycle (run 52151201898 on 930fee8, read from origin/forecast-dry and
origin/forecast-dry-status: model outputs and public free data only). Invented data and the stub CLI only for my own
runs; no workflow started, no AI call, nothing of cocoa or any other set-aside market fetched, read or computed; no code
or protocol edited. Scratch: plants and the switch-on simulation in a private copy (agents/part4_recheck2/scratch).

### Verdict: APPROVED FOR SWITCH-ON, WITH ONE TEST CORRECTION IN THE SWITCH-ON COMMIT

R5-R8 are built as the recheck asked and work on the runner. The second dry cycle meets section 6. The lead's four open
points (a)-(d) are all fine as built. No third dry cycle is needed.

**MUST before switch-on (test only; no code version, no rule, count stays 0):**
- **M1. tests/forecasts_smoke.py t_soft_fail fails once the switch-on copy is made.** I simulated the switch-on commit:
  - copied the draft over .github/workflows/monitor_week.yml (cmp: identical);
  - set switch_on_saturday to "2027-01-09".

  Result: 215 checks passed, 1 failed ("the draft's monitor job = the live job plus the raw_pushed and run_start outputs
  only"). The test strips part 4's additions from the draft only and compares the result with the live job. After the
  copy, the live job carries the same additions, so the two can no longer be equal. The weekly workflow itself is not
  affected (its monitor job runs only tests/monitor_smoke.py), but run_tests.py would stop printing ALL TESTS PASSED.

  Fix: apply the same reduction to both jobs (pop `outputs`, drop a first step with id `runstart`, drop id `rawstore`
  and its raw_pushed echo), then check `reduce(draft) == reduce(live)`. When the live file has a `forecasts` job
  (switched on), also check that the live file's bytes equal the draft's; otherwise check that the live monitor job has
  no `outputs`. Tested in scratch (scratch/softfix.py):
  - PASS on the repository as it is;
  - PASS on the simulated switch-on;
  - FAIL when one line of the switched-on live file is changed.

  Put it in the switch-on commit (or a "[skip actions]" commit just before it).

**SHOULD (not blocking):**
- S1. Add a test that block 7 of the read lists the scenarios and the analysts' means of a *logged* cycle. The means
  path is tested (t_read_pack), the scenario lines are not. My invented check passes:
  - a logged cycle 1 with three scenario rows gives sc_n/sc_name/sc_p tokens and fc_cycle/fc_origin/fc_n/fc_analysts;
  - the fallback passes check_text;
  - fill() reads "Scenario 1: Invented 1, with a stated chance of 20%".

  The runner will first exercise this path at the read of 2027-01-09.
- S2. read_board logs nothing when the board is read, so status.md cannot show it. Add one log line, for example
  "read: board as of D, N tiles, 12 groups".
- S3. Wording only:
  - the sheet prints a group without a score as "None", where the read's token says "n/a";
  - C3_MOVE_EXTENDS's trend label prints "up" for "with its 12-month change" (TLT chosen at z -0.83, today "up").

  Neither changes a figure.
- Correction of my predecessor's section 6 item 6 (wording slip, see ruling (d)).

### Planted defects (one text change each, private copy; the suite's read and recheck tests run)

Clean copy: 27 of 27 pass. Every plant was caught:

| Plant | Change | Caught by |
|---|---|---|
| P1 | class C tiles admitted (`("A", "B", "C")`) | R5 exact token set, "no class C or L", "not in the pack", end-to-end read |
| P2 | class B tiles dropped (`("A",)`) | R5 exact token set (and a KeyError on the B tile) |
| P3 | board read a week early (`now.date() - 7 days`) | R5 "read_board uses the sheet's board function at the run's date" |
| P4 | writer prompt lists base words only (`[:1]`) | R6 "the writer prompt lists every form the script check refuses" |
| P5 | limit line "(copper and cocoa)" | R7 |
| P6 | digit check only on 3+ digits (`\d{3}`) | R5 "a board figure written as a bare number is refused" |
| P7 | tile value loses its unit | R5 "token values are the sheet's figures" |

7 of 7 caught.

### 1. 4.20 items 5 and 9

Compared by script after normalising whitespace and quote markers:
- Item 5, from "Scored events: 40" on, equals my predecessor's R3 text word for word, em_fx sentence included. The
  closing parenthesis only says where the text came from.
- Item 9: R1, R2 and R4 each contain the recheck's quoted text word for word.
- Item 9: R5's sentence equals the recheck's sentence word for word: "4.11 item 2: the read pack carries the board as
  the sheet shows it (12 group scores and tiles of classes A-B, as tokens); no other board figure."

Item 9 records that the change came before any logged forecast, answer or outcome (count 0). Correct.

### 2. The diff of 930fee8

- **R5, code.**
  - read.board_tokens makes these tokens:
    - board_asof;
    - board_group_<g> for the groups of the board block ('n/a' where there is no score);
    - for each tile of class A or B: board_tile_<id> (the sheet line without the id) and its _value / _score /
      _fifth / _month.
  - Tiles of class C and L are dropped a second time in read.py.
  - pack_json carries the list as "board_tokens".
  - run.read_board calls run.board_fn_real (= sheet.board_block on macro.monitor.board.compute(raw, cut=o)), the same
    function the cycle uses for the sheet, at the run's UTC date. That is "the board (this run)" of 4.11 item 2.
  - Without a raw store, or when the board fails, the pack holds the single token board_note and the read goes on.
  - No other board figure enters the pack.
  - The number check needed no new rule: a bare board figure is "a digit outside a token" (P6), and an unknown name is
    "not in the pack".
  - The fallback stays as it was (4.11 item 3 gives it no board block). It is now checked and recorded
    (record.fallback_check).
- **R5, on the runner** (reads/2026-12.json on forecast-dry):
  - source writer, code forecasts-1.1.1;
  - script check [] and AI check pass; fallback_check [];
  - the writer used 78 tokens, about 30 of them board tokens, all filled from data.
- **R6.** read.BANNED_ALL is BANNED with all of its forms. writer_prompt() is the one place that builds the prompt
  ("Do not use these words or any of these forms of them"). The refusal is unchanged (forms, S7), so the prompt and
  the refusal now agree. P4 is caught.
- **R7.** score.LIMITS carries the R1 line exactly. "copper, cocoa" no longer appears anywhere under macro/forecasts.
  The cocoa void line in LIMITS stays, as it should. MONITOR_PROTOCOL 4.17 keeps the old words, but 4.20 item 9
  supersedes them. That is acceptable.
- **R8.** The header now describes the file truthfully both before and after the copy. It names the master copy and
  says that part 4 is in force from the copy commit that set switch_on_saturday. No "DRAFT" or "NOT switched on".

### 3. Nothing else changed

- events_v1.json sha256 = 44348ca37914ddd1d15a8765914902f1db443f652eff97d57509a35c1582816c.
- void.json lists C5_COCOA_UP and C5_COCOA_TREND_GOES_ON and refused_series ["CC_F"]. data.Data still refuses CC_F
  (t_void_cocoa passes).
- 930fee8 touches only BUILD_PART4.md, macro/forecasts/{__init__,prompts,read,run,score}.py, the .part4 draft and
  tests/forecasts_smoke.py. Nothing under macro/monitor, situations or views is touched. .github/workflows/
  monitor_week.yml has not changed since 08c0347. The later .github changes (desk_*, judge_pilot, gm_d2_check) are other
  systems.
- Draft vs live monitor_week.yml: `diff` shows 0 removed lines and only these additions, all declared:
  - the 8-line header block;
  - workflow_dispatch input forecast_dry;
  - monitor job outputs raw_pushed and run_start;
  - the first step "Run start" (id runstart);
  - `id: rawstore` and the raw_pushed echo;
  - the forecasts job.
- forecast_dry.yml pushes only `HEAD:forecast-dry` and `"$B:$B"` with B=forecast-dry-status. A script over both
  workflow files found:
  - no step that holds both CLAUDE_CODE_OAUTH_TOKEN and GH_TOKEN / github.token;
  - no job-level token in the forecasts or dry jobs (the monitor job's job-level GH_TOKEN is part 3's, ruled fine
    before);
  - no token written to $GITHUB_ENV.

### 4. Tests

- tests/forecasts_smoke.py on 930fee8: 216 checks passed, 0 failed (FORECASTS SMOKE OK).
- tests/monitor_smoke.py: MONITOR SMOKE OK.
- tests/views_smoke.py: VIEWS SMOKE OK.
- The same forecasts suite on the simulated switch-on commit: 215 / 1 failed (M1).

### 5. The second dry cycle (run 52151201898) against R5 and section 6, and the lead's points (a)-(d)

Verified by me on origin/forecast-dry and forecast-dry-status:

1. Status and sheet:
   - origin 2026-12-24; 40 events asked;
   - "CC_F: void from the start, not fetched (set-aside market, 4.20 item 5)";
   - forecast fetch 40 ok; no CC file in store/;
   - sheet.json: sheet-1.1.0, 40 events, no CC_F in the series block;
   - no cocoa id or CC_F anywhere outside the model's free text.
2. AI runs:
   - every run record has init_tools [] and init_mcp_servers [] and num_turns 1; the writer, the AI check and the probe
     too (the probe also reports tool_use_block false);
   - 20 calls; one invalid run (card1 run 3, reason "reply does not parse"), re-run valid; model claude-opus-5-5.
3. No reading: C1_USD_DOWN, C2_EUR_UP and C2_YEN_UP show "today no reading", with trend rate = usual rate (n 0) and
   "trend rate fell back: no reading at o" at every horizon. C3_MOVE_EXTENDS chose TLT, which has a value at o.
4. Ledger: forecasts_ledger.csv has the trend_note column, 40 event ids (none cocoa) and 18 trend_note rows (3 events
   x 3 horizons x 2 card-groups asked).
5. The read:
   - views_near (12 vnear tokens) and the views score line (score_3) are tokens;
   - block 9 says "This is the first read; there is no earlier read to compare with.";
   - source writer.
   - The analysts' means: see (c).
6. Manifest: forecasts_manifest.json holds the sha256 of the 48 part-4 files, all 48 equal to the files. See (d).
7. Cost and time:
   - ai_calls 20 <= 26;
   - cycle 544,917 in / 80,617 out; read writer + AI check about 38k cache-write input / 4.9k output;
   - about 0.67M tokens in all, against the 1.5M of 4.14;
   - cycle 18:18:04-18:24:44, whole run about 8 minutes.

Rulings on the lead's points:
- **(a) 348 board tokens: FINE AS BUILT.** 348 = 1 board_asof + 12 board_group_* + 67 tiles x 5 (line, value, score,
  fifth, month). All 67 tiles are of class A (56) or B (11); none of class C or L. The registry has 74 A-B
  indicators, and the 7 without a counting reading are left out, as on the sheet. The 67 tile ids are exactly the
  tiles of that cycle's sheet.json, and their scores and the 12 group scores equal the sheet's. No token beginning
  "board" is outside board_tokens. em_fx is among them, as part 1 publishes it (4.20 item 5).
- **(b) "No scenario was logged this cycle": FINE AS BUILT (dry only).**
  - run.collect reads the newest cycle only among forecasts_cycles rows with status "logged" or "late" ("logged
    means", 4.11 item 2). A dry cycle's row has status "dry" (cycle.py: dry -> "dry"), so its scenario rows are
    ignored on purpose, and a dry read never presents dry rows as the record.
  - A live cycle 1 is written "logged" (or "late"), and its scenarios then enter block 7. My invented check (S1)
    shows the tokens and text.
  - If cycle 1's push fails, step_push drops the cycle commit before step (7), so the read cannot show a cycle that
    is not in the record.
- **(c) No analysts' means in the pack: FINE AS BUILT (dry only).** Same reason as (b): forecast_means comes from the
  newest logged or late cycle. The suite tests this path (t_read_pack: fc_control_C1_Y10_UP_4 and {{fc_n}} for a
  logged cycle). The first recheck's section 6 item 5 could not be met in a dry run. Its live check moves to the read
  of 2027-01-09 (below).
- **(d) No "check_history" key in the manifest: FINE AS BUILT.** My predecessor's section 6 item 6 (and the same
  words in section 7) were worded wrongly.
  - 4.20 item 4 asks the manifest to hold the sha256 of every part-4 file, and it does.
  - Ledger.check_history() (check S8) is a check run at the start of every step (run.main, after led.check()). It
    compares the CSVs and the write-once files with HEAD and HEAD~1 of the ledger's git history. It is not a stored
    key.
  - In the dry folder (a fresh `git init` with no commit) it checks 0 refs. It is tested on a bare repository
    (t_push_and_history), and the first live run against monitor-record is 2027-01-02.
  - The manifest itself must hold no check_history key.

### Switch-on steps (exact)

Before Sat 2027-01-02 13:23 UTC (the weekly cron). After a Saturday run, pull first.
1. `git pull --rebase` on main.
2. `cp macro/forecasts/workflows/monitor_week.yml.part4 .github/workflows/monitor_week.yml`, then
   `cmp macro/forecasts/workflows/monitor_week.yml.part4 .github/workflows/monitor_week.yml` (no output).
3. In macro/forecasts/config.json, change only `"switch_on_saturday": null` to `"switch_on_saturday": "2027-01-09"`.
   `git diff` must show one changed line there.
4. Apply M1 in tests/forecasts_smoke.py.
5. Run `python3 tests/forecasts_smoke.py`: it must end "FORECASTS SMOKE OK", 0 failed. Run `python3 tests/run_tests.py`:
   only the known gm_sources_smoke T6 failure is allowed.
6. ONE commit of exactly these three files, with "[skip actions]" in its FIRST line. "[skip actions]" also stops
   macro.yml, which would force-push macro-data on a push under macro/**. monitor_week's own push trigger fires only on
   tools/monitor_trigger/**. Then push.
7. Do not start monitor_week.yml by hand between the switch-on and 2027-01-02 unless needed. A hand start now runs the
   forecasts job live (forecast_dry defaults to false). Before 2027-01-09 that does only the weekly steps (no cycle).

After the run of 2027-01-02, read the list in section 7 above, with "forecasts_manifest.json with check_history"
replaced by:
- forecasts_manifest.json lists every part-4 file with its sha256;
- status.md shows no "LEDGER CHANGED".

After the run of 2027-01-09 (cycle 1 and the first read in the same run), on monitor-record:
- forecasts_cycles.csv has a cycle 1 row "logged", or "late" with its reason;
- reads/2027-01.json:
  - pack.board_tokens = board_asof + 12 board_group_* + 5 per A-B tile (no class C or L), the tiles = cycle 1's
    sheet.json tiles;
  - tokens fc_cycle, fc_origin, fc_n (= cycle 1's ledger rows with a p), fc_analysts = 6, and fc_<analyst>_<event>_<h>
    tokens;
  - sc_name_k / sc_p_k for each scenarios_ledger row of cycle 1 (none if the scenario run was skipped, with the
    cycle row's reason);
  - record.fallback_check [];
  - source "writer", or "script (...)" with its reason;
- status.md: "read 2027-01 written (...)".

If the weekly push of 2027-01-02 fails, cycle 1 will not run (marker-ok and drop_head): fix before 2027-01-09.

### Plain summary of the second recheck

The last fixes are in and work:
- the monthly read now gets the board's twelve group scores and its tiles, always filled in from data;
- the AI writer is told every word form it may not use;
- the list of limits no longer mentions cocoa.

The second trial run on GitHub confirms it. All runs were without tools, cocoa was never touched, and the trial read
quoted the board correctly. The four points the lead raised are by design: a trial run's forecasts are never treated
as the record, so the trial read did not show them, and the live read will. One small test must be adjusted in the
switch-on commit itself: it compares the old and new workflow files and would fail once they become the same file.
With that change, the switch-on can be made before 2 January. No further trial run is needed.
