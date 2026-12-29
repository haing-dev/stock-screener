# Global Macro Book: strategy record (DRY RUN: nothing recorded, nothing stored)

Run 2026-12-28 19:39 UTC by gm_live-2.6.2-d4 (gm-2.2.2-live (gm-2.2.1 + live data entries v1)). Free public data only. Paper research only, not investment advice.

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
- ledger rows in total if recorded: 244

## Latest decision: positions set at the end of 2026-11

Position x volatility = the share of capital at risk the book puts on a market (the book aims at 10% a year in all). Plus = long, minus = short.

| Type of market | Markets with a position | Long | Short | Net | Gross | Trend | Carry | Value | Economic trend |
|---|---|---|---|---|---|---|---|---|---|
| stock indexes | 18 | 7 | 11 | -2.12% | 8.66% | -1.14% | +0.00% | +0.00% | -0.98% |
| bonds and notes | 14 | 6 | 8 | -1.03% | 7.23% | -1.44% | +2.37% | +0.00% | -1.96% |
| currencies | 13 | 4 | 9 | -6.60% | 12.30% | -5.50% | -0.75% | +0.00% | -0.31% |
| commodities | 16 | 4 | 12 | -9.20% | 12.40% | -9.36% | +0.00% | +0.00% | +0.16% |

Inputs: 897 raw files, sha256 883de59d27bb3a6338c664bad52c9edadd90a0ab6e918a1834235553c3d4f14b (the free downloads this month was decided from).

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
  risk2 months 189 | missing 0 | non-zero 189 | corr 0.99598 | largest diff 0.01316 | mean diff 0.00192 | PASS
```

Earning months 2026-10..2026-11. Rows that would be added 2, that would be restated 6. Ledger rows if recorded 49.

| Month | Macro book | BASE book | Trend | Carry | Economic trend | Value | Not paid to hold (card 2 R1) | Steepener (card 3 R2) | Year-end window (card 4 R1) | Disinflation steepener (card 4 R5) | S&P 500 | Cash |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10 | -2.36% | -2.75% | -4.72% | +1.45% | -2.86% | +5.60% | +0.00% | -1.61% | -0.00% | -0.07% | -1.27% | +0.36% |
| 2026-11 | +1.13% | +0.49% | +1.45% | -0.06% | -0.15% | +0.60% | +0.00% | -1.82% | -1.31% | +0.00% | -3.36% | +0.34% |

## The eleventh line 'risk' (shadow: lowered the 1975-2010 Sharpe by more than the 0.10 margin)

Rules written in December 2026 after seeing 1975-2026; these months are not a test.

- 2026-10 (before the rules were written-restated): -4.13%, official - data entry D4
- 2026-11 (before the rules were written): +1.47%, official

## The twelfth line 'risk2'

Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it earned less per unit of risk than the main book, by more than the 0.10 we allow. We picked it in December 2026 after seeing how the first version and each of its three rules did on old data. Not tested.

Rules written in December 2026 after seeing 1975-2026; these months are not a test. Leaving out the rule that cost the most on old data makes this history look better than it would have been.

'risk' and 'risk2' are two tries at any live checkpoint (Holm over both); neither is dropped, relabelled or hidden because of the other's results (risk2 entry items 8 (i) and 10).

- 2026-10 (before the rules were written): -4.00%, official
- 2026-11 (before the rules were written): +1.27%, official

## Data entry D3 (gap fill from daily prices, months from 2026-12)

- no month to fill

## Price store (data entry D4)

```
Positions gate on the rebuilt files (deciding): PASS
D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, never deciding; decision month it would take 2026-11):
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
Old beside new, per line (earning month: method before D4 = fresh downloads alone with D3 as registered / D4 = rebuilt files):
  2026-10: book -2.3551% / -2.3551%; base -2.7501% / -2.7501%; trend -4.7215% / -4.7215%; carry +1.4494% / +1.4494%; econ -2.8603% / -2.8603%; value +5.6019% / +5.6019%; c2r1 +0.0000% / +0.0000%; c3r2 -1.6145% / -1.6145%; c4r1 -0.0039% / -0.0039%; c4r5 -0.0741% / -0.0741%; spx -1.2661% / -1.2661%; cash +0.3600% / +0.3600%; risk -4.1286% / -4.1286%; risk2 -3.9990% / -3.9990%
  2026-11: book +0.9984% / +1.1340%; base +0.4265% / +0.4894%; trend +1.2055% / +1.4494%; carry -0.0643% / -0.0643%; econ -0.0324% / -0.1487%; value +0.5972% / +0.5972%; c2r1 +0.0000% / +0.0000%; c3r2 -1.8167% / -1.8167%; c4r1 -1.3109% / -1.3109%; c4r5 +0.0000% / +0.0000%; spx -3.3603% / -3.3603%; cash +0.3433% / +0.3433%; risk +1.3144% / +1.4675%; risk2 +1.1227% / +1.2744%
## Price store (data entry D4, gm_store-1.0.1)
store commit read: 624f2ac78d0bd793cd2db63234b48c9676023fde | manifest sha256 52d300492355dcb7cdee96faea0ac1951fc75a09f639bb14948e85f125266e70
months up to 2026-09 from the store only; later months: kind F (16 front futures) from the daily file's last close of the month, else the monthly bar; kind B (62) from the monthly bar x k
values to store this run (settled months the store does not hold): 0
k (kind B, where |k - 1| > 1e-06; range of store / fresh over the common months of the six-month window):
  Y_EWA.csv k 1.01860658 at 2026-11, range 1.01860657..1.01860664
  Y_EWC.csv k 1.00807536 at 2026-11, range 1.00807534..1.00807537
  Y_EWH.csv k 1.00407936 at 2026-11, range 1.00407932..1.00407940
  Y_EWJ.csv k 1.00405761 at 2026-11, range 1.00405755..1.00405761
  Y_EWQ.csv k 1.00684567 at 2026-11, range 1.00684567..1.00684575
  Y_EWT.csv k 1.10191754 at 2026-11, range 1.10191746..1.10191754
  Y_EWU.csv k 1.01169367 at 2026-11, range 1.01169367..1.01169371
  Y_EWW.csv k 1.01681550 at 2026-11, range 1.01681543..1.01681550
  Y_EWY.csv k 1.13033682 at 2026-11, range 1.13033676..1.13033685
  Y_EWZ.csv k 1.03357471 at 2026-11, range 1.03357465..1.03357473
  Y_EZU.csv k 1.00056339 at 2026-11, range 1.00056335..1.00056345
  Y_FXI.csv k 1.01896206 at 2026-11, range 1.01896201..1.01896209
  Y_IWM.csv k 1.00405595 at 2026-11, range 1.00405581..1.00405600
  Y_MCHI.csv k 1.01333216 at 2026-11, range 1.01333215..1.01333222
  Y_QQQ.csv k 1.00174521 at 2026-11, range 1.00174515..1.00174521
  Y_SPY.csv k 1.00326030 at 2026-11, range 1.00326022..1.00326032
kind F daily files (match with the store up to 2026-09, needs 95% within 0.5%):
  Y_BZ_F.csv 100.0% over 197 months -> daily close used | new months 2026-12
  Y_CL_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_CT_F.csv 100.0% over 321 months -> daily close used | new months 2026-12
  Y_GC_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_HG_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_HO_F.csv 100.0% over 267 months -> daily close used | new months 2026-12
  Y_KC_F.csv 100.0% over 275 months -> daily close used | new months 2026-12
  Y_LE_F.csv 100.0% over 262 months -> daily close used | new months 2026-12
  Y_NG_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_PL_F.csv 100.0% over 285 months -> daily close used | new months 2026-12
  Y_RB_F.csv 100.0% over 266 months -> daily close used | new months 2026-12
  Y_SB_F.csv 100.0% over 273 months -> daily close used | new months 2026-12
  Y_SI_F.csv 100.0% over 268 months -> daily close used | new months 2026-12
  Y_ZC_F.csv 100.0% over 269 months -> daily close used | new months 2026-12
  Y_ZS_F.csv 100.0% over 267 months -> daily close used | new months 2026-12
  Y_ZW_F.csv 100.0% over 269 months -> daily close used | new months 2026-12
files named (no fresh month, missing or unreadable fresh file): none
settled months still without a value (open; stored by the first later run that has one): none
kind F months used in this run but not stored until their daily file reaches the next month's first trading day (open; data entry D5 item 8): none
fresh download against the store, months up to 2026-09 (value where the store has none / none where the store has one / more than 0.5% away):
  Y_EWA.csv 0 / 0 / 367
  Y_EWC.csv 0 / 0 / 367
  Y_EWQ.csv 0 / 0 / 367
  Y_EWT.csv 0 / 0 / 316
  Y_EWU.csv 0 / 0 / 367
  Y_EWW.csv 0 / 0 / 367
  Y_EWY.csv 0 / 0 / 317
  Y_EWZ.csv 0 / 0 / 315
  Y_FXI.csv 0 / 0 / 264
  Y_MCHI.csv 0 / 0 / 187
Y files not among the 78, read as fetched (198): research/Y_6A_F.csv, research/Y_6B_F.csv, research/Y_6C_F.csv, research/Y_6E_F.csv, research/Y_6J_F.csv, research/Y_6M_F.csv, research/Y_6N_F.csv, research/Y_6S_F.csv, research/Y_ACWI.csv, research/Y_ACWX.csv, research/Y_AGG.csv, research/Y_ARGT.csv, research/Y_ARS_X.csv, research/Y_ASEA.csv, research/Y_BIL.csv, research/Y_BIZD.csv, research/Y_BKLN.csv, research/Y_BND.csv, research/Y_BNDX.csv, research/Y_BTAL.csv, research/Y_BTC_USD.csv, research/Y_BWX.csv, research/Y_CC_F.csv, research/Y_CEW.csv, research/Y_COPX.csv, research/Y_CTA.csv, research/Y_DBA.csv, research/Y_DBB.csv, research/Y_DBC.csv, research/Y_DBE.csv, research/Y_DBMF.csv, research/Y_DBO.csv, research/Y_DXJ.csv, research/Y_DX_Y_NYB.csv, research/Y_ECH.csv, research/Y_EDEN.csv, research/Y_EDV.csv, research/Y_EEM.csv, research/Y_EFA.csv, research/Y_EIDO.csv, research/Y_EIS.csv, research/Y_EMB.csv, research/Y_EMLC.csv, research/Y_EMXC.csv, research/Y_ENOR.csv, research/Y_ENZL.csv, research/Y_EPHE.csv, research/Y_EPI.csv, research/Y_EPU.csv, research/Y_ES_F.csv, research/Y_EWD.csv, research/Y_EWI.csv, research/Y_EWK.csv, research/Y_EWL.csv, research/Y_EWM.csv, research/Y_EWN.csv, research/Y_EWO.csv, research/Y_EWP.csv, research/Y_EWS.csv, research/Y_EWZS.csv, research/Y_FLBR.csv, research/Y_FLOT.csv, research/Y_FTSEMIB_MI.csv, research/Y_FXA.csv, research/Y_FXB.csv, research/Y_FXC.csv, research/Y_FXE.csv, research/Y_FXF.csv, research/Y_FXY.csv, research/Y_GDXJ.csv, research/Y_GSG.csv, research/Y_HE_F.csv, research/Y_HYG.csv, research/Y_IAU.csv, research/Y_IBB.csv, research/Y_IEF.csv, research/Y_IEI.csv, research/Y_ILF.csv, research/Y_IWD.csv, research/Y_IWF.csv, research/Y_JETS.csv, research/Y_JNK.csv, research/Y_KE_F.csv, research/Y_KMLM.csv, research/Y_KSA.csv, research/Y_KWEB.csv, research/Y_LIT.csv, research/Y_LQD.csv, research/Y_LTPZ.csv, research/Y_MBB.csv, research/Y_MDY.csv, research/Y_MTUM.csv, research/Y_NKD_F.csv, research/Y_NORW.csv, research/Y_NQ_F.csv, research/Y_OSEBX_OL.csv, research/Y_PA_F.csv, research/Y_PDBC.csv, research/Y_PSI20_LS.csv, research/Y_PSP.csv, research/Y_PSQ.csv, research/Y_QUAL.csv, research/Y_REMX.csv, research/Y_RSP.csv, research/Y_RTY_F.csv, research/Y_SCHP.csv, research/Y_SGOV.csv, research/Y_SH.csv, research/Y_SHV.csv, research/Y_SHY.csv, research/Y_SIL.csv, research/Y_SOXX.csv, research/Y_SPHB.csv, research/Y_SPLV.csv, research/Y_STIP.csv, research/Y_SVXY.csv, research/Y_TAIL.csv, research/Y_TBF.csv, research/Y_THD.csv, research/Y_TIP.csv, research/Y_TLH.csv, research/Y_TLT.csv, research/Y_TRY_X.csv, research/Y_TUR.csv, research/Y_UDN.csv, research/Y_URA.csv, research/Y_USMV.csv, research/Y_UUP.csv, research/Y_VGK.csv, research/Y_VIXY.csv, research/Y_VNM.csv, research/Y_VNQ.csv, research/Y_VTIP.csv, research/Y_VWO.csv, research/Y_VXX.csv, research/Y_XBI.csv, research/Y_XHB.csv, research/Y_XLF.csv, research/Y_XLK.csv, research/Y_XLY.csv, research/Y_XOP.csv, research/Y_YM_F.csv, research/Y_ZB_F.csv, research/Y_ZF_F.csv, research/Y_ZL_F.csv, research/Y_ZM_F.csv, research/Y_ZN_F.csv, research/Y_ZROZ.csv, research/Y_ZT_F.csv, research/Y__AEX.csv, research/Y__ATX.csv, research/Y__BFX.csv, research/Y__IBEX.csv, research/Y__IRX.csv, research/Y__MOVE.csv, research/Y__NZ50.csv, research/Y__OMX.csv, research/Y__OMXC25.csv, research/Y__SKEW.csv, research/Y__SSMI.csv, research/Y__TNX.csv, research/Y__TYX.csv, research/Y__VIX.csv, research/Y__VIX3M.csv, Y_DBC.csv, Y_DX_Y_NYB.csv, Y_FXE.csv, Y_FXF.csv, Y_FXY.csv, Y_GDX.csv, Y_HYG.csv, Y_IEF.csv, Y_IGV.csv, Y_ITA.csv, Y_ITB.csv, Y_IYR.csv, Y_IYT.csv, Y_KBE.csv, Y_KIE.csv, Y_KRE.csv, Y_SHY.csv, Y_SMH.csv, Y_SOXX.csv, Y_TIP.csv, Y_TLT.csv, Y_UUP.csv, Y_VIX.csv, Y_VOX.csv, Y_XBI.csv, Y_XLB.csv, Y_XLE.csv, Y_XLI.csv, Y_XLP.csv, Y_XLU.csv, Y_XLV.csv, Y_XLY.csv, Y_XME.csv, Y_XRT.csv
sha256 of the fresh Y files (moved out of the raw folder):
sha256 of the daily D files (read as fetched):
sha256 of the rebuilt files:
next months that start on a Sunday (a missing monthly futures bar is expected there): 2027-08, 2028-10, 2029-04, 2029-07
running count of rule changes made after a result: 12
```

```
## Daily sources (data entry D5, gm_sources-1.0.3)
a month counts as checked when each daily series it reads holds a date on or after the first NYSE day of the next month; STALE = early and the last date is more than 14 days before the run (2026-12-28); dead = registered as ended (last date 2024-04-05), ignored
live months: 2026-10 needs 2026-11-02; 2026-11 needs 2026-12-01
series | file(s) | last date | 2026-10 | 2026-11 | markets
DEXUSEU | DEXUSEU.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_de_dax, eq_eu_stoxx50, eq_fr_cac, fx_eur
DEXJPUS | DEXJPUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_jp_nikkei, fx_jpy
DEXUSUK | DEXUSUK.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_gb_ftse, fx_gbp
DEXSZUS | DEXSZUS.csv | 2026-12-18 | COMPLETE | COMPLETE | fx_chf
DEXUSAL | DEXUSAL.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_au_asx, fx_aud
DEXUSNZ | DEXUSNZ.csv | 2026-12-18 | COMPLETE | COMPLETE | fx_nzd
DEXCAUS | DEXCAUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_ca_tsx, fx_cad
DEXSDUS | DEXSDUS.csv | 2026-12-18 | COMPLETE | COMPLETE | fx_sek
DEXNOUS | DEXNOUS.csv | 2026-12-18 | COMPLETE | COMPLETE | fx_nok
DEXMXUS | DEXMXUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_mx_ipc, fx_mxn
DEXBZUS | DEXBZUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_br_ibov, fx_brl
DEXKOUS | DEXKOUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_kr_kospi, fx_krw
DEXSFUS | DEXSFUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_za, fx_zar
DEXINUS | DEXINUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_in
DEXCHUS | DEXCHUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_cn
DEXTAUS | DEXTAUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_tw
DEXHKUS | DEXHKUS.csv | 2026-12-18 | COMPLETE | COMPLETE | eq_hk_hsi
DGS2 | DGS2.csv | 2026-12-22 | COMPLETE | COMPLETE | bd_us_2y, sp_us_2s10s
DGS5 | DGS5.csv | 2026-12-22 | COMPLETE | COMPLETE | bd_us_5y
DGS10 | DGS10.csv | 2026-12-22 | COMPLETE | COMPLETE | bd_us_10y, sp_us_2s10s, sp_us_breakeven10
DGS30 | DGS30.csv | 2026-12-22 | COMPLETE | COMPLETE | bd_us_30y
DFII10 | DFII10.csv | 2026-12-22 | COMPLETE | COMPLETE | sp_us_breakeven10
T10YIE | T10YIE.csv | 2026-12-24 | COMPLETE | COMPLETE | sp_us_breakeven10
cb_daily AU 2 | cb_au_f2_hist.xls + cb_au_f2.csv | 2026-12-16 | COMPLETE | COMPLETE | st_au_2y
cb_daily AU 10 | cb_au_f2_hist.xls + cb_au_f2.csv | 2026-12-16 | COMPLETE | COMPLETE | bd_au_10y
cb_daily CA 2 | cb_ca_yields.csv | 2026-12-24 | COMPLETE | COMPLETE | st_ca_2y
cb_daily CA 10 | cb_ca_yields.csv | 2026-12-24 | COMPLETE | COMPLETE | bd_ca_10y
cb_daily DE 2 | cb_de_2y.csv | 2026-12-28 | COMPLETE | COMPLETE | sp_de_2s10s, st_de_2y
cb_daily DE 10 | cb_de_10y.csv | 2026-12-28 | COMPLETE | COMPLETE | bd_de_10y, sp_de_2s10s
cb_daily GB 5 | cb_gb_yields.csv | 2026-12-17 | COMPLETE | COMPLETE | st_gb_5y
cb_daily GB 10 | cb_gb_yields.csv | 2026-12-17 | COMPLETE | COMPLETE | bd_gb_10y
cb_daily JP 2 | cb_jp_jgb_all.csv + cb_jp_jgb_recent.csv | 2026-12-25 | COMPLETE | COMPLETE | st_jp_2y
cb_daily JP 10 | cb_jp_jgb_all.csv + cb_jp_jgb_recent.csv | 2026-12-25 | COMPLETE | COMPLETE | bd_jp_10y
eia_rb1 | eia_rb1.xls | 2024-04-05 | DEAD | DEAD | cm_gasoline
eia_rb2 | eia_rb2.xls | 2024-04-05 | DEAD | DEAD | cm_gasoline
eia_rb3 | eia_rb3.xls | 2024-04-05 | DEAD | DEAD | cm_gasoline
eia_rb4 | eia_rb4.xls | 2024-04-05 | DEAD | DEAD | cm_gasoline
eia_ho1 | eia_ho1.xls | 2024-04-05 | DEAD | DEAD | cm_heatoil
eia_ho2 | eia_ho2.xls | 2024-04-05 | DEAD | DEAD | cm_heatoil
eia_ho3 | eia_ho3.xls | 2024-04-05 | DEAD | DEAD | cm_heatoil
eia_ho4 | eia_ho4.xls | 2024-04-05 | DEAD | DEAD | cm_heatoil
eia_ng1 | eia_ng1.xls | 2024-04-05 | DEAD | DEAD | cm_natgas
eia_ng2 | eia_ng2.xls | 2024-04-05 | DEAD | DEAD | cm_natgas
eia_ng3 | eia_ng3.xls | 2024-04-05 | DEAD | DEAD | cm_natgas
eia_ng4 | eia_ng4.xls | 2024-04-05 | DEAD | DEAD | cm_natgas
eia_cl1 | eia_cl1.xls | 2024-04-05 | DEAD | DEAD | cm_wti
eia_cl2 | eia_cl2.xls | 2024-04-05 | DEAD | DEAD | cm_wti
eia_cl3 | eia_cl3.xls | 2024-04-05 | DEAD | DEAD | cm_wti
eia_cl4 | eia_cl4.xls | 2024-04-05 | DEAD | DEAD | cm_wti
D_000001_SS | D_000001_SS.csv | 2026-12-25 | COMPLETE | COMPLETE | eq_cn
D_BZ_F | D_BZ_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_brent
D_CT_F | D_CT_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_cotton
D_EZA | D_EZA.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_za
D_GC_F | D_GC_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_gold
D_HG_F | D_HG_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_copper
D_KC_F | D_KC_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_coffee
D_LE_F | D_LE_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_cattle
D_PL_F | D_PL_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_platinum
D_SB_F | D_SB_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_sugar
D_SI_F | D_SI_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_silver
D_ZC_F | D_ZC_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_corn
D_ZS_F | D_ZS_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_soybeans
D_ZW_F | D_ZW_F.csv | 2026-12-28 | COMPLETE | COMPLETE | cm_wheat
D__AXJO | D__AXJO.csv | 2026-12-24 | COMPLETE | COMPLETE | eq_au_asx
D__BSESN | D__BSESN.csv | 2026-12-24 | COMPLETE | COMPLETE | eq_in
D__BVSP | D__BVSP.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_br_ibov
D__FCHI | D__FCHI.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_fr_cac
D__FTSE | D__FTSE.csv | 2026-12-24 | COMPLETE | COMPLETE | eq_gb_ftse
D__GDAXI | D__GDAXI.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_de_dax
D__GSPC | D__GSPC.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_us_spx
D__GSPTSE | D__GSPTSE.csv | 2026-12-24 | COMPLETE | COMPLETE | eq_ca_tsx
D__HSI | D__HSI.csv | 2026-12-24 | COMPLETE | COMPLETE | eq_hk_hsi
D__IXIC | D__IXIC.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_us_ndx
D__KS11 | D__KS11.csv | 2026-12-24 | COMPLETE | COMPLETE | eq_kr_kospi
D__MXX | D__MXX.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_mx_ipc
D__N225 | D__N225.csv | 2026-12-25 | COMPLETE | COMPLETE | eq_jp_nikkei
D__RUT | D__RUT.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_us_r2k
D__STOXX50E | D__STOXX50E.csv | 2026-12-28 | COMPLETE | COMPLETE | eq_eu_stoxx50
D__TWII | D__TWII.csv | 2026-12-24 | COMPLETE | COMPLETE | eq_tw
boe_ois3m | rates/boe_ois3m_GB.csv + latest-yield-curve-data.zip | 2026-12-17 | OUT OF SCOPE | OUT OF SCOPE | bd_gb_10y, eq_gb_ftse, fx_gbp, st_gb_5y
status per line and live month, without D5 / with D5 (D5 changes statuses, never a value):
  2026-10 book  official / official
  2026-10 base  official / official
  2026-10 trend official / official
  2026-10 carry official / official
  2026-10 econ  official / official
  2026-10 value official / official
  2026-10 c2r1  official / official
  2026-10 c3r2  official / official
  2026-10 c4r1  official / official
  2026-10 c4r5  official / official
  2026-10 risk  official / official
  2026-10 risk2 official / official
  2026-11 book  official / official
  2026-11 base  official / official
  2026-11 trend official / official
  2026-11 carry official / official
  2026-11 econ  official / official
  2026-11 value official / official
  2026-11 c2r1  official / official
  2026-11 c3r2  official / official
  2026-11 c4r1  official / official
  2026-11 c4r5  official / official
  2026-11 risk  official / official
  2026-11 risk2 official / official
D5 reasons this run: 0 (month, line) pairs
```

```
## UK 3-month rate (data entry D6, gm_d6-1.0.1)
source: Bank of England, yield curve data (OIS / SONIA spot curve, short end, 3 months); M = 2026-12 (provisional: SPLICE_M unset, by the rule from latest.json; latest decision read 2026-11)
archive zip: OIS month end data_2016 to 2024.xlsx | sheet 3. spot, short end | maturity row 4, column 4 | 108 days, 2016-01-31..2024-12-31
archive zip: OIS month end data_2025 to present.xlsx | sheet 3. spot, short end | maturity row 4, column 4 | 23 days, 2025-01-31..2026-11-30
archive zip: OIS month end data_2009 to 2015.xlsx | no 'spot, short end' sheet
latest zip: OIS daily data current month.xlsx | sheet 3. spot, short end | maturity row 4, column 4 | 13 days, 2026-12-01..2026-12-17
months read 132 (2016-01..2026-12); stored months 0 (store file rates/boe_ois3m_GB.csv); stored months in the fetch 0, differing by more than 0.005 point 0 -> readable
settled months from 2026-02: 2026-02, 2026-03, 2026-04, 2026-05, 2026-06, 2026-07, 2026-08, 2026-09, 2026-10, 2026-11
months that would be stored (dry run): 2026-02, 2026-03, 2026-04, 2026-05, 2026-06, 2026-07, 2026-08, 2026-09, 2026-10, 2026-11
rate months >= M spliced into gm.panel.rate3m('GB'): 2026-12 4.081967955494075
months under the fallback (per month, item 9 (e)): none
also moved by this rate (item 9 (g)): the excess returns of fx_gbp, bd_gb_10y, st_gb_5y, eq_gb_ftse; GB bond carry, GBP currency carry, eq_gb_ftse dividend-yield carry; the UK monetary theme of Economic trend
```

## Health flags

- [info] all lines: Euro 3-month rate from the OECD's euro-area series (data entry E1) from 2026-10; latest month 2026-11.
- [on] Not paid to hold (card 2 R1): Review condition: the Fed's balance sheet is larger than a year earlier.
- [on] Steepener (card 3 R2): Review condition: the Fed funds rate moved 0.25 points over 12 months (flag below 0.50).
- [info] Steepener (card 3 R2): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [info] Disinflation steepener (card 4 R5): Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.
- [waiting] all lines: Performance bands start after 36 live months; 2 so far.
- [info] all lines: Monthly prices of the 78 Yahoo files come from our own append-only store (data entry D4): months up to 2026-09 are the frozen inputs; the 16 front futures take each new month-end price from their daily closes. Next months that start on a Sunday, where Yahoo's monthly futures bars are often missing: 2027-08, 2028-10, 2029-04, 2029-07.
- [info] all lines: UK 3-month rate from Bank of England, yield curve data (OIS / SONIA spot curve, short end, 3 months) from 2026-12 on (data entry D6; M provisional: SPLICE_M unset, by the rule from latest.json). Latest settled month: 2026-11.

Card inputs (sha256 of the files read): BAA.csv 236d046c1313, DTWEXBGS.csv 1ae62de5af6e, FEDFUNDS.csv 956a152a4653, GS1.csv 6fe40001cb33, GS10.csv af31571bb2a5, GS2.csv e616e7095a9c, GS5.csv 9f742be05ad6, M2SL.csv 9a2006eed7fe, PCEPILFE.csv 2e5c6e50ddce, TWEXMMTH.csv a5c1ea123197, VIXCLS.csv a5f36c3c1fb5, WTISPLC.csv ea07933ea0ba, manifest.json 417e7c73a657, research/CPILFESL.csv 7b0cc34688c9, research/CPILFESL_FR.csv 3c8d7114d3db, research/M2SL.csv 338a3b9bd0ea, research/PCEPILFE.csv ff43e3964a48, research/UNRATE.csv ecab25b467d4, research/UNRATE_FR.csv e2d16658fee6

