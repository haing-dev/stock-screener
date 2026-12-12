# Triage run 48974250370
event: schedule · step: auto · history_years: 2 · finished: 2026-12-12 12:29 UTC
job status: success

```
Triage steps: mark, exits, build, site
== mark
Mark-to-market: 2026-12-11 (12675 closes)
== exits
Exits: 0 replaced with the last close (45 lookups); 45 still at -30%
== build
Triage build over 46 months (2025-01-15 .. 2026-11-30)
  events through 2025-12-31: hidden 532, emerging 189, core 259
  events through 2026-11-30: hidden 1091, emerging 383, core 530
  13F covered through 2026-08-31 (244894 conviction positions); insider data sets through 2026-09-30
  hidden: 1091 events, 499 with a full year, overdone 232, close 283, justified 552, tbu 24
  emerging: 383 events, 181 with a full year, overdone 111, close 181, justified 83, tbu 8
  core: 530 events, 247 with a full year, overdone 216, close 228, justified 69, tbu 17
  live calls: 248 before, 0 new
== site
Site: 2004 events in 3 triages -> /home/runner/work/stock-screener/stock-screener/triage_site
```

## Built data
scans ['2025-01-15', '2026-11-30'] · prices to 2026-12-11
- hidden: 1091 events, 499 with a full year, {'overdone': 232, 'close': 283, 'justified': 552, 'tbu': 24}
- emerging: 383 events, 181 with a full year, {'overdone': 111, 'close': 181, 'justified': 83, 'tbu': 8}
- core: 530 events, 247 with a full year, {'overdone': 216, 'close': 228, 'justified': 69, 'tbu': 17}

### hidden
- overdone: n 109, median 20.9%, mean 34.8%, similar 26.6%, index 22.4%, beat similar 51%
- close: n 124, median 17.5%, mean 38.0%, similar 26.1%, index 20.2%, beat similar 48%
- justified: n 266, median 15.6%, mean 44.7%, similar 37.0%, index 20.3%, beat similar 44%
- regression overdone: 20 months, alpha 23.5%/yr (t 3.25), betas {'Mkt-RF': [0.65, 5.4], 'SMB': [1.4, 6.9], 'HML': [-0.64, -2.0], 'RMW': [0.37, 1.8], 'CMA': [0.29, 1.4], 'UMD': [-0.34, -2.2]}
- regression close: 20 months, alpha 20.3%/yr (t 3.09), betas {'Mkt-RF': [0.94, 4.2], 'SMB': [0.96, 3.6], 'HML': [-0.66, -1.7], 'RMW': [0.16, 0.9], 'CMA': [0.2, 0.4], 'UMD': [-0.06, -0.4]}
- regression justified: 20 months, alpha 20.6%/yr (t 1.92), betas {'Mkt-RF': [1.07, 3.7], 'SMB': [0.32, 1.3], 'HML': [-0.26, -0.6], 'RMW': [-0.66, -4.3], 'CMA': [-0.29, -0.8], 'UMD': [-0.11, -0.6]}
- regression long_short: 20 months, alpha 2.4%/yr (t 0.23), betas {'Mkt-RF': [-0.42, -1.4], 'SMB': [1.08, 3.8], 'HML': [-0.38, -1.0], 'RMW': [1.02, 4.7], 'CMA': [0.57, 1.4], 'UMD': [-0.22, -1.1]}
- cell trend: green (168, -0.5) red (282, -10.0) n/a 0
- cell fcf: green (158, 3.0) red (194, -12.4) n/a 16
- cell ev_ebit: green (95, -3.3) red (118, -0.5) n/a 232
- cell roic: green (98, -12.6) red (316, -4.4) n/a 26
- cell sales: green (341, -5.1) red (60, -15.2) n/a 44
- cell insider: green (84, -7.6) red (210, -8.2) n/a 0
- cell funds: green (215, -0.8) red None n/a 0
- cell top: green None red None n/a 0

### emerging
- overdone: n 54, median 29.5%, mean 36.4%, similar 21.1%, index 27.0%, beat similar 54%
- close: n 94, median 6.8%, mean 20.4%, similar 21.1%, index 24.2%, beat similar 49%
- justified: n 33, median 19.2%, mean 31.2%, similar 18.3%, index 28.9%, beat similar 55%
- regression overdone: 20 months, alpha 2.9%/yr (t 0.25), betas {'Mkt-RF': [1.26, 6.1], 'SMB': [0.5, 1.3], 'HML': [0.54, 1.1], 'RMW': [-0.21, -1.1], 'CMA': [0.63, 1.3], 'UMD': [-0.06, -0.4]}
- regression close: 20 months, alpha 2.8%/yr (t 0.39), betas {'Mkt-RF': [0.85, 6.1], 'SMB': [0.49, 2.9], 'HML': [0.23, 0.7], 'RMW': [0.14, 1.4], 'CMA': [0.34, 1.9], 'UMD': [0.11, 1.4]}
- regression justified: 20 months, alpha 34.5%/yr (t 2.8), betas {'Mkt-RF': [0.67, 4.9], 'SMB': [2.17, 10.4], 'HML': [-0.83, -2.1], 'RMW': [-0.03, -0.1], 'CMA': [0.28, 0.6], 'UMD': [0.57, 2.7]}
- regression long_short: 20 months, alpha -24.0%/yr (t -2.5), betas {'Mkt-RF': [0.58, 2.3], 'SMB': [-1.67, -3.5], 'HML': [1.36, 3.3], 'RMW': [-0.18, -0.7], 'CMA': [0.34, 1.5], 'UMD': [-0.63, -3.4]}
- cell own: green None red None n/a 181
- cell peers: green (181, 2.4) red None n/a 0
- cell growth: green (42, 8.5) red (66, 1.9) n/a 2
- cell recent: green (70, 1.6) red (58, 3.0) n/a 0
- cell oplev: green (105, 0.6) red (58, 3.1) n/a 2
- cell gm: green (88, -12.2) red (21, 9.3) n/a 29
- cell dilution: green (135, 5.1) red (15, -17.9) n/a 7
- cell insider: green (18, -4.2) red (85, 3.1) n/a 0
- cell funds: green (77, 3.1) red None n/a 0
- cell top: green None red None n/a 0

### core
- overdone: n 108, median 14.1%, mean 18.5%, similar 19.4%, index 19.0%, beat similar 43%
- close: n 109, median 7.9%, mean 30.6%, similar 20.8%, index 19.2%, beat similar 46%
- justified: n 30, median 19.4%, mean 36.2%, similar 19.5%, index 18.1%, beat similar 53%
- regression overdone: 20 months, alpha 5.7%/yr (t 0.99), betas {'Mkt-RF': [0.77, 4.1], 'SMB': [0.41, 1.5], 'HML': [0.09, 0.4], 'RMW': [0.18, 1.1], 'CMA': [0.11, 0.6], 'UMD': [-0.03, -0.2]}
- regression close: 20 months, alpha -3.3%/yr (t -0.41), betas {'Mkt-RF': [1.19, 5.1], 'SMB': [-0.35, -0.6], 'HML': [1.07, 2.0], 'RMW': [-0.08, -0.3], 'CMA': [0.44, 1.4], 'UMD': [0.03, 0.2]}
- regression justified: 20 months, alpha 21.0%/yr (t 2.31), betas {'Mkt-RF': [0.37, 2.1], 'SMB': [1.75, 4.3], 'HML': [-1.38, -3.5], 'RMW': [0.3, 2.0], 'CMA': [1.36, 6.9], 'UMD': [0.27, 2.2]}
- regression long_short: 20 months, alpha -12.9%/yr (t -1.33), betas {'Mkt-RF': [0.39, 1.9], 'SMB': [-1.35, -5.3], 'HML': [1.47, 4.9], 'RMW': [-0.13, -0.9], 'CMA': [-1.25, -4.2], 'UMD': [-0.3, -2.0]}
- cell own: green None red None n/a 247
- cell peers: green (247, -4.4) red None n/a 0
- cell roic: green (86, -7.8) red (99, -9.0) n/a 4
- cell persist: green (91, -5.8) red (110, -4.5) n/a 1
- cell growth: green (154, -4.9) red (17, 12.2) n/a 0
- cell conversion: green (154, -9.3) red (22, 28.7) n/a 30
- cell trend: green (174, -5.8) red (40, -5.8) n/a 0
- cell insider: green (13, 12.9) red (95, -1.8) n/a 0
- cell funds: green (159, 0.4) red None n/a 0
- cell top: green None red None n/a 0
