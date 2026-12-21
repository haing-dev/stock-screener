# Event sources (events_v1.json)

Written 2026-12-21 with PART4_DRAFT.md, for the checker. For each scored event: the series it reads, where the file is (or will be) kept,
the first date of the file, and the first historical origin the usual rate can use (4.7: the later of 1990-01-02 and the first date
at which every input and the event's own look-back exist; the look-back is 252 NYSE days, taken here as one calendar year, plus
126 NYSE days for C3_MOVE_EXTENDS and C4_ROTATION_REVERSES, and 12 months of releases for the monthly events). The last column
counts the years of complete 52-week windows that the usual rate has at the first cycle (2027-01-09), rounded down; 4.7 asks for
at least 5 (1,260 historical origins) for every horizon.

First dates: files already in a store were read from the branches on 2026-12-21 (monitor-data ba1cae1, situations-data c264bb9);
files marked new were read from their copies on branch macro-data (same fetch functions) where one exists; FEDTARGET and the daily
ITB / IYT / XRT / CC=F files are not held anywhere yet: their first dates are the documented or monthly-copy dates and must be
confirmed by the first fetch of the dry cycle (4.6 item 2). Nothing here reads a value of any series.

## Series

| Series | Source | File (store) | Frequency | Status | First date |
|---|---|---|---|---|---|
| GSPC | Yahoo ^GSPC, daily close (price index, no dividends) | monitor-data:D__GSPC.csv | daily | held | 1970-01-02 |
| VIXCLS | FRED VIXCLS, daily close | monitor-data:VIXCLS.csv | daily | held | 1990-01-02 |
| DGS10 | FRED DGS10, 10-year Treasury constant-maturity yield, daily | monitor-data:DGS10.csv | daily | held | 1962-01-02 |
| DTWEXBGS | FRED DTWEXBGS, broad dollar index (Fed H.10), daily, published weekly | monitor-data:DTWEXBGS.csv | daily | held | 2006-01-02 |
| WALCL | FRED WALCL, Fed total assets, weekly (Wednesday), millions of dollars | monitor-data:WALCL.csv | weekly | held | 2002-12-18 |
| WTREGEN | FRED WTREGEN, Treasury General Account, weekly (Wednesday), millions of dollars | monitor-data:WTREGEN.csv | weekly | held | 2002-12-18 |
| RRPONTSYD | FRED RRPONTSYD, overnight reverse repos, daily, billions of dollars | monitor-data:RRPONTSYD.csv | daily | held | 2003-02-07 |
| CPILFENS | FRED CPILFENS, core CPI, not seasonally adjusted (never revised), monthly | monitor-data:CPILFENS.csv | monthly | held | 1957-01 |
| UNRATE_FR | ALFRED first release of UNRATE, monthly | monitor-data:UNRATE_FR.csv | monthly | held | 1960-03 |
| GS10 | FRED GS10, monthly average of the 10-year yield | monitor-data:GS10.csv | monthly | held | 1953-04 |
| GS2 | FRED GS2, monthly average of the 2-year yield | monitor-data:GS2.csv | monthly | held | 1976-06 |
| TB3MS | FRED TB3MS, 3-month T-bill, monthly average | monitor-data:TB3MS.csv | monthly | held | 1934-01 |
| SPY | Yahoo SPY, daily adjusted close (dividends reinvested) | situations-data:D_SPY.csv -> forecast-data:D_SPY.csv | daily | same fetch (situations inputs) | 1993-01-29 |
| SHY | Yahoo SHY, daily adjusted close (dividends reinvested) | situations-data:D_SHY.csv -> forecast-data:D_SHY.csv | daily | same fetch (situations inputs) | 2002-07-30 |
| IEF | Yahoo IEF, daily adjusted close (dividends reinvested) | situations-data:D_IEF.csv -> forecast-data:D_IEF.csv | daily | same fetch (situations inputs) | 2002-07-30 |
| TLT | Yahoo TLT, daily adjusted close (dividends reinvested) | situations-data:D_TLT.csv -> forecast-data:D_TLT.csv | daily | same fetch (situations inputs) | 2002-07-30 |
| GLD | Yahoo GLD, daily adjusted close (dividends reinvested) | situations-data:D_GLD.csv -> forecast-data:D_GLD.csv | daily | same fetch (situations inputs) | 2004-11-18 |
| EFA | Yahoo EFA, daily adjusted close (dividends reinvested) | situations-data:D_EFA.csv -> forecast-data:D_EFA.csv | daily | same fetch (situations inputs) | 2001-08-27 |
| XLB | Yahoo XLB, daily adjusted close (dividends reinvested) | situations-data:D_XLB.csv -> forecast-data:D_XLB.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLE | Yahoo XLE, daily adjusted close (dividends reinvested) | situations-data:D_XLE.csv -> forecast-data:D_XLE.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLF | Yahoo XLF, daily adjusted close (dividends reinvested) | situations-data:D_XLF.csv -> forecast-data:D_XLF.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLI | Yahoo XLI, daily adjusted close (dividends reinvested) | situations-data:D_XLI.csv -> forecast-data:D_XLI.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLK | Yahoo XLK, daily adjusted close (dividends reinvested) | situations-data:D_XLK.csv -> forecast-data:D_XLK.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLP | Yahoo XLP, daily adjusted close (dividends reinvested) | situations-data:D_XLP.csv -> forecast-data:D_XLP.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLU | Yahoo XLU, daily adjusted close (dividends reinvested) | situations-data:D_XLU.csv -> forecast-data:D_XLU.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLV | Yahoo XLV, daily adjusted close (dividends reinvested) | situations-data:D_XLV.csv -> forecast-data:D_XLV.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| XLY | Yahoo XLY, daily adjusted close (dividends reinvested) | situations-data:D_XLY.csv -> forecast-data:D_XLY.csv | daily | same fetch (situations inputs) | 1998-12-22 |
| DGS2 | FRED DGS2, 2-year Treasury constant-maturity yield, daily | situations-data:DGS2.csv -> forecast-data:DGS2.csv | daily | same fetch (situations inputs) | 1976-06-01 |
| DCOILWTICO | FRED DCOILWTICO, WTI spot (EIA), daily | situations-data:DCOILWTICO.csv -> forecast-data:DCOILWTICO.csv | daily | same fetch (situations inputs) | 1986-01-02 |
| DEXUSEU | FRED DEXUSEU, dollars per euro (Fed H.10), daily | forecast-data:DEXUSEU.csv | daily | new | 1999-01-04 |
| DEXJPUS | FRED DEXJPUS, yen per dollar (Fed H.10), daily | forecast-data:DEXJPUS.csv | daily | new | 1971-01-04 |
| T5YIFR | FRED T5YIFR, 5-year, 5-year forward inflation expectation, daily | forecast-data:T5YIFR.csv | daily | new | 2003-01-02 |
| FEDTARGET | FRED DFEDTARU (upper limit of the target range, daily, from 2008-12-16) spliced with DFEDTAR (target rate, daily, to 2008-12-15) | forecast-data:DFEDTARU.csv + DFEDTAR.csv | daily | new | 1982-09-27 |
| ITB | Yahoo ITB, daily adjusted close | forecast-data:D_ITB.csv | daily | new | 2006-05-01 |
| IYT | Yahoo IYT, daily adjusted close | forecast-data:D_IYT.csv | daily | new | 2004-01-01 |
| XRT | Yahoo XRT, daily adjusted close | forecast-data:D_XRT.csv | daily | new | 2006-06-01 |
| HG_F | Yahoo HG=F, front copper futures, daily close (continuous front contract, price) | forecast-data:D_HG_F.csv | daily | new | 2000-08-30 |
| CC_F | Yahoo CC=F, front cocoa futures, daily close (continuous front contract, price) | forecast-data:D_CC_F.csv | daily | new | 2000-01 |

## Events

| Event | Cards | Series | Latest first date among its series | Usual-rate history from | Years of 52-week windows at 2027-01-09 |
|---|---|---|---|---|---|
| C1_POLICY_LOWER | 1,3 | FEDTARGET | 1982-09-27 | 1990-01-02 | 36 |
| C1_Y10_UP | 1 | DGS10 | 1962-01-02 | 1990-01-02 | 36 |
| C1_SPY_GT_SHY | 1 | SPY, SHY | 2002-07-30 | 2003-07-31 | 22 |
| C1_NETLIQ_UP | 1 | WALCL, WTREGEN, RRPONTSYD | 2003-02-07 | 2004-02-08 | 21 |
| C1_LEADERS_DOWN | 1 | ITB, IYT, XRT | 2006-06-01 | 2007-06-02 | 18 |
| C1_CORE_CPI_UP | 1 | CPILFENS | 1957-01-01 | 1990-01-02 | 36 |
| C1_USD_DOWN | 1 | DTWEXBGS | 2006-01-02 | 2007-01-03 | 19 |
| C1_GOLD_UP | 1 | GLD | 2004-11-18 | 2005-11-19 | 20 |
| C1_COPPER_UP | 1,5 | HG_F | 2000-08-30 | 2001-08-31 | 24 |
| C2_Y10_UP25 | 2 | DGS10 | 1962-01-02 | 1990-01-02 | 36 |
| C2_STOCK_BOND_CORR_W | 2 | SPY, IEF | 2002-07-30 | 2003-07-31 | no 52-week horizon (23 years of its own windows) |
| C2_US_ALL_FALL | 2 | DGS10, DTWEXBGS, GSPC | 2006-01-02 | 2007-01-03 | no 52-week horizon (19 years of its own windows) |
| C2_SPX_DOWN4 | 2 | GSPC | 1970-01-02 | 1990-01-02 | 36 |
| C2_US_LAGS_EAFE | 2 | SPY, EFA | 2001-08-27 | 2002-08-28 | 23 |
| C2_EUR_UP | 2 | DEXUSEU | 1999-01-04 | 2000-01-05 | 26 |
| C2_YEN_UP | 2 | DEXJPUS | 1971-01-04 | 1990-01-02 | 36 |
| C2_CORE_CPI_GE3 | 2 | CPILFENS | 1957-01-01 | 1990-01-02 | 36 |
| C2_FWD_INFL_UP | 2 | T5YIFR | 2003-01-02 | 2004-01-03 | 22 |
| C3_CURVE_STEEPER | 3 | DGS10, DGS2 | 1976-06-01 | 1990-01-02 | 36 |
| C3_STOCK_BOND_CORR_D | 3 | SPY, IEF | 2002-07-30 | 2003-07-31 | 22 |
| C3_VIX_ABOVE25 | 3 | VIXCLS | 1990-01-02 | 1991-01-03 | 35 |
| C3_MOVE_EXTENDS | 3 | SPY, TLT, IEF, GLD, EFA, DCOILWTICO, HG_F, DEXUSEU, DEXJPUS, DTWEXBGS | fifth market to qualify: HG_F 2000-08-30 (after DEXJPUS, DCOILWTICO, SPY, DEXUSEU) | 2001-08-31 | 24 |
| C3_SPX_DOWN10 | 3 | GSPC | 1970-01-02 | 1990-01-02 | 36 |
| C4_FALL3_IN_4W | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_FALL10_IN_13W | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_WIDER_4W | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_VIX_UP | 4 | VIXCLS | 1990-01-02 | 1991-01-03 | no 52-week horizon (35 years of its own windows) |
| C4_UP_TO_EXPIRY | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_DOWN_AFTER_EXPIRY | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_SEASON_TO_JAN15 | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_SEASON_FALL5 | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_ROTATION_REVERSES | 4 | XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY | 1998-12-22 | 2000-06-22 | no 52-week horizon (26 years of its own windows) |
| C4_STOCKS_BONDS_FALL | 4 | SPY, TLT | 2002-07-30 | 2003-07-31 | no 52-week horizon (23 years of its own windows) |
| C4_CURVE_M3_STEEPER | 4 | GS10, GS2 | 1976-06-01 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C4_FED_ASSETS_UP | 4 | WALCL | 2002-12-18 | 2003-12-19 | no 52-week horizon (22 years of its own windows) |
| C4_SPX_UP_13W | 4 | GSPC | 1970-01-02 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C5_WTI_UP | 5 | DCOILWTICO | 1986-01-02 | 1990-01-02 | 36 |
| C5_JOBLESS_GAP | 5 | UNRATE_FR | 1960-03-01 | 1990-01-02 | no 52-week horizon (36 years of its own windows) |
| C5_WTI_TREND_GOES_ON | 5 | DCOILWTICO | 1986-01-02 | 1990-01-02 | 36 |
| C5_COPPER_TREND_GOES_ON | 5 | HG_F | 2000-08-30 | 2001-08-31 | 24 |
| C5_COCOA_TREND_GOES_ON | 5 | CC_F | 2000-01-01 | 2001-01-01 | 25 |
| C5_COCOA_UP | 5 | CC_F | 2000-01-01 | 2001-01-01 | 25 |

Notes:
- C3_MOVE_EXTENDS chooses among the markets of its list that have 252 observations before the origin and needs at least 5 of them; the
  fifth to qualify is copper (HG_F, first date 2000-08-30), so its usual-rate history starts about 2001-08-31; the other markets join
  as their files allow (TLT, IEF 2003-07; GLD 2005-11; DTWEXBGS 2007-01).
- The monthly events (C1_CORE_CPI_UP, C2_CORE_CPI_GE3, C4_CURVE_M3_STEEPER, C5_JOBLESS_GAP) read files that start decades before 1990, so
  their history starts on 1990-01-02.
- FEDTARGET is a splice: DFEDTAR (1982-09-27 to 2008-12-15) and DFEDTARU (from 2008-12-16). Both are daily FRED series; neither is in a
  store today.
- DTWEXBGS starts in 2006: C1_USD_DOWN, C2_US_ALL_FALL and C3_MOVE_EXTENDS (dollar leg) have the shortest histories among the held series.
- CC_F: only a monthly copy (2000-01) is held anywhere today; if the daily file starts later than 2020-01, the cocoa events would have
  fewer than 5 years of 52-week windows and would be asked but left out of the deciding comparisons at 52 weeks (4.7), which do not use
  52-week answers anyway (4.8).
