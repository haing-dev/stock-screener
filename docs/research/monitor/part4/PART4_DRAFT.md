# Part 4. Scored forecasts, scenario box, situation ledger, monthly read (working copy of the registered text)

> **REGISTERED 2026-12-21 as Part 4 of docs/research/monitor/MONITOR_PROTOCOL.md (monitor-3.0.0).** This file is the
> working copy the checks refer to; the protocol holds the registered text (identical below the status blocks).
> Checked: docs/research/monitor/part4/CHECK_PART4_REGISTRATION.md (95af266), APPROVED WITH CORRECTIONS: all MUST items
> M1-M10 and SHOULD items S1-S17 (the check has no S13) applied in 5ae04bb with the session lead's rulings where the
> check left a choice (M1, M6, M7, S5, S9, M8, M9). Recheck (0cf5527): four exact text fixes R1-R4 and the two SHOULD
> items S-R1, S-R2, pasted in by the lead word for word; "approved to register with no further recheck" once pasted.
> Monitor rule-change count: 0 (parts 1-3 are not changed by any correction).

> **First written: 2026-12-21 (commit 8de64b9).** Written by an Opus writer agent from the session lead's proposal
> (docs/research/monitor/PROPOSAL_PART4_FORECASTS_2026-12-21.md), BEFORE any code of this layer and before any forecast
> exists. A separate agent checks it; the lead then inserts the checked text into MONITOR_PROTOCOL.md as "Part 4"
> (proposed version **monitor-3.0.0**, macro/CHANGES.md). Companion files: the frozen event list
> `macro/forecasts/events_v1.json` (4.2), the power check `POWER_PART4.md` with `tools/forecast_power/power_part4.py`
> (4.8), the source table `EVENT_SOURCES.md`. Where this draft departs from the proposal it says so in 4.19.
>
> What the writer saw: the proposal; plan v1.1 (sections 3.6-3.8, 6-9); the robustness draft (B2, C3); parts 1-3 of this
> protocol and its TRIAL_LOG; the five playbook cards (sections 2-5); the forecast ledger's scoring rules;
> TESTING_PROTOCOL 7.10 item 6 and 7.14; the workflows monitor_week.yml and claude-check.yml; the file listings of the
> branches monitor-data, situations-data and macro-data (names and first and last dates only, no values used); the
> trigger-only counts of part 2 (episode counts, no outcomes). No forecast, no answer and no outcome of any event was
> computed or opened. The power check uses invented data only. The writer had read the project notes (CLAUDE.md),
> which summarise earlier results of other parts (a recorded limit, as in 2.19).

## 4.0 What the user asked, and the basis
- Plan v1.1 section 3.6 (adopted by the user 2026-12-06, addition C): a forward-view box, "judgement, scored live, no
  history", built from the cards' 50 analyst questions, answered as probabilities at 4, 13 and 52 weeks, logged before
  the period starts, Brier scores against the usual rate and against trend continuation; plus the monthly write-up.
  Plan 3.7 and 3.8: live scoring and behaving-as-expected (registered as 2.16 and 2.11, not built).
- The robustness draft B2: one AI analyst per playbook, a control analyst without a playbook, three runs averaged,
  questions frozen before the start, a power check first, three-way labels, model id logged, no Fable.
- The user's go for the build: 2026-12-20 (as recorded in the proposal).
- Part 4 does not implement TESTING_PROTOCOL 7.10 item 6 (the gm/ pods' analyst layers) and departs from plan 3.6 on
  two points (the checkpoint and the scenario horizon): both are declared in 4.19 (W20, W21).

## 4.1 What part 4 is, and what it is not
- **Is:** four live records. (1) The forecast ledger: six AI analysts (one per playbook card, one control) answer a
  frozen list of yes/no events as probabilities every 28 days; a script scores the answers when they resolve.
  (2) The scenario box: 2-3 scenarios a cycle, each a set of those events, with a joint probability, resolved by script.
  (3) The situation ledger of 2.16, built. (4) The monthly read: a short page in a fixed order whose every number comes
  from data.
- **Is not:** no move, no portfolio, no change to any view, situation, label, the monitor portfolio (60/40) or the
  Global Macro Book. Nothing in parts 1-3 or in gm/ reads anything part 4 writes. No forecast is ever turned into a
  position under this registration. No history test: every number here is live.
- Rule changes after a result (monitor): 0 at this entry; part 4 changes no rule of parts 1-3.
- The playbook analysts test the five cards (written in November 2026 by an AI reading transcripts), not the investors.

## 4.2 The frozen event list
- File `macro/forecasts/events_v1.json`. After the check's corrections (M1, M2, M3, S1, S5, S6) its sha256 is
  `44348ca37914ddd1d15a8765914902f1db443f652eff97d57509a35c1582816c` (first draft: bf0839b9...6c4). If the recheck
  changes the file, the new sha256 is written here before insertion; from insertion on the file is frozen. Every ledger row carries the sha256 the code
  checked; the code stops ("EVENTS DIFFER") if the file differs.
- Contents: 42 **scored** events (card 1: 9, card 2: 9, card 3: 6, card 4: 13, card 5: 7; two events serve two cards:
  C1_POLICY_LOWER for cards 1 and 3, C1_COPPER_UP for cards 1 and 5) and 27 **logged-only** questions with the reason
  each cannot be scored by script (card 1: 5, card 2: 4, card 3: 4, card 4: 4, card 5: 10). For each scored event: id,
  card and question, plain sentence, series, the exact comparison, horizons, who answers it, the trend reading of 4.7,
  whether it counts in comparison 1 (field comparison1), and what the data sheet shows for it.
- Source of every event: section 5 of a card. No event is a question the cards do not ask; where a card names a
  licensed or unheld series, a free stand-in is named in the event's note (EVENT_SOURCES.md lists every series, its file
  and its first date).
- Horizons: an event is asked at 4, 13 and 52 weeks unless its question names its own window (card 2 Q2, Q3; card 4
  Q1-Q4, Q6-Q8, Q10; card 5 Q5), in which case only that window is asked.
- A change of the list (add, drop, redefine) is a new file events_v2.json with a new sha256 and starts a new record for
  every event it touches (4.15); it follows the rule-change procedure of 2.18 when made after the first logged cycle.

## 4.3 Clock
1. **Calendar.** NYSE days = the dates of the daily ^GSPC file (monitor-data D__GSPC.csv), the calendar gm/execution.py
   already uses. o+k = the k-th NYSE day after o; o-k = the k-th before. Horizons: 4 weeks = o+20, 13 weeks = o+63,
   52 weeks = o+252 (counts are conventions: about 20, 63 and 252 NYSE days in 4, 13 and 52 weeks).
2. **Cycle grid.** Cycle Saturdays are 2027-01-09 + 28j (j = 0, 1, 2, ...). Cycle 1 is the first grid Saturday on or after
   the switch-on (4.16 step 7); later cycles are numbered on, one per grid Saturday, skipped ones included.
3. **Window.** A cycle runs in the first run of the weekly monitor workflow that starts (UTC) between its Saturday 00:00
   and the following Tuesday 23:59 (about 4 days), whose job "monitor" pushed this week's raw store, and in which the cycle is
   not yet logged. No run in that window -> the cycle is **skipped**: the first run after the window closes writes its
   row in forecasts_cycles.csv with the reason; nothing is back-filled.
4. **Origin.** o = the latest date in the ^GSPC daily file that is earlier than the run's start date in New York time.
   If that date is more than 4 calendar days before the run's start date, the cycle waits for a later run in its window
   (a missing bar, not a holiday week).
5. **Logged before the period starts.** The cycle's rows must be pushed to monitor-record before 09:30 New York on the
   first NYSE weekday after o (the open of the first day of every window). A cycle pushed later is logged with
   late = yes: its answers are scored and shown but never enter a deciding comparison (4.8) or a label.
6. **Scoring clock.** Every weekly run (not only cycle runs) resolves the answers that have come due (4.6).
7. **Reports and looks** follow cycles actually logged on time: "after N cycles" = after the N-th cycle with late = no
   that was not skipped.

## 4.4 The data sheet
- One sheet per cycle, the same for all six analysts and the scenario run, built by script from the raw stores with
  every observation dated after o removed BEFORE any computation (truncation test: 4.16 step 4).
- Contents, in this order (nothing else):
  1. Header: cycle number, o, run id and attempt, sheet version, events_v1 sha256, the store commits read
     (monitor-data, forecast-data), board version.
  2. **Board block**: the board of part 1 rebuilt by its own code from the truncated store: for every tile of class A
     or B that is scored at o: id, name, what it measures, value, unit, score 0-100, fifth, data month, age, group; and
     the 12 group scores. Class C (estimates) and class L (licensed; 1.2) tiles are left out.
  3. **Series block**: for every series of events_v1.json: last value and its date (on or before o), the values 20, 63
     and 252 NYSE days before o (or the latest dated on or before those days) and the changes (percent for prices,
     points for rates and yields), 63-day realised volatility for daily price series, and the 252-day high and low.
     For monthly series the last value shown is month m_0 by the rule of 4.6 item 1; no month that does not yet count
     at o is shown anywhere on the sheet (series, event or board block). A board tile whose data month does not yet
     count by 4.6 item 1 is shown on the sheet with its last counted reading (or left out if there is none); the board
     itself is unchanged.
  4. **Event block**: for every event asked this cycle: the quantities named in its "sheet_shows" field; for each
     horizon: the due date as a calendar date (counted on weekdays, holidays ignored, marked "about"), the usual rate,
     the trend-conditional rate, today's trend sign, and the number of past origins behind each rate (4.7).
  5. **Calendar block**: X (next monthly option expiry), whether it is quarterly, J and March's expiry when the
     seasonal events are asked; the CPI and jobs months that will count (m_0, m_h) for the monthly events.
- Not on the sheet: the views (part 3), the situations (part 2), the strategy record (gm/), news, any analyst's answer
  (except for the scenario run, 4.9), any value dated after o.
- Stored as `sheet.json` (canonical JSON: keys sorted, UTF-8, numbers as written by the script) and `sheet.md` (made from
  the JSON by a fixed template). **Fingerprint** = sha256 of sheet.json; it is in every ledger row of the cycle.

## 4.5 Analysts, prompts and runs
1. **Who answers what.** Six analysts: card1 ... card5 (each its own card's scored events, plus its card's logged-only
   questions as free answers) and control (every scored event; no logged-only questions). Two events are answered by
   two playbooks (4.2).
2. **What each receives** (on standard input, nothing else): the fixed task text below, the playbook block (playbook
   analysts only: sections 2 "Causal model", 3 "Indicators" and 4 "Rule layer" of its card, verbatim, cut from the
   card file at the registered sha256 from the first line beginning '## 2. ' to the first line beginning '## 5. '; the
   independent-check appendix, which repeats the section headings, comes later in the file and is never reached), the data sheet (sheet.md), and the
   question list. The control's text differs from a playbook analyst's only by the missing playbook block and its own
   question list. Card files and their sha256 at this draft: CARD_1.4_policy_liquidity.md 6006f901..09ac,
   _regime_debt_cycle.md d854d135..a8bb, _relative_value_risk.md 98c26278..10ab, _flows_volatility.md 14af352b..dd66,
   _commodity_balances.md a886c628..6362 (full values in the cards' git history; the code stops if a card differs).
3. **Prompt skeleton** (words fixed; {..} filled by script):

   ```
   === TASK ===
   You are a market forecaster. It is the close of trading on {o} (New York). You have no tools, no internet and no
   information except what is written below. Use only what is written below and what you knew before {o}. You may
   name scheduled future dates (meetings, releases, expiries) and dates asked for in the free questions.
   For each question, give the probability (a number from 0 to 1) that the stated event happens, for each horizon
   listed with it. Beside each question are two rates from history: how often the event happened from all past dates
   since 1990 or the start of its data ("usual rate"), and how often it happened when the 12-month move pointed the
   same way as today ("rate after a move like today's"). You may use them or depart from them.
   Reply with exactly one JSON object and no other text:
   {"answers": [{"id": "<question id>", "h": "<horizon label>", "p": <number>, "why": "<at most 200 characters>"}],
    "free": [{"id": "<logged-only question id>", "text": "<at most 600 characters>"}]}
   One entry in "answers" per question and horizon. "why" may be empty. "free" only if free questions are listed.
   === PLAYBOOK ===            (playbook analysts only)
   You follow the playbook below. It was written in November 2026 from recorded interviews ({card title}); it is a
   summary, not the investors' own words. Use it as your way of reading markets.
   {sections 2-4 of the card, verbatim}
   === DATA SHEET ===
   {sheet.md}
   === QUESTIONS ===
   {per question and horizon: id | sentence | horizon label | due date (about) | usual rate | rate after a move like
    today's (today: up / down)}
   === FREE QUESTIONS ===      (playbook analysts only: its card's logged-only questions, as worded in the card)
   ```
   Command (each run, in a new empty folder under $RUNNER_TEMP, outside the checkout, so no CLAUDE.md or repository
   file is visible): `claude -p "Answer the task given on standard input." --model <pinned id> --effort high
   --output-format stream-json --verbose --tools "" --strict-mcp-config --disable-slash-commands --system-prompt
   "<fixed text, registered with the code>" < pack.txt`, Claude Code at a pinned version (logged). The pinned id is
   claude-opus-5-5 at this draft; it changes only by item 9.
4. **Three runs** per analyst per cycle, independent (no run sees another).
5. **A valid run**: its init record lists no tools and no MCP servers; it contains exactly one assistant turn and no
   tool_use block; its result record reports no permission denials and no error; the reply parses as the object
   above; and at least 80% of the asked (question, horizon) items carry a number from 0 to 1. If any run's init record
   lists a tool or an MCP server, the AI step stops for the cycle (skipped, reason "tools present") until the code is
   fixed.
6. **Clipping and the logged number.** Each run's p is clipped to [0.02, 0.98]. Inside a valid run, an asked item with
   no number, a non-number or a number outside 0-1 is **replaced by the usual rate** of that item (so silence cannot
   help); the count of replacements is logged. The logged probability = the mean of the valid runs' clipped numbers.
7. **Discard rule.** A run is discarded and re-run once if it is not valid (item 5). There is no date check on the
   reply: with no tools the run cannot obtain information dated after o, and the model's training ends before o.
   Every date after o written in an "answers" entry is counted and printed per analyst in the reports (never
   deciding).
8. **Record per analyst and cycle**: exists if at least 2 of the 3 runs are valid after the re-runs (the mean is then over
   2 or 3, logged). Otherwise the analyst is **missing** for the cycle: its rows are logged with status missing and none
   of its items enters a comparison (a technical failure cannot know the outcome, so leaving it out does not favour
   anyone; item 6 covers silence inside a valid run).
9. **Model.** Opus at effort high, model id pinned as above. Each run records the model id read from the CLI output;
   main model = the model with the most output tokens in the run's usage record; each cycle records its model id. A
   run whose main model is not the pinned id is discarded and the AI step of that cycle stops (4.15: model change).
   The pinned id is changed only by a logged code version when the pinned model is retired, never to chase a better
   result. The record POOLS cycles across model ids: every deciding test is paired within a cycle (each cycle
   compares two analysts, or an analyst and a base rate, that saw the same sheet with the same model), and every cycle
   is live, so a newer model cannot have seen any outcome. A model change is logged as a dated event in
   model_changes.csv (4.12) and shown on the page with the cycles of each model; results per model id are printed
   beside the pooled ones, never deciding. The analyst is "the current Opus model through this procedure". No
   Fable model is used anywhere in part 4.
10. **Secrets.** Secrets are set per step, not per job: the AI steps receive CLAUDE_CODE_OAUTH_TOKEN only; the fetch
   step FRED_API_KEY; the push steps GH_TOKEN; SEC_USER_AGENT and any other secret are in no step's environment. No secret or key ever enters a prompt, a pack or a ledger file.

## 4.6 Resolving an event
1. **Value of a series on a date d** = its last observation dated on or before d, if no older than 5 calendar days
   (daily series) or 8 (weekly: WALCL, WTREGEN); otherwise missing on d. Monthly series: month m counts on day d only
   when both hold: (a) its lag has passed (CPILFENS: the last day of m + 15 calendar days; UNRATE_FR: + 7) and (b) it
   had been published by d (live: present in the store at the run; history: the date of its first vintage in ALFRED
   where ALFRED has one, else (a) alone). GS10 and GS2 monthly averages: month m counts once the file holds it.
   m_d = the latest month that counts on d. The same rule gives m_0, m_h, the baselines and every monthly value on
   the sheet. Total returns (TR) and price ratios read both dates from one
   download of the file (adjusted closes are rescaled at each dividend).
2. **Fetch.** Series held by monitor-data are read from it. The others are fetched each Saturday by the forecast step
   into its own branch **forecast-data** (restored at the start, refreshed, force-pushed like monitor-data; the same
   guard as macro/monitor/fetch.py: a download with fewer rows, a later start or an earlier end does not replace the
   stored file). Fetch functions: the existing FRED and Yahoo daily helpers (macro/fetch.py, macro/fetch_research.py).
   New series (20): FRED DEXUSEU, DEXJPUS, T5YIFR, DFEDTARU, DFEDTAR; Yahoo daily HG=F, CC=F and the 13 Macro Compass
   industry funds not held daily (ITB, IYT, XRT, SMH, IGV, VOX, KRE, KIE, ITA, XBI, XME, GDX, IYR). Refetched from the
   same lists the views step already fetches (macro/monitor/situations/inputs.py): Yahoo daily SPY, SHY, IEF, TLT, GLD,
   EFA, IWM, HYG, KBE, EEM and the nine sector funds; FRED DGS2, DCOILWTICO. The first fetch of the dry cycle
   prints every file's first and last date; a first date later than EVENT_SOURCES.md says is reported before switch-on.
3. **Due.** An answer is due on its window's end day (o+20, o+63, o+252, X, X+5, J, XM+1, or the release date of the
   counting month). It **resolves** at the first weekly run at which every series it reads holds an observation dated on
   or after the end day (monthly events: the counting month is in the file). Its outcome (1 = the event happened, 0 =
   not) is computed by script from the comparison in events_v1.json and appended once to forecast_outcomes.csv with the
   values and dates used; it is never recomputed.
   **Frozen at the origin (M3).** Every quantity that defines an event at o is computed once, when the cycle runs, from
   the sheet's data and stored in forecast_packs/<cycle>/frozen.json and in the ledger: the market chosen by
   C3_MOVE_EXTENDS with its r, s and z; the two groups of C4_ROTATION_REVERSES; X, X+5, J, XM+1, m_0, m_h; the trend
   sign; the usual and trend rates with their counts. Resolution uses the frozen values and reads only the series'
   values on the end day and, for "X(o+h) vs X(o)" events, X(o) as published later. If a frozen choice cannot be made
   at the run (fewer than 5 qualifying markets on the sheet for C3_MOVE_EXTENDS, fewer than 16 qualifying funds for
   C4_ROTATION_REVERSES), the event is not asked that cycle.
4. **Not scorable.** An answer still unresolved 8 weeks after its end day, or whose comparison cannot be computed
   (missing value on a needed date), is appended as "not scorable" with the reason; it is left out of every score, and counted on the page.
5. Monthly-release events: C1_CORE_CPI_UP and C2_CORE_CPI_GE3 are NOT asked at a horizon where the counting month m_h
   equals m_0 (no release falls in the window, so the outcome is known at o: false for C1_CORE_CPI_UP, q(m_0) >= 3.0
   for C2_CORE_CPI_GE3).
6. **Void.** An event found mis-defined after the first logged cycle is voided for every cycle, whatever its outcomes
   (4.15); its rows stay; it never enters a score again.

## 4.7 Baselines (both computed by script, as known at o)
- **Past origins** of an event and horizon: every NYSE day s from the later of 1990-01-02 and the first day at which
  every input of the event and its look-backs exist, whose window had ended by o (its end day on or before o), for
  which the event's outcome can be computed from the store as truncated at o; for the seasonal events of card 4 only
  days s from 1 October to 14 January. Outcomes at past origins use the same code as live resolution (4.6).
- **Usual rate** u = share of past origins at which the event happened.
- **Trend-conditional rate** t = the same share among past origins whose trend reading (events_v1.json, field
  trend_reading; a zero reading counts as "up") has today's sign. For the four level events (C1_LEADERS_DOWN,
  C2_CORE_CPI_GE3, C3_VIX_ABOVE25, C5_JOBLESS_GAP) the reading is a state reading (e.g. "VIXCLS(o) > 25 counts as
  up"), so t is the persistence rate those events need.
- **Minimum history**: at least 1,260 past origins (about 5 years of NYSE days) for u, and at least 500 in today's sign
  group for t; with fewer than 500, t = u (logged "trend rate fell back"). An item whose u has fewer than 1,260 past
  origins is asked and logged but enters no comparison (logged "no baseline"). The writer's count (EVENT_SOURCES.md) is
  that every event meets 1,260 at the first cycle if the new files start as their copies say.
- Both rates go on the sheet (4.4) and into every ledger row. They are yardsticks, not forecasts anyone made.

## 4.8 Scores, the seven deciding comparisons, labels and checkpoints
1. **Brier score** of an answer = (p - y)^2, y = 1 if the event happened, else 0. **Brier skill** of A against a
   comparator B over a set of answers = 1 - (mean Brier of A) / (mean Brier of B); in the deciding comparisons it is
   computed as in item 4. Both baselines are clipped to [0.02, 0.98] before any Brier score, as the answers are.
2. **The seven deciding comparisons** (fixed now): (1) control against the
   baselines, on every scored event except the level events C1_LEADERS_DOWN, C2_CORE_CPI_GE3 and C3_VIX_ABOVE25 (their
   outcome is largely fixed by a level the sheet shows and neither baseline reads it; history 1990-2025: state reading
   skill 0.88 and 0.40 at 4 weeks); these three stay in comparisons 2a-2e and 3 and are scored and shown everywhere;
   (2a-2e) each playbook analyst against the control, on its own card's events; (3) the five playbook analysts pooled
   against the control, on all their events (an event answered by two playbooks counts once per playbook). A pair
   enters only if both sides have a record for that cycle (4.5 item 8), the cycle is on time (4.3 item 5), the answer
   resolved (not "not scorable", not void) and its baselines exist (4.7).
3. **Deciding answers = 4-week windows only**: the 4-week horizon and card 4's windows "to X" and "X to X+5". Windows of
   successive cycles overlap little: 28 calendar days hold 18-20 NYSE days, so a 4-week window reaches 1-2 NYSE days
   (up to 4 when the earlier cycle ran on a Tuesday) into the next cycle's window in about 30 of every 52 cycles; in
   about 4 of 52 cycles two successive cycles share the same expiry X, and "X to X+5" crosses the next origin in about
   a third of cycles. 13-week, 52-week and the other own-window
   answers (to J, J to XM+1, month M+3, the 13-week-only events) are scored and shown with the same statistics, marked
   "windows overlap; not deciding". (Reason: POWER_PART4.md section 2. With 13- or 52-week windows in the deciding
   set, or with the block bootstrap the proposal named, false "shown" ran at 0.11-0.35 over three looks on invented
   data, against 0.049 for 4-week windows.)
4. **Test.** For a comparison: d_c = mean over its deciding answers of cycle c of (Brier of B - Brier of A); cycles with
   no such answer are left out; N = number of cycles used. One-sided t-test of mean d_c > 0 with a Newey-West variance
   (Bartlett weights, lag 1 cycle, in every deciding comparison) and N - 1 degrees of freedom. The skill printed =
   mean d / b, b = the mean over the same cycles of the per-cycle mean Brier of B; its 90% interval = (mean d -/+
   t(0.95, N-1) x se) / b, centred on it. The test of "skill >= 0.02" used in item 6: t = (mean d - 0.02 x b) / se,
   one-sided, N - 1 degrees of freedom.
   Comparison 1 is run twice, B = usual rate and B = trend-conditional rate; its p for "shown" = the larger of the two;
   its p for "skill >= 0.02" = the smaller of the two baselines' p-values times 2, at most 1 (Bonferroni over the two
   baselines: "shown not to work" against either baseline, item 6, with its error bounded).
5. **Multiple comparisons.** "Shown" can be read only for comparisons 1 and 3: Holm over these two at 0.05 / 3 at each
   look. The five single playbooks (2a-2e) are never "shown" under this registration and are not in that family.
6. **Labels** (three-way reading of TESTING_PROTOCOL 7.14 item 3, adapted to Brier skill). For comparisons 1 and 3 at
   each look: **shown** = Holm-adjusted p below 0.05 / 3 AND the lower end of the 90% interval above 0 (comparison 1:
   against both baselines); **shown not to work** = the one-sided test of "skill >= 0.02" (item 4) rejects with a
   Holm-adjusted p (over 1 and 3) below 0.05 / 3 (comparison 1: against either baseline); if both hold, the label is
   **"shown, but below the useful size (0.02)"**, which counts as not shown for the standing sentence; **undecided**
   otherwise; "too little data" when N < 13. For each single playbook: no label at 26 and 39 cycles (skill, interval
   and p are printed); at 52 cycles **shown not to work** if the one-sided test of "skill >= 0.02" rejects at 0.05 / 5,
   else **undecided**. Each look's label replaces the previous one; the page lists every look's label with its date;
   the chance of any false "shown" over the three looks is at most 0.05 (union bound: 3 x 0.05 / 3). The size that
   matters is a Brier skill of **0.05**; the smallest useful edge **0.02** (conventions).
7. **Checkpoints (from the power check, POWER_PART4.md).** Deciding looks after **26, 39 and 52 cycles** (with cycle 1
   on 2027-01-09 and nothing skipped: the Saturdays 2028-12-09, 2029-12-08, 2030-12-07; each look is read once every
   4-week answer of its cycles has resolved or is "not scorable", normally 4 to 6 weeks later). A descriptive report (no
   labels) after 13 cycles and with every look. The labels of the 52-cycle look stand until a registered review; cycles
   after 52 go on being logged and shown, with no further label under this registration.
8. **What the power check says** (POWER_PART4.md; invented data; the range runs from the writer's model, the
   pessimistic end, with outcome correlation 0.1-0.5 inside a cycle, to the independent check's two models). With this
   test the chance of any false "shown" over the three looks is 0.02-0.05 in every model. At a skill of 0.05, two years (26 cycles) give a verdict ("shown") with a chance of 0.63-0.91 for
   comparison 1 and 0.70-0.98 for the pooled playbooks, depending on how far and how together the forecasts move and on
   how much skill the trend rate has of its own. At a skill of 0.02 the chances are 0.12-0.23 for comparison 1 and
   0.28-0.44 pooled. A single playbook given a "shown" label would have needed Holm over all seven comparisons; that
   test would clear in 0.08-0.40 of worlds at 26 cycles at a skill of 0.05, below an even chance in every model. This
   is why single playbooks carry no "shown" label (item 6). Their raw p, printed only, falls below 0.05 / 3 in 0.22-0.60
   of worlds at 26 cycles at that skill. At 52 cycles a playbook with no skill reads "shown not to work" with a chance
   of 0.18-0.48. At the bar (0.02), any of the five does so falsely with a chance of 0.055-0.075. The page says: "One playbook cannot be shown to work on its own in the time this record
   runs; it can only be found to add nothing, and only at the last look."
9. **Printed with every report** (never deciding): per event, Brier of every analyst and of both baselines; calibration
   table (answers in tenths of probability against the share that happened); the spread of the three runs; answers
   replaced by the usual rate; with-trend and against-trend answers tallied apart (card 1 asks for it); card 4's
   rotation answers for June to August apart; the crowd tags of card 4 Q10 tallied; every logged-only answer listed (with the words "AI-written text; figures
   and names in it are unchecked; not the investors' views"); the count of dates after o written in "answers"
   entries, per analyst; results per model id beside the pooled ones (4.5 item 9).

## 4.9 Scenario box
1. **Run.** Once per cycle, after the six analysts, one Opus run (effort high; one re-run if not valid) that sees the
   data sheet and a table of the six analysts' logged mean probabilities for every event and horizon of the cycle (not
   their text, not the cards).
2. **Form.** 2 or 3 scenarios for the next 52 weeks. Each: a name (at most 8 words); a story (at most 60 words, plain
   words); a set of 2 to 5 **component outcomes**, each = an event of events_v1.json asked this cycle at 52 weeks with the
   outcome it requires (yes or no); a joint probability p_s (clipped to 0.02-0.98); "what prices assume against it" =
   1-3 ids of class A or B tiles of the board's "Priced in" group with one sentence each; "what would prove it wrong"
   (at most 40 words); "the assets it would hit" (1-3 items of the part 3 menu, text, never scored). Script checks: every id exists on the sheet, the components are 52-week events of this cycle,
   no two scenarios have the same components, word limits; a failed check = not valid.
3. **Resolution.** A scenario happened if every component resolved with the stated outcome; if any component is "not
   scorable" or void, the scenario is not scorable. Resolved at 52 weeks with its components.
4. **Comparator.** The product of the components' usual rates (u for "yes", 1 - u for "no"), as stated by the proposal.
   Printed beside it (never deciding): the as-of share of past origins at which the whole combination happened, and the
   product of the control's logged probabilities.
5. **Reported, never deciding.** Brier of p_s against both. Shown on the "Forecasts" page apart from everything tested,
   under the words "judgement, scored live, no history". The story is shown only after the monthly read's script
   check and AI check have passed on it (4.11); otherwise only the scenario names and components are shown.

## 4.10 Situation ledger (2.16, built)
2.16 stands as written. This section adds only what 2.16 leaves undefined, and says so item by item.
1. **Files** (undefined in 2.16): on monitor-record, appended every Saturday run (4.12): board_ledger.csv (board
   scores), situations_ledger.csv (states, odds, behaving state), monitor_portfolio_ledger.csv (moves and weights).
2. **Board scores** (undefined: which tiles): every tile of class A, B and C with its value, score, fifth and data month.
   **Class L tiles are not written** (the repository is public; 1.2 and the licence statement keep licensed readings to
   fifths on the password site only).
3. **States** (undefined: which month): each Saturday the state of every situation, both versions, at the board's last
   complete month-end, from the situation engine of part 2 run on the weekly board (as the views step does). A
   **live switch-on** is a switch-on month-end of 2.4 that is later than the last month of the replay of part 2
   (2026-11); it is **counted** by the 2.4 rule (more than h months after the previous counted switch-on of the same
   situation, history included). Its **switch-on week** = the first Saturday run whose board holds that month-end.
   Situations: S01-S14 and S17 (S15 and S16 were dropped by 2.14's Galt rule). S17 is read per industry in its live
   form of 2.15: legs 1-2 from SEC company facts (the live source registered there, ranked only against its own past),
   legs 3-4 from the public series. Each Saturday there is one row per industry that is ON (or one row "none on"),
   flagged "live source not validated" while 2.17 G7 applies. If that live source is not built, S17's rows read "not
   computed" and no S17 odds are scored.
4. **Odds** (2.16 defines the formula; undefined: which targets and horizons): every week, for every situation, its
   main claim (target and horizon of 2.2) is given odds (H + 5u) / (E + 5), with H, E, u from part 2's deciding version
   on all months whose windows had ended by that week plus live counted episodes; the other cells of 2.7 (each other
   target and the main target at 3, 6 and 12 months) are given odds the same way and logged, never in the scored set.
   Only the main claim's odds of a counted switch-on week are scored (2.16).
5. **Hit** (undefined live): the 2.6 line at the switch-on month (from the target's own real-time past as of that
   month), window from the switch-on month-end, month-end total returns of the 2.5 series; resolved when the window is
   complete.
6. **Brier** (2.16): of the scored odds against the usual rate's Brier, printed with every forecast report. **Checkpoint
   every 200 resolved odds (2.16): it will not be reached in any useful time.** Part 2's deciding versions had 23
   counted episodes in the 191 months 2011-01..2026-11 (trigger-only facts, results_2026-12/trigger_facts.md), about 1.4
   a year, so 200 scored main-claim odds would take over a century. 2.16 stands unchanged; no checkpoint reading is
   expected in any useful time, so the page shows the Brier lines without a checkpoint; the decision route of 2.12
   item 7 (January review on live episodes) is unaffected.
7. **Behaving as expected, weekly** (undefined in 2.16; 2.11 defines the monthly replay): for every situation that is ON,
   the first item of its "behaving as expected" list (situations_draft.json; S05's correlation item skipped, as 2.11):
   cumulative total return of the item's series from the switch-on month-end close to the latest close on or before the
   run's origin, relative to SPY or to T-bills where the item says so (T-bills = daily accrual of TB3MS / 252); sd = the
   standard deviation of the same daily (relative) return over the 756 NYSE days before the switch-on month-end, times
   the square root of the number of NYSE days since then. States: **responding** (the move is at least one sd in the
   expected direction), **going the wrong way** (at least one sd against), **not yet** (otherwise). Series: SPY, IWM,
   XLK, XLY, XLE, KBE, IEF, TLT, HYG, GLD, EEM (Yahoo daily adjusted closes), DCOILWTICO, DTWEXBGS. Shown, never acts.
8. **Moves and the monitor portfolio** (2.16 lists them): the selected set is none (2.17, T05b), so each week records
   "no move active" and the baseline weights 60% US stocks, 40% 7-10 year Treasuries; a January live review of 2.12
   item 7 that gives a move is recorded from the week it takes effect.

## 4.11 Monthly read
1. **When.** In the first weekly run whose UTC start date is on or after the 5th of a month; one read per month; after
   the cycle step when both fall in the same run.
2. **Pack** (built by script): the board (this run), the views' newest live month (views_ledger.csv; part 3), the
   situation states and odds (4.10), the newest forecast cycle (logged means of the six analysts, scenario box), the
   scoreboard so far (views' live scores and counts, situations' hits and Brier, forecasts by comparison with intervals
   and labels when a look has been read), what changed since the last read, and for each of blocks 1-8 plain sentences
   written by script (the fallback; block 9 is script lines anyway). Every number, date and percent in the pack has a token name. The pack also holds,
   as tokens, each situation's mechanism quotes (from situations_draft.json) and its record line (from part 2's
   history.json); the model never writes a quote or a record line itself.
3. **Fixed order** (headings set by script; plan 3.6's order, extended by the views block as the proposal asks): (1) where
   the views lean and where they split; (2) situations of kind "risk" (the kind field of situations_draft.json) that are on: for each, its mechanism in two sentences with its
   quotes (quotes inserted by token from situations_draft.json, never written by the model), its record line ("on N
   times since 1975: the target fell in H; usual rate U; false alarms F", from history.json by token), and its behaving
   state (4.10 item 7); (3) situations of kind "risk" close to switching on (OFF, every leg scored and at least 55); (4) opportunities:
   the situations of kind "opportunity" ("what could go right") that are on or close, written as in (2) (a script sentence when none); (5) moves: the active
   moves and the monitor portfolio's weights ("no move is active; the monitor portfolio is the 60/40 baseline" while
   2.17 T05b stands); (6) what would change the picture (the legs that would switch a situation on or off; the views
   nearest to changing E1's lean); then, kept apart: (7) the scenario box ("judgement, scored live, no history"); (8) the
   scoreboard so far: views, situations, forecasts, with every item that is behind shown, ending with the standing
   sentence; (9) what changed since last month (script lines only).
4. **Writer.** One Opus run (effort high, no tools, clean folder as 4.5) given the pack and this rule: write each block in
   plain words, 30-150 words (blocks 1-8; block 9 is written by script), every number as a token {{name}} from the pack, no call (no advice to buy, sell, hold or
   change anything), no claim without a pack item behind it.
5. **Script check** (all must pass): no digit outside a token; every token exists in the pack; nine blocks in order with
   the fixed headings; quotes and record lines only by token (no quotation mark outside a quote token); word limits; none of these words: buy, sell, should, must, will, guarantee, certain, bullish,
   bearish, hawkish, dovish, regime, alpha, Sharpe, Brier, drawdown, risk-on, risk-off, basis point, skew, convexity,
   tailwind, headwind; every scoreboard row marked "behind" in the pack appears in block 8 by its token; block 8 ends
   with the standing sentence, verbatim: "No view, no situation and no forecaster on this page has been shown to work.
   The record so far is too short to tell." (kept until a registered review changes it).
6. **AI check.** A separate Opus run (no tools) gets the pack and the filled text and answers JSON {"pass": true|false,
   "failures": [...]}: fail if any sentence is not supported by a pack item, adds a call, or hides a loss that the pack
   shows.
7. **Fallback.** If the writer fails twice, the script check fails, or the AI check fails or cannot run, the page shows
   the script's plain sentences for every block, the standing sentence, and the words "written by script this month".
8. **Stored** as reads/YYYY-MM.md (the text shown) and reads/YYYY-MM.json (pack, writer reply, both checks, model id) on
   monitor-record; never rewritten. The home page of the site shows the newest read.

## 4.12 Ledger files (branch monitor-record; append-only: rows are only added, never rewritten or deleted)
| File | One row per | Columns |
|---|---|---|
| forecasts_cycles.csv | cycle (also skipped) | cycle, saturday, status (logged / skipped / late / dry), reason, origin, run_id, run_attempt, started_utc, pushed_utc, late, events_sha256, sheet_sha256, model_id, cli_version, ai_calls, discards, tokens_in, tokens_out |
| forecasts_ledger.csv | cycle x analyst x event x horizon asked | cycle, origin, analyst, event_id, horizon, end_rule, p_run1, p_run2, p_run3 (blank = run not valid), n_valid_runs, n_replaced, p, usual_rate, usual_n, trend_sign, trend_rate, trend_n, status (logged / missing / no baseline), late, sheet_sha256, events_sha256, prompt_sha256, card_sha256, model_id |
| forecast_outcomes.csv | event x cycle x horizon, once | cycle, event_id, horizon, end_day, resolved_utc, run_id, outcome (1 / 0 / blank), status (resolved / not scorable / void), reason, values_used (JSON: dates and values), store_commits |
| scenarios_ledger.csv | cycle x scenario | cycle, origin, scenario, name, components (event:yes/no;...), p, usual_product, hist_joint, control_product, priced_ids, status |
| scenarios_outcomes.csv | cycle x scenario, once | cycle, scenario, resolved_utc, outcome, status, reason |
| situations_ledger.csv | Saturday x situation x version | week, board_month, board_sha256, situation, version, industry (S17 only, else blank), state, switch_on, counted, main_target, horizon_months, H, E, u, odds, scored (y/n), behaving, behaving_move_sd |
| situations_odds_other.csv | Saturday x situation x other cell | week, situation, target, horizon_months, H, E, u, odds |
| board_ledger.csv | Saturday x tile (class A, B, C) | week, board_sha256, tile, class, value, score, fifth, data_month |
| monitor_portfolio_ledger.csv | Saturday | week, moves_active, weight_us_stocks, weight_tsy_7_10, note |
| forecast_packs/<cycle>/ | cycle | sheet.json, sheet.md, prompts/<analyst>.txt, frozen.json (4.6 item 3), raw/<analyst>_run<k>[_rerun].json (a fixed subset of the CLI output: result text, usage and model usage, number of turns, init tool and server lists, duration, error flag), scenario raw, events_v1.json sha256 |
| model_changes.csv | model change | date, first cycle with the new id, old id, new id, reason (pinned model retired), code version |
| reads/YYYY-MM.md, .json | month | 4.11 item 8 |
| checkpoints/<N>.md, .json | report or look | 4.8: every statistic, label, N, answers used, and the running count of rule changes |

A data error found later is corrected only by a new row with status "restated" pointing at the old one, after a referee
agrees (2.18); the old row stays. Weekly rows (situations, board, portfolio) are appended once per Saturday-to-Friday
week: a re-run in the same week appends nothing. A cycle's rows go to monitor-record in one commit, after all its runs.

**Public text (the repository is public).** The analysts' "why" lines and free answers stay in the public ledger for the
record but are never rendered on the site; reports that list them carry "AI-written text; figures and names in it are
unchecked; not the investors' views". The Forecasts page carries: "Probabilities written by an AI model as a test; not
advice."

## 4.13 Workflow and the soft-fail rule
- A second job **forecasts** in .github/workflows/monitor_week.yml, after the job "monitor": `needs: monitor`, runs only
  if the monitor job reported that it pushed this week's raw store: `if: ${{ always() && needs.monitor.outputs.raw_pushed
  == 'true' }}` (a job output set at the end of the step "Save raw store to branch monitor-data"; `always()` so that a
  failure of a later monitor step does not skip the cycle), `continue-on-error: true`, `timeout-minutes: 240`. The monitor job is otherwise
  unchanged: the board, the views ledger and the site never wait for this job, and a failure here never marks the run
  failed.
- Steps, in order, each `continue-on-error: true`, each writing its own log: (1) set up Python and Node, install Claude
  Code at the pinned version; (2) restore monitor-data and forecast-data, fetch (4.6 item 2), push forecast-data;
  (3) resolve due answers (4.6) and append outcomes; (4) cycle (if this run is in a cycle window and the cycle is not
  logged): sheet, six analysts, validation, ledger rows, pack, push to monitor-record before the open (4.3 item 5);
  (5) scenario box; (6) situation ledger (weekly); (7) monthly read (when due); (8) report or look (when due);
  (9) site data to main with "[skip actions]" in the commit message and start gm_site.yml; (10) status to branch
  **forecast-status** (status.md, force-pushed; read with `git fetch origin forecast-status && git show
  origin/forecast-status:status.md`).
- Pushes to monitor-record: `git pull --rebase` first; never forced; two failed pushes = ERROR for that step this week
  (the cycle's pack is kept as a workflow artifact for 90 days for the record; the cycle is late or skipped by 4.3).
- The "LEDGER CHANGED" check (4.15) covers part 4's own files only (views_ledger.csv on the same branch grows
  legitimately).
- Commits to main from this job always carry "[skip actions]" in the first line (a push under macro/** without it starts
  macro.yml).
- **Dry mode**: a workflow_dispatch input `forecast_dry` (default false). In dry mode every write goes to branch
  forecast-dry (force-pushed) and nothing to monitor-record, main or the site; the AI runs happen (to measure time and
  tokens).

## 4.14 Cost guard
- At most **26** Claude runs per cycle (6 analysts x 3 runs, at most 6 re-runs, 1 scenario run and 1 re-run) and at most
  **4** per monthly read (writer, its re-run, AI check, its re-run); at most **30** in one workflow run. A counter in the
  code refuses the next run beyond these; analysts left without enough valid runs follow 4.5 item 8.
- Each run: timeout 15 minutes; at most 3 runs at once.
- Tokens and minutes of every run are logged (forecasts_cycles.csv). The dry cycle (4.16 step 6) measures them; if one
  cycle needs more than 1.5 million tokens or more than 180 minutes, the lead reports it to the user before switch-on
  (the plan's estimate was 0.3-0.5 million tokens a cycle). Expected: roughly 0.4-1.0 million tokens a cycle (about
  20-30 thousand tokens in and 5-15 thousand out per run, 19-26 runs) plus about 0.1 million for a monthly read.
- No other Claude call in any workflow belongs to part 4.

## 4.15 Every outcome and its written consequence
| Step | Outcome | Consequence |
|---|---|---|
| Clock | no run in a cycle's window (schedule late, workflow failed, monitor store not pushed) | cycle skipped, logged with the reason; never back-filled; the looks move to the N-th logged cycle |
| Clock | the ^GSPC file's last date is more than 4 days before the run | the cycle waits for a later run in its window; skipped if none |
| Clock | the cycle's rows reach monitor-record after the next open | late = yes: scored and shown, never in a deciding comparison or label |
| AI | CLAUDE_CODE_OAUTH_TOKEN missing, expired or refused, or the usage limit refuses runs | no analyst has 2 valid runs: the cycle is logged "skipped: AI step failed" (if no later run in the window succeeds); the monthly read uses the script's sentences; status says why |
| AI | one analyst has fewer than 2 valid runs | that analyst is missing for the cycle (4.5 item 8); the others are logged |
| AI | a run's main model is not the pinned id, or the pinned id is refused | the AI step stops for that cycle (skipped). The lead registers the new model id in a short entry before the next cycle, by a logged code version, only because the pinned model is retired (no rule change: this consequence is registered here). The record continues: every comparison pools cycles across model ids (each deciding comparison is paired within a cycle, and every cycle is live, so a newer model cannot have seen any outcome); the change is a dated row in model_changes.csv; results per model id are printed beside, never deciding; the page names every model and its cycles |
| AI | a run's init record lists a tool or an MCP server | the AI step stops for the cycle (skipped, reason "tools present") until the code is fixed |
| AI | the cost guard stops runs | as missing analysts or a skipped cycle; reported |
| Data | a series of an event stops (no new observation for 30 days) | the event is not asked in new cycles while dark ("source stopped since <date>"); open answers wait up to 8 weeks past their end, then "not scorable"; it is asked again when the series resumes; a replacement series is a new event (events_v2, 4.2) |
| Data | a new file starts later than EVENT_SOURCES.md says | reported at the dry cycle; if an event then has fewer than 1,260 past origins it is asked and logged as "no baseline" (4.7) |
| Data | an answer cannot be resolved within 8 weeks of its end day | "not scorable", counted on the page |
| Events | an event is found mis-defined after the first logged cycle (its comparison cannot be computed as written, or reads a wrong series) | a referee agent confirms it; the event is void for every cycle whatever its outcomes; rows stay; a corrected event enters only as a new id in events_v2.json; monitor rule-change count +1 (2.18) |
| Scoring | fewer than 13 cycles usable at a report | "too little data"; no label |
| Look | comparison 1 or 3 shown | shown with the label, the skill and the interval; the words "the forecaster beat the base rates over N cycles; this is not a trading rule" |
| Look | comparison 1 or 3 undecided | shown so; the record continues |
| Look | comparison 1 or 3 shown not to work | shown first in the forecast block; the record continues to the next look; after 52 cycles the label stands |
| Look (52 cycles only) | a single playbook shown not to work | shown with "this playbook added nothing measurable to the same model without it" |
| Look | a single playbook's p is small | printed with its skill and interval; no label (4.8 item 6: no Holm family for single playbooks) |
| Look | comparison 1 or 3 both shown and shown not to work | label "shown, but below the useful size (0.02)"; counts as not shown for the standing sentence |
| Look | the pooled playbooks shown against the control | shown: "the playbooks together added something to the same model without them"; no playbook is singled out |
| Look | the pooled playbooks not shown / shown not to work | shown so; the control's own result is shown beside |
| Look | the control is shown not to work but a playbook beats the control | both shown; no reading that the playbook works (single playbooks carry no "shown" label) |
| Scenarios | any result | reported only (4.9) |
| Situations | any result, incl. the 200-odds checkpoint never reached | reported only; no move changes (2.12 and the January review stay as registered) |
| Monthly read | writer, script check or AI check fails | the script's plain sentences (4.11 item 7) |
| Ledger | a push to monitor-record fails twice | that step's rows are not written this week; for a cycle: late or skipped by 4.3; the artifact is kept |
| Ledger | one of part 4's ledger files differs from what the code expects (rows changed or missing) | every step stops and status says "LEDGER CHANGED"; nothing is appended until a referee has looked |
| Events file | its sha256 differs from 4.2 | every step stops ("EVENTS DIFFER") |
| Truncation test | the sheet at a cut date differs from the sheet of the full store cut there, or a monthly value that does not yet count at o appears on a sheet | no cycle runs until fixed (code check) |
| Any | a result would need a rule not written here | nothing is decided; the lead writes the gap up for a referee (2.18) |

## 4.16 Order of work, code and checks
1. This draft (writer).
2. Independent check of the draft and of events_v1.json (a separate agent): every event against its card question, every
   series and first date, the clock, the test and the labels against POWER_PART4.md, outcomes without a consequence.
   Corrections are written in before insertion. Done: CHECK_PART4_REGISTRATION.md (95af266), APPROVED WITH
   CORRECTIONS, applied here; a recheck follows before insertion.
3. The lead inserts part 4 into MONITOR_PROTOCOL.md, writes macro/CHANGES.md (monitor-3.0.0) and the TRIAL_LOG entries
   (T09 forecast ledger, one row per comparison and look; T10 scenario box; T11 situation ledger; T12 monthly read), and
   pins the sha256 of events_v1.json.
4. Builder (Opus): new files only, under macro/forecasts/ (fetch, sheet, prompts, runner, resolve, score, scenario,
   situations ledger, read) and tests/forecasts_smoke.py, added to tests/run_tests.py: (a) truncation: the sheet built
   at 8 cut dates from the full store equals the sheet built from the store cut there, and a synthetic month released
   before its lag has passed is absent from the sheet; (b) every event's comparison on
   small synthetic series with hand-worked outcomes; (c) the clock (cycle grid, window, origin, late rule) on fixed
   dates incl. a holiday week; (d) the parser, clipping, replacement and discard rule on prepared replies, and the validity check of 4.5 item 5
   on prepared CLI records (a record listing a tool or an MCP server must stop the step);
   (e) the test of 4.8 on invented answers with known skill (planted skill found, none not found); (f) the ledger is
   append-only (a changed row stops the code); (g) the monthly read's script check on prepared texts. The workflow job
   of 4.13 and its draft copy.
5. Independent code check (a separate agent).
6. Dry cycle (dispatch with forecast_dry = true): logs nothing; prints the first and last date of every file, every
   usual and trend rate with its count of past origins, one full set of prompts and replies, tokens and minutes; and
   one extra run with a pack asking it to fetch a web page must show no tool use.
7. Switch on (the lead; forecast_dry off). Cycle 1 = the first grid Saturday after switch-on (target 2027-01-09); the
   first monthly read in the same run.
No user decision is needed for steps 1-7 (the user's go of 2026-12-20). The user's yes is needed for any later change
that alters a label rule, the event list after the first cycle, or the size that matters.

## 4.17 Known limits (stated on the Forecasts page)
- The model has read a great deal about markets up to its training date; a good score may measure the model, which is
  why the control exists. Scores before the first look mean nothing.
- Comparison 1 measures the AI against two naive yardsticks; arithmetic any script could do on the sheet (levels, base
  effects) also counts as skill there.
- The analyst is "the current Opus model through this procedure"; the model may change during the record (4.5 item 9).
- The control also differs from a playbook analyst by its longer question list and by having no free questions; the
  comparison measures the playbook block together with these.
- Answers of one cycle share one surprise: a single month can move many answers together. The deciding test treats the
  cycle as the unit and allows for the small overlap of successive cycles.
- Only 4-week answers decide; 13- and 52-week answers are shown but cannot be judged with the cycles this record will
  have.
- One playbook cannot be shown to work on its own in the time this record runs; it can only be found to add nothing,
  and only at the last look (4.8 items 6 and 8).
- The cards were written in November 2026 by an AI reading transcripts; the playbook analysts test those cards, not
  the investors. Several card questions are scored on free stand-ins (EFA for "the panel's non-US stock indexes",
  continuous front futures for LSEG contracts, NSA core CPI for CPILFESL, WTI spot for the LSEG front contract); 27
  card questions are logged only.
- Usual rates come from 1990 on (later for newer series) and carry the history of those years; they are not neutral.
- Front-futures series (copper, cocoa) jump on roll days; WTI spot is not a traded contract.
- Nothing checks the free text of an answer; with no tools and no connectors (4.5 item 5) a run cannot obtain data
  dated after o, and the model's training ends before o.
- The situation ledger's 200-odds checkpoint will not be reached in any useful time (4.10 item 6).
- The user's subscription token runs the AI steps; its usage limits are shared with the user's own use, so cycles can
  be skipped for that reason. The subscription token expires about a year after it is made; when it does, cycles are
  skipped until the user renews the secret; the status page says so.

## 4.18 What is not in part 4
- No move, no portfolio, no weight of any view, no change to E1, the views ledger, the situations, their labels, the
  monitor portfolio or the Global Macro Book; nothing in gm/ or tools/gm_live/ reads or writes these files.
- No history test of any analyst, scenario or read (the model's training makes any replay meaningless).
- No Fable model; no web or tool use by any analyst.
- No licensed value (LSEG, Bloomberg, WRDS) in any sheet, prompt or ledger.
- Monitor rule-change count stays 0.

## 4.19 Choices made by the writer (ruled on by the check, section 4; text below as now applied)
W1-W5, W10, W12, W15, W17 and W19 were agreed by the check as written; the others are amended as stated.
- **W1 Horizons.** Plan v1.1 (adopted by the user) asks every question at 4, 13 and 52 weeks; cards 2, 3 and 5 say "4 and
  13 weeks unless stated". Chosen: the plan (4, 13, 52) for every event whose question does not name its own window;
  the question's own window where it names one.
- **W2 Horizon counts.** 20, 63 and 252 NYSE days (not 5 x weeks = 20, 65, 260).
- **W3 Shared events.** "FEDFUNDS lower" (card 1) and "at least 0.25 lower" (card 3) are one event on the target range;
  copper higher (cards 1 and 5) is one event. Each playbook's answer is its own; in the pooled comparison each counts.
- **W4 Daily stand-ins for monthly names.** DGS10 for GS10 (card 1 Q2), DGS10 - DGS2 for GS10 - GS2 (card 3 Q3), so that
  4 weeks can resolve; card 4 Q8 keeps the monthly averages because it names them and a 3-month window.
- **W5 Base rates on the sheet.** The analysts see the usual and trend-conditional rates. The comparisons then ask
  whether the model improves on base rates it is given, which is the useful question; without them a control could
  lose to the usual rate for lack of arithmetic.
- **W6 What the playbook analyst gets:** sections 2-4 of its card (the brief's hint), cut by the exact rule of 4.5
  item 2 (S11). Left out: section 1 (verdict),
  5 (the questions: given separately), 6 (process rules), 7 (the investors' own open forecasts: they would anchor the
  answers), 8-13 (wrong-if, dating, diagnostics, dropped ideas, numbers, self-check) and the check appendix.
- **W7 The test (departure from the proposal).** The proposal names a paired block bootstrap over cycles with all
  horizons. On invented data that rule says "shown" about four times too often at these sample sizes (POWER_PART4.md
  section 2). Chosen: 4-week answers decide, t-test on cycle means with a Newey-West
  variance of lag 1 in every comparison (M10), Holm at 0.05 / 3 per look, three looks.
- **W8 Comparison 1 against both baselines.** TESTING_PROTOCOL 7.10 item 6 asks for skill against both the base rate
  and trend continuation; the proposal's comparison (1) names the usual rate. Chosen: "shown" needs both (p = the larger
  of the two); "shown not to work" needs either; the three level events are not in comparison 1 (M1); precedence when
  both labels hold: 4.8 item 6 (M6).
- **W9 Single playbooks (replaced by M6).** "Shown" only for comparisons 1 and 3 (Holm over these two); single
  playbooks carry no label at 26 and 39 cycles and at 52 cycles can only read "shown not to work", by a one-sided test
  at 0.05 / 5; they are never "shown" under this registration.
- **W10 Missing analyst vs missing answer.** A missing answer inside a valid run is scored as the usual rate (the
  proposal); an analyst with fewer than 2 valid runs in a cycle is left out of that cycle's pairs (a technical failure
  cannot know the outcome).
- **W11 "Data not on the sheet"** (amended by M4, M5): enforced by proving from each run's own init record that it had
  no tools and no MCP servers; there is no date check (dates after o are counted and printed, never deciding); numbers
  in the free text are not checked.
- **W12 Logged-only questions** are asked of their own card's analyst as free answers and stored; the control does not
  get them.
- **W13 Scenario horizon** 52 weeks (the proposal), not the plan's "12-18 months" (declared in W21); components must be
  52-week events; "the assets it would hit" added as plan 3.6 asks (S10).
- **W14 Situation ledger additions** (4.10): live switch-on = after the replay's last month (2026-11); other cells logged
  but not scored; class L tiles never written to the public ledger; behaving state from daily data with sd from the 756
  NYSE days before the switch-on; amended: the situations named (S01-S14, S17; S17's quarterly state) (S14) and 2.16's
  checkpoint left as registered (S12).
- **W15 Monthly read "close to switching on"** = OFF with every leg scored and at least 55 (2.4's switch-off bar).
- **W16 Card 4 rotation** (amended by S5, lead's ruling): the 20 Macro Compass industry ETFs, top 5 against bottom 5, as
  card 4 Q7 states; 13 of them are fetched daily as new series (4.6 item 2); at least 16 must have 126 daily returns.
- **W17 Card 5 Q5** uses the card's plain words (unemployment against its 12-month low, first release), not the 3-month
  Sahm form of the board.
- **W18 New series**: 20 new free series (5 FRED, 15 Yahoo daily, incl. 10 added for S5) and a new branch forecast-data;
  parts 1-3's fetch code is not changed.
- **W19 Version name** monitor-3.0.0 for part 4 (part 3 was monitor-2.0.0).
- **W20 Relation to TESTING_PROTOCOL 7.10 item 6** (M8). That item governs the analyst layers of the gm/ pods (WORKFLOW
  W3), none of which is built; part 4 does not implement, change or count against it. Part 4 borrows its two baselines
  and departs on: the test (t-test on cycle means of 4-week answers, not a weekly bootstrap with 13-week blocks), the
  checkpoints (26/39/52 cycles, not every 200 resolved forecasts) and model changes (cycles pooled across model ids,
  4.5 item 9; 7.10 item 6 says a model change starts a new record).
- **W21 Departures from plan 3.6** (adopted by the user) (M8): the checkpoint "200 resolved answers" is replaced by the
  looks of 4.8 item 7 (the control would reach 200 answers in about six cycles, far too few units for any test);
  scenarios cover 52 weeks instead of 12-18 months (W13). No result exists, so none of these is a rule change after a
  result; the monitor rule-change count stays 0.

## 4.20 Clarifications written with the code check and the dry cycle (2026-12-22; before any logged forecast, answer or outcome; no rule above changed)
Source: docs/research/monitor/part4/CHECK_PART4_CODE.md (3ef9b80, APPROVED WITH CORRECTIONS; texts of items 1-4 are the
check's own, pasted) and the dry cycle (run 51161347372, 2026-12-22: 40 events asked, 19 AI calls, all valid, init
tools and servers empty, model claude-opus-5-5, 513,841 tokens in and 72,336 out; rows on branch forecast-dry only,
status "dry", never deciding). Nothing of part 4 had been logged, scored or switched on when this was written, so
these are corrections before a result: the monitor rule-change count stays 0.
1. 4.7 (check M1, option A): "If today's trend reading cannot be computed at o because a value it reads is missing by
   the value rule of 4.6 item 1, today's sign is 'none', t = u, and the row is logged 'trend rate fell back: no reading
   at o'; the question line says 'today: no reading'." And 4.6 item 3: "C3_MOVE_EXTENDS: a market qualifies only if it
   has a value by the value rule on each of the 127 NYSE days to o. At live origins a series published with a lag of
   more than 5 days (the Fed's H.10 rates) cannot qualify; at past origins the store holds those values, so the usual
   rate of C3_MOVE_EXTENDS includes choices a live cycle cannot make (a limit, stated in 4.17)." Seen in the dry cycle:
   C1_USD_DOWN had no reading at o (the dollar index was a week old). The 5-day value rule is unchanged.
2. 4.7 (check M2): "History: month m counts by rule (a) alone; ALFRED's first-vintage dates are not used. Past origins
   at which a release came after its lag therefore count that month a few days early (a limit, stated in 4.17)." Live
   origins are unaffected (rule (b) = the month is in the store).
3. 4.6 item 3, after "m_0, m_h" (builder reading 3): "m_h is frozen at the cycle by rule (a) of 4.6 item 1 applied to
   o+h as projected by the NYSE holiday rules (rule (b) cannot be known at o). The answer resolves when month m_h is in
   the file; if it is still missing 8 weeks after the end day the answer is 'not scorable'. Past origins (4.7) use the
   same rule."
4. 4.12, after the table (builder reading 19): "forecasts_manifest.json on monitor-record holds the sha256 of every
   part-4 file as last written by the code. It is the one part-4 file that is rewritten (at every write). A part-4
   file that differs from it, is missing, or is not listed in it stops every step ('LEDGER CHANGED')."
5. Cocoa (found by the session lead when reading the dry cycle; confirmed by the recheck, 08c0347). The two events
   C5_COCOA_UP and C5_COCOA_TREND_GOES_ON are VOID from the start: never asked, never logged, never resolved; the series
   CC_F is not fetched, not stored and not shown on the sheet; no usual rate or trend rate of it is computed. Reason:
   cocoa is one of the 45 markets set aside for one later run of the strategy book (tools/bbgq/untouched_markets.csv);
   a usual rate, and above all the rate at which cocoa "keeps the direction of its last 13 weeks", would be a statistic
   of that market's history, which may not be computed before that run. In the dry cycle the cocoa file did not
   download, so neither event was asked and no cocoa rate was computed. events_v1.json keeps its sha256
   (44348ca3...816c); the two ids are listed in macro/forecasts/void.json with status "void from the start" and the
   code refuses to read CC_F. Scored events: 40 (card 5: four). No other series of events_v1.json, and no series the
   forecast code fetches, belongs to a set-aside market (copper and WTI are in the book). The sheet's board block repeats
   part 1's tiles as published; one of them, em_fx, averages five emerging currencies including the Indian rupee, which
   is on the set-aside list. Part 4 computes nothing from it beyond what part 1 publishes, and no event reads it; whether
   part 1 may keep the rupee in that tile is a question for part 1 and the B3 seal, not for part 4. The power check's
   ranges (4.8 item 8) were computed with 42; two fewer events of one card do not change any rule, and the first
   descriptive report (13 cycles) restates them. (Last sentences from "Scored events" on: the recheck's text, R3,
   pasted; the recheck confirmed the voiding as correct and required.)
6. First dates (4.6 item 2, dry-cycle report "LATER THAN REGISTERED" for ITB, IYT, XRT): a registered first date given
   as the first day of a month means that month; a file whose first observation lies in the registered month is as
   registered.
7. Builder readings 1, 2, 4-18, 20-22 of docs/research/monitor/part4/BUILD_PART4.md stand as the check ruled them
   (acceptable readings of the text above); 4.17's list of stand-ins names the CFTC line as "not held in any store".
8. Before switch-on (4.16): the code corrections M1-M3 and S1-S11 of the check, a recheck by the same independent
   checker, and the switch-on commit with switch_on_saturday = 2027-01-09 made before 2027-01-02 so that one weekly
   run exercises the live push paths a week before cycle 1 (check S10).
9. Added 2026-12-23 with the recheck of forecasts-1.1.0 and of this section (CHECK_PART4_CODE.md, RECHECK, 08c0347:
   APPROVED FOR THE SECOND DRY CYCLE AND SWITCH-ON, WITH CORRECTIONS; the texts in quotes are the recheck's, pasted;
   still before any logged forecast, answer or outcome, count 0):
   (R1) "4.17: the limit line reads 'Front-futures series (copper) jump on roll days; WTI spot is not a traded
   contract.' (cocoa is void, item 5)."
   (R2) "4.13: the monitor job also gets a first step 'Run start' that records the run's start time as the job output
   run_start (check S1); nothing else in the monitor job changes."
   (R4) "4.12: forecasts_ledger.csv carries one more column, trend_note, which states why the trend rate equals the
   usual rate when it does (item 1); it is written once, like every other column."
   (R5, needs code before the first read on 2027-01-09) "4.11 item 2: the read pack carries the board as the sheet
   shows it (12 group scores and tiles of classes A-B, as tokens); no other board figure."
   Before switch-on: a second dry cycle on the corrected code, read against the recheck's section 6.

## Plain summary
Every four weeks, six AI forecasters (one for each investor playbook, one with no playbook) will give the chance of about
40 market events (for example "the 10-year yield is higher in four weeks"); a script will score them when they come due
and compare them with plain base rates and with each other. The rules for that scoring are fixed here before any
forecast exists, and an independent check has corrected them: three questions whose answer is mostly visible in
today's data no longer count against the base rates; choices made on the day of the forecast are frozen; the AI is
shown to have no web or tools; the record continues if the AI model is replaced. On invented data, two years is enough
to tell, with a chance between about two in three and near certainty if the edge is fair-sized, whether the forecaster
without a playbook beats the base rates and whether the five playbooks together beat it. It is not enough to judge any
single playbook: one can at most be found to add nothing, at the last review after four years. Two points differ on
purpose from the plan the user approved: the review dates replace "every 200 answers", and the scenarios cover one year
rather than 12-18 months. The page will also show a few scenarios for the year ahead, a weekly record of the warning
situations, and a short monthly read whose every number comes from data. None of it moves any money or changes any
earlier rule.

## Corrections of the independent check, and where they are applied
| Item | What | Where in this draft |
|---|---|---|
| M1 | three level events out of comparison 1; CPI events not asked when the outcome month is on the sheet | 4.6 item 5; 4.8 item 2; 4.17; events_v1.json (field comparison1, notes) |
| M2 | release dates of monthly series; nothing not yet counting on the sheet | 4.4 item 3; 4.6 item 1; 4.16 step 4a; 4.15 truncation row; events_v1.json (CPI and jobless comparisons) |
| M3 | freeze what is decided at the origin | 4.6 item 3; 4.12 (frozen.json); events_v1.json (C3_MOVE_EXTENDS, C4_ROTATION_REVERSES notes) |
| M4 | prompt sentence; no date check | 4.5 items 3 and 7; 4.8 item 9; 4.19 W11 |
| M5 | no tools, no connectors, provably | 4.5 items 3 and 5; 4.15 new row; 4.16 steps 4d and 6 |
| M6 | families and labels: "shown" only for 1 and 3; single playbooks no label before 52, then "shown not to work" at 0.05/5; precedence | 4.8 items 5, 6, 8; 4.15 look rows; 4.17; 4.19 W9; POWER_PART4.md |
| M7 | model change: pool cycles across model ids (lead's ruling) | 4.5 item 9; 4.12 model_changes.csv; 4.15 model row; 4.17; 4.19 W20 |
| M8 | declarations W20, W21 | 4.0; 4.19 W20, W21; plain summary |
| M9 | monthly read in plan 3.6's order (nine blocks) | 4.11 items 2-5 |
| M10 | overlap statement; Newey-West lag 1 in every comparison | 4.8 items 3-4; 4.17; 4.19 W7; power_part4.py v2 |
| S1 | state readings for the four level events | 4.7; events_v1.json (trend_reading) |
| S2 | baselines clipped like the answers | 4.8 item 1; power_part4.py v2 |
| S3 | one skill number, cycle-weighted, interval centred on it | 4.8 item 4; power_part4.py v2 |
| S4 | power as a range incl. the check's models | 4.8 item 8; plain summary; POWER_PART4.md sections 3 and 6 |
| S5 | rotation on the 20 Macro Compass industry ETFs, top 5 vs bottom 5 (lead's ruling) | 4.6 item 2; 4.19 W16, W18; events_v1.json; EVENT_SOURCES.md |
| S6 | notes on C1_POLICY_LOWER and C2_SPX_DOWN4 | events_v1.json |
| S7 | control fairness stated | 4.17 |
| S8 | workflow: job condition, secrets per step, ledger check scope, weekly rows once, one commit per cycle, skipped row, "about 4 days" | 4.3 item 3; 4.5 item 10; 4.12 note; 4.13; 4.15 ledger row |
| S9 | public text: fixed subset of CLI output; free text never rendered; "not advice" line; scenario story only after checks | 4.8 item 9; 4.9 item 5; 4.12 (packs, public text) |
| S10 | scenario field "the assets it would hit" | 4.9 item 2; 4.19 W13 |
| S11 | exact card cut | 4.5 item 2; 4.19 W6 |
| S12 | 2.16 wording | 4.10 item 6; 4.19 W14 |
| S13 | (not used in the check) | - |
| S14 | situations named; S17's quarterly state | 4.10 item 3; 4.19 W14 |
| S15 | token expiry | 4.17 |
| S16 | expected cost | 4.14 |
| S17 | sheet arithmetic | covered by M1's sentence in 4.17 |

Nothing in these corrections changes a registered rule of parts 1-3; the monitor rule-change count stays 0.
