# Situations inputs run 47766652696 (finished 2026-12-07 06:50 UTC, job success)

Galt step: success
run date 2026-12-07
fetch exit 0
score.py exit 0
galt_admit.py exit 0 (2 = G1)
Galt record already committed (0bbbab910db63982e55bf09a2ca3dee327679979, 2026-12-07 05:11:01 +0000); T00 not re-run

## fetch.log (last 60 lines)
```
situations fetch: 84 ok, 7 failed ['CPALTT01GBM661N', 'CPALTT01DEM661N', 'CPALTT01JPM661N', 'CPALTT01CAM661N', 'CPALTT01AUM661N', 'CPALTT01AUQ661N', 'LBMA_GOLD_PM']
```

## runner.log (last 60 lines)
```
|---|---|---|---|---|
| spx | 1950-01 | 1960-03 | 1960-06 | 1960-12 |
| tech | 1950-01 | 1960-03 | 1960-06 | 1960-12 |
| banks | 1950-01 | 1960-03 | 1960-06 | 1960-12 |
| cons_disc | 1950-01 | 1960-03 | 1960-06 | 1960-12 |
| energy | 1950-01 | 1960-03 | 1960-06 | 1960-12 |
| small | 1950-01 | 1960-03 | 1960-06 | 1960-12 |
| tsy_long | 1953-05 | 1963-06 | 1963-09 | 1964-03 |
| hy | 1980-02 | 1990-03 | 1990-06 | 1990-12 |
| gold | 1950-02 | 1960-03 | 1960-06 | 1960-12 |
| oil | 1950-02 | 1960-03 | 1960-06 | 1960-12 |
| dollar | 1973-02 | 1983-03 | 1983-06 | 1983-12 |
| non_us | 1975-01 | 1985-02 | 1985-05 | 1985-11 |
| em | 1989-07 | 1999-08 | 1999-11 | 2000-05 |
| commod | 1950-01 | 1960-03 | 1960-06 | 1960-12 |

## Fund first months (investable marking)

{"us_stocks": "1993-02", "small": "2000-06", "XLK": "1999-01", "XLF": "1999-01", "XLE": "1999-01", "XLV": "1999-01", "XLY": "1999-01", "XLP": "1999-01", "XLI": "1999-01", "XLB": "1999-01", "XLU": "1999-01", "XLRE": "2015-11", "XLC": "2018-07", "non_us": "2001-09", "em": "2003-05", "tsy_1_3": "2002-08", "tsy_7_10": "2002-08", "tsy_20": "2002-08", "tbills": null, "gold": "2004-12", "commod": "2006-03"}

## First-day returns missing (month-end execution in those months)

| asset | months with a monthly return | of which without a first-day return |
|---|---|---|
| us_stocks | 923 | 0 |
| small | 923 | 0 |
| XLK | 923 | 0 |
| XLF | 923 | 0 |
| XLE | 923 | 0 |
| XLV | 923 | 0 |
| XLY | 923 | 0 |
| XLP | 923 | 0 |
| XLI | 923 | 0 |
| XLB | 923 | 0 |
| XLU | 923 | 0 |
| XLRE | 923 | 0 |
| XLC | 923 | 0 |
| non_us | 623 | 186 |
| em | 449 | 166 |
| tsy_1_3 | 883 | 105 |
| tsy_7_10 | 883 | 105 |
| tsy_20 | 883 | 286 |
| tbills | 923 | 0 |
| gold | 922 | 658 |
| commod | 923 | 674 |

Foreign scores: 20 columns; countries with a return series: ['GB', 'DE', 'JP', 'CA', 'AU'].

## Foreign scores per country (2.10; first..last scored month, count)

| country | CPI source | return months | y10_speed | y10_12m | realyield | vol |
|---|---|---|---|---|---|---|
| GB | FRED CPALTT01GBM659N 1956-02..2025-06; OECD growth over 1 year where FRED has none 2025-07..2026-11 | 1975-01..2025-12 (612) | 1970-04..2026-11 (680) | 1971-01..2026-11 (671) | 1970-01..2026-11 (683) | 1985-05..2025-12 (488) |
| DE | FRED CPALTT01DEM659N 1956-02..2025-06; OECD growth over 1 year where FRED has none 2025-07..2026-11 | 1975-01..2025-12 (612) | 1966-08..2026-11 (724) | 1967-05..2026-11 (715) | 1966-05..2026-11 (727) | 1985-05..2025-12 (488) |
| JP | FRED CPALTT01JPM659N 1956-02..2021-09 | 1975-01..2025-12 (612) | 1999-04..2026-11 (332) | 2000-01..2026-11 (323) | 1999-01..2021-09 (273) | 1985-05..2025-12 (488) |
| CA | FRED CPALTT01CAM659N 1950-01..2025-06; OECD growth over 1 year where FRED has none 2025-07..2026-11 | 1977-01..2025-12 (588) | 1965-04..2026-11 (740) | 1966-01..2026-11 (731) | 1965-01..2026-11 (743) | 1987-05..2025-12 (464) |
| AU | FRED CPALTT01AUQ659N 1950-01..2025-07; OECD growth over 1 year (quarterly) where FRED has none 2025-08..2026-11 | 1975-01..2025-12 (612) | 1979-10..2026-11 (566) | 1980-07..2026-11 (557) | 1979-07..2026-11 (569) | 1985-05..2025-12 (488) |

Macro Compass frozen line: present (5.0.2).
inputs written to situations_out in 12 s. STOPPED before any outcome.
```

## truncation.log (last 60 lines)
```
cut 1985-06-30: PASS
cut 1990-12-31: PASS
cut 1995-06-30: PASS
cut 2000-12-31: PASS
cut 2005-06-30: PASS
cut 2008-09-30: PASS
cut 2010-12-31: PASS
cut 2018-06-30: PASS
TRUNCATION PASS at all 8 dates
```

## s17_inputs.log (last 60 lines)
```
French size section title: 'Average Firm Size'
S11 weight row: mean |weights x returns of t+1 - market of t+1| row t 0.00069, row t+1 0.00045 -> row t+1 used for a state at t (last month falls back to row t)
written situations_out/mon_s17_inputs.py 586 kB
```
