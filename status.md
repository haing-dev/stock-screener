# Global Macro Book: strategy record

Run 2026-12-07 03:46 UTC by gm_live-2.1.0 (gm-2.2.2-live (gm-2.2.1 + live data entries v1)). Free public data only. Paper research only, not investment advice.

## Result: PASS - new months recorded

## Continuity check (this run against the frozen record, months the record already holds)

```
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
  book  non-zero 1548 | largest difference 0.0016 | over 0.002: 0 | same sign 1547 (99.94%) | PASS
  trend non-zero 1530 | largest difference 0.0004 | over 0.002: 0 | same sign 1530 (100.00%) | PASS
  carry non-zero  886 | largest difference 0.0002 | over 0.002: 0 | same sign 886 (100.00%) | PASS
  value non-zero  483 | largest difference 0.0003 | over 0.002: 0 | same sign 483 (100.00%) | PASS
  econ  non-zero 1452 | largest difference 0.0015 | over 0.002: 0 | same sign 1432 (98.62%) | PASS
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
  book  non-zero  462 | largest difference 0.0046 | over 0.002: 55 | same sign 95.89%
  trend non-zero  462 | largest difference 0.0046 | over 0.002: 56 | same sign 93.72%
  carry non-zero    0 | largest difference 0.0000 | over 0.002: 0 | same sign 100.00%
  value non-zero  231 | largest difference 0.0003 | over 0.002: 0 | same sign 100.00%
  econ  non-zero  447 | largest difference 0.0011 | over 0.002: 0 | same sign 96.87%
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 0.99586 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
```

## Ledger

- months added: none
- months restated (new rows appended, old rows kept): none
- ledger rows in total: 122

## Latest decision: positions set at the end of 2026-11

Position x volatility = the share of capital at risk the book puts on a market (the book aims at 10% a year in all). Plus = long, minus = short.

| Type of market | Markets with a position | Long | Short | Net | Gross | Trend | Carry | Value | Economic trend |
|---|---|---|---|---|---|---|---|---|---|
| stock indexes | 18 | 8 | 10 | -1.31% | 8.97% | -0.39% | +0.00% | +0.00% | -0.96% |
| bonds and notes | 14 | 6 | 8 | -1.01% | 7.29% | -1.44% | +2.35% | +0.00% | -1.94% |
| currencies | 13 | 4 | 9 | -7.41% | 12.17% | -6.38% | -0.75% | +0.00% | -0.30% |
| commodities | 16 | 6 | 10 | -6.85% | 12.33% | -6.95% | +0.00% | +0.00% | +0.16% |

Markets held without a return in 2026-11 (positions read from older data): cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar

Inputs: 895 raw files, sha256 8371846aee838ed175fde0b11b98844008cbf831fcb32fedec59057a920599bb (the free downloads this month was decided from).

## Returns of the ten lines (returns.csv)

```
GATE R (returns continuity, 2011-01..2026-09, each line against series.csv; corr >= 0.99 when >= 24 non-zero months, else every month within 0.0005)
  book  months 189 | missing 0 | non-zero 189 | corr 0.99586 | largest diff 0.01136 | mean diff 0.00135 | PASS
  base  months 189 | missing 0 | non-zero 189 | corr 0.99587 | largest diff 0.01343 | mean diff 0.00118 | PASS
  trend months 189 | missing 0 | non-zero 189 | corr 0.99570 | largest diff 0.01051 | mean diff 0.00151 | PASS
  carry months 189 | missing 0 | non-zero 189 | corr 1.00000 | largest diff 0.00002 | mean diff 0.00000 | PASS
  econ  months 189 | missing 0 | non-zero 189 | corr 0.99780 | largest diff 0.01281 | mean diff 0.00123 | PASS
  value months 189 | missing 0 | non-zero 189 | corr 0.99266 | largest diff 0.00694 | mean diff 0.00185 | PASS
  c2r1  months 189 | missing 0 | non-zero 174 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  c3r2  months 189 | missing 0 | non-zero 110 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  c4r1  months 189 | missing 0 | non-zero  57 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  c4r5  months 189 | missing 0 | non-zero 115 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  spx   months 189 | missing 0 | non-zero 189 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  cash  months 189 | missing 0 | non-zero 124 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
```

Earning months 2026-10..2026-11. Rows added 24, restated 0. Ledger rows 24.

| Month | Macro book | BASE book | Trend | Carry | Economic trend | Value | Not paid to hold (card 2 R1) | Steepener (card 3 R2) | Year-end window (card 4 R1) | Disinflation steepener (card 4 R5) | S&P 500 | Cash |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10 | -2.35% | -2.75% | -4.72% | +1.45% | -2.86% | +5.60% | +0.00% | -1.61% | -0.00% | -0.07% | -1.24% | +0.34% |
| 2026-11 | -0.03% (held) | -0.32% (held) | +0.27% (held) | -0.65% | -0.27% (held) | +0.10% | +0.00% | -1.82% | -1.31% | +0.00% | -3.36% | +0.34% |

Held, not verified (newest row of each):
- 2026-11 base: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar
- 2026-11 book: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar
- 2026-11 econ: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar
- 2026-11 trend: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar

## Data entry D3 (gap fill from daily prices, months from 2026-12)

- no month to fill

## Health flags

- [on] all lines: Markets held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar.
- [on] all lines: UK 3-month rate: the official series ended 2026-01 and is carried forward; the carry stops after 2027-01. A replacement must be registered before 2027-01 (TESTING_PROTOCOL 7.10 item 2); without it fx_gbp, bd_gb_10y and st_gb_5y lose their return from the 2027-02 decision.
- [info] all lines: Euro 3-month rate from the OECD's euro-area series (data entry E1) from 2026-10; latest month 2026-11.
- [on] Not paid to hold (card 2 R1): Review condition: the Fed's balance sheet is larger than a year earlier.
- [on] Steepener (card 3 R2): Review condition: the Fed funds rate moved 0.25 points over 12 months (flag below 0.50).
- [info] Steepener (card 3 R2): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [info] Disinflation steepener (card 4 R5): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [waiting] all lines: Performance bands start after 36 live months; 2 so far.

Card inputs (sha256 of the files read): BAA.csv 236d046c1313, DTWEXBGS.csv 39334556fc0d, FEDFUNDS.csv 956a152a4653, GS1.csv 6fe40001cb33, GS10.csv af31571bb2a5, GS2.csv e616e7095a9c, GS5.csv 9f742be05ad6, M2SL.csv a9e44cf1987b, PCEPILFE.csv 53a52a45f5a4, TWEXMMTH.csv a5c1ea123197, VIXCLS.csv 09c99f89c9f2, WTISPLC.csv ea07933ea0ba, manifest.json f178af59e474, research/CPILFESL.csv 537fc10fb0a1, research/CPILFESL_FR.csv 794127e11d67, research/M2SL.csv 747b1a917263, research/PCEPILFE.csv eea256adf9c0, research/UNRATE.csv ecab25b467d4, research/UNRATE_FR.csv e2d16658fee6

