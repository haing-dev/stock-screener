"""Market monitor board (MONITOR_PROTOCOL.md part 1): raw data -> 85 real-time readings per month-end -> ranks in each
reading's own real-time past -> group scores -> board_now.json, board_history.json (the time machine).

Run: python -m macro.run monitor_build   (reads cache/macro/raw; writes macro/site_data/monitor/)
No return after a reading, no hit rate and no outcome of any kind is computed here (part 2, step 3).
"""
import bisect
import json
import math
import os
import time

import numpy as np
import pandas as pd

from macro import registry as MC          # Macro Compass 5.0.2, read only: the 20 industries and their French proxies
from . import registry as R
from .store import RT, Store, parse_cboe, parse_putcall, parse_rtdsm, shiller, wb_column

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "macro", "site_data", "monitor")
EPISODES = os.path.join(REPO, "gm", "site_data", "episodes.json")
# LSEG fifths (class L) never enter these JSON files: the PC job encrypts them (macro/site_data/monitor/lseg_buckets.enc)
# and the site build merges them into its encrypted payload (MONITOR_PROTOCOL.md 1.5, monitor-1.0.1, check M5).
BREAK = 0.05                # base change: first-release monthly log change differs from the latest series' by >= 0.05
# 1.3 item 4b (monitor-1.0.1): first unit of the first-release level series read in money terms (dollars per unit)
UNIT_FIRST = {"NCBEILQ027S_FR": 1e6, "HNOCEAQ027S_FR": 1e6, "TFAABSHNO_FR": 1e9, "GDP_FR": 1e9}
B_LEVEL = ("PAYEMS_FR", "INDPRO_FR", "HOUST_FR", "M2SL_FR", "GDP_FR", "NCBEILQ027S_FR", "HNOCEAQ027S_FR", "TFAABSHNO_FR",
           "UNRATE_FR")
JUMP_MAX = 1.0              # base-10 log: a one-step change of more than x10 in a B level input stops the build
TECH_COS = {"AAPL": 320193, "MSFT": 789019, "GOOGL": 1652044, "AMZN": 1018724, "META": 1326801, "NVDA": 1045810,
            "ORCL": 1341439}


# =================================================================== helpers
def cumret(r, n):
    return (1 + r).rolling(n, min_periods=n).apply(np.prod, raw=True) - 1


def level(r):
    return (1 + r.fillna(0)).cumprod().where(r.notna().cummax())


def ratio_change(x, n):
    return (x / x.shift(n) - 1) * 100


def chained_change(fr, latest, k):
    """k-month change (%) of a first-release level series (index = observation month) with the base-change rule: months
    whose first-release log change differs from the latest series' by >= BREAK are left out and the other changes are
    scaled to k months. Needs k consecutive monthly changes."""
    lr = np.log(fr).diff()
    if latest is not None and len(latest):
        ll = np.log(latest.reindex(fr.index)).diff()
        brk = ((lr - ll).abs() >= BREAK) & ll.notna()
    else:
        brk = pd.Series(False, index=fr.index)
    ok = lr.notna() & ~brk
    cnt_all = lr.notna().astype(float).rolling(k, min_periods=k).sum()
    s = lr.where(ok, 0.0).rolling(k, min_periods=k).sum()
    n = ok.astype(float).rolling(k, min_periods=k).sum()
    full = cnt_all.where(lambda x: x >= k - 0.5)       # k consecutive observed changes
    out = (np.exp(s * k / n.where(n > 0)) - 1) * 100
    return out.where(full.notna())


class BuildRefused(RuntimeError):
    """A class B level input has a one-step jump of more than x10 after the unit rule (1.3 item 4b): no board."""


def _log10_steps(s):
    return np.log10(s.where(s > 0) / s.shift(1).where(s.shift(1) > 0))


def unit_fix(s):
    """1.3 item 4b: a one-step change of x1000 (log10 within 0.5 of +-3) between consecutive first releases is a unit
    change; the values from that observation on are rescaled to the series' FIRST unit (later data never changes an
    earlier value)."""
    if s is None or len(s) < 2:
        return s
    lr = _log10_steps(s)
    step = pd.Series(0.0, index=s.index)
    step[(lr - 3).abs() < 0.5] = -3.0
    step[(lr + 3).abs() < 0.5] = 3.0
    return s * 10.0 ** step.cumsum()


def check_jumps(st):
    """Stops the build (BuildRefused) when a class B level input still has a one-step change of more than x10."""
    for name in B_LEVEL:
        s = st.series(name)
        if s is None or len(s) < 2:
            continue
        x = unit_fix(s) if name in UNIT_FIRST else s
        lr = _log10_steps(x).abs()
        bad = lr[lr > JUMP_MAX]
        if len(bad):
            raise BuildRefused("%s: one-step change of x%.0f at %s (MONITOR_PROTOCOL 1.3 item 4b): board not built"
                               % (name, 10 ** float(bad.iloc[0]), bad.index[0].date()))


def span_mean(s, n, max_days):
    """1.3 item 9 (monitor-1.0.1): mean of the last n readings of a daily file, missing unless they fall within
    max_days calendar days (never an average across a gap in the stored file)."""
    span = pd.Series(s.index, index=s.index).diff(n - 1).dt.days
    return s.rolling(n, min_periods=n).mean().where(span <= max_days)


def to_month(s):
    """Series with Timestamp index -> monthly (Period) index, last value of the month."""
    return pd.Series(s.values, index=s.index.to_period("M")).groupby(level=0).last()


def m_rt(st, m, lag=0, quarterly=False, carry=None):
    """Monthly Series indexed by observation Period -> RT via Store.monthly."""
    if m is None or not len(m):
        return st.monthly("__none__", lag)
    idx = m.index.to_timestamp() if isinstance(m.index, pd.PeriodIndex) else m.index
    return st.monthly(None, lag=lag, quarterly=quarterly, carry=carry, s=pd.Series(m.values, index=idx))


# =================================================================== shared inputs
class Ctx:
    def __init__(self, st):
        self.st = st
        self.g = st.grid
        self._c = {}

    def c(self, key, fn):
        if key not in self._c:
            self._c[key] = fn()
        return self._c[key]

    def fred(self, sid, lag=0, quarterly=False):
        return self.c(("f", sid, lag, quarterly), lambda: self.st.monthly(sid, lag=lag, quarterly=quarterly))

    def fr_money(self, sid, lag=0, quarterly=False):
        """First-release level series in dollars: unit rule (1.3 item 4b) and the series' declared first unit."""
        def f():
            s = self.st.series(sid)
            if s is None:
                return self.st.monthly("__none__")
            return self.st.monthly(None, lag=lag, quarterly=quarterly, s=unit_fix(s) * UNIT_FIRST[sid])
        return self.c(("fr$", sid, lag, quarterly), f)

    def daily(self, name, lag_days=0):
        return self.c(("d", name, lag_days), lambda: self.st.asof_daily(self.st.series(name), lag_days))

    def ypx(self, sym):
        """Yahoo monthly adjusted close (Y_ file) on the grid, month-end (lag 0)."""
        name = "Y_" + sym.replace("-", "_").replace(".", "_").replace("^", "_").replace("=", "_")
        if sym.startswith("^"):
            name = "Y__" + sym[1:]
        return self.c(("y", name), lambda: self.st.asof_daily(self.st.series(name), 0, carry=0))

    # ---------------------------------------------------------------- returns
    def french_ind(self):
        return self.c("fi", lambda: self.st.french("FR_IND"))

    def proxy(self, cols):
        fi = self.french_ind()
        if fi is None:
            return pd.Series(np.nan, index=self.g)
        have = [c for c in cols if c in fi.columns]
        if not have:
            return pd.Series(np.nan, index=self.g)
        x = fi[have].where(fi[have] > -0.99)
        return x.mean(axis=1).reindex(self.g)

    def etf_ret(self, sym):
        px = self.ypx(sym).v
        return px.pct_change(fill_method=None)

    def ret(self, etf, proxy):
        """ETF return where it trades, French industry proxy before (and in months the ETF has no bar)."""
        def f():
            er = self.etf_ret(etf) if etf else pd.Series(np.nan, index=self.g)
            pr = self.proxy(proxy)
            return er.where(er.notna(), pr)
        return self.c(("r", etf, tuple(proxy)), f)

    def mkt(self):
        def f():
            spy = self.etf_ret("SPY")
            ff = self.st.french("FR_FF")
            fm = (ff["Mkt-RF"] + ff["RF"]).reindex(self.g) if ff is not None else pd.Series(np.nan, index=self.g)
            return spy.where(spy.notna(), fm)
        return self.c("mkt", f)

    def mkt_rt(self):
        m = self.mkt()
        return RT(m, pd.Series(np.where(m.notna(), [p.ordinal for p in self.g], np.nan), index=self.g))

    def price_rt(self, r):
        """A return series counts as known in its own month."""
        return RT(r, pd.Series(np.where(r.notna(), [p.ordinal for p in self.g], np.nan), index=self.g))

    def industries(self):
        return self.c("ind", lambda: pd.DataFrame({i["etf"]: self.ret(i["etf"], i["proxy"]) for i in MC.INDUSTRIES}))

    def tech(self):
        return self.c("tech", lambda: self.ret("XLK", ["Chips", "Hardw", "Softw"]))

    # ---------------------------------------------------------------- slow inputs
    def cpi_yoy(self, sid="CPIAUCNS"):
        def f():
            c = self.fred(sid, lag=1)
            return RT.of(ratio_change(c.v, 12), c)
        return self.c(("cpiy", sid), f)

    def gs10(self):
        return self.fred("GS10")

    def earnings(self):
        """(E, P) monthly Series by observation month: Shiller E, then multpl trailing earnings; price = month-end S&P 500
        close from 1970 (Yahoo daily), Shiller's monthly price before."""
        def f():
            sh = shiller(self.st.excel("shiller_ie_data.xls", sheet_name="Data", header=None))
            e = sh["E"].dropna() if sh is not None else pd.Series(dtype=float)
            ml = self.st.series("multpl_earnings")
            if ml is not None and len(ml):
                mm = to_month(ml)
                e = e.combine_first(mm[mm.index > (e.index.max() if len(e) else mm.index.min() - 1)])
            if self.st.cut is not None and len(e):
                e = e[e.index <= pd.Period(self.st.cut, "M")]
            gs = self.st.series("D__GSPC")
            p = to_month(gs) if gs is not None else pd.Series(dtype=float)
            if sh is not None:
                p0 = sh["P"].dropna()
                if self.st.cut is not None:
                    p0 = p0[p0.index <= pd.Period(self.st.cut, "M")]
                p = p.combine_first(p0[p0.index < (p.index.min() if len(p) else p0.index.max() + 1)])
            return e.sort_index(), p.sort_index()
        return self.c("earn", f)


# =================================================================== the calculations (one per registered id)
def _sec_ttm(facts, asof, concept_list, inst=False):
    """SEC company facts (rows cik, concept, start, end, val, filed) -> (sum now, sum a year earlier, companies) over the
    registered companies, as first filed by `asof` (MONITOR_PROTOCOL 1.3 item 6). Duration concepts: trailing 4 quarters
    = the year when the latest figure is annual, else fiscal year + year to date - the same year to date a year earlier.
    Instant concepts (debt): latest figure against the one a year earlier."""
    f = facts[facts["concept"].isin(concept_list)]
    if not len(f):
        return None
    f = f.sort_values("filed", kind="stable").drop_duplicates(["cik", "concept", "start", "end"], keep="first")
    f = f[f["filed"] <= asof]                                           # first filed, known by asof
    if not len(f):
        return None
    now_tot = prev_tot = 0.0
    n = 0
    for _cik, g in f.groupby("cik"):
        e = g["end"].max()                       # the company's latest period end over the registered concepts
        for c in concept_list:                   # 1.3 item 6 (1.0.1): each company's change inside one concept
            gc = g[g["concept"] == c]
            r = _sec_one(list(zip(gc["start"], gc["end"], gc["val"])), e, inst) if len(gc) else None
            if r is not None:
                now_tot += r[0]
                prev_tot += r[1]
                n += 1
                break
    return (now_tot, prev_tot, n) if n and prev_tot else None


def _sec_one(rec, e, inst, tol=10):
    """(figure for the period ending e, figure a year earlier) of one company in one concept, or None."""
    day = pd.Timedelta(days=1)
    near = lambda a, b: a is not None and b is not None and not pd.isna(a) and abs((a - b).days) <= tol  # noqa: E731
    if inst:
        now = [r for r in rec if near(r[1], e)]
        back = [r for r in rec if near(r[1], e - pd.DateOffset(years=1))]
        if not now or not back:
            return None
        return float(now[-1][2]), float(back[-1][2])
    rec = [r for r in rec if not pd.isna(r[0])]
    if not rec:
        return None

    def ttm(end):
        rows = [r for r in rec if near(r[1], end)]
        if not rows:
            return None
        ann = [r for r in rows if 350 < (r[1] - r[0]).days < 380]
        if ann:
            return float(ann[0][2])
        ytd = min(rows, key=lambda r: r[0])                         # longest year-to-date figure ending then
        s0 = ytd[0]
        fy = [r for r in rec if near(r[1], s0 - day) and 350 < (r[1] - r[0]).days < 380]
        py = [r for r in rec if near(r[1], end - pd.DateOffset(years=1)) and near(r[0], s0 - pd.DateOffset(years=1))]
        if not fy or not py:
            return None
        return float(fy[0][2]) + float(ytd[2]) - float(py[0][2])
    a, b = ttm(e), ttm(e - pd.DateOffset(years=1))
    if a is None or b is None or b == 0:
        return None
    return a, b


def sec_facts(st):
    p = st.path("sec_tech_facts.csv")
    if p is None:
        return None
    f = pd.read_csv(p)
    for c in ("start", "end", "filed"):
        f[c] = pd.to_datetime(f[c], errors="coerce")
    f["val"] = pd.to_numeric(f["val"], errors="coerce")
    f = f.dropna(subset=["end", "filed", "val"])
    if st.cut is not None:
        f = f[f["filed"] <= st.cut]
    return f


def calc_sec(cx, which):
    st, g = cx.st, cx.g
    f = cx.c("sec", lambda: sec_facts(st))
    v = pd.Series(np.nan, index=g)
    d = pd.Series(np.nan, index=g)
    if f is None or f.empty:
        return RT(v, d)
    capex = ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"]
    debt = ["LongTermDebt", "LongTermDebtNoncurrent"]
    fm = set(f["filed"].dt.to_period("M"))
    prev = None
    for per in g:
        if per < pd.Period("2009-06", "M"):
            continue
        asof = st.month_end(per)
        if prev is not None and per not in fm and per != g[-1]:
            v[per], d[per] = prev                     # no new filing this month: the same reading
            continue
        r = _sec_ttm(f, asof, capex if which == "capex" else debt, inst=(which == "debt"))
        if r:
            v[per] = (r[0] / r[1] - 1) * 100
            last = f[f["filed"] <= asof]["filed"].max()
            d[per] = pd.Period(last, "M").ordinal
        prev = (v[per], d[per])
    return RT(v, d)


_RTDSM = {}


def calc_rtdsm(cx, var, yoy):
    """Growth within the latest RTDSM vintage dated in or before each month (quarterly data): yoy -> 4 quarters, else
    the latest quarter at an annual rate. Data month = the observed quarter's last month."""
    st, g = cx.st, cx.g
    p = None
    for nm in (var.lower() + "mvqd.xlsx", var + "MvQd.xlsx"):
        p = st.path(nm)
        if p:
            break
    v = pd.Series(np.nan, index=g)
    d = pd.Series(np.nan, index=g)
    if not p:
        return RT(v, d)
    key = (p, os.path.getmtime(p), os.path.getsize(p))
    if key not in _RTDSM:                         # parsed once per file; the cut is applied to the vintages below
        _RTDSM[key] = parse_rtdsm(pd.read_excel(p))
    vint = _RTDSM[key]
    if not vint:
        return RT(v, d)
    keys = sorted(vint)
    if st.cut is not None:
        keys = [k for k in keys if k <= pd.Period(st.cut, "M")]
    j = 0
    cur = None
    for per in g:
        while j < len(keys) and keys[j] <= per:
            cur = keys[j]
            j += 1
        if cur is None:
            continue
        s = vint[cur].dropna()
        s = s[s.index.asfreq("M", "end") <= per - 2]      # registered delay: 2 months after the quarter (check S11)
        if len(s) < 5:
            continue
        last = s.index[-1]
        x1 = s.iloc[-1]
        x0 = s.get(last - (4 if yoy else 1))
        if x0 is None or not x0:
            continue
        v[per] = ((x1 / x0 - 1) if yoy else ((x1 / x0) ** 4 - 1)) * 100
        d[per] = last.asfreq("M", "end").ordinal
    return RT(v, d)


def alfred_growth(cx, sid):
    """ALFRED first release of a published quarterly growth rate (A191RL1Q225SBEA: BEA's % change at an annual rate,
    computed inside one vintage) -> reading 2 months after the quarter (monitor-1.0.1, check M1)."""
    fr = cx.st.series(sid)
    if fr is None:
        return cx.st.monthly("__none__")
    return cx.st.monthly(None, lag=2, quarterly=True, s=fr)


def gdp_growth(cx, real):
    """Growth as first published: RTDSM inside one vintage; real growth falls back on ALFRED's first-release growth
    rate where no RTDSM vintage covers the month; nominal 4-quarter growth is RTDSM only (1.0.1)."""
    a = calc_rtdsm(cx, "ROUTPUT" if real else "NOUTPUT", yoy=not real)
    if not real:
        return a
    b = alfred_growth(cx, "A191RL1Q225SBEA_FR")
    return RT(a.v.combine_first(b.v), a.d.where(a.v.notna()).combine_first(b.d))


def cftc_sp(cx):
    st = cx.st
    p = st.path("cftc_cot_selected.csv")
    if p is None:
        return st.monthly("__none__")
    c = pd.read_csv(p, low_memory=False, dtype=str)
    c.columns = [x.strip() for x in c.columns]
    code = c["CFTC Contract Market Code"].str.strip()
    c = c[code.isin(["138741", "13874A"])].copy()
    c["date"] = pd.to_datetime(c["As of Date in Form YYYY-MM-DD"].str.strip(), errors="coerce")
    w = np.where(code[c.index] == "13874A", 0.2, 1.0)
    num = lambda col: pd.to_numeric(c[col].str.replace(",", "").str.strip(), errors="coerce") * w  # noqa: E731
    c["L"], c["S"], c["OI"] = num("Noncommercial Positions-Long (All)"), num("Noncommercial Positions-Short (All)"), num(
        "Open Interest (All)")
    agg = c.dropna(subset=["date"]).groupby("date")[["L", "S", "OI"]].sum()
    s = (agg["L"] - agg["S"]) / agg["OI"] * 100
    return st.asof_daily(s, lag_days=3)


def aaii(cx):
    st = cx.st
    df = st.excel("aaii_sentiment.xls", header=None)
    if df is None:
        return st.monthly("__none__")
    rows = {}
    for r in range(len(df)):
        d = df.iat[r, 0]
        if isinstance(d, (pd.Timestamp,)) or hasattr(d, "year"):
            b, br = pd.to_numeric(df.iat[r, 1], errors="coerce"), pd.to_numeric(df.iat[r, 3], errors="coerce")
            if not pd.isna(b) and not pd.isna(br):
                rows[pd.Timestamp(d)] = (b - br) * 100
    s = pd.Series(rows).sort_index()
    s = s[~s.index.duplicated(keep="last")]
    if st.cut is not None:
        s = s[s.index <= st.cut]
    return st.asof_daily(s.rolling(8, min_periods=8).mean(), 0)


def eia_spread(cx):
    st = cx.st
    out = []
    for k in (1, 2):
        df = st.excel("eia_cl%d.xls" % k, sheet_name="Data 1", header=2)
        if df is None:
            return st.monthly("__none__")
        s = pd.Series(pd.to_numeric(df.iloc[:, 1], errors="coerce").values,
                      index=pd.to_datetime(df.iloc[:, 0], errors="coerce")).dropna()
        s = s[~s.index.isna()]
        out.append(s)
    a, b = out[0].align(out[1], join="inner")
    return st.asof_daily((a / b - 1) * 100, 0)


def oecd_cli(cx, areas):
    st = cx.st
    p = st.path("oecd_cli.csv")
    if p is None:
        return st.monthly("__none__")
    x = pd.read_csv(p)
    x = x[x["REF_AREA"].isin(areas)]
    rts = []
    for a, gg in x.groupby("REF_AREA"):
        s = pd.Series(pd.to_numeric(gg["OBS_VALUE"], errors="coerce").values,
                      index=pd.to_datetime(gg["TIME_PERIOD"].astype(str) + "-01", errors="coerce")).dropna().sort_index()
        s = s[~s.index.duplicated(keep="last")]
        r = st.monthly(None, lag=1, s=s)
        rts.append(RT.of(r.v - r.v.shift(6), r))
    if not rts:
        return st.monthly("__none__")
    v = pd.concat([r.v for r in rts], axis=1)
    need = max(1, (len(areas) + 1) // 2)
    mv = v.mean(axis=1).where(v.notna().sum(axis=1) >= need)
    return RT.of(mv, *rts)


def wb(cx, label):
    st = cx.st
    df = cx.c("wbm", lambda: st.excel("wb_pinksheet_monthly.xlsx", sheet_name="Monthly Prices", header=None))
    s = wb_column(df, label) if df is not None else None
    return st.monthly(None, lag=1, s=s) if s is not None else st.monthly("__none__")


def cboe(cx, name, fallbacks=()):
    st = cx.st
    def load():
        t = st.text(name)
        return parse_cboe(t) if t else None
    s = cx.c(("cboe", name), load)
    if s is not None and st.cut is not None:
        s = s[s.index <= st.cut]
    r = st.asof_daily(s, 0) if s is not None else None
    for fb in fallbacks:
        alt = st.asof_daily(st.series(fb), 0)
        if r is None:
            r = alt
        else:
            r = RT(r.v.combine_first(alt.v), r.d.combine_first(alt.d))
    return r if r is not None else st.monthly("__none__")


def calendar_value(day):
    """Weekdays from `day` (exclusive) to the next third Friday (inclusive)."""
    day = pd.Timestamp(day).normalize()

    def third_friday(y, m):
        d = pd.Timestamp(y, m, 1)
        return d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)
    tf = third_friday(day.year, day.month)
    if tf <= day:
        nx = day + pd.offsets.MonthBegin(1)
        tf = third_friday(nx.year, nx.month)
    return int(np.busday_count(day.date() + pd.Timedelta(days=1), (tf + pd.Timedelta(days=1)).date()))


def calendar_windows(day):
    day = pd.Timestamp(day).normalize()
    me = day + pd.offsets.MonthEnd(0)
    left = int(np.busday_count(day.date(), (me + pd.Timedelta(days=1)).date()))
    q = day.month in (3, 6, 9, 12) and left <= 5
    return {"quarter_end": bool(q), "year_end": bool(day.month == 12 and left <= 5)}


def build_calc():
    C = {}

    def reg(i):
        def deco(fn):
            C[i] = fn
            return fn
        return deco

    # ---------------------------------------------------------------- economy
    @reg("sahm")
    def _(cx):
        u = cx.fred("UNRATE_FR", lag=1)
        u3 = u.v.rolling(3).mean()
        return RT.of(u3 - u3.shift(1).rolling(12).min(), u)

    @reg("payrolls")
    def _(cx):
        p = cx.fred("PAYEMS_FR", lag=1)
        return RT.of(((p.v / p.v.shift(6)) ** 2 - 1) * 100, p)

    @reg("indpro")
    def _(cx):
        fr, lat = cx.st.series("INDPRO_FR"), cx.st.series("INDPRO")
        if fr is None:
            return cx.st.monthly("__none__")
        frm = to_month(fr)
        latm = to_month(lat) if lat is not None else None
        return m_rt(cx.st, chained_change(frm, latm, 12).dropna(), lag=1)

    @reg("housing")
    def _(cx):
        h = cx.fred("HOUST_FR", lag=1)
        a3 = h.v.rolling(3).mean()
        return RT.of((a3 / a3.shift(6) - 1) * 100, h)

    @reg("claims")
    def _(cx):
        s = cx.st.series("ICNSA")
        if s is None:
            return cx.st.monthly("__none__")
        s4 = s.rolling(4, min_periods=4).sum()
        prev = s4.shift(52)
        return cx.st.asof_daily(((s4 / prev - 1) * 100).dropna(), lag_days=5)

    @reg("curve")
    def _(cx):
        a, b = cx.gs10(), cx.fred("TB3MS")
        return RT.of(a.v - b.v, a, b)

    @reg("gdp")
    def _(cx):
        return gdp_growth(cx, real=True)

    # ---------------------------------------------------------------- inflation
    @reg("cpi")
    def _(cx):
        return cx.cpi_yoy()

    @reg("core_cpi")
    def _(cx):
        return cx.cpi_yoy("CPILFENS")

    @reg("cpi_speed")
    def _(cx):
        c = cx.cpi_yoy()
        return RT.of(c.v - c.v.shift(6), c)

    @reg("expect")
    def _(cx):
        return cx.fred("MICH")

    @reg("stockbond")
    def _(cx):
        g = cx.gs10()
        bond = g.v.shift(1) / 1200 - 7 * (g.v - g.v.shift(1)) / 100
        m = cx.mkt_rt()
        return RT.of(m.v.rolling(12).corr(bond), g, m)

    # ---------------------------------------------------------------- rates
    @reg("fed_gate")
    def _(cx):
        f = cx.fred("FEDFUNDS")
        return RT.of(f.v - f.v.shift(1).rolling(24).min(), f)

    @reg("y10_12m")
    def _(cx):
        g = cx.gs10()
        return RT.of(g.v - g.v.shift(12), g)

    @reg("y10_speed")
    def _(cx):
        g = cx.gs10()
        return RT.of(g.v - g.v.shift(3), g)

    @reg("realyield")
    def _(cx):
        g, c = cx.gs10(), cx.cpi_yoy()
        return RT.of(g.v - c.v, g, c)

    @reg("y10_ngdp")
    def _(cx):
        g, n = cx.gs10(), gdp_growth(cx, real=False)
        n = RT(n.v.ffill(limit=3), n.d.ffill(limit=3))
        return RT.of(g.v - n.v, g, n)

    @reg("bondvol")
    def _(cx):
        s = cx.st.series("DGS10")
        if s is None:
            return cx.st.monthly("__none__")
        sd = s.diff().rolling(63, min_periods=63).std() * math.sqrt(252)
        return cx.st.asof_daily(sd.dropna(), 0)

    @reg("m2")
    def _(cx):
        m = cx.fred("M2SL_FR", lag=1)
        return RT.of(ratio_change(m.v, 12), m)

    # ---------------------------------------------------------------- credit
    @reg("baa")
    def _(cx):
        return cx.fred("BAA10YM")

    @reg("baa_speed")
    def _(cx):
        b = cx.fred("BAA10YM")
        return RT.of(b.v - b.v.shift(6), b)

    @reg("quality")
    def _(cx):
        a, b = cx.fred("BAA10YM"), cx.fred("AAA10YM")
        return RT.of(a.v - b.v, a, b)

    @reg("hy_vs_tsy")
    def _(cx):
        a, b = cx.ypx("HYG"), cx.ypx("IEF")
        return RT.of((a.v / a.v.shift(3) - b.v / b.v.shift(3)) * 100, a, b)

    @reg("banks")
    def _(cx):
        r = cx.ret("KBE", ["Banks"])
        m = cx.mkt()
        return RT.of((cumret(r, 6) - cumret(m, 6)) * 100, cx.price_rt(r), cx.mkt_rt())

    @reg("lending")
    def _(cx):
        return cx.st.monthly("DRTSCILM", lag=2, carry=3)

    @reg("ebp")
    def _(cx):
        p = cx.st.path("ebp_gz.csv")
        if p is None:
            return cx.st.monthly("__none__")
        x = pd.read_csv(p)
        s = pd.Series(pd.to_numeric(x["ebp"], errors="coerce").values, index=pd.to_datetime(x["date"], errors="coerce"))
        return cx.st.monthly(None, lag=1, s=s.dropna())

    # ---------------------------------------------------------------- stress
    @reg("vol")
    def _(cx):
        m = cx.mkt_rt()
        return RT.of(m.v.rolling(6).std() * math.sqrt(12) * 100, m)

    @reg("trend")
    def _(cx):
        m = cx.mkt_rt()
        lv = level(m.v)
        return RT.of((lv / lv.rolling(10).mean() - 1) * 100, m)

    @reg("drawdown")
    def _(cx):
        m = cx.mkt_rt()
        lv = level(m.v)
        return RT.of((lv / lv.rolling(12).max() - 1) * 100, m)

    def dollar_levels(cx):
        dxy = cx.ypx("DX-Y.NYB")
        tw = cx.fred("TWEXMMTH")
        tb = cx.daily("DTWEXBGS")
        twex = RT(tw.v.combine_first(tb.v), tw.d.combine_first(tb.d))
        return dxy, twex

    @reg("dollar_break")
    def _(cx):
        dxy, twex = dollar_levels(cx)
        b1 = (dxy.v / dxy.v.shift(1).rolling(12).max() - 1) * 100       # each source on its own: no splice scale
        b2 = (twex.v / twex.v.shift(1).rolling(12).max() - 1) * 100
        return RT(b1.combine_first(b2), dxy.d.where(b1.notna()).combine_first(twex.d.where(b2.notna())))

    @reg("small_large")
    def _(cx):
        ff = cx.st.french("FR_FF")
        smb = ff["SMB"].reindex(cx.g) if ff is not None else pd.Series(np.nan, index=cx.g)
        alt = cx.etf_ret("IWM") - cx.etf_ret("SPY")
        r = smb.where(smb.notna(), alt)
        return RT.of(cumret(r, 6) * 100, cx.price_rt(r))

    # ---------------------------------------------------------------- market health (Macro Compass definitions)
    @reg("cyc_def")
    def _(cx):
        ind = cx.industries()
        cyc = sum(cumret(ind[k], 6) for k in MC.CYCLICAL) / len(MC.CYCLICAL)
        dfn = sum(cumret(ind[k], 6) for k in MC.DEFENSIVE) / len(MC.DEFENSIVE)
        v = (cyc - dfn) * 100
        return RT.of(v, cx.price_rt(v))

    @reg("staples_disc")
    def _(cx):
        a = cx.ret("XLP", ["Food", "Soda", "Beer", "Smoke", "Hshld"])
        b = cx.ret("XLY", ["Rtail", "Autos", "Clths", "Meals"])
        v = (cumret(a, 6) - cumret(b, 6)) * 100
        return RT.of(v, cx.price_rt(v))

    @reg("breadth")
    def _(cx):
        ind = cx.industries()
        lv = {k: level(ind[k]) for k in ind}
        above = pd.DataFrame({k: (lv[k] > lv[k].rolling(10).mean()).where(lv[k].rolling(10).mean().notna()) for k in lv})
        v = above.mean(axis=1) * 100
        return RT.of(v.where(above.notna().sum(axis=1) >= 10), cx.price_rt(v))

    @reg("breakdowns")
    def _(cx):
        ind = cx.industries()
        lv = {k: level(ind[k]) for k in ind}
        dd = pd.DataFrame({k: (lv[k] / lv[k].rolling(12).max() - 1 <= -0.20).where(lv[k].rolling(12).max().notna())
                           for k in lv})
        v = dd.mean(axis=1) * 100
        return RT.of(v.where(dd.notna().sum(axis=1) >= 10), cx.price_rt(v))

    @reg("homebuilders")
    def _(cx):
        r = cx.ret("ITB", ["Cnstr", "BldMt"])
        rl = level(r) / level(cx.mkt())
        v = (rl / rl.rolling(24).max() - 1) * 100
        return RT.of(v, cx.price_rt(v))

    # ---------------------------------------------------------------- valuation
    def e_lag(cx):
        e, p = cx.earnings()
        el = e.copy()
        el.index = el.index + 6                                 # earnings counted 6 months after their month
        return el, p

    @reg("cape")
    def _(cx):
        e, p = cx.earnings()
        cpi = cx.st.series("CPIAUCNS")
        if cpi is None or not len(e) or not len(p):
            return cx.st.monthly("__none__")
        c = to_month(cpi)
        re_ = (e / c.reindex(e.index)).dropna()
        re_.index = re_.index + 6
        avg = re_.rolling(120, min_periods=120).mean()
        cl = c.copy()
        cl.index = cl.index + 1
        rp = p / cl.reindex(p.index)
        v = (rp / avg.reindex(rp.index)).dropna()
        return m_rt(cx.st, v, lag=0)

    @reg("ey_gap")
    def _(cx):
        el, p = e_lag(cx)
        ey = (el.reindex(p.index) / p * 100).dropna()
        a, g = m_rt(cx.st, ey), cx.gs10()
        return RT.of(a.v - g.v, a, g)

    @reg("mcap_gdp")
    def _(cx):
        a, b = cx.fr_money("NCBEILQ027S_FR", lag=3, quarterly=True), cx.fr_money("GDP_FR", lag=3, quarterly=True)
        return RT.of(a.v / b.v * 100, a, b)                     # % (1.3 item 4b); 3 months after the quarter

    @reg("rally")
    def _(cx):
        m = cx.mkt_rt()
        return RT.of(cumret(m.v, 6) / (m.v.rolling(6).std() * math.sqrt(6)), m)

    @reg("leadership")
    def _(cx):
        ind = cx.industries()
        med = pd.DataFrame({k: cumret(ind[k], 12) for k in ind}).median(axis=1)
        m = cx.mkt_rt()
        return RT.of((cumret(m.v, 12) - med) * 100, m)

    # ---------------------------------------------------------------- fuel
    @reg("oil_12m")
    def _(cx):
        o = cx.fred("WTISPLC", lag=1)
        return RT.of(ratio_change(o.v, 12), o)

    @reg("oil_6m")
    def _(cx):
        o = cx.fred("WTISPLC", lag=1)
        return RT.of(ratio_change(o.v, 6), o)

    @reg("oil_real")
    def _(cx):
        o, c = cx.fred("WTISPLC", lag=1), cx.fred("CPIAUCNS", lag=1)
        return RT.of(o.v / c.v * 100, o, c)

    @reg("energy_rel")
    def _(cx):
        r = cx.ret("XLE", ["Oil"])
        v = (cumret(r, 6) - cumret(cx.mkt(), 6)) * 100
        return RT.of(v, cx.price_rt(v))

    @reg("oil_curve")
    def _(cx):
        return eia_spread(cx)

    @reg("fuel_share")
    def _(cx):
        a, b = cx.fred("DNRGRC1M027SBEA", lag=1), cx.fred("PCE", lag=1)
        return RT.of(a.v / b.v * 100, a, b)

    # ---------------------------------------------------------------- tech
    @reg("tech_lead")
    def _(cx):
        v = (cumret(cx.tech(), 12) - cumret(cx.mkt(), 12)) * 100
        return RT.of(v, cx.price_rt(v))

    @reg("tech_break")
    def _(cx):
        rl = level(cx.tech()) / level(cx.mkt())
        v = (rl / rl.rolling(24).max() - 1) * 100
        return RT.of(v, cx.price_rt(v))

    @reg("tech_breadth")
    def _(cx):
        mem = [("SMH", ["Chips"]), ("", ["Hardw"]), ("IGV", ["Softw"]), ("", ["LabEq"]), ("VOX", ["Telcm"])]
        rows = {}
        for etf, px in mem:
            lv = level(cx.ret(etf, px))
            ma = lv.rolling(10).mean()
            rows[px[0]] = (lv > ma).where(ma.notna())
        a = pd.DataFrame(rows)
        v = (a.mean(axis=1) * 100).where(a.notna().sum(axis=1) >= 3)
        return RT.of(v, cx.price_rt(v))

    @reg("chips_break")
    def _(cx):
        lv = level(cx.ret("SMH", ["Chips"]))
        v = (lv / lv.rolling(12).max() - 1) * 100
        return RT.of(v, cx.price_rt(v))

    @reg("tech_capex")
    def _(cx):
        return calc_sec(cx, "capex")

    @reg("tech_debt")
    def _(cx):
        return calc_sec(cx, "debt")

    @reg("cap_vs_equal")
    def _(cx):
        a, b = cx.ypx("SPY"), cx.ypx("RSP")
        return RT.of((a.v / a.v.shift(12) - b.v / b.v.shift(12)) * 100, a, b)

    # ---------------------------------------------------------------- global
    @reg("dollar_12m")
    def _(cx):
        dxy, twex = dollar_levels(cx)
        d1, d2 = ratio_change(dxy.v, 12), ratio_change(twex.v, 12)
        return RT(d1.combine_first(d2), dxy.d.where(d1.notna()).combine_first(twex.d.where(d2.notna())))

    @reg("em_fx")
    def _(cx):
        rts = []
        for sid in ("EXSFUS", "EXINUS", "EXKOUS", "EXMXUS", "EXBZUS"):
            x = cx.fred(sid)
            rts.append(RT.of((x.v.shift(12) / x.v - 1) * 100, x))
        v = pd.concat([r.v for r in rts], axis=1)
        dd = pd.concat([r.d for r in rts], axis=1)
        return RT(v.mean(axis=1), dd.min(axis=1).where(v.notna().any(axis=1)))     # oldest input month (1.3 item 3)

    @reg("copper_12m")
    def _(cx):
        c = wb(cx, "Copper")
        return RT.of(ratio_change(c.v, 12), c)

    @reg("yields_abroad")
    def _(cx):
        a, b = cx.fred("IRLTLT01DEM156N", lag=1), cx.fred("IRLTLT01GBM156N", lag=1)
        ca, cb = a.v - a.v.shift(12), b.v - b.v.shift(12)
        v = pd.concat([ca, cb], axis=1).mean(axis=1)
        dd = pd.concat([a.d.where(ca.notna()), b.d.where(cb.notna())], axis=1).min(axis=1)    # oldest input month
        return RT(v, dd.where(v.notna()))

    @reg("cli_major")
    def _(cx):
        return oecd_cli(cx, ["USA", "DEU", "JPN", "GBR", "FRA", "CAN", "ITA"])

    @reg("cli_china")
    def _(cx):
        return oecd_cli(cx, ["CHN"])

    # ---------------------------------------------------------------- priced in
    @reg("fed_priced_1y")
    def _(cx):
        a, b = cx.fred("GS1"), cx.fred("FEDFUNDS")
        return RT.of(a.v - b.v, a, b)

    @reg("fed_priced_2y")
    def _(cx):
        a, b = cx.fred("GS2"), cx.fred("FEDFUNDS")
        return RT.of(a.v - b.v, a, b)

    @reg("infl_priced")
    def _(cx):
        be = cx.daily("T10YIE")
        g, c = cx.gs10(), cx.cpi_yoy("CPILFENS")
        sv = RT.of(g.v - c.v, g, c)
        started = be.v.notna().cummax()
        v = be.v.where(started, sv.v)
        d = be.d.where(started, sv.d)
        seg = pd.Series(np.where(started, "be", "standin"), index=cx.g)
        r = RT(v, d.where(v.notna()))
        r.seg = seg
        return r

    @reg("erp")
    def _(cx):
        el, p = e_lag(cx)
        ey = (el.reindex(p.index) / p * 100).dropna()
        a, g, c = m_rt(cx.st, ey), cx.gs10(), cx.cpi_yoy()
        return RT.of(a.v - (g.v - c.v), a, g, c)

    @reg("credit_priced")
    def _(cx):
        b = cx.fred("BAA10YM")
        m = cx.mkt_rt()
        vol = m.v.rolling(6).std() * math.sqrt(12) * 100
        return RT.of(b.v / (vol / 100), b, m)                   # registered: the 'vol' indicator / 100 (check N1)

    @reg("vix")
    def _(cx):
        return cboe(cx, "cboe_vix_history.csv", ("VIXCLS", "Y__VIX"))

    @reg("vix_term")
    def _(cx):
        a = cboe(cx, "cboe_vix_history.csv", ("VIXCLS", "Y__VIX"))
        b = cboe(cx, "cboe_vix3m_history.csv", ("D__VIX3M",))
        return RT.of(a.v / b.v, a, b)

    @reg("skew")
    def _(cx):
        return cboe(cx, "cboe_skew_history.csv", ("Y__SKEW",))

    @reg("vvix")
    def _(cx):
        return cboe(cx, "cboe_vvix_history.csv")

    # ---------------------------------------------------------------- positioning and flows
    @reg("spx_spec")
    def _(cx):
        return cftc_sp(cx)

    @reg("margin")
    def _(cx):
        m = cx.st.monthly("finra_margin", lag=1)
        return RT.of(ratio_change(m.v, 12), m)

    @reg("hh_equity")
    def _(cx):
        a, b = cx.fr_money("HNOCEAQ027S_FR", lag=3, quarterly=True), cx.fr_money("TFAABSHNO_FR", lag=3, quarterly=True)
        return RT.of(a.v / b.v * 100, a, b)                     # % (1.3 item 4b); 3 months after the quarter

    @reg("ipo")
    def _(cx):
        s = cx.st.series("ritter_ipo")
        if s is None:
            return cx.st.monthly("__none__")
        m = to_month(s)
        m = m.reindex(pd.period_range(m.index.min(), m.index.max(), freq="M"))
        s12 = m.rolling(12, min_periods=12).sum()
        base = m.shift(12).rolling(60, min_periods=60).mean() * 12
        return m_rt(cx.st, (s12 / base.where(base > 0)).dropna(), lag=1)

    @reg("bill_share")
    def _(cx):
        a, b = cx.st.monthly("mspd_bills", lag=1), cx.st.monthly("mspd_marketable", lag=1)
        sh = a.v / b.v * 100
        return RT.of(sh - sh.shift(12), a, b)

    @reg("netliq")
    def _(cx):
        w, t, r = cx.daily("WALCL"), cx.daily("WTREGEN"), cx.daily("RRPONTSYD")
        nl = w.v / 1000 - t.v / 1000 - r.v.fillna(0)
        return RT.of(nl - nl.shift(3), w, t)

    @reg("putcall")
    def _(cx):
        t = cx.st.text("cboe_equity_pc.csv")
        s = parse_putcall(t) if t else None
        if s is None:
            return cx.st.monthly("__none__")
        if cx.st.cut is not None:
            s = s[s.index <= cx.st.cut]
        return cx.st.asof_daily(span_mean(s, 21, 35).dropna(), 0)

    @reg("aaii")
    def _(cx):
        return aaii(cx)

    @reg("gex")
    def _(cx):
        p = cx.st.path("squeeze_dix.csv")
        if p is None:
            return cx.st.monthly("__none__")
        x = pd.read_csv(p)
        s = pd.Series(pd.to_numeric(x["gex"], errors="coerce").values, index=pd.to_datetime(x["date"], errors="coerce")).dropna()
        if cx.st.cut is not None:
            s = s[s.index <= cx.st.cut]
        return cx.st.asof_daily(s.rolling(21, min_periods=21).mean().dropna(), 0)

    @reg("calendar")
    def _(cx):
        v = pd.Series([float(calendar_value(cx.st.month_end(p))) for p in cx.g], index=cx.g)
        return RT(v, pd.Series([float(p.ordinal) for p in cx.g], index=cx.g))

    return C


CALC = build_calc()


# =================================================================== scores
def rank_series(x, d, window="all", seg=None, min_n=R.MIN_READINGS, last_n=R.LAST_WINDOW):
    """Percentile (0-100, ties half) of each reading among the indicator's own readings so far (incl. itself), after
    multiplying by the direction; >= min_n readings. window 'two': average with the rank among the last last_n readings;
    'segments': ranked within its segment only (seg Series)."""
    vals = (x * d).values
    out = np.full(len(vals), np.nan)
    if window == "none" or d == 0:
        return pd.Series(out, index=x.index)
    hist = {}
    order = {}
    for i, v in enumerate(vals):
        if np.isnan(v):
            continue
        key = seg.iloc[i] if (window == "segments" and seg is not None) else 0
        srt = hist.setdefault(key, [])
        seq = order.setdefault(key, [])
        bisect.insort(srt, v)
        seq.append(v)
        n = len(srt)
        if n < min_n:
            continue
        lo, hi = bisect.bisect_left(srt, v), bisect.bisect_right(srt, v)
        p = 100.0 * (lo + 0.5 * (hi - lo)) / n
        if window == "two":
            last = np.asarray(seq[-last_n:])
            p2 = 100.0 * ((last < v).sum() + 0.5 * (last == v).sum()) / len(last)
            p = (p + p2) / 2
        out[i] = p
    return pd.Series(out, index=x.index)


# =================================================================== the board
def compute(raw, cut=None, asof=None):
    """-> dict with grid, values, data months, scores, group scores (all DataFrames on the grid) and S&P level."""
    st = Store(raw, R.GRID_START, cut=cut, asof=asof)
    check_jumps(st)                                   # 1.3 item 4b: refuse a board built on a broken level series
    cx = Ctx(st)
    vals, dmon, scs, segs = {}, {}, {}, {}
    for i in R.INDICATORS:
        if i["cls"] == "L":
            vals[i["id"]] = pd.Series(np.nan, index=st.grid)
            dmon[i["id"]] = pd.Series(np.nan, index=st.grid)
            scs[i["id"]] = pd.Series(np.nan, index=st.grid)
            continue
        r = CALC[i["id"]](cx)
        v = r.v.reindex(st.grid).astype(float).replace([np.inf, -np.inf], np.nan)
        vals[i["id"]] = v
        dmon[i["id"]] = r.d.reindex(st.grid).where(v.notna())
        seg = getattr(r, "seg", None)
        if seg is not None:
            segs[i["id"]] = seg.reindex(st.grid)
        scs[i["id"]] = rank_series(v, i["dir"], i["window"], seg)
    V, D, S = pd.DataFrame(vals), pd.DataFrame(dmon), pd.DataFrame(scs)
    G = {}
    for gid in R.GROUP_IDS:
        cols = [i["id"] for i in R.INDICATORS if i["group"] == gid and i["cls"] in ("A", "B") and i["window"] != "none"]
        p = S[cols]
        G[gid] = p.mean(axis=1).where(p.notna().sum(axis=1) >= 2)
    gs = st.series("D__GSPC")
    spx = to_month(gs).reindex(st.grid) if gs is not None else pd.Series(np.nan, index=st.grid)
    if gs is None or spx.isna().all():
        e, p = cx.earnings()
        spx = p.reindex(st.grid)
    return {"store": st, "values": V, "dates": D, "scores": S, "groups": pd.DataFrame(G), "segments": segs, "spx": spx}


def _r(x, sig=4):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return None
    if x == 0:
        return 0.0
    return float(round(x, max(0, sig - 1 - int(math.floor(math.log10(abs(x)))))))


def fifth(score):
    return None if score is None or (isinstance(score, float) and math.isnan(score)) else min(5, 1 + int(score // 20))


def meta():
    gm = {g[0]: {"id": g[0], "name": g[1], "question": g[2], "high_means": R.MEANING.get(g[0], "more pressure")}
          for g in R.GROUPS}
    ind = [{k: i[k] for k in ("id", "group", "name", "what", "dir", "cls", "start", "src", "delay", "window", "ref",
                              "unit", "note")} for i in R.INDICATORS]
    return [gm[g] for g in R.GROUP_IDS], ind


def stale_months(i):
    t = i["delay"]
    base = 3 if "quarter" in t else 1 if "month" in t else 0
    return base + (3 if "quarter" in t else 0) + R.STALE_EXTRA


def history_json(res, built=None, fetched=None):
    st = res["store"]
    g = st.grid
    last_full = g[-1] if st.asof >= g[-1].to_timestamp(how="end").normalize() else g[-1] - 1
    show = [p for p in g if pd.Period(R.SHOW_FROM, "M") <= p <= last_full]     # complete month-ends only
    ix = [g.get_loc(p) for p in show]
    groups, inds = meta()
    V, D, S, G = res["values"], res["dates"], res["scores"], res["groups"]
    out = {"version": R.VERSION, "built": built or time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
           "data_asof": str(st.asof.date()), "fetched": fetched, "months": [str(p) for p in show],
           "groups": groups, "indicators": inds, "score": {}, "value": {}, "age": {}, "segment": {}, "group_score": {},
           "lseg": {}, "spx": [_r(res["spx"].iloc[k], 6) for k in ix],
           "note": "Readings as known at each month-end (MONITOR_PROTOCOL.md part 1). No outcome is computed here.",
           "stops": stops()}
    for i in R.INDICATORS:
        k = i["id"]
        if i["cls"] == "L":
            out["lseg"][k] = [[None, False] for _p in show]      # placeholders: fifths only in the site payload
            continue
        out["value"][k] = [_r(V[k].iloc[j]) for j in ix]
        out["score"][k] = [None if pd.isna(S[k].iloc[j]) else int(round(S[k].iloc[j])) for j in ix]
        out["age"][k] = [None if pd.isna(D[k].iloc[j]) else int(g[j].ordinal - D[k].iloc[j]) for j in ix]
        if k in res["segments"]:
            out["segment"][k] = [res["segments"][k].iloc[j] if not pd.isna(V[k].iloc[j]) else None for j in ix]
    for gid in R.GROUP_IDS:
        out["group_score"][gid] = [None if pd.isna(G[gid].iloc[j]) else int(round(G[gid].iloc[j])) for j in ix]
    return out


def now_json(res, built=None, fetched=None):
    st = res["store"]
    g = st.grid
    j = len(g) - 1
    groups, inds = meta()
    V, D, S, G = res["values"], res["dates"], res["scores"], res["groups"]
    tiles = []
    for i in R.INDICATORS:
        k = i["id"]
        t = {"id": k, "group": i["group"], "cls": i["cls"]}
        if i["cls"] == "L":
            t.update({"fifth": None, "flag": False, "data_month": None, "value": None, "score": None})  # site merges
        else:
            jj = j if not pd.isna(V[k].iloc[j]) or j == 0 else j - 1      # latest reading: this month, else last month
            v, s, dm = V[k].iloc[jj], S[k].iloc[jj], D[k].iloc[jj]
            sc = None if pd.isna(s) else int(round(s))
            t.update({"value": _r(v), "score": sc, "fifth": fifth(sc), "flag": sc is not None and sc >= 80,
                      "data_month": None if pd.isna(dm) else str(pd.Period(ordinal=int(dm), freq="M")),
                      "age": None if pd.isna(dm) else int(g[j].ordinal - dm)})
            t["stale"] = t["age"] is not None and t["age"] > stale_months(i)
            t["scorable"] = sc is not None
            if k in res["segments"] and not pd.isna(v):
                t["segment"] = res["segments"][k].iloc[jj]
            if k == "calendar":
                t["windows"] = calendar_windows(st.asof)
        tiles.append(t)
    gr = []
    for gm in groups:                      # group score from the tiles as shown (each tile's latest reading)
        sc = [t["score"] for t in tiles if t["group"] == gm["id"] and t.get("score") is not None and t["cls"] in ("A", "B")
              and t["id"] != "calendar"]
        gr.append(dict(gm, score=int(round(sum(sc) / len(sc))) if len(sc) >= 2 else None, n_scored=len(sc),
                       n_total=sum(1 for t in tiles if t["group"] == gm["id"])))
    return {"version": R.VERSION, "built": built or time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
            "asof": str(st.asof.date()), "month": str(g[j]), "fetched": fetched, "groups": gr, "tiles": tiles,
            "refresh": os.environ.get("MONITOR_REFRESH") or None,     # "weekly" only from the switched-on workflow
            "indicators": inds}


def stops():
    try:
        e = json.load(open(EPISODES, encoding="utf-8"))
        return [{"id": x["id"], "title": x["title"], "start": x["start"], "end": x["end"]} for x in e["episodes"]]
    except Exception:  # noqa: BLE001
        return []


def run(raw=os.path.join("cache", "macro", "raw"), out=OUT, asof=None, log=print):
    res = compute(raw, asof=asof)
    fetched = None
    for d in ("monitor", "research", ""):
        p = os.path.join(raw, d, "manifest.json")
        if os.path.exists(p):
            try:
                fetched = json.load(open(p)).get("fetched")
                break
            except Exception:  # noqa: BLE001
                pass
    os.makedirs(out, exist_ok=True)
    h = history_json(res, fetched=fetched)
    n = now_json(res, built=h["built"], fetched=fetched)
    with open(os.path.join(out, "board_history.json"), "w", encoding="utf-8") as f:
        json.dump(h, f, separators=(",", ":"))
    with open(os.path.join(out, "board_now.json"), "w", encoding="utf-8") as f:
        json.dump(n, f, separators=(",", ":"), indent=None)
    log("monitor: %d indicators, %d months %s..%s, as of %s, %d scored now" % (
        len(R.INDICATORS), len(h["months"]), h["months"][0], h["months"][-1], n["asof"],
        sum(1 for t in n["tiles"] if t.get("score") is not None)))
    return res
