"""Invented stores for tests/forecasts_smoke.py (part 4). NOTHING here is real data: every series is a seeded random
walk on an NYSE-like calendar (weekdays minus the projected holiday rules)."""
import csv
import datetime as dt
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from macro.forecasts import cal as C  # noqa: E402

DAILY_PRICE = ["SPY", "SHY", "IEF", "TLT", "GLD", "EFA", "XLB", "XLE", "XLI", "XLP", "XLU", "XLV", "KBE", "ITB", "IYT",
               "XRT", "SMH", "IGV", "VOX", "KRE", "KIE", "ITA", "XBI", "XME", "GDX", "IYR", "HG_F", "CC_F", "IWM",
               "XLK", "XLY", "XLF", "HYG", "EEM"]
FRED_DAILY = {"DGS10": 4.0, "DGS2": 3.0, "DCOILWTICO": 60.0, "DEXUSEU": 1.1, "DEXJPUS": 110.0, "T5YIFR": 2.3,
              "VIXCLS": 18.0, "DTWEXBGS": 110.0, "RRPONTSYD": 50.0}
MONITOR = ["VIXCLS", "DGS10", "DTWEXBGS", "RRPONTSYD"]


def days(start, end):
    d, out = start, []
    while d <= end:
        if C.is_nyse_projected(d):
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def _w(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "value"])
        for d, v in rows:
            w.writerow([d.isoformat() if hasattr(d, "isoformat") else d, "%.6f" % v])


def make(root, start=dt.date(1985, 1, 2), end=dt.date(2026, 12, 18), seed=7):
    """-> (monitor_dir, forecast_dir)."""
    rng = np.random.default_rng(seed)
    mon, fc = os.path.join(root, "monitor"), os.path.join(root, "forecast")
    os.makedirs(mon, exist_ok=True)
    os.makedirs(fc, exist_ok=True)
    ds = days(start, end)
    n = len(ds)
    g = 1000 * np.exp(np.cumsum(rng.normal(0.0003, 0.011, n)))
    _w(os.path.join(mon, "D__GSPC.csv"), zip(ds, g))
    for nm in DAILY_PRICE:
        x = 50 * np.exp(np.cumsum(rng.normal(0.0002, 0.013, n)))
        st = 1500 if nm in ("ITB", "XRT", "KRE") else 0
        _w(os.path.join(fc, "D_%s.csv" % nm), zip(ds[st:], x[st:]))
    for nm, lv in FRED_DAILY.items():
        x = np.maximum(0.05, lv + np.cumsum(rng.normal(0, lv * 0.004, n)))
        if nm == "VIXCLS":
            x = np.clip(18 * np.exp(np.cumsum(rng.normal(0, 0.05, n)) * 0.2), 9, 80)
        rows = [(d, v) for d, v in zip(ds, x) if rng.random() > 0.01]       # a few missing days (FRED holidays)
        _w(os.path.join(mon if nm in MONITOR else fc, nm + ".csv"), rows)
    # Fed target: DFEDTAR to 2008-12-15, DFEDTARU from 2008-12-16 (calendar days, steps of 0.25)
    lv, rows_old, rows_up = 5.0, [], []
    d = start
    while d <= end:
        if rng.random() < 0.004:
            lv = max(0.25, lv + rng.choice([-0.25, 0.25]))
        (rows_old if d < dt.date(2008, 12, 16) else rows_up).append((d, lv))
        d += dt.timedelta(days=1)
    _w(os.path.join(fc, "DFEDTAR.csv"), rows_old)
    _w(os.path.join(fc, "DFEDTARU.csv"), rows_up)
    for nm, lv in (("WALCL", 4e6), ("WTREGEN", 5e5)):
        wd = [d for d in (start + dt.timedelta(days=k) for k in range((end - start).days + 1)) if d.weekday() == 2]
        x = lv * np.exp(np.cumsum(rng.normal(0.0005, 0.01, len(wd))))
        _w(os.path.join(mon, nm + ".csv"), zip(wd, x))
    months = []
    y, m = 1980, 1
    while (y, m) <= (end.year, end.month):
        months.append(dt.date(y, m, 1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    cpi = 100 * np.exp(np.cumsum(rng.normal(0.0025, 0.002, len(months))))
    un = np.clip(5 + np.cumsum(rng.normal(0, 0.15, len(months))), 3, 11)
    _w(os.path.join(mon, "CPILFENS.csv"), zip(months[:-1], cpi[:-1]))      # last month not yet released
    _w(os.path.join(mon, "UNRATE_FR.csv"), zip(months[:-1], np.round(un[:-1], 1)))
    for nm, lv in (("GS10", 5.0), ("GS2", 4.0), ("FEDFUNDS", 4.0), ("TB3MS", 3.5)):
        x = np.maximum(0.05, lv + np.cumsum(rng.normal(0, 0.15, len(months))))
        _w(os.path.join(mon, nm + ".csv"), zip(months[:-1], x[:-1]))
    return mon, fc
