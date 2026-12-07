"""Market monitor checks (macro/monitor, MONITOR_PROTOCOL.md part 1), no network: invented raw files for every source
-> full board; truncation test (raw data cut at eight dates leaves every earlier reading unchanged); hand-worked rules
(rank, base-change rule, SEC trailing year, RTDSM vintages, calendar); parsers on fixtures; registry = protocol table;
no outcome field in the JSON; LSEG templates + PC lib on a mock refreshed workbook (fifths only); page fragments.

    python tests/monitor_smoke.py          (also run by tests/run_tests.py)
"""
import csv
import datetime as dt
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import warnings

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
warnings.filterwarnings("ignore")
CUTS = ["1979-06-30", "1987-09-30", "1994-12-31", "2000-02-29", "2007-06-30", "2012-08-31", "2019-12-31", "2024-03-31"]


# ===================================================================== invented raw data
def _w(path, rows, header=("date", "value")):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def make_raw(raw, seed=11):
    import macro.registry as MC
    rng = np.random.default_rng(seed)
    os.makedirs(os.path.join(raw, "research"), exist_ok=True)
    os.makedirs(os.path.join(raw, "monitor"), exist_ok=True)
    R_, M_ = os.path.join(raw, "research"), os.path.join(raw, "monitor")
    walk = lambda n, s=1.0, lv=100.0: np.abs(lv + np.cumsum(rng.normal(0, s, n))) + 1  # noqa: E731

    def monthly(name, start, end="2026-09", lv=100.0, s=1.0, where=R_, q=False):
        idx = pd.date_range(start + "-01", end + "-01", freq="QS" if q else "MS")
        _w(os.path.join(where, name + ".csv"), [(d.strftime("%Y-%m-%d"), round(v, 4)) for d, v in zip(idx, walk(len(idx), s, lv))])

    def daily(name, start, end="2026-10-30", lv=100.0, s=0.5, freq="B", where=R_):
        idx = pd.date_range(start, end, freq=freq)
        _w(os.path.join(where, name + ".csv"), [(d.strftime("%Y-%m-%d"), round(v, 4)) for d, v in zip(idx, walk(len(idx), s, lv))])

    for sid, st, lv, s in (("UNRATE_FR", "1960-03", 5, 0.1), ("PAYEMS_FR", "1955-05", 50000, 150), ("INDPRO_FR", "1927-01", 50, 0.5),
                           ("INDPRO", "1919-01", 50, 0.5), ("HOUST_FR", "1960-07", 1400, 40), ("CPIAUCNS", "1913-01", 10, 0.05),
                           ("CPILFENS", "1957-01", 30, 0.08), ("MICH", "1978-01", 3, 0.2), ("GS10", "1953-04", 5, 0.15),
                           ("TB3MS", "1934-01", 4, 0.15), ("GS1", "1953-04", 4, 0.15), ("GS2", "1976-06", 5, 0.15),
                           ("FEDFUNDS", "1954-07", 4, 0.2), ("BAA10YM", "1953-04", 2, 0.08), ("AAA10YM", "1953-04", 1, 0.05),
                           ("WTISPLC", "1946-01", 20, 1.0), ("EXSFUS", "1971-01", 5, 0.1), ("EXINUS", "1973-01", 40, 0.5),
                           ("EXKOUS", "1981-04", 900, 10), ("EXMXUS", "1993-11", 10, 0.2), ("EXBZUS", "1995-01", 2, 0.05),
                           ("IRLTLT01DEM156N", "1956-05", 5, 0.15), ("IRLTLT01GBM156N", "1960-01", 6, 0.15),
                           ("DNRGRC1M027SBEA", "1959-01", 50, 1), ("PCE", "1959-01", 1000, 10)):
        monthly(sid, st, lv=lv, s=s)
    monthly("TWEXMMTH", "1973-01", "2019-12", 100, 1)
    for sid, st in (("finra_margin", "1997-01"), ("ritter_ipo", "1960-01"), ("mspd_bills", "2001-01"),
                    ("mspd_marketable", "2001-01")):
        monthly(sid, st, lv=1000 if sid != "mspd_bills" else 200, s=10, where=M_)
    monthly("A191RL1Q225SBEA_FR", "1991-10", lv=2.5, s=0.5, q=True)       # BEA growth rate, first release (1.0.1)
    for sid, st, lv in (("GDPC1_FR", "1991-10", 8000), ("GDPC1", "1947-01", 8000), ("NCBEILQ027S_FR", "2013-04", 30000),
                        ("HNOCEAQ027S_FR", "2013-04", 20000), ("TFAABSHNO_FR", "2013-04", 70000)):
        monthly(sid, st, lv=lv, s=lv / 200, q=True)
    monthly("DRTSCILM", "1990-04", lv=10, s=5, q=True)
    monthly("GDP", "1991-10", lv=6000, s=40, q=True, where=raw)               # first release under the plain id
    monthly("M2SL", "1980-01", lv=1500, s=10, where=raw)
    json.dump({"fetched": "2026-11-01 01:04 UTC", "fred_key": True,
               "series": {"GDP": {"how": "first release"}, "M2SL": {"how": "first release"}}},
              open(os.path.join(raw, "manifest.json"), "w"))
    for sid, st, lv, s, fq in (("DGS10", "1962-01-02", 5, 0.03, "B"), ("T10YIE", "2003-01-02", 2, 0.01, "B"),
                               ("VIXCLS", "1990-01-02", 18, 0.5, "B"), ("WALCL", "2002-12-18", 3e6, 1e4, "W-WED"),
                               ("WTREGEN", "2002-12-18", 3e5, 3e3, "W-WED"), ("RRPONTSYD", "2003-02-07", 50, 5, "B"),
                               ("DTWEXBGS", "2006-01-02", 110, 0.3, "B"), ("D__GSPC", "1970-01-02", 90, 1, "B"),
                               ("D__VIX3M", "2006-07-17", 20, 0.4, "B"), ("ICNSA", "1967-01-07", 300000, 3000, "W-SAT")):
        daily(sid, st, lv=lv, s=s, freq=fq)
    syms = sorted(set(["SPY", "HYG", "IEF", "KBE", "XLE", "XLK", "SMH", "IGV", "VOX", "IWM", "RSP", "XLP", "XLY"]
                      + [i["etf"] for i in MC.INDUSTRIES]))
    for s in syms:
        st = {"SPY": "1993-01", "HYG": "2007-04", "IEF": "2002-07", "RSP": "2003-05"}.get(s, "2001-01")
        idx = list(pd.date_range(st + "-01", "2026-10-01", freq="MS"))
        px = 50 * np.exp(np.cumsum(rng.normal(0.006, 0.05, len(idx))))
        _w(os.path.join(raw, "Y_" + s + ".csv"), [(d.strftime("%Y-%m-%d"), round(v, 4)) for d, v in zip(idx, px)])
    idx = list(pd.date_range("1985-01-01", "2026-10-01", freq="MS"))
    _w(os.path.join(raw, "Y_DX_Y_NYB.csv"), [(d.strftime("%Y-%m-%d"), round(v, 3)) for d, v in zip(idx, walk(len(idx), 1, 100))])
    cols = sorted({c for i in MC.INDUSTRIES for c in i["proxy"]} | {"Chips", "Hardw", "Softw", "LabEq", "Telcm", "Banks",
                                                                    "Oil", "Rtail", "Autos", "Clths", "Meals"})
    months = ["%d-%02d" % (y, m) for y in range(1926, 2027) for m in range(1, 13) if "1926-07" <= "%d-%02d" % (y, m) <= "2026-09"]
    json.dump({k: {c: float(rng.normal(0.008, 0.055)) for c in cols} for k in months}, open(os.path.join(raw, "FR_IND.json"), "w"))
    json.dump({k: {"Mkt-RF": float(rng.normal(0.006, 0.045)), "SMB": float(rng.normal(0.001, 0.03)), "HML": 0.0, "RF": 0.003}
               for k in months}, open(os.path.join(raw, "FR_FF.json"), "w"))
    # Shiller (xlsx content under the .xls name: pandas reads by content)
    rows = [["x"] * 5 for _ in range(7)] + [["Date", "P", "D", "E", "CPI"]]
    p, e, c = 5.0, 0.4, 12.0
    for y in range(1871, 2025):
        for m in range(1, 13):
            if (y, m) > (2024, 9):
                break
            p *= np.exp(rng.normal(0.004, 0.04))
            e *= np.exp(rng.normal(0.003, 0.02))
            c *= 1.002
            rows.append(["%d.%02d" % (y, m), p, p * 0.03, e if (y, m) <= (2024, 6) else None, c])
    pd.DataFrame(rows).to_excel(os.path.join(R_, "shiller_ie_data.xls"), sheet_name="Data", header=False, index=False, engine="openpyxl")
    wbr = [["x"] * 3 for _ in range(4)] + [[None, "Crude oil, average", "Copper"], [None, "($/bbl)", "($/mt)"]]
    for y in range(1960, 2027):
        for m in range(1, 13):
            if (y, m) <= (2026, 9):
                wbr.append(["%dM%02d" % (y, m), float(walk(1, 1, 20)[0]), float(1000 + 10 * (y - 1960) + rng.normal(0, 30))])
    pd.DataFrame(wbr).to_excel(os.path.join(R_, "wb_pinksheet_monthly.xlsx"), sheet_name="Monthly Prices", header=False, index=False)
    for k in (1, 2):
        idx = pd.date_range("1983-04-04", "2024-06-28", freq="B")
        df = pd.DataFrame({"Date": idx, "Price": walk(len(idx), 0.3, 40 - k)})
        with pd.ExcelWriter(os.path.join(R_, "eia_cl%d.xls" % k), engine="openpyxl") as xw:
            pd.DataFrame([["Back to Contents"], ["Sourcekey"]]).to_excel(xw, sheet_name="Data 1", header=False, index=False)
            df.to_excel(xw, sheet_name="Data 1", startrow=2, index=False)
    idx = pd.date_range("1987-07-23", "2026-10-29", freq="W-THU")
    b = rng.uniform(0.2, 0.5, len(idx))
    ar = [["Reported", None, None, None]] * 5 + [[d.to_pydatetime(), bb, 0.3, 0.7 - bb] for d, bb in zip(idx, b)]
    pd.DataFrame(ar).to_excel(os.path.join(R_, "aaii_sentiment.xls"), header=False, index=False, engine="openpyxl")
    head = ["Market and Exchange Names", "As of Date in Form YYMMDD", "As of Date in Form YYYY-MM-DD",
            "CFTC Contract Market Code", "Open Interest (All)", "Noncommercial Positions-Long (All)",
            "Noncommercial Positions-Short (All)"]
    cr = []
    for d in pd.date_range("1995-01-03", "2026-10-20", freq="W-TUE"):
        for code in ("138741", "13874A"):
            oi = rng.integers(400000, 600000)
            cr.append(["S&P 500", d.strftime("%y%m%d"), d.strftime("%Y-%m-%d"), code, oi, rng.integers(0, 80000), rng.integers(0, 80000)])
    _w(os.path.join(R_, "cftc_cot_selected.csv"), cr, head)
    idx = pd.date_range("1973-01-01", "2026-09-01", freq="MS")
    _w(os.path.join(R_, "ebp_gz.csv"), [(d.strftime("%Y-%m-%d"), 1.0, float(rng.normal(0, 0.4)), 0.2) for d in idx],
       ("date", "gz_spread", "ebp", "est_prob"))
    oc = [(a, d.strftime("%Y-%m"), round(100 + rng.normal(0, 1), 3)) for a in ("USA", "DEU", "JPN", "GBR", "FRA", "CAN", "ITA", "CHN")
          for d in pd.date_range("1990-01-01", "2026-09-01", freq="MS")]
    _w(os.path.join(R_, "oecd_cli.csv"), oc, ("REF_AREA", "TIME_PERIOD", "OBS_VALUE"))
    for name, st in (("cboe_vix_history.csv", "1990-01-02"), ("cboe_skew_history.csv", "1990-01-02"),
                     ("cboe_vvix_history.csv", "2007-01-03"), ("cboe_vix3m_history.csv", "2006-07-17")):
        idx = pd.date_range(st, "2026-10-29", freq="B")
        _w(os.path.join(M_, name), [(d.strftime("%m/%d/%Y"), round(v, 2)) for d, v in zip(idx, walk(len(idx), 0.5, 20))],
           ("DATE", "CLOSE"))
    idx = pd.date_range("2006-11-01", "2026-10-29", freq="B")
    _w(os.path.join(M_, "cboe_equity_pc.csv"), [(d.strftime("%Y-%m-%d"), round(float(rng.uniform(0.4, 0.9)), 3)) for d in idx],
       ("DATE", "P/C Ratio"))
    idx = pd.date_range("2011-05-02", "2026-10-29", freq="B")
    _w(os.path.join(M_, "squeeze_dix.csv"), [(d.strftime("%Y-%m-%d"), 3000.0, 0.42, float(rng.normal(2e9, 3e9))) for d in idx],
       ("date", "price", "dix", "gex"))
    sec = []
    for cik in (320193, 789019, 1652044, 1018724, 1326801, 1045810, 1341439):
        lv, debt = rng.uniform(5e9, 2e10), rng.uniform(1e10, 5e10)
        for fy in range(2009, 2027):
            s0 = pd.Timestamp(fy, 1, 1)
            q = [lv * (1 + rng.normal(0.02, 0.05)) for _ in range(4)]
            lv = q[-1]
            for k in range(1, 5):
                end = s0 + pd.DateOffset(months=3 * k) - pd.Timedelta(days=1)
                filed = end + pd.Timedelta(days=35 if k < 4 else 60)
                if filed > pd.Timestamp("2026-10-31"):
                    continue
                sec.append((cik, "PaymentsToAcquirePropertyPlantAndEquipment", s0.strftime("%Y-%m-%d"),
                            end.strftime("%Y-%m-%d"), round(sum(q[:k])), filed.strftime("%Y-%m-%d")))
                debt *= 1 + rng.normal(0.01, 0.03)
                sec.append((cik, "LongTermDebt", "", end.strftime("%Y-%m-%d"), round(debt), filed.strftime("%Y-%m-%d")))
    _w(os.path.join(M_, "sec_tech_facts.csv"), sec, ("cik", "concept", "start", "end", "val", "filed"))
    for var in ("ROUTPUT", "NOUTPUT"):
        obs = [pd.Period(year=y, quarter=k, freq="Q") for y in range(1947, 2027) for k in range(1, 5) if (y, k) <= (2026, 3)]
        base = 100 * np.exp(np.cumsum(rng.normal(0.008, 0.008, len(obs))))
        data = {"DATE": ["%d:Q%d" % (o.year, o.quarter) for o in obs]}
        for y in range(1965, 2027):
            for mth in range(1, 13):
                if (y, mth) < (1965, 11) or (y, mth) > (2026, 10):
                    continue
                vint = pd.Period(year=y, month=mth, freq="M")
                last = (vint - 2).asfreq("Q")                     # data through the quarter ending ~2 months before
                col = base * (1 + rng.normal(0, 0.002, len(obs)))
                data["%s%02dM%d" % (var, y % 100, mth)] = [round(v, 3) if o <= last else None for o, v in zip(obs, col)]
        pd.DataFrame(data).to_excel(os.path.join(M_, var.lower() + "mvqd.xlsx"), index=False)
    return raw


# ===================================================================== checks
def run(check):
    from macro.monitor import board as B, registry as R, store as ST, fetch as F
    import macro.engine as E

    # --- rank rule = Macro Compass expanding_pct (window 'all'), two windows, segments
    x = pd.Series(np.random.default_rng(1).normal(size=400))
    a = B.rank_series(x, 1, "all", min_n=120)
    b = E.expanding_pct(x, 120)
    check("monitor: rank rule = Macro Compass percentile", np.allclose(a.fillna(-1), b.fillna(-1)))
    t = B.rank_series(pd.Series([1.0, 2.0, 3.0, 0.5]), -1, "all", min_n=2)
    check("monitor: direction -1 ranks low readings high", np.isnan(t[0]) and t[1] == 25.0 and t[3] == 87.5, str(t.tolist()))
    tw = B.rank_series(pd.Series(np.arange(10.0)), 1, "two", min_n=2, last_n=3)
    check("monitor: window 'two' averages all-past and last-window ranks", abs(tw[9] - (95.0 + 100 * 2.5 / 3) / 2) < 1e-9, str(tw[9]))
    sg = B.rank_series(pd.Series([5.0, 6.0, 1.0, 2.0]), 1, "segments", seg=pd.Series(["s", "s", "b", "b"]), min_n=2)
    check("monitor: window 'segments' ranks inside each segment", sg[1] == 75.0 and sg[3] == 75.0, str(sg.tolist()))
    # --- base-change rule
    idx = pd.period_range("2000-01", periods=30, freq="M")
    fr = pd.Series(100 * 1.01 ** np.arange(30), index=idx)
    fr.iloc[15:] = fr.iloc[15:] * 0.5                       # base change in month 15
    lat = pd.Series(100 * 1.01 ** np.arange(30), index=idx)
    cc = B.chained_change(fr, lat, 12)
    check("monitor: base change left out and scaled to 12 months", abs(cc.iloc[20] - (1.01 ** 12 - 1) * 100) < 1e-6, str(cc.iloc[20]))
    check("monitor: no break -> plain 12-month change", abs(cc.iloc[13] - (1.01 ** 12 - 1) * 100) < 1e-6)
    # --- calendar
    check("monitor: weekdays to the next monthly expiry", B.calendar_value("2026-12-05") == 10 and B.calendar_value("2026-12-18") == 20,
          "%d %d" % (B.calendar_value("2026-12-05"), B.calendar_value("2026-12-18")))
    check("monitor: year-end window", B.calendar_windows("2026-12-28")["year_end"] and not B.calendar_windows("2026-12-01")["year_end"])
    # --- SEC trailing year, first filed
    f = pd.DataFrame([
        (1, "PaymentsToAcquirePropertyPlantAndEquipment", "2023-01-01", "2023-12-31", 100, "2024-02-01"),
        (1, "PaymentsToAcquirePropertyPlantAndEquipment", "2024-01-01", "2024-06-30", 70, "2024-08-01"),
        (1, "PaymentsToAcquirePropertyPlantAndEquipment", "2023-01-01", "2023-06-30", 40, "2023-08-01"),
        (1, "PaymentsToAcquirePropertyPlantAndEquipment", "2023-01-01", "2023-06-30", 99, "2024-08-01"),  # later restatement
        (1, "PaymentsToAcquirePropertyPlantAndEquipment", "2022-01-01", "2022-12-31", 80, "2023-02-01"),
        (1, "PaymentsToAcquirePropertyPlantAndEquipment", "2022-01-01", "2022-06-30", 30, "2022-08-01"),
    ], columns=["cik", "concept", "start", "end", "val", "filed"])
    for c in ("start", "end", "filed"):
        f[c] = pd.to_datetime(f[c])
    r = B._sec_ttm(f, pd.Timestamp("2024-09-30"), ["PaymentsToAcquirePropertyPlantAndEquipment"])
    check("monitor: SEC trailing year = FY + YTD - prior YTD, first-filed values", r is not None and r[0] == 130 and r[1] == 90,
          str(r))

    # --- monitor-1.0.1 corrections (CHECK_STEP2_BOARD)
    # S5: each company's change inside one XBRL concept
    f5 = pd.DataFrame([
        (2, "LongTermDebt", None, "2023-06-30", 100, "2023-08-01"),             # old concept, a year earlier only
        (2, "LongTermDebtNoncurrent", None, "2023-06-30", 90, "2023-08-01"),
        (2, "LongTermDebtNoncurrent", None, "2024-06-30", 99, "2024-08-01"),
    ], columns=["cik", "concept", "start", "end", "val", "filed"])
    for c in ("start", "end", "filed"):
        f5[c] = pd.to_datetime(f5[c])
    r5 = B._sec_ttm(f5, pd.Timestamp("2024-09-30"), ["LongTermDebt", "LongTermDebtNoncurrent"], inst=True)
    check("monitor: SEC change computed inside one concept, never across two (S5)", r5 == (99.0, 90.0, 1), str(r5))
    # S3: an average over 21 readings never spans a gap
    di = list(pd.bdate_range("2019-09-02", periods=30)) + list(pd.bdate_range("2026-01-05", periods=25))
    sm = B.span_mean(pd.Series(1.0, index=pd.DatetimeIndex(di)), 21, 35)
    check("monitor: put/call average missing across a gap, back after 21 new days (S3)",
          sm.iloc[25] == 1.0 and sm.iloc[30:50].isna().all() and sm.iloc[51] == 1.0)
    # M2: unit rule and the x10 build stop
    qi = pd.date_range("2013-04-01", periods=12, freq="QS")
    tf = pd.Series([70000.0 * 1.01 ** k for k in range(12)], index=qi)
    tf.iloc[8:] = tf.iloc[8:] * 1000                                         # billions -> millions at observation 9
    uf = B.unit_fix(tf)
    check("monitor: unit change x1000 rescaled to the first unit, earlier values untouched (M2)",
          np.allclose(uf.values, [70000.0 * 1.01 ** k for k in range(12)]) and np.allclose(B.unit_fix(tf.iloc[:6]), tf.iloc[:6]))
    raw2 = os.path.join(tempfile.mkdtemp(prefix="mon1_"), "raw")
    os.makedirs(os.path.join(raw2, "research"))
    _w(os.path.join(raw2, "research", "HNOCEAQ027S_FR.csv"), [(d.strftime("%Y-%m-%d"), 21000000.0 * 1.01 ** k) for k, d in enumerate(qi)])
    _w(os.path.join(raw2, "research", "TFAABSHNO_FR.csv"), [(d.strftime("%Y-%m-%d"), v) for d, v in tf.items()])
    st2 = ST.Store(raw2, R.GRID_START, asof="2016-06-30")
    hh = B.CALC["hh_equity"](B.Ctx(st2))
    hv = hh.v.dropna()
    check("monitor: hh_equity in % on one unit across the source's unit change (M2)",
          len(hv) and np.allclose(hv.values, 30.0) and hv.index[0] == pd.Period("2013-09", "M"), str(hv.head(3).to_dict()))
    _w(os.path.join(raw2, "research", "PAYEMS_FR.csv"), [("2015-01-01", 140000), ("2015-02-01", 140200), ("2015-03-01", 1402)])
    try:
        B.check_jumps(ST.Store(raw2, R.GRID_START, asof="2016-06-30"))
        check("monitor: a x100 one-step change in a B level input stops the build (M2)", False)
    except B.BuildRefused:
        check("monitor: a x100 one-step change in a B level input stops the build (M2)", True)
    os.remove(os.path.join(raw2, "research", "PAYEMS_FR.csv"))
    # M1: real GDP growth inside one vintage (RTDSM), else BEA's first-release growth rate; never two vintages' levels
    os.makedirs(os.path.join(raw2, "monitor"))
    _w(os.path.join(raw2, "research", "A191RL1Q225SBEA_FR.csv"), [("2024-04-01", 3.0), ("2024-07-01", 2.8)])
    _w(os.path.join(raw2, "research", "GDPC1_FR.csv"), [("2024-04-01", 22918.7), ("2024-07-01", 23386.2)])  # 8.4%: mixed
    st3 = ST.Store(raw2, R.GRID_START, asof="2025-01-31")
    gg = B.gdp_growth(B.Ctx(st3), True)
    check("monitor: gdp without RTDSM = ALFRED first-release growth rate, 2 months after the quarter (M1)",
          np.isnan(gg.v[pd.Period("2024-07", "M")]) and gg.v[pd.Period("2024-08", "M")] == 3.0
          and gg.v[pd.Period("2024-11", "M")] == 2.8, str(gg.v.dropna().to_dict()))
    check("monitor: y10_ngdp has no ALFRED fallback (RTDSM only; M1)", B.gdp_growth(B.Ctx(st3), False).v.isna().all())
    pd.DataFrame({"DATE": ["2023:Q1", "2023:Q2", "2023:Q3", "2023:Q4", "2024:Q1", "2024:Q2", "2024:Q3"],
                  "ROUTPUT24M8": [96.0, 97.0, 98.0, 99.0, 100.0, 101.0, None],
                  "ROUTPUT24M11": [96.0, 97.0, 98.0, 99.0, 100.0, 103.0, 105.0]}).to_excel(
        os.path.join(raw2, "monitor", "routputmvqd.xlsx"), index=False)
    gr = B.gdp_growth(B.Ctx(ST.Store(raw2, R.GRID_START, asof="2025-01-31")), True)
    want = ((105.0 / 103.0) ** 4 - 1) * 100                                  # Q2 revised 101 -> 103 in the later vintage
    check("monitor: RTDSM growth computed inside one vintage across a revision of the previous quarter (M1)",
          abs(gr.v[pd.Period("2024-11", "M")] - want) < 1e-9 and abs(gr.v[pd.Period("2024-08", "M")] - ((101 / 100) ** 4 - 1) * 100) < 1e-9,
          str(gr.v.dropna().to_dict()))
    shutil.rmtree(os.path.dirname(raw2), ignore_errors=True)
    # S4: the fetch never replaces a stored file with less or different history; N7: no query string in stored errors
    fo = tempfile.mkdtemp(prefix="monf_")
    F.OUT, out0 = fo, F.OUT
    _w(os.path.join(fo, "GS10.csv"), [("2000-01-01", 6.5), ("2000-02-01", 6.6)])
    res = []
    for rows, nm in (([("2000-01-01", 6.5)], "fewer"), ([("2000-02-01", 6.6), ("2000-03-01", 6.0)], "later"),
                     ([("2000-01-01", 70.0), ("2000-02-01", 6.6), ("2000-03-01", 6.0)], "x10")):
        try:
            F.guard("GS10.csv", rows)
            res.append(nm + " passed")
        except F.Refused:
            pass
    F.guard("GS10.csv", [("2000-01-01", 6.5), ("2000-02-01", 6.6), ("2000-03-01", 6.0)])
    _w(os.path.join(fo, "Y_SMH.csv"), [("2000-01-01", 6.5), ("2000-02-01", 6.6)])
    F.guard("Y_SMH.csv", [("2000-01-01", 65.0), ("2000-02-01", 66.0)], values=False)
    F.OUT = out0
    shutil.rmtree(fo, ignore_errors=True)
    check("monitor: fetch refuses fewer rows, a later start or a x10 value change; keeps adjusted prices (S4)", not res, str(res))
    ce = F.clean_error(RuntimeError("Max retries exceeded with url: /fred/series/observations?series_id=GDP&api_key=SECRET1"))
    check("monitor: stored fetch errors drop query strings (N7)", "SECRET1" not in ce and "series_id" not in ce, ce)
    # --- parsers
    s = ST.parse_cboe("Disclaimer line\nDATE,OPEN,HIGH,LOW,CLOSE\n01/02/1990,17.24,17.24,17.24,17.24\n01/03/1990,18,18,18,18.19\n")
    check("monitor: Cboe parser", s is not None and len(s) == 2 and s.iloc[-1] == 18.19)
    pc = ST.parse_putcall("CBOE\nnotes\nDATE,CALL,PUT,TOTAL,P/C Ratio\n11/1/2006,10,6,16,0.60\n11/2/2006,10,7,17,0.70\n")
    check("monitor: put/call parser", pc is not None and list(pc.values) == [0.6, 0.7])
    v = ST.parse_rtdsm(pd.DataFrame({"DATE": ["1965:Q1", "1965:Q2", "1965:Q3"], "ROUTPUT65M11": [1.0, 2.0, None],
                                     "ROUTPUT66Q1": [1.0, 2.1, 3.0]}))
    check("monitor: RTDSM vintages (month and quarter names)", set(map(str, v)) == {"1965-11", "1966-02"} and len(v[pd.Period("1965-11", "M")]) == 2)
    mj = {"data": [{"record_date": "2024-01-31", "security_type_desc": "Marketable", "security_class_desc": "Bills", "total_mil_amt": "5000"},
                   {"record_date": "2024-01-31", "security_type_desc": "Marketable", "security_class_desc": "Total Marketable", "total_mil_amt": "25000"}]}
    bb, tt = F.parse_mspd(mj)
    check("monitor: Treasury MSPD parser", bb == {"2024-01-01": 5000.0} and tt == {"2024-01-01": 25000.0})
    sj = {"facts": {"us-gaap": {"LongTermDebt": {"units": {"USD": [{"end": "2024-06-30", "val": 5, "filed": "2024-08-01"}]}}}}}
    check("monitor: SEC company facts parser", F.parse_sec(sj, 7) == [(7, "LongTermDebt", "", "2024-06-30", 5, "2024-08-01")])
    check("monitor: Cboe daily statistics parser", F.parse_cboe_daily_json({"ratios": [{"name": "TOTAL PUT/CALL RATIO", "value": "0.9"},
                                                                                     {"name": "EQUITY PUT/CALL RATIO", "value": "0.55"}]}) == 0.55)
    fin = pd.DataFrame([["Year-Month", "Debit Balances in Customers' Securities Margin Accounts"], ["2024-01", 800000], ["2024-02", 810000]])
    check("monitor: FINRA parser", F.parse_finra(fin) == {"2024-01-01": 800000.0, "2024-02-01": 810000.0})
    rit = pd.DataFrame({"Year": [1999, 1999], "Month": [1, 2], "Number of IPOs": [40, 50]})
    check("monitor: Ritter parser", F.parse_ritter(rit) == {"1999-01-01": 40.0, "1999-02-01": 50.0})
    check("monitor: multpl parser", F.parse_multpl("<td>Jan 1, 2024</td><td>&#x2002;190.5</td>") == [("2024-01-01", "190.5")])

    # --- registry = protocol table
    prot = open(os.path.join(ROOT, "docs", "research", "monitor", "MONITOR_PROTOCOL.md"), encoding="utf-8").read()
    prot = prot.split("\n# Part 2")[0]                     # the indicator table is in part 1 (part 2 has its own tables)
    rows = {r.split("|")[1].strip(): [c.strip() for c in r.split("|")[1:-1]] for r in prot.splitlines()
            if r.startswith("| ") and not r.startswith("| id") and len(r.split("|")) > 8}
    bad = []
    for i in R.INDICATORS:
        rw = rows.get(i["id"])
        pw = {1: "higher", -1: "lower", 0: "not ranked"}[i["dir"]]
        if rw is None or not rw[2].startswith(pw) or not rw[3].startswith(i["cls"]) or rw[7] != i["window"] or rw[6] != i["delay"]:
            bad.append(i["id"])
    check("monitor: registry = MONITOR_PROTOCOL.md table (85 rows)", not bad and len(rows) == 85 == len(R.INDICATORS), str(bad[:5]))
    check("monitor: every non-L indicator has a calculation", all(i["id"] in B.CALC for i in R.INDICATORS if i["cls"] != "L"))
    check("monitor: Macro Compass registry stays 5.0.2", __import__("macro.registry", fromlist=["x"]).VERSION == "5.0.2")

    # --- full board on invented data + truncation at eight dates
    tmp = tempfile.mkdtemp(prefix="mon_")
    raw = make_raw(os.path.join(tmp, "raw"))
    full = B.compute(raw, asof="2026-10-31")
    V = full["values"]
    have = [i["id"] for i in R.INDICATORS if i["cls"] != "L" and V[i["id"]].notna().any()]
    check("monitor: every non-L indicator gives readings on the invented data", len(have) == 79,
          str(sorted(set(i["id"] for i in R.INDICATORS if i["cls"] != "L") - set(have))))

    # --- release delays (check S11): the newest reading of each indicator is exactly its registered delay old
    D_ = full["dates"]
    gord = pd.Series([p.ordinal for p in D_.index], index=D_.index)
    bad_delay = []
    for i in R.INDICATORS:
        m_ = re.match(r"^(\d+) months?( after the quarter)?$", i["delay"])
        want = 0 if i["delay"] == "none" else int(m_.group(1)) if m_ else None
        if want is None or i["cls"] == "L" or i["id"] == "calendar":
            continue
        age = (gord - D_[i["id"]]).dropna()
        if not len(age) or int(age.min()) != want:
            bad_delay.append("%s %s/%s" % (i["id"], None if not len(age) else int(age.min()), want))
    check("monitor: each reading enters exactly its registered delay after its data month (S11)", not bad_delay,
          str(bad_delay[:6]))
    mism = []
    for cut in CUTS:
        r = B.compute(raw, cut=cut)
        for key in ("values", "dates", "scores", "groups"):
            a_, b_ = full[key].loc[:r[key].index[-1]], r[key]
            for c in b_.columns:
                xx, yy = a_[c].values.astype(float), b_[c].values.astype(float)
                ok = np.isclose(xx, yy, rtol=1e-9, atol=1e-12, equal_nan=True)
                if not ok.all():
                    mism.append((cut, key, c, str(b_.index[np.where(~ok)[0][0]])))
    check("monitor: truncation test - data cut at 8 dates leaves every earlier reading unchanged", not mism, str(mism[:4]))
    # --- JSON outputs
    out = os.path.join(tmp, "out")
    import macro.monitor.board as BB
    BB.run(raw=raw, out=out, asof="2026-11-14", log=lambda *a: None)
    h = json.load(open(os.path.join(out, "board_history.json")))
    n = json.load(open(os.path.join(out, "board_now.json")))
    check("monitor: time machine from 1975-01 to the last complete month", h["months"][0] == "1975-01" and h["months"][-1] == "2026-10",
          "%s %s" % (h["months"][0], h["months"][-1]))
    check("monitor: 14 episode stops, dates only", len(h["stops"]) == 14 and set(h["stops"][0]) == {"id", "title", "start", "end"})
    keys = json.dumps({k: v for k, v in h.items() if k not in ("indicators", "groups", "note")} | {"n": list(n)})
    words = re.findall(r'"(return\w*|hit\w*|odds|outcome\w*|forward_\w*|next_\w*)"\s*:', keys)
    check("monitor: no outcome field in the JSON", not words, str(words[:5]))
    check("monitor: board_now has 85 tiles and 12 groups", len(n["tiles"]) == 85 and len(n["groups"]) == 12)
    check("monitor: S&P 500 level is the only market path stored", "spx" in h and len(h["spx"]) == len(h["months"]))

    # --- LSEG part: templates, mock refresh, PC lib (fifths only), report parser
    sys.path[:0] = [os.path.join(ROOT, "tools", "lseg"), os.path.join(ROOT, "tools", "bbgq", "lib"),
                    os.path.join(ROOT, "docs", "data_requests"), os.path.join(ROOT, "tools", "bbgq")]
    import build_lseg_monitor as BL
    import lsegdata as LD
    import mon_lseg as ML
    import mon_lseg_from_report as MR
    lo = os.path.join(tmp, "lseg")
    BL.OUT = lo
    made = BL.main([lo])
    import openpyxl
    sizes_ok = True
    for p in made:
        wb = openpyxl.load_workbook(p)
        nblk = sum(1 for ws in wb.worksheets[1:] for c in range(1, ws.max_column + 1)
                   if isinstance(ws.cell(2, c).value, str) and ws.cell(2, c).value.startswith("MON"))
        sizes_ok &= nblk <= (60 if "MONW" in p else 360)
        for ws in wb.worksheets[1:]:
            for c in range(1, ws.max_column + 1):
                t = ws.cell(4, c).value
                if isinstance(t, str) and t.startswith("formula:") and LD.parse_formula(t) is None:
                    sizes_ok = False
                if isinstance(t, str) and t.startswith("formula:") and len(LD.parse_formula(t)["expected"]) != 1:
                    sizes_ok = False
    check("monitor: LSEG templates small (<= 360 monthly / 60 daily), one code and field per block, readable",
          sizes_ok and len(made) == 4)
    rng = np.random.default_rng(5)
    for p in made:
        wb = openpyxl.load_workbook(p)
        for ws in wb.worksheets[1:]:
            for c in range(1, ws.max_column + 1):
                lab = ws.cell(3, c).value
                if not isinstance(lab, str) or not lab.startswith("["):
                    continue
                if "guess 2" in lab or "guess 3" in lab or lab.startswith("[probe"):
                    ws.cell(6, c).value = "$$ER: E100,INVALID CODE OR EXPRESSION ENTERED"
                    continue
                if "MONW" in p:
                    days = [d.date() for d in pd.bdate_range("2026-09-01", "2026-12-04")]
                else:
                    days = [d.date() for d in pd.date_range("1985-01-31", "2026-11-30", freq="BME")]
                vals = 50 + np.cumsum(rng.normal(0, 1, len(days)))
                for k, (d, val) in enumerate(zip(days, vals)):
                    ws.cell(6 + k, c).value = d
                    ws.cell(6 + k, c + 1).value = float(abs(val) + 5)
        wb.save(p)
    nokey = ML.report(lo, LD, asof="2026-12-05")                            # no site_key.txt in the folder
    check("monitor: PC job without the site key writes no fifths (M5)",
          any(ln.startswith("SITE KEY MISSING") for ln in nokey) and not any(ln.startswith(("ENC", "BUCKET", "SEALED"))
                                                                              for ln in nokey)
          and not os.path.exists(os.path.join(lo, ML.ENC_FILE)))
    TEST_PW = "test-only password 7"                                         # never the real site password
    open(os.path.join(lo, ML.KEY_FILE), "w", encoding="utf-8").write("\ufeff" + TEST_PW + "\r\n")
    lines = ML.report(lo, LD, asof="2026-12-05")
    plain = [ln for ln in lines if not ln.startswith("ENC ")]
    num_leak = [ln for ln in plain if ln.startswith(("IND", "BLOCK", "SEALED")) and re.search(r"\d+\.\d{2,}", ln)]
    check("monitor: PC report holds counts, dates and ciphertext only: no BUCKET line, no value, no password (M5)",
          any(ln.startswith("ENC ") for ln in lines) and not any(ln.startswith("BUCKET") for ln in lines) and not num_leak
          and not any(TEST_PW in ln for ln in lines) and os.path.exists(os.path.join(lo, ML.ENC_FILE)), str(num_leak[:2]))
    blob, ch = MR.parse("\n".join(lines))
    check("monitor: report parser rebuilds the sealed file (ENC parts, size and sha256 of the SEALED line)",
          blob == open(os.path.join(lo, ML.ENC_FILE), "rb").read() and len(ch) >= 6)
    import mon_seal as MS
    got = MS.open_sealed(blob, TEST_PW)["buckets"]
    check("monitor: sealed file holds fifths and flags for all six licensed indicators, nothing else",
          set(got) == {i["id"] for i in R.INDICATORS if i["cls"] == "L"}
          and all(len(r) == 3 and r[1] in (None, 1, 2, 3, 4, 5) and r[2] in (0, 1) for v in got.values() for r in v))
    # pure-Python AES-GCM (PC, standard library only) = the cryptography package (site build)
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    rk = MS._expand(bytes(range(32)))
    gcm_ok = MS._encrypt_block(rk, bytes.fromhex("00112233445566778899aabbccddeeff")).hex() == "8ea2b7ca516745bfeafc49904b496089"
    rg = np.random.default_rng(3)
    for nbytes in (0, 1, 16, 31, 1000):
        k_, iv, pt, ad = (bytes(rg.integers(0, 256, n).tolist()) for n in (32, 12, nbytes, nbytes % 29))
        gcm_ok &= MS.gcm_encrypt(k_, iv, pt, ad) == AESGCM(k_).encrypt(iv, pt, ad)
    check("monitor: PC AES-256-GCM matches FIPS-197 and the cryptography package", gcm_ok)
    try:
        MS.open_sealed(blob, "wrong password")
        check("monitor: sealed file refuses a wrong password", False)
    except ValueError:
        check("monitor: sealed file refuses a wrong password", True)
    tt = [None if i < 3 else float(i % 7) for i in range(200)]
    rr = ML.rank(tt, -1)
    bs = B.rank_series(pd.Series([np.nan if v is None else v for v in tt]), -1, "all")
    check("monitor: PC rank rule = board rank rule", np.allclose(np.array([np.nan if v is None else v for v in rr], float),
                                                                  bs.values, equal_nan=True))
    for bad in ("BUCKET spx_iv_1m 2020-01 17.25 0", "BUCKET spx_iv_1m 2020-01 3 0"):
        try:
            MR.parse(bad)
            check("monitor: report parser refuses any BUCKET line (M5)", False)
        except ValueError:
            pass
    check("monitor: report parser refuses any BUCKET line (M5)", True)
    epath = os.path.join(tmp, "lseg_buckets.enc")
    MR.main(_write_report(tmp, lines), epath, os.path.join(tmp, "choices.csv"))
    check("monitor: board JSON holds no LSEG fifths (placeholders only; M5)",
          all(x == [None, False] for v in h["lseg"].values() for x in v)
          and all(t["fifth"] is None and not t["flag"] for t in n["tiles"] if t["cls"] == "L"))
    import gm_site.build as GB
    logs = []
    mon = GB.merge_lseg({"board_history": json.loads(json.dumps(h)), "board_now": json.loads(json.dumps(n))}, TEST_PW,
                        epath, log=logs.append)
    hl = mon["board_history"]["lseg"]
    lt = [t for t in mon["board_now"]["tiles"] if t["cls"] == "L"]
    check("monitor: site build opens the sealed fifths into its payload (history and today's tiles)",
          set(hl) == {i["id"] for i in R.INDICATORS if i["cls"] == "L"} and all(len(v) == len(h["months"]) for v in hl.values())
          and any(x[0] is not None for v in hl.values() for x in v) and all(t["fifth"] in (1, 2, 3, 4, 5) for t in lt),
          str(logs))
    logs = []
    same = GB.merge_lseg({"board_history": json.loads(json.dumps(h))}, "not the password", epath, log=logs.append)
    check("monitor: site build with a wrong password leaves the fifths out and goes on",
          same["board_history"]["lseg"] == h["lseg"] and logs and "not merged" in logs[0])
    check("monitor: preview build (no password) merges nothing",
          GB.merge_lseg({"board_history": json.loads(json.dumps(h))}, None, epath, log=lambda *a: None)["board_history"]["lseg"]
          == h["lseg"])
    gi = open(os.path.join(ROOT, ".gitignore"), encoding="utf-8").read().splitlines()
    check("monitor: readable fifths file and site_key.txt are git-ignored",
          "macro/site_data/monitor/lseg_buckets.csv" in gi and "site_key.txt" in gi
          and not os.path.exists(os.path.join(ROOT, "macro", "site_data", "monitor", "lseg_buckets.csv")))
    # weekly template from --choices keeps the daily form of the history formula that worked (check S10)
    lo2 = os.path.join(tmp, "lseg2")
    cpath = os.path.join(tmp, "choices_s10.csv")
    first = next(it for it in BL.ITEMS if it[1] == "spx_iv_1m")
    with open(cpath, "w", newline="") as f:
        csv.writer(f).writerows([["indicator", "role", "formula"], [first[1], first[2], first[4]("M")[1:]]])
    BL.OUT = lo2
    made2 = BL.main([lo2, "--choices", cpath])
    wbw = openpyxl.load_workbook([p for p in made2 if "MONW" in p][0])
    iv = [ws.cell(4, c).value for ws in wbw.worksheets[1:] for c in range(1, ws.max_column + 1)
          if str(ws.cell(3, c).value or "").startswith("[spx_iv_1m:iv1m]")]
    check("monitor: weekly template from --choices = the daily form of the chosen history formula (S10)",
          len(iv) == 1 and "Frq=D" in iv[0] and "SDate=-90" in iv[0], str(iv[:3]))

    # --- page fragments
    W = os.path.join(ROOT, "gm_site", "web", "monitor")
    frag_ok = all(re.search(r'id="mon-root" data-mon="%s"' % m, open(os.path.join(W, m + ".html")).read())
                  for m in ("home", "time-machine", "situations", "track-record"))
    check("monitor: page fragments carry their mon-root", frag_ok)
    node = shutil.which("node")
    if node:
        rr = subprocess.run([node, "--check", os.path.join(W, "monitor.js")], capture_output=True, text=True)
        check("monitor: monitor.js parses", rr.returncode == 0, rr.stderr[-200:])
    shutil.rmtree(tmp, ignore_errors=True)


def _write_report(tmp, lines):
    p = os.path.join(tmp, "mon_lseg_v1.txt")
    open(p, "w").write("=== mon_lseg_v1 ===\n" + "\n".join(lines) + "\n=== END ===\n")
    return p


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)
    run(check)
    print("MONITOR SMOKE OK" if not fails else "MONITOR SMOKE FAILED: %d" % len(fails))
    sys.exit(1 if fails else 0)
