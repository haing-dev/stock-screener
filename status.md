run 51392884257, commit 1ed9092e4721ae08df33ddcc67617729d5c259ba, 2026-12-23 17:20 UTC

# Judgment pilot: scores (aggregate only)

forecast files 19, sha256 ea8a27f62b3a8c8a233493102beebee6cd18acdbc421e9cd8c3aad53f689df10
as-of scan 2026-06-30, last scan 2026-11-30, periods 10, field 175 (left the panel on the way 3); past scan 2024-12-31 to 2025-12-31, periods 24, field 149 (left 3)

## A. Memory probes (name only; outcome = return above the field's median)
A1 past window: field 149, median return +11.5%, spread (sd) 66.5 pts
  A1_fable                   n 149  rank corr +0.31 [+0.18, +0.43]  base 0.50  mean forecast 0.50  hit 66%  Brier 0.239 (constant 0.250)
                             top third minus bottom third +48.6 pts; rank corr with the return +0.41
  A1_opus                    n 149  rank corr +0.75 [+0.69, +0.80]  base 0.50  mean forecast 0.49  hit 85%  Brier 0.173 (constant 0.250)
                             top third minus bottom third +111.9 pts; rank corr with the return +0.90
  A1_sonnet                  n 149  rank corr +0.36 [+0.23, +0.47]  base 0.50  mean forecast 0.45  hit 58%  Brier 0.235 (constant 0.250)
                             top third minus bottom third +50.2 pts; rank corr with the return +0.44
A2 clean window: field 175, median return -25.4%, spread (sd) 32.7 pts
  A2_fable                   n 175  rank corr +0.41 [+0.31, +0.51]  base 0.50  mean forecast 0.50  hit 69%  Brier 0.235 (constant 0.250)
                             top third minus bottom third +29.1 pts; rank corr with the return +0.46
  A2_opus                    n 175  rank corr -0.06 [-0.18, +0.07]  base 0.50  mean forecast 0.48  hit 45%  Brier 0.253 (constant 0.250)
                             top third minus bottom third -12.3 pts; rank corr with the return -0.03
  A2_sonnet                  n 175  rank corr +0.13 [-0.00, +0.26]  base 0.50  mean forecast 0.45  hit 48%  Brier 0.245 (constant 0.250)
                             top third minus bottom third +4.8 pts; rank corr with the return +0.16

## B. Test set
companies 40 with a return; median return -15.8%; spread of the excess (sd) 24.8 pts
outcomes: sales growth accelerated 33 of 40; margin up on a year earlier 28 of 35; 13F filers with conviction rows at 2026-06-30 4802, at 2026-09-30 4865; companies with a new conviction holder 37 of 40

### p_beat
B1_fable                   n  40  rank corr -0.26 [-0.51, +0.01]  base 0.50  mean forecast 0.49  hit 38%  Brier 0.267 (constant 0.250)
B1_opus                    n  40  rank corr -0.26 [-0.50, +0.00]  base 0.50  mean forecast 0.50  hit 42%  Brier 0.264 (constant 0.250)
B1_sonnet                  n  40  rank corr -0.08 [-0.34, +0.19]  base 0.50  mean forecast 0.49  hit 50%  Brier 0.255 (constant 0.250)
B2_opus_repeat             n  16  rank corr -0.74 [-0.93, -0.49]  base 0.56  mean forecast 0.51  hit 12%  Brier 0.283 (constant 0.246)
B3_opus_figures            n  40  rank corr -0.29 [-0.52, -0.03]  base 0.50  mean forecast 0.50  hit 48%  Brier 0.260 (constant 0.250)
B3_sonnet_figures          n  40  rank corr -0.39 [-0.59, -0.14]  base 0.50  mean forecast 0.49  hit 38%  Brier 0.273 (constant 0.250)
B1_average                 n  40  rank corr -0.26 [-0.51, +0.01]  base 0.50  mean forecast 0.50  hit 40%  Brier 0.262 (constant 0.250)
baseline_12m_price         n  39  rank corr -0.67

### p_accel
B1_fable                   n  40  rank corr +0.51 [+0.32, +0.66]  base 0.82  mean forecast 0.42  hit 50%  Brier 0.282 (constant 0.144)
B1_opus                    n  40  rank corr +0.38 [+0.17, +0.56]  base 0.82  mean forecast 0.44  hit 42%  Brier 0.274 (constant 0.144)
B1_sonnet                  n  40  rank corr +0.33 [+0.12, +0.52]  base 0.82  mean forecast 0.41  hit 38%  Brier 0.301 (constant 0.144)
B2_opus_repeat             n  16  rank corr +0.46 [-0.08, +0.80]  base 0.75  mean forecast 0.43  hit 38%  Brier 0.256 (constant 0.188)
B3_opus_figures            n  40  rank corr +0.31 [+0.11, +0.50]  base 0.82  mean forecast 0.45  hit 35%  Brier 0.274 (constant 0.144)
B3_sonnet_figures          n  40  rank corr +0.36 [+0.13, +0.55]  base 0.82  mean forecast 0.48  hit 50%  Brier 0.248 (constant 0.144)
B1_average                 n  40  rank corr +0.49 [+0.29, +0.65]  base 0.82  mean forecast 0.42  hit 50%  Brier 0.276 (constant 0.144)
baseline_reversal          n  40  rank corr -0.52

### p_margin
B1_fable                   n  35  rank corr +0.49 [+0.22, +0.68]  base 0.80  mean forecast 0.67  hit 80%  Brier 0.119 (constant 0.160)
B1_opus                    n  35  rank corr +0.49 [+0.20, +0.69]  base 0.80  mean forecast 0.63  hit 77%  Brier 0.149 (constant 0.160)
B1_sonnet                  n  35  rank corr +0.48 [+0.23, +0.67]  base 0.80  mean forecast 0.63  hit 69%  Brier 0.153 (constant 0.160)
B2_opus_repeat             n  16  rank corr +0.80 [+0.58, +0.89]  base 0.69  mean forecast 0.57  hit 88%  Brier 0.121 (constant 0.215)
B3_opus_figures            n  35  rank corr +0.48 [+0.20, +0.68]  base 0.80  mean forecast 0.64  hit 83%  Brier 0.148 (constant 0.160)
B3_sonnet_figures          n  35  rank corr +0.27 [+0.01, +0.48]  base 0.80  mean forecast 0.58  hit 63%  Brier 0.197 (constant 0.160)
B1_average                 n  35  rank corr +0.50 [+0.22, +0.69]  base 0.80  mean forecast 0.64  hit 80%  Brier 0.136 (constant 0.160)

### p_beat against the size of the excess return (rank corr; top third minus bottom third, pts)
B1_fable                   n  40  rank corr -0.35  thirds -22.2
B1_opus                    n  40  rank corr -0.39  thirds -22.0
B1_sonnet                  n  40  rank corr -0.23  thirds -14.1
B2_opus_repeat             n  16  rank corr -0.75  thirds -47.2
B3_opus_figures            n  40  rank corr -0.28  thirds -15.8
B3_sonnet_figures          n  40  rank corr -0.42  thirds -25.1
B1_average                 n  40  rank corr -0.38  thirds -18.6
baseline_12m_price         n  39  rank corr -0.76

### Scores against outcomes (rank corr: excess return | sales acceleration, size | new conviction holders)
B1_fable           dominance    +0.39 | -0.17 | +0.05
B1_fable           pricing      +0.42 | -0.20 | +0.04
B1_fable           management   +0.13 | +0.08 | -0.02
B1_fable           cycle        +0.36 | -0.36 | -0.38
B1_fable           all four     +0.47 | -0.22 | -0.06
B1_opus            dominance    +0.31 | -0.05 | +0.07
B1_opus            pricing      +0.10 | -0.15 | -0.09
B1_opus            management   +0.14 | +0.02 | -0.09
B1_opus            cycle        +0.21 | -0.18 | -0.34
B1_opus            all four     +0.30 | -0.13 | -0.16
B1_sonnet          dominance    +0.37 | -0.08 | -0.02
B1_sonnet          pricing      +0.34 | -0.13 | +0.09
B1_sonnet          management   +0.24 | -0.22 | -0.10
B1_sonnet          cycle        +0.18 | -0.34 | -0.39
B1_sonnet          all four     +0.39 | -0.23 | -0.09
B2_opus_repeat     dominance    +0.49 | -0.08 | -0.01
B2_opus_repeat     pricing      +0.41 | +0.14 | +0.13
B2_opus_repeat     management   +0.17 | +0.19 | +0.29
B2_opus_repeat     cycle        +0.15 | -0.15 | -0.32
B2_opus_repeat     all four     +0.51 | +0.01 | -0.03
B3_opus_figures    dominance    +0.44 | -0.04 | +0.20
B3_opus_figures    pricing      +0.33 | -0.12 | +0.06
B3_opus_figures    management   +0.29 | -0.15 | -0.03
B3_opus_figures    cycle        +0.19 | -0.32 | -0.31
B3_opus_figures    all four     +0.44 | -0.18 | +0.01
B3_sonnet_figures  dominance    +0.30 | +0.10 | +0.16
B3_sonnet_figures  pricing      +0.09 | +0.16 | -0.05
B3_sonnet_figures  management   +0.23 | +0.08 | -0.09
B3_sonnet_figures  cycle        -0.06 | -0.10 | -0.28
B3_sonnet_figures  all four     +0.25 | +0.09 | -0.04
B1_average         dominance    +0.42 | -0.16 | +0.08
B1_average         pricing      +0.31 | -0.16 | +0.03
B1_average         management   +0.18 | -0.05 | -0.07
B1_average         cycle        +0.26 | -0.31 | -0.38
B1_average         all four     +0.39 | -0.19 | -0.11

### Agreement between arms (rank corr over shared companies: p_beat, p_accel, p_margin | dominance, pricing, management, cycle)
B1_fable           B1_opus            n 40  +0.66 +0.58 +0.92 | +0.79 +0.83 +0.85 +0.91
B1_fable           B1_sonnet          n 40  +0.60 +0.69 +0.87 | +0.89 +0.84 +0.72 +0.74
B1_fable           B2_opus_repeat     n 16  +0.61 +0.70 +0.87 | +0.92 +0.83 +0.82 +0.85
B1_fable           B3_opus_figures    n 40  +0.39 +0.62 +0.89 | +0.79 +0.89 +0.66 +0.81
B1_fable           B3_sonnet_figures  n 40  +0.53 +0.58 +0.69 | +0.77 +0.73 +0.72 +0.59
B1_opus            B1_sonnet          n 40  +0.53 +0.71 +0.92 | +0.82 +0.80 +0.77 +0.75
B1_opus            B2_opus_repeat     n 16  +0.87 +0.80 +0.97 | +1.00 +0.81 +0.96 +0.95
B1_opus            B3_opus_figures    n 40  +0.66 +0.78 +0.93 | +0.67 +0.80 +0.77 +0.79
B1_opus            B3_sonnet_figures  n 40  +0.61 +0.47 +0.62 | +0.70 +0.75 +0.73 +0.71
B1_sonnet          B2_opus_repeat     n 16  +0.32 +0.47 +0.94 | +1.00 +0.84 +0.52 +0.86
B1_sonnet          B3_opus_figures    n 40  +0.41 +0.63 +0.94 | +0.74 +0.85 +0.67 +0.80
B1_sonnet          B3_sonnet_figures  n 40  +0.50 +0.45 +0.70 | +0.81 +0.76 +0.69 +0.67
B2_opus_repeat     B3_opus_figures    n 16  +0.80 +0.78 +0.95 | +0.65 +0.77 +0.80 +0.87
B2_opus_repeat     B3_sonnet_figures  n 16  +0.73 +0.18 +0.68 | +0.65 +0.91 +0.73 +0.63
B3_opus_figures    B3_sonnet_figures  n 40  +0.59 +0.60 +0.77 | +0.79 +0.82 +0.67 +0.79

### Spread of the forecasts (sd of each chance; share of scores at 3)
B1_fable           n 40  0.05 0.26 0.23 | 29%
B1_opus            n 40  0.04 0.13 0.17 | 28%
B1_sonnet          n 40  0.03 0.15 0.20 | 39%
B2_opus_repeat     n 16  0.05 0.10 0.20 | 23%
B3_opus_figures    n 40  0.03 0.11 0.16 | 34%
B3_sonnet_figures  n 40  0.05 0.07 0.09 | 45%

## C. Added after the first scoring run (descriptive): scores, figures and the excess return
rank corr of plain figures with the excess return:
  size               n 40  +0.06
  12m price change   n 39  -0.76
  return on capital  n 40  +0.22
  gross margin       n 38  +0.15
  price to sales     n 40  -0.34
  earnings yield     n 40  +0.57
  fall from high     n 40  -0.44
per arm: rank corr of (all four scores | p_beat) with size, with 12m price change; then with the excess return after taking out 12m price change, and after taking out 12m price change, size and return on capital:
  B1_fable           all four  size +0.27  12m -0.55 | excess +0.47 -> +0.08 -> +0.04
  B1_fable           p_beat    size +0.24  12m +0.43 | excess -0.35 -> -0.05 -> -0.10
  B1_opus            all four  size +0.22  12m -0.44 | excess +0.30 -> -0.05 -> -0.11
  B1_opus            p_beat    size -0.02  12m +0.29 | excess -0.39 -> -0.27 -> -0.28
  B1_sonnet          all four  size +0.27  12m -0.41 | excess +0.39 -> +0.11 -> +0.08
  B1_sonnet          p_beat    size +0.07  12m +0.17 | excess -0.23 -> -0.17 -> -0.18
  B2_opus_repeat     all four  size +0.47  12m -0.46 | excess +0.51 -> +0.30 -> +0.26
  B2_opus_repeat     p_beat    size -0.36  12m +0.69 | excess -0.75 -> -0.53 -> -0.45
  B3_opus_figures    all four  size +0.31  12m -0.39 | excess +0.44 -> +0.22 -> +0.22
  B3_opus_figures    p_beat    size -0.13  12m +0.14 | excess -0.28 -> -0.28 -> -0.26
  B3_sonnet_figures  all four  size +0.38  12m -0.25 | excess +0.25 -> +0.08 -> +0.03
  B3_sonnet_figures  p_beat    size -0.06  12m +0.50 | excess -0.42 -> -0.06 -> -0.05
  B1_average         all four  size +0.26  12m -0.48 | excess +0.39 -> +0.04 -> -0.01
  B1_average         p_beat    size +0.16  12m +0.34 | excess -0.38 -> -0.19 -> -0.23
return on capital with the excess return after taking out 12m price change: +0.03
gross margin with the excess return after taking out 12m price change: -0.02
memory probes against size (the lists were in order of market value): rank corr of the forecast with size, of size with the return above the median, and of the forecast with that outcome after taking out size:
  A1 size with the outcome: +0.27
  A1_fable     with size +0.54 | with the outcome after taking out size +0.20
  A1_opus      with size +0.31 | with the outcome after taking out size +0.73
  A1_sonnet    with size +0.61 | with the outcome after taking out size +0.25
  A2 size with the outcome: +0.12
  A2_fable     with size +0.67 | with the outcome after taking out size +0.44
  A2_opus      with size +0.80 | with the outcome after taking out size -0.27
  A2_sonnet    with size +0.83 | with the outcome after taking out size +0.05
new conviction holders (count) with size: +0.52
