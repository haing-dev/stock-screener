# Independent check of the draft registration of MONITOR_PROTOCOL part 4 (CHECK_PART4_REGISTRATION)

Checker: a separate Opus agent (did not propose or write part 4), 2026-12-21. Checked: PART4_DRAFT.md (4.0-4.19, W1-W19),
POWER_PART4.md, EVENT_SOURCES.md, macro/forecasts/events_v1.json (sha256 verified:
`bf0839b90538480cc42186e353c6447d57dd95d3b1cfa3cf9cb232aefc5c6ec4`), tools/forecast_power/power_part4.py and out/, the
proposal, MONITOR_PROTOCOL parts 1-3 (1.3, 2.4, 2.11, 2.12, 2.16-2.18, 3.13), plan v1.1 (3.6-3.8, 6), the five cards
(section 5; card sha256 prefixes in 4.5 item 2 match the files), docs/research/forecasts/SCORING_RULES.md,
TESTING_PROTOCOL 7.10 item 6 and 7.14, .github/workflows/monitor_week.yml and claude-check.yml, branch listings of
monitor-data, situations-data and monitor-record, macro/views/live.py, macro/monitor/board.py (netliq units),
macro/registry.py (Compass industry ETFs). Nothing was edited except this file and the checker's scripts.

What the checker computed, and on what (all reproducible, outputs committed):
- `tools/forecast_power/check/check_power_part4.py` (own simulation, own seed 7772026, written without reusing the
  writer's code; another forecaster model; usual and trend rates estimated from a simulated history; a trend baseline with
  its own skill; 7.5% of a cycle's common shock leaking into the next cycle; optional clustering of the forecasters' views)
  -> `out/check_power_part4.txt`, `out/check_power_part4_clustered.txt` (1,500 invented worlds per row);
  `nw_final_look.py` -> `out/nw_final_look.txt`. INVENTED data only.
- `calendar_check.py` -> `out/calendar_check.txt`: NYSE calendar 2027-2031 (rule-based holidays), overlap of successive
  cycles' 4-week, "to X" and "X to X+5" windows. No market data.
- `baserates.py`, `staterates.py` -> `out/baserates.txt`, `out/staterates.txt`: HISTORICAL base rates (origins
  1990-01-02..2025-11-28, in-sample, illustration only) of some events, read from the public free files on branches
  monitor-data (ba1cae1) and situations-data (c264bb9). No live forecast exists; no live outcome was looked at; nothing
  was fitted. These numbers concern the design of the yardsticks, not any forecaster.

## Verdict: APPROVED WITH CORRECTIONS

The core design is sound and honest: live-only record, frozen events, a control without a playbook, 4-week answers
deciding with the cycle as the unit, Bonferroni over three looks, Holm inside a look, three-way labels, soft-fail AI
steps, and a power check done first. I re-derived the error rate independently: false "shown" over three looks is
0.045-0.052 (writer 0.049). But ten points must be fixed before insertion: the most serious is that four events whose
outcome is largely visible on the data sheet would let the control "beat the base rates" by reading the sheet (M1), and
that the release rule for CPI lets the sheet show a month whose outcome is then scored (M2). None of the MUST items needs
the user's decision; none changes a rule of parts 1-3; the monitor rule-change count stays 0 (no result exists).

## 1. Statistics

### 1.1 The power table, recomputed (deciding set = 4-week answers, as drafted; Holm over the seven, 0.05/3 per look)

Cells: chance of the label at the looks 26 / 39 / 52 cycles. "Mine A" = forecasters' views independent across events;
"Mine B" = views clustered by cycle (one common "macro view" per cycle, closer to the writer's model).

| True skill | Comparison | Writer | Mine A | Mine B |
|---|---|---|---|---|
| 0 | false "shown", any of seven, any look | 0.049 | 0.045 (0.052 with the trend leg) | 0.045 (0.044) |
| 0 | same, Holm over comparisons 1 and 3 only | - | 0.049 (0.023) | 0.035 (0.021) |
| 0.02 | control vs usual rate | 0.13 / 0.21 / 0.32 | 0.51 / 0.77 / 0.92 | 0.42 / 0.66 / 0.83 |
| 0.02 | five playbooks pooled | 0.14 / 0.24 / 0.36 | 0.27 / 0.47 / 0.62 | 0.23 / 0.40 / 0.58 |
| 0.02 | one playbook (range of five) | 0.02-0.04 / 0.03-0.06 / 0.04-0.07 | 0.04-0.06 / 0.06-0.11 / 0.09-0.16 | 0.04-0.06 / 0.06-0.10 / 0.09-0.15 |
| 0.05 | control vs usual rate | 0.51 / 0.76 / 0.91 | 0.99 / 1.00 / 1.00 | 0.91 / 0.99 / 1.00 |
| 0.05 | control vs usual AND trend (p = max; trend has skill of its own) | not simulated (trend = usual) | 0.86 / 0.98 / 1.00 | 0.73 / 0.94 / 0.99 |
| 0.05 | five playbooks pooled | 0.55 / 0.79 / 0.91 | 0.93 / 0.99 / 1.00 | 0.79 / 0.95 / 0.99 |
| 0.05 | one playbook | 0.08-0.14 / 0.14-0.24 / 0.21-0.35 | 0.26-0.40 / 0.45-0.63 / 0.62-0.81 | 0.23-0.36 / 0.40-0.58 / 0.55-0.74 |
| 0.10 | one playbook | 0.23-0.37 / 0.41-0.59 / 0.58-0.77 | 0.38-0.54 / 0.63-0.80 / 0.79-0.92 | 0.31-0.43 / 0.53-0.70 / 0.71-0.84 |
| 0 | "shown not to work" (draft rule): control | 0.91 / 0.98 / 0.99 | 0.95 / 0.99 / 1.00 | 0.95 / 0.99 / 1.00 |
| 0 | same: one playbook | 0.37-0.50 / 0.49-0.62 / 0.58-0.73 | 0.27-0.35 / 0.34-0.46 / 0.42-0.57 | 0.29-0.36 / 0.36-0.47 / 0.44-0.57 |
| 0 | same: pooled | 0.91 / 0.98 / 0.99 | 0.79 / 0.90 / 0.96 | 0.78 / 0.92 / 0.97 |
| 0.02 (the bar) | any one of five playbooks "shown not to work" at any look (draft rule) | not reported | 0.43 | 0.42 |

With Holm over comparisons 1 and 3 only (Mine B, skill 0.05): control 0.98 / 1.00 / 1.00, pooled 0.94 / 0.99 / 1.00;
at skill 0.02: control 0.63 / 0.85 / 0.95, pooled 0.43 / 0.64 / 0.80.

Reading:
- **Error rate: confirmed.** The look schedule (26, 39, 52 cycles; Holm at 0.05/3 inside each look) is a valid sequential
  design by the union bound: P(any false "shown" at any look) <= 3 x 0.05/3 = 0.05 whatever the dependence between looks
  and comparisons, provided each p-value is valid. Measured: 0.045-0.052 (writer 0.049). The looks are fixed by cycle
  count, not by data, so the bound holds. The t-test on cycle means is slightly liberal at small N (one comparison, raw
  0.05: 0.072-0.077 at 13 cycles, 0.052-0.057 at 26), which the 0.05/3 bar absorbs.
- **Bootstrap claim: confirmed in direction.** Stationary block bootstrap of whole cycles (mean block 4), one comparison,
  raw 0.05: 0.123-0.125 at 13 cycles and 0.082-0.100 at 26 (t-test 0.052-0.077). The writer's 0.20 is for any of seven
  at one look; consistent. W7 (t-test on cycle means) is right.
- **Power: model-dependent; the writer's table is the pessimistic end.** At the same skill, power depends on how far
  the forecasts stray from the base rate and how much they move together inside a cycle; no data can settle this
  before the record starts. Robust conclusions: (a) a single playbook is below an even chance at the first look in every
  model (0.08-0.40 at skill 0.05); (b) the control and the pooled playbooks reach a verdict at 26 cycles with a chance
  between about one half and nearly certain at skill 0.05. The draft must state the range, not one number (S4).
- **"Skill" is defined consistently in text and code** (Brier skill = 1 - Brier(A)/Brier(B); both the writer's and my
  calibration hit the target within 0.001), but the point estimate is answer-weighted while the test and interval are
  cycle-weighted (S3).
- **Dependence between analysts** that share the model and the sheet does not threaten validity: every deciding test
  uses one number per cycle (the cycle mean of paired Brier differences), so any within-cycle dependence (same model,
  same sheet, one surprise month) is inside the unit. Three runs averaged only reduce run noise. Cross-cycle dependence
  comes from window overlap (1.2) and is small.
- **Single playbooks (W9).** A record-only line that can be condemned but never praised is not fair as drafted: at a true
  skill equal to the bar (0.02), one of the five playbooks is labelled "shown not to work" at some look 42-43% of the time
  (no correction for five playbooks or three looks). M6 gives the replacement: no label for a single playbook at 26 and
  39 cycles; at 52 cycles "shown not to work" only by a one-sided test at 0.05/5 (any-of-five false rate at the bar
  0.075, per-playbook power at skill 0: 0.21-0.28; out/nw_final_look.txt); never "shown". And because comparisons 2a-2e
  can never read "shown", they do not belong in the Holm family for "shown": Holm over comparisons 1 and 3 is valid
  (false "shown" 0.021-0.049) and gives those two more power.
- **"Shown" and "shown not to work" can both hold** (an interval inside (0, 0.02)); the draft has no precedence (M6).

### 1.2 Overlap of successive cycles (calendar check, 2027-2031, NYSE holidays)

The draft says 4-week windows of different cycles do not overlap. They do: 28 calendar days hold 18-20 NYSE days
(gaps between Saturday-run origins: 18 days 7 times, 19 days 25 times, 20 days 20 times in 52 cycles), so o+20 of cycle j
falls 1-2 NYSE days after the next origin in 32 of 52 cycles (36 with Tuesday runs; 2-4 days when cycle j runs on a
Tuesday and j+1 on a Saturday). Card 4's "to X" windows: in 4 of 52 cycles the next cycle has the SAME expiry X (nested
windows, identical "X to X+5" window); "X to X+5" crosses the next origin in 15-17 of 52 cycles. The effect on the test is
small (my simulation includes a 7.5% shock leak and the size holds with Newey-West lag 1), but the registered reason is
wrong and the lag must apply to every deciding comparison (M10).

### 1.3 Level events give the control free skill (the main finding)

Comparison 1 asks whether the AI beats two naive yardsticks. For events whose outcome is mostly fixed by a level the sheet
already shows, neither yardstick reads that level, so any reader of the sheet "beats" them. Historical in-sample
conditional skill of the plain state reading against the usual rate, 4-week horizon (out/baserates.txt,
out/staterates.txt): C2_CORE_CPI_GE3 0.88 (rate 0.95 when today's 12-month rate is >= 3.0, 0.02 when not; 5% of 4-week
answers have m_h = m_0 and are fully known), C3_VIX_ABOVE25 0.40 (0.97 when VIX(o) > 25; the draft's trend reading captures
0.13), C5_JOBLESS_GAP 0.56 at 13 weeks, C3_STOCK_BOND_CORR_D 0.12 (its trend reading IS the persistence reading, so it is
fair). C1_LEADERS_DOWN is the same kind (a drawdown state at o+h; no daily file held to measure). Summed over the 32 events
the control answers at 4 weeks, CPI_GE3 and VIX_ABOVE25 alone hand the control a Brier skill of about 0.04 against the usual
rate and about 0.035 against the drafted trend rate (whose reading captures 0.000 of CPI_GE3 and 0.13 of VIX_ABOVE25), i.e.
near "the size that matters", with no forecasting at all. With the
power table above that is a false "shown" for comparison 1 with a chance of roughly 0.3-0.9. Comparisons 2a-2e and 3 are
not affected (both sides read the same sheet). Fix: M1 (and S1).

Other, smaller sheet arithmetic that a script could do also helps comparison 1 (base effect for C1_CORE_CPI_UP: skill
0.02 vs 0.003 for the drafted trend reading; VIX level for C4_FALL3_IN_4W: 0.125). That is ordinary forecasting from the
sheet, not a defect; state it as a limit (S17).

## 2. Leakage and honesty

- **No replay, nothing scored early: confirmed.** 4.1, 4.18 forbid history tests; 4.6 item 3 resolves only after the end
  day; outcomes are appended once. Every cycle is answered live after the model's training data ends, so a later
  model cannot have seen the outcome either.
- **Sheet = data published by the run, dated on or before o: confirmed for daily series, NOT for monthly series (M2).**
  Monthly observations are dated at the start of their month; "remove every observation dated after o" keeps a month
  that is in the store but not yet counted by the release rule. CPI is usually released on the 10th-13th, before the
  draft's "last day + 15": at an origin between the release and the 15th, m_0 = m-1 by the rule while the store (and the
  series block) shows month m; at 4 weeks m_h = m, so C1_CORE_CPI_UP and C2_CORE_CPI_GE3 are scored on a value the
  analyst was shown (about one origin in eight). Unemployment's "+ 7" is the reverse: jobs reports often come on the 8th-10th,
  so past-origin baselines use a month before its release.
- **Values not yet published at the run.** H.10 (DTWEXBGS, DEXUSEU, DEXJPUS) is published weekly on Mondays, DCOILWTICO
  weekly, DGS10 the next business day, WALCL on Thursdays: at a Saturday run the sheet ends up to 8 days before o. That is
  noise, not leakage, for "X(o+h) vs X(o)" events. It IS a defect where the resolver recomputes a choice made at o:
  C3_MOVE_EXTENDS picks its market from values at o (incl. three H.10 series and WTI that are missing at the run but
  present at resolution), so the resolver can pick a different market than the sheet told the analyst (M3).
- **Late rows**: 4.3 item 5 (pushed before 09:30 New York of the first NYSE weekday after o, else late = yes and never
  deciding) is sound; the schedule (Saturday 13:23 UTC, GitHub delays up to 17 h seen) leaves a day of margin.
- **Model pinning and change**: see M7. earlier Claude models have been retired within about one to two years of
  their release; a record that restarts at every model change will very probably never reach its first look (26 cycles =
  2 years).
- **No tools, no web (W11)**: `--disallowedTools` alone is not enough. The CLI (checked on 2.1.353) has `--tools ""` (no
  built-in tools) and `--strict-mcp-config` (no configured MCP servers), but a subscription login can bring account-level
  MCP connectors ("built-in MCP servers"); the user's account has many (Drive, search, etc.). The run must prove from its
  own init record that it had no tools and no MCP servers (M5). With that, web access is impossible; the cwd outside the
  checkout keeps CLAUDE.md out (its parents are /home/runner/work/_temp, /home/runner/work, /home/runner).
- **The date check conflicts with the cards (M4).** Card 1 Q9 asks for "a dated public act that would count", card 4
  Q4-Q5 for expiry and event days, card 3 Q7 for a scheduled event: every playbook run that answers its free questions
  as asked writes dates after o and is discarded; card 1 and card 4 would be "missing" in many cycles. The prompt
  sentence "Do not use or mention any event, price or date after {o}" also forbids naming scheduled FOMC meetings, which
  are known at o.
- **Fair control?** The control differs from a playbook analyst by (1) the playbook block, (2) its question list (all 42
  events instead of 6-13) and (3) no free questions. Only (1) is the treatment. A per-card control (same list as card k,
  no playbook) would isolate it but costs 15 runs a cycle instead of 3. Accept as a stated limit (S7). Prompt length need
  not be matched (the playbook IS the length). Order: fixed question order is fine. Prompt injection from the cards:
  low (static, hashed, AI-written summaries; quotes are data). Analysts never see each other: confirmed (4.5, 4.9).

## 3. Events (42 scored, 27 logged only)

Every scored event traces to a card section 5 question; no question is invented; wording and direction are faithful
(">=" for "at least", "<" / ">" for "lower" / "higher", "more than 10% lower" = "< -0.10", "falls at least 4%" = "<= -0.04",
"5% or more" = "<= 0.95 x"). Every series is held or fetched free (units of the net-liquidity event checked against
macro/monitor/board.py: WALCL and WTREGEN millions, RRPONTSYD billions, x1000 correct). Baselines use past origins whose
window ended by o and the store truncated at o, so they are point in time (subject to M2 for monthly series).

| Event | Card question (section 5) | Ruling |
|---|---|---|
| C1_POLICY_LOWER | card 1 Q1 ("chance FEDFUNDS is lower"); card 3 Q1 ("at least 0.25 lower? Scored on FEDFUNDS") | keep; the target range is the better stand-in (the effective rate drifts by basis points without a policy move); say so in the note (S6). W3 agreed |
| C1_Y10_UP | card 1 Q2 | keep (W4) |
| C1_SPY_GT_SHY | card 1 Q3 | keep |
| C1_NETLIQ_UP | card 1 Q4 | keep |
| C1_LEADERS_DOWN | card 1 Q5 | keep; level event: out of comparison 1's deciding set (M1); state reading (S1) |
| C1_CORE_CPI_UP | card 1 Q6 (CPILFESL; NSA stand-in fine for 12-month changes) | keep; release rule M2 |
| C1_USD_DOWN | card 1 Q7 | keep |
| C1_GOLD_UP | card 1 Q8 | keep |
| C1_COPPER_UP | card 1 Q8; card 5 Q8 | keep; W3 agreed |
| C2_Y10_UP25 | card 2 Q1 (the card itself asks for the daily yield) | keep |
| C2_STOCK_BOND_CORR_W | card 2 Q2 | keep (13 weeks) |
| C2_US_ALL_FALL | card 2 Q3 (US part) | keep |
| C2_SPX_DOWN4 | card 2 Q4 (names SPY) | keep; add "price index used" note as for C3_SPX_DOWN10 (S6) |
| C2_US_LAGS_EAFE | card 2 Q5 | keep |
| C2_EUR_UP, C2_YEN_UP | card 2 Q7 (FXE, FXY) | keep |
| C2_CORE_CPI_GE3 | card 2 Q8 (first part) | keep, but NOT asked where m_h = m_0 (outcome known at o), out of comparison 1's deciding set (M1), release rule (M2), state reading (S1) |
| C2_FWD_INFL_UP | card 2 Q8 (second part) | keep |
| C3_CURVE_STEEPER | card 3 Q3 | keep ("wider" = larger agreed) |
| C3_STOCK_BOND_CORR_D | card 3 Q4 | keep; its trend reading is already the persistence reading |
| C3_VIX_ABOVE25 | card 3 Q5 | keep; out of comparison 1's deciding set (M1); state reading (S1) |
| C3_MOVE_EXTENDS | card 3 Q6 | keep; freeze the chosen market at the cycle (M3) |
| C3_SPX_DOWN10 | card 3 Q10 | keep; 4-week usual rate about 0.017, below the 0.02 clip floor (S2) |
| C4_FALL3_IN_4W, C4_FALL10_IN_13W | card 4 Q1 | keep |
| C4_WIDER_4W | card 4 Q2 | keep (card's 0.5 printed) |
| C4_VIX_UP | card 4 Q3 | keep |
| C4_UP_TO_EXPIRY, C4_DOWN_AFTER_EXPIRY | card 4 Q4 | keep; window overlap (M10) |
| C4_SEASON_TO_JAN15, C4_SEASON_FALL5 | card 4 Q6 | keep; restricting to origins before 15 January is right (later origins would sit inside the window); all cycles of one season share the J-to-XM+1 window (not deciding: fine) |
| C4_ROTATION_REVERSES | card 4 Q7 | keep; W16 amended (S5) |
| C4_STOCKS_BONDS_FALL, C4_CURVE_M3_STEEPER | card 4 Q8 | keep |
| C4_FED_ASSETS_UP, C4_SPX_UP_13W | card 4 Q10 | keep |
| C5_WTI_UP | card 5 Q1 | keep (spot stand-in for the LSEG front contract; stated in 4.17) |
| C5_JOBLESS_GAP | card 5 Q5 | keep; W17 agreed; M2 for the release date; state reading (S1) |
| C5_WTI/COPPER/COCOA_TREND_GOES_ON | card 5 Q7 | keep |
| C5_COCOA_UP | card 5 Q9 | keep |

Events to drop: none. Events to reword: the five trend readings of S1 and the notes of S6. The 27 logged-only questions are
correctly reasoned (count per card 5 / 4 / 4 / 4 / 10 verified).

Base rates (history 1990-2025, 4 / 13 / 52 weeks, in-sample): C3_SPX_DOWN10 0.017 / 0.061 / 0.110; C2_SPX_DOWN4 0.113 /
0.154 / 0.151; C3_VIX_ABOVE25 0.33 / 0.48 / 0.68; C1_Y10_UP 0.46 / 0.47 / 0.42; C2_Y10_UP25 0.15 / 0.27 / 0.34; C4_FALL3_IN_4W
0.49; C2_CORE_CPI_GE3 0.25; C1_CORE_CPI_UP 0.45 / 0.43; C5_JOBLESS_GAP (13 weeks) 0.24; C3_STOCK_BOND_CORR_D (4 weeks) 0.26.
None is degenerate except C3_SPX_DOWN10 at 4 weeks (rare, and below the clip floor) and the known-at-origin cases of M1.

## 4. The writer's choices W1-W19

| W | Ruling | Reason |
|---|---|---|
| W1 horizons | agree | plan 3.6 (adopted by the user) asks 4, 13, 52; only 4 weeks decide, so the extra horizons cost tokens, not validity |
| W2 20/63/252 | agree | but see M10: 28 days are 18-20 NYSE days |
| W3 shared events | agree | target-range "lower" = "at least 0.25 lower" since 2008; pooled counts once per playbook is right |
| W4 daily stand-ins | agree | the cards themselves note GS10 cannot resolve 4 weeks |
| W5 base rates on the sheet | agree | the question "does the model add to base rates it is given" is the useful one; M1 is still needed |
| W6 sections 2-4 | agree, amend | cut rule must be exact: the check appendix repeats "## 1. Verdict"... headings (S11) |
| W7 test | agree | confirmed (1.1); add M10 |
| W8 both baselines | agree, amend | plus precedence and level events (M1, M6) |
| W9 record-only playbooks | amend | M6: Holm for "shown" over 1 and 3 only; single playbooks no label before 52 cycles, then "shown not to work" by a test at 0.05/5 only |
| W10 missing analyst vs answer | agree | outcome-blind |
| W11 data not on sheet | amend | M4, M5 |
| W12 logged-only to own card | agree | note in S7 |
| W13 scenario 52 weeks | agree, amend | declare the departure from plan 3.6's "12-18 months"; add "the assets it would hit" (S10) |
| W14 situation ledger additions | agree, amend | S14 (S17), S12 (wording) |
| W15 "close" = OFF, all legs >= 55 | agree | the hysteresis band of 2.4 |
| W16 sector stand-in | amend | the Compass's 20 industry ETFs are free Yahoo daily series; fetch them (10 new) and use top 5 vs bottom 5 as the card says (S5) |
| W17 plain unemployment gap | agree | the card's words |
| W18 new series | agree | plus 10 for S5 |
| W19 monitor-3.0.0 | agree | |

The brief mentions 12 "proposal is wrong or won't work" points. No such list is in the repository or in what I was
given; I treated the draft's stated departures from the proposal (W5, W7, W8, W9, W11, W13, the clock, the release
rules) and checked the workflow facts myself: monitor job timeout 60 minutes (forecasts job 240, GitHub maximum 360:
enough for 26 runs at 3 at once and 15 minutes each); monitor-record holds only views_ledger.csv today; monitor-data and
situations-data hold every series EVENT_SOURCES.md says they hold (ITB, IYT, XRT only as monthly Y_ files, as stated);
publication lags as in section 2 (DGS10 next business day; H.10 weekly on Mondays; WTI spot weekly).

## 5. MUST (exact replacement text)

**M1 Level events (4.6 item 5; 4.8 item 2).** Replace 4.6 item 5 with:
"5. Monthly-release events: C1_CORE_CPI_UP and C2_CORE_CPI_GE3 are NOT asked at a horizon where the counting month m_h
equals m_0 (no release falls in the window, so the outcome is known at o: false for C1_CORE_CPI_UP, q(m_0) >= 3.0 for
C2_CORE_CPI_GE3)."
In 4.8 item 2, replace "(1) control against the baselines, on every scored event;" with: "(1) control against the
baselines, on every scored event except the level events C1_LEADERS_DOWN, C2_CORE_CPI_GE3 and C3_VIX_ABOVE25 (their
outcome is largely fixed by a level the sheet shows and neither baseline reads it; history 1990-2025: state reading
skill 0.88 and 0.40 at 4 weeks); these three stay in comparisons 2a-2e and 3 and are scored and shown everywhere;".
Add to 4.17: "Comparison 1 measures the AI against two naive yardsticks; arithmetic any script could do on the sheet
(levels, base effects) also counts as skill there."

**M2 Release dates of monthly series (4.4 item 3; 4.6 item 1; 4.16 step 4a).** Replace in 4.6 item 1 the sentence
"Monthly series follow the event's own release rule (CPI: ...; unemployment: + 7; ...)" with: "Monthly series: month m
counts on day d only when both hold: (a) its lag has passed (CPILFENS: the last day of m + 15 calendar days; UNRATE_FR: + 7)
and (b) it had been published by d (live: present in the store at the run; history: the date of its first vintage in
ALFRED where ALFRED has one, else (a) alone). GS10 and GS2 monthly averages: month m counts once the file holds it.
m_d = the latest month that counts on d. The same rule gives m_0, m_h, the baselines and every monthly value on the
sheet." Add to 4.4 item 3: "For monthly series the last value shown is month m_0 by the rule of 4.6 item 1; no month that
does not yet count at o is shown anywhere on the sheet (series, event or board block)." Add to 4.16 step 4a: "and a
synthetic month released before its lag has passed is absent from the sheet."

**M3 Freeze what is decided at the origin (4.6 item 3).** Add: "Every quantity that defines an event at o is computed
once, when the cycle runs, from the sheet's data and stored in forecast_packs/<cycle>/frozen.json and in the ledger: the
market chosen by C3_MOVE_EXTENDS with its r, s and z; the two groups of C4_ROTATION_REVERSES; X, X+5, J, XM+1, m_0, m_h;
the trend sign; the usual and trend rates with their counts. Resolution uses the frozen values and reads only the series'
values on the end day and, for 'X(o+h) vs X(o)' events, X(o) as published later. If a frozen choice cannot be made at the
run (fewer than 5 qualifying markets on the sheet), the event is not asked that cycle."

**M4 Prompt and date check (4.5 items 3 and 7).** In the prompt, replace "Do not use or mention any event, price or date
after {o}, except the due dates written below." with: "Use only what is written below and what you knew before {o}.
You may name scheduled future dates (meetings, releases, expiries) and dates asked for in the free questions."
Replace 4.5 item 7 with: "7. Discard rule. A run is discarded and re-run once if it is not valid (item 5). There is no
date check on the reply: with no tools the run cannot obtain information dated after o, and the model's training ends
before o. Every date after o written in an 'answers' entry is counted and printed per analyst in the reports (never
deciding)."

**M5 No tools, no connectors, provably (4.5 items 3 and 5).** Replace the command with: "`claude -p "Answer the task
given on standard input." --model <pinned id> --effort high --output-format stream-json --verbose --tools ""
--strict-mcp-config --disable-slash-commands --system-prompt "<fixed text, registered with the code>" < pack.txt`, Claude
Code at a pinned version (logged)." Replace item 5's first clause with: "A valid run: its init record lists no tools and no
MCP servers; it contains exactly one assistant turn and no tool_use block; its result record reports no permission
denials and no error; the reply parses ...". Add: "If any run's init record lists a tool or an MCP server, the AI step stops
for the cycle (skipped, reason 'tools present') until the code is fixed." Dry cycle (4.16 step 6) adds: "one extra run
with a pack asking it to fetch a web page must show no tool use."

**M6 Families and labels (4.8 items 5, 6, 8).** Replace items 5-6 with:
"5. Multiple comparisons. 'Shown' can be read only for comparisons 1 and 3: Holm over these two at 0.05 / 3 at each look.
The five single playbooks (2a-2e) are never 'shown' under this registration and are not in that family.
6. Labels. For comparisons 1 and 3 at each look: shown = Holm-adjusted p below 0.05 / 3 AND the lower end of the 90%
interval above 0 (comparison 1: against both baselines); shown not to work = the one-sided test of 'skill >= 0.02'
(t = (mean d - 0.02 x mean Brier of B) / se, N - 1 degrees of freedom) rejects with a Holm-adjusted p (over 1 and 3)
below 0.05 / 3 (comparison 1: against either baseline); if both hold, the label is 'shown, but below the useful size
(0.02)', which counts as not shown for the standing sentence; undecided otherwise; 'too little data' when N < 13. For
each single playbook: no label at 26 and 39 cycles (skill, interval and p are printed); at 52 cycles 'shown not to work'
if the one-sided test of 'skill >= 0.02' rejects at 0.05 / 5, else 'undecided'. Each look's label replaces the previous
one; the page lists every look's label with its date; the chance of any false 'shown' over the three looks is at most
0.05." In item 8, replace the error and power sentences with the ranges of section 1.1 of this check (S4) and the page
sentence with: "One playbook cannot be shown to work on its own in the time this record runs; it can only be found to add
nothing, and only at the last look." Update 4.15 rows "a single playbook shown not to work" (52 cycles only) and "a single
playbook's p clears Holm" (delete: no Holm family for single playbooks; print the p).

**M7 Model change (4.5 item 9; 4.15 row "a run's main model ..."; 4.17).** Replace the 4.15 consequence with: "the AI
step stops for that cycle (skipped). The lead registers the new model id in a short entry before the next cycle (no rule
change: this consequence is registered here). The record continues: every comparison pools cycles across model ids (each
deciding comparison is paired within a cycle, and every cycle is live, so a newer model cannot have seen any outcome);
results per model id are printed beside, never deciding; the page names every model and its cycles." Add to 4.17: "The
analyst is 'the current Opus model through this procedure'; the model may change during the record." Main model = the
model with the most output tokens in the run's usage record. This departs from TESTING_PROTOCOL 7.10 item 6 ("a model
change starts a new record"), which governs the gm/ pods' analyst layers and is not changed (M8). If the lead prefers a
restart, the draft must instead say that the looks are counted per model and that, at current model lifetimes, the first
look will probably never be reached.

**M8 Declarations (4.19 and 4.0).** Add to 4.19: "W20 Relation to TESTING_PROTOCOL 7.10 item 6. That item governs the
analyst layers of the gm/ pods (WORKFLOW W3), none of which is built; part 4 does not implement, change or count against
it. Part 4 borrows its two baselines and departs on: the test (t-test on cycle means of 4-week answers, not a weekly
bootstrap with 13-week blocks), the checkpoints (26/39/52 cycles, not every 200 resolved forecasts) and model changes
(M7). W21 Departures from plan 3.6 (adopted by the user): checkpoint '200 resolved answers' replaced by the looks of 4.8
item 7 (the control would reach 200 answers in about six cycles, far too few units for any test); scenarios over 52
weeks instead of 12-18 months (W13). No result exists, so none of these is a rule change after a result; the monitor
rule-change count stays 0." Mention both in the plain summary.

**M9 Monthly read order (4.11 item 3).** The proposal asked for "the fixed order of plan 3.6, extended by one block for the
views"; the draft drops plan 3.6's opportunities, moves, mechanism-with-quotes and record line without saying so. Replace
item 3 with: "Fixed order (headings set by script): (1) where the views lean and where they split; (2) situations that are
on: for each, its mechanism in two sentences with its quotes (quotes inserted by token from situations_draft.json, never
written by the model), its record line ('on N times since 1975: the target fell in H; usual rate U; false alarms F', from
history.json by token), and its behaving state (4.10 item 7); (3) situations close to switching on (OFF, every leg scored
and at least 55); (4) opportunities: the 'what could go right' situations that are on or close (a script sentence when
none); (5) moves: the active moves and the monitor portfolio's weights ('no move is active; the monitor portfolio is the
60/40 baseline' while 2.17 T05b stands); (6) what would change the picture; then, kept apart: (7) the scenario box
('judgement, scored live, no history'); (8) the scoreboard so far, ending with the standing sentence; (9) what changed since
last month (script lines)." Adjust the script check (nine blocks; quotes and record lines only by token).

**M10 Overlap statement and variance (4.8 items 3-4; 4.17).** Replace in item 3 "Windows of different cycles do not
overlap, so each cycle is an independent unit." with: "Windows of successive cycles overlap little: 28 calendar days hold 18-20
NYSE days, so a 4-week window reaches 1-2 NYSE days (up to 4 when the earlier cycle ran on a Tuesday) into the next cycle's
window in about 30 of every 52 cycles; in about 4 of 52 cycles two successive cycles share the same expiry X, and 'X to
X+5' crosses the next origin in about a third of cycles." In item 4 replace "(Bartlett weights, lag 1 cycle, for the 'X to
X+5' windows that can cross into the next cycle)" with "(Bartlett weights, lag 1 cycle, in every deciding comparison)".
In 4.17 replace "The deciding test treats the cycle, not the answer, as the unit." with "The deciding test treats the cycle as
the unit and allows for the small overlap of successive cycles."

## 6. SHOULD

- **S1 State readings (events_v1.json trend_reading; a new sha256 before insertion).** C1_LEADERS_DOWN: "count at o >= 2
  counts as up"; C2_CORE_CPI_GE3: "q(m_0) >= 3.0 counts as up"; C3_VIX_ABOVE25: "VIXCLS(o) > 25 counts as up";
  C5_JOBLESS_GAP: "g(m_0) >= 0.5 counts as up". (The trend-conditional rate then becomes the persistence rate these events
  need; printed lines become meaningful.)
- **S2 Clip the baselines like the answers.** 4.8 item 1: "Both baselines are clipped to [0.02, 0.98] before any Brier
  score, as the answers are." (C3_SPX_DOWN10 at 4 weeks has a usual rate near 0.017, below the floor the analysts face.)
- **S3 One skill number.** 4.8 item 4: "The skill printed = mean d / mean over the same cycles of the per-cycle mean Brier
  of B; the interval is centred on it." (Now the point is answer-weighted, the interval cycle-weighted.)
- **S4 Power as a range.** 4.8 item 8 and the plain summary: "At a skill of 0.05, two years give the control and the
  pooled playbooks a verdict with a chance between about one half and nearly certain, depending on how far and how
  together the forecasts move; a single playbook 0.1-0.4." Add the check's table as POWER_PART4.md section 6.
- **S5 W16.** Fetch the 10 missing Compass industry ETFs daily (SMH, IGV, VOX, KRE, KIE, ITA, XBI, XME, GDX, IYR; KBE is held;
  ITB, IYT, XRT are already new) and define C4_ROTATION_REVERSES on the 20 (top 5 vs bottom 5, needing at least 16 with 126
  returns), as card 4 Q7 states; history from 2006-07 (Macro Compass etf_backtest_start) gives about 20 years.
- **S6 Notes.** C1_POLICY_LOWER: "card 1 names FEDFUNDS (monthly effective rate), card 3 scores on FEDFUNDS; the target
  range's top is used: the effective rate moves by basis points without a policy change." C2_SPX_DOWN4: "card 2 names SPY;
  the price index is used".
- **S7 Control fairness (4.17).** "The control also differs from a playbook analyst by its longer question list and by
  having no free questions; the comparison measures the playbook block together with these." Optional, if the dry cycle's
  tokens allow: a control per card.
- **S8 Workflow (4.13).** Job condition `if: ${{ always() && needs.monitor.outputs.raw_pushed == 'true' }}` (else a failure
  after the push skips the cycle); secrets set per step, not per job (the fetch step needs FRED_API_KEY, the AI steps only
  CLAUDE_CODE_OAUTH_TOKEN, push steps GH_TOKEN); the "LEDGER CHANGED" check covers part 4's own files only (views_ledger.csv
  on the same branch grows legitimately); weekly rows (situations, board, portfolio) are appended once per
  Saturday-to-Friday week, a re-run appending nothing; a cycle's rows go to monitor-record in one commit, after all its
  runs; the first run after a closed window writes the "skipped" row of a cycle no run reached; 4.3 item 3 says "(3 days)"
  for a window of about 4 days.
- **S9 Public text.** Store per run a fixed subset of the CLI output (result text, usage and model usage, number of turns,
  init tool and server lists, duration, error flag), not the whole output. "why" and free texts stay in the public ledger
  for the record but are never rendered on the site; reports that list them carry "AI-written text; figures and names in it
  are unchecked; not the investors' views". The scenario story is shown only after the read's script check and AI check
  (else names and components only). The Forecasts page carries: "Probabilities written by an AI model as a test; not
  advice."
- **S10 Scenario fields.** Add "the assets it would hit" (1-3 items of the part 3 menu, text, never scored), as plan 3.6
  asks.
- **S11 Card cut.** 4.5 item 2: "from the first line beginning '## 2. ' to the first line beginning '## 5. '" (the check
  appendix repeats the section headings).
- **S12 2.16 wording (4.10 item 6).** Replace "The situation ledger is therefore a record only, and the page says so." with
  "2.16 stands unchanged; no checkpoint reading is expected in any useful time, so the page shows the Brier lines without
  a checkpoint; the decision route of 2.12 item 7 (January review on live episodes) is unaffected."
- **S14 S17 in the situation ledger.** 4.10 item 3: name the situations (S01-S14 and S17; S15, S16 dropped) and say that S17's
  weekly state is its last quarterly state from its live source (2.15, 2.22 S4), flagged as 2.17 G7 requires.
- **S15 Token.** 4.17: "The subscription token expires about a year after it is made; when it does, cycles are skipped until
  the user renews the secret; the status page says so."
- **S16 Cost.** 4.14: expected roughly 0.4-1.0 million tokens a cycle (about 20-30 thousand tokens in and 5-15 thousand out
  per run, 19-26 runs) plus about 0.1 million for a monthly read; the 1.5 million report line stays.
- **S17 Sheet arithmetic.** Covered by the sentence M1 adds to 4.17.

## 6b. Other checks (no change needed)

- **Soft fail:** job-level continue-on-error plus `needs` keeps the board, views ledger and site independent of the AI job;
  the views step clones monitor-record and pushes in the monitor job, which finishes before the forecasts job starts, and
  the workflow's concurrency group serialises runs, so the two writers never push at once.
- **Skipped cycles:** they move the looks later and are outcome-blind (technical or usage limits), so they do not bias the
  test; the record counts only cycles logged on time.
- **Licence:** no class L reading reaches any sheet, prompt, ledger or page input (4.4 item 2, 4.10 item 2, 4.18);
  class A/B/C board values are already public in board_now.json; no LSEG-derived value enters part 4.
- **Monthly read checks:** script check, separate AI check and the fallback to script sentences are sound; the word list
  ("will", "should", ...) is strict but safe.
- **2.16 arithmetic (question 7): confirmed.** Deciding ("with") versions had 2+1+0+6+0+1+1+0+3+0+1+5+2+1 = 23 counted
  episodes in the 191 months 2011-01..2026-11 (trigger_facts.md), 1.44 a year; 200 scored main-claim odds would take about
  139 years (S17 adds a few). Part 4 may leave 2.16 as registered: 2.16 attaches no decision to the checkpoint, so not
  reaching it changes no rule (S12 wording).
- **Cycle dates:** cycle 26 / 39 / 52 = 2028-12-09 / 2029-12-08 / 2030-12-07 (checked).

## Plain summary

The plan is good and the scoring rules are fair in their main lines: an AI answers about forty market questions every four
weeks, with and without each investor's playbook, and a script scores the answers later. I checked the arithmetic of the
test with my own simulation: the chance of wrongly declaring success stays at about 1 in 20, as the writer found. But a few
things must be fixed first. Most important: for three questions (is core inflation at least 3%, will the fear index pass
25, are two of three leading industries 20% down) the answer is mostly already visible in today's data, so the AI would
"beat the base rates" just by reading the data sheet; these three must not count in that comparison. The inflation release
rule also let the sheet show a number that is then scored. Other fixes: freeze choices made on the day of the forecast,
let analysts name future meeting dates, prove that no web tools are available, label single playbooks fairly (they can be
found useless only at the end, never declared winners), keep the record going when the AI model is replaced (otherwise the
first review two years out would likely never come), and follow the order of the monthly page the user approved. What the
user can learn, and when: in about two years (December 2028), with between an even chance and near certainty if the edge is
fair-sized, whether the AI forecaster beats plain base rates and whether the five playbooks together add anything to the
same AI; by about four years (December 2030) the answers firm up. No single playbook can be shown to work in that time;
at most one can be found to add nothing, at the last review. None of this moves money or changes any earlier rule.

---

## RECHECK of the corrected draft (2026-12-21; draft at 5ae04bb + 7e9928b)

Read against my replacement texts: PART4_DRAFT.md (all sections, status block and item table), events_v1.json (git diff
8de64b9 -> HEAD), POWER_PART4.md, power_part4.py v2 and its outputs. New simulation of the rules AS NOW WRITTEN:
`tools/forecast_power/check/recheck_part4.py` (seed 920261221, 1,000 invented worlds per row, models A and B as before;
the trend baseline has skill of its own; outputs `out/recheck_part4.txt`, `out/recheck_part4_clustered.txt`).

### Verdict: NOT YET, four text replacements (R1-R4) remain. Once they are applied word for word, part 4 is APPROVED TO REGISTER without a further recheck.

### 1. Closure of M1-M10 and S1-S17

All closed as asked except where R1-R4 below say otherwise:
M1 (4.6 item 5, 4.8 item 2, 4.17), M2 (4.4 item 3, 4.6 item 1, 4.15, 4.16 step 4a), M3 (4.6 item 3, frozen.json), M4
(prompt, 4.5 item 7), M5 (command, validity, 4.15 row, dry-run test), M6 (4.8 items 5-6, 4.15 rows), M7 (pooled across
model ids, model_changes.csv), M8 (W20, W21, 4.0), M9 (nine blocks; but see R4), M10 (4.8 items 3-4, 4.17); S1-S12, S14-S17
as asked (S13 did not exist). S14 is closed as I wrote it, but my own text was wrong (R3).

events_v1.json: sha256 `44348ca37914ddd1d15a8765914902f1db443f652eff97d57509a35c1582816c` (matches 4.2); 42 scored, 27
logged-only (the logged-only list is byte-identical); same 42 ids. Changes, all intended:
- new field comparison1 on every event; false only for C1_LEADERS_DOWN, C2_CORE_CPI_GE3 and C3_VIX_ABOVE25;
- state readings for the four level events (S1);
- the m_d wording of C1_CORE_CPI_UP and C5_JOBLESS_GAP (M2);
- the notes of C1_POLICY_LOWER, C2_SPX_DOWN4, C2_CORE_CPI_GE3, C3_VIX_ABOVE25, C1_LEADERS_DOWN and C3_MOVE_EXTENDS (S6, M1, M3);
- C4_ROTATION_REVERSES on the 20 Compass funds, top 5 vs bottom 5, at least 16 qualifying, groups frozen (S5);
- notation entries value / frozen / comparison1, and the series list (13 Compass funds added; XLF, XLK, XLY dropped, as no
  event reads them now).

One harmless leftover: C5_JOBLESS_GAP is a level event with comparison1 = true. It is asked at 13 weeks only, so it can
never enter comparison 1's deciding set. No change is needed.

### 2. The writer's three flags

**(a) Single-playbook figures.** Re-run on the new deciding set (32 events, 29 in comparison 1) and the rules as written.
At skill 0.05 and 26 cycles, a single playbook's raw p falls below 0.05/3 (printed only, never a label) in:
- 0.22-0.30 of worlds in the writer's model;
- 0.45-0.60 in my model A;
- 0.40-0.53 in my model B.

So the sentence "no single playbook reaches an even chance at the first look in any model" is false as worded. It is
true only for the test a "shown" label would need (Holm over all seven at 0.05/3): 0.08-0.40 across models (first check,
section 1.1). The conclusion stands, but the reason must be stated correctly: R2.

Other ranges:
- Single playbook "shown not to work" at 52 cycles, true skill 0: per playbook 0.18-0.32 (mine) and 0.30-0.45 (writer), so
  0.18-0.48 with the writer's sensitivity runs.
- Any one of five at the bar (skill 0.02): 0.055-0.075.

**(b) S2 clipping never binds in the writer's simulation.** Ruling: accepted, nothing to change. The rule exists for the
real rare events, such as C3_SPX_DOWN10 at 4 weeks (usual rate about 0.017). There it only removes a floor that the
analysts face and the baselines do not. The effect is about 1e-5 of Brier per answer, too small to matter.

**(c) Comparison 1's "shown not to work" p = the smaller of the two baselines' p-values.** The writer calls this mildly
liberal. My simulation agrees that it is mild. Control exactly at the bar against the trend rate (its skill against the
usual rate is then 0.029); ever false "shown not to work" over the three looks:

| Rule | Model A | Model B |
|---|---|---|
| min | 0.029 | 0.020 |
| Bonferroni (2 x min) | 0.013 | 0.009 |

At a control skill of 0.02 against the usual rate (only 0.011 against the trend rate, so the label is true there), the
min rule reads "shown not to work" at some look 0.19-0.22 of the time, against 0.12-0.16 for Bonferroni.

In the worst case the min rule is not bounded by 0.05: with both baselines' skill exactly at 0.02 and partly independent
p-values, the per-look error can approach twice the level. A registered rule that its own writer calls liberal should be
exact. The cost of Bonferroni at skill 0 is small: comparison 1 "shown not to work" at 26 cycles 0.89 -> 0.82 (A),
0.90 -> 0.83 (B); at 39 and 52 cycles 0.97-1.00 either way. Wording I accept: R1.

### 3. Error rates under the rules as written (my code, Newey-West lag 1)

| Reading | Model A | Model B | Writer v2 |
|---|---|---|---|
| False "shown" (1 or 3, any of three looks), skill 0 | 0.027 | 0.028 | 0.038 |
| False "shown not to work", comparison 1, ever (bar against the trend rate; min / 2 x min) | 0.029 / 0.013 | 0.020 / 0.009 | not simulated (trend = usual) |
| False "shown not to work", pooled, ever (playbooks at 0.02) | 0.028 | 0.032 | not reported |
| Any of five single playbooks falsely "shown not to work" at 52 (at 0.02) | 0.055 | 0.060 | 0.055 |

Power under the rules as written, 26 cycles (my A / B; writer v2):

| Skill | Comparison 1 "shown" | Pooled "shown" |
|---|---|---|
| 0.05 | 0.91 / 0.87; writer 0.70 | 0.98 / 0.93; writer 0.76 |
| 0.02 | 0.13 / 0.12; writer 0.23 | 0.44 / 0.36; writer 0.28 |

In my models the control's skill against the trend rate is about 0.009 lower than against the usual rate, and the test
needs both. That is why comparison 1 at skill 0.02 is far below the 0.20-0.70 now quoted in 4.8 item 8, which came from
my first check's "usual rate only" runs.

### 4. Parts 1-3

Nothing in the corrections changes a rule of parts 1-3, with one wording exception: 4.10 item 3 describes S17's live
state as "its last quarterly state". That contradicts 2.15, which registers S17's live form per industry from SEC
company facts; only the bridge re-runs are quarterly. The wording came from my own S14 text and is corrected by R3. The
board-block clause of 4.4 item 3 filters part 4's sheet only, not the board, so part 1 is untouched (S-R2 below makes the
mechanism explicit). The monitor rule-change count stays 0.

### 5. Remaining MUST items (exact replacement text)

**R1 (4.8 item 4, last sentence).** Replace
"its p for "skill >= 0.02" = the smaller of the two ("shown not to work" against either baseline, item 6)."
with
"its p for "skill >= 0.02" = the smaller of the two baselines' p-values times 2, at most 1 (Bonferroni over the two
baselines: "shown not to work" against either baseline, item 6, with its error bounded)."

**R2 (4.8 item 8).** Replace the sentences from "At a skill of 0.05, two years (26 cycles) give ..." to "... with a chance
of 0.055-0.075." with:
"At a skill of 0.05, two years (26 cycles) give a verdict ("shown") with a chance of 0.63-0.91 for comparison 1 and
0.70-0.98 for the pooled playbooks, depending on how far and how together the forecasts move and on how much skill the
trend rate has of its own. At a skill of 0.02 the chances are 0.12-0.23 for comparison 1 and 0.28-0.44 pooled. A single
playbook given a "shown" label would have needed Holm over all seven comparisons; that test would clear in 0.08-0.40 of
worlds at 26 cycles at a skill of 0.05, below an even chance in every model. This is why single playbooks carry no
"shown" label (item 6). Their raw p, printed only, falls below 0.05 / 3 in 0.22-0.60 of worlds at 26 cycles at that
skill. At 52 cycles a playbook with no skill reads "shown not to work" with a chance of 0.18-0.48. At the bar (0.02),
any of the five does so falsely with a chance of 0.055-0.075."
Make the same numbers the "Range to state" in POWER_PART4.md (section 4); the plain summary needs no change.

**R3 (4.10 item 3, last two sentences).** Replace
"Situations: S01-S14 and S17 (S15 and S16 were dropped by 2.14's Galt rule). S17's weekly state is its last quarterly
state from its live source (2.15, 2.22 S4), flagged "live source not validated" while 2.17 G7 applies."
with
"Situations: S01-S14 and S17 (S15 and S16 were dropped by 2.14's Galt rule). S17 is read per industry in its live form
of 2.15: legs 1-2 from SEC company facts (the live source registered there, ranked only against its own past), legs 3-4
from the public series. Each Saturday there is one row per industry that is ON (or one row "none on"), flagged "live
source not validated" while 2.17 G7 applies. If that live source is not built, S17's rows read "not computed" and no S17
odds are scored."
In 4.12 situations_ledger.csv, add the column "industry (S17 only, else blank)" after "version".

**R4 (4.11 item 2).** Replace "and for each block 1-4 plain sentences written by script (the fallback)" with "and for each
of blocks 1-8 plain sentences written by script (the fallback; block 9 is script lines anyway)".

### 6. SHOULD (not blocking)

- **S-R1 (4.11 item 3).** Read blocks (2) and (3) as the situations of kind "risk" and block (4) as kind "opportunity"
  (situations_draft.json field kind). As written, an opportunity that is on appears in both (2) and (4).
- **S-R2 (4.4 item 3).** Add: "a board tile whose data month does not yet count by 4.6 item 1 is shown on the sheet with
  its last counted reading (or left out if there is none); the board itself is unchanged."

### Plain summary of the recheck

The writer applied every correction. Re-running my own simulation on the rules as they now stand, the chance of
wrongly declaring success stays at about 3 in 100 (the limit is 5). Four small wording fixes remain:
- make one error rule exact (a Bonferroni step);
- correct the power numbers quoted in 4.8 item 8; the conclusion that no single playbook can be judged as a winner still
  holds, but for a more precise reason;
- describe the S17 situation as part 2 registered it (per industry, from SEC filings); the earlier wording was my own
  mistake;
- give the monthly page a fallback sentence for every block, not only the first four.

Once those are pasted in as written, part 4 can be registered with no further check.
