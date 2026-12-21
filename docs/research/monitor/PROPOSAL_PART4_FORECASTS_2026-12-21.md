# Proposal for MONITOR_PROTOCOL part 4: scored forecasts, scenarios, situation ledger, monthly read

Proposed 2026-12-21 by the session lead (who proposes and does not approve). Basis: plan v1.1 sections 3.6-3.8
(adopted by the user 2026-12-06, addition C), ROBUSTNESS_UPGRADE_DRAFT B2, MONITOR_PROTOCOL 2.16 (registered, not
built). The user's go for the build: 2026-12-20. Nothing here is registered until part 4 is written into
MONITOR_PROTOCOL.md after an independent check; no code and no forecast exists. Part 4 adds a LIVE-ONLY record. It
changes no rule of parts 1-3: no view, situation, move, portfolio or book ever reads it. Monitor rule-change count
stays 0.

## A. What is built (four pieces)

1. **Forecast ledger (judgement, scored).** Six AI analysts answer a frozen list of questions as probabilities:
   one analyst per investor playbook card (policy and liquidity; regime and debt cycle; relative value and risk;
   flows and volatility; commodity balances) and one CONTROL analyst with no playbook. Logged before the outcome
   period starts, scored by script when due.
2. **Scenario box** (plan 3.6, addition C): 2-3 scenarios for the next 12 months with probabilities, each written as
   a set of scorable events so a script can resolve it. Shown apart, labelled "judgement, scored live, no history".
3. **Situation ledger** exactly as registered in 2.16 (weekly states, stated odds, Brier against the usual rate,
   behaving-as-expected state). Build only; no new rule.
4. **Monthly read**: a short written page in the fixed order of plan 3.6, extended by one block for the views of
   part 3 (where the views lean, where they disagree). Every number filled from data by tokens; the text may add no
   call and no claim without an indicator behind it; script check, then a separate AI check; on any failure the page
   shows the script's plain sentences.

## B. Forecast design (lead's choices, for the writer and the checker to tighten)

- **Questions.** Source: section 5 of the five cards (50 questions). SCORED set = the questions a script can resolve
  from free series the weekly fetch already holds, each rewritten as one or more yes/no events with the series id,
  the comparison and the horizon stated exactly. Questions that need judgement to score (policy brake, fat pitch,
  named scenarios) are LOGGED ONLY and never enter a deciding score. The list, its event definitions and the series
  are frozen in a data file with a sha256 before the first cycle; a change starts a new record.
- **Who answers what.** Each playbook analyst answers its own card's scored events; the control answers every
  scored event. A playbook is compared with the control on the playbook's own events only.
- **Clock.** A cycle every 28 days, run with the Saturday monitor run. Origin = the last close before the run
  (normally Friday). Horizons 4, 13 and 52 weeks from the origin, by trading-day count. First cycle: the first
  Saturday run after the switch-on (target 2027-01-09). A cycle that cannot run within 3 days of its Saturday is
  skipped and logged as skipped; nothing is back-filled.
- **What an analyst receives.** One data sheet, the same for all, built by script from the board and prices as of
  the origin, with a fingerprint; its playbook card (the control: none); the events. No repository, no tools, no
  web, a clean folder. Three independent runs per analyst per cycle; the logged probability is their mean; the three
  are kept. Opus at effort high; the model id is logged and a model change starts a new record. No Fable.
- **Baselines.** (i) usual rate: the event's frequency in history as known at the origin; (ii) trend continuation:
  the event's frequency in history given the sign of the trailing 12-month move. Both by script, point in time.
- **Scores.** Brier score per event; skill against each baseline. Deciding comparisons, fixed now: (1) control
  against the usual rate; (2) each playbook analyst against the control on its own events (five comparisons);
  (3) the five playbook analysts pooled against the control. Overlapping horizons and same-date events are
  dependent: intervals by block bootstrap over cycles. Three-way labels (shown / undecided / shown not to work)
  with a correction for the seven comparisons.
- **Power check first** (invented forecasts with the planned event count, horizons and dependence): how many cycles
  until a real edge of a stated size can be told from none; it sets the first checkpoint and the review rhythm. If
  no verdict is reachable within two years at this size, the ledger runs as a record only and the page says so.
- **Scenarios.** Written once per cycle by a seventh run that sees the data sheet and the six analysts' mean
  probabilities, not their text. Each scenario = a named set of scored 52-week events with a joint probability, what
  prices assume against it (from the priced-in indicators of the board), and what would prove it wrong. Resolved by
  script at 52 weeks; scored against the product of the usual rates. Reported, never deciding.
- **Guards.** Probabilities clipped to 0.02-0.98; an unparseable or missing answer is logged as missing and scored
  as the usual rate for that event (so silence cannot help); a run that mentions a date after the origin, or data
  not on the sheet, is discarded and re-run once.

## C. Monthly read

- Runs with the first Saturday run on or after the 5th. Inputs: the board, the views' live month (part 3), the
  situation states, the newest forecast cycle. Fixed order: (1) where the views lean and where they split;
  (2) situations that are on, and close to switching on; (3) what changed since last month; (4) the scenario box;
  (5) the scoreboard so far (views, situations, forecasts), losses shown; (6) what would change the picture.
- Plain words, no jargon. The statement that no view and no situation is proven stays on the page until a
  registered review changes it.

## D. Where it lives

- Ledger branch monitor-record (append-only): forecasts_ledger.csv, forecast_packs/<cycle>/ (data sheet, events,
  raw answers, model id), situations_ledger.csv, reads/<month>.md.
- Site: the home page gets the monthly read; a "Forecasts" page with the scenario box and the scoreboard.
- Workflow: steps added to monitor_week.yml (the AI steps use the repository's Claude Code token, as
  claude-check.yml does), each failing soft: the board, the views ledger and the site never wait for an AI step.

## E. Order of work

(1) writer: part 4 text with exact definitions, the frozen event file, the power check on invented data;
(2) independent check of the registration; (3) builder; (4) independent code check; (5) a dry cycle that logs
nothing; (6) switch on; first logged cycle and first monthly read in January 2027.

## F. Known limits to state on the page

- The model has read a great deal about markets up to its training date; a good score may measure the model, which
  is why the control exists. Scores before the first checkpoint mean nothing.
- Forecasts sharing a date are not independent; one surprise month moves many answers together.
- The cards were written in November 2026 by an AI reading transcripts; the playbook analysts test those cards,
  not the investors.
