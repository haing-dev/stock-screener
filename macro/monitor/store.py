"""Raw-data access for the monitor board, with a cut date (truncation test) and real-time release rules
(MONITOR_PROTOCOL.md 1.3). Every loader drops observations dated after `cut`; nothing here looks at later data.

Raw folders are searched in order: <raw>/monitor (macro/monitor/fetch.py), <raw>/research (macro/fetch_research.py),
<raw> (macro/fetch.py). File names follow those fetchers: <FRED id>.csv, <id>_FR.csv (first release), Y_<sym>.csv
(Yahoo monthly), D_<sym>.csv (Yahoo daily), FR_IND.json / FR_FF.json (Kenneth French), and the named source files.
"""
import csv
import io
import json
import math
import os
import re

import numpy as np
import pandas as pd

# first-release files written by macro/fetch.py under the plain FRED id (the FRED key was set: manifest "first release")
FR_ALIAS = {"GDP_FR": "GDP", "M2SL_FR": "M2SL", "NCBEILQ027S_FR": "NCBEILQ027S", "HNOCEAQ027S_FR": "HNOCEAQ027S",
            "TFAABSHNO_FR": "TFAABSHNO", "UNRATE_FR": "UNRATE"}


_XL = {}


class RT:
    """A monthly reading on the grid: value v and data month d (period ordinal of the oldest input used)."""

    def __init__(self, v, d):
        self.v, self.d = v, d

    @staticmethod
    def of(v, *inputs):
        """Reading v computed from inputs: data month = the oldest of the inputs' data months where v exists."""
        ds = [x.d for x in inputs if x is not None]
        d = pd.concat(ds, axis=1).min(axis=1, skipna=False) if ds else pd.Series(np.nan, index=v.index)
        return RT(v, d.where(v.notna()))


class Store:
    def __init__(self, raw, grid_start="1950-01", cut=None, asof=None):
        self.raw = raw
        self.dirs = [os.path.join(raw, "monitor"), os.path.join(raw, "research"), raw]
        self.cut = pd.Timestamp(cut) if cut is not None else None
        man = {}
        for d in self.dirs:
            p = os.path.join(d, "manifest.json")
            if os.path.exists(p):
                try:
                    man = json.load(open(p))
                    break
                except Exception:  # noqa: BLE001
                    pass
        fetched = (man.get("fetched") or "")[:10]
        end = self.cut if self.cut is not None else (pd.Timestamp(asof) if asof else (
            pd.Timestamp(fetched) if fetched else pd.Timestamp.utcnow().tz_localize(None).normalize()))
        self.asof = end
        self.grid = pd.period_range(grid_start, pd.Period(end, "M"), freq="M")
        self._cache = {}

    # ------------------------------------------------------------ files
    def path(self, name):
        for d in self.dirs:
            p = os.path.join(d, name)
            if os.path.exists(p) and os.path.getsize(p) > 0:
                return p
        return None

    def month_end(self, per):
        """Last day of month `per`, or the as-of day for the current month."""
        e = per.to_timestamp(how="end").normalize()
        return min(e, self.asof)

    def _cutser(self, s):
        s = s[~s.index.isna()].sort_index()
        if self.cut is not None:
            s = s[s.index <= self.cut]
        return s

    def series(self, name):
        """date,value CSV -> Series indexed by Timestamp (cut applied); None when the file is missing."""
        if name in self._cache:
            return self._cache[name]
        p = self.path(name + ".csv")
        if p is None and name in FR_ALIAS:
            q = os.path.join(self.raw, FR_ALIAS[name] + ".csv")       # macro/fetch.py writes first releases here
            p = q if os.path.exists(q) and self._is_first_release(FR_ALIAS[name]) else None
        s = None
        if p is not None:
            df = pd.read_csv(p)
            if len(df.columns) >= 2 and len(df):
                dt = pd.to_datetime(df.iloc[:, 0], errors="coerce")
                v = pd.to_numeric(df.iloc[:, 1], errors="coerce")
                ok = dt.notna() & v.notna()
                s = self._cutser(pd.Series(v[ok].values, index=pd.DatetimeIndex(dt[ok])).groupby(level=0).last())
                if not len(s):
                    s = None
        self._cache[name] = s
        return s

    def _is_first_release(self, sid):
        p = os.path.join(self.raw, "manifest.json")
        try:
            return json.load(open(p))["series"][sid].get("how") == "first release"
        except Exception:  # noqa: BLE001
            return False

    # ------------------------------------------------------------ monthly readings
    def monthly(self, name, lag=0, quarterly=False, how="last", carry=None, s=None):
        """Monthly-dated (or quarterly-dated) series -> RT on the grid: the figure for month m enters at the end of month
        m + lag (quarterly: dated at the quarter's last month first); carried at most `carry` months."""
        s = self.series(name) if s is None else self._cutser(s)
        g = self.grid
        if s is None or not len(s):
            return RT(pd.Series(np.nan, index=g), pd.Series(np.nan, index=g))
        per = s.index.to_period("M") + (2 if quarterly else 0)
        m = pd.Series(s.values, index=per)
        m = m.groupby(level=0).mean() if how == "mean" else m.groupby(level=0).last()
        d = pd.Series(m.index.asi8 if hasattr(m.index, "asi8") else [p.ordinal for p in m.index], index=m.index, dtype=float)
        m.index = m.index + lag
        d.index = d.index + lag
        lim = carry if carry is not None else (3 if quarterly else 2)
        mv, dv = m.reindex(g), d.reindex(g)
        if lim:
            known = mv.notna()
            mv = mv.ffill(limit=lim)
            dv = dv.where(known).ffill(limit=lim)
        return RT(mv, dv.where(mv.notna()))

    def asof_daily(self, s, lag_days=0, carry=2):
        """Daily or weekly Series (Timestamp index) -> RT: at each month-end the last observation whose date + lag_days
        falls on or before that month's last day (the as-of day for the current month)."""
        g = self.grid
        if s is None or not len(s):
            return RT(pd.Series(np.nan, index=g), pd.Series(np.nan, index=g))
        s = self._cutser(s.dropna())
        avail = s.index + pd.Timedelta(days=lag_days)
        keep = avail <= self.asof
        s, avail = s[keep], avail[keep]
        per = avail.to_period("M")
        df = pd.DataFrame({"v": s.values, "d": s.index.to_period("M").asi8.astype(float), "p": per})
        last = df.groupby("p").last()
        mv, dv = last["v"].reindex(g), last["d"].reindex(g)
        if carry:
            known = mv.notna()
            mv = mv.ffill(limit=carry)
            dv = dv.where(known).ffill(limit=carry)
        return RT(mv, dv.where(mv.notna()))

    # ------------------------------------------------------------ French data (month keys)
    def french(self, tag):
        """FR_IND / FR_FF json -> DataFrame by month (cut by month)."""
        key = "_fr_" + tag
        if key in self._cache:
            return self._cache[key]
        p = self.path(tag + ".json")
        df = None
        if p:
            d = json.load(open(p))
            df = pd.DataFrame.from_dict(d, orient="index")
            df.index = pd.PeriodIndex(df.index, freq="M")
            df = df.sort_index().apply(pd.to_numeric, errors="coerce")
            if self.cut is not None:
                df = df[df.index <= pd.Period(self.cut, "M")]
        self._cache[key] = df
        return df

    # ------------------------------------------------------------ Excel / special files
    def excel(self, name, **kw):
        """Excel sheet as read (no cut: every caller cuts the series it builds). Parsed once per file version."""
        p = self.path(name)
        if p is None:
            return None
        key = (p, os.path.getmtime(p), os.path.getsize(p), tuple(sorted(kw.items())))
        if key not in _XL:
            try:
                _XL[key] = pd.read_excel(p, **kw)
            except Exception:  # noqa: BLE001
                _XL[key] = None
        return None if _XL[key] is None else _XL[key].copy()

    def text(self, name):
        p = self.path(name)
        return open(p, encoding="utf-8", errors="replace").read() if p else None


# ---------------------------------------------------------------- parsers (shared with the fetcher and the tests)
def parse_cboe(text):
    """Cboe daily index history CSV (DATE,CLOSE / DATE,OPEN,HIGH,LOW,CLOSE / DATE,<NAME>) -> Series of the last numeric
    column. Leading disclaimer lines are skipped."""
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if ln.split(",")[0].strip().upper() in ("DATE", "TRADE_DATE", "TRADE DATE")), None)
    if start is None:
        return None
    df = pd.read_csv(io.StringIO("\n".join(lines[start:])), dtype=str)
    if df.shape[1] < 2 or not len(df):
        return None
    d = pd.to_datetime(df.iloc[:, 0].str.strip(), errors="coerce", format="mixed")
    num = df.iloc[:, 1:].apply(lambda c: pd.to_numeric(c.str.strip(), errors="coerce"))
    v = num.ffill(axis=1).iloc[:, -1]
    ok = d.notna() & v.notna()
    if not ok.any():
        return None
    return pd.Series(v[ok].astype(float).values, index=pd.DatetimeIndex(d[ok])).groupby(level=0).last().sort_index()


def parse_putcall(text):
    """Cboe put/call archive CSV (disclaimer lines, then DATE,CALL,PUT,TOTAL,P/C Ratio) -> Series of the ratio."""
    rows = list(csv.reader(io.StringIO(text)))
    start = next((i for i, r in enumerate(rows) if r and r[0].strip().upper() == "DATE"), None)
    if start is None:
        return None
    hdr = [h.strip().upper() for h in rows[start]]
    j = next((k for k, h in enumerate(hdr) if "P/C" in h or "RATIO" in h), len(hdr) - 1)
    out = {}
    for r in rows[start + 1:]:
        if len(r) > j:
            d = pd.to_datetime(r[0].strip(), errors="coerce", format="mixed")
            v = pd.to_numeric(r[j].strip(), errors="coerce")
            if not pd.isna(d) and not pd.isna(v):
                out[d] = float(v)
    return pd.Series(out).sort_index() if out else None


def parse_rtdsm(df):
    """Philadelphia Fed RTDSM sheet (first column DATE like 1947:Q1 or 1959:01, one column per vintage like ROUTPUT65Q4
    or ROUTPUT65M11) -> dict vintage Period(M) -> Series indexed by observation Period (Q or M). Vintage month: the month
    named, or the middle month of the quarter named."""
    if df is None or df.empty:
        return {}
    c0 = df.columns[0]
    obs = []
    for x in df[c0].astype(str):
        m = re.match(r"^\s*(\d{4})\s*:\s*Q?(\d{1,2})", x)
        if not m:
            obs.append(None)
            continue
        y, k = int(m.group(1)), int(m.group(2))
        obs.append(pd.Period(year=y, quarter=k, freq="Q") if ":Q" in x.replace(" ", "") else pd.Period(year=y, month=k, freq="M"))
    out = {}
    for c in df.columns[1:]:
        m = re.match(r"^[A-Za-z]+?(\d{2})([MQ])(\d{1,2})$", str(c).strip())
        if not m:
            continue
        yy, kind, k = int(m.group(1)), m.group(2), int(m.group(3))
        y = 1900 + yy if yy >= 60 else 2000 + yy
        vint = pd.Period(year=y, month=k if kind == "M" else 3 * k - 1, freq="M")
        v = pd.to_numeric(df[c], errors="coerce")
        s = pd.Series(v.values, index=obs)
        s = s[[o is not None for o in s.index]].dropna()
        if len(s):
            s.index = pd.PeriodIndex(list(s.index))
            out[vint] = s
    return out


def wb_column(df, label):
    """World Bank pink sheet 'Monthly Prices' sheet (header=None) -> monthly Series of the column whose header starts
    with `label`."""
    hdr_row = None
    for i in range(min(12, len(df))):
        if any(isinstance(x, str) and x.strip().startswith(label) for x in df.iloc[i].values):
            hdr_row = i
            break
    if hdr_row is None:
        return None
    j = next(k for k, x in enumerate(df.iloc[hdr_row].values) if isinstance(x, str) and x.strip().startswith(label))
    out = {}
    for r in range(hdr_row + 1, len(df)):
        m = re.match(r"^(\d{4})M(\d{2})$", str(df.iat[r, 0]).strip())
        v = pd.to_numeric(df.iat[r, j], errors="coerce")
        if m and not pd.isna(v):
            out[pd.Timestamp(int(m.group(1)), int(m.group(2)), 1)] = float(v)
    return pd.Series(out).sort_index() if out else None


def shiller(df):
    """Shiller ie_data 'Data' sheet (header=None) -> DataFrame by month with P, D, E, CPI."""
    start = None
    for i in range(min(20, len(df))):
        if str(df.iat[i, 0]).strip() == "Date":
            start = i + 1
            break
    if start is None:
        return None
    rows = []
    for r in range(start, len(df)):
        x = df.iat[r, 0]
        try:
            f = float(x)
        except (TypeError, ValueError):
            continue
        if math.isnan(f):
            continue
        y = int(f)
        m = int(round((f - y) * 100))
        if not 1 <= m <= 12:
            continue
        rows.append((pd.Period(year=y, month=m, freq="M"), *(pd.to_numeric(df.iat[r, k], errors="coerce") for k in (1, 2, 3, 4))))
    out = pd.DataFrame(rows, columns=["m", "P", "D", "E", "CPI"]).set_index("m")
    return out[~out.index.duplicated(keep="last")]
