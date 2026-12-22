"""Event comparisons (events_v1.json), frozen choices at the origin (4.6 item 3) and trend readings (4.7). ONE code
path serves live resolution (4.6) and the past origins of the baselines (4.7): every function takes a Ctx (a store,
cut or not), an array I of origin positions on the NYSE calendar, and the frozen values F made by freeze().

Arrays: y = 1.0 (happened) / 0.0 (not) / NaN (cannot be computed); trend sign = +1 (up, zero included) / -1 / NaN.
A NaN trend sign at o is "no reading" (4.7 as clarified by 4.20 item 1): today's sign 'none', t = u, logged 'trend rate
fell back: no reading at o' (baselines.rates). Monthly counting months follow rule (a) of 4.6 item 1 alone at past
origins (4.20 item 2) and for the frozen m_h (4.20 item 3)."""
import datetime as dt

import numpy as np

from . import cal as C
from .data import MAXAGE, MONTHLY_LAG, counting_months, month_end, values_on
from .events import H_DAYS

EPS = 1e-9
ROTATION = ["SMH", "IGV", "VOX", "KBE", "KRE", "KIE", "ITB", "XRT", "IYT", "XLI", "ITA", "XLE", "XLU", "XLP", "XLV",
            "XBI", "XLB", "XME", "GDX", "IYR"]
MOVE_MARKETS = ["SPY", "TLT", "IEF", "GLD", "EFA", "DCOILWTICO", "HG_F", "DEXUSEU", "DEXJPUS", "DTWEXBGS"]
LEADERS = ["ITB", "IYT", "XRT"]
HORIZON_EVENTS_LEVEL = {   # "X(o+h) op X(o)" events: (series, op) with op 'gt' / 'lt'
    "C1_POLICY_LOWER": ("FEDTARGET", "lt"), "C1_Y10_UP": ("DGS10", "gt"), "C1_USD_DOWN": ("DTWEXBGS", "lt"),
    "C1_GOLD_UP": ("GLD", "gt"), "C1_COPPER_UP": ("HG_F", "gt"), "C2_EUR_UP": ("DEXUSEU", "gt"),
    "C2_YEN_UP": ("DEXJPUS", "lt"), "C2_FWD_INFL_UP": ("T5YIFR", "gt"), "C4_VIX_UP": ("VIXCLS", "gt"),
    "C4_FED_ASSETS_UP": ("WALCL", "gt"), "C4_SPX_UP_13W": ("GSPC", "gt"), "C5_WTI_UP": ("DCOILWTICO", "gt")}
TREND252 = {"C1_POLICY_LOWER": "FEDTARGET", "C1_Y10_UP": "DGS10", "C1_USD_DOWN": "DTWEXBGS", "C1_GOLD_UP": "GLD",
            "C1_COPPER_UP": "HG_F", "C2_Y10_UP25": "DGS10", "C2_EUR_UP": "DEXUSEU", "C2_FWD_INFL_UP": "T5YIFR",
            "C2_US_ALL_FALL": "GSPC", "C2_SPX_DOWN4": "GSPC", "C3_SPX_DOWN10": "GSPC", "C4_FALL3_IN_4W": "GSPC",
            "C4_FALL10_IN_13W": "GSPC", "C4_VIX_UP": "VIXCLS", "C4_UP_TO_EXPIRY": "GSPC",
            "C4_DOWN_AFTER_EXPIRY": "GSPC", "C4_SEASON_TO_JAN15": "GSPC", "C4_SEASON_FALL5": "GSPC",
            "C4_FED_ASSETS_UP": "WALCL", "C4_SPX_UP_13W": "GSPC", "C5_WTI_UP": "DCOILWTICO"}
TREND_GOES_ON = {"C5_WTI_TREND_GOES_ON": "DCOILWTICO", "C5_COPPER_TREND_GOES_ON": "HG_F"}
# C5_COCOA_UP and C5_COCOA_TREND_GOES_ON are void from the start (4.20 item 5, void.json): no rule for them here, and
# their series CC_F is refused by data.Data.
WINDOWS = {"to X", "X to X+5", "to J", "J to XM+1", "month M+3"}


def _sign(x):
    """+1 for x >= 0 (a zero reading counts as up), -1 below, NaN where x is NaN."""
    x = np.asarray(x, dtype=float)
    return np.where(np.isnan(x), np.nan, np.where(x >= 0, 1.0, -1.0))


def _b(cond, ok):
    """bool condition -> 1.0 / 0.0, NaN where not ok."""
    return np.where(ok, np.where(cond, 1.0, 0.0), np.nan)


class Ctx:
    """One store state: the NYSE calendar (^GSPC dates) and every series aligned to it."""

    def __init__(self, data):
        self.data = data
        self.days = data.gspc_days()
        self.cal = C.Calendar(self.days)
        self.ci = np.array([C.to_int(d) for d in self.days], dtype=np.int64)
        self.n = len(self.days)
        self._al, self._raw, self._mo = {}, {}, {}

    def raw(self, name):
        if name not in self._raw:
            self._raw[name] = self.data.daily(name)
        return self._raw[name]

    def maxage(self, name):
        return MAXAGE["weekly"] if self.data.freq(name) == "weekly" else MAXAGE["daily"]

    def al(self, name):
        """Values on every NYSE day of the calendar (value rule of 4.6 item 1)."""
        if name not in self._al:
            d, v = self.raw(name)
            self._al[name] = values_on(d, v, self.ci, self.maxage(name))
        return self._al[name]

    def on(self, name, qdays):
        d, v = self.raw(name)
        return values_on(d, v, qdays, self.maxage(name))

    def mo(self, name):
        if name not in self._mo:
            self._mo[name] = self.data.monthly(name)
        return self._mo[name]

    def at(self, name, J):
        """Aligned values at positions J (NaN where J is outside the calendar)."""
        a = self.al(name)
        J = np.asarray(J)
        ok = (J >= 0) & (J < self.n)
        out = np.full(J.shape, np.nan)
        out[ok] = a[J[ok]]
        return out

    def pos_of(self, d):
        return self.cal.pos.get(d)


# ------------------------------------------------------------------ helpers on positions
def _hz(hl):
    return H_DAYS[hl]


def _tr(ctx, name, J0, J1):
    return ctx.at(name, J1) / ctx.at(name, J0) - 1.0


def _q(mv, m):
    """q(m) = 100 x (CPILFENS(m) / CPILFENS(m - 12) - 1)."""
    if m is None or m < 0 or m not in mv or (m - 12) not in mv:
        return np.nan
    return 100.0 * (mv[m] / mv[m - 12] - 1.0)


def _g(mv, m):
    """g(m) = UNRATE_FR(m) - min(UNRATE_FR(m-12), ..., UNRATE_FR(m-1))."""
    if m is None or m < 0 or m not in mv or any((m - k) not in mv for k in range(1, 13)):
        return np.nan
    return mv[m] - min(mv[m - k] for k in range(1, 13))


def _corr(a, b):
    if len(a) < 3 or np.isnan(a).any() or np.isnan(b).any():
        return np.nan
    sa, sb = a.std(), b.std()
    if sa == 0 or sb == 0:
        return np.nan
    return float(np.mean((a - a.mean()) * (b - b.mean())) / (sa * sb))


def _daily_returns(ctx, name, j0, j1):
    """Simple daily returns between consecutive NYSE days over (j0, j1]."""
    v = ctx.at(name, np.arange(j0, j1 + 1))
    return v[1:] / v[:-1] - 1.0


def _week_points(ctx, j0, j1):
    """Positions: j0 and the last NYSE day of each calendar week (Monday-Sunday) after j0 up to j1 (j1 included)."""
    pts = [j0]
    for j in range(j0 + 1, j1 + 1):
        d = ctx.days[j] if j < ctx.n else None
        if d is None:
            return None
        nxt = ctx.days[j + 1] if j + 1 < ctx.n else None
        if j == j1 or nxt is None or nxt.isocalendar()[:2] != d.isocalendar()[:2]:
            pts.append(j)
    return pts


def _weekly_corr(ctx, j0, j1):
    if j0 < 0 or j1 >= ctx.n:
        return np.nan
    pts = _week_points(ctx, j0, j1)
    if pts is None:
        return np.nan
    a, b = ctx.at("SPY", np.array(pts)), ctx.at("IEF", np.array(pts))
    return _corr(a[1:] / a[:-1] - 1.0, b[1:] / b[:-1] - 1.0)


def _max_fall(v):
    """max over i < j of 1 - v[j]/v[i] on a window (NaN if any value missing)."""
    if np.isnan(v).any() or len(v) < 2:
        return np.nan
    run = np.maximum.accumulate(v)
    return float(np.max(1.0 - v / run))


# ------------------------------------------------------------------ frozen choices (4.6 item 3)
def _move_choice(ctx, i):
    """C3_MOVE_EXTENDS at position i: markets with 252 observations before o and a value BY THE VALUE RULE of 4.6 item
    1 on each of the 127 NYSE days to o (4.20 item 1: at live origins the Fed's H.10 rates, published a week late, cannot
    qualify; at past origins the store holds them, a limit stated in 4.17); -> (k, r, s, z) of the largest |z| (ties:
    list order), or None when fewer than 5 qualify."""
    if i < 126:
        return None
    o = ctx.ci[i]
    q = []
    for k, nm in enumerate(MOVE_MARKETS):
        d, _v = ctx.raw(nm)
        if int(np.sum(d < o)) < 252:
            continue
        v = ctx.at(nm, np.arange(i - 126, i + 1))
        if np.isnan(v).any():
            continue
        rets = v[1:] / v[:-1] - 1.0
        s = float(np.std(rets, ddof=1) * np.sqrt(126))
        if not s > 0:
            continue
        r = float(v[-1] / v[0] - 1.0)
        q.append((k, r, s, r / s))
    if len(q) < 5:
        return None
    best = max(q, key=lambda t: (abs(t[3]), -t[0]))
    return best


def _rotation_choice(ctx, i):
    """C4_ROTATION_REVERSES at position i: funds with 126 daily returns over (o-126, o]; >= 16 qualify; top 5 and
    bottom 5 by 126-day TR (ties: list order). -> (top, bottom) as lists of fund indices, or None."""
    if i < 126:
        return None
    tr = []
    for k, nm in enumerate(ROTATION):
        v = ctx.at(nm, np.arange(i - 126, i + 1))
        if np.isnan(v).any():
            continue
        tr.append((k, float(v[-1] / v[0] - 1.0)))
    if len(tr) < 16:
        return None
    top = [k for k, _ in sorted(tr, key=lambda t: (-t[1], t[0]))[:5]]
    bottom = [k for k, _ in sorted(tr, key=lambda t: (t[1], t[0]))[:5]]
    return top, bottom


def freeze(ctx, ev, I):
    """Frozen values for origins I (positions on ctx's calendar): dates of windows (int days), m_0 / m_h per horizon,
    the C3 / C4 choices, 'asked' per horizon label."""
    eid = ev["id"]
    I = np.asarray(I, dtype=np.int64)
    F = {"asked": {}, "I": I}
    odates = [ctx.days[i] for i in I]
    for hl in [str(h) for h in ev["horizons"]]:
        F["asked"][hl] = np.ones(len(I), dtype=bool)
    if eid in ("C4_SEASON_TO_JAN15", "C4_SEASON_FALL5"):
        s = np.array([C.in_season(o) for o in odates], dtype=bool)
        for hl in F["asked"]:
            F["asked"][hl] = s
    if eid in ("C4_UP_TO_EXPIRY", "C4_DOWN_AFTER_EXPIRY"):
        X = [C.expiry_after(ctx.cal, o) for o in odates]
        F["X"] = np.array([C.to_int(x) for x in X], dtype=np.int64)
        F["X5"] = np.array([C.to_int(_plus_any(ctx.cal, x, 5)) for x in X], dtype=np.int64)
    if eid in ("C4_SEASON_TO_JAN15", "C4_SEASON_FALL5"):
        J = [C.jan15_after(ctx.cal, o) for o in odates]
        XM = [C.march_expiry_after(ctx.cal, j) for j in J]
        F["J"] = np.array([C.to_int(j) for j in J], dtype=np.int64)
        F["XM1"] = np.array([C.to_int(ctx.cal.next_after(x)) for x in XM], dtype=np.int64)
    if eid in ("C1_CORE_CPI_UP", "C2_CORE_CPI_GE3", "C5_JOBLESS_GAP"):
        nm = "UNRATE_FR" if eid == "C5_JOBLESS_GAP" else "CPILFENS"
        lag = MONTHLY_LAG[nm]
        mv = ctx.mo(nm)
        F["m0"] = counting_months(mv, ctx.ci[I], lag)
        for hl in F["asked"]:
            ohd = np.array([C.to_int(_plus_any(ctx.cal, o, _hz(hl))) for o in odates], dtype=np.int64)
            mh = _counting_months_a(ohd, lag)
            F["mh_" + hl] = mh
            if eid != "C5_JOBLESS_GAP":                  # 4.6 item 5: not asked where m_h = m_0
                F["asked"][hl] = F["asked"][hl] & (mh != F["m0"])
    if eid == "C4_CURVE_M3_STEEPER":
        M = np.array([o.year * 12 + o.month - 1 for o in odates], dtype=np.int64)
        F["M"] = M
        F["end"] = np.array([C.to_int(month_end(int(m + 3)) + dt.timedelta(days=1)) for m in M], dtype=np.int64)
    if eid == "C3_MOVE_EXTENDS":
        ch = [_move_choice(ctx, i) for i in I]
        F["mk"] = np.array([c[0] if c else -1 for c in ch], dtype=np.int64)
        for j, key in ((1, "r"), (2, "s"), (3, "z")):
            F[key] = np.array([c[j] if c else np.nan for c in ch])
        for hl in F["asked"]:
            F["asked"][hl] = F["asked"][hl] & (F["mk"] >= 0)
    if eid == "C4_ROTATION_REVERSES":
        ch = [_rotation_choice(ctx, i) for i in I]
        F["top"] = [c[0] if c else None for c in ch]
        F["bottom"] = [c[1] if c else None for c in ch]
        for hl in F["asked"]:
            F["asked"][hl] = F["asked"][hl] & np.array([c is not None for c in ch], dtype=bool)
    tr = trend_at(ctx, ev, I, F)
    F["trend_sign"] = tr
    return F


def _plus_any(cal, o, k):
    return cal.plus(o, k)


def _counting_months_a(qdays, lag):
    """m_h by rule (a) alone (4.20 item 3: "m_h is frozen at the cycle by rule (a) of 4.6 item 1 applied to o+h as
    projected by the NYSE holiday rules (rule (b) cannot be known at o)"): the last month m with month_end(m) + lag <= q.
    The answer resolves when month m_h is in the file; still missing 8 weeks after the end day = 'not scorable'."""
    out = []
    for q in qdays:
        d = C.to_date(int(q)) - dt.timedelta(days=lag)
        m = d.year * 12 + d.month - 1                     # month of (q - lag)
        if month_end(m) > d:                              # month not over yet at q - lag
            m -= 1
        out.append(m)
    return np.array(out, dtype=np.int64)


# ------------------------------------------------------------------ trend readings (4.7; events_v1 trend_reading)
def trend_at(ctx, ev, I, F):
    eid = ev["id"]
    I = np.asarray(I, dtype=np.int64)
    if eid in TREND252:
        nm = TREND252[eid]
        return _sign(ctx.at(nm, I) - ctx.at(nm, I - 252))
    if eid in TREND_GOES_ON:
        nm = TREND_GOES_ON[eid]
        return _sign(ctx.at(nm, I) - ctx.at(nm, I - 63))
    if eid == "C1_SPY_GT_SHY":
        return _sign(_tr(ctx, "SPY", I - 252, I) - _tr(ctx, "SHY", I - 252, I))
    if eid == "C2_US_LAGS_EAFE":
        return _sign(_tr(ctx, "EFA", I - 252, I) - _tr(ctx, "SPY", I - 252, I))
    if eid == "C2_YEN_UP":
        return _sign(ctx.at("DEXJPUS", I - 252) - ctx.at("DEXJPUS", I))
    if eid == "C1_NETLIQ_UP":
        return _sign(_netliq(ctx, I) - _netliq(ctx, I - 252))
    if eid == "C3_CURVE_STEEPER":
        sp = lambda J: ctx.at("DGS10", J) - ctx.at("DGS2", J)   # noqa: E731
        return _sign(sp(I) - sp(I - 252))
    if eid == "C4_STOCKS_BONDS_FALL":
        return _sign(_tr(ctx, "SPY", I - 252, I))
    if eid == "C2_STOCK_BOND_CORR_W":
        return _sign(np.array([_weekly_corr(ctx, i - 63, i) for i in I]))
    if eid == "C3_STOCK_BOND_CORR_D":
        return _sign(np.array([_corr(_daily_returns(ctx, "SPY", i - 63, i), _daily_returns(ctx, "IEF", i - 63, i))
                               if i >= 63 else np.nan for i in I]))
    if eid == "C4_WIDER_4W":
        out = []
        for i in I:
            if i < 252:
                out.append(np.nan)
                continue
            g = np.log(ctx.at("GSPC", np.arange(i - 252, i + 1)))
            r = np.diff(g)
            out.append(np.nan if np.isnan(r).any() else np.std(r[-20:], ddof=1) - np.std(r, ddof=1))
        return _sign(np.array(out))
    if eid == "C1_LEADERS_DOWN":                                    # state reading: count at o >= 2 counts as up
        c = _leaders_count(ctx, I)
        return np.where(np.isnan(c), np.nan, np.where(c >= 2, 1.0, -1.0))
    if eid in ("C1_CORE_CPI_UP", "C2_CORE_CPI_GE3"):
        mv = ctx.mo("CPILFENS")
        m0 = F["m0"]
        if eid == "C1_CORE_CPI_UP":
            return _sign(np.array([_q(mv, int(m)) - _q(mv, int(m) - 12) for m in m0]))
        q0 = np.array([_q(mv, int(m)) for m in m0])
        return np.where(np.isnan(q0), np.nan, np.where(q0 >= 3.0 - EPS, 1.0, -1.0))
    if eid == "C5_JOBLESS_GAP":
        mv = ctx.mo("UNRATE_FR")
        g0 = np.array([_g(mv, int(m)) for m in F["m0"]])
        return np.where(np.isnan(g0), np.nan, np.where(g0 >= 0.5 - EPS, 1.0, -1.0))
    if eid == "C3_VIX_ABOVE25":
        v = ctx.at("VIXCLS", I)
        return np.where(np.isnan(v), np.nan, np.where(v > 25, 1.0, -1.0))
    if eid == "C3_MOVE_EXTENDS":
        out = []
        for n, i in enumerate(I):
            k = F["mk"][n]
            if k < 0:
                out.append(np.nan)
                continue
            nm = MOVE_MARKETS[k]
            out.append(F["r"][n] * (ctx.at(nm, np.array([i]))[0] - ctx.at(nm, np.array([i - 252]))[0]))
        return _sign(np.array(out))
    if eid == "C4_ROTATION_REVERSES":
        out = []
        for n, i in enumerate(I):
            t, b = F["top"][n], F["bottom"][n]
            if t is None:
                out.append(np.nan)
                continue
            mt = np.mean([_tr(ctx, ROTATION[k], np.array([i - 252]), np.array([i]))[0] for k in t])
            mb = np.mean([_tr(ctx, ROTATION[k], np.array([i - 252]), np.array([i]))[0] for k in b])
            out.append(mt - mb)
        return _sign(np.array(out))
    if eid == "C4_CURVE_M3_STEEPER":
        g10, g2 = ctx.mo("GS10"), ctx.mo("GS2")
        sp = lambda m: (g10[m] - g2[m]) if (m in g10 and m in g2) else np.nan   # noqa: E731
        return _sign(np.array([sp(int(m) - 1) - sp(int(m) - 13) for m in F["M"]]))
    raise KeyError("no trend reading for %s" % eid)


def no_reading_why(ctx, ev, F, i):
    """Why today's trend reading is missing at position i (4.20 item 1, recorded in frozen.json): the daily or weekly
    series the event reads that have no value by the value rule at o, with their last observation dated on or before o."""
    miss = []
    for nm in series_read(ev, F, 0):
        if ctx.data.freq(nm) == "monthly":
            continue
        if np.isnan(ctx.at(nm, np.array([i]))[0]):
            last = ctx.data.last_date(nm)
            miss.append("%s (last observation %s)" % (nm, last.isoformat() if last else "none"))
    if miss:
        return "no value by the value rule of 4.6 item 1 at o for " + ", ".join(miss)
    return "a value its look-back reads is missing by the value rule of 4.6 item 1"


def _netliq(ctx, J):
    """N(d) = WALCL(d) - WTREGEN(d) - 1000 x RRPONTSYD(d), millions of dollars."""
    return ctx.at("WALCL", J) - ctx.at("WTREGEN", J) - 1000.0 * ctx.at("RRPONTSYD", J)


def _leaders_count(ctx, J):
    """Count over ITB, IYT, XRT of close(j) <= 0.80 x max close over the 252 NYSE days ending at j. A fund counts only
    with a full look-back: a value on the window's first day and on j (check S5); else the count is NaN."""
    out = []
    for j in np.asarray(J):
        if j < 251 or j >= ctx.n:
            out.append(np.nan)
            continue
        c, bad = 0, False
        for nm in LEADERS:
            w = ctx.at(nm, np.arange(j - 251, j + 1))
            if np.isnan(w[-1]) or np.isnan(w[0]):
                bad = True
                break
            if w[-1] <= 0.80 * np.nanmax(w) + EPS * 0:
                c += 1
        out.append(np.nan if bad else c)
    return np.array(out, dtype=float)


# ------------------------------------------------------------------ end days and outcomes
def end_days(ctx, ev, hl, I, F):
    """End day of each origin's window (int day), -1 where it lies after the calendar's last date (not yet ended)."""
    I = np.asarray(I, dtype=np.int64)
    if hl in ("to X",):
        e = F["X"]
    elif hl == "X to X+5":
        e = F["X5"]
    elif hl == "to J":
        e = F["J"]
    elif hl == "J to XM+1":
        e = F["XM1"]
    elif hl == "month M+3":
        e = F["end"]
    else:
        j = I + _hz(hl)
        return np.where(j < ctx.n, ctx.ci[np.minimum(j, ctx.n - 1)], -1)
    last = ctx.ci[-1] if ctx.n else -1
    return np.where(e <= last, e, -1)


def outcome(ctx, ev, hl, I, F):
    """y per origin (1 / 0 / NaN). Uses only values dated on or before each window's end day, frozen values F, and
    X(o) as held by ctx (published later included)."""
    eid = ev["id"]
    I = np.asarray(I, dtype=np.int64)
    if hl in WINDOWS:
        return _outcome_window(ctx, eid, hl, I, F)
    h = _hz(hl)
    J = I + h
    if eid in HORIZON_EVENTS_LEVEL:
        nm, op = HORIZON_EVENTS_LEVEL[eid]
        a, b = ctx.at(nm, J), ctx.at(nm, I)
        ok = ~np.isnan(a) & ~np.isnan(b)
        return _b(a > b if op == "gt" else a < b, ok)
    if eid == "C1_SPY_GT_SHY":
        a, b = _tr(ctx, "SPY", I, J), _tr(ctx, "SHY", I, J)
        return _b(a > b, ~np.isnan(a) & ~np.isnan(b))
    if eid == "C2_US_LAGS_EAFE":
        a, b = _tr(ctx, "SPY", I, J), _tr(ctx, "EFA", I, J)
        return _b(a < b, ~np.isnan(a) & ~np.isnan(b))
    if eid == "C1_NETLIQ_UP":
        a, b = _netliq(ctx, J), _netliq(ctx, I)
        return _b(a > b, ~np.isnan(a) & ~np.isnan(b))
    if eid == "C1_LEADERS_DOWN":
        c = _leaders_count(ctx, J)
        return _b(c >= 2, ~np.isnan(c))
    if eid in ("C1_CORE_CPI_UP", "C2_CORE_CPI_GE3"):
        mv = ctx.mo("CPILFENS")
        qh = np.array([_q(mv, int(m)) for m in F["mh_" + hl]])
        if eid == "C2_CORE_CPI_GE3":
            return _b(qh >= 3.0 - EPS, ~np.isnan(qh))
        q0 = np.array([_q(mv, int(m)) for m in F["m0"]])
        return _b(qh > q0, ~np.isnan(qh) & ~np.isnan(q0))
    if eid == "C5_JOBLESS_GAP":
        mv = ctx.mo("UNRATE_FR")
        gh = np.array([_g(mv, int(m)) for m in F["mh_" + hl]])
        return _b(gh >= 0.5 - EPS, ~np.isnan(gh))
    if eid == "C2_Y10_UP25":
        d = ctx.at("DGS10", J) - ctx.at("DGS10", I)
        return _b(np.round(d, 6) >= 0.25 - EPS, ~np.isnan(d))
    if eid == "C2_STOCK_BOND_CORR_W":
        c = np.array([_weekly_corr(ctx, i, i + h) for i in I])
        return _b(c > 0, ~np.isnan(c))
    if eid == "C2_US_ALL_FALL":
        a = ctx.at("DGS10", J) > ctx.at("DGS10", I)
        b = ctx.at("DTWEXBGS", J) < ctx.at("DTWEXBGS", I)
        c = ctx.at("GSPC", J) < ctx.at("GSPC", I)
        ok = ~np.isnan(ctx.at("DGS10", J) + ctx.at("DGS10", I) + ctx.at("DTWEXBGS", J) + ctx.at("DTWEXBGS", I) +
                       ctx.at("GSPC", J) + ctx.at("GSPC", I))
        return _b(a & b & c, ok)
    if eid in ("C2_SPX_DOWN4", "C3_SPX_DOWN10"):
        r = _tr(ctx, "GSPC", I, J)
        return _b(r <= -0.04 + EPS if eid == "C2_SPX_DOWN4" else r < -0.10, ~np.isnan(r))
    if eid == "C3_CURVE_STEEPER":
        a = ctx.at("DGS10", J) - ctx.at("DGS2", J)
        b = ctx.at("DGS10", I) - ctx.at("DGS2", I)
        return _b(a > b, ~np.isnan(a) & ~np.isnan(b))
    if eid == "C3_STOCK_BOND_CORR_D":
        c = np.array([_corr(_daily_returns(ctx, "SPY", i, i + h), _daily_returns(ctx, "IEF", i, i + h))
                      if i + h < ctx.n else np.nan for i in I])
        return _b(c > 0, ~np.isnan(c))
    if eid == "C3_VIX_ABOVE25":
        out = []
        for i in I:
            v = ctx.at("VIXCLS", np.arange(i + 1, i + h + 1))
            out.append(np.nan if (i + h >= ctx.n or np.isnan(v).all()) else float(np.nanmax(v) > 25))
        return np.array(out)
    if eid == "C3_MOVE_EXTENDS":
        out = []
        for n, i in enumerate(I):
            k = F["mk"][n]
            if k < 0:
                out.append(np.nan)
                continue
            nm = MOVE_MARKETS[k]
            a, b = ctx.at(nm, np.array([i + h]))[0], ctx.at(nm, np.array([i]))[0]
            if np.isnan(a) or np.isnan(b):
                out.append(np.nan)
                continue
            mv = a / b - 1.0
            out.append(float(np.sign(mv) == np.sign(F["r"][n]) and abs(mv) >= 0.5 * F["s"][n] - EPS))
        return np.array(out)
    if eid in ("C4_FALL3_IN_4W", "C4_FALL10_IN_13W"):
        thr = 0.03 if eid == "C4_FALL3_IN_4W" else 0.10
        out = []
        for i in I:
            if i + h >= ctx.n:
                out.append(np.nan)
                continue
            f = _max_fall(ctx.at("GSPC", np.arange(i, i + h + 1)))
            out.append(np.nan if np.isnan(f) else float(f > thr))
        return np.array(out)
    if eid == "C4_WIDER_4W":
        out = []
        for i in I:
            if i < 20 or i + 20 >= ctx.n:
                out.append(np.nan)
                continue
            r = np.diff(np.log(ctx.at("GSPC", np.arange(i - 20, i + 21))))
            out.append(np.nan if np.isnan(r).any() else float(np.std(r[20:], ddof=1) > np.std(r[:20], ddof=1)))
        return np.array(out)
    if eid == "C4_ROTATION_REVERSES":
        out = []
        for n, i in enumerate(I):
            t, b = F["top"][n], F["bottom"][n]
            if t is None or i + h >= ctx.n:
                out.append(np.nan)
                continue
            rt = [_tr(ctx, ROTATION[k], np.array([i]), np.array([i + h]))[0] for k in t]
            rb = [_tr(ctx, ROTATION[k], np.array([i]), np.array([i + h]))[0] for k in b]
            out.append(np.nan if np.isnan(rt + rb).any() else float(np.mean(rt) < np.mean(rb)))
        return np.array(out)
    if eid == "C4_STOCKS_BONDS_FALL":
        a, b = _tr(ctx, "SPY", I, J), _tr(ctx, "TLT", I, J)
        return _b((a < 0) & (b < 0), ~np.isnan(a) & ~np.isnan(b))
    if eid in TREND_GOES_ON:
        nm = TREND_GOES_ON[eid]
        x1, x0, xm = ctx.at(nm, J), ctx.at(nm, I), ctx.at(nm, I - 63)
        a, b = x1 - x0, x0 - xm
        ok = ~np.isnan(a) & ~np.isnan(b)
        return _b((a != 0) & (b != 0) & (np.sign(a) == np.sign(b)), ok)
    raise KeyError("no outcome rule for %s at %s" % (eid, hl))


def _outcome_window(ctx, eid, hl, I, F):
    o = ctx.ci[I]
    G = lambda q: ctx.on("GSPC", q)   # noqa: E731
    if eid == "C4_UP_TO_EXPIRY":
        a, b = G(F["X"]), G(o)
        return _b(a > b, ~np.isnan(a) & ~np.isnan(b))
    if eid == "C4_DOWN_AFTER_EXPIRY":
        a, b = G(F["X5"]), G(F["X"])
        return _b(a < b, ~np.isnan(a) & ~np.isnan(b))
    if eid == "C4_SEASON_TO_JAN15":
        a, b = G(F["J"]), G(o)
        return _b(a > b, ~np.isnan(a) & ~np.isnan(b))
    if eid == "C4_SEASON_FALL5":
        out = []
        for n in range(len(I)):
            j, e = F["J"][n], F["XM1"][n]
            pj = np.searchsorted(ctx.ci, j, side="right")
            pe = np.searchsorted(ctx.ci, e, side="right")
            gj = G(np.array([j]))[0]
            v = ctx.at("GSPC", np.arange(pj, pe))
            if np.isnan(gj) or not len(v) or e > ctx.ci[-1] or np.isnan(v).any():
                out.append(np.nan)
                continue
            out.append(float(np.min(v) <= 0.95 * gj + EPS))
        return np.array(out)
    if eid == "C4_CURVE_M3_STEEPER":
        g10, g2 = ctx.mo("GS10"), ctx.mo("GS2")
        sp = lambda m: (g10[m] - g2[m]) if (m in g10 and m in g2) else np.nan   # noqa: E731
        a = np.array([sp(int(m) + 3) for m in F["M"]])
        b = np.array([sp(int(m)) for m in F["M"]])
        return _b(a > b, ~np.isnan(a) & ~np.isnan(b))
    raise KeyError("no window rule for %s %s" % (eid, hl))


def series_read(ev, F, n):
    """The series origin n's answer reads (for the 'resolves when every series holds the end day' rule)."""
    eid = ev["id"]
    if eid == "C3_MOVE_EXTENDS":
        k = F["mk"][n]
        return [MOVE_MARKETS[k]] if k >= 0 else []
    if eid == "C4_ROTATION_REVERSES":
        t, b = F["top"][n], F["bottom"][n]
        return [ROTATION[k] for k in (t or []) + (b or [])]
    return list(ev["series"])


def ready(ctx, ev, hl, n, F, end_day):
    """True when every series origin n's answer reads holds an observation dated on or after the end day (monthly:
    the counting month(s) are in the file)."""
    eid = ev["id"]
    if eid in ("C1_CORE_CPI_UP", "C2_CORE_CPI_GE3"):
        return int(F["mh_" + hl][n]) in ctx.mo("CPILFENS")
    if eid == "C5_JOBLESS_GAP":
        return int(F["mh_" + hl][n]) in ctx.mo("UNRATE_FR")
    if eid == "C4_CURVE_M3_STEEPER":
        m = int(F["M"][n]) + 3
        return m in ctx.mo("GS10") and m in ctx.mo("GS2")
    for nm in series_read(ev, F, n):
        if nm == "FEDTARGET":
            last = ctx.data.last_date(nm)
        else:
            last = ctx.data.last_date(nm)
        if last is None or C.to_int(last) < end_day:
            return False
    return True
