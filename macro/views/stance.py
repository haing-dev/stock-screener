"""Sub-rule states and stances of the seventeen views and of E1 (MONITOR_PROTOCOL.md 3.4, 3.5, 3.12 items 1-8).

A sub-rule is read at t when every reading it needs is available at t (for a tail or look-back: at every month looked
back); otherwise it is unread and adds nothing. A view has a stance at a level in a month when at least one sub-rule
with tilts at that level is read; its stance on each item is then the sum of the tilts of the read sub-rules that are on,
cut to -2..+2 (0 for items without such a tilt). With no read sub-rule at that level the view has no stance.

Outputs (per view): {'subrules': {sid: [branch | 'off' | None(unread)]}, 'levels': {L: {'has': bool array,
'stance': int array (months x items of the level)}}} on the output months (the board's months, 1975-01 on). Nothing
here reads a return after t: V08a / V08b read the items' own total returns up to and including month t."""
import numpy as np
import pandas as pd

from . import dials as D
from . import registry as VR

FF_DP = 6          # FF differences are compared after rounding to 6 decimals (FEDFUNDS has 2 decimals; avoids 0.2499999)


def _ffdiff(R, k, j):
    a, b = R.ff(k), R.ff(j)
    if a is None or b is None:
        return None
    return round(a - b, FF_DP)


class Ctx:
    def __init__(self, R, returns=None):
        self.R = R
        self.dl = D.dials(R)
        self.ret = returns
        if returns is not None:
            r = returns.reindex(R.months)
            self._r = {c: r[c].values for c in r.columns}
        else:
            self._r = {}

    def rets(self, item, k0, k1):
        """Returns of months k0..k1 (positions) or None if any is missing."""
        if k0 < 0 or item not in self._r:
            return None
        x = self._r[item][k0:k1 + 1]
        if len(x) != k1 - k0 + 1 or np.isnan(x).any():
            return None
        return x


# ------------------------------------------------------------------ base conditions: (read, branch or None)
def _pair(c, s, k):
    x, hi, lo = s["args"]["x"], s["args"]["hi"], s["args"]["lo"]
    v = c.R.S_(x, k)
    if v is None:
        return False, None
    return True, ("high" if v >= hi else "low" if v <= lo else None)


def _growth_dir(c, s, k):
    d = c.dl["growth_dir"][k]
    return (d is not None), d


def _infl_dir(c, s, k):
    d = c.dl["infl_dir"][k]
    return (d is not None), d


def _clock(c, s, k):
    a, b = c.dl["growth_dir"][k], c.dl["infl_dir"][k]
    if a is None or b is None:
        return False, None
    return True, D.CLOCK[(a, b)]


def _cycle(c, s, k):
    a, b = c.dl["growth_level"][k], c.dl["growth_dir"][k]
    if a is None or b is None:
        return False, None
    return True, D.CYCLE[(a, b)]


def _r1(c, s, k):
    R = c.R
    o, d, f = R.val("oil_12m", k), R.val("dollar_12m", k), _ffdiff(R, k, k - 12)
    if o is None or d is None or f is None:
        return False, None
    return True, ("on" if (o > 0 and d > 0 and f > 0) else None)


def _r2(c, s, k):
    R = c.R
    f = _ffdiff(R, k, k - 12)
    if f is None:
        return False, None
    w = []
    cv = R.val("curve", k)
    if cv is not None:
        w.append(cv < 0)
    bs = R.val("baa_speed", k)
    if bs is not None:
        w.append(bs > 0)
    m, m24 = R.val("m2", k), R.val("m2", k - 24)
    if m is not None and m24 is not None:
        w.append(m < m24)
    if len(w) < 2:                       # 'at least two of the warnings that can be read': fewer than two -> unread
        return False, None
    return True, ("on" if (f >= 0.25 and sum(w) >= 2) else None)


def _r3(c, s, k):
    R = c.R
    f = _ffdiff(R, k - 3, k)            # FF 3 months earlier minus FF now
    b, tr = R.S_("baa", k), R.val("trend", k)
    if f is None or b is None or tr is None:
        return False, None
    return True, ("on" if (f >= 0.25 and b < 50 and tr > 0) else None)


def _r4(c, s, k):
    R = c.R
    cc, f = R.val("core_cpi", k), R.ff(k)
    if cc is None or f is None:
        return False, None
    return True, ("on" if (cc > 5.0 and f < cc) else None)


def _v06(c, s, k):
    R = c.R
    lb = s["args"]["lookback"]
    vals = [R.val("curve", j) for j in range(k - lb, k + 1)]
    sc = R.S_("curve", k)
    if any(v is None for v in vals) or sc is None:
        return False, None
    if any(v < 0 for v in vals):
        return True, "inverted"
    return True, ("steep" if sc <= 33 else None)


def _oil(c, s, k):
    R = c.R
    a, b = R.val("oil_curve", k), R.val("oil_12m", k)
    if a is None or b is None:
        return False, None
    return True, ("tight" if (a > 0 and b > 0) else "loose" if (a < 0 and b < 0) else None)


def _v11(c, s, k):
    R = c.R
    m, fg = R.S_("m2", k), R.val("fed_gate", k)
    if m is None or fg is None:
        return False, None
    return True, ("easy" if (m <= 33 and fg < 1.0) else "tight" if (m >= 67 and fg >= 1.0) else None)


def _v14_r1(c, s, k):
    v = c.R.val("realyield", k)
    if v is None:
        return False, None
    return True, ("on" if v < 0 else None)


def _v14_r2(c, s, k):
    R = c.R
    y, a, b = R.val("y10_12m", k), R.spx_(k), R.spx_(k - 12)
    if y is None or a is None or b is None:
        return False, None
    chg = 100.0 * (a / b - 1.0)
    return True, ("on" if (y >= 1.5 and chg >= -10.0 * y) else None)


def _v08a(c, s, k):
    n = s["args"]["n"]
    x = c.rets(s["args"]["item"], k - (n - 2), k)       # returns of months t-8..t give the 10 levels t-9..t
    if x is None:
        return False, None
    lv = np.concatenate([[1.0], np.cumprod(1.0 + x)])
    return True, ("above" if lv[-1] > lv.mean() else "below")


def _situation(c, s, k):
    v = c.R.state(s["args"]["sit"], k)
    if v is None:
        return False, None
    return True, ("on" if v == 1.0 else None)


BASE = {"pair": _pair, "growth_dir": _growth_dir, "infl_dir": _infl_dir, "clock": _clock, "cycle": _cycle,
        "v04_r1": _r1, "v04_r2": _r2, "v04_r3": _r3, "v04_r4": _r4, "v06": _v06, "v09_oil": _oil, "v11": _v11,
        "v14_r1": _v14_r1, "v14_r2": _v14_r2, "v08a_item": _v08a, "situation": _situation}


def subrule_path(c, s, out_pos):
    """States of one sub-rule at the output positions: branch name, 'off' (read, nothing on) or None (unread).
    Tails: read only if the base condition is read at t and at each of the `tail` months before; on if on at any."""
    base = BASE[s["kind"]]
    tail = s.get("tail", 0)
    cache = {}

    def b(k):
        if k not in cache:
            cache[k] = base(c, s, k) if k >= 0 else (False, None)
        return cache[k]

    out = []
    for k in out_pos:
        if tail:
            res = [b(j) for j in range(k - tail, k + 1)]
            if not all(r[0] for r in res):
                out.append(None)
                continue
            out.append("on" if any(r[1] for r in res) else "off")
        else:
            rd, br = b(k)
            out.append(None if not rd else (br if br is not None else "off"))
    return out


def v08b_path(c, s, out_pos):
    """V08b: per output month, (read, {item: tilt}) ranking the 11 sectors on their 6-month total return to t."""
    m, mn, top, bot = s["args"]["months"], s["args"]["min_items"], s["args"]["top"], s["args"]["bottom"]
    order = {it: j for j, it in enumerate(VR.LEVEL_B)}
    res = []
    for k in out_pos:
        have = []
        for it in VR.SECTORS:
            x = c.rets(it, k - (m - 1), k)
            if x is not None:
                have.append((it, float(np.prod(1.0 + x) - 1.0)))
        if len(have) < mn:
            res.append((False, {}))
            continue
        hi = sorted(have, key=lambda z: (-z[1], order[z[0]]))[:top]
        lo = sorted(have, key=lambda z: (z[1], order[z[0]]))[:bot]
        t = {it: 0 for it in VR.SECTORS}
        for it, _ in hi:
            t[it] = 1
        for it, _ in lo:
            t[it] = -1
        res.append((True, t))
    return res


def view_stances(c, view, out_pos):
    """-> {'subrules': {sid: states}, 'levels': {L: {'has': bool[n], 'stance': int[n, items]}}}"""
    n = len(out_pos)
    subs, lv_has, lv_st = {}, {}, {}
    for L in view["levels"]:
        lv_has[L] = np.zeros(n, bool)
        lv_st[L] = np.zeros((n, len(VR.LEVELS[L])), int)
    col = {L: {it: j for j, it in enumerate(VR.LEVELS[L])} for L in view["levels"]}
    for s in view["subrules"]:
        lvls = VR.subrule_levels(s) & set(view["levels"])
        if s["kind"] == "v08b":
            path = v08b_path(c, s, out_pos)
            subs[s["id"]] = ["ranked" if r else None for r, _ in path]
            for j, (rd, t) in enumerate(path):
                if rd:
                    lv_has["B"][j] = True
                    for it, v in t.items():
                        lv_st["B"][j, col["B"][it]] += v
            continue
        path = subrule_path(c, s, out_pos)
        subs[s["id"]] = path
        for j, st in enumerate(path):
            if st is None:
                continue
            for L in lvls:
                lv_has[L][j] = True
            if st != "off":
                for it, v in s["branches"][st]["tilts"].items():
                    L = VR.LEVEL_OF[it]
                    if L in col:
                        lv_st[L][j, col[L][it]] += v
    if view["id"] == "V08a":                 # CASH line: +1 when more than half of the other items with a stance are -1
        cj = col["A"]["CASH"]
        items = [s for s in view["subrules"]]
        for j in range(n):
            st = [subs[s["id"]][j] for s in items]
            nread = sum(1 for x in st if x is not None)
            nminus = sum(1 for x in st if x == "below")
            if nread and 2 * nminus > nread:
                lv_st["A"][j, cj] += 1
    for L in lv_st:
        lv_st[L] = np.clip(lv_st[L], -2, 2)
        lv_st[L][~lv_has[L]] = 0
    return {"subrules": subs, "levels": {L: {"has": lv_has[L], "stance": lv_st[L]} for L in lv_st}}


def all_views(R, returns, out_months=None):
    """Every view on the output months (default: the board's months from R.first_board). -> (months, {vid: result},
    dials on the output months)."""
    c = Ctx(R, returns)
    if out_months is None:
        out_months = R.months[R.months >= R.first_board]
    pos = [R.pos[p] for p in out_months]
    res = {v["id"]: view_stances(c, v, pos) for v in VR.VIEWS}
    dl = {k: [c.dl[k][p] for p in pos] for k in c.dl}
    return out_months, res, dl


def combine_equal(res, L, views=None):
    """E1 (3.5, 3.12 item 8): m_i = mean over views with a stance at L of stance / 2; +1 if m >= 0.2, -1 if m <= -0.2.
    Exact: with S = sum of stances and n views, m >= 0.2  <=>  5 S >= 2 n. -> (has, m, stance, n_views)."""
    views = views or [v for v in VR.VIEW_IDS if L in VR.BY_ID[v]["levels"]]
    first = res[views[0]]["levels"][L]
    n, k = first["stance"].shape
    S = np.zeros((n, k), int)
    cnt = np.zeros(n, int)
    for v in views:
        x = res[v]["levels"][L]
        S += np.where(x["has"][:, None], x["stance"], 0)
        cnt += x["has"].astype(int)
    has = cnt > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        m = np.where(has[:, None], S / (2.0 * np.maximum(cnt, 1))[:, None], np.nan)
    st = np.where(5 * S >= 2 * cnt[:, None], 1, np.where(5 * S <= -2 * cnt[:, None], -1, 0))
    st[~has] = 0
    return {"has": has, "m": m, "stance": st, "n_views": cnt}


def stance_frame(levels_entry, months, L):
    """Stance DataFrame (NaN rows = no stance) for the scoring code."""
    st = levels_entry["stance"].astype(float).copy()
    st[~levels_entry["has"]] = np.nan
    return pd.DataFrame(st, index=months, columns=VR.LEVELS[L])
