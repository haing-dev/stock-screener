# Global Macro Book: strategy record (DRY RUN: nothing recorded, nothing stored)

Run 2026-12-12 10:42 UTC by gm_live-2.4.1-d4 (gm-2.2.2-live (gm-2.2.1 + live data entries v1)). Free public data only. Paper research only, not investment advice.

## Result: PASS - new months would be recorded (DRY RUN: nothing was recorded)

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

- months that would be added: none
- months that would be restated (new rows would be appended, old rows kept): 2026-11
- ledger rows in total if recorded: 183

## Latest decision: positions set at the end of 2026-11

Position x volatility = the share of capital at risk the book puts on a market (the book aims at 10% a year in all). Plus = long, minus = short.

| Type of market | Markets with a position | Long | Short | Net | Gross | Trend | Carry | Value | Economic trend |
|---|---|---|---|---|---|---|---|---|---|
| stock indexes | 18 | 7 | 11 | -2.12% | 8.66% | -1.14% | +0.00% | +0.00% | -1.00% |
| bonds and notes | 14 | 6 | 8 | -1.02% | 7.36% | -1.44% | +2.37% | +0.00% | -1.96% |
| currencies | 13 | 4 | 9 | -6.60% | 12.30% | -5.50% | -0.75% | +0.00% | -0.31% |
| commodities | 16 | 4 | 12 | -9.20% | 12.40% | -9.36% | +0.00% | +0.00% | +0.16% |

Inputs: 895 raw files, sha256 7c5a672009720c7bf0feb7fdf0d955b917354c12acec7a7dbfe5fa470afbd46f (the free downloads this month was decided from).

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
  risk  months 189 | missing 0 | non-zero 189 | corr 0.99582 | largest diff 0.01301 | mean diff 0.00198 | PASS
```

Earning months 2026-10..2026-11. Rows that would be added 1, that would be restated 10. Ledger rows if recorded 41.

| Month | Macro book | BASE book | Trend | Carry | Economic trend | Value | Not paid to hold (card 2 R1) | Steepener (card 3 R2) | Year-end window (card 4 R1) | Disinflation steepener (card 4 R5) | S&P 500 | Cash |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10 | -2.36% | -2.75% | -4.72% | +1.45% | -2.86% | +5.60% | +0.00% | -1.61% | -0.00% | -0.07% | -1.27% | +0.36% |
| 2026-11 | +1.08% | +0.42% | +1.43% | -0.08% | -0.24% | +0.59% | +0.00% | -1.82% | -1.31% | +0.00% | -3.36% | +0.34% |

## The eleventh line 'risk' (shadow: lowered the 1975-2010 Sharpe by more than the 0.10 margin)

Rules written in December 2026 after seeing 1975-2026; these months are not a test.

- 2026-10 (before the rules were written-restated): -4.13%, official - data entry D4
- 2026-11 (before the rules were written): +1.47%, official

## Data entry D3 (gap fill from daily prices, months from 2026-12)

- no month to fill

## Price store (data entry D4)

```
Positions gate on the rebuilt files (deciding): PASS
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-10):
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
Old beside new, per line (earning month: method before D4 = fresh downloads alone with D3 as registered / D4 = rebuilt files):
  2026-10: book -2.4376% / -2.3551%; base -2.8348% / -2.7501%; trend -4.8481% / -4.7215%; carry +1.4494% / +1.4494%; econ -2.8603% / -2.8603%; value +5.6019% / +5.6019%; c2r1 +0.0000% / +0.0000%; c3r2 -1.6145% / -1.6145%; c4r1 -0.0039% / -0.0039%; c4r5 -0.0741% / -0.0741%; spx -1.2661% / -1.2661%; cash +0.3600% / +0.3600%; risk -4.2195% / -4.1286%
  2026-11: book +0.7927% / +1.0842%; base +0.2376% / +0.4234%; trend +0.9623% / +1.4350%; carry -0.0797% / -0.0797%; econ -0.1592% / -0.2447%; value +0.5920% / +0.5920%; c2r1 +0.0000% / +0.0000%; c3r2 -1.8167% / -1.8167%; c4r1 -1.3109% / -1.3109%; c4r5 +0.0000% / +0.0000%; spx -3.3603% / -3.3603%; cash +0.3433% / +0.3433%; risk +1.1299% / +1.4698%
  2026-12: book +0.2169% / +0.0728%; base +0.0961% / -0.1028%; trend +0.0560% / -0.1080%; carry +1.2935% / +1.2935%; econ -0.4145% / -0.4241%; value -0.6841% / -0.6841%; c2r1 +0.0000% / +0.0000%; c3r2 -0.6956% / -0.6956%; c4r1 -0.0065% / -0.0065%; c4r5 -0.7308% / -0.7308%; spx n/a / n/a; cash n/a / n/a; risk +0.0915% / -0.0533%
## Price store (data entry D4, gm_store-1.0.1)
store commit read: 0c0cfe8c827166ff4faa13427f7ab0aed1acdb6d | manifest sha256 fbc99b7a8fea7a8ee59418cc1188ca872eb85c992e6dd13863f7f3b07eef96c1
months up to 2026-09 from the store only; later months: kind F (16 front futures) from the daily file's last close of the month, else the monthly bar; kind B (62) from the monthly bar x k
values to store this run (settled months the store does not hold): 156
  Y_000001_SS.csv: 2026-10 3599.01709 (monthly bar), 2026-11 3674.491943 (monthly bar)
  Y_AUDUSD_X.csv: 2026-10 0.7031 (monthly bar), 2026-11 0.66477 (monthly bar)
  Y_BNO.csv: 2026-10 71.389999 (monthly bar), 2026-11 59.41 (monthly bar)
  Y_BRL_X.csv: 2026-10 5.4372 (monthly bar), 2026-11 5.5576 (monthly bar)
  Y_BZ_F.csv: 2026-10 117.639999 (daily close), 2026-11 95.660004 (daily close)
  Y_CAD_X.csv: 2026-10 1.3973 (monthly bar), 2026-11 1.42525 (monthly bar)
  Y_CHF_X.csv: 2026-10 0.8237 (monthly bar), 2026-11 0.83657 (monthly bar)
  Y_CL_F.csv: 2026-10 104.120003 (daily close), 2026-11 82.400002 (daily close)
  Y_CNY_X.csv: 2026-10 6.661 (monthly bar), 2026-11 6.664 (monthly bar)
  Y_CORN.csv: 2026-10 17.34 (monthly bar), 2026-11 17.26 (monthly bar)
  Y_CPER.csv: 2026-10 38.990002 (monthly bar), 2026-11 32.98 (monthly bar)
  Y_CT_F.csv: 2026-10 77.830002 (daily close), 2026-11 81.959999 (daily close)
  Y_EURUSD_X.csv: 2026-10 1.120699 (monthly bar), 2026-11 1.093326 (monthly bar)
  Y_EWA.csv: 2026-10 29.540001 (monthly bar), 2026-11 27.93 (monthly bar)
  Y_EWC.csv: 2026-10 60.619999 (monthly bar), 2026-11 57.630001 (monthly bar)
  Y_EWG.csv: 2026-10 41.880001 (monthly bar), 2026-11 40.220001 (monthly bar)
  Y_EWH.csv: 2026-10 22.52 (monthly bar), 2026-11 22.360001 (monthly bar)
  Y_EWJ.csv: 2026-10 92.910004 (monthly bar), 2026-11 89.93 (monthly bar)
  Y_EWQ.csv: 2026-10 42.240002 (monthly bar), 2026-11 42.27 (monthly bar)
  Y_EWT.csv: 2026-10 101.110001 (monthly bar), 2026-11 90.910004 (monthly bar)
  Y_EWU.csv: 2026-10 47.830002 (monthly bar), 2026-11 46.639999 (monthly bar)
  Y_EWW.csv: 2026-10 74.470001 (monthly bar), 2026-11 73.5 (monthly bar)
  Y_EWY.csv: 2026-10 152.889999 (monthly bar), 2026-11 144.75 (monthly bar)
  Y_EWZ.csv: 2026-10 32.459999 (monthly bar), 2026-11 33.27 (monthly bar)
  Y_EZA.csv: 2026-10 61.779999 (monthly bar), 2026-11 60.57 (monthly bar)
  Y_EZU.csv: 2026-10 65.160004 (monthly bar), 2026-11 63.75 (monthly bar)
  Y_FXI.csv: 2026-10 33.080002 (monthly bar), 2026-11 31.780001 (monthly bar)
  Y_GBPUSD_X.csv: 2026-10 1.33985 (monthly bar), 2026-11 1.30965 (monthly bar)
  Y_GC_F.csv: 2026-10 3898.899902 (daily close), 2026-11 3665.800049 (daily close)
  Y_GLD.csv: 2026-10 355.779999 (monthly bar), 2026-11 332.149994 (monthly bar)
  Y_HG_F.csv: 2026-10 6.4585 (daily close), 2026-11 5.462 (daily close)
  Y_HO_F.csv: 2026-10 4.7905 (daily close), 2026-11 3.6458 (daily close)
  Y_INDA.csv: 2026-10 47.720001 (monthly bar), 2026-11 53.43 (monthly bar)
  Y_INR_X.csv: 2026-10 94.703499 (monthly bar), 2026-11 92.987999 (monthly bar)
  Y_IWM.csv: 2026-10 279.329987 (monthly bar), 2026-11 273.600006 (monthly bar)
  Y_JPY_X.csv: 2026-10 157.574997 (monthly bar), 2026-11 159.561005 (monthly bar)
  Y_KC_F.csv: 2026-10 287.200012 (daily close), 2026-11 272.700012 (daily close)
  Y_KRW_X.csv: 2026-10 1324.52002 (monthly bar), 2026-11 1331.469971 (monthly bar)
  Y_LE_F.csv: 2026-10 224.0 (daily close), 2026-11 223.5 (daily close)
  Y_MCHI.csv: 2026-10 49.07 (monthly bar), 2026-11 47.75 (monthly bar)
  Y_MXN_X.csv: 2026-10 18.7721 (monthly bar), 2026-11 19.639879 (monthly bar)
  Y_NG_F.csv: 2026-10 2.898 (daily close), 2026-11 3.383 (daily close)
  Y_NOKUSD_X.csv: 2026-10 0.108631 (monthly bar), 2026-11 0.101965 (monthly bar)
  Y_NZDUSD_X.csv: 2026-10 0.5645 (monthly bar), 2026-11 0.546218 (monthly bar)
  Y_PL_F.csv: 2026-10 1438.0 (daily close), 2026-11 1300.099976 (daily close)
  Y_PPLT.csv: 2026-10 13.01 (monthly bar), 2026-11 11.86 (monthly bar)
  Y_QQQ.csv: 2026-10 690.48999 (monthly bar), 2026-11 658.150024 (monthly bar)
  Y_RB_F.csv: 2026-10 3.312 (daily close), 2026-11 2.4342 (daily close)
  Y_SB_F.csv: 2026-10 19.360001 (daily close), 2026-11 18.68 (daily close)
  Y_SEKUSD_X.csv: 2026-10 0.101815 (monthly bar), 2026-11 0.097433 (monthly bar)
  Y_SI_F.csv: 2026-10 49.097 (daily close), 2026-11 42.917999 (daily close)
  Y_SLV.csv: 2026-10 44.599998 (monthly bar), 2026-11 38.799999 (monthly bar)
  Y_SPY.csv: 2026-10 755.719971 (monthly bar), 2026-11 732.919983 (monthly bar)
  Y_UNG.csv: 2026-10 9.08 (monthly bar), 2026-11 9.52 (monthly bar)
  Y_USO.csv: 2026-10 168.830002 (monthly bar), 2026-11 137.470001 (monthly bar)
  Y_WEAT.csv: 2026-10 22.200001 (monthly bar), 2026-11 21.389999 (monthly bar)
  Y_ZAR_X.csv: 2026-10 16.692499 (monthly bar), 2026-11 17.347521 (monthly bar)
  Y_ZC_F.csv: 2026-10 447.75 (daily close), 2026-11 440.5 (daily close)
  Y_ZS_F.csv: 2026-10 1222.25 (daily close), 2026-11 1261.0 (daily close)
  Y_ZW_F.csv: 2026-10 603.5 (daily close), 2026-11 560.5 (daily close)
  Y__AXJO.csv: 2026-10 8908.099609 (monthly bar), 2026-11 8929.0 (monthly bar)
  Y__BSESN.csv: 2026-10 74459.53125 (monthly bar), 2026-11 85021.023438 (monthly bar)
  Y__BVSP.csv: 2026-10 167922.0 (monthly bar), 2026-11 178348.0 (monthly bar)
  Y__FCHI.csv: 2026-10 7969.419922 (monthly bar), 2026-11 8150.109863 (monthly bar)
  Y__FTSE.csv: 2026-10 10729.799805 (monthly bar), 2026-11 10695.200195 (monthly bar)
  Y__GDAXI.csv: 2026-10 25818.210938 (monthly bar), 2026-11 25373.679688 (monthly bar)
  Y__GSPC.csv: 2026-10 7580.069824 (monthly bar), 2026-11 7344.72998 (monthly bar)
  Y__GSPTSE.csv: 2026-10 35620.0 (monthly bar), 2026-11 34950.800781 (monthly bar)
  Y__HSI.csv: 2026-10 23294.419922 (monthly bar), 2026-11 22902.429688 (monthly bar)
  Y__IXIC.csv: 2026-10 25437.0 (monthly bar), 2026-11 24479.210938 (monthly bar)
  Y__JN0U_JO.csv: 2026-10 6396.029785 (monthly bar), 2026-11 6231.160156 (monthly bar)
  Y__KS11.csv: 2026-10 5730.740234 (monthly bar), 2026-11 5221.169922 (monthly bar)
  Y__MXX.csv: 2026-10 69779.203125 (monthly bar), 2026-11 71948.0 (monthly bar)
  Y__N225.csv: 2026-10 63290.109375 (monthly bar), 2026-11 60070.75 (monthly bar)
  Y__NSEI.csv: 2026-10 23053.099609 (monthly bar), 2026-11 26150.550781 (monthly bar)
  Y__RUT.csv: 2026-10 2811.840088 (monthly bar), 2026-11 2751.26001 (monthly bar)
  Y__STOXX50E.csv: 2026-10 6131.310059 (monthly bar), 2026-11 6092.089844 (monthly bar)
  Y__TWII.csv: 2026-10 45211.828125 (monthly bar), 2026-11 41119.550781 (monthly bar)
k (kind B, where |k - 1| > 1e-06; range of store / fresh over the common months of the six-month window):
  none
kind F daily files (match with the store up to 2026-09, needs 95% within 0.5%):
  Y_BZ_F.csv 100.0% over 197 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_CL_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_CT_F.csv 100.0% over 321 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_GC_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_HG_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_HO_F.csv 100.0% over 267 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_KC_F.csv 100.0% over 275 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_LE_F.csv 100.0% over 262 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_NG_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_PL_F.csv 100.0% over 285 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_RB_F.csv 100.0% over 266 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_SB_F.csv 100.0% over 273 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_SI_F.csv 100.0% over 268 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZC_F.csv 100.0% over 269 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZS_F.csv 100.0% over 267 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
  Y_ZW_F.csv 100.0% over 269 months -> daily close used | new months 2026-10,2026-11,2026-12; daily close where the bar is missing: 2026-11
files named (no fresh month, missing or unreadable fresh file): none
settled months still without a value (open; stored by the first later run that has one): none
fresh download against the store, months up to 2026-09 (value where the store has none / none where the store has one / more than 0.5% away):
  Y_CT_F.csv 0 / 46 / 0
Y files not among the 78, read as fetched (198): research/Y_6A_F.csv, research/Y_6B_F.csv, research/Y_6C_F.csv, research/Y_6E_F.csv, research/Y_6J_F.csv, research/Y_6M_F.csv, research/Y_6N_F.csv, research/Y_6S_F.csv, research/Y_ACWI.csv, research/Y_ACWX.csv, research/Y_AGG.csv, research/Y_ARGT.csv, research/Y_ARS_X.csv, research/Y_ASEA.csv, research/Y_BIL.csv, research/Y_BIZD.csv, research/Y_BKLN.csv, research/Y_BND.csv, research/Y_BNDX.csv, research/Y_BTAL.csv, research/Y_BTC_USD.csv, research/Y_BWX.csv, research/Y_CC_F.csv, research/Y_CEW.csv, research/Y_COPX.csv, research/Y_CTA.csv, research/Y_DBA.csv, research/Y_DBB.csv, research/Y_DBC.csv, research/Y_DBE.csv, research/Y_DBMF.csv, research/Y_DBO.csv, research/Y_DXJ.csv, research/Y_DX_Y_NYB.csv, research/Y_ECH.csv, research/Y_EDEN.csv, research/Y_EDV.csv, research/Y_EEM.csv, research/Y_EFA.csv, research/Y_EIDO.csv, research/Y_EIS.csv, research/Y_EMB.csv, research/Y_EMLC.csv, research/Y_EMXC.csv, research/Y_ENOR.csv, research/Y_ENZL.csv, research/Y_EPHE.csv, research/Y_EPI.csv, research/Y_EPU.csv, research/Y_ES_F.csv, research/Y_EWD.csv, research/Y_EWI.csv, research/Y_EWK.csv, research/Y_EWL.csv, research/Y_EWM.csv, research/Y_EWN.csv, research/Y_EWO.csv, research/Y_EWP.csv, research/Y_EWS.csv, research/Y_EWZS.csv, research/Y_FLBR.csv, research/Y_FLOT.csv, research/Y_FTSEMIB_MI.csv, research/Y_FXA.csv, research/Y_FXB.csv, research/Y_FXC.csv, research/Y_FXE.csv, research/Y_FXF.csv, research/Y_FXY.csv, research/Y_GDXJ.csv, research/Y_GSG.csv, research/Y_HE_F.csv, research/Y_HYG.csv, research/Y_IAU.csv, research/Y_IBB.csv, research/Y_IEF.csv, research/Y_IEI.csv, research/Y_ILF.csv, research/Y_IWD.csv, research/Y_IWF.csv, research/Y_JETS.csv, research/Y_JNK.csv, research/Y_KE_F.csv, research/Y_KMLM.csv, research/Y_KSA.csv, research/Y_KWEB.csv, research/Y_LIT.csv, research/Y_LQD.csv, research/Y_LTPZ.csv, research/Y_MBB.csv, research/Y_MDY.csv, research/Y_MTUM.csv, research/Y_NKD_F.csv, research/Y_NORW.csv, research/Y_NQ_F.csv, research/Y_OSEBX_OL.csv, research/Y_PA_F.csv, research/Y_PDBC.csv, research/Y_PSI20_LS.csv, research/Y_PSP.csv, research/Y_PSQ.csv, research/Y_QUAL.csv, research/Y_REMX.csv, research/Y_RSP.csv, research/Y_RTY_F.csv, research/Y_SCHP.csv, research/Y_SGOV.csv, research/Y_SH.csv, research/Y_SHV.csv, research/Y_SHY.csv, research/Y_SIL.csv, research/Y_SOXX.csv, research/Y_SPHB.csv, research/Y_SPLV.csv, research/Y_STIP.csv, research/Y_SVXY.csv, research/Y_TAIL.csv, research/Y_TBF.csv, research/Y_THD.csv, research/Y_TIP.csv, research/Y_TLH.csv, research/Y_TLT.csv, research/Y_TRY_X.csv, research/Y_TUR.csv, research/Y_UDN.csv, research/Y_URA.csv, research/Y_USMV.csv, research/Y_UUP.csv, research/Y_VGK.csv, research/Y_VIXY.csv, research/Y_VNM.csv, research/Y_VNQ.csv, research/Y_VTIP.csv, research/Y_VWO.csv, research/Y_VXX.csv, research/Y_XBI.csv, research/Y_XHB.csv, research/Y_XLF.csv, research/Y_XLK.csv, research/Y_XLY.csv, research/Y_XOP.csv, research/Y_YM_F.csv, research/Y_ZB_F.csv, research/Y_ZF_F.csv, research/Y_ZL_F.csv, research/Y_ZM_F.csv, research/Y_ZN_F.csv, research/Y_ZROZ.csv, research/Y_ZT_F.csv, research/Y__AEX.csv, research/Y__ATX.csv, research/Y__BFX.csv, research/Y__IBEX.csv, research/Y__IRX.csv, research/Y__MOVE.csv, research/Y__NZ50.csv, research/Y__OMX.csv, research/Y__OMXC25.csv, research/Y__SKEW.csv, research/Y__SSMI.csv, research/Y__TNX.csv, research/Y__TYX.csv, research/Y__VIX.csv, research/Y__VIX3M.csv, Y_DBC.csv, Y_DX_Y_NYB.csv, Y_FXE.csv, Y_FXF.csv, Y_FXY.csv, Y_GDX.csv, Y_HYG.csv, Y_IEF.csv, Y_IGV.csv, Y_ITA.csv, Y_ITB.csv, Y_IYR.csv, Y_IYT.csv, Y_KBE.csv, Y_KIE.csv, Y_KRE.csv, Y_SHY.csv, Y_SMH.csv, Y_SOXX.csv, Y_TIP.csv, Y_TLT.csv, Y_UUP.csv, Y_VIX.csv, Y_VOX.csv, Y_XBI.csv, Y_XLB.csv, Y_XLE.csv, Y_XLI.csv, Y_XLP.csv, Y_XLU.csv, Y_XLV.csv, Y_XLY.csv, Y_XME.csv, Y_XRT.csv
sha256 of the fresh Y files (moved out of the raw folder):
sha256 of the daily D files (read as fetched):
sha256 of the rebuilt files:
next months that start on a Sunday (a missing monthly futures bar is expected there): 2027-08, 2028-10, 2029-04, 2029-07
running count of rule changes made after a result: 11
```

## Health flags

- [on] all lines: UK 3-month rate: the official series ended 2026-01 and is carried forward to 2027-01. No registered replacement (D2, three attempts): from the 2027-02 decision fx_gbp, bd_gb_10y and st_gb_5y hold no position (registered fallback, gm/CHANGES.md D2 third attempt, item 4).
- [info] all lines: Euro 3-month rate from the OECD's euro-area series (data entry E1) from 2026-10; latest month 2026-11.
- [on] Not paid to hold (card 2 R1): Review condition: the Fed's balance sheet is larger than a year earlier.
- [on] Steepener (card 3 R2): Review condition: the Fed funds rate moved 0.25 points over 12 months (flag below 0.50).
- [info] Steepener (card 3 R2): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [info] Disinflation steepener (card 4 R5): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [waiting] all lines: Performance bands start after 36 live months; 2 so far.
- [info] all lines: Monthly prices of the 78 Yahoo files come from our own append-only store (data entry D4): months up to 2026-09 are the frozen inputs; the 16 front futures take each new month-end price from their daily closes. Next months that start on a Sunday, where Yahoo's monthly futures bars are often missing: 2027-08, 2028-10, 2029-04, 2029-07.

Card inputs (sha256 of the files read): BAA.csv 236d046c1313, DTWEXBGS.csv 11baf67da02f, FEDFUNDS.csv 956a152a4653, GS1.csv 6fe40001cb33, GS10.csv af31571bb2a5, GS2.csv e616e7095a9c, GS5.csv 9f742be05ad6, M2SL.csv a9e44cf1987b, PCEPILFE.csv 53a52a45f5a4, TWEXMMTH.csv a5c1ea123197, VIXCLS.csv 1f505fe3309f, WTISPLC.csv ea07933ea0ba, manifest.json 363c0a34c6d4, research/CPILFESL.csv 7b0cc34688c9, research/CPILFESL_FR.csv 3c8d7114d3db, research/M2SL.csv 747b1a917263, research/PCEPILFE.csv eea256adf9c0, research/UNRATE.csv ecab25b467d4, research/UNRATE_FR.csv e2d16658fee6

