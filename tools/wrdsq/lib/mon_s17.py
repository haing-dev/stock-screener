"""Monitor situation S17 "Borrowed-money boom in one sector" - runs ON WRDS Cloud, prints statistics only
(docs/research/monitor/MONITOR_PROTOCOL.md part 2, section 2.15; registered 2026-12-07 before any outcome).

Jobs: mon_s17_pull_v1 -> pull(sql, save, load, out, budget=7800)   (data sets mon_s17_* in ~/wrdsq/data)
      mon_s17_v1      -> report(load, out)
      mon_s17_port_v1 -> portfolio(load, out)   (only if S17 is selected at step 6 of 2.1)
Public inputs (free data: French 49 industries, industry weights and BE/ME, Siccodes49, the board's S01 leg-1 score,
baseline asset returns, first-trading-day returns (2.22 M2), and for the port job the menu returns, the move table and
the other selected situations' states) are in mon_s17_inputs.py, written by tools/wrdsq/build_mon_s17_inputs.py from
the files the history-test runner writes (macro/monitor/situations/runner.py). WRDS policy: no company, industry-month
or date-level row is printed.
This module re-implements the monitor engine rules (it cannot import the repo on WRDS); tests/monitor_situations_smoke.py
checks it against macro/monitor/situations on synthetic data."""
import base64
import bisect
import gzip
import io
import math
import time

import numpy as np
import pandas as pd

VERSION = "mon_s17-1.1.0"     # monitor-1.1.1 (MONITOR_PROTOCOL 2.22): k = 1 move test, exact bound, S1-S12
ON, OFF = 65.0, 55.0
MIN_N, LAST_N = 120, 240
H = 12
DESIGN = ("1975-01", "2010-12")
SEED = 20261207
CARRY = 12                      # a firm's latest fiscal year counts for at most 12 months after it became available
LAG = 6                         # annual Compustat value usable from fiscal year end + 6 months
MIN_FIRMS = 5
FIN5 = ("Banks", "Insur", "RlEst", "Fin", "Other")
COM = "securitytype = 'EQTY' and securitysubtype = 'COM' and sharetype = 'NS' and primaryexch in ('N','A','Q')"


# ================================================================ inputs
def _csv(blob):
    return pd.read_csv(io.BytesIO(gzip.decompress(base64.b64decode(blob))))


def inputs(mod=None):
    """Decode the public inputs. IND_W row t = industry weights for a state read at month-end t (2.22 S11);
    FIRST_DAY / MENU_FIRST row t1 = the return of the first trading day after month-end t1 - 1 (2.22 M2)."""
    if mod is None:
        import mon_s17_inputs as mod  # noqa: E402  (written by build_mon_s17_inputs.py)
    I = mod
    out = {"ff49": I.FF49, "meta": I.META, "spec": getattr(I, "SPEC", None)}
    for k in ("IND_RET", "IND_W", "IND_BEME", "MONTHLY", "FIRST_DAY", "STATES", "MENU", "MENU_FIRST"):
        blob = getattr(I, k, None)
        if blob:
            d = _csv(blob)
            key = d.columns[0]
            d[key] = pd.PeriodIndex(d[key].astype(str), freq="Y" if k == "IND_BEME" else "M")
            out[k.lower()] = d.set_index(key)
    return out


def sic_map(ff49):
    """ff49 = [[short name, [[lo, hi], ...]], ...] -> function sic -> short name or None."""
    rows = sorted((lo, hi, name) for name, rr in ff49 for lo, hi in rr)
    los = [r[0] for r in rows]

    def f(s):
        if s is None or s != s:
            return None
        s = int(s)
        i = bisect.bisect_right(los, s) - 1
        while i >= 0:
            lo, hi, name = rows[i]
            if lo <= s <= hi:
                return name
            if hi < s - 10000:
                break
            i -= 1
        return None
    return f


# ================================================================ rank rule and states (same rules as the monitor)
def rank_series(x, d=1, window="all", min_n=MIN_N, last_n=LAST_N):
    vals = (x * d).values
    out = np.full(len(vals), np.nan)
    srt, seq = [], []
    for i, v in enumerate(vals):
        if v != v:
            continue
        bisect.insort(srt, v)
        seq.append(v)
        n = len(srt)
        if n < min_n:
            continue
        lo, hi = bisect.bisect_left(srt, v), bisect.bisect_right(srt, v)
        p = 100.0 * (lo + 0.5 * (hi - lo)) / n
        if window == "two":
            last = np.asarray(seq[-last_n:])
            p = (p + 100.0 * ((last < v).sum() + 0.5 * (last == v).sum()) / len(last)) / 2
        out[i] = p
    return pd.Series(out, index=x.index)


def leg(cols):
    X = pd.concat(cols, axis=1)
    return X.mean(axis=1).where(X.notna().sum(axis=1) >= X.shape[1] / 2.0)


def state_path(legs):
    M = pd.concat(legs, axis=1).values
    out = np.full(len(M), np.nan)
    on = False
    for t in range(len(M)):
        r = M[t]
        if np.isnan(r).any():
            on = False
            continue
        if not on and (r >= ON).all():
            on = True
        elif on and (r < OFF).any():
            on = False
        out[t] = 1.0 if on else 0.0
    return pd.Series(out, index=legs[0].index)


def counted_on(path):
    """Counted switch-on periods (first scorable month ON = left-censored; re-triggers within H not counted)."""
    v, idx = path.values, path.index
    nn = np.where(~np.isnan(v))[0]
    if not len(nn):
        return []
    first = nn[0]
    out, last, prev_on = [], None, False
    for t in range(len(v)):
        on = v[t] == 1.0
        if on and not prev_on and t != first:
            if last is None or (idx[t] - last).n > H:
                out.append(idx[t])
                last = idx[t]
        elif on and not prev_on and t == first:
            last = None
        prev_on = on
    return out


# ================================================================ target, lines, hits
def window_stat(lr):
    v = lr.values
    W = np.full(len(v), np.nan)
    lead = {}
    for m in range(len(v) - H):
        seg = v[m + 1:m + 1 + H]
        if np.isnan(seg).any():
            continue
        c = np.expm1(np.cumsum(seg))
        W[m] = c.min()
        lead[m] = c
    return pd.Series(W, index=lr.index), lead


def lines(W):
    v = W.values
    out = np.full(len(v), np.nan)
    done = []
    for m in range(len(v)):
        j = m - H
        if j >= 0 and v[j] == v[j]:
            bisect.insort(done, v[j])
        if len(done) >= MIN_N:
            out[m] = np.percentile(done, 25)
    return pd.Series(out, index=W.index)


# ================================================================ industry legs from firm-years
def firm_panel(fy, months, carry=CARRY, lag=LAG, back=1):
    """fy: DataFrame gvkey, period (fiscal year-end Period M), fyear, ind, capx, debt. -> monthly sums per industry of
    current and prior-year capx and debt over firms with both years (long format)."""
    f = fy.sort_values(["gvkey", "fyear"]).copy()
    prev = f[["gvkey", "fyear", "capx", "debt"]].copy()
    prev["fyear"] += back                      # prior year (annual: 1 back; quarterly running id: 4 back)
    f = f.merge(prev.rename(columns={"capx": "capx_p", "debt": "debt_p"}), on=["gvkey", "fyear"], how="left")
    f["avail"] = f["period"] + lag
    f = f.sort_values(["gvkey", "avail"])
    f["next"] = f.groupby("gvkey")["avail"].shift(-1)
    rows = []
    m0, m1 = months[0], months[-1]
    for r in f.itertuples(index=False):
        end = r.avail + (carry - 1)
        if r.next == r.next and r.next is not None:
            end = min(end, r.next - 1)
        a, b = max(r.avail, m0), min(end, m1)
        if a > b:
            continue
        rows.append((r.ind, a.ordinal, b.ordinal, r.capx, r.capx_p, r.debt, r.debt_p))
    out = {}
    for ind, a, b, c, cp, d, dp in rows:
        for o in range(a, b + 1):
            k = (ind, o)
            s = out.setdefault(k, [0.0, 0.0, 0, 0.0, 0.0, 0])
            if c == c and cp == cp and cp > 0:
                s[0] += c
                s[1] += cp
                s[2] += 1
            if d == d and dp == dp and dp > 0:
                s[3] += d
                s[4] += dp
                s[5] += 1
    return out


def growth_frames(agg, inds, months):
    cg = pd.DataFrame(np.nan, index=months, columns=inds)
    dg = pd.DataFrame(np.nan, index=months, columns=inds)
    pos = {p.ordinal: p for p in months}
    for (ind, o), s in agg.items():
        if ind not in cg.columns or o not in pos:
            continue
        p = pos[o]
        if s[2] >= MIN_FIRMS and s[1] > 0:
            cg.at[p, ind] = (s[0] / s[1] - 1) * 100
        if s[5] >= MIN_FIRMS and s[4] > 0:
            dg.at[p, ind] = (s[3] / s[4] - 1) * 100
    return cg, dg


def build(I, cg, dg):
    """Scores, legs, states (with / without) and targets per industry. I = inputs() (or a synthetic stand-in)."""
    ret, mon = I["ind_ret"], I["monthly"]
    months = cg.index
    mkt = mon["mkt"].reindex(months)
    credit = mon["credit_leg"].reindex(months)
    beme = I.get("ind_beme")
    res = {}
    for ind in cg.columns:
        r = ret[ind].reindex(months) if ind in ret.columns else pd.Series(np.nan, index=months)
        rel12 = (np.expm1(np.log1p(r).rolling(12, min_periods=12).sum())
                 - np.expm1(np.log1p(mkt).rolling(12, min_periods=12).sum())) * 100
        if beme is not None and ind in beme.columns:
            yearly = beme[ind]
            ptb = pd.Series(np.nan, index=months)
            for y, v in yearly.items():
                if v == v and v > 0:
                    a = pd.Period("%d-07" % y.year, "M")
                    ptb[(ptb.index >= a) & (ptb.index <= a + 11)] = 1.0 / v
        else:
            ptb = pd.Series(np.nan, index=months)
        s_c, s_d = rank_series(cg[ind]), rank_series(dg[ind])
        s_r, s_p = rank_series(rel12), rank_series(ptb, window="two")
        l3w, l3o = leg([s_r, s_p]), leg([s_r])
        path_w = state_path([leg([s_c]), leg([s_d]), l3w, credit])
        path_o = state_path([leg([s_c]), leg([s_d]), l3o, credit])
        lr = np.log1p(r) - np.log1p(mkt)
        W, lead = window_stat(lr)
        L = lines(W)
        hit = (W <= L).astype(float).where(W.notna() & L.notna())
        res[ind] = {"with": path_w, "without": path_o, "W": W, "L": L, "hit": hit, "lead": lead,
                    "scores": {"capex_g": s_c, "debt_g": s_d}}
    return res


# ================================================================ statistics
def in_half(p, half):
    return pd.Period(half[0], "M") <= p <= pd.Period(half[1], "M")


def pooled(res, version, half, inds=None, paths=None):
    """Counted episodes over industries: switch-on in the half, window complete inside it AND a line at the switch-on
    month (one definition everywhere, 2.22 S2)."""
    end = pd.Period(half[1], "M")
    inds = inds or list(res)
    eps, el_hits = [], []
    for ind in inds:
        x = res[ind]
        path = paths[ind] if paths is not None else x[version]
        for p in counted_on(path):
            if not in_half(p, half) or p + H > end:
                continue
            hv = x["hit"].get(p, np.nan)
            if hv != hv:
                continue
            lt = None
            if hv == 1:
                pos = x["W"].index.get_loc(p)
                c = x["lead"].get(pos)
                if c is not None:
                    k = np.where(c <= x["L"][p])[0]
                    lt = int(k[0]) + 1 if len(k) else None
            eps.append((ind, p, float(hv), lt))
        for p, s in path.items():
            if in_half(p, half) and s == s and p + H <= end:
                hv = x["hit"].get(p, np.nan)
                if hv == hv:
                    el_hits.append(hv)
    u = float(np.mean(el_hits)) if el_hits else float("nan")
    return eps, u, len(el_hits)


def boot_years(eps, u, n=10000, seed=SEED):
    if not eps:
        return float("nan"), float("nan")
    yrs = sorted({e[1].year for e in eps})
    sums = np.array([sum(e[2] for e in eps if e[1].year == y) for y in yrs])
    cnts = np.array([sum(1 for e in eps if e[1].year == y) for y in yrs], float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(yrs), size=(n, len(yrs)))
    d = sums[pick].sum(axis=1) / cnts[pick].sum(axis=1) - u
    return float(np.percentile(d, 5)), float(np.percentile(d, 95))


def placebo(res, version, half, d_act, u, inds=None):
    """One common circular shift of all industries' paths; offsets without a counted episode are dropped from the
    numerator and the denominator (2.22 S3). -> (p, offsets used); NaN if none ('placebo not computable')."""
    inds = inds or list(res)
    months = [p for p in res[inds[0]][version].index if in_half(p, half)]
    N = len(months)
    offs = list(range(H + 12, N - H - 12 + 1))
    if not offs or d_act != d_act:
        return float("nan"), 0
    mats = {i: res[i][version].reindex(months).values for i in inds}
    ge, used = 0, 0
    for o in offs:
        paths = {i: pd.Series(np.roll(mats[i], o), index=pd.PeriodIndex(months, freq="M")) for i in inds}
        eps, _, _ = pooled(res, version, half, inds, paths)
        if not eps:
            continue
        used += 1
        if np.mean([e[2] for e in eps]) - u >= d_act - 1e-12:
            ge += 1
    return ((1 + ge) / (1 + used) if used else float("nan")), used


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1.0 - p) ** (n - i) for i in range(int(k) + 1))


def cp_upper(k, n, alpha=0.05):
    """Exact one-sided 95% Clopper-Pearson upper bound (2.22 M4); same function as engine.cp_upper."""
    if n <= 0:
        return float("nan")
    if k >= n:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) >= alpha:
            lo = mid
        else:
            hi = mid
    return lo


def label(n, k, u, ci, p_holm=float("nan")):
    """2.8 with 2.22 M4 (S17 form): 'shown not to work' needs >= 10 counted episodes, the year-cluster bootstrap upper
    end of D below +0.10 AND the exact bound condition; 'shown' wins (2.21); strict < 0.05 (G10)."""
    lo, hi = ci
    if n < 5:
        return "too few cases"
    if p_holm == p_holm and p_holm < 0.05 and lo == lo and lo > 0:
        return "shown"
    if n >= 10 and hi == hi and hi < 0.10 and u == u and cp_upper(k, n) - u < 0.10:
        return "shown not to work"
    return "undecided (before Holm)" if p_holm != p_holm else "undecided"


def half_stats(res, version, half, inds=None, with_placebo=True):
    eps, u, n_el = pooled(res, version, half, inds)
    n = len(eps)
    k = int(sum(e[2] for e in eps))
    rate = k / n if n else float("nan")
    d = rate - u if n else float("nan")
    lo, hi = boot_years(eps, u)
    p, n_off = placebo(res, version, half, d, u, inds) if (with_placebo and n) else (float("nan"), 0)
    leads = [e[3] for e in eps if e[3] is not None]
    return {"episodes": n, "hits": k, "hit_rate": rate, "usual": u, "eligible": n_el,
            "D": d, "ci": (lo, hi), "placebo_p": p, "offsets": n_off,
            "cp_upper": cp_upper(k, n) if n else float("nan"),
            "lead": (float(np.median(leads)), min(leads), max(leads)) if leads else None,
            "by_decade": dict(sorted({(e[1].year // 10) * 10: sum(1 for x in eps if (x[1].year // 10) * 10 == (e[1].year // 10) * 10)
                                      for e in eps}.items())),
            "by_industry": dict(sorted({e[0]: sum(1 for x in eps if x[0] == e[0]) for e in eps}.items())),
            "label_before_holm": label(n, k, u, (lo, hi))}


# ================================================================ the move test (2.12, 2.13; one trading day late, 2.22 M2)
def era_cost(p):
    return 0.0030 if p.year <= 1989 else 0.0015 if p.year <= 2002 else 0.0005


def sharpe(x):
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(12)) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def paired_sr_test(rb, rc, n=10000, block=12, seed=SEED):
    j = pd.concat([rb, rc], axis=1).dropna()
    if len(j) < 24:
        return {"dsr": float("nan"), "p": 1.0, "ci90": (float("nan"), float("nan")), "n": len(j)}
    b, c = j.iloc[:, 0].values, j.iloc[:, 1].values
    d = sharpe(c) - sharpe(b)
    if np.max(np.abs(b - c)) < 1e-12:
        return {"dsr": 0.0, "p": 1.0, "ci90": (0.0, 0.0), "n": len(j), "identical": True}
    rng = np.random.default_rng(seed)
    T = len(j)
    idx = np.empty((n, T), dtype=np.int64)
    idx[:, 0] = rng.integers(T, size=n)
    jump = rng.random((n, T)) < 1.0 / block
    fresh = rng.integers(T, size=(n, T))
    for t in range(1, T):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % T)
    sr = lambda X: X.mean(axis=1) / X.std(axis=1, ddof=1) * np.sqrt(12)
    ds = sr(c[idx]) - sr(b[idx])
    p = float((np.sum(ds - d >= d) + 1) / (n + 1))
    return {"dsr": float(d), "p": p, "ci90": (float(d - np.percentile(ds - d, 95)), float(d - np.percentile(ds - d, 5))),
            "n": T}


def move_series(res, I, version="with", delay=1):
    """Per month t1: share of the US stock market in the industries ON at month-end t (= t1 - delay; delay 1 for k = 1
    and k = 0, 2 for the one-month delay), and the return in t1 of 'US stocks without those industries' (French weights
    for a state read at t, input row t; 2.22 S11), monthly and on the first trading day of t1 (2.22 M2).
    -> (share indexed by the signal month t, ex monthly by t1, ex first day by t1)."""
    mon, w, ret = I["monthly"], I["ind_w"], I["ind_ret"]
    fd = I.get("first_day")
    months = mon.index
    share = pd.Series(0.0, index=months)
    ex = pd.Series(np.nan, index=months)
    exf = pd.Series(np.nan, index=months)
    for j in range(delay, len(months)):
        t, t1 = months[j - delay], months[j]
        on = [i for i in res if res[i][version].get(t, np.nan) == 1.0 and i in w.columns]
        s = float(np.nansum([w.at[t, i] for i in on])) if on and t in w.index else 0.0
        share[t] = s
        if s <= 0 or s >= 1:
            ex[t1] = mon.at[t1, "us_stocks"]
            exf[t1] = fd.at[t1, "us_stocks"] if (fd is not None and t1 in fd.index) else np.nan
            continue
        mf = mon.at[t1, "mkt"]
        rr = [ret.at[t1, i] for i in on] if t1 in ret.index else []
        if any(x != x for x in rr) or len(rr) != len(on):
            ex[t1] = np.nan
        else:
            num = mf - sum(w.at[t, i] * x for i, x in zip(on, rr))
            ex[t1] = mon.at[t1, "us_stocks"] + (num / (1 - s) - mf)
        if fd is not None and t1 in fd.index:
            ff = [fd.at[t1, i] if i in fd.columns else np.nan for i in on]
            mfd, ufd = fd.at[t1, "mkt"], fd.at[t1, "us_stocks"]
            if not any(x != x for x in ff + [mfd, ufd]):
                exf[t1] = ufd + ((mfd - sum(w.at[t, i] * x for i, x in zip(on, ff))) / (1 - s) - mfd)
    return share, ex, exf


def move_portfolio(I, share, ex, exf=None, active=True, cost_mult=1.0, lag="k1", tally=None):
    """Baseline 60/40 (+ the S17 alone move: the ON industries' share of the 60% US stock holding, at most 20%, moved
    into 'US stocks without them'). Same accounting as portfolio.run_portfolio: costs on the change from the drifted
    weights, k = 1 = the changed part earns the old holding's first-day return (drifted weights, 2.22 S12), a leg without
    a daily value -> month-end execution (tally). lag 'k1' / 'k0' / 'm1' (share and ex must come from move_series with
    delay 2 for 'm1'). Returns the monthly return in excess of T-bills, indexed by t1."""
    mon = I["monthly"]
    fd = I.get("first_day")
    months = mon.index
    out = {}
    w_drift = {"us_stocks": 0.6, "tsy_7_10": 0.4}
    prev = dict(w_drift)
    d = 2 if lag == "m1" else 1
    for j in range(1, len(months)):
        t1 = months[j]
        t = months[j - d] if j - d >= 0 else None
        size = min(0.2, share.get(t, 0.0) * 0.6) if (active and t is not None) else 0.0
        w = {"us_stocks": 0.6 - size, "us_ex": size, "tsy_7_10": 0.4}
        keys = set(w) | set(w_drift)
        cost = sum(0.5 * abs(w.get(k, 0) - w_drift.get(k, 0)) for k in keys) * era_cost(t1) * cost_mult
        r = {"us_stocks": mon.at[t1, "us_stocks"], "us_ex": ex.get(t1, np.nan), "tsy_7_10": mon.at[t1, "tsy_7_10"]}
        if size == 0:
            r["us_ex"] = 0.0
        if any(r[k] != r[k] for k in w if w[k] > 0):
            out[t1] = np.nan
            continue
        g = sum(w[k] * r[k] for k in w)
        ret = g
        if lag == "k1":
            f = {"us_stocks": fd.at[t1, "us_stocks"] if (fd is not None and t1 in fd.index) else np.nan,
                 "tsy_7_10": fd.at[t1, "tsy_7_10"] if (fd is not None and t1 in fd.index) else np.nan,
                 "us_ex": exf.get(t1, np.nan) if exf is not None else np.nan}
            for k in keys:
                dw = w_drift.get(k, 0.0) - w.get(k, 0.0)
                changed = abs(prev.get(k, 0.0) - w.get(k, 0.0)) > 1e-12
                if f.get(k, np.nan) != f.get(k, np.nan):
                    if changed and tally is not None:
                        tally.append(t1)
                    continue
                ret += dw * f[k]
        out[t1] = ret - cost - mon.at[t1, "rf"]
        w_drift = {k: w[k] * (1 + r[k]) / (1 + g) for k in w}
        prev = w
    return pd.Series(out)


def move_tests(res, I, version="with"):
    """S17 alone move test per half: k = 1 decisive; k = 0, one-month delay and 2x costs beside."""
    share, ex, exf = move_series(res, I, version, delay=1)
    share2, ex2, _ = move_series(res, I, version, delay=2)
    out = {}
    for lag in ("k1", "k0", "m1"):
        for cm in (1.0, 2.0):
            sh, e = (share2, ex2) if lag == "m1" else (share, ex)
            tl = []
            rb = move_portfolio(I, sh, e, exf, active=False, cost_mult=cm, lag=lag)
            rc = move_portfolio(I, sh, e, exf, active=True, cost_mult=cm, lag=lag, tally=tl)
            out[(lag, cm)] = (rb, rc, len(set(tl)))
    return share, out


# ================================================================ combined monitor portfolio (2.13; mon_s17_port_v1)
# Re-implementation of macro/monitor/situations/portfolio.py (apply_move, target_weights, run_portfolio) with the
# move table shipped in the inputs (spec.MOVES as JSON); tests/monitor_situations_smoke.py checks it equals the repo
# code on synthetic data.
def _fallback(lg, P):
    fb = lg["fallback"]
    if fb is None:
        return None
    if fb != "auto":
        return fb
    first = lg["sources"][0]
    if first in P["stock_funds"]:
        return "us_stocks"
    if first in P["tsy_funds"]:
        return "tsy_7_10"
    return None


def _apply_move(w, move, size, P):
    for lg in move["legs"]:
        need = size * lg["share"]
        take = {}
        for src in lg["sources"]:
            if need <= 1e-12:
                break
            t = min(w.get(src, 0.0), need)
            if t > 0:
                take[src] = take.get(src, 0.0) + t
                w[src] = w.get(src, 0.0) - t
                need -= t
        fb = _fallback(lg, P)
        if need > 1e-12 and fb is not None:
            t = min(w.get(fb, 0.0), need)
            if t > 0:
                take[fb] = take.get(fb, 0.0) + t
                w[fb] = w.get(fb, 0.0) - t
                need -= t
        got = sum(take.values())
        if move.get("cap_stock") is not None and any(d in P["stock_funds"] for d in lg["dest"]):
            stock = sum(v for k, v in w.items() if k in P["stock_funds"])
            room = max(0.0, move["cap_stock"] - stock)
            if got > room:
                back = got - room
                for src in reversed(list(take)):
                    b = min(back, take[src])
                    w[src] += b
                    take[src] -= b
                    back -= b
                got = room
        for d, sh in lg["dest"].items():
            w[d] = w.get(d, 0.0) + got * sh


def _target_weights(states, ids, t, P, s17_size=None):
    w = dict(P["baseline"])
    on = [i for i in sorted(ids) if states[i].get(t, np.nan) == 1.0]
    n = len(on)
    if n == 0:
        return w, 0
    size = P["move_size"] * min(1.0, (P["moves_cap"] / P["move_size"]) / n)
    for i in on:
        mv = P["moves"][i]
        sz = size
        if mv.get("special") == "s17":
            sz = min(size, float(s17_size.get(t, 0.0)) if s17_size is not None else 0.0)
        _apply_move(w, mv, sz, P)
    return w, n


def _cost(p):
    return era_cost(p)


def run_combined(R, states, ids, P, first_day=None, cost_mult=1.0, s17_size=None, lag="k1", fund_start=None):
    """Same as portfolio.run_portfolio (2.13 with 2.22 S12)."""
    idx = R.index
    rows = []
    w_drift = dict(P["baseline"])
    prev_target = dict(P["baseline"])
    for j in range(1, len(idx)):
        t_sig = idx[j - 1] if lag in ("k1", "k0") else (idx[j - 2] if j >= 2 else None)
        if t_sig is None:
            w_new, n_on = dict(P["baseline"]), 0
        else:
            w_new, n_on = _target_weights(states, ids, t_sig, P, s17_size)
        keys = set(w_new) | set(w_drift)
        turn = {k: abs(w_new.get(k, 0.0) - w_drift.get(k, 0.0)) for k in keys}
        cost = sum(0.5 * turn[k] * _cost(idx[j]) * (2.0 if k in P["double_cost"] else 1.0) for k in keys) * cost_mult
        r = R.iloc[j]
        ret, missing = 0.0, False
        for k, v in w_new.items():
            if abs(v) < 1e-12:
                continue
            x = r.get(k, np.nan)
            if x != x:
                missing = True
                x = 0.0
            ret += v * x
        k0 = 0
        if lag == "k1":
            fd = first_day.iloc[j] if first_day is not None else None
            for k in keys:
                dw = w_drift.get(k, 0.0) - w_new.get(k, 0.0)
                f = fd.get(k, np.nan) if (fd is not None and k in fd.index) else np.nan
                changed = abs(prev_target.get(k, 0.0) - w_new.get(k, 0.0)) > 1e-12
                if f != f:
                    k0 += int(changed)
                    continue
                if abs(dw) > 1e-15:
                    ret += dw * f
        ret -= cost
        inv = True
        if fund_start is not None:
            for k, v in w_new.items():
                if abs(v) > 1e-12 and fund_start.get(k) is not None and idx[j] < pd.Period(fund_start[k], "M"):
                    inv = False
        rows.append({"period": idx[j], "ret": np.nan if missing else ret, "turnover": 0.5 * sum(turn.values()),
                     "cost": cost, "n_on": n_on, "investable": inv, "k0_legs": k0})
        gross = 1.0 + sum(w_new.get(k, 0.0) * (r.get(k, 0.0) if r.get(k, np.nan) == r.get(k, np.nan) else 0.0)
                          for k in w_new)
        w_drift = {k: (v * (1.0 + (r.get(k, 0.0) if r.get(k, np.nan) == r.get(k, np.nan) else 0.0)) / gross)
                   for k, v in w_new.items()} if gross > 0 else dict(w_new)
        prev_target = w_new
    return pd.DataFrame(rows).set_index("period")


def port_stats(port, rf):
    r = port["ret"].dropna()
    if not len(r):
        return {}
    ex = (r - rf.reindex(r.index)).dropna()
    lv = (1 + r).cumprod()
    return {"months": int(len(r)), "annual_return": float(lv.iloc[-1] ** (12.0 / len(r)) - 1),
            "volatility": float(r.std(ddof=1) * np.sqrt(12)), "sharpe": sharpe(ex),
            "worst_fall": float((lv / lv.cummax().clip(lower=1.0) - 1).min()), "worst_month": float(r.min()),
            "share_move_on": float((port["n_on"].reindex(r.index) > 0).mean()),
            "investable_share": float(port["investable"].reindex(r.index).mean()),
            "k0_legs_months": int((port["k0_legs"].reindex(r.index) > 0).sum())}


def oos_reading(t, selected=True):
    if not selected or t.get("identical"):
        return "not applicable (no move selected)"
    lo, hi = t["ci90"]
    if lo != lo:
        return "no interval"
    return "shown" if lo > 0 else ("shown not to work" if hi < 0.05 else "undecided")


def portfolio_stats(I, res, out, last="2025-12", version="with"):
    """Combined monitor portfolio with S17 (statistics only): selected ids from META['selected'], other situations'
    states from STATES, menu returns from MENU / MENU_FIRST, fund starts from META['fund_start']."""
    P = I["spec"]
    sel = list(I["meta"].get("selected", []))
    if "S17" not in sel:
        out("S17 not in the selected set %s: mon_s17_port_v1 has nothing to do" % sel)
        return {}
    R, FD = I["menu"].copy(), I["menu_first"].copy()
    months = R.index
    st = I.get("states")
    states = {c: st[c].reindex(months) for c in st.columns} if st is not None else {}
    # share is indexed by the signal month t (the same for every delay); ex differs: month t+1 (k = 1, k = 0) or t+2
    share, ex, exf = move_series(res, I, version, delay=1)
    _, ex2, _ = move_series(res, I, version, delay=2)
    states["S17"] = pd.Series(np.where(share.reindex(months) > 0, 1.0, 0.0), index=months)
    s17_size = share.reindex(months).fillna(0.0) * P["baseline"]["us_stocks"]
    rf = R["tbills"]
    halves = {"1975-2010 (in-sample: these years chose the moves)": DESIGN, "2011-%s (out of sample)" % last[:4]:
              ("2011-01", last)}
    res_out = {}
    for lag in ("k1", "k0", "m1"):
        for cm in (1.0, 2.0):
            R2, FD2 = R.copy(), FD.copy()
            R2["us_ex_s17"] = (ex2 if lag == "m1" else ex).reindex(months)
            FD2["us_ex_s17"] = exf.reindex(months)
            pb = run_combined(R2, states, [], P, FD2, cm, None, lag, I["meta"].get("fund_start"))
            pc = run_combined(R2, states, sel, P, FD2, cm, s17_size, lag, I["meta"].get("fund_start"))
            for hn, hf in halves.items():
                a, b = pd.Period(hf[0], "M"), pd.Period(hf[1], "M")
                cut = lambda d: d[(d.index >= a) & (d.index <= b)]
                eb, ec = cut(pb)["ret"] - rf.reindex(cut(pb).index), cut(pc)["ret"] - rf.reindex(cut(pc).index)
                t = paired_sr_test(eb, ec)
                res_out[(lag, cm, hn)] = (port_stats(cut(pb), rf), port_stats(cut(pc), rf), t)
                tag = "%s costs x%d %s" % ({"k1": "k = 1 (decisive)", "k0": "k = 0 (reported)",
                                            "m1": "one-month delay (reported)"}[lag], cm, hn)
                sb, sc = res_out[(lag, cm, hn)][0], res_out[(lag, cm, hn)][1]
                out("PORTFOLIO %s | baseline %s | monitor %s | dSR %s 90%% [%s, %s] -> %s" % (
                    tag, _ps(sb), _ps(sc), _f(t["dsr"]), _f(t["ci90"][0]), _f(t["ci90"][1]),
                    oos_reading(t, bool(sel)) if hn.startswith("2011") else "in-sample"))
    return res_out


def _ps(s):
    if not s:
        return "n/a"
    return ("ret %.3f vol %.3f SR %s fall %.3f worst month %.3f move-on %.2f investable %.2f k0-months %d" % (
        s["annual_return"], s["volatility"], _f(s["sharpe"]), s["worst_fall"], s["worst_month"], s["share_move_on"],
        s["investable_share"], s["k0_legs_months"]))


# ================================================================ jobs
def pull(sql, save, load, out, budget=7800):
    t0 = time.time()

    def have(name):
        try:
            load(name)
            return True
        except Exception:  # noqa: BLE001
            return False

    def step(name, fn):
        if have(name):
            out("%-18s already stored" % name)
            return
        if time.time() - t0 > budget:
            out("budget reached before %s" % name)
            return
        try:
            df = fn()
            save(name, df)
            out("%-18s rows %9d  cols %2d  %5.0f s" % (name, len(df), df.shape[1], time.time() - t0))
        except Exception as e:  # noqa: BLE001
            out("%-18s FAILED: %s" % (name, str(e)[:200]))

    step("mon_s17_funda", lambda: sql(
        "select gvkey, datadate, fyear, capx::float8 as capx, dltt::float8 as dltt, dlc::float8 as dlc, sich "
        "from comp.funda where indfmt = 'INDL' and datafmt = 'STD' and popsrc = 'D' and consol = 'C' "
        "and datadate between '1959-01-01' and '2025-12-31'"))
    step("mon_s17_fundq", lambda: sql(
        "select gvkey, datadate, fyearq, fqtr, rdq, capxy::float8 as capxy, dlttq::float8 as dlttq, "
        "dlcq::float8 as dlcq from comp.fundq where indfmt = 'INDL' and datafmt = 'STD' and popsrc = 'D' and "
        "consol = 'C' and datadate between '1983-01-01' and '2025-12-31'"))
    step("mon_s17_company", lambda: sql("select gvkey, sic from comp.company"))
    step("mon_s17_link", lambda: sql(
        "select gvkey, lpermno as permno, linkdt, linkenddt from crsp.ccmxpf_lnkhist "
        "where linktype in ('LC','LU') and linkprim in ('P','C') and lpermno is not null"))

    def names():
        cols = list(sql("select * from crsp.stocknames_v2 limit 1").columns)
        if "siccd" in cols:
            end = "nameenddt" if "nameenddt" in cols else "nameendt"
            return sql("select distinct permno, namedt, coalesce(%s, date '2099-12-31') as nend, siccd "
                       "from crsp.stocknames_v2" % end)
        return sql("select permno, namedt, coalesce(nameendt, date '2099-12-31') as nend, siccd from crsp.msenames")
    step("mon_s17_names", names)
    # 2.22 S1: US-incorporated common stocks only (usincflg = 'Y'), as 2.15 intends with share codes 10 and 11
    step("mon_s17_msf", lambda: sql(
        "select permno, yyyymm, (abs(mthprc) * shrout)::float8 as me from crsp.msf_v2 "
        "where yyyymm between 196001 and 202512 and usincflg = 'Y' and %s" % COM))
    left = [n for n in ("mon_s17_funda", "mon_s17_fundq", "mon_s17_company", "mon_s17_link", "mon_s17_names",
                        "mon_s17_msf") if not have(n)]
    out("ALL PULLS COMPLETE" if not left else "left for the next run: %s" % ", ".join(left))


def quarterly_capx(q):
    """2.22 S9: CAPXY (year to date) differenced only against the immediately preceding quarter of the same fiscal
    year (Q1 = its own value); four-quarter sum only over four consecutive quarter ids; gaps leave the value missing."""
    q = q.sort_values(["gvkey", "fyearq", "fqtr"]).copy()
    q["qid"] = q["fyearq"] * 4 + q["fqtr"]
    g = q.groupby("gvkey")
    prev_c, prev_q = g["capxy"].shift(1), g["qid"].shift(1)
    q["cq"] = np.where(q["fqtr"] == 1, q["capxy"],
                       np.where(prev_q == q["qid"] - 1, q["capxy"] - prev_c, np.nan))
    s4 = g["cq"].rolling(4, min_periods=4).sum().reset_index(level=0, drop=True)
    q3 = g["qid"].shift(3)
    q["c4"] = s4.where(q3 == q["qid"] - 3)
    return q


def _firm_years(load, ff49, quarterly=False):
    """Firm-period table on WRDS: gvkey, period, fyear, ind, capx, debt (+ permno, me at the period for the bridge)."""
    smap = sic_map(ff49)
    link = load("mon_s17_link")
    link["linkdt"] = pd.to_datetime(link["linkdt"])
    link["linkenddt"] = pd.to_datetime(link["linkenddt"].fillna("2099-12-31"))
    msf = load("mon_s17_msf")
    msf = msf[msf["me"] > 0]
    names = load("mon_s17_names")
    names["namedt"], names["nend"] = pd.to_datetime(names["namedt"]), pd.to_datetime(names["nend"])
    comp = load("mon_s17_company").set_index("gvkey")["sic"]
    if not quarterly:
        f = load("mon_s17_funda")
        f["datadate"] = pd.to_datetime(f["datadate"])
        f = f.dropna(subset=["fyear"]).drop_duplicates(["gvkey", "fyear"], keep="last")
        f["debt"] = f[["dltt", "dlc"]].sum(axis=1, min_count=1)
        f["avail_date"] = f["datadate"]
        f["cyear"] = f.groupby("gvkey")["fyear"].rank(method="first")      # 1 = first Compustat year (S6)
    else:
        q = load("mon_s17_fundq")
        q["datadate"], q["rdq"] = pd.to_datetime(q["datadate"]), pd.to_datetime(q["rdq"])
        q = q.dropna(subset=["fyearq", "fqtr", "rdq"]).sort_values(["gvkey", "fyearq", "fqtr"])
        q = q.drop_duplicates(["gvkey", "fyearq", "fqtr"], keep="last")
        q = quarterly_capx(q)
        q["debt"] = q[["dlttq", "dlcq"]].sum(axis=1, min_count=1)
        q["fyear"] = q["qid"]                                    # running quarter id; "prior year" = 4 back
        q["capx"] = q["c4"]
        q["avail_date"] = q["rdq"] + pd.Timedelta(days=1)
        f = q[["gvkey", "datadate", "fyear", "capx", "debt", "avail_date"]].copy()
        f["sich"] = np.nan
        f["cyear"] = np.nan
    f = f.merge(link, on="gvkey", how="inner")
    f = f[(f["datadate"] >= f["linkdt"]) & (f["datadate"] <= f["linkenddt"])]
    f["yyyymm"] = f["datadate"].dt.year * 100 + f["datadate"].dt.month
    f = f.merge(msf, on=["permno", "yyyymm"], how="inner")         # US common stock at the period end
    f = f.drop_duplicates(["gvkey", "fyear"])
    nm = f[["permno", "datadate"]].merge(names, on="permno", how="left")
    nm = nm[(nm["datadate"] >= nm["namedt"]) & (nm["datadate"] <= nm["nend"])].drop_duplicates(["permno", "datadate"])
    f = f.merge(nm[["permno", "datadate", "siccd"]], on=["permno", "datadate"], how="left")
    sic = f["sich"].where(f["sich"].notna(), f["siccd"])
    hdr = f["gvkey"].map(comp)
    f["sic_src"] = np.where(f["sich"].notna(), "sich", np.where(f["siccd"].notna(), "crsp", "header"))
    sic = sic.where(sic.notna(), pd.to_numeric(hdr, errors="coerce"))
    f["ind"] = [smap(s) for s in sic]
    f = f[f["ind"].notna()].copy()
    if quarterly:
        f["period"] = f["avail_date"].dt.to_period("M")
    else:
        f["period"] = f["datadate"].dt.to_period("M")
    return f


def backfill_line(fy, out):
    """2.22 S6 (reported only): firm-years by decade and the share that are a firm's first or second Compustat year."""
    d = (fy["fyear"] // 10 * 10).astype(int)
    tab = fy.assign(dec=d, early=(fy["cyear"] <= 2)).groupby("dec").agg(n=("early", "size"), early=("early", "mean"))
    out("BACKFILL (reported, 2.22 S6): firm-years by decade and share in a firm's first two Compustat years: %s" % (
        "; ".join("%ds %d (%.2f)" % (k, int(v["n"]), v["early"]) for k, v in tab.iterrows())))


def _bridge_share(full, tp, inds, win, since=None):
    same, cors = [], []
    for a_df, b_df in zip(full, tp):
        for i in inds:
            a = rank_series(a_df[i]).reindex(win)
            src = b_df[i] if since is None else b_df[i][b_df.index >= since]
            b = rank_series(src).reindex(win)
            ok = a.notna() & b.notna()
            if ok.sum() < 24:
                continue
            st = lambda s: np.where(s >= ON, 2, np.where(s < OFF, 0, 1))
            same.append(float((st(a[ok]) == st(b[ok])).mean()))
            cors.append(float(a[ok].rank().corr(b[ok].rank())))
    return (len(same), float(np.mean(same)) if same else float("nan"), float(np.median(cors)) if cors else float("nan"))


def _bridge(fy, months, inds, out):
    """Top-10 firms per industry by market value at the fiscal period end vs the full universe (statistics only).
    Line (i) as registered: top-10 legs ranked against their full history, 2010-2025. Line (ii) LIVE-MIMICKING
    (2.22 S4): top-10 legs ranked only against their own readings from 2010-01, compared over 2020-2025; it sets the
    70% flag (2.17 G7)."""
    f = fy.copy()
    f["rk"] = f.groupby(["ind", "fyear"])["me"].rank(ascending=False, method="first")
    top = f[f["rk"] <= 10]
    agg_a = firm_panel(fy[["gvkey", "period", "fyear", "ind", "capx", "debt"]], months)
    agg_t = firm_panel(top[["gvkey", "period", "fyear", "ind", "capx", "debt"]], months)
    ca, da = growth_frames(agg_a, inds, months)
    ct, dt = growth_frames(agg_t, inds, months)
    win1 = [p for p in months if pd.Period("2010-01", "M") <= p <= pd.Period("2025-12", "M")]
    win2 = [p for p in months if pd.Period("2020-01", "M") <= p <= pd.Period("2025-12", "M")]
    n1, s1, c1 = _bridge_share((ca, da), (ct, dt), inds, win1)
    n2, s2, c2 = _bridge_share((ca, da), (ct, dt), inds, win2, since=pd.Period("2010-01", "M"))
    out("BRIDGE (i) registered (2010-2025, top-10 ranked on full history): industry-leg series %d, mean share of "
        "months in the same state %s, median rank correlation %s (reported)" % (n1, _f(s1), _f(c1)))
    out("BRIDGE (ii) live-mimicking (2020-2025, top-10 ranked on readings from 2010 only): series %d, same-state share "
        "%s, median rank correlation %s -> %s" % (
            n2, _f(s2), _f(c2), "live source validated" if s2 == s2 and s2 >= 0.70
            else "live source NOT validated (< 0.70): live S17 move does not act (2.17 G7)"))
    return s1, s2


def _print_stats(out, tag, s):
    lo, hi = s["ci"]
    out("%-44s episodes %3d hits %3d rate %s usual %s D %s [%s, %s] exact upper %s placebo p %s (offsets %d) lead %s -> %s" % (
        tag, s["episodes"], s["hits"], _f(s["hit_rate"]), _f(s["usual"]), _f(s["D"]), _f(lo), _f(hi),
        _f(s["cp_upper"]), "%.4f" % s["placebo_p"] if s["placebo_p"] == s["placebo_p"] else "not computable",
        s["offsets"], "median %.0f (%d-%d)" % s["lead"] if s["lead"] else "n/a", s["label_before_holm"]))


def _f(x):
    return "n/a" if x is None or x != x else "%.3f" % x


def _build_res(load, I, quarterly, months, inds, out):
    fy = _firm_years(load, I["ff49"], quarterly=quarterly)
    out("%s firm-periods %d, SIC source shares %s" % ("QUARTERLY (reported)" if quarterly else "ANNUAL (deciding)",
                                                      len(fy), fy["sic_src"].value_counts(normalize=True).round(3).to_dict()))
    agg = firm_panel(fy[["gvkey", "period", "fyear", "ind", "capx", "debt"]], months,
                     lag=0 if quarterly else LAG, carry=4 if quarterly else CARRY, back=4 if quarterly else 1)
    cg, dg = growth_frames(agg, inds, months)
    return fy, build(I, cg, dg)


def trigger_facts(res, halves, out, tag):
    """Trigger-only facts first: counted switch-ons with a complete window AND a line (2.22 S2), per half and version."""
    out("TRIGGER-ONLY FACTS (%s): counted episodes with a complete window and a line" % tag)
    for v in ("with", "without"):
        for hn, hf in halves.items():
            end = pd.Period(hf[1], "M")
            n = sum(1 for i in res for p in counted_on(res[i][v])
                    if in_half(p, hf) and p + H <= end and res[i]["hit"].get(p, np.nan) == res[i]["hit"].get(p, np.nan))
            out("  %-8s %-10s %d%s" % (v, hn, n, "  TOO FEW" if n < 5 else ""))


def report_stats(res, I, halves, out, quarterly=False, with_placebo=True):
    inds = [n for n, _ in I["ff49"]]
    for v in ("with", "without"):
        for hn, hf in halves.items():
            for tag, sub in (("49", None), ("44 (no Banks, Insur, RlEst, Fin, Other)", [i for i in inds if i not in FIN5])):
                if quarterly and (tag != "49" or v != "with"):
                    continue
                s = half_stats(res, v, hf, sub, with_placebo=(tag == "49" and with_placebo))
                deciding = (v == "with" and tag == "49" and not quarterly)
                _print_stats(out, "%s %s %s %s%s" % ("Q" if quarterly else "A", v, hn, tag,
                                                     " DECIDING" if deciding else ""), s)
                if deciding:
                    out("    by decade %s" % s["by_decade"])
                    out("    by industry %s" % s["by_industry"])
    if not quarterly:
        share, tests = move_tests(res, I)
        for hn, hf in halves.items():
            a, b = pd.Period(hf[0], "M"), pd.Period(hf[1], "M")
            sel = lambda s: s[(s.index >= a) & (s.index <= b)]
            for (lag, cm), (rb, rc, nk0) in tests.items():
                t = paired_sr_test(sel(rb), sel(rc))
                out("MOVE TEST %s %s costs x%d: dSR %s one-sided p %.4f 90%% [%s, %s] months %d (share of months with "
                    "the move on %.2f; first-day legs at month-end %d months)%s" % (
                        hn, {"k1": "k = 1 (DECISIVE)", "k0": "k = 0 (reported)", "m1": "one-month delay (reported)"}[lag],
                        cm, _f(t["dsr"]), t["p"], _f(t["ci90"][0]), _f(t["ci90"][1]), t["n"],
                        float((sel(share) > 0).mean()), nk0, " identical to the baseline" if t.get("identical") else ""))


def report(load, out, last="2025-12", with_placebo=True, mod=None):
    t0 = time.time()
    I = inputs(mod)
    out("S17 %s | inputs %s | statistics only (MONITOR_PROTOCOL part 2, 2.15 with 2.22)" % (VERSION, I["meta"]))
    inds = [n for n, _ in I["ff49"]]
    months = pd.period_range("1960-01", last, freq="M")
    halves = {"1975-2010": DESIGN, "2011-%s" % last[:4]: ("2011-01", last)}
    for quarterly in (False, True):
        fy, res = _build_res(load, I, quarterly, months, inds, out)
        trigger_facts(res, halves, out, "quarterly" if quarterly else "annual")
        if not quarterly:
            backfill_line(fy, out)
        report_stats(res, I, halves, out, quarterly, with_placebo)
        if not quarterly:
            _bridge(fy, months, inds, out)
    out("done in %.0f s" % (time.time() - t0))


def portfolio(load, out, last="2025-12", mod=None):
    """mon_s17_port_v1: combined monitor portfolio with S17 (only if S17 is selected at step 6 of 2.1). The other
    selected situations' states, the menu returns and first-day returns and the move table arrive in mon_s17_inputs;
    the combined rules are those of macro/monitor/situations/portfolio.py (2.13). Statistics only."""
    t0 = time.time()
    I = inputs(mod)
    out("S17 portfolio %s | inputs %s" % (VERSION, I["meta"]))
    if "S17" not in I["meta"].get("selected", []):
        out("S17 not selected: nothing to do")
        return
    inds = [n for n, _ in I["ff49"]]
    months = pd.period_range("1960-01", last, freq="M")
    _, res = _build_res(load, I, False, months, inds, out)
    portfolio_stats(I, res, out, last)
    out("done in %.0f s" % (time.time() - t0))
