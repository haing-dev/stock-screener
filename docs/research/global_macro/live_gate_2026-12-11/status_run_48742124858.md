# Global Macro Book: strategy record

Run 2026-12-11 08:24 UTC by gm_live-2.3.0 (gm-2.2.2-live (gm-2.2.1 + live data entries v1)). Free public data only. Paper research only, not investment advice.

## Result: FAIL - nothing written

Why:
- book: 18 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0161)
- trend: 18 of 1551 market-months differ from the PC export by more than 0.002 (largest 0.0161)

Nothing was added to the ledger. The page keeps showing the latest decision on file.

## Continuity check (this run against the frozen record, months the record already holds)

```
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
  book  non-zero 1548 | largest difference 0.0161 | over 0.002: 18 | same sign 1535 (99.16%) | FAIL
  trend non-zero 1530 | largest difference 0.0161 | over 0.002: 18 | same sign 1516 (99.08%) | FAIL
  carry non-zero  886 | largest difference 0.0002 | over 0.002: 0 | same sign 886 (100.00%) | PASS
  value non-zero  483 | largest difference 0.0003 | over 0.002: 0 | same sign 483 (100.00%) | PASS
  econ  non-zero 1450 | largest difference 0.0015 | over 0.002: 0 | same sign 1432 (98.76%) | PASS
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
  book  non-zero  462 | largest difference 0.0046 | over 0.002: 55 | same sign 95.89%
  trend non-zero  462 | largest difference 0.0046 | over 0.002: 56 | same sign 93.72%
  carry non-zero    0 | largest difference 0.0000 | over 0.002: 0 | same sign 100.00%
  value non-zero  231 | largest difference 0.0003 | over 0.002: 0 | same sign 100.00%
  econ  non-zero  447 | largest difference 0.0011 | over 0.002: 0 | same sign 96.87%
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 0.99417 (needs >= 0.99) | PASS
GATE CONTINUITY: FAIL
```

## Returns of the ten lines (returns.csv)

```
GATE R (returns continuity, 2011-01..2026-09, each line against series.csv; corr >= 0.99 when >= 24 non-zero months, else every month within 0.0005)
  book  months 189 | missing 0 | non-zero 189 | corr 0.99417 | largest diff 0.01076 | mean diff 0.00156 | PASS
  base  months 189 | missing 0 | non-zero 189 | corr 0.99508 | largest diff 0.01329 | mean diff 0.00127 | PASS
  trend months 189 | missing 0 | non-zero 189 | corr 0.99222 | largest diff 0.01979 | mean diff 0.00188 | PASS
  carry months 189 | missing 0 | non-zero 189 | corr 1.00000 | largest diff 0.00002 | mean diff 0.00000 | PASS
  econ  months 189 | missing 0 | non-zero 189 | corr 0.99633 | largest diff 0.03194 | mean diff 0.00154 | PASS
  value months 189 | missing 0 | non-zero 189 | corr 0.99266 | largest diff 0.00694 | mean diff 0.00185 | PASS
  c2r1  months 189 | missing 0 | non-zero 174 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  c3r2  months 189 | missing 0 | non-zero 110 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  c4r1  months 189 | missing 0 | non-zero  57 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  c4r5  months 189 | missing 0 | non-zero 115 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  spx   months 189 | missing 0 | non-zero 189 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  cash  months 189 | missing 0 | non-zero 124 | corr 1.00000 | largest diff 0.00000 | mean diff 0.00000 | PASS
  risk  months 189 | missing 0 | non-zero 189 | corr 0.99426 | largest diff 0.01361 | mean diff 0.00230 | PASS
```

Earning months 2026-10..2026-10. Rows added 1, restated 5. Ledger rows 30.

| Month | Macro book | BASE book | Trend | Carry | Economic trend | Value | Not paid to hold (card 2 R1) | Steepener (card 3 R2) | Year-end window (card 4 R1) | Disinflation steepener (card 4 R5) | S&P 500 | Cash |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10 | -2.44% (held) | -2.83% (held) | -4.85% (held) | +1.45% | -2.86% | +5.60% | +0.00% | -1.61% | -0.00% | -0.07% | -1.27% | +0.36% |
| 2026-11 | -0.03% (held) | -0.32% (held) | +0.27% (held) | -0.65% | -0.27% (held) | +0.10% | +0.00% | -1.82% | -1.31% | +0.00% | -3.36% | +0.34% |

Held, not verified (newest row of each):
- 2026-10 risk: the positions continuity check (GATE CONTINUITY) failed this run
- 2026-10 base: the positions continuity check (GATE CONTINUITY) failed this run
- 2026-10 book: the positions continuity check (GATE CONTINUITY) failed this run
- 2026-10 trend: the positions continuity check (GATE CONTINUITY) failed this run
- 2026-11 base: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar
- 2026-11 book: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar
- 2026-11 econ: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar
- 2026-11 trend: held without a return in 2026-11: cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar

## The eleventh line 'risk' (shadow: lowered the 1975-2010 Sharpe by more than the 0.10 margin)

Rules written in December 2026 after seeing 1975-2026; these months are not a test.

- 2026-10 (before the rules were written): -4.22%, held, not verified - the positions continuity check (GATE CONTINUITY) failed this run

## Data entry D3 (gap fill from daily prices, months from 2026-12)

- no month to fill

## Health flags

- [on] all lines: Data behind: the latest complete month is 2026-10, but 2026-11 has ended.
- [on] all lines: The positions continuity check failed this run; no new decision was recorded.
- [on] all lines: UK 3-month rate: the official series ended 2026-01 and is carried forward to 2027-01. No registered replacement (D2, three attempts): from the 2027-02 decision fx_gbp, bd_gb_10y and st_gb_5y hold no position (registered fallback, gm/CHANGES.md D2 third attempt, item 4).
- [info] all lines: Euro 3-month rate from the OECD's euro-area series (data entry E1) from 2026-10; latest month 2026-11.
- [on] Not paid to hold (card 2 R1): Review condition: the Fed's balance sheet is larger than a year earlier.
- [on] Steepener (card 3 R2): Review condition: the Fed funds rate moved 0.25 points over 12 months (flag below 0.50).
- [info] Steepener (card 3 R2): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [info] Disinflation steepener (card 4 R5): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [waiting] all lines: Performance bands start after 36 live months; 2 so far.

Card inputs (sha256 of the files read): BAA.csv 236d046c1313, DTWEXBGS.csv 11baf67da02f, FEDFUNDS.csv 956a152a4653, GS1.csv 6fe40001cb33, GS10.csv af31571bb2a5, GS2.csv e616e7095a9c, GS5.csv 9f742be05ad6, M2SL.csv a9e44cf1987b, PCEPILFE.csv 53a52a45f5a4, TWEXMMTH.csv a5c1ea123197, VIXCLS.csv 53b9e2889b76, WTISPLC.csv ea07933ea0ba, manifest.json 21ee90f3c01d, research/CPILFESL.csv 7b0cc34688c9, research/CPILFESL_FR.csv 3c8d7114d3db, research/M2SL.csv 747b1a917263, research/PCEPILFE.csv eea256adf9c0, research/UNRATE.csv ecab25b467d4, research/UNRATE_FR.csv e2d16658fee6

