# Part 4. Scored forecasts, scenario box, situation ledger, monthly read (DRAFT for the independent check)

> **Status: DRAFT, 2026-12-21. Not registered.** Written by an Opus writer agent from the session lead's proposal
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
- File `macro/forecasts/events_v1.json`. At the writer's commit its sha256 is
  `bf0839b90538480cc42186e353c6447d57dd95d3b1cfa3cf9cb232aefc5c6ec4`. If the check changes the file, the new sha256 is
  written here before insertion; from insertion on the file is frozen. Every ledger row carries the sha256 the code
  checked; the code stops ("EVENTS DIFFER") if the file differs.
- Contents: 42 **scored** events (card 1: 9, card 2: 9, card 3: 6, card 4: 13, card 5: 7; two events serve two cards:
  C1_POLICY_LOWER for cards 1 and 3, C1_COPPER_UP for cards 1 and 5) and 27 **logged-only** questions with the reason
  each cannot be scored by script (card 1: 5, card 2: 4, card 3: 4, card 4: 4, card 5: 10). For each scored event: id,
  card and question, plain sentence, series, the exact comparison, horizons, who answers it, the trend reading of 4.7,
  and what the data sheet shows for it.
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
   and the following Tuesday 23:59 (3 days), whose job "monitor" pushed this week's raw store, and in which the cycle is
   not yet logged. No run in that window -> the cycle is **skipped** (a row in forecasts_cycles.csv with the reason);
   nothing is back-filled.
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
   card file at the registered sha256, without the independent-check appendix), the data sheet (sheet.md), and the
   question list. The control's text differs from a playbook analyst's only by the missing playbook block and its own
   question list. Card files and their sha256 at this draft: CARD_1.4_policy_liquidity.md 6006f901..09ac,
   _regime_debt_cycle.md d854d135..a8bb, _relative_value_risk.md 98c26278..10ab, _flows_volatility.md 14af352b..dd66,
   _commodity_balances.md a886c628..6362 (full values in the cards' git history; the code stops if a card differs).
3. **Prompt skeleton** (words fixed; {..} filled by script):

   ```
   === TASK ===
   You are a market forecaster. It is the close of trading on {o} (New York). You have no tools, no internet and no
   information except what is written below. Do not use or mention any event, price or date after {o}, except the
   due dates written below.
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
   file is visible): `claude -p "Answer the task given on standard input." --model claude-opus-5-5 --effort high
   --output-format json --disallowedTools "<every built-in tool>" < pack.txt`, Claude Code at a pinned version (logged).
   The exact tool list and the pinned version are written with the code and checked by the code check.
4. **Three runs** per analyst per cycle, independent (no run sees another).
5. **A valid run**: the CLI's JSON result reports one turn and no tool use; the reply parses as the object above; at
   least 80% of the asked (question, horizon) items carry a number from 0 to 1; and it passes the date check (item 7).
6. **Clipping and the logged number.** Each run's p is clipped to [0.02, 0.98]. Inside a valid run, an asked item with
   no number, a non-number or a number outside 0-1 is **replaced by the usual rate** of that item (so silence cannot
   help); the count of replacements is logged. The logged probability = the mean of the valid runs' clipped numbers.
7. **Discard rule.** A run is discarded and re-run once if it is not valid. The date check: every date written in the
   reply (forms YYYY-MM-DD, "15 January 2027", "January 15, 2027", "Jan 2027", "2027-01") that is later than o and is not
   one of the dates the sheet or the question list names is a failure. "Data not on the sheet" is read as tool use
   (the only way such data could reach a run; item 5); a reply that cites numbers absent from the sheet is not checked by
   script (a known limit, 4.17).
8. **Record per analyst and cycle**: exists if at least 2 of the 3 runs are valid after the re-runs (the mean is then over
   2 or 3, logged). Otherwise the analyst is **missing** for the cycle: its rows are logged with status missing and none
   of its items enters a comparison (a technical failure cannot know the outcome, so leaving it out does not favour
   anyone; item 6 covers silence inside a valid run).
9. **Model.** Opus at effort high, model id pinned as above. The model id of every run = the key of the CLI result's
   model-usage record; a run whose main model is not the pinned id is discarded and the AI step of that cycle stops
   (4.15: model change). No Fable model is used anywhere in part 4.
10. **Secrets.** The AI steps receive CLAUDE_CODE_OAUTH_TOKEN only; FRED_API_KEY, SEC_USER_AGENT and any other secret are
   not in their environment. No secret or key ever enters a prompt, a pack or a ledger file.

## 4.6 Resolving an event
1. **Value of a series on a date d** = its last observation dated on or before d, if no older than 5 calendar days
   (daily series) or 8 (weekly: WALCL, WTREGEN); otherwise missing on d. Monthly series follow the event's own release
   rule (CPI: month m counts from the last day of m + 15 calendar days; unemployment: + 7; GS10 and GS2 monthly
   averages: month m counts once the file holds it). Total returns (TR) and price ratios read both dates from one
   download of the file (adjusted closes are rescaled at each dividend).
2. **Fetch.** Series held by monitor-data are read from it. The others are fetched each Saturday by the forecast step
   into its own branch **forecast-data** (restored at the start, refreshed, force-pushed like monitor-data; the same
   guard as macro/monitor/fetch.py: a download with fewer rows, a later start or an earlier end does not replace the
   stored file). Fetch functions: the existing FRED and Yahoo daily helpers (macro/fetch.py, macro/fetch_research.py).
   New series (10): FRED DEXUSEU, DEXJPUS, T5YIFR, DFEDTARU, DFEDTAR; Yahoo daily ITB, IYT, XRT, HG=F, CC=F. Refetched
   from the same lists the views step already fetches (macro/monitor/situations/inputs.py): Yahoo daily SPY, SHY, IEF,
   TLT, GLD, EFA, IWM, HYG, KBE, EEM and the nine sector funds; FRED DGS2, DCOILWTICO. The first fetch of the dry cycle
   prints every file's first and last date; a first date later than EVENT_SOURCES.md says is reported before switch-on.
3. **Due.** An answer is due on its window's end day (o+20, o+63, o+252, X, X+5, J, XM+1, or the release date of the
   counting month). It **resolves** at the first weekly run at which every series it reads holds an observation dated on
   or after the end day (monthly events: the counting month is in the file). Its outcome (1 = the event happened, 0 =
   not) is computed by script from the comparison in events_v1.json and appended once to forecast_outcomes.csv with the
   values and dates used; it is never recomputed.
4. **Not scorable.** An answer still unresolved 8 weeks after its end day, or whose comparison cannot be computed
   (missing value on a needed date, fewer than 5 qualifying markets for C3_MOVE_EXTENDS), is appended as "not
   scorable" with the reason; it is left out of every score, and counted on the page.
5. **Monthly-release events** (C1_CORE_CPI_UP and C2_CORE_CPI_GE3 at a horizon where the counting month m_h equals m_0):
   C1_CORE_CPI_UP is not asked at that horizon (known at o from the release rule); C2_CORE_CPI_GE3 is asked.
6. **Void.** An event found mis-defined after the first logged cycle is voided for every cycle, whatever its outcomes
   (4.15); its rows stay; it never enters a score again.

## 4.7 Baselines (both computed by script, as known at o)
- **Past origins** of an event and horizon: every NYSE day s from the later of 1990-01-02 and the first day at which
  every input of the event and its look-backs exist, whose window had ended by o (its end day on or before o), for
  which the event's outcome can be computed from the store as truncated at o; for the seasonal events of card 4 only
  days s from 1 October to 14 January. Outcomes at past origins use the same code as live resolution (4.6).
- **Usual rate** u = share of past origins at which the event happened.
- **Trend-conditional rate** t = the same share among past origins whose trend reading (events_v1.json, field
  trend_reading; a zero reading counts as "up") has today's sign.
- **Minimum history**: at least 1,260 past origins (about 5 years of NYSE days) for u, and at least 500 in today's sign
  group for t; with fewer than 500, t = u (logged "trend rate fell back"). An item whose u has fewer than 1,260 past
  origins is asked and logged but enters no comparison (logged "no baseline"). The writer's count (EVENT_SOURCES.md) is
  that every event meets 1,260 at the first cycle if the new files start as their copies say.
- Both rates go on the sheet (4.4) and into every ledger row. They are yardsticks, not forecasts anyone made.

## 4.8 Scores, the seven deciding comparisons, labels and checkpoints
1. **Brier score** of an answer = (p - y)^2, y = 1 if the event happened, else 0. **Brier skill** of A against a
   comparator B over a set of answers = 1 - (mean Brier of A) / (mean Brier of B).
2. **The seven deciding comparisons** (fixed now): (1) control against the baselines, on every scored event;
   (2a-2e) each playbook analyst against the control, on its own card's events; (3) the five playbook analysts pooled
   against the control, on all their events (an event answered by two playbooks counts once per playbook). A pair
   enters only if both sides have a record for that cycle (4.5 item 8), the cycle is on time (4.3 item 5), the answer
   resolved (not "not scorable", not void) and its baselines exist (4.7).
3. **Deciding answers = 4-week windows only**: the 4-week horizon and card 4's windows "to X" and "X to X+5". Windows of
   different cycles do not overlap, so each cycle is an independent unit. 13-week, 52-week and the other own-window
   answers (to J, J to XM+1, month M+3, the 13-week-only events) are scored and shown with the same statistics, marked
   "windows overlap; not deciding". (Reason: POWER_PART4.md section 2. With overlapping windows or with the block
   bootstrap the proposal named, false "shown" ran at 0.11-0.35 over three looks on invented data, against 0.049 for
   this rule.)
4. **Test.** For a comparison: d_c = mean over its deciding answers of cycle c of (Brier of B - Brier of A); cycles with
   no such answer are left out; N = number of cycles used. One-sided t-test of mean d_c > 0 with a Newey-West variance
   (Bartlett weights, lag 1 cycle, for the "X to X+5" windows that can cross into the next cycle) and N - 1 degrees of
   freedom. 90% interval of the skill = (mean d -/+ t(0.95, N-1) x se) / (mean Brier of B over the same answers).
   Comparison 1 is run twice, B = usual rate and B = trend-conditional rate; its p = the larger of the two.
5. **Multiple comparisons.** Holm over the seven p-values at each look, at level 0.05 / 3 (three deciding looks, item 7).
6. **Labels** (three-way reading of TESTING_PROTOCOL 7.14 item 3, adapted to Brier skill):
   - **shown**: Holm-adjusted p below 0.05 / 3 AND the lower end of the 90% interval of the skill above 0 (comparison 1:
     against both baselines);
   - **shown not to work**: the upper end of the 90% interval of the skill below **0.02**, the smallest useful edge
     (convention); comparison 1: against either baseline;
   - **undecided**: otherwise. "Too little data" (printed instead of a label) when N < 13.
   - The size that matters is a Brier skill of **0.05** (convention).
7. **Checkpoints (from the power check, POWER_PART4.md).** Deciding looks after **26, 39 and 52 cycles** (with cycle 1
   on 2027-01-09 and nothing skipped: the Saturdays 2028-12-09, 2029-12-08, 2030-12-07; each look is read once every
   4-week answer of its cycles has resolved or is "not scorable", normally 4 to 6 weeks later). A descriptive report (no
   labels) after 13 cycles and with every look. The labels of the 52-cycle look stand until a registered review; cycles
   after 52 go on being logged and shown, with no further label under this registration.
8. **What the power check says, and the record-only rule.** On invented forecasts (assumptions in POWER_PART4.md),
   with this test: false "shown" for any of the seven at any of the three looks 0.049; at a true skill of 0.05 the
   chance of "shown" at 26 / 39 / 52 cycles is 0.51 / 0.76 / 0.91 for comparison 1, 0.55 / 0.79 / 0.91 for the pooled
   comparison, and 0.08-0.14 / 0.14-0.24 / 0.21-0.35 for a single playbook (0.23-0.37 / 0.41-0.59 / 0.58-0.77 at 0.10).
   So a verdict within two years is about an even chance for comparisons 1 and 3 at the size that matters and is NOT
   reachable for any single playbook. Following the proposal and the robustness draft C3 (no deciding label below an
   even chance at the size that matters), **comparisons 2a-2e run as a record only**: they stay in the Holm family, are
   shown with their skill, interval and p, may read "shown not to work" (its own interval decides; chance at most 0.01 if
   the true skill is 0.05) or "undecided", and never read "shown" under this registration. The page says: "One
   playbook cannot be judged on its own within the time this record runs; only the five together can."
9. **Printed with every report** (never deciding): per event, Brier of every analyst and of both baselines; calibration
   table (answers in tenths of probability against the share that happened); the spread of the three runs; answers
   replaced by the usual rate; with-trend and against-trend answers tallied apart (card 1 asks for it); card 4's
   rotation answers for June to August apart; the crowd tags of card 4 Q10 tallied; every logged-only answer listed.

## 4.9 Scenario box
1. **Run.** Once per cycle, after the six analysts, one Opus run (effort high; one re-run if not valid) that sees the
   data sheet and a table of the six analysts' logged mean probabilities for every event and horizon of the cycle (not
   their text, not the cards).
2. **Form.** 2 or 3 scenarios for the next 52 weeks. Each: a name (at most 8 words); a story (at most 60 words, plain
   words); a set of 2 to 5 **component outcomes**, each = an event of events_v1.json asked this cycle at 52 weeks with the
   outcome it requires (yes or no); a joint probability p_s (clipped to 0.02-0.98); "what prices assume against it" =
   1-3 ids of class A or B tiles of the board's "Priced in" group with one sentence each; "what would prove it wrong"
   (at most 40 words). Script checks: every id exists on the sheet, the components are 52-week events of this cycle,
   no two scenarios have the same components, word limits; a failed check = not valid.
3. **Resolution.** A scenario happened if every component resolved with the stated outcome; if any component is "not
   scorable" or void, the scenario is not scorable. Resolved at 52 weeks with its components.
4. **Comparator.** The product of the components' usual rates (u for "yes", 1 - u for "no"), as stated by the proposal.
   Printed beside it (never deciding): the as-of share of past origins at which the whole combination happened, and the
   product of the control's logged probabilities.
5. **Reported, never deciding.** Brier of p_s against both. Shown on the "Forecasts" page apart from everything tested,
   under the words "judgement, scored live, no history".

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
   a year, so 200 scored main-claim odds would take over a century. The situation ledger is therefore a record only,
   and the page says so.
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
   and labels when a look has been read), what changed since the last read, and for each block 1-4 plain sentences
   written by script (the fallback). Every number, date and percent in the pack has a token name.
3. **Fixed order** (six blocks; headings set by script): (1) where the views lean and where they split; (2) situations
   that are on, and close to switching on (close = OFF with every leg scored and at least 55); (3) what changed since
   last month; (4) the scenario box; (5) the scoreboard so far: views, situations, forecasts, with every item that is
   behind shown; (6) what would change the picture (the legs that would switch a situation on or off; the views
   nearest to changing E1's lean).
4. **Writer.** One Opus run (effort high, no tools, clean folder as 4.5) given the pack and this rule: write each block in
   plain words, 30-150 words, every number as a token {{name}} from the pack, no call (no advice to buy, sell, hold or
   change anything), no claim without a pack item behind it.
5. **Script check** (all must pass): no digit outside a token; every token exists in the pack; six blocks in order with
   the fixed headings; word limits; none of these words: buy, sell, should, must, will, guarantee, certain, bullish,
   bearish, hawkish, dovish, regime, alpha, Sharpe, Brier, drawdown, risk-on, risk-off, basis point, skew, convexity,
   tailwind, headwind; every scoreboard row marked "behind" in the pack appears in block 5 by its token; block 5 ends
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
| situations_ledger.csv | Saturday x situation x version | week, board_month, board_sha256, situation, version, state, switch_on, counted, main_target, horizon_months, H, E, u, odds, scored (y/n), behaving, behaving_move_sd |
| situations_odds_other.csv | Saturday x situation x other cell | week, situation, target, horizon_months, H, E, u, odds |
| board_ledger.csv | Saturday x tile (class A, B, C) | week, board_sha256, tile, class, value, score, fifth, data_month |
| monitor_portfolio_ledger.csv | Saturday | week, moves_active, weight_us_stocks, weight_tsy_7_10, note |
| forecast_packs/<cycle>/ | cycle | sheet.json, sheet.md, prompts/<analyst>.txt, raw/<analyst>_run<k>[_rerun].json (the CLI's whole JSON output), scenario raw, events_v1.json sha256 |
| reads/YYYY-MM.md, .json | month | 4.11 item 8 |
| checkpoints/<N>.md, .json | report or look | 4.8: every statistic, label, N, answers used, and the running count of rule changes |

A data error found later is corrected only by a new row with status "restated" pointing at the old one, after a referee
agrees (2.18); the old row stays.

## 4.13 Workflow and the soft-fail rule
- A second job **forecasts** in .github/workflows/monitor_week.yml, after the job "monitor": `needs: monitor`, runs only
  if the monitor job reported that it pushed this week's raw store (a job output set at the end of the step "Save raw
  store to branch monitor-data"), `continue-on-error: true`, `timeout-minutes: 240`. The monitor job is otherwise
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
  (the plan's estimate was 0.3-0.5 million tokens a cycle).
- No other Claude call in any workflow belongs to part 4.

## 4.15 Every outcome and its written consequence
| Step | Outcome | Consequence |
|---|---|---|
| Clock | no run in a cycle's window (schedule late, workflow failed, monitor store not pushed) | cycle skipped, logged with the reason; never back-filled; the looks move to the N-th logged cycle |
| Clock | the ^GSPC file's last date is more than 4 days before the run | the cycle waits for a later run in its window; skipped if none |
| Clock | the cycle's rows reach monitor-record after the next open | late = yes: scored and shown, never in a deciding comparison or label |
| AI | CLAUDE_CODE_OAUTH_TOKEN missing, expired or refused, or the usage limit refuses runs | no analyst has 2 valid runs: the cycle is logged "skipped: AI step failed" (if no later run in the window succeeds); the monthly read uses the script's sentences; status says why |
| AI | one analyst has fewer than 2 valid runs | that analyst is missing for the cycle (4.5 item 8); the others are logged |
| AI | a run's main model is not the pinned id, or the pinned id is refused | the AI step stops for that cycle (skipped); a model change starts a new record: the lead registers the new id in a short entry (no rule change: this consequence is registered here); all comparisons restart at zero for the new id; the old record stays shown with its own counts |
| AI | the cost guard stops runs | as missing analysts or a skipped cycle; reported |
| Data | a series of an event stops (no new observation for 30 days) | the event is not asked in new cycles while dark ("source stopped since <date>"); open answers wait up to 8 weeks past their end, then "not scorable"; it is asked again when the series resumes; a replacement series is a new event (events_v2, 4.2) |
| Data | a new file starts later than EVENT_SOURCES.md says | reported at the dry cycle; if an event then has fewer than 1,260 past origins it is asked and logged as "no baseline" (4.7) |
| Data | an answer cannot be resolved within 8 weeks of its end day | "not scorable", counted on the page |
| Events | an event is found mis-defined after the first logged cycle (its comparison cannot be computed as written, or reads a wrong series) | a referee agent confirms it; the event is void for every cycle whatever its outcomes; rows stay; a corrected event enters only as a new id in events_v2.json; monitor rule-change count +1 (2.18) |
| Scoring | fewer than 13 cycles usable at a report | "too little data"; no label |
| Look | comparison 1 or 3 shown | shown with the label, the skill and the interval; the words "the forecaster beat the base rates over N cycles; this is not a trading rule" |
| Look | comparison 1 or 3 undecided | shown so; the record continues |
| Look | comparison 1 or 3 shown not to work | shown first in the forecast block; the record continues to the next look; after 52 cycles the label stands |
| Look | a single playbook shown not to work | shown with "this playbook added nothing measurable to the same model without it" |
| Look | a single playbook's p clears Holm | printed with the words "record only: not a verdict (4.8 item 8)"; no label |
| Look | the pooled playbooks shown against the control | shown: "the playbooks together added something to the same model without them"; no playbook is singled out |
| Look | the pooled playbooks not shown / shown not to work | shown so; the control's own result is shown beside |
| Look | the control is shown not to work but a playbook beats the control | both shown; no reading that the playbook works (record only) |
| Scenarios | any result | reported only (4.9) |
| Situations | any result, incl. the 200-odds checkpoint never reached | reported only; no move changes (2.12 and the January review stay as registered) |
| Monthly read | writer, script check or AI check fails | the script's plain sentences (4.11 item 7) |
| Ledger | a push to monitor-record fails twice | that step's rows are not written this week; for a cycle: late or skipped by 4.3; the artifact is kept |
| Ledger | a ledger file differs from what the code expects (rows changed or missing) | every step stops and status says "LEDGER CHANGED"; nothing is appended until a referee has looked |
| Events file | its sha256 differs from 4.2 | every step stops ("EVENTS DIFFER") |
| Truncation test | the sheet at a cut date differs from the sheet of the full store cut there | no cycle runs until fixed (code check) |
| Any | a result would need a rule not written here | nothing is decided; the lead writes the gap up for a referee (2.18) |

## 4.16 Order of work, code and checks
1. This draft (writer).
2. Independent check of the draft and of events_v1.json (a separate agent): every event against its card question, every
   series and first date, the clock, the test and the labels against POWER_PART4.md, outcomes without a consequence.
   Corrections are written in before insertion.
3. The lead inserts part 4 into MONITOR_PROTOCOL.md, writes macro/CHANGES.md (monitor-3.0.0) and the TRIAL_LOG entries
   (T09 forecast ledger, one row per comparison and look; T10 scenario box; T11 situation ledger; T12 monthly read), and
   pins the sha256 of events_v1.json.
4. Builder (Opus): new files only, under macro/forecasts/ (fetch, sheet, prompts, runner, resolve, score, scenario,
   situations ledger, read) and tests/forecasts_smoke.py, added to tests/run_tests.py: (a) truncation: the sheet built
   at 8 cut dates from the full store equals the sheet built from the store cut there; (b) every event's comparison on
   small synthetic series with hand-worked outcomes; (c) the clock (cycle grid, window, origin, late rule) on fixed
   dates incl. a holiday week; (d) the parser, clipping, replacement, discard and date check on prepared replies;
   (e) the test of 4.8 on invented answers with known skill (planted skill found, none not found); (f) the ledger is
   append-only (a changed row stops the code); (g) the monthly read's script check on prepared texts. The workflow job
   of 4.13 and its draft copy.
5. Independent code check (a separate agent).
6. Dry cycle (dispatch with forecast_dry = true): logs nothing; prints the first and last date of every file, every
   usual and trend rate with its count of past origins, one full set of prompts and replies, tokens and minutes.
7. Switch on (the lead; forecast_dry off). Cycle 1 = the first grid Saturday after switch-on (target 2027-01-09); the
   first monthly read in the same run.
No user decision is needed for steps 1-7 (the user's go of 2026-12-20). The user's yes is needed for any later change
that alters a label rule, the event list after the first cycle, or the size that matters.

## 4.17 Known limits (stated on the Forecasts page)
- The model has read a great deal about markets up to its training date; a good score may measure the model, which is
  why the control exists. Scores before the first look mean nothing.
- Answers of one cycle share one surprise: a single month can move many answers together. The deciding test treats the
  cycle, not the answer, as the unit.
- Only 4-week answers decide; 13- and 52-week answers are shown but cannot be judged with the cycles this record will
  have.
- One playbook cannot be judged on its own in the time this record runs (4.8 item 8).
- The cards were written in November 2026 by an AI reading transcripts; the playbook analysts test those cards, not
  the investors. Several card questions are scored on free stand-ins (EFA for "the panel's non-US stock indexes",
  continuous front futures for LSEG contracts, NSA core CPI for CPILFESL, the nine original sector funds for the Macro
  Compass industries); 27 card questions are logged only.
- Usual rates come from 1990 on (later for newer series) and carry the history of those years; they are not neutral.
- Front-futures series (copper, cocoa) jump on roll days; WTI spot is not a traded contract.
- The date check cannot catch a run that cites a number not on the sheet; with no tools the run cannot obtain one.
- The situation ledger's 200-odds checkpoint will not be reached in any useful time (4.10 item 6).
- The user's subscription token runs the AI steps; its usage limits are shared with the user's own use, so cycles can
  be skipped for that reason.

## 4.18 What is not in part 4
- No move, no portfolio, no weight of any view, no change to E1, the views ledger, the situations, their labels, the
  monitor portfolio or the Global Macro Book; nothing in gm/ or tools/gm_live/ reads or writes these files.
- No history test of any analyst, scenario or read (the model's training makes any replay meaningless).
- No Fable model; no web or tool use by any analyst.
- No licensed value (LSEG, Bloomberg, WRDS) in any sheet, prompt or ledger.
- Monitor rule-change count stays 0.

## 4.19 Choices made by the writer (for the checker to rule on)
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
- **W6 What the playbook analyst gets:** sections 2-4 of its card (the brief's hint). Left out: section 1 (verdict),
  5 (the questions: given separately), 6 (process rules), 7 (the investors' own open forecasts: they would anchor the
  answers), 8-13 (wrong-if, dating, diagnostics, dropped ideas, numbers, self-check) and the check appendix.
- **W7 The test (departure from the proposal).** The proposal names a paired block bootstrap over cycles with all
  horizons. On invented data that rule says "shown" about four times too often at these sample sizes (POWER_PART4.md
  section 2). Chosen: 4-week answers decide, t-test on cycle means, Holm at 0.05 / 3 per look, three looks.
- **W8 Comparison 1 against both baselines.** TESTING_PROTOCOL 7.10 item 6 asks for skill against both the base rate
  and trend continuation; the proposal's comparison (1) names the usual rate. Chosen: "shown" needs both (p = the larger
  of the two); "shown not to work" needs either.
- **W9 Record-only playbook comparisons** (4.8 item 8): may read "shown not to work", never "shown". Alternative for the
  checker: no label at all for them (C3's literal words), or Holm over comparisons 1 and 3 only (more power for those
  two; the proposal fixed seven).
- **W10 Missing analyst vs missing answer.** A missing answer inside a valid run is scored as the usual rate (the
  proposal); an analyst with fewer than 2 valid runs in a cycle is left out of that cycle's pairs (a technical failure
  cannot know the outcome).
- **W11 "Data not on the sheet"** is enforced as "no tool use" plus the date check; numbers in the free text are not
  checked by script.
- **W12 Logged-only questions** are asked of their own card's analyst as free answers and stored; the control does not
  get them.
- **W13 Scenario horizon** 52 weeks (the proposal), not the plan's "12-18 months"; components must be 52-week events.
- **W14 Situation ledger additions** (4.10): live switch-on = after the replay's last month (2026-11); other cells logged
  but not scored; class L tiles never written to the public ledger; behaving state from daily data with sd from the 756
  NYSE days before the switch-on.
- **W15 Monthly read "close to switching on"** = OFF with every leg scored and at least 55 (2.4's switch-off bar).
- **W16 Card 4 rotation** uses the nine original sector funds, top four against bottom four, as the stand-in for "the
  five best and five worst industry ETFs" (the Macro Compass industry ETFs are not held as daily files).
- **W17 Card 5 Q5** uses the card's plain words (unemployment against its 12-month low, first release), not the 3-month
  Sahm form of the board.
- **W18 New series**: 10 new free series (5 FRED, 5 Yahoo) and a new branch forecast-data; parts 1-3's fetch code is not
  changed.
- **W19 Version name** monitor-3.0.0 for part 4 (part 3 was monitor-2.0.0).

## Plain summary
Every four weeks, six AI forecasters (one for each investor playbook, one with no playbook) will give the chance of about
40 market events (for example "the 10-year yield is higher in four weeks"); a script will score them when they come due
and compare them with plain base rates and with each other. The rules for that scoring are fixed here before any
forecast exists. On invented data, two years is enough to tell, about half the time, whether the forecaster without a
playbook beats the base rates by a fair margin and whether the five playbooks together beat it; it is not enough to
judge any single playbook, so those are kept as a record only. The page will also show a few scenarios for the year
ahead, a weekly record of the warning situations, and a short monthly read whose every number comes from data. None of
it moves any money or changes any earlier rule.
