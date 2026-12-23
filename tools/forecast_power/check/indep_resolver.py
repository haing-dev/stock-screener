"""Independent code check of MONITOR_PROTOCOL part 4 (CHECK_PART4_CODE.md, 2026-12-22): an INDEPENDENT resolver of the
42 scored events of events_v1.json, written from the event text (not from macro/forecasts/resolve.py), run on an
INVENTED store and compared with the code at many origins. Also: trend readings, and the usual / trend rates of 4.7
at one origin recomputed by plain loops. INVENTED DATA ONLY (seeded random walks); no real series is read.

    python3 tools/forecast_power/check/indep_resolver.py [--quick]
"""
import csv
import datetime as dt
import math
import os
import random
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)

# ------------------------------------------------------------------ invented store (own generator)
HOL = {(1, 1), (7, 4), (12, 25)}


def weekdays(a, b):
    out, d = [], a
    while d <= b:
        if d.weekday() < 5 and (d.month, d.day) not in HOL and not (d.month == 11 and 22 <= d.day <= 28 and d.weekday() == 3):
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def w(path, rows):
    with open(path, "w", newline="") as f:
        c = csv.writer(f)
        c.writerow(["date", "value"])
        for d, v in rows:
            c.writerow([d.isoformat(), "%.6f" % v])


def make_store(root, seed=11, start=dt.date(1987, 1, 2), end=dt.date(2014, 12, 31)):
    R = random.Random(seed)
    mon, fc = os.path.join(root, "monitor"), os.path.join(root, "forecast")
    os.makedirs(mon), os.makedirs(fc)
    ds = weekdays(start, end)

    def walk(lv, vol, drift=0.0, mult=True):
        x, out = lv, []
        for _ in ds:
            x = x * math.exp(R.gauss(drift, vol)) if mult else max(0.05, x + R.gauss(drift, vol))
            out.append(x)
        return out

    w(os.path.join(mon, "D__GSPC.csv"), zip(ds, walk(300, 0.012, 0.0003)))
    prices = ["SPY", "SHY", "IEF", "TLT", "GLD", "EFA", "XLB", "XLE", "XLI", "XLP", "XLU", "XLV", "KBE", "ITB", "IYT",
              "XRT", "SMH", "IGV", "VOX", "KRE", "KIE", "ITA", "XBI", "XME", "GDX", "IYR", "HG_F", "CC_F"]
    for k, nm in enumerate(prices):
        v = walk(40, 0.012 + 0.002 * (k % 5), 0.0002)
        st = {"ITB": 2600, "XRT": 2700, "KRE": 2650, "GDX": 3000, "SHY": 900}.get(nm, 0)   # late starts
        w(os.path.join(fc, "D_%s.csv" % nm), list(zip(ds, v))[st:])
    for nm, lv, vol, store in (("DGS10", 6.0, 0.04, mon), ("DGS2", 5.0, 0.05, fc), ("DCOILWTICO", 20.0, 0.4, fc),
                               ("DEXUSEU", 1.1, 0.006, fc), ("DEXJPUS", 120.0, 0.6, fc), ("T5YIFR", 2.4, 0.02, fc),
                               ("VIXCLS", 20.0, 0.9, mon), ("DTWEXBGS", 100.0, 0.3, mon), ("RRPONTSYD", 50.0, 3.0, mon)):
        v = walk(lv, vol, 0.0, mult=False)
        if nm == "VIXCLS":
            v = [min(80, max(9, x)) for x in v]
        rows = []
        for k, (d, x) in enumerate(zip(ds, v)):
            if R.random() < 0.02:          # FRED holidays / missing days
                continue
            if nm in ("DEXUSEU", "DTWEXBGS") and k % 997 < 6:   # 6-day publication gaps: value rule bites
                continue
            rows.append((d, round(x, 4) if nm in ("DGS10", "DGS2") else x))
        w(os.path.join(store, nm + ".csv"), rows)
    lv, old, up, d = 6.0, [], [], start
    while d <= end:
        if R.random() < 0.006:
            lv = max(0.25, lv + R.choice([-0.25, 0.25, -0.5]))
        (old if d < dt.date(2008, 12, 16) else up).append((d, lv))
        d += dt.timedelta(days=1)
    w(os.path.join(fc, "DFEDTAR.csv"), old)
    w(os.path.join(fc, "DFEDTARU.csv"), up)
    wed = [start + dt.timedelta(days=k) for k in range((end - start).days + 1)]
    wed = [x for x in wed if x.weekday() == 2]
    for nm, lv in (("WALCL", 9e5), ("WTREGEN", 3e4)):
        x, rows = lv, []
        for d in wed:
            x *= math.exp(R.gauss(0.0004, 0.01))
            rows.append((d, x))
        w(os.path.join(mon, nm + ".csv"), rows)
    months = []
    y, m = 1980, 1
    while (y, m) <= (end.year, end.month):
        months.append(dt.date(y, m, 1))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    c, u, rows_c, rows_u = 100.0, 5.0, [], []
    for mo in months[:-1]:
        c *= math.exp(R.gauss(0.0024, 0.0022))
        u = min(11, max(3, u + R.gauss(0, 0.18)))
        rows_c.append((mo, c))
        rows_u.append((mo, round(u, 1)))
    w(os.path.join(mon, "CPILFENS.csv"), rows_c)
    w(os.path.join(mon, "UNRATE_FR.csv"), rows_u)
    for nm, lv in (("GS10", 7.0), ("GS2", 6.0), ("FEDFUNDS", 6.0), ("TB3MS", 5.0)):
        x, rows = lv, []
        for mo in months[:-1]:
            x = max(0.05, x + R.gauss(0, 0.2))
            rows.append((mo, x))
        w(os.path.join(mon, nm + ".csv"), rows)
    return mon, fc


# ------------------------------------------------------------------ independent reader and rules
class Store:
    def __init__(self, mon, fc, cut=None):
        self.mon, self.fc, self.cut = mon, fc, cut
        self.cache = {}
        self.cal = [d for d, _ in self.raw("GSPC")]
        self.idx = {d: k for k, d in enumerate(self.cal)}

    def _read(self, path):
        out = {}
        if not os.path.exists(path):
            return []
        with open(path) as f:
            r = csv.reader(f)
            next(r)
            for row in r:
                d = dt.date.fromisoformat(row[0])
                if self.cut is None or d <= self.cut:
                    out[d] = float(row[1])
        return sorted(out.items())

    def raw(self, nm):
        if nm in self.cache:
            return self.cache[nm]
        if nm == "GSPC":
            r = self._read(os.path.join(self.mon, "D__GSPC.csv"))
        elif nm == "FEDTARGET":
            a = [x for x in self._read(os.path.join(self.fc, "DFEDTAR.csv")) if x[0] < dt.date(2008, 12, 16)]
            b = [x for x in self._read(os.path.join(self.fc, "DFEDTARU.csv")) if x[0] >= dt.date(2008, 12, 16)]
            r = a + b
        else:
            p = None
            for cand in (os.path.join(self.mon, nm + ".csv"), os.path.join(self.fc, nm + ".csv"),
                         os.path.join(self.fc, "D_%s.csv" % nm)):
                if os.path.exists(cand):
                    p = cand
                    break
            r = self._read(p) if p else []
        self.cache[nm] = r
        return r

    def v(self, nm, d):
        """value rule: last obs on or before d, at most 5 (weekly 8) calendar days old, else None"""
        import bisect
        age = 8 if nm in ("WALCL", "WTREGEN") else 5
        key = ("_d", nm)
        if key not in self.cache:
            r = self.raw(nm)
            self.cache[key] = ([a for a, _ in r], [b for _, b in r])
        ds, xs = self.cache[key]
        k = bisect.bisect_right(ds, d) - 1
        if k < 0 or (d - ds[k]).days > age:
            return None
        return xs[k]

    def vk(self, nm, k):
        if k < 0 or k >= len(self.cal):
            return None
        key = (nm, k)
        m = self.cache.setdefault("_vk", {})
        if key not in m:
            m[key] = self.v(nm, self.cal[k])
        return m[key]

    def months(self, nm):
        return {(d.year, d.month): x for d, x in self.raw(nm)}


def mend(ym):
    y, m = ym
    return (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))


def madd(ym, k):
    n = ym[0] * 12 + ym[1] - 1 + k
    return (n // 12, n % 12 + 1)


def m_count(ms, d, lag):
    c = [m for m in ms if mend(m) + dt.timedelta(days=lag) <= d]
    return max(c) if c else None


def m_rule_a(d, lag):
    """latest month whose last day + lag <= d (rule (a) only, month need not be in the store)"""
    m = (d.year, d.month)
    while mend(m) + dt.timedelta(days=lag) > d:
        m = madd(m, -1)
    return m


def sgn(x):
    return None if x is None else (1 if x >= 0 else -1)


def tr(S, nm, k0, k1):
    a, b = S.vk(nm, k0), S.vk(nm, k1)
    return None if a is None or b is None else b / a - 1


def sd(xs):
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def pearson(a, b):
    if len(a) < 3 or any(x is None for x in a + b):
        return None
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((x - mb) ** 2 for x in b))
    if sa == 0 or sb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def rets(S, nm, k0, k1):
    out = []
    for k in range(k0 + 1, k1 + 1):
        a, b = S.vk(nm, k - 1), S.vk(nm, k)
        out.append(None if a is None or b is None else b / a - 1)
    return out


def third_fri(y, m):
    d = dt.date(y, m, 15)
    while d.weekday() != 4:
        d += dt.timedelta(days=1)
    return d


def nyse_on_or_before(S, d):
    while d not in S.idx:
        d -= dt.timedelta(days=1)
    return d


def X_of(S, o):
    y, m = o.year, o.month
    while third_fri(y, m) <= o:
        y, m = madd((y, m), 1)
    return nyse_on_or_before(S, third_fri(y, m))


def J_of(S, o):
    y = o.year if o < dt.date(o.year, 1, 15) else o.year + 1
    return nyse_on_or_before(S, dt.date(y, 1, 15))


def XM1_of(S, J):
    y = J.year if J < third_fri(J.year, 3) else J.year + 1
    xm = nyse_on_or_before(S, third_fri(y, 3))
    return S.cal[S.idx[xm] + 1]


ROT = ["SMH", "IGV", "VOX", "KBE", "KRE", "KIE", "ITB", "XRT", "IYT", "XLI", "ITA", "XLE", "XLU", "XLP", "XLV", "XBI",
       "XLB", "XME", "GDX", "IYR"]
MOVE = ["SPY", "TLT", "IEF", "GLD", "EFA", "DCOILWTICO", "HG_F", "DEXUSEU", "DEXJPUS", "DTWEXBGS"]


def move_choice(S, i):
    o = S.cal[i]
    q = []
    for k, nm in enumerate(MOVE):
        import bisect
        if bisect.bisect_left([d for d, _ in S.raw(nm)], o) < 252 or i < 126:
            continue
        vals = [S.vk(nm, j) for j in range(i - 126, i + 1)]
        if any(x is None for x in vals):
            continue
        rr = [vals[j] / vals[j - 1] - 1 for j in range(1, len(vals))]
        s = sd(rr) * math.sqrt(126)
        if not s > 0:
            continue
        r = vals[-1] / vals[0] - 1
        q.append((k, r, s, r / s))
    if len(q) < 5:
        return None
    best = q[0]
    for x in q[1:]:
        if abs(x[3]) > abs(best[3]):
            best = x
    return best


def rot_choice(S, i):
    if i < 126:
        return None
    t = []
    for k, nm in enumerate(ROT):
        vals = [S.vk(nm, j) for j in range(i - 126, i + 1)]
        if any(x is None for x in vals):
            continue
        t.append((k, vals[-1] / vals[0] - 1))
    if len(t) < 16:
        return None
    top = [k for k, _ in sorted(t, key=lambda x: (-x[1], x[0]))[:5]]
    bot = [k for k, _ in sorted(t, key=lambda x: (x[1], x[0]))[:5]]
    return top, bot


def leaders(S, k):
    if k < 251:
        return None
    c = 0
    for nm in ("ITB", "IYT", "XRT"):
        w_ = [S.vk(nm, j) for j in range(k - 251, k + 1)]
        if w_[-1] is None or w_[0] is None:   # S5 (1.1.0): full look-back required
            return None
        if w_[-1] <= 0.8 * max(x for x in w_ if x is not None):
            c += 1
    return c


def q_of(ms, m):
    if m is None or m not in ms or madd(m, -12) not in ms:
        return None
    return 100 * (ms[m] / ms[madd(m, -12)] - 1)


def g_of(ms, m):
    if m is None or m not in ms or any(madd(m, -k) not in ms for k in range(1, 13)):
        return None
    return ms[m] - min(ms[madd(m, -k)] for k in range(1, 13))


def week_pts(S, i, j):
    pts = [i]
    for k in range(i + 1, j + 1):
        d = S.cal[k]
        nxt = S.cal[k + 1] if k + 1 < len(S.cal) else None
        if k == j or nxt is None or nxt.isocalendar()[:2] != d.isocalendar()[:2]:
            pts.append(k)
    return pts


def resolve(S, eid, hl, i):
    """-> (y or None, trend sign or None, asked bool). One origin, the store S (full: 'published later')."""
    H = {"4": 20, "13": 63, "52": 252}
    o = S.cal[i]
    asked = True
    LEVEL = {"C1_POLICY_LOWER": ("FEDTARGET", -1), "C1_Y10_UP": ("DGS10", 1), "C1_USD_DOWN": ("DTWEXBGS", -1),
             "C1_GOLD_UP": ("GLD", 1), "C1_COPPER_UP": ("HG_F", 1), "C2_EUR_UP": ("DEXUSEU", 1),
             "C2_YEN_UP": ("DEXJPUS", -1), "C2_FWD_INFL_UP": ("T5YIFR", 1), "C4_VIX_UP": ("VIXCLS", 1),
             "C4_FED_ASSETS_UP": ("WALCL", 1), "C4_SPX_UP_13W": ("GSPC", 1), "C5_WTI_UP": ("DCOILWTICO", 1),
             "C5_COCOA_UP": ("CC_F", 1)}
    tsgn = None
    y = None

    def d252(nm):
        a, b = S.vk(nm, i), S.vk(nm, i - 252)
        return None if a is None or b is None else sgn(a - b)

    if hl in H:
        j = i + H[hl]
        if j >= len(S.cal):
            return "open", None, True
    if eid in LEVEL:
        nm, way = LEVEL[eid]
        a, b = S.vk(nm, j), S.vk(nm, i)
        y = None if a is None or b is None else int((a - b) * way > 0)
        tsgn = d252(nm) if eid != "C2_YEN_UP" else (None if S.vk(nm, i) is None or S.vk(nm, i - 252) is None
                                                     else sgn(S.vk(nm, i - 252) - S.vk(nm, i)))
    elif eid == "C1_SPY_GT_SHY":
        a, b = tr(S, "SPY", i, j), tr(S, "SHY", i, j)
        y = None if a is None or b is None else int(a > b)
        a2, b2 = tr(S, "SPY", i - 252, i), tr(S, "SHY", i - 252, i)
        tsgn = None if a2 is None or b2 is None else sgn(a2 - b2)
    elif eid == "C1_NETLIQ_UP":
        def N(k):
            x = [S.vk(n, k) for n in ("WALCL", "WTREGEN", "RRPONTSYD")]
            return None if None in x else x[0] - x[1] - 1000 * x[2]
        a, b, c = N(j), N(i), N(i - 252)
        y = None if a is None or b is None else int(a > b)
        tsgn = None if b is None or c is None else sgn(b - c)
    elif eid == "C1_LEADERS_DOWN":
        c = leaders(S, j)
        y = None if c is None else int(c >= 2)
        c0 = leaders(S, i)
        tsgn = None if c0 is None else (1 if c0 >= 2 else -1)
    elif eid in ("C1_CORE_CPI_UP", "C2_CORE_CPI_GE3", "C5_JOBLESS_GAP"):
        nm, lag = ("UNRATE_FR", 7) if eid == "C5_JOBLESS_GAP" else ("CPILFENS", 15)
        ms = S.months(nm)
        m0 = m_count(ms, o, lag)
        mh = m_rule_a(S.cal[j], lag)
        if eid != "C5_JOBLESS_GAP" and mh == m0:
            asked = False
        if eid == "C1_CORE_CPI_UP":
            a, b = q_of(ms, mh), q_of(ms, m0)
            y = None if a is None or b is None else int(a > b)
            q12 = q_of(ms, madd(m0, -12)) if m0 else None
            tsgn = None if b is None or q12 is None else sgn(b - q12)
        elif eid == "C2_CORE_CPI_GE3":
            a = q_of(ms, mh)
            y = None if a is None else int(a >= 3.0 - 1e-12)
            b = q_of(ms, m0)
            tsgn = None if b is None else (1 if b >= 3.0 - 1e-12 else -1)
        else:
            a = g_of(ms, mh)
            y = None if a is None else int(a >= 0.5 - 1e-12)
            b = g_of(ms, m0)
            tsgn = None if b is None else (1 if b >= 0.5 - 1e-12 else -1)
    elif eid == "C2_Y10_UP25":
        a, b = S.vk("DGS10", j), S.vk("DGS10", i)
        y = None if a is None or b is None else int(round(a - b, 6) >= 0.25)
        tsgn = d252("DGS10")
    elif eid in ("C2_STOCK_BOND_CORR_W",):
        def wc(k0, k1):
            if k0 < 0:
                return None
            p = week_pts(S, k0, k1)
            a = [S.vk("SPY", k) for k in p]
            b = [S.vk("IEF", k) for k in p]
            if None in a or None in b:
                return None
            return pearson([a[k] / a[k - 1] - 1 for k in range(1, len(a))], [b[k] / b[k - 1] - 1 for k in range(1, len(b))])
        c = wc(i, j)
        y = None if c is None else int(c > 0)
        c0 = wc(i - 63, i)
        tsgn = sgn(c0)
    elif eid == "C3_STOCK_BOND_CORR_D":
        c = pearson(rets(S, "SPY", i, j), rets(S, "IEF", i, j))
        y = None if c is None else int(c > 0)
        tsgn = sgn(pearson(rets(S, "SPY", i - 63, i), rets(S, "IEF", i - 63, i))) if i >= 63 else None
    elif eid == "C2_US_ALL_FALL":
        x = [S.vk(n, k) for n in ("DGS10", "DTWEXBGS", "GSPC") for k in (j, i)]
        y = None if None in x else int(x[0] > x[1] and x[2] < x[3] and x[4] < x[5])
        tsgn = d252("GSPC")
    elif eid in ("C2_SPX_DOWN4", "C3_SPX_DOWN10"):
        r = tr(S, "GSPC", i, j)
        y = None if r is None else int(r <= -0.04 + 1e-12 if eid == "C2_SPX_DOWN4" else r < -0.10)
        tsgn = d252("GSPC")
    elif eid == "C2_US_LAGS_EAFE":
        a, b = tr(S, "SPY", i, j), tr(S, "EFA", i, j)
        y = None if a is None or b is None else int(a < b)
        a2, b2 = tr(S, "EFA", i - 252, i), tr(S, "SPY", i - 252, i)
        tsgn = None if a2 is None or b2 is None else sgn(a2 - b2)
    elif eid == "C3_CURVE_STEEPER":
        def sp(k):
            a, b = S.vk("DGS10", k), S.vk("DGS2", k)
            return None if a is None or b is None else a - b
        a, b, c = sp(j), sp(i), sp(i - 252)
        y = None if a is None or b is None else int(a > b)
        tsgn = None if b is None or c is None else sgn(b - c)
    elif eid == "C3_VIX_ABOVE25":
        vals = [S.vk("VIXCLS", k) for k in range(i + 1, j + 1)]
        vals = [x for x in vals if x is not None]
        y = None if not vals else int(max(vals) > 25)
        v0 = S.vk("VIXCLS", i)
        tsgn = None if v0 is None else (1 if v0 > 25 else -1)
    elif eid == "C3_MOVE_EXTENDS":
        ch = move_choice(S, i)
        if ch is None:
            return None, None, False
        k, r, s, z = ch
        nm = MOVE[k]
        a, b = S.vk(nm, j), S.vk(nm, i)
        if a is None or b is None:
            y = None
        else:
            mv = a / b - 1
            y = int((mv > 0) - (mv < 0) == (r > 0) - (r < 0) and abs(mv) >= 0.5 * s - 1e-9)
        c = S.vk(nm, i - 252)
        tsgn = None if c is None else sgn(r * (b - c))
    elif eid in ("C4_FALL3_IN_4W", "C4_FALL10_IN_13W"):
        g = [S.vk("GSPC", k) for k in range(i, j + 1)]
        best = 0.0
        for a in range(len(g)):
            for b in range(a + 1, len(g)):
                best = max(best, 1 - g[b] / g[a])
        y = int(best > (0.03 if eid == "C4_FALL3_IN_4W" else 0.10))
        tsgn = d252("GSPC")
    elif eid == "C4_WIDER_4W":
        lg = [math.log(S.vk("GSPC", k)) for k in range(i - 20, j + 1)]
        r = [lg[k] - lg[k - 1] for k in range(1, len(lg))]
        y = int(sd(r[20:]) > sd(r[:20]))
        if i >= 252:
            lg2 = [math.log(S.vk("GSPC", k)) for k in range(i - 252, i + 1)]
            r2 = [lg2[k] - lg2[k - 1] for k in range(1, len(lg2))]
            tsgn = sgn(sd(r2[-20:]) - sd(r2))
    elif eid in ("C4_UP_TO_EXPIRY", "C4_DOWN_AFTER_EXPIRY"):
        X = X_of(S, o)
        kx = S.idx[X]
        if kx + 5 >= len(S.cal):
            return "open", None, True
        if eid == "C4_UP_TO_EXPIRY":
            y = int(S.vk("GSPC", kx) > S.vk("GSPC", i))
        else:
            y = int(S.vk("GSPC", kx + 5) < S.vk("GSPC", kx))
        tsgn = d252("GSPC")
    elif eid in ("C4_SEASON_TO_JAN15", "C4_SEASON_FALL5"):
        asked = o.month >= 10 or (o.month == 1 and o.day <= 14)
        if dt.date(o.year if o < dt.date(o.year, 1, 15) else o.year + 1, 1, 15) > S.cal[-1]:
            return "open", None, asked
        Jd = J_of(S, o)
        if eid == "C4_SEASON_FALL5":
            try:
                xm1 = XM1_of(S, Jd)
            except (KeyError, IndexError):
                return "open", None, asked
            if xm1 > S.cal[-1]:
                return "open", None, asked
        kj = S.idx[Jd]
        if eid == "C4_SEASON_TO_JAN15":
            y = int(S.vk("GSPC", kj) > S.vk("GSPC", i))
        else:
            ke = S.idx[xm1]
            y = int(min(S.vk("GSPC", k) for k in range(kj + 1, ke + 1)) <= 0.95 * S.vk("GSPC", kj) + 1e-12)
        tsgn = d252("GSPC")
    elif eid == "C4_ROTATION_REVERSES":
        ch = rot_choice(S, i)
        if ch is None:
            return None, None, False
        top, bot = ch
        a = [tr(S, ROT[k], i, j) for k in top]
        b = [tr(S, ROT[k], i, j) for k in bot]
        y = None if None in a + b else int(sum(a) / 5 < sum(b) / 5)
        a2 = [tr(S, ROT[k], i - 252, i) for k in top]
        b2 = [tr(S, ROT[k], i - 252, i) for k in bot]
        tsgn = None if None in a2 + b2 else sgn(sum(a2) / 5 - sum(b2) / 5)
    elif eid == "C4_STOCKS_BONDS_FALL":
        a, b = tr(S, "SPY", i, j), tr(S, "TLT", i, j)
        y = None if a is None or b is None else int(a < 0 and b < 0)
        tsgn = sgn(tr(S, "SPY", i - 252, i))
    elif eid == "C4_CURVE_M3_STEEPER":
        g10, g2 = S.months("GS10"), S.months("GS2")
        M = (o.year, o.month)

        def sp(m):
            return g10[m] - g2[m] if m in g10 and m in g2 else None
        if mend(madd(M, 3)) + dt.timedelta(days=1) > S.cal[-1]:
            return "open", None, True
        a, b = sp(madd(M, 3)), sp(M)
        y = None if a is None or b is None else int(a > b)
        c1, c2 = sp(madd(M, -1)), sp(madd(M, -13))
        tsgn = None if c1 is None or c2 is None else sgn(c1 - c2)
    elif eid in ("C5_WTI_TREND_GOES_ON", "C5_COPPER_TREND_GOES_ON", "C5_COCOA_TREND_GOES_ON"):
        nm = {"C5_WTI_TREND_GOES_ON": "DCOILWTICO", "C5_COPPER_TREND_GOES_ON": "HG_F", "C5_COCOA_TREND_GOES_ON": "CC_F"}[eid]
        x1, x0, xm = S.vk(nm, j), S.vk(nm, i), S.vk(nm, i - 63)
        if None in (x1, x0, xm):
            y = None
        else:
            a, b = x1 - x0, x0 - xm
            y = int(a != 0 and b != 0 and (a > 0) == (b > 0))
        tsgn = None if x0 is None or xm is None else sgn(x0 - xm)
    else:
        raise KeyError(eid)
    return y, tsgn, asked


def code_outcome(ctx, ev, hl, i):
    import numpy as np
    from macro.forecasts import resolve as RS
    F = RS.freeze(ctx, ev, np.array([i]))
    asked = bool(F["asked"][hl][0])
    e = int(RS.end_days(ctx, ev, hl, np.array([i]), F)[0])
    if e < 0:
        return "open", None, asked
    y = RS.outcome(ctx, ev, hl, np.array([i]), F)[0]
    t = F["trend_sign"][0]
    return (None if y != y else int(y)), (None if t != t else int(t)), asked


def main(quick=False):
    import numpy as np
    from macro.forecasts import baselines as BL, data as D, events as E, resolve as RS
    ev_all, _sha = E.load()
    tmp = tempfile.mkdtemp(prefix="indep_")
    mon, fc = make_store(tmp)
    S = Store(mon, fc)
    ctx = RS.Ctx(D.Data(mon, fc, D.series_map(ev_all)))
    assert [d for d in ctx.days] == S.cal
    origins = list(range(300, len(S.cal) - 300, 13 if quick else 5))
    # plus every origin in October-January of three years (seasonal events)
    origins += [k for k, d in enumerate(S.cal) if d.year in (1996, 2003, 2009) and (d.month >= 10 or d.month == 1)]
    origins = sorted(set(origins))
    mism, tot, per = 0, 0, {}
    for ev in E.effective(ev_all)["events"] if hasattr(E, "effective") else ev_all["events"]:
        n_ev = bad_ev = 0
        for hl in [str(h) for h in ev["horizons"]]:
            for i in origins:
                a = resolve(S, ev["id"], hl, i)
                b = code_outcome(ctx, ev, hl, i)
                if a[0] == "open" and b[0] == "open":
                    continue
                n_ev += 1
                # asked flags compared always; outcome and trend compared where asked
                same = (a[2] == b[2]) and (not a[2] or (a[0] == b[0] and a[1] == b[1]))
                if not same:
                    bad_ev += 1
                    if bad_ev <= 3:
                        print("  MISMATCH %s %s %s mine=%s code=%s" % (ev["id"], hl, S.cal[i], a, b))
        per[ev["id"]] = (n_ev, bad_ev)
        tot += n_ev
        mism += bad_ev
    for k, (n, b) in per.items():
        print("%-26s %6d compared  %4d differ" % (k, n, b))
    print("TOTAL %d compared, %d differ" % (tot, mism))

    # ---- baselines at one origin, by plain loops (4.7)
    bad_b = 0
    for o in (S.cal[len(S.cal) - 40], next(d for d in S.cal if d >= dt.date(1996, 3, 1))):
      Sc = Store(mon, fc, cut=o)
      ctx_o = RS.Ctx(D.Data(mon, fc, D.series_map(ev_all), cut=o))
      io = len(Sc.cal) - 1
      for eid in ("C1_Y10_UP", "C2_SPX_DOWN4", "C1_CORE_CPI_UP", "C3_VIX_ABOVE25", "C4_UP_TO_EXPIRY", "C1_LEADERS_DOWN",
                  "C5_WTI_TREND_GOES_ON", "C4_SEASON_TO_JAN15"):
          ev = next(e for e in ev_all["events"] if e["id"] == eid)
          _y, today, _a = resolve(Sc, eid, str(ev["horizons"][0]), io) if str(ev["horizons"][0]) in ("4", "13", "52") \
              else (None, None, None)
          F = RS.freeze(ctx_o, ev, np.array([ctx_o.n - 1]))
          today_code = F["trend_sign"][0]
          rr = BL.rates(ctx_o, ev, today_code)
          for hl in [str(h) for h in ev["horizons"]]:
              ys, sg = [], []
              for s in range(len(Sc.cal)):
                  if Sc.cal[s] < dt.date(1990, 1, 2):
                      continue
                  y, t, asked = resolve(Sc, eid, hl, s)
                  if y == "open" or not asked or y is None or t is None:
                      continue
                  ys.append(y)
                  sg.append(t)
              n = len(ys)
              u = sum(ys) / n if n else None
              tc = None if today_code != today_code else int(today_code)
              grp = [y for y, t in zip(ys, sg) if t == tc]
              t_rate = (sum(grp) / len(grp)) if len(grp) >= 500 else u
              r = rr[hl]
              ok = r["usual_n"] == n and (u is None or abs(r["usual_rate"] - u) < 1e-12) and r["trend_n"] == len(grp) \
                  and (t_rate is None or abs(r["trend_rate"] - t_rate) < 1e-12) and r["no_baseline"] == (n < 1260)
              bad_b += not ok
              print("baseline %-22s %-10s n %5d/%5d u %.4f/%.4f tn %5d/%5d t %s/%s %s" % (
                  eid, hl, n, r["usual_n"], u or -1, r["usual_rate"] or -1, len(grp), r["trend_n"],
                  None if t_rate is None else round(t_rate, 4), None if r["trend_rate"] is None else round(r["trend_rate"], 4),
                  "OK" if ok else "DIFFER"))
    print("BASELINES differ: %d" % bad_b)
    return mism, bad_b


if __name__ == "__main__":
    m, b = main(quick="--quick" in sys.argv)
    print("INDEPENDENT RESOLVER: %s" % ("AGREES" if m == 0 and b == 0 else "DIFFERS"))
