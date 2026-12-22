"""Stores and value rules (4.6 item 1). Two raw stores: monitor-data (cache/macro/raw/monitor) and forecast-data
(cache/forecast). Every loader drops observations dated after `cut` (the origin o) BEFORE anything is computed.

Value of a series on day d = its last observation dated on or before d, if no older than 5 calendar days (daily) or 8
(weekly: WALCL, WTREGEN); otherwise missing (the 5-day rule is unchanged by 4.20: the Fed's H.10 rates, published a
week late, therefore have no value at a live origin; 4.20 item 1). Monthly series: month m counts on d when (a) its lag
has passed (CPILFENS: last day of m + 15 calendar days; UNRATE_FR: + 7; GS10, GS2: 0 = the file holds it) and (b) it
is in the store. Live origins: (a) and (b), (b) = the month is in the store at the run. History (4.7 as clarified by
4.20 item 2): "month m counts by rule (a) alone; ALFRED's first-vintage dates are not used. Past origins at which a
release came after its lag therefore count that month a few days early (a limit, stated in 4.17)." m_h (4.20 item 3)
is frozen at the cycle by rule (a) applied to o+h as projected by the NYSE holiday rules.

Refused series (4.20 item 5, macro/forecasts/void.json "refused_series": CC_F, cocoa, a set-aside market): never read.
Data.rows() raises RefusedSeries for the name, and no file named after it (D_CC_F.csv, CC_F.csv) is ever opened."""
import csv
import datetime as dt
import os

import numpy as np

from . import cal as C
from .events import void_spec

REFUSED = void_spec()[1]                                 # 4.20 item 5: series the code never reads
REFUSED_FILES = {f % n for n in REFUSED for f in ("D_%s.csv", "%s.csv")}


class RefusedSeries(RuntimeError):
    """A set-aside market's series was asked for (4.20 item 5)."""

MAXAGE = {"daily": 5, "weekly": 8}
MONTHLY_LAG = {"CPILFENS": 15, "UNRATE_FR": 7, "GS10": 0, "GS2": 0, "FEDFUNDS": 0, "TB3MS": 0}
FEDTARU_FROM = dt.date(2008, 12, 16)           # FRED DFEDTARU starts here; DFEDTAR before

# series not in events_v1.json that the sheet or the situation ledger reads (file, store, frequency)
EXTRA = {"FEDFUNDS": ("FEDFUNDS.csv", "monitor", "monthly"),
         "IWM": ("D_IWM.csv", "forecast", "daily"), "XLK": ("D_XLK.csv", "forecast", "daily"),
         "XLY": ("D_XLY.csv", "forecast", "daily"), "XLF": ("D_XLF.csv", "forecast", "daily"),
         "HYG": ("D_HYG.csv", "forecast", "daily"), "EEM": ("D_EEM.csv", "forecast", "daily")}


def read_csv(path):
    """date,value CSV -> sorted [(date, float)] (bad rows skipped)."""
    out = {}
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f)
        next(r, None)
        for row in r:
            if len(row) < 2:
                continue
            try:
                d = dt.date.fromisoformat(row[0].strip()[:10])
                v = float(row[1])
            except (ValueError, TypeError):
                continue
            if v == v:
                out[d] = v
    return sorted(out.items())


def mord(d):
    """Month ordinal of a date."""
    return d.year * 12 + d.month - 1


def mstr(o):
    return "%04d-%02d" % (o // 12, o % 12 + 1)


def month_end(o):
    y, m = o // 12, o % 12 + 1
    return dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)


def series_map(events):
    """name -> (file, store, frequency) from events_v1.json (+ EXTRA). FEDTARGET is two files."""
    out = {}
    for k, s in events["series"].items():
        if k in REFUSED:
            continue
        sf = s["store_file"]
        if k == "FEDTARGET":
            out[k] = (("DFEDTARU.csv", "DFEDTAR.csv"), "forecast", "daily")
            continue
        last = sf.split("->")[-1].strip()
        store, fn = last.split(":", 1)
        out[k] = (fn.strip(), "monitor" if store.strip() == "monitor-data" else "forecast", s["frequency"])
    out.update(EXTRA)
    return out


class Data:
    """Raw series from the two stores, cut at `cut` (a date; None = no cut)."""

    def __init__(self, monitor_dir, forecast_dir, smap, cut=None):
        self.dirs = {"monitor": monitor_dir, "forecast": forecast_dir}
        self.smap, self.cut = smap, cut
        self._c = {}

    def _file(self, store, fn):
        if fn in REFUSED_FILES:
            raise RefusedSeries("refused: %s is a set-aside market's file (4.20 item 5)" % fn)
        p = os.path.join(self.dirs[store], fn)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            return []
        rows = read_csv(p)
        if self.cut is not None:
            rows = [r for r in rows if r[0] <= self.cut]
        return rows

    def rows(self, name):
        """[(date, value)] of a series, cut applied."""
        if name in REFUSED:
            raise RefusedSeries("refused: %s is a set-aside market (4.20 item 5)" % name)
        if name in self._c:
            return self._c[name]
        fn, store, _f = self.smap[name]
        if name == "FEDTARGET":
            up = [r for r in self._file(store, fn[0]) if r[0] >= FEDTARU_FROM]
            old = [r for r in self._file(store, fn[1]) if r[0] < FEDTARU_FROM]
            rows = old + up
        else:
            rows = self._file(store, fn)
        self._c[name] = rows
        return rows

    def freq(self, name):
        return self.smap[name][2]

    def daily(self, name):
        """(int-day array, value array) of a daily or weekly series."""
        r = self.rows(name)
        return (np.array([C.to_int(d) for d, _ in r], dtype=np.int64), np.array([v for _, v in r], dtype=float))

    def monthly(self, name):
        """{month ordinal: value} (observations dated in month m)."""
        return {mord(d): v for d, v in self.rows(name)}

    def last_date(self, name):
        r = self.rows(name)
        return r[-1][0] if r else None

    def first_date(self, name):
        r = self.rows(name)
        return r[0][0] if r else None

    def gspc_days(self):
        return [d for d, _ in self.rows("GSPC")]


def values_on(days, vals, q, maxage):
    """Vectorised value rule: for query int-days q, the last observation on or before q not older than maxage days."""
    q = np.asarray(q, dtype=np.int64)
    out = np.full(q.shape, np.nan)
    if not len(days):
        return out
    i = np.searchsorted(days, q, side="right") - 1
    ok = (i >= 0)
    ii = np.where(ok, i, 0)
    ok &= (q - days[ii]) <= maxage
    out[ok] = vals[ii[ok]]
    return out


def counting_month(mvals, d, lag, in_store=True):
    """m_d: the latest month m with month_end(m) + lag <= d (and in the store). None if none."""
    best = None
    for m in mvals:
        if month_end(m) + dt.timedelta(days=lag) <= d and (best is None or m > best):
            best = m
    return best


def counting_months(mvals, qdays, lag):
    """Vectorised m_d for int-days q -> array of month ordinals (-1 = none)."""
    ms = np.array(sorted(mvals), dtype=np.int64)
    if not len(ms):
        return np.full(len(qdays), -1)
    avail = np.array([C.to_int(month_end(int(m)) + dt.timedelta(days=lag)) for m in ms], dtype=np.int64)
    # months are sorted and avail is increasing with m: the latest available month = last index with avail <= q
    i = np.searchsorted(avail, np.asarray(qdays, dtype=np.int64), side="right") - 1
    return np.where(i >= 0, ms[np.maximum(i, 0)], -1)
