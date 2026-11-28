# Recall test of the five revised recipes (eq_recall 1.2.1, job eq_recall_v3), 2026-11-28

Full output: eq_recall_v3_report.txt. Every v2 recipe was written in the registered one revision round after its
writer saw the v1 recall result, and is tested on the SAME purchases: not independent evidence (label on every block).
Gate as RECALL_SPEC_v1: lift >= 2.0, 90% lower end > 1.25, recall >= 25%, lift above the control and reference-book
baselines.

| Recipe | Recall v1 -> v2 | Base v1 -> v2 | Lift v1 -> v2 | 90% interval (v2) | Control lift (v2) | Ref-book lift | Gate v2 |
|---|---|---|---|---|---|---|---|
| Druckenmiller | 16.5% -> 35.3% | 9.8% -> 24.3% | 1.69 -> 1.45 | 1.24-1.68 | 1.06 | 1.13 | FAIL (lift) |
| Stahl (own set) | 39.3% -> 29.6% | 28.9% -> 24.1% | 1.36 -> 1.22 | 0.85-1.57 | 0.99 | 0.49 | FAIL |
| Hohn | 15.9% -> 38.5% | 7.1% -> 23.5% | 2.24 -> 1.64 | 1.32-1.96 | 0.96 | 1.26 | FAIL (lift) |
| Zlatev | 7.4% -> 19.4% | 3.5% -> 10.2% | 2.12 -> 1.89 | 1.29-2.48 | 1.10 | 1.84 | FAIL |
| Pilecki (version b only) | 18.6% -> 30.2% | 9.8% -> 17.4% | 1.89 -> 1.74 | 1.02-2.54 | 0.92 | 1.29 | FAIL |

Reported only: Stahl on the house set recall 36.1%, lift 1.32; full forms Druckenmiller not implemented, Stahl 1.46,
Hohn 1.87, Zlatev 2.76 (recall 6.6%), Pilecki 1.85.

## Registered diagnostics (did the loosened tests carry the passes?)
- Stahl: of 26 counted purchases that pass, 0 pass through "held by no index manager", 23 through low index ownership,
  3 through low analyst coverage only.
- Hohn: 1 of 35 passing purchases is a pre-2018 media stock (217 of 11,990 passes overall).
- Zlatev: 4 of 18 passing purchases need the year-3 EPS leg (315 of 2,203 passes overall).
- Pilecki: 2 of 13 passing purchases come only through the own-history cheapness leg, none of them dearer than half
  their group.

## Reading
Every revision raised recall where the writer loosened a test, but the base rate rose about as much: the lifts FELL for
all five. Loosening let in more of the investor's purchases and more of everything else in equal measure. Against the
control investors' purchases the v2 recipes pick at chance (lifts 0.92-1.10): what they select is ordinary stock, not
this investor's kind.

## Kill criterion (A10 item 9; pilot registered in A13 item 23)
Pilot = Kantesaria, Druckenmiller, Stahl. After their revision rounds: Kantesaria PASS (v2, not independent),
Druckenmiller FAIL, Stahl FAIL = **1 of 3. The kill criterion is met: no more recipes are written.** Investor work
turns analyst-led as the plan states (live memos, probabilities, kill criteria, forecasts scored over time).
