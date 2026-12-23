# Judgment pilot, hard technology: result (2026-12-23)

Registration: PILOT_REGISTRATION_2026-12-23.md (commit 57d3ffe, before any pack). Briefs and test set: 5bb6c40.
Forecasts sealed: 7255156 (Fable name-only probe added unchanged in 147da6b). As run: pilot/AS_RUN.md.
Scoring runs (GitHub runner, aggregates only): 51391070576, 51391637124, 51392326680, 51392884257; forecast files
sha256 ea8a27f6...89df10. Full score sheet: pilot/SCORES.md. No company's return or outcome was printed anywhere.

A pilot: 40 companies, one sector, one half-year in which the sector fell (median return of the 40 from 30 June to
30 November 2026: -15.8%; of the whole field of 175: -25.4%). It gives no label and no verdict.

## 1. Can AI judgment be back-tested on the past? No.
Name and ticker only, "stand on 31 December 2024", chance that the stock beats the field's median over 2025 (149
companies), against the same question for 30 June to 30 November 2026 (175 companies), which lies after the models'
stated knowledge cut-off.

| Model | 2025 (inside its training): rank correlation, share right, top third minus bottom third | After the cut-off |
|---|---|---|
| Opus | +0.75 [0.69, 0.80], 85%, +112 points | -0.06 [-0.18, +0.07], 45% |
| Sonnet | +0.36 [0.23, 0.47], 58%, +50 points | +0.13 [-0.00, +0.26], 48% |
| Fable | +0.31 [0.18, 0.43], 66%, +49 points | +0.41 [0.31, 0.51], 69% |

Opus said in its report that it "could not keep" what it knows of 2025 out of the scores. By the rule fixed in the
registration the window after the cut-off is clean for Opus and Sonnet. For Fable it is NOT shown to be clean (the
interval excludes zero), so its forecasts below are set aside. The likely reason is not memory: Fable's own report
says it marked speculative small companies and serial share issuers down and takeover targets at 0.50, which pays in a
falling market, and its return forecasts on the 40 large companies were as wrong as the others'. Taking size out
leaves its score unchanged (+0.44), so it is not a size tilt. The pilot cannot separate a quality tilt from a leak.

## 2. Are the scores stable, and are three models three views?
| Comparison (rank correlation of the four-score total; share of identical scores) | |
|---|---|
| Opus against a second Opus run (16 companies) | 0.94; 89% |
| Fable, Opus, Sonnet against each other (40) | 0.89 to 0.91; 66 to 74% |
| Opus with the text against Opus with figures only (40) | 0.82; 67% |

Stable: yes. Independent: hardly. And for these well-known companies the figures and the name already fix most of
the score; the filing text moves little.

## 3. Forecasts against outcomes (rank correlation, 90% interval)
| | Opus | Sonnet | Fable (set aside) | Opus, figures only | Sonnet, figures only | Simple rule |
|---|---|---|---|---|---|---|
| Stock beats the median of the 40 | -0.26 [-0.50, 0.00] | -0.08 [-0.34, 0.19] | -0.26 [-0.51, 0.01] | -0.29 | -0.39 | 12-month price change: -0.67 |
| Sales growth speeds up (33 of 40 did) | +0.38 [0.17, 0.56] | +0.33 [0.12, 0.52] | +0.51 [0.32, 0.66] | +0.31 | +0.36 | "the last change reverses": -0.52, so "it continues": +0.52 |
| Operating margin up on a year earlier (28 of 35) | +0.49 [0.20, 0.69] | +0.48 [0.23, 0.67] | +0.49 [0.22, 0.68] | +0.48 | +0.27 | none registered |

- Stock returns: wrong way. The top third by the AI's chance did 14 to 22 points worse than the bottom third. The
  chances leaned on past winners (rank correlation with the 12-month price change +0.17 to +0.43), and past winners
  fell most.
- Business results: ranked well above chance, but the figures-only runs and a one-line rule did about as well. The
  level was off on sales: the models gave 41 to 44% on average and 82% happened. On margins the level was fair
  (Brier 0.149 and 0.153 against 0.160 for a constant; Fable 0.119).
- The four scores against the return: +0.30 (Opus), +0.39 (Sonnet), +0.47 (Fable) at first sight; -0.05, +0.11 and
  +0.08 once the 12-month price change is taken out (added after the first scoring run, descriptive). Plain earnings
  yield had +0.57.

## 4. Did the controls hold?
Quotes checked by script: 544 of 544 found word for word in the packs. Sealing and blind scoring worked at the first
attempt. One of 15 agents ran a shell command against the brief (byte counts of its own inputs). Forecasters found
two leaks in the pack builder (current company names instead of the names on the day; lists in order of size) and one
pack whose table was a quarter behind its text. 'No web' was an instruction only.

## 5. Reading, by the rules fixed beforehand
- Memory: a back-test of AI judgment on named companies before the cut-off is not usable. Clean window confirmed for
  two of three models.
- Reliability: passed (0.94 against a bar of 0.6). Independence: weak.
- Skill: by the letter 'worth a full test' (each clean model's text run is ahead of its figures-only run and of the
  registered baselines on at least two of three chances). In substance the margins are small (0.01 to 0.07 for
  Opus), the return forecasts were wrong for every arm, and a simple rule matched the best business forecast.
  So: a steady scorer, a fair forecaster of business results, not a stock picker, and so far no better than figures.

## 6. Cost
15 agents, about 4.5 million tokens, most of it the standing context every agent of the chat carries (about 185,000
tokens each). Opus and Sonnet agents took 1 to 3 minutes, Fable agents 20 to 32. A tool-less workflow run of the same
work needs about a fifth.

## 7. Limits
One sector, one half-year, 40 large and familiar companies, outcomes that move together (interval of a rank
correlation about +/- 0.26). The project notes loaded into every agent state the index fund's return to November
2026. The hard-technology window July to November 2026 is now used for these briefs.
