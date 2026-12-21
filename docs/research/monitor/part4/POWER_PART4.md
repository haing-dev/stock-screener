# Power check for part 4 (scored forecasts), on invented forecasts

First written 2026-12-21 with the draft of part 4 (commit 8de64b9); updated the same day after the independent check
(CHECK_PART4_REGISTRATION.md, 95af266) so that it describes the test AS IT WILL BE REGISTERED (PART4_DRAFT.md 4.8). No
market series was read; no forecast exists. Script: `tools/forecast_power/power_part4.py` (version 2, seed 20261221).

| Output | What |
|---|---|
| `tools/forecast_power/out/power_part4_v2_rho0.30.txt` | registered test, main run (2,000 invented worlds per skill level, about 1 minute) |
| `power_part4_v2_rho0.10.txt`, `power_part4_v2_rho0.50.txt` | the same with outcome correlation 0.10 and 0.50 (1,000 worlds) |
| `power_part4_rho0.30.txt` (and _0.10, _0.50), `power_part4_boot4_null_rho0.30.txt` | version 1 (commit 8de64b9): the comparison of answer sets and tests behind section 2; kept unchanged |
| `tools/forecast_power/check/out/` | the independent check's own simulation (another model, seed 7772026) |

## 1. What was simulated (version 2)

Structure from `macro/forecasts/events_v1.json` (sha256 44348ca3...816c): the deciding answers are the 4-week ones
(4-week horizon; card 4's "to X" and "X to X+5"): 32 events for the control, of which 29 count in comparison 1 (the three
level events are out, M1); per card 9 / 7 / 6 / 6 / 6. One cycle every 28 days; a look at N cycles reads the answers of
cycles 1..N once resolved.

| Item | Value | Why |
|---|---|---|
| Usual rate of each event | drawn once per world from 0.15-0.85 | the events range from rare to near even |
| Outcome shocks | one per event per 4-week block, correlation 0.30 between events inside a block (0.10 and 0.50 as sensitivity) | one surprise month moves many answers together |
| Forecasters | state the exact chance given a noisy view of the outcome (well calibrated); the playbook sees the control's view plus its own | the simplest model with one skill number; shared model and sheet |
| Run-to-run noise | 0.25 on the log-odds scale; each run clipped to 0.02-0.98; mean of three runs | 4.5 items 4-6 |
| Skill levels S | 0, 0.02, 0.05, 0.10 = Brier skill against the comparator; calibrated on 600,000 invented answers (within 0.001) | the brief's levels |
| In each world | control skill S against the usual rate AND every playbook skill S against the control | one run serves all comparisons |
| Baselines | the usual rate is known exactly and clipped to 0.02-0.98 (S2; no effect at 0.15-0.85); the trend rate is taken equal to it, so comparison 1 runs once | the check's model gives the trend rate skill of its own (section 6) |
| Not modelled | skipped cycles, missing answers, late logs, the small overlap of successive cycles (the check modelled it: size holds) | power at "N cycles" means N cycles run |

**Registered test (4.8 items 4-6).** d_c = per-cycle mean of Brier(B) - Brier(A); one-sided t-test, Newey-West lag 1,
N - 1 degrees of freedom. Skill = mean d / mean over cycles of the per-cycle mean Brier of B, 90% interval centred on it.
"Shown": comparisons 1 and 3 only, Holm over the two at 0.05/3 per look AND the interval's lower end above 0. "Shown not
to work" for 1 and 3: the one-sided test of "skill >= 0.02" rejects with a Holm p (over 1 and 3) below 0.05/3; both at
once = "shown, but below the useful size". Single playbooks: no label at 26 and 39 cycles; at 52 cycles "shown not to
work" if the test of "skill >= 0.02" rejects at 0.05/5; never "shown".

## 2. Why this test (version 1, unchanged)

| Answer set used for the deciding test | Test | False "shown" (any of seven) at zero skill, looks 26, 39, 52 |
|---|---|---|
| 4-week windows only | t-test on cycle means, alpha 0.05 at each look | 0.122 |
| same | same, alpha 0.05 / 3 at each look (Holm inside each look) | **0.049** (0.044 at correlation 0.10, 0.052 at 0.50) |
| 4- and 13-week windows | t-test, Newey-West lag 4, alpha 0.05 / 3 | 0.106 |
| all windows incl. 52 weeks | t-test, Newey-West lag 14, alpha 0.05 / 3 | 0.348 |
| 4-week windows only | stationary block bootstrap of whole cycles, mean block 4 (the proposal's method), alpha 0.05 | 0.20 at the 26-cycle look alone (t-test: 0.065) |

With 13 to 52 cycles, overlapping windows and the block bootstrap say "shown" far too often when nothing is there. The
independent check confirmed this with its own model (bootstrap 0.12 at 13 cycles and 0.08-0.10 at 26 for one comparison
at a nominal 0.05; t-test 0.05-0.08) and found that 4-week windows of successive cycles overlap slightly (1-2 NYSE days in
about 30 of 52 cycles): the registered test therefore uses Newey-West lag 1 in every comparison (M10), and the size
holds in the check's model with that overlap built in.

## 3. Headline table (registered test; writer's model; correlation 0.30; 2,000 worlds per row)

Chance of each reading at the look. "Playbook" = range over the five cards (card 3 has the fewest answers, card 1 the
most). The single-playbook column "p below 0.05/3" is printed only: it is never a label.

| True skill | Reading | 26 cycles (Dec 2028) | 39 cycles (Dec 2029) | 52 cycles (Dec 2030) |
|---|---|---|---|---|
| 0 | any "shown" (comparison 1 or 3), at any of the three looks | 0.038 (all looks together) | | |
| 0 | comparison 1 "shown not to work" | 0.75 | 0.92 | 0.98 |
| 0 | pooled "shown not to work" | 0.76 | 0.93 | 0.98 |
| 0 | single playbook "shown not to work" (52 only) | - | - | 0.30-0.45 |
| 0.02 | comparison 1 "shown" | 0.23 | 0.37 | 0.48 |
| 0.02 | pooled "shown" | 0.28 | 0.43 | 0.56 |
| 0.02 (the bar) | any of the five playbooks falsely "shown not to work" (52 only) | - | - | 0.055 |
| 0.05 | comparison 1 "shown" | 0.70 | 0.88 | 0.96 |
| 0.05 | pooled "shown" | 0.76 | 0.91 | 0.98 |
| 0.05 | single playbook p below 0.05/3 (printed only) | 0.22-0.30 | 0.30-0.42 | 0.39-0.53 |
| 0.05 | any "shown not to work" | 0.00 | 0.00 | 0.00 |
| 0.10 | comparison 1 / pooled "shown" | 0.97 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 |
| 0.10 | single playbook p below 0.05/3 (printed only) | 0.40-0.57 | 0.57-0.75 | 0.71-0.88 |
| | answers counted: comparison 1 / one playbook (card 3 - card 1) / pooled | 753 / 156-234 / 883 | 1,130 / 234-351 / 1,325 | 1,507 / 312-468 / 1,767 |

"Shown, but below the useful size" occurred in at most 0.004 of worlds at any skill level.

## 4. What follows (written into PART4_DRAFT.md 4.8)

- Size that matters (convention): Brier skill 0.05; smallest useful edge 0.02.
- Deciding looks after 26, 39 and 52 cycles that ran on time (with cycle 1 on 2027-01-09: 2028-12-09, 2029-12-08,
  2030-12-07), each read once the 4-week answers of its cycles have resolved; a descriptive report after 13 cycles.
- Is a verdict reachable within two years? For the control against the base rates and for the five playbooks pooled:
  yes, with a chance of about two in three or more at skill 0.05 (section 6 gives the range). **For any single
  playbook: no** (0.20-0.40 at the first look in every model), so single playbooks carry no "shown" label and can only be
  found to add nothing, at the last look.

## 5. Sensitivity to the correlation inside a cycle (writer's model; 1,000 worlds)

| Reading at 26 cycles | rho 0.10 | rho 0.30 | rho 0.50 |
|---|---|---|---|
| any false "shown" over three looks (S = 0) | 0.044 | 0.038 | 0.041 |
| comparison 1 "shown", S = 0.05 | 0.72 | 0.70 | 0.63 |
| pooled "shown", S = 0.05 | 0.77 | 0.76 | 0.705 |
| single playbook p below 0.05/3, S = 0.05 | 0.22-0.29 | 0.22-0.30 | 0.20-0.28 |
| any single playbook falsely "shown not to work" at 52, S = 0.02 | 0.058 | 0.055 | 0.069 |

## 6. The range, with the independent check's models (S4)

The check (tools/forecast_power/check/, own seed, written without the writer's code) uses another forecaster model
(shrunk true chance plus run noise of 0.30), estimates the usual and trend rates from a simulated history, gives the
trend rate skill of its own, lets 7.5% of a cycle's shock leak into the next cycle, and runs once with forecasters' views
independent across events ("A") and once clustered by cycle ("B"). Its rows with the three level events left out and
"shown" under Holm over comparisons 1 and 3 (out/check_power_part4.txt and _clustered.txt, second part):

| True skill | Reading at 26 / 39 / 52 cycles | Writer (this file) | Check A | Check B |
|---|---|---|---|---|
| 0 | any false "shown" (1 or 3) over the three looks | 0.038 | 0.053 (0.020 with the trend leg) | 0.047 (0.021) |
| 0.02 | comparison 1 "shown" (against the usual rate) | 0.23 / 0.37 / 0.48 | 0.70 / 0.90 / 0.97 | 0.60 / 0.81 / 0.91 |
| 0.02 | pooled "shown" | 0.28 / 0.43 / 0.56 | 0.45 / 0.68 / 0.81 | 0.41 / 0.60 / 0.75 |
| 0.05 | comparison 1 "shown" (usual rate only) | 0.70 / 0.88 / 0.96 | 1.00 / 1.00 / 1.00 | 0.96 / 1.00 / 1.00 |
| 0.05 | comparison 1 "shown" (usual AND trend rate, p = max) | not simulated (trend = usual) | 0.93 / 0.99 / 1.00 | 0.88 / 0.97 / 1.00 |
| 0.05 | pooled "shown" | 0.76 / 0.91 / 0.98 | 0.97 / 1.00 / 1.00 | 0.93 / 0.99 / 1.00 |
| 0.05 | one playbook would clear 0.05/3 (never a label) | 0.22-0.30 / 0.30-0.42 / 0.39-0.53 | 0.26-0.40 / 0.45-0.63 / 0.62-0.81 (as drafted, 32 events) | 0.23-0.36 / 0.40-0.58 / 0.55-0.74 (as drafted) |
| 0 | one playbook "shown not to work" at 52 (0.05/5) | 0.30-0.45 | 0.21-0.28 (out/nw_final_look.txt) | |
| 0.02 | any of five falsely "shown not to work" at 52 | 0.055 | 0.075 | |

**Range to state (4.8 item 8; as corrected by the recheck, CHECK_PART4_REGISTRATION.md "RECHECK of the corrected draft", R2):**
false "shown" 0.02-0.05; at skill 0.05 and 26 cycles, comparison 1 0.63-0.91 and pooled 0.70-0.98; at 0.02, comparison 1
0.12-0.23 and pooled 0.28-0.44; a single playbook under the test a "shown" label would have needed (Holm over all
seven) clears in 0.08-0.40 of worlds at 26 cycles at skill 0.05, below an even chance in every model; its raw p falls
below 0.05 / 3 in 0.22-0.60 of worlds; at 52 cycles a playbook with no skill reads "shown not to work" with a chance of
0.18-0.48, and at the bar (0.02) any of the five does so falsely with a chance of 0.055-0.075. Comparison 1's "shown
not to work" uses Bonferroni over the two baselines (R1; the writer's simulation v2 used the smaller p: the recheck's
own simulation gives a false rate of 0.009-0.013 with Bonferroni against 0.020-0.029 with the smaller p).

The writer's model is the pessimistic end because its forecasters stay close to the base rate unless they see a large
part of the outcome; the check's forecasters move further from the base rate at the same skill. No data can settle which
is nearer the truth before the record starts.

## 7. Plain summary

On invented forecasts, with the rules as they will be registered, two years of four-weekly questions give between about
two chances in three and near certainty of telling whether the AI forecaster beats plain base rates by a fair margin,
and the same for the five investor playbooks taken together. They are not enough to judge any one playbook on its own:
that chance stays below one half at two years in every model tried, so a single playbook is never declared a winner and
can only be found to add nothing, at the four-year review. The chance of wrongly declaring success stays at about one in
twenty or less.
