# Global Macro Book: monthly paper portfolio

Run 2026-12-03 20:30 UTC by gm_live-1.2.0. Book: the A2-final book gm-2.0.4-candidate-x1 (rules frozen; positions set at a month-end, traded at the close of the next NYSE day). Free public data only. Paper research only, not investment advice.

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

- months added: 2026-10 (first recorded in this run), 2026-11 (first recorded in this run)
- months restated (new rows appended, old rows kept): none
- ledger rows in total: 122

## Latest decision: positions set at the end of 2026-11

Position x volatility = the share of capital at risk the book puts on a market (the book aims at 10% a year in all). Plus = long, minus = short.

| Type of market | Markets with a position | Long | Short | Net | Gross | Trend | Carry | Value | Economic trend |
|---|---|---|---|---|---|---|---|---|---|
| stock indexes | 18 | 8 | 10 | -1.33% | 8.99% | -0.39% | +0.00% | +0.00% | -0.96% |
| bonds and notes | 14 | 6 | 8 | -1.00% | 7.30% | -1.44% | +2.35% | +0.00% | -1.94% |
| currencies | 13 | 4 | 9 | -7.42% | 12.20% | -6.38% | -0.75% | +0.00% | -0.30% |
| commodities | 16 | 6 | 10 | -6.85% | 12.33% | -6.95% | +0.00% | +0.00% | +0.16% |

Markets held without a return in 2026-11 (positions read from older data): cm_cattle, cm_coffee, cm_gasoline, cm_heatoil, cm_soybeans, cm_sugar

Inputs: 894 raw files, sha256 7d26aa098a94a9b9956250a29aea231f9ebba43bdd2bae96e8de2d7515d3a252 (the free downloads this month was decided from).
