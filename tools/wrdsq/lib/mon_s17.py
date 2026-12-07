"""Monitor situation S17 "Borrowed-money boom in one sector" - runs ON WRDS Cloud, prints statistics only
(docs/research/monitor/MONITOR_PROTOCOL.md part 2, section 2.15; registered 2026-12-07 before any outcome).

Jobs: mon_s17_pull_v1 -> pull(sql, save, load, out, budget=7800)   (data sets mon_s17_* in ~/wrdsq/data)
      mon_s17_v1      -> report(load, out)
      mon_s17_port_v1 -> portfolio(load, out)   (only if S17 is selected at step 6 of 2.1)
Public inputs (free data: French 49 industries, industry weights and BE/ME, Siccodes49, the board's S01 leg-1 score,
baseline asset returns, other selected situations' states) are in mon_s17_inputs.py, written by
tools/wrdsq/build_mon_s17_inputs.py. WRDS policy: no company, industry-month or date-level row is printed.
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

VERSION = "mon_s17-1.0.0"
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


def inputs():
    import mon_s17_inputs as I  # noqa: E402  (written by build_mon_s17_inputs.py)
    out = {"ff49": I.FF49, "meta": I.META}
    for k in ("IND_RET", "IND_W", "IND_BEME", "MONTHLY", "STATES"):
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
    """Counted episodes over industries (switch-on in the half, window complete inside it, line present)."""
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
    inds = inds or list(res)
    months = [p for p in res[inds[0]][version].index if in_half(p, half)]
    N = len(months)
    offs = list(range(H + 12, N - H - 12 + 1))
    if not offs or d_act != d_act:
        return float("nan"), 0
    mats = {i: res[i][version].reindex(months).values for i in inds}
    ge = 0
    for o in offs:
        paths = {i: pd.Series(np.roll(mats[i], o), index=pd.PeriodIndex(months, freq="M")) for i in inds}
        eps, _, _ = pooled(res, version, half, inds, paths)
        d = (np.mean([e[2] for e in eps]) - u) if eps else -np.inf
        if d >= d_act - 1e-12:
            ge += 1
    return (1 + ge) / (1 + len(offs)), len(offs)


def label(n, lo, hi, p_holm=float("nan")):
    if n < 5:
        return "too few cases"
    if p_holm == p_holm and p_holm < 0.05 and lo == lo and lo > 0:
        return "shown"
    if hi == hi and hi < 0.10:
        return "shown not to work"
    return "undecided (before Holm)" if p_holm != p_holm else "undecided"


def half_stats(res, version, half, inds=None, with_placebo=True):
    eps, u, n_el = pooled(res, version, half, inds)
    n = len(eps)
    rate = float(np.mean([e[2] for e in eps])) if n else float("nan")
    d = rate - u if n else float("nan")
    lo, hi = boot_years(eps, u)
    p, n_off = placebo(res, version, half, d, u, inds) if (with_placebo and n) else (float("nan"), 0)
    leads = [e[3] for e in eps if e[3] is not None]
    return {"episodes": n, "hits": int(sum(e[2] for e in eps)), "hit_rate": rate, "usual": u, "eligible": n_el,
            "D": d, "ci": (lo, hi), "placebo_p": p, "offsets": n_off,
            "lead": (float(np.median(leads)), min(leads), max(leads)) if leads else None,
            "by_decade": dict(sorted({(e[1].year // 10) * 10: sum(1 for x in eps if (x[1].year // 10) * 10 == (e[1].year // 10) * 10)
                                      for e in eps}.items())),
            "by_industry": dict(sorted({e[0]: sum(1 for x in eps if x[0] == e[0]) for e in eps}.items())),
            "label_before_holm": label(n, lo, hi)}


# ================================================================ the move test (2.12; month-end execution here)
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
        return {"dsr": 0.0, "p": 1.0, "ci90": (0.0, 0.0), "n": len(j)}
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


def move_series(res, I, version="with"):
    """Per month t (state read at t): share of the US stock market in ON industries, and the return in t+1 of US
    stocks without those industries (French weights; adjusted to the baseline's US stock series)."""
    mon, w, ret = I["monthly"], I["ind_w"], I["ind_ret"]
    months = mon.index
    share = pd.Series(0.0, index=months)
    ex = pd.Series(np.nan, index=months)
    for j in range(1, len(months)):
        t, t1 = months[j - 1], months[j]
        on = [i for i in res if res[i][version].get(t, np.nan) == 1.0 and i in w.columns]
        s = float(np.nansum([w.at[t, i] for i in on])) if on and t in w.index else 0.0
        share[t] = s
        mf = mon.at[t1, "mkt"]
        if s <= 0 or s >= 1:
            ex[t1] = mon.at[t1, "us_stocks"]
            continue
        num = mf - sum(w.at[t, i] * ret.at[t1, i] for i in on if t1 in ret.index and ret.at[t1, i] == ret.at[t1, i])
        ex[t1] = mon.at[t1, "us_stocks"] + (num / (1 - s) - mf)
    return share, ex


def move_portfolio(I, share, ex, active=True, cost_mult=1.0):
    mon = I["monthly"]
    months = mon.index
    out = {}
    w_drift = {"us_stocks": 0.6, "tsy_7_10": 0.4}
    for j in range(1, len(months)):
        t, t1 = months[j - 1], months[j]
        size = min(0.2, share.get(t, 0.0) * 0.6) if active else 0.0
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
        out[t1] = g - cost - mon.at[t1, "rf"]
        w_drift = {k: w[k] * (1 + r[k]) / (1 + g) for k in w}
    return pd.Series(out)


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
    step("mon_s17_msf", lambda: sql(
        "select permno, yyyymm, (abs(mthprc) * shrout)::float8 as me from crsp.msf_v2 "
        "where yyyymm between 196001 and 202512 and %s" % COM))
    left = [n for n in ("mon_s17_funda", "mon_s17_fundq", "mon_s17_company", "mon_s17_link", "mon_s17_names",
                        "mon_s17_msf") if not have(n)]
    out("ALL PULLS COMPLETE" if not left else "left for the next run: %s" % ", ".join(left))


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
    else:
        q = load("mon_s17_fundq")
        q["datadate"], q["rdq"] = pd.to_datetime(q["datadate"]), pd.to_datetime(q["rdq"])
        q = q.dropna(subset=["fyearq", "fqtr", "rdq"]).sort_values(["gvkey", "fyearq", "fqtr"])
        q = q.drop_duplicates(["gvkey", "fyearq", "fqtr"], keep="last")
        q["cq"] = q["capxy"] - q.groupby(["gvkey", "fyearq"])["capxy"].shift(1).where(q["fqtr"] > 1, 0.0)
        q["c4"] = q.groupby("gvkey")["cq"].rolling(4, min_periods=4).sum().reset_index(level=0, drop=True)
        q["debt"] = q[["dlttq", "dlcq"]].sum(axis=1, min_count=1)
        q["fyear"] = q["fyearq"] * 4 + q["fqtr"]                 # running quarter id; "prior year" = 4 back
        q["capx"] = q["c4"]
        q["avail_date"] = q["rdq"] + pd.Timedelta(days=1)
        f = q[["gvkey", "datadate", "fyear", "capx", "debt", "avail_date"]].copy()
        f["sich"] = np.nan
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
        f["lagq"] = 0
    else:
        f["period"] = f["datadate"].dt.to_period("M")
    return f


def _bridge(fy, months, inds, out):
    """Top-10 firms per industry by market value at the fiscal period end vs the full universe, 2010-2025."""
    f = fy.copy()
    f["rk"] = f.groupby(["ind", "fyear"])["me"].rank(ascending=False, method="first")
    top = f[f["rk"] <= 10]
    agg_a = firm_panel(fy[["gvkey", "period", "fyear", "ind", "capx", "debt"]], months)
    agg_t = firm_panel(top[["gvkey", "period", "fyear", "ind", "capx", "debt"]], months)
    ca, da = growth_frames(agg_a, inds, months)
    ct, dt = growth_frames(agg_t, inds, months)
    same, cors = [], []
    win = [p for p in months if pd.Period("2010-01", "M") <= p <= pd.Period("2025-12", "M")]
    for full, tp in ((ca, ct), (da, dt)):
        for i in inds:
            a, b = rank_series(full[i]).reindex(win), rank_series(tp[i]).reindex(win)
            ok = a.notna() & b.notna()
            if ok.sum() < 24:
                continue
            st = lambda s: np.where(s >= ON, 2, np.where(s < OFF, 0, 1))
            same.append(float((st(a[ok]) == st(b[ok])).mean()))
            cors.append(float(a[ok].rank().corr(b[ok].rank())))
    share = float(np.mean(same)) if same else float("nan")
    out("BRIDGE (2010-2025, legs 1-2, top-10 firms vs all): industry-leg series %d, mean share of months in the same "
        "state %.2f, median rank correlation %.2f -> %s" % (
            len(same), share, float(np.median(cors)) if cors else float("nan"),
            "live source validated" if share == share and share >= 0.70 else "live source NOT validated (< 0.70)"))


def _print_stats(out, tag, s):
    lo, hi = s["ci"]
    out("%-44s episodes %3d hits %3d rate %s usual %s D %s [%s, %s] placebo p %s (offsets %d) lead %s -> %s" % (
        tag, s["episodes"], s["hits"], _f(s["hit_rate"]), _f(s["usual"]), _f(s["D"]), _f(lo), _f(hi),
        "%.4f" % s["placebo_p"] if s["placebo_p"] == s["placebo_p"] else "n/a", s["offsets"],
        "median %.0f (%d-%d)" % s["lead"] if s["lead"] else "n/a", s["label_before_holm"]))


def _f(x):
    return "n/a" if x is None or x != x else "%.3f" % x


def report(load, out, last="2025-12"):
    t0 = time.time()
    I = inputs()
    out("S17 %s | inputs %s | statistics only (MONITOR_PROTOCOL part 2, 2.15)" % (VERSION, I["meta"]))
    inds = [n for n, _ in I["ff49"]]
    months = pd.period_range("1960-01", last, freq="M")
    halves = {"1975-2010": DESIGN, "2011-%s" % last[:4]: ("2011-01", last)}
    for quarterly in (False, True):
        fy = _firm_years(load, I["ff49"], quarterly=quarterly)
        out("%s firm-periods %d, SIC source shares %s" % ("QUARTERLY (reported)" if quarterly else "ANNUAL (deciding)",
                                                          len(fy), fy["sic_src"].value_counts(normalize=True).round(3).to_dict()))
        agg = firm_panel(fy[["gvkey", "period", "fyear", "ind", "capx", "debt"]], months,
                         lag=0 if quarterly else LAG, carry=4 if quarterly else CARRY, back=4 if quarterly else 1)
        cg, dg = growth_frames(agg, inds, months)
        res = build(I, cg, dg)
        out("TRIGGER-ONLY FACTS (%s): counted switch-ons per half and version" % ("quarterly" if quarterly else "annual"))
        for v in ("with", "without"):
            for hn, hf in halves.items():
                n = sum(1 for i in res for p in counted_on(res[i][v]) if in_half(p, hf) and p + H <= pd.Period(hf[1], "M"))
                out("  %-8s %-10s counted episodes with complete windows %d%s" % (v, hn, n, "  TOO FEW" if n < 5 else ""))
        for v in ("with", "without"):
            for hn, hf in halves.items():
                for tag, sub in (("49", None), ("44 (no Banks, Insur, RlEst, Fin, Other)", [i for i in inds if i not in FIN5])):
                    if quarterly and (tag != "49" or v != "with"):
                        continue
                    s = half_stats(res, v, hf, sub, with_placebo=(tag == "49"))
                    deciding = (v == "with" and tag == "49" and not quarterly)
                    _print_stats(out, "%s %s %s %s%s" % ("Q" if quarterly else "A", v, hn, tag,
                                                         " DECIDING" if deciding else ""), s)
                    if deciding:
                        out("    by decade %s" % s["by_decade"])
                        out("    by industry %s" % s["by_industry"])
        if not quarterly:
            share, ex = move_series(res, I)
            for hn, hf in halves.items():
                a, b = pd.Period(hf[0], "M"), pd.Period(hf[1], "M")
                for cm in (1.0, 2.0):
                    rb = move_portfolio(I, share, ex, active=False, cost_mult=cm)
                    rc = move_portfolio(I, share, ex, active=True, cost_mult=cm)
                    sel = lambda s: s[(s.index >= a) & (s.index <= b)]
                    t = paired_sr_test(sel(rb), sel(rc))
                    out("MOVE TEST %s costs x%d: dSR %s one-sided p %.4f 90%% [%s, %s] months %d (month-end execution; "
                        "share of months with the move on %.2f)" % (hn, cm, _f(t["dsr"]), t["p"], _f(t["ci90"][0]),
                                                                     _f(t["ci90"][1]), t["n"],
                                                                     float((sel(share) > 0).mean())))
            _bridge(fy, months, inds, out)
    out("done in %.0f s" % (time.time() - t0))


def portfolio(load, out):
    """mon_s17_port_v1: combined monitor portfolio with S17 (only if selected). The other selected situations' states
    (public) arrive in mon_s17_inputs.STATES; the combined rules are those of macro/monitor/situations/portfolio.py
    (registered 2.13); this job prints only the portfolio statistics."""
    out("mon_s17_port_v1: built only after step 6 of MONITOR_PROTOCOL part 2 selects S17; inputs.STATES present: %s"
        % ("states" in inputs()))
