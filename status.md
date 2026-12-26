# Triage run 51889790690
event: schedule · step: auto · history_years: 2 · finished: 2026-12-26 03:24 UTC
job status: success

```
Triage steps: mark, exits, build, site
== mark
Mark-to-market: 2026-12-24 (12444 closes)
== exits
Exits: 0 replaced with the last close (45 lookups); 45 still at -30%
== build
Triage build over 46 months (2025-01-15 .. 2026-11-30)
  events through 2025-12-31: hidden 532, emerging 189, core 259
  events through 2026-11-30: hidden 1091, emerging 383, core 530
  13F covered through 2026-11-30 (268586 conviction positions); insider data sets through 2026-09-30
  hidden: 1091 events, 499 with a full year, overdone 243, close 289, justified 559, tbu 0
  emerging: 383 events, 181 with a full year, overdone 115, close 185, justified 83, tbu 0
  core: 530 events, 247 with a full year, overdone 225, close 235, justified 70, tbu 0
  live calls: 297 before, 0 new
== site
Site: 2004 events in 3 triages -> /home/runner/work/stock-screener/stock-screener/triage_site
```

## Built data
scans ['2025-01-15', '2026-11-30'] · prices to 2026-12-24
- hidden: 1091 events, 499 with a full year, {'overdone': 243, 'close': 289, 'justified': 559, 'tbu': 0}
- emerging: 383 events, 181 with a full year, {'overdone': 115, 'close': 185, 'justified': 83, 'tbu': 0}
- core: 530 events, 247 with a full year, {'overdone': 225, 'close': 235, 'justified': 70, 'tbu': 0}

### hidden
- overdone: n 109, median 20.9%, mean 34.8%, similar 26.6%, index 22.4%, beat similar 51%
- close: n 124, median 17.5%, mean 38.0%, similar 26.1%, index 20.2%, beat similar 48%
- justified: n 266, median 15.6%, mean 44.7%, similar 37.0%, index 20.3%, beat similar 44%
- regression overdone: 21 months, alpha 25.7%/yr (t 3.18), betas {'Mkt-RF': [0.7, 6.2], 'SMB': [1.44, 6.5], 'HML': [-0.64, -1.9], 'RMW': [0.37, 1.8], 'CMA': [0.2, 0.9], 'UMD': [-0.35, -2.4]}
- regression close: 21 months, alpha 19.6%/yr (t 2.79), betas {'Mkt-RF': [0.99, 4.0], 'SMB': [0.96, 3.5], 'HML': [-0.53, -1.2], 'RMW': [0.15, 0.7], 'CMA': [-0.03, -0.1], 'UMD': [-0.09, -0.6]}
- regression justified: 21 months, alpha 15.0%/yr (t 1.34), betas {'Mkt-RF': [1.05, 3.5], 'SMB': [0.24, 1.2], 'HML': [-0.12, -0.2], 'RMW': [-0.68, -4.1], 'CMA': [-0.42, -1.1], 'UMD': [-0.14, -0.8]}
- regression long_short: 21 months, alpha 9.4%/yr (t 0.86), betas {'Mkt-RF': [-0.35, -1.1], 'SMB': [1.19, 5.2], 'HML': [-0.52, -1.2], 'RMW': [1.04, 5.3], 'CMA': [0.61, 1.4], 'UMD': [-0.22, -1.1]}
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
- regression overdone: 21 months, alpha 0.7%/yr (t 0.06), betas {'Mkt-RF': [1.25, 6.2], 'SMB': [0.45, 1.1], 'HML': [0.59, 1.1], 'RMW': [-0.18, -1.0], 'CMA': [0.55, 1.3], 'UMD': [-0.05, -0.3]}
- regression close: 21 months, alpha 3.6%/yr (t 0.49), betas {'Mkt-RF': [0.86, 6.6], 'SMB': [0.51, 3.0], 'HML': [0.23, 0.7], 'RMW': [0.17, 1.6], 'CMA': [0.27, 1.9], 'UMD': [0.13, 1.7]}
- regression justified: 21 months, alpha 38.9%/yr (t 3.01), betas {'Mkt-RF': [0.72, 4.1], 'SMB': [2.2, 6.6], 'HML': [-0.83, -1.5], 'RMW': [-0.05, -0.1], 'CMA': [0.38, 0.7], 'UMD': [0.48, 2.2]}
- regression long_short: 21 months, alpha -28.1%/yr (t -2.55), betas {'Mkt-RF': [0.53, 1.8], 'SMB': [-1.76, -2.7], 'HML': [1.42, 2.4], 'RMW': [-0.13, -0.5], 'CMA': [0.17, 0.4], 'UMD': [-0.53, -2.7]}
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
- regression overdone: 21 months, alpha 6.8%/yr (t 1.13), betas {'Mkt-RF': [0.78, 4.3], 'SMB': [0.41, 1.4], 'HML': [0.1, 0.4], 'RMW': [0.19, 1.1], 'CMA': [0.09, 0.5], 'UMD': [-0.03, -0.2]}
- regression close: 21 months, alpha -3.4%/yr (t -0.39), betas {'Mkt-RF': [1.2, 5.4], 'SMB': [-0.39, -0.7], 'HML': [1.09, 2.0], 'RMW': [0.0, 0.0], 'CMA': [0.48, 1.8], 'UMD': [0.05, 0.3]}
- regression justified: 21 months, alpha 20.5%/yr (t 1.96), betas {'Mkt-RF': [0.44, 2.4], 'SMB': [1.73, 4.2], 'HML': [-1.39, -3.8], 'RMW': [0.29, 1.7], 'CMA': [1.06, 4.2], 'UMD': [0.26, 2.0]}
- regression long_short: 21 months, alpha -11.5%/yr (t -1.06), betas {'Mkt-RF': [0.34, 1.3], 'SMB': [-1.32, -5.8], 'HML': [1.5, 4.9], 'RMW': [-0.1, -0.8], 'CMA': [-0.97, -3.0], 'UMD': [-0.29, -2.0]}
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
