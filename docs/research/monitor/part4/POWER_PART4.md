# Power check for part 4 (scored forecasts), on invented forecasts

Written 2026-12-21 with the draft of part 4 (PART4_DRAFT.md in this folder), before any code of the forecast layer and
before any forecast exists. No market series was read. Script: `tools/forecast_power/power_part4.py` (seed 20261221);
outputs: `tools/forecast_power/out/power_part4_rho0.30.txt` (main, 2,000 invented worlds per skill level),
`power_part4_rho0.10.txt` and `power_part4_rho0.50.txt` (sensitivity, 1,000 each), `power_part4_boot4_null_rho0.30.txt`
(the bootstrap the proposal named, 300 worlds at zero skill). The main run takes about 2-3 minutes on 2 cores; a second
run gave a byte-identical file.

## 1. What was simulated

The structure is read from `macro/forecasts/events_v1.json`: 42 scored events, which analyst answers which event, and at
which horizons. One cycle every 28 days; the control answers every event, each playbook analyst its own card's events.
A checkpoint "at N cycles" reads the answers of cycles 1..N once they have resolved.

Assumptions (all invented; none comes from data):

| Item | Value | Why |
|---|---|---|
| Usual rate of each event | drawn once per world from 0.15-0.85 | the events range from rare (VIX above 25, a 10% fall) to near even |
| Outcome shocks | one shock per event per 4-week block; a 13-week window = 3 blocks, 52 weeks = 13 blocks, so windows of nearby cycles share shocks | the overlap the proposal names |
| Correlation of different events inside one block | 0.30 (sensitivity 0.10 and 0.50) | one surprise month moves many answers together |
| Forecasters | state the exact chance given what they see, so they are well calibrated; skill comes from a noisy view of the outcome | the simplest model in which skill has one number |
| Playbook against control | the playbook sees everything the control sees plus its own extra signal | the control and the playbooks share the model and the sheet |
| Run-to-run noise | each of three runs adds noise of 0.25 on the log-odds scale; each run is clipped to 0.02-0.98; the logged number is the mean | three runs, mean, clipping (4.5) |
| Skill levels S | 0, 0.02, 0.05, 0.10 = Brier skill (1 minus the analyst's mean Brier score over the comparator's); set by calibration on 600,000 invented answers (printed in the output's second line: within 0.001 of the target) | the levels the brief asks for |
| In each world | the control has skill S against the usual rate AND every playbook has skill S against the control | one run serves all seven comparisons |
| Comparator "usual rate" | known exactly | the real one is estimated from at least 5 years of history (small error, ignored) |
| Trend-conditional rate | taken equal to the usual rate | comparison 1 needs both (4.8); real power of comparison 1 is therefore somewhat lower than shown |
| Seasonal events of card 4 | asked in 3.5 of 12 months | origins from 1 October to 14 January |
| Resolution | 4-week answers within 1 cycle; 13 weeks 4; 52 weeks 14; card 4's own windows 1-7 | 28-day cycles, 20 / 63 / 252 NYSE days |
| Not modelled | skipped cycles, missing answers, CPI questions not asked when no release falls in the window, late logs | each lowers the counts; power at "N cycles" means N cycles actually run |

Comparisons (the seven of 4.8): (1) control against the usual rate on every event; (2a-e) each playbook against the
control on its own card's events; (3) the five playbooks pooled against the control.

## 2. The test that is registered, and why

| Answer set used for the deciding test | Test | False "shown" (any of the seven) at zero skill, looks at 26, 39 and 52 cycles |
|---|---|---|
| 4-week windows only (4-week horizon; card 4's "to X" and "X to X+5") | t-test on per-cycle mean differences, alpha 0.05 at each look | 0.122 |
| same | same, alpha 0.05 / 3 at each look (Holm inside each look) | **0.049** (0.044 at correlation 0.10, 0.052 at 0.50) |
| 4- and 13-week windows | t-test with a Newey-West variance (lag 4), alpha 0.05 / 3 | 0.106 |
| all windows incl. 52 weeks | t-test, Newey-West lag 14, alpha 0.05 / 3 | 0.348 |
| 4-week windows only | stationary block bootstrap of whole cycles, mean block 4 (the proposal's method), alpha 0.05 | 0.20 at the 26-cycle look alone (t-test: 0.065) |

Reading: with 13 to 52 cycles, any method that leans on overlapping windows or on a block bootstrap says "shown" far
more often than it should when nothing is there. Four-week windows of different cycles do not overlap, so each cycle is
one independent unit and an ordinary t-test on the cycle means holds its error rate. Hence part 4 registers: the
deciding test uses 4-week windows only; 13- and 52-week answers are scored and printed with intervals, never deciding;
three deciding looks at 26, 39 and 52 cycles, each at 0.05 / 3. This departs from the proposal's "paired block
bootstrap over cycles" (choice W7 in PART4_DRAFT.md); the reason is the table above.

## 3. Headline table (registered test; correlation 0.30; 2,000 worlds per row)

Chance that the comparison reads **"shown"** at the look. Playbook = the range over the five cards (card 3 has the
fewest 4-week answers, card 1 the most). Answers counted = mean number of resolved 4-week answers in the comparison.

| True skill | Comparison | 26 cycles (Dec 2028) | 39 cycles (Dec 2029) | 52 cycles (Dec 2030) |
|---|---|---|---|---|
| 0 | any of the seven, at that look | 0.023 | 0.024 | 0.017 |
| 0 | any of the seven, at any of the three looks | 0.049 (all looks together) | | |
| 0.02 | control against usual rate | 0.13 | 0.21 | 0.32 |
| 0.02 | each playbook against control | 0.02-0.04 | 0.03-0.06 | 0.04-0.07 |
| 0.02 | five playbooks pooled | 0.14 | 0.24 | 0.36 |
| 0.05 | control against usual rate | 0.51 | 0.76 | 0.91 |
| 0.05 | each playbook against control | 0.08-0.14 | 0.14-0.24 | 0.21-0.35 |
| 0.05 | five playbooks pooled | 0.55 | 0.79 | 0.91 |
| 0.10 | control against usual rate | 0.92 | 0.99 | 1.00 |
| 0.10 | each playbook against control | 0.23-0.37 | 0.41-0.59 | 0.58-0.77 |
| 0.10 | five playbooks pooled | 0.90 | 0.99 | 1.00 |
| | answers counted: control / one playbook (card 3 - card 1) / pooled | 831 / 156-234 / 883 | 1,247 / 234-351 / 1,325 | 1,663 / 312-468 / 1,767 |

Chance of **"shown not to work"** (upper end of the 90% interval of the skill below 0.02):

| True skill | Comparison | 26 cycles | 39 cycles | 52 cycles |
|---|---|---|---|---|
| 0 | control against usual rate | 0.91 | 0.98 | 0.99 |
| 0 | each playbook against control | 0.37-0.50 | 0.49-0.62 | 0.58-0.73 |
| 0 | five playbooks pooled | 0.91 | 0.98 | 0.99 |
| 0.02 (the bar itself) | any comparison | 0.05-0.06 | 0.05-0.06 | 0.04-0.06 |
| 0.05 | any comparison | at most 0.01 | at most 0.01 | at most 0.01 |

Sensitivity (correlation 0.10 / 0.50), skill 0.05 at 26 cycles: control 0.56 / 0.44; playbooks 0.08-0.12 / 0.08-0.15;
pooled 0.53 / 0.47. At 52 cycles: control 0.94 / 0.84; playbooks 0.20-0.34 / 0.20-0.34; pooled 0.93 / 0.89.

At 13 cycles (one year) the same test would read "shown" for the control at skill 0.05 in 0.20 of worlds and for one
playbook in 0.04-0.06; no deciding look is placed there.

## 4. What follows (written into PART4_DRAFT.md 4.8)

- **Size that matters** (convention, part 4): Brier skill 0.05; smallest useful edge 0.02.
- **First checkpoint: 26 cycles** (cycle 26 = Saturday 2028-12-09 if cycle 1 is 2027-01-09; the read runs once every
  4-week answer of cycles 1-26 has resolved, about 4-6 weeks later). Further deciding looks at 39 and 52 cycles; a
  descriptive report (no labels) after cycle 13 and with every look. After 52 cycles the labels stand until a registered
  review.
- **Is a verdict reachable within two years?** For the control against the usual rate and for the five playbooks pooled:
  about an even chance at skill 0.05 (0.51 and 0.55), near certain at 0.10. **For any single playbook: no.** At skill
  0.05 the chance is 0.08-0.14 at two years and 0.21-0.35 at four; even at 0.10 it stays below one half until 39-52
  cycles. Following the proposal and the robustness draft (C3: no deciding label below an even chance at the size that
  matters), each single playbook's comparison runs **as a record only**: it can read "shown not to work" (that label
  rests on its own narrow interval: 0.37-0.50 at two years if the true skill is 0, at most 0.01 if it is 0.05) but never
  "shown" under this registration, and the page says so.
- The pooled comparison answers the question "do the playbooks, taken together, add anything to the same model without
  them?" within about two years only if the edge is near 0.05 or larger.

## 5. Plain summary

On invented forecasts, two years of four-weekly questions are enough to tell, about half the time, whether the AI
forecaster beats a plain base rate by a fair margin, and whether the five investor playbooks together beat the same AI
without a playbook. They are not enough to judge any one investor's playbook on its own: that would need four years or
more and a large edge. The test method in the proposal (resampling blocks of cycles) would raise false alarms to about
one in five; a simpler test on four-week questions keeps them at one in twenty, so that is the one registered.
