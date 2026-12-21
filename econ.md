# Positions gate: which fetched inputs move it (read-only; nothing recorded)
Run 2026-12-21 04:14 UTC | gm_live_diag econ 1.0.0 | observations compared up to 2026-09-30 | gate window 2024-01..2026-09, gated markets only

## 0. The two input sets with the price store applied, and their base runs
frozen set: price store applied (store commit 624f2ac78d0bd793cd2db63234b48c9676023fde; 78 files rebuilt; files with notes: none)
fetched set: price store applied (store commit 624f2ac78d0bd793cd2db63234b48c9676023fde; 78 files rebuilt; files with notes: none)
the 78 rebuilt Yahoo monthly files: identical bytes in both sets 0; differ 78 (Y_000001_SS.csv, Y_AUDUSD_X.csv, Y_BNO.csv, Y_BRL_X.csv, Y_BZ_F.csv, Y_CAD_X.csv, Y_CHF_X.csv, Y_CL_F.csv, Y_CNY_X.csv, Y_CORN.csv, Y_CPER.csv, Y_CT_F.csv, Y_EURUSD_X.csv, Y_EWA.csv, Y_EWC.csv, Y_EWG.csv, Y_EWH.csv, Y_EWJ.csv, Y_EWQ.csv, Y_EWT.csv, Y_EWU.csv, Y_EWW.csv, Y_EWY.csv, Y_EWZ.csv, Y_EZA.csv, Y_EZU.csv, Y_FXI.csv, Y_GBPUSD_X.csv, Y_GC_F.csv, Y_GLD.csv, Y_HG_F.csv, Y_HO_F.csv, Y_INDA.csv, Y_INR_X.csv, Y_IWM.csv, Y_JPY_X.csv, Y_KC_F.csv, Y_KRW_X.csv, Y_LE_F.csv, Y_MCHI.csv, Y_MXN_X.csv, Y_NG_F.csv, Y_NOKUSD_X.csv, Y_NZDUSD_X.csv, Y_PL_F.csv, Y_PPLT.csv, Y_QQQ.csv, Y_RB_F.csv, Y_SB_F.csv, Y_SEKUSD_X.csv, Y_SI_F.csv, Y_SLV.csv, Y_SPY.csv, Y_UNG.csv, Y_USO.csv, Y_WEAT.csv, Y_ZAR_X.csv, Y_ZC_F.csv, Y_ZS_F.csv, Y_ZW_F.csv, Y__AXJO.csv, Y__BSESN.csv, Y__BVSP.csv, Y__FCHI.csv, Y__FTSE.csv, Y__GDAXI.csv, Y__GSPC.csv, Y__GSPTSE.csv, Y__HSI.csv, Y__IXIC.csv, Y__JN0U_JO.csv, Y__KS11.csv, Y__MXX.csv, Y__N225.csv, Y__NSEI.csv, Y__RUT.csv, Y__STOXX50E.csv, Y__TWII.csv); of these differ in months <= 2026-09: 0 (-)

### frozen set + store against the PC export (76 s; data through 2026-10-30; UK fallback from None; fills none)
```
positions x volatility 2024-01..2026-09 against the PC export: 1551 market-months (only in the export 0, only in this run 0)
  book  non-zero 1548 | largest difference 0.0006 | over 0.002: 0 | same sign 1547 (99.94%) | PASS
  trend non-zero 1530 | largest difference 0.0004 | over 0.002: 0 | same sign 1530 (100.00%) | PASS
  carry non-zero  886 | largest difference 0.0002 | over 0.002: 0 | same sign 886 (100.00%) | PASS
  value non-zero  483 | largest difference 0.0003 | over 0.002: 0 | same sign 483 (100.00%) | PASS
  econ  non-zero 1452 | largest difference 0.0002 | over 0.002: 0 | same sign 1434 (98.76%) | PASS
reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): 462 market-months
  book  non-zero  462 | largest difference 0.0046 | over 0.002: 56 | same sign 96.10%
  trend non-zero  462 | largest difference 0.0046 | over 0.002: 56 | same sign 93.72%
  carry non-zero    0 | largest difference 0.0000 | over 0.002: 0 | same sign 100.00%
  value non-zero  231 | largest difference 0.0003 | over 0.002: 0 | same sign 100.00%
  econ  non-zero  445 | largest difference 0.0003 | over 0.002: 0 | same sign 98.43%
book monthly net return 2011-01..2026-09 vs series.csv book: months 189, missing 0, correlation 0.99586 (needs >= 0.99) | PASS
GATE CONTINUITY: PASS
```

### fetched set + store against the PC export (78 s; data through 2026-12-18; UK fallback from None; fills none)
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
fetched run against the frozen run (largest difference and sign differences per rule): book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4
files opened under the raw folder: frozen run 242, fetched run 243, opened in only one: research/oecd_ir3tib_EA.csv

## 1. Input files other than the 78 stored Yahoo files: frozen vs fetched
165 files the engine opened besides the 78 stored Yahoo files; observations dated <= 2026-09-30 compared

### OECD direct (SDMX files): 3 files | same bytes 0 | same up to 2026-09, differ after 0 | differ up to 2026-09 3
  research/oecd_cli.csv              differs <= 2026-09-30 [SDMX] rows same 27 | changed 6509 | only frozen 0 | only fetched 0 | largest rel. change 0.007256 in 2026-01 | last obs 2026-09-01 -> 2026-11-01
      changed (revised) months: 1990-01..2026-09
  research/oecd_cpi_yoy.csv          differs <= 2026-09-30 [SDMX] rows same 7782 | changed 0 | only frozen 0 | only fetched 1 | largest rel. change - | last obs 2026-09-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-09
  research/oecd_ir3tib_EA.csv        only in fetched [date,value] rows same 0 | changed 0 | only frozen 0 | only fetched 393 | largest rel. change - | last obs - -> 2026-11-01
      months only in fetched (<= 2026-09): 1994-01..2026-09

### FRED: OECD MEI rates / CPI / CLI, IMF: 55 files | same bytes 36 | same up to 2026-09, differ after 14 | differ up to 2026-09 5
  same up to 2026-09 (later rows only): IR3TIB01CAM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01DEM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01SEM156N.csv (last 2026-09-01 -> 2026-11-01), IRSTCI01JPM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01FRM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01KRM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01MXM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01NOM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01NZM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01USM156N.csv (last 2026-09-01 -> 2026-11-01), IR3TIB01ZAM156N.csv (last 2026-09-01 -> 2026-11-01), IRSTCI01BRM156N.csv (last 2026-09-01 -> 2026-11-01), IRSTCI01KRM156N.csv (last 2026-09-01 -> 2026-11-01), IRSTCI01ZAM156N.csv (last 2026-09-01 -> 2026-11-01)
  IR3TIB01CHM156N.csv                differs <= 2026-09-30 [date,value] rows same 326 | changed 1 | only frozen 0 | only fetched 0 | largest rel. change 0.01441 in 2026-09 | last obs 2026-09-01 -> 2026-11-01
      changed (revised) months: 2026-09
  IR3TIB01JPM156N.csv                differs <= 2026-09-30 [date,value] rows same 293 | changed 0 | only frozen 0 | only fetched 1 | largest rel. change - | last obs 2026-08-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-09
  IRSTCI01CHM156N.csv                differs <= 2026-09-30 [date,value] rows same 286 | changed 341 | only frozen 0 | only fetched 30 | largest rel. change 65 in 1979-03 | last obs 2024-03-01 -> 2026-11-01
      changed (revised) months: 1972-03..1978-01, 1978-03..1988-01, 1988-03..1995-04, 1995-06..1997-11, 1998-01..2000-11
      months only in fetched (<= 2026-09): 2024-04..2026-09
  research/IR3TIB01AUM156N.csv       differs <= 2026-09-30 [date,value] rows same 704 | changed 0 | only frozen 0 | only fetched 1 | largest rel. change - | last obs 2026-08-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-09
  research/IR3TIB01CNM156N.csv       differs <= 2026-09-30 [date,value] rows same 350 | changed 0 | only frozen 0 | only fetched 1 | largest rel. change - | last obs 2026-08-01 -> 2026-10-01
      months only in fetched (<= 2026-09): 2026-09

### BIS effective exchange rates (via FRED): 15 files | same bytes 0 | same up to 2026-09, differ after 0 | differ up to 2026-09 15
  research/NBAUBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBBRBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBCABIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBCHBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBCNBIS.csv               differs <= 2026-09-30 [date,value] rows same 390 | changed 1 | only frozen 0 | only fetched 2 | largest rel. change 8.801e-05 in 2026-06 | last obs 2026-07-01 -> 2026-11-01
      changed (revised) months: 2026-06
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBGBBIS.csv               differs <= 2026-09-30 [date,value] rows same 389 | changed 2 | only frozen 0 | only fetched 2 | largest rel. change 9.042e-05 in 2026-06 | last obs 2026-07-01 -> 2026-11-01
      changed (revised) months: 2026-06..2026-07
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBINBIS.csv               differs <= 2026-09-30 [date,value] rows same 390 | changed 1 | only frozen 0 | only fetched 2 | largest rel. change 0.0001227 in 2026-06 | last obs 2026-07-01 -> 2026-11-01
      changed (revised) months: 2026-06
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBJPBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBKRBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBMXBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBNOBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBNZBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBSEBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBUSBIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09
  research/NBZABIS.csv               differs <= 2026-09-30 [date,value] rows same 391 | changed 0 | only frozen 0 | only fetched 2 | largest rel. change - | last obs 2026-07-01 -> 2026-11-01
      months only in fetched (<= 2026-09): 2026-08..2026-09

### FRED: Fed H.10 daily FX: 17 files | same bytes 0 | same up to 2026-09, differ after 17 | differ up to 2026-09 0
  same up to 2026-09 (later rows only): DEXBZUS.csv (last 2026-10-23 -> 2026-12-11), DEXCAUS.csv (last 2026-10-23 -> 2026-12-11), DEXCHUS.csv (last 2026-10-23 -> 2026-12-11), DEXHKUS.csv (last 2026-10-23 -> 2026-12-11), DEXINUS.csv (last 2026-10-23 -> 2026-12-11), DEXJPUS.csv (last 2026-10-23 -> 2026-12-11), DEXKOUS.csv (last 2026-10-23 -> 2026-12-11), DEXMXUS.csv (last 2026-10-23 -> 2026-12-11), DEXNOUS.csv (last 2026-10-23 -> 2026-12-11), DEXSDUS.csv (last 2026-10-23 -> 2026-12-11), DEXSFUS.csv (last 2026-10-23 -> 2026-12-11), DEXSZUS.csv (last 2026-10-23 -> 2026-12-11), DEXTAUS.csv (last 2026-10-23 -> 2026-12-11), DEXUSAL.csv (last 2026-10-23 -> 2026-12-11), DEXUSEU.csv (last 2026-10-23 -> 2026-12-11), DEXUSNZ.csv (last 2026-10-23 -> 2026-12-11), DEXUSUK.csv (last 2026-10-23 -> 2026-12-11)

### FRED: Treasury daily yields: 6 files | same bytes 0 | same up to 2026-09, differ after 6 | differ up to 2026-09 0
  same up to 2026-09 (later rows only): DFII10.csv (last 2026-10-28 -> 2026-12-17), DGS10.csv (last 2026-10-28 -> 2026-12-17), DGS2.csv (last 2026-10-28 -> 2026-12-17), DGS30.csv (last 2026-10-28 -> 2026-12-17), DGS5.csv (last 2026-10-28 -> 2026-12-17), T10YIE.csv (last 2026-10-29 -> 2026-12-18)

### FRED: other: 2 files | same bytes 0 | same up to 2026-09, differ after 2 | differ up to 2026-09 0
  same up to 2026-09 (later rows only): BAA10YM.csv (last 2026-09-01 -> 2026-11-01), TB3MS.csv (last 2026-09-01 -> 2026-11-01)

### central banks: 11 files | same bytes 1 | same up to 2026-09, differ after 10 | differ up to 2026-09 0
  same up to 2026-09 (later rows only): cb_au_f2.csv (last 2026-10-28 -> 2026-12-16), cb_ca_yields.csv (last 2026-10-29 -> 2026-12-16), cb_ca_yields_legacy.csv (last 2026-10-01 -> 2026-11-01), cb_de_10y.csv (last 2026-10-30 -> 2026-12-18), cb_de_10y_m.csv (last 2026-09-01 -> 2026-11-01), cb_de_2y.csv (last 2026-10-30 -> 2026-12-18), cb_de_2y_m.csv (last 2026-09-01 -> 2026-11-01), cb_gb_yields.csv (last 2026-10-28 -> 2026-12-16), cb_jp_jgb_all.csv (last 2026-09-30 -> 2026-11-30), cb_jp_jgb_recent.csv (last 2026-10-29 -> 2026-12-18)

### Yahoo daily D_: 35 files | same bytes 0 | same up to 2026-09, differ after 33 | differ up to 2026-09 2
  same up to 2026-09 (later rows only): D_000001_SS.csv (last 2026-10-30 -> 2026-12-21), D_BZ_F.csv (last 2026-10-30 -> 2026-12-21), D_CL_F.csv (last 2026-10-30 -> 2026-12-21), D_CT_F.csv (last 2026-10-30 -> 2026-12-21), D_GC_F.csv (last 2026-10-30 -> 2026-12-21), D_GLD.csv (last 2026-10-30 -> 2026-12-18), D_HG_F.csv (last 2026-10-30 -> 2026-12-21), D_HO_F.csv (last 2026-10-30 -> 2026-12-21), D_KC_F.csv (last 2026-10-30 -> 2026-12-18), D_LE_F.csv (last 2026-10-30 -> 2026-12-18), D_NG_F.csv (last 2026-10-30 -> 2026-12-21), D_PL_F.csv (last 2026-10-30 -> 2026-12-21), D_RB_F.csv (last 2026-10-30 -> 2026-12-21), D_SB_F.csv (last 2026-10-30 -> 2026-12-18), D_SI_F.csv (last 2026-10-30 -> 2026-12-21), D_ZC_F.csv (last 2026-10-30 -> 2026-12-21), D_ZS_F.csv (last 2026-10-30 -> 2026-12-21), D_ZW_F.csv (last 2026-10-30 -> 2026-12-21), D__AXJO.csv (last 2026-10-30 -> 2026-12-21), D__BSESN.csv (last 2026-10-30 -> 2026-12-21), D__BVSP.csv (last 2026-10-30 -> 2026-12-18), D__FCHI.csv (last 2026-10-30 -> 2026-12-18), D__FTSE.csv (last 2026-10-30 -> 2026-12-18), D__GDAXI.csv (last 2026-10-30 -> 2026-12-18), D__GSPC.csv (last 2026-10-30 -> 2026-12-18), D__HSI.csv (last 2026-10-30 -> 2026-12-21), D__IXIC.csv (last 2026-10-30 -> 2026-12-18), D__KS11.csv (last 2026-10-30 -> 2026-12-21), D__MXX.csv (last 2026-10-30 -> 2026-12-18), D__N225.csv (last 2026-10-30 -> 2026-12-21), D__RUT.csv (last 2026-10-30 -> 2026-12-18), D__STOXX50E.csv (last 2026-10-30 -> 2026-12-18), D__TWII.csv (last 2026-10-30 -> 2026-12-21)
  research/D_EZA.csv                 differs <= 2026-09-30 [date,value] rows same 1724 | changed 4225 | only frozen 0 | only fetched 0 | largest rel. change 8.576e-07 in 2003-07 | last obs 2026-10-30 -> 2026-12-18
      changed (revised) months: 2003-02..2025-12
  research/D__GSPTSE.csv             differs <= 2026-09-30 [date,value] rows same 10262 | changed 1603 | only frozen 0 | only fetched 0 | largest rel. change 2.357e-07 in 1983-02 | last obs 2026-10-30 -> 2026-12-18
      changed (revised) months: 1979-06..1991-05

### EIA: 16 files | same bytes 0 | same up to 2026-09, differ after 12 | differ up to 2026-09 4
  same up to 2026-09 (later rows only): eia_cl1.xls (last 2024-04-05 -> 2024-04-05), eia_cl2.xls (last 2024-04-05 -> 2024-04-05), eia_cl3.xls (last 2024-04-05 -> 2024-04-05), eia_cl4.xls (last 2024-04-05 -> 2024-04-05), eia_ho1.xls (last 2024-04-05 -> 2024-04-05), eia_ho2.xls (last 2024-04-05 -> 2024-04-05), eia_ho3.xls (last 2024-04-05 -> 2024-04-05), eia_ho4.xls (last 2024-04-05 -> 2024-04-05), eia_rb1.xls (last 2024-04-05 -> 2024-04-05), eia_rb2.xls (last 2024-04-05 -> 2024-04-05), eia_rb3.xls (last 2024-04-05 -> 2024-04-05), eia_rb4.xls (last 2024-04-05 -> 2024-04-05)
  research/eia_ng1.xls               differs <= 2026-09-30 [excel] rows same 7496 | changed 0 | only frozen 96 | only fetched 0 | largest rel. change - | last obs 2024-04-05 -> 2024-04-05
      months only in frozen: 1994-10..1994-12, 1995-02, 1995-07, 1997-04, 1997-06, 1997-11, 1998-01 ... 2006-03, 2006-08..2006-09, 2006-11..2006-12, 2007-02, 2009-07, 2011-04, 2011-06..2011-07 (42 ranges, 68 months)
  research/eia_ng2.xls               differs <= 2026-09-30 [excel] rows same 7500 | changed 0 | only frozen 93 | only fetched 0 | largest rel. change - | last obs 2024-04-05 -> 2024-04-05
      months only in frozen: 1994-04, 1994-06, 1994-12, 1996-04, 1996-07, 1997-02, 1997-05..1997-06 ... 2005-03..2005-05, 2006-01, 2006-07..2006-08, 2006-10, 2006-12, 2010-12, 2011-05 (32 ranges, 67 months)
  research/eia_ng3.xls               differs <= 2026-09-30 [excel] rows same 7452 | changed 0 | only frozen 136 | only fetched 0 | largest rel. change - | last obs 2024-04-05 -> 2024-04-05
      months only in frozen: 1994-06, 1994-11..1995-01, 1995-11, 1996-04..1996-05, 1996-07, 1997-01..1997-02, 1997-06 ... 2004-06, 2004-12..2005-01, 2005-03, 2005-05..2005-06, 2006-01, 2007-01, 2011-07 (33 ranges, 72 months)
  research/eia_ng4.xls               differs <= 2026-09-30 [excel] rows same 7453 | changed 0 | only frozen 153 | only fetched 0 | largest rel. change - | last obs 2024-04-05 -> 2024-04-05
      months only in frozen: 1994-03..1994-04, 1994-09, 1994-11..1995-01, 1995-04, 1996-05, 1997-02, 1997-04..1997-06 ... 2004-07, 2004-10, 2004-12..2005-01, 2005-08, 2006-02, 2006-12, 2010-11 (29 ranges, 75 months)

### other: 5 files | same bytes 3 | same up to 2026-09, differ after 0 | differ up to 2026-09 2
  research/french_5f.zip             differs <= 2026-09-30 [zip] rows same 533 | changed 288 | only frozen 0 | only fetched 0 | largest rel. change 4.667 in 2022-09 | last obs 2026-09-01 -> 2026-10-01
      changed (revised) months: 1973-07, 1973-09, 1973-11..1974-01, 1974-04..1975-07, 1975-09, 1975-12..1976-02, 1976-06..1976-10 ... 1986-12, 1987-02, 1987-05, 2013-07, 2013-10..2014-01, 2014-04, 2014-06..2026-09 (37 ranges, 268 months)
  research/wb_pinksheet_monthly.xlsx differs <= 2026-09-30 [excel] rows same 1669 | changed 4 | only frozen 0 | only fetched 0 | largest rel. change 0.1411 in 2026-09 | last obs 2026-09-01 -> 2026-11-01
      changed (revised) months: 2026-08..2026-09

## 2. Gate cells 2024-01..2026-09 (gated markets)

### book: largest |this run - export| (export | frozen run | this run = fetched + store)
```
  2026-09 fx_jpy         -0.0001 | -0.0001 | -0.0017 | diff -0.0016
  2026-09 fx_nok         +0.0041 | +0.0041 | +0.0057 | diff +0.0016
  2026-09 bd_au_10y      -0.0054 | -0.0053 | -0.0039 | diff +0.0015
  2026-09 fx_zar         +0.0039 | +0.0038 | +0.0054 | diff +0.0015
  2026-09 st_au_2y       -0.0061 | -0.0060 | -0.0046 | diff +0.0015
  2026-09 fx_mxn         +0.0004 | +0.0003 | +0.0018 | diff +0.0014
  2026-09 fx_aud         +0.0043 | +0.0042 | +0.0055 | diff +0.0012
  2026-09 fx_brl         +0.0005 | +0.0005 | +0.0013 | diff +0.0008
  2026-09 fx_sek         -0.0062 | -0.0062 | -0.0054 | diff +0.0008
  2025-08 eq_us_spx      -0.0033 | -0.0039 | -0.0039 | diff -0.0006
  2026-06 eq_eu_stoxx50  +0.0046 | +0.0051 | +0.0051 | diff +0.0005
  2026-09 eq_us_ndx      +0.0006 | +0.0007 | +0.0011 | diff +0.0005
  2025-09 eq_us_spx      -0.0030 | -0.0035 | -0.0035 | diff -0.0005
  2025-10 eq_us_spx      -0.0034 | -0.0039 | -0.0039 | diff -0.0005
  2026-05 eq_us_ndx      +0.0047 | +0.0052 | +0.0052 | diff +0.0005
  2026-05 eq_us_r2k      +0.0047 | +0.0052 | +0.0052 | diff +0.0005
  2026-02 eq_us_r2k      +0.0075 | +0.0079 | +0.0079 | diff +0.0004
  2026-09 fx_gbp         -0.0085 | -0.0085 | -0.0081 | diff +0.0004
  2024-06 eq_us_spx      -0.0024 | -0.0028 | -0.0028 | diff -0.0004
  2025-06 eq_us_spx      -0.0034 | -0.0038 | -0.0038 | diff -0.0004
  2026-04 eq_us_ndx      +0.0039 | +0.0043 | +0.0043 | diff +0.0004
  2026-04 eq_us_r2k      +0.0039 | +0.0043 | +0.0043 | diff +0.0004
  2026-04 eq_us_spx      -0.0028 | -0.0024 | -0.0024 | diff +0.0004
  2026-05 eq_eu_stoxx50  +0.0036 | +0.0040 | +0.0040 | diff +0.0004
  2026-05 eq_us_spx      -0.0030 | -0.0026 | -0.0026 | diff +0.0004
  2026-06 eq_us_r2k      +0.0050 | +0.0054 | +0.0054 | diff +0.0004
  2026-06 eq_us_spx      -0.0076 | -0.0072 | -0.0072 | diff +0.0004
  2024-09 eq_us_spx      -0.0020 | -0.0024 | -0.0024 | diff -0.0004
  2025-07 eq_us_spx      -0.0035 | -0.0039 | -0.0039 | diff -0.0004
  2025-08 eq_us_ndx      +0.0058 | +0.0054 | +0.0054 | diff -0.0004
  2025-08 eq_us_r2k      +0.0058 | +0.0054 | +0.0054 | diff -0.0004
  2026-09 fx_chf         -0.0110 | -0.0110 | -0.0106 | diff +0.0004
  2025-10 bd_us_30y      +0.0192 | +0.0195 | +0.0195 | diff +0.0003
  2026-02 eq_eu_stoxx50  +0.0058 | +0.0061 | +0.0061 | diff +0.0003
  2024-02 eq_eu_stoxx50  +0.0041 | +0.0038 | +0.0038 | diff -0.0003
  2024-02 eq_us_spx      -0.0024 | -0.0027 | -0.0027 | diff -0.0003
  2024-08 eq_us_spx      -0.0024 | -0.0027 | -0.0027 | diff -0.0003
  2024-01 eq_eu_stoxx50  +0.0040 | +0.0037 | +0.0037 | diff -0.0003
  2024-01 eq_us_spx      -0.0028 | -0.0031 | -0.0031 | diff -0.0003
  2024-03 eq_us_spx      -0.0025 | -0.0028 | -0.0028 | diff -0.0003
```
cells with |diff| > 0.0005: 10 | by month: 2025-08 1, 2026-09 9 | by market: bd_au_10y 1, eq_us_spx 1, fx_aud 1, fx_brl 1, fx_jpy 1, fx_mxn 1, fx_nok 1, fx_sek 1, fx_zar 1, st_au_2y 1
cells with |this run - frozen run| > 0.0005: 9

### trend: largest |this run - export| (export | frozen run | this run = fetched + store)
```
  2025-08 eq_us_ndx      +0.0054 | +0.0050 | +0.0050 | diff -0.0004
  2025-08 eq_us_r2k      +0.0054 | +0.0050 | +0.0050 | diff -0.0004
  2025-08 eq_us_spx      +0.0054 | +0.0050 | +0.0050 | diff -0.0004
  2026-05 eq_eu_stoxx50  +0.0040 | +0.0044 | +0.0044 | diff +0.0004
  2026-05 eq_us_ndx      +0.0040 | +0.0044 | +0.0044 | diff +0.0004
  2026-05 eq_us_r2k      +0.0040 | +0.0044 | +0.0044 | diff +0.0004
  2026-05 eq_us_spx      +0.0040 | +0.0044 | +0.0044 | diff +0.0004
  2026-06 eq_eu_stoxx50  +0.0047 | +0.0051 | +0.0051 | diff +0.0004
  2026-06 eq_us_r2k      +0.0047 | +0.0051 | +0.0051 | diff +0.0004
  2026-08 eq_eu_stoxx50  +0.0029 | +0.0032 | +0.0032 | diff +0.0003
  2026-08 eq_us_r2k      +0.0029 | +0.0032 | +0.0032 | diff +0.0003
  2026-08 eq_us_spx      +0.0029 | +0.0032 | +0.0032 | diff +0.0003
  2025-04 eq_us_r2k      -0.0043 | -0.0040 | -0.0040 | diff +0.0003
  2025-05 eq_eu_stoxx50  +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-05 eq_us_ndx      +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-06 eq_us_ndx      +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-06 eq_us_r2k      +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-06 eq_us_spx      +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-07 eq_eu_stoxx50  +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-07 eq_us_ndx      +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-07 eq_us_spx      +0.0049 | +0.0046 | +0.0046 | diff -0.0003
  2025-09 eq_eu_stoxx50  +0.0045 | +0.0042 | +0.0042 | diff -0.0003
  2025-09 eq_us_ndx      +0.0045 | +0.0042 | +0.0042 | diff -0.0003
  2025-09 eq_us_r2k      +0.0045 | +0.0042 | +0.0042 | diff -0.0003
  2025-09 eq_us_spx      +0.0045 | +0.0042 | +0.0042 | diff -0.0003
  2026-02 eq_eu_stoxx50  +0.0054 | +0.0057 | +0.0057 | diff +0.0003
  2026-02 eq_us_r2k      +0.0054 | +0.0057 | +0.0057 | diff +0.0003
  2026-04 eq_eu_stoxx50  +0.0033 | +0.0036 | +0.0036 | diff +0.0003
  2026-04 eq_us_ndx      +0.0033 | +0.0036 | +0.0036 | diff +0.0003
  2026-04 eq_us_r2k      +0.0033 | +0.0036 | +0.0036 | diff +0.0003
  2026-04 eq_us_spx      +0.0033 | +0.0036 | +0.0036 | diff +0.0003
  2025-10 cm_brent       -0.0138 | -0.0140 | -0.0140 | diff -0.0002
  2025-10 cm_cattle      +0.0138 | +0.0140 | +0.0140 | diff +0.0002
  2025-10 cm_coffee      +0.0138 | +0.0140 | +0.0140 | diff +0.0002
  2025-10 cm_copper      +0.0138 | +0.0140 | +0.0140 | diff +0.0002
  2025-10 cm_gold        +0.0138 | +0.0140 | +0.0140 | diff +0.0002
  2025-10 cm_platinum    +0.0138 | +0.0140 | +0.0140 | diff +0.0002
  2025-10 cm_silver      +0.0138 | +0.0140 | +0.0140 | diff +0.0002
  2025-10 cm_soybeans    +0.0138 | +0.0140 | +0.0140 | diff +0.0002
  2025-10 cm_sugar       -0.0138 | -0.0140 | -0.0140 | diff -0.0002
```
cells with |diff| > 0.0005: 0 | by month: - | by market: -
cells with |this run - frozen run| > 0.0005: 0

### carry: largest |this run - export| (export | frozen run | this run = fetched + store)
```
  2024-02 cm_heatoil     +0.0080 | +0.0078 | +0.0078 | diff -0.0002
  2024-02 cm_natgas      -0.0080 | -0.0078 | -0.0078 | diff +0.0002
  2024-03 cm_gasoline    +0.0082 | +0.0081 | +0.0081 | diff -0.0001
  2024-03 cm_natgas      -0.0082 | -0.0081 | -0.0081 | diff +0.0001
  2024-04 cm_gasoline    +0.0082 | +0.0081 | +0.0081 | diff -0.0001
  2024-04 cm_natgas      -0.0082 | -0.0081 | -0.0081 | diff +0.0001
  2024-02 bd_ca_10y      -0.0030 | -0.0029 | -0.0029 | diff +0.0001
  2024-02 bd_de_10y      -0.0027 | -0.0026 | -0.0026 | diff +0.0001
  2024-02 bd_jp_10y      +0.0030 | +0.0029 | +0.0029 | diff -0.0001
  2024-02 fx_chf         -0.0047 | -0.0046 | -0.0046 | diff +0.0001
  2024-02 fx_krw         -0.0041 | -0.0040 | -0.0040 | diff +0.0001
  2024-02 fx_mxn         +0.0047 | +0.0046 | +0.0046 | diff -0.0001
  2024-02 fx_sek         -0.0030 | -0.0029 | -0.0029 | diff +0.0001
  2024-02 fx_zar         +0.0041 | +0.0040 | +0.0040 | diff -0.0001
  2024-02 st_jp_2y       +0.0027 | +0.0026 | +0.0026 | diff -0.0001
  2024-03 bd_ca_10y      -0.0027 | -0.0026 | -0.0026 | diff +0.0001
  2024-03 bd_de_10y      -0.0030 | -0.0029 | -0.0029 | diff +0.0001
  2024-03 bd_jp_10y      +0.0030 | +0.0029 | +0.0029 | diff -0.0001
  2024-03 cm_heatoil     -0.0049 | -0.0048 | -0.0048 | diff +0.0001
  2024-03 cm_wti         +0.0049 | +0.0048 | +0.0048 | diff -0.0001
  2024-03 fx_brl         +0.0046 | +0.0045 | +0.0045 | diff -0.0001
  2024-03 fx_chf         -0.0046 | -0.0045 | -0.0045 | diff +0.0001
  2024-03 fx_eur         -0.0035 | -0.0034 | -0.0034 | diff +0.0001
  2024-03 fx_nzd         +0.0035 | +0.0034 | +0.0034 | diff -0.0001
  2024-03 st_jp_2y       +0.0027 | +0.0026 | +0.0026 | diff -0.0001
  2024-04 bd_ca_10y      -0.0027 | -0.0026 | -0.0026 | diff +0.0001
  2024-04 bd_de_10y      -0.0030 | -0.0029 | -0.0029 | diff +0.0001
  2024-04 bd_jp_10y      +0.0030 | +0.0029 | +0.0029 | diff -0.0001
  2024-04 cm_wti         +0.0049 | +0.0048 | +0.0048 | diff -0.0001
  2024-04 fx_brl         +0.0049 | +0.0048 | +0.0048 | diff -0.0001
  2024-04 fx_chf         -0.0049 | -0.0048 | -0.0048 | diff +0.0001
  2024-04 fx_eur         -0.0037 | -0.0036 | -0.0036 | diff +0.0001
  2024-04 fx_krw         -0.0043 | -0.0042 | -0.0042 | diff +0.0001
  2024-04 fx_nzd         +0.0037 | +0.0036 | +0.0036 | diff -0.0001
  2024-04 fx_zar         +0.0043 | +0.0042 | +0.0042 | diff -0.0001
  2024-04 st_jp_2y       +0.0027 | +0.0026 | +0.0026 | diff -0.0001
  2024-05 fx_aud         -0.0025 | -0.0024 | -0.0024 | diff +0.0001
  2024-05 fx_eur         -0.0037 | -0.0036 | -0.0036 | diff +0.0001
  2024-05 fx_jpy         -0.0054 | -0.0053 | -0.0053 | diff +0.0001
  2024-05 fx_mxn         +0.0054 | +0.0053 | +0.0053 | diff -0.0001
```
cells with |diff| > 0.0005: 0 | by month: - | by market: -
cells with |this run - frozen run| > 0.0005: 0

### value: largest |this run - export| (export | frozen run | this run = fetched + store)
```
  2025-10 eq_us_spx      -0.0100 | -0.0103 | -0.0103 | diff -0.0003
  2025-02 eq_us_spx      -0.0065 | -0.0067 | -0.0067 | diff -0.0002
  2025-07 eq_us_spx      -0.0087 | -0.0089 | -0.0089 | diff -0.0002
  2025-09 eq_us_spx      -0.0077 | -0.0079 | -0.0079 | diff -0.0002
  2025-10 bd_de_10y      -0.0124 | -0.0126 | -0.0126 | diff -0.0002
  2025-10 bd_us_30y      +0.0124 | +0.0126 | +0.0126 | diff +0.0002
  2025-10 fx_krw         +0.0096 | +0.0098 | +0.0098 | diff +0.0002
  2025-10 fx_mxn         -0.0096 | -0.0098 | -0.0098 | diff -0.0002
  2026-01 eq_us_spx      -0.0081 | -0.0083 | -0.0083 | diff -0.0002
  2026-02 eq_us_spx      -0.0089 | -0.0091 | -0.0091 | diff -0.0002
  2026-06 eq_us_spx      -0.0094 | -0.0092 | -0.0092 | diff +0.0002
  2026-09 eq_us_spx      -0.0059 | -0.0059 | -0.0061 | diff -0.0002
  2024-12 eq_us_spx      -0.0060 | -0.0062 | -0.0062 | diff -0.0002
  2025-08 eq_us_spx      -0.0091 | -0.0093 | -0.0093 | diff -0.0002
  2025-12 eq_us_spx      -0.0079 | -0.0081 | -0.0081 | diff -0.0002
  2026-09 bd_de_10y      -0.0085 | -0.0085 | -0.0087 | diff -0.0002
  2026-09 bd_us_30y      +0.0085 | +0.0085 | +0.0087 | diff +0.0002
  2024-02 bd_ca_10y      +0.0079 | +0.0078 | +0.0078 | diff -0.0001
  2024-02 bd_de_10y      -0.0079 | -0.0078 | -0.0078 | diff +0.0001
  2025-01 bd_de_10y      -0.0082 | -0.0081 | -0.0081 | diff +0.0001
  2025-01 bd_us_30y      +0.0082 | +0.0081 | +0.0081 | diff -0.0001
  2025-04 fx_krw         +0.0079 | +0.0078 | +0.0078 | diff -0.0001
  2025-04 fx_mxn         -0.0079 | -0.0078 | -0.0078 | diff +0.0001
  2025-05 eq_us_spx      -0.0087 | -0.0088 | -0.0088 | diff -0.0001
  2025-06 eq_us_spx      -0.0087 | -0.0088 | -0.0088 | diff -0.0001
  2026-03 bd_de_10y      -0.0105 | -0.0104 | -0.0104 | diff +0.0001
  2026-03 bd_us_30y      +0.0105 | +0.0104 | +0.0104 | diff -0.0001
  2026-06 fx_brl         -0.0102 | -0.0101 | -0.0101 | diff +0.0001
  2026-06 fx_krw         +0.0102 | +0.0101 | +0.0101 | diff -0.0001
  2024-01 bd_ca_10y      +0.0040 | +0.0039 | +0.0039 | diff -0.0001
  2024-01 bd_de_10y      -0.0066 | -0.0065 | -0.0065 | diff +0.0001
  2024-01 bd_gb_10y      -0.0040 | -0.0039 | -0.0039 | diff +0.0001
  2024-01 bd_jp_10y      +0.0066 | +0.0065 | +0.0065 | diff -0.0001
  2024-01 eq_us_spx      -0.0066 | -0.0067 | -0.0067 | diff -0.0001
  2024-01 fx_chf         -0.0047 | -0.0046 | -0.0046 | diff +0.0001
  2024-01 fx_krw         +0.0047 | +0.0046 | +0.0046 | diff -0.0001
  2024-02 bd_gb_10y      -0.0040 | -0.0039 | -0.0039 | diff +0.0001
  2024-02 bd_us_30y      +0.0040 | +0.0039 | +0.0039 | diff -0.0001
  2024-02 fx_chf         -0.0047 | -0.0046 | -0.0046 | diff +0.0001
  2024-02 fx_krw         +0.0047 | +0.0046 | +0.0046 | diff -0.0001
```
cells with |diff| > 0.0005: 0 | by month: - | by market: -
cells with |this run - frozen run| > 0.0005: 0

### econ: largest |this run - export| (export | frozen run | this run = fetched + store)
```
  2026-09 bd_au_10y      -0.0015 | -0.0015 | +0.0000 | diff +0.0015  sign
  2026-09 fx_nok         -0.0011 | -0.0011 | +0.0004 | diff +0.0015  sign
  2026-09 st_au_2y       -0.0015 | -0.0015 | +0.0000 | diff +0.0015  sign
  2026-09 fx_jpy         +0.0026 | +0.0025 | +0.0011 | diff -0.0015
  2026-09 fx_mxn         -0.0018 | -0.0019 | -0.0005 | diff +0.0013
  2026-09 fx_zar         -0.0015 | -0.0016 | -0.0002 | diff +0.0013
  2026-09 fx_aud         +0.0001 | +0.0000 | +0.0012 | diff +0.0011
  2026-09 fx_sek         -0.0014 | -0.0014 | -0.0006 | diff +0.0008
  2026-09 fx_brl         -0.0013 | -0.0013 | -0.0006 | diff +0.0007
  2026-09 fx_chf         -0.0013 | -0.0013 | -0.0007 | diff +0.0006
  2026-09 fx_gbp         -0.0011 | -0.0011 | -0.0006 | diff +0.0005
  2026-09 fx_nzd         -0.0014 | -0.0014 | -0.0010 | diff +0.0004
  2026-09 eq_us_ndx      -0.0004 | -0.0005 | -0.0001 | diff +0.0003
  2026-09 eq_us_r2k      -0.0004 | -0.0005 | -0.0001 | diff +0.0003
  2026-09 eq_us_spx      -0.0004 | -0.0005 | -0.0001 | diff +0.0003
  2026-09 fx_krw         +0.0010 | +0.0010 | +0.0007 | diff -0.0003
  2025-10 fx_zar         +0.0004 | +0.0002 | +0.0002 | diff -0.0002
  2025-10 fx_mxn         -0.0001 | -0.0003 | -0.0003 | diff -0.0002
  2026-06 fx_zar         +0.0007 | +0.0005 | +0.0005 | diff -0.0002
  2026-09 fx_cad         +0.0003 | +0.0003 | +0.0001 | diff -0.0002
  2026-01 fx_brl         +0.0022 | +0.0021 | +0.0021 | diff -0.0001
  2026-01 fx_jpy         +0.0032 | +0.0031 | +0.0031 | diff -0.0001
  2026-02 eq_us_ndx      +0.0021 | +0.0022 | +0.0022 | diff +0.0001
  2026-02 eq_us_r2k      +0.0021 | +0.0022 | +0.0022 | diff +0.0001
  2026-02 eq_us_spx      +0.0021 | +0.0022 | +0.0022 | diff +0.0001
  2026-02 fx_jpy         +0.0043 | +0.0042 | +0.0042 | diff -0.0001
  2026-03 fx_jpy         +0.0031 | +0.0032 | +0.0032 | diff +0.0001
  2026-05 bd_jp_10y      -0.0049 | -0.0050 | -0.0050 | diff -0.0001
  2026-05 st_jp_2y       -0.0049 | -0.0050 | -0.0050 | diff -0.0001
  2024-01 bd_jp_10y      -0.0008 | -0.0007 | -0.0007 | diff +0.0001
  2024-01 cm_brent       -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_cattle      -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_coffee      -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_copper      -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_corn        -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_cotton      -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_gasoline    -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_gold        -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_heatoil     -0.0010 | -0.0011 | -0.0011 | diff -0.0001
  2024-01 cm_natgas      -0.0010 | -0.0011 | -0.0011 | diff -0.0001
```
cells with |diff| > 0.0005: 10 | by month: 2026-09 10 | by market: bd_au_10y 1, fx_aud 1, fx_brl 1, fx_chf 1, fx_jpy 1, fx_mxn 1, fx_nok 1, fx_sek 1, fx_zar 1, st_au_2y 1
cells with |this run - frozen run| > 0.0005: 10

## 3. Attribution by source group
per variant: largest |difference| and sign differences per rule, against the export (gate) and against the frozen run; 'restores' = econ sign-difference cells of the fetched run (vs export) whose econ value equals the frozen run's again
of the 20 econ sign differences against the export, 3 are moved by the fetched data (fetched run != frozen run); the other 17 are already in the frozen run
```
  fetched + store (no file put back)                         vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen + store                                             vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  ALL non-Yahoo files frozen (fetched Y files)               vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
```
all non-Yahoo files frozen = frozen run exactly: YES (0.0000 in every rule) (77 s per engine run)

```
  fetched, OECD direct (SDMX files) FROZEN (3 files)         vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, OECD direct (SDMX files) FETCHED (3 files)         vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, FRED: OECD MEI rates / CPI / CLI, IMF FROZEN (19 files) vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, FRED: OECD MEI rates / CPI / CLI, IMF FETCHED (19 files) vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, BIS effective exchange rates (via FRED) FROZEN (15 files) vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  frozen, BIS effective exchange rates (via FRED) FETCHED (15 files) vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  fetched, FRED: Fed H.10 daily FX FROZEN (17 files)         vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, FRED: Fed H.10 daily FX FETCHED (17 files)         vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, FRED: Treasury daily yields FROZEN (6 files)      vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, FRED: Treasury daily yields FETCHED (6 files)      vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, FRED: other FROZEN (2 files)                      vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, FRED: other FETCHED (2 files)                      vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, central banks FROZEN (10 files)                   vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, central banks FETCHED (10 files)                   vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, Yahoo daily D_ FROZEN (35 files)                  vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, Yahoo daily D_ FETCHED (35 files)                  vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, EIA FROZEN (16 files)                             vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, EIA FETCHED (16 files)                             vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
  fetched, other FROZEN (2 files)                            vs export: book 0.0016 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0015 s20
                                                             vs frozen: book 0.0016 s0 | trend 0.0002 s0 | carry 0.0002 s0 | value 0.0002 s0 | econ 0.0015 s4 | econ cells restored exactly 0 of 3 moved, sign back to the export 0 of 20
  frozen, other FETCHED (2 files)                            vs export: book 0.0006 s1 | trend 0.0004 s0 | carry 0.0002 s0 | value 0.0003 s0 | econ 0.0002 s18
                                                             vs frozen: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | econ cells restored exactly 3 of 3 moved, sign back to the export 3 of 20
```

## 4. Economic trend sign differences: themes and files
econ sign differences of the fetched run against the export: 20 (cells; export | frozen run | fetched)
```
  2024-03 bd_ca_10y    econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2024-03 st_ca_2y     econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2024-04 fx_aud       econ 0.0000 | -0.0001 | -0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2024-11 bd_ca_10y    econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2024-11 st_ca_2y     econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2025-05 fx_zar       econ 0.0001 | 0.0000 | 0.0000 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2025-08 fx_cad       econ 0.0001 | 0.0000 | 0.0000 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2025-09 bd_gb_10y    econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2025-09 st_gb_5y     econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2025-10 fx_cad       econ 0.0000 | -0.0001 | -0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2026-02 bd_au_10y    econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2026-02 st_au_2y     econ 0.0000 | 0.0001 | 0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2026-05 fx_brl       econ 0.0001 | 0.0000 | 0.0000 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2026-06 fx_mxn       econ 0.0001 | 0.0000 | 0.0000 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2026-07 fx_mxn       econ 0.0000 | -0.0001 | -0.0001 | themes moved by the fetched data: none | already different in the frozen run: s_econ, risk
  2026-09 bd_au_10y    econ -0.0015 | -0.0015 | 0.0000 | themes moved by the fetched data: s_econ -0.3210->0.0087, trade ->-1.6140 | already different in the frozen run: s_econ, risk
  2026-09 bd_gb_10y    econ -0.0001 | 0.0000 | 0.0000 | themes moved by the fetched data: s_econ -0.0075->0.0014, trade ->-0.0559 | already different in the frozen run: s_econ, risk
  2026-09 fx_nok       econ -0.0011 | -0.0011 | 0.0004 | themes moved by the fetched data: s_econ -0.2407->0.0812, trade ->-1.8364 | already different in the frozen run: none
  2026-09 st_au_2y     econ -0.0015 | -0.0015 | 0.0000 | themes moved by the fetched data: s_econ -0.3210->0.0087, trade ->-1.6140 | already different in the frozen run: s_econ, risk
  2026-09 st_gb_5y     econ -0.0001 | 0.0000 | 0.0000 | themes moved by the fetched data: s_econ -0.0075->0.0014, trade ->-0.0559 | already different in the frozen run: s_econ, risk
```
groups whose put-back or take-over moves at least one of these cells back: BIS effective exchange rates (via FRED), FRED: other, OECD direct (SDMX files), FRED: OECD MEI rates / CPI / CLI, IMF, central banks, FRED: Treasury daily yields, EIA, FRED: Fed H.10 daily FX, Yahoo daily D_, other
single-file put-back runs (fetched set, ONE file frozen): 125 candidate files
```
  research/NBAUBIS.csv               econ cells restored exactly 2 of 3 moved, sign back 2 of 20 | vs fetched run: book 0.0014 s0 | trend 0.0002 s0 | carry 0.0001 s0 | value 0.0002 s0 | econ 0.0015 s3 | vs export: book 0.0016 econ 0.0016 s19
  research/NBBRBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0008 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0008 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBCABIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0001 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0002 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBCHBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0006 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0000 s0 | econ 0.0007 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBCNBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0012 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0001 s0 | econ 0.0011 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBGBBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0006 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0001 s0 | econ 0.0005 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBINBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0001 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBJPBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0016 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0001 s0 | econ 0.0015 s16 | vs export: book 0.0016 econ 0.0015 s36
  research/NBKRBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0003 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0000 s0 | econ 0.0003 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBMXBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0015 s0 | trend 0.0000 s0 | carry 0.0001 s0 | value 0.0001 s0 | econ 0.0015 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBNOBIS.csv               econ cells restored exactly 1 of 3 moved, sign back 1 of 20 | vs fetched run: book 0.0015 s0 | trend 0.0000 s0 | carry 0.0001 s0 | value 0.0000 s0 | econ 0.0015 s1 | vs export: book 0.0016 econ 0.0015 s19
  research/NBNZBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0004 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0000 s0 | econ 0.0005 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBSEBIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0009 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0000 s0 | econ 0.0008 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/NBUSBIS.csv               econ cells restored exactly 1 of 3 moved, sign back 1 of 20 | vs fetched run: book 0.0016 s0 | trend 0.0001 s0 | carry 0.0001 s0 | value 0.0001 s0 | econ 0.0015 s18 | vs export: book 0.0015 econ 0.0015 s36
  research/NBZABIS.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0015 s0 | trend 0.0000 s0 | carry 0.0001 s0 | value 0.0000 s0 | econ 0.0015 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/BAA10YM.csv               econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/TB3MS.csv                 econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/oecd_cli.csv              econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/oecd_cpi_yoy.csv          econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/oecd_ir3tib_EA.csv        econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  IR3TIB01CAM156N.csv                econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  IR3TIB01CHM156N.csv                econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  IR3TIB01DEM156N.csv                econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  IR3TIB01JPM156N.csv                econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  IR3TIB01SEM156N.csv                econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  IRSTCI01CHM156N.csv                econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  IRSTCI01JPM156N.csv                econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01AUM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01CNM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01FRM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01KRM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01MXM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01NOM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01NZM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01USM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IR3TIB01ZAM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IRSTCI01BRM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IRSTCI01KRM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/IRSTCI01ZAM156N.csv       econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_au_f2.csv              econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_ca_yields.csv          econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_ca_yields_legacy.csv   econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_de_10y.csv             econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_de_10y_m.csv           econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_de_2y.csv              econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_de_2y_m.csv            econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
  research/cb_gb_yields.csv          econ cells restored exactly 0 of 3 moved, sign back 0 of 20 | vs fetched run: book 0.0000 s0 | trend 0.0000 s0 | carry 0.0000 s0 | value 0.0000 s0 | econ 0.0000 s0 | vs export: book 0.0016 econ 0.0015 s20
```
not run (time budget): research/cb_jp_jgb_all.csv, research/cb_jp_jgb_recent.csv, research/DFII10.csv, research/DGS10.csv, research/DGS2.csv, research/DGS30.csv, research/DGS5.csv, research/T10YIE.csv, research/eia_cl1.xls, research/eia_cl2.xls, research/eia_cl3.xls, research/eia_cl4.xls, research/eia_ho1.xls, research/eia_ho2.xls, research/eia_ho3.xls, research/eia_ho4.xls, research/eia_ng1.xls, research/eia_ng2.xls, research/eia_ng3.xls, research/eia_ng4.xls, research/eia_rb1.xls, research/eia_rb2.xls, research/eia_rb3.xls, research/eia_rb4.xls, research/DEXBZUS.csv, research/DEXCAUS.csv, research/DEXCHUS.csv, research/DEXHKUS.csv, research/DEXINUS.csv, research/DEXJPUS.csv, research/DEXKOUS.csv, research/DEXMXUS.csv, research/DEXNOUS.csv, research/DEXSDUS.csv, research/DEXSFUS.csv, research/DEXSZUS.csv, research/DEXTAUS.csv, research/DEXUSAL.csv, research/DEXUSEU.csv, research/DEXUSNZ.csv, research/DEXUSUK.csv, research/D_000001_SS.csv, research/D_BZ_F.csv, research/D_CL_F.csv, research/D_CT_F.csv, research/D_EZA.csv, research/D_GC_F.csv, research/D_GLD.csv, research/D_HG_F.csv, research/D_HO_F.csv, research/D_KC_F.csv, research/D_LE_F.csv, research/D_NG_F.csv, research/D_PL_F.csv, research/D_RB_F.csv, research/D_SB_F.csv, research/D_SI_F.csv, research/D_ZC_F.csv, research/D_ZS_F.csv, research/D_ZW_F.csv, research/D__AXJO.csv, research/D__BSESN.csv, research/D__BVSP.csv, research/D__FCHI.csv, research/D__FTSE.csv, research/D__GDAXI.csv, research/D__GSPC.csv, research/D__GSPTSE.csv, research/D__HSI.csv, research/D__IXIC.csv, research/D__KS11.csv, research/D__MXX.csv, research/D__N225.csv, research/D__RUT.csv, research/D__STOXX50E.csv, research/D__TWII.csv, research/french_5f.zip, research/wb_pinksheet_monthly.xlsx

per sign-difference cell: the file(s) whose frozen copy alone restores it
```
  2024-03 bd_ca_10y    same econ value in the frozen run (not caused by the fetched data)
  2024-03 st_ca_2y     same econ value in the frozen run (not caused by the fetched data)
  2024-04 fx_aud       same econ value in the frozen run (not caused by the fetched data)
  2024-11 bd_ca_10y    same econ value in the frozen run (not caused by the fetched data)
  2024-11 st_ca_2y     same econ value in the frozen run (not caused by the fetched data)
  2025-05 fx_zar       same econ value in the frozen run (not caused by the fetched data)
  2025-08 fx_cad       same econ value in the frozen run (not caused by the fetched data)
  2025-09 bd_gb_10y    same econ value in the frozen run (not caused by the fetched data)
  2025-09 st_gb_5y     same econ value in the frozen run (not caused by the fetched data)
  2025-10 fx_cad       same econ value in the frozen run (not caused by the fetched data)
  2026-02 bd_au_10y    same econ value in the frozen run (not caused by the fetched data)
  2026-02 st_au_2y     same econ value in the frozen run (not caused by the fetched data)
  2026-05 fx_brl       same econ value in the frozen run (not caused by the fetched data)
  2026-06 fx_mxn       same econ value in the frozen run (not caused by the fetched data)
  2026-07 fx_mxn       same econ value in the frozen run (not caused by the fetched data)
  2026-09 bd_au_10y    research/NBAUBIS.csv
  2026-09 bd_gb_10y    same econ value in the frozen run (not caused by the fetched data)
  2026-09 fx_nok       research/NBNOBIS.csv, research/NBUSBIS.csv
  2026-09 st_au_2y     research/NBAUBIS.csv
  2026-09 st_gb_5y     same econ value in the frozen run (not caused by the fetched data)
```

the files found: revisions of values the frozen file held (a) vs values the frozen file did not hold (b), observations <= 2026-09-30
  research/NBAUBIS.csv: (a) revised rows 0, months -
                        (b) rows not in the frozen file 2, months 2026-08..2026-09
  research/NBNOBIS.csv: (a) revised rows 0, months -
                        (b) rows not in the frozen file 2, months 2026-08..2026-09
  research/NBUSBIS.csv: (a) revised rows 0, months -
                        (b) rows not in the frozen file 2, months 2026-08..2026-09

total time 91 min
