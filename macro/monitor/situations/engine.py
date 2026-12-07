"""History-test engine (MONITOR_PROTOCOL.md part 2, 2.3-2.11). Inputs are plain pandas objects on a monthly
PeriodIndex: the board's real-time scores (one column per indicator) and monthly total returns of the targets.
Nothing here reads files or knows which data it gets; the smoke test feeds synthetic data only."""
import bisect
import math

import numpy as np
import pandas as pd

from . import spec as SP


# ------------------------------------------------------------------ legs and states (2.3, 2.4)
def ind_score(scores, iid, mirrored):
    s = scores[iid] if iid in scores.columns else pd.Series(np.nan, index=scores.index)
    return (100.0 - s) if mirrored else s


def leg_score(scores, leg):
    """Average of the leg's scored indicators, if at least half of them are scored (2.3 item 2)."""
    X = pd.concat([ind_score(scores, i, m) for i, m in leg], axis=1)
    n, k = X.shape[1], X.notna().sum(axis=1)
    return X.mean(axis=1).where(k >= n / 2.0)


def state_path(scores, legs):
    """1 = ON, 0 = OFF, NaN = grey. Returns (path, first scorable period or None)."""
    M = pd.concat([leg_score(scores, l) for l in legs], axis=1).values
    out = np.full(len(M), np.nan)
    on = False
    for t in range(len(M)):
        row = M[t]
        if np.isnan(row).any():
            on = False
            continue
        if not on and (row >= SP.ON).all():
            on = True
        elif on and (row < SP.OFF).any():
            on = False
        out[t] = 1.0 if on else 0.0
    path = pd.Series(out, index=scores.index)
    nn = path.dropna()
    return path, (nn.index[0] if len(nn) else None)


def episodes(path, first=None):
    """[{'on': Period, 'off': Period or None, 'censored': bool}] (switch-on = ON after OFF or grey)."""
    v, idx = path.values, path.index
    if first is None:
        nn = path.dropna()
        first = nn.index[0] if len(nn) else None
    out, cur = [], None
    for t in range(len(v)):
        is_on = v[t] == 1.0
        if is_on and cur is None:
            cur = {"on": idx[t], "off": None, "censored": idx[t] == first}
        elif not is_on and cur is not None:
            cur["off"] = idx[t]
            out.append(cur)
            cur = None
    if cur is not None:
        out.append(cur)
    return out


def counted(eps, h):
    """Mark counted episodes: switch-on more than h months after the previous counted switch-on (2.4)."""
    last = None
    out = []
    for e in eps:
        e = dict(e)
        if e["censored"]:
            e["counted"] = False
            e["why"] = "left-censored"
        elif last is None or (e["on"] - last).n > h:
            e["counted"] = True
            last = e["on"]
        else:
            e["counted"] = False
            e["why"] = "re-trigger"
        out.append(e)
    return out


# ------------------------------------------------------------------ hit lines (2.6)
def logret(r, bench=None):
    x = np.log1p(r.astype(float))
    if bench is not None:
        x = x - np.log1p(bench.reindex(r.index).astype(float))
    return x


def window_stat(lr, h, direction):
    """W(m): lowest (fall) / highest (rise) cumulative return from month-end m to m+1..m+h; NaN if a month is
    missing or the window runs past the data. Also the cumulative paths (for lead times)."""
    v = lr.values
    T = len(v)
    W = np.full(T, np.nan)
    paths = {}
    for m in range(T - h):
        seg = v[m + 1:m + 1 + h]
        if np.isnan(seg).any():
            continue
        c = np.expm1(np.cumsum(seg))
        W[m] = c.min() if direction == "fall" else c.max()
        paths[m] = c
    return pd.Series(W, index=lr.index), paths


def lines(W, h, direction, min_n=SP.MIN_WINDOWS):
    """Line at m = 25th (fall) / 75th (rise) percentile of W(j) for windows complete by m (j + h <= m), >= min_n."""
    q = 25 if direction == "fall" else 75
    v = W.values
    out = np.full(len(v), np.nan)
    done = []
    for m in range(len(v)):
        j = m - h
        if j >= 0 and not np.isnan(v[j]):
            bisect.insort(done, v[j])
        if len(done) >= min_n:
            out[m] = np.percentile(done, q)
    return pd.Series(out, index=W.index)


def hits(W, L, direction):
    h = (W <= L) if direction == "fall" else (W >= L)
    return h.astype(float).where(W.notna() & L.notna())


def lead_time(paths, pos, line, direction):
    c = paths.get(pos)
    if c is None or np.isnan(line):
        return None
    k = np.where(c <= line)[0] if direction == "fall" else np.where(c >= line)[0]
    return int(k[0]) + 1 if len(k) else None


class Target:
    """A target's window statistics, lines and hits for one horizon and direction."""

    def __init__(self, r, h, direction, bench=None):
        self.h, self.dir = h, direction
        self.lr = logret(r, bench)
        self.W, self.paths = window_stat(self.lr, h, direction)
        self.L = lines(self.W, h, direction)
        self.hit = hits(self.W, self.L, direction)
        self.pos = {p: i for i, p in enumerate(self.lr.index)}


# ------------------------------------------------------------------ read-outs and tests (2.7, 2.8)
def in_half(p, half):
    return pd.Period(half[0], "M") <= p <= pd.Period(half[1], "M")


def eligible(path, tg, half):
    """Months of the half: scorable, line and window present, window complete inside the half."""
    end = pd.Period(half[1], "M")
    ok = []
    for p in path.index:
        if not in_half(p, half) or np.isnan(path.get(p, np.nan)):
            continue
        if p + tg.h > end or np.isnan(tg.hit.get(p, np.nan)):
            continue
        ok.append(p)
    return ok


def usual_rate(path, tg, half):
    el = eligible(path, tg, half)
    return (float(np.mean([tg.hit[p] for p in el])) if el else float("nan")), len(el)


def episode_hits(eps, tg, half):
    """Counted episodes switching on inside the half, with complete windows and a line: [(on, hit, lead)]."""
    end = pd.Period(half[1], "M")
    out, crossing, open_, unscored = [], 0, 0, 0
    for e in eps:
        if not e.get("counted") or not in_half(e["on"], half):
            continue
        p = e["on"]
        if p + tg.h > end:
            crossing += 1
            continue
        hv = tg.hit.get(p, np.nan)
        if np.isnan(hv):
            if np.isnan(tg.W.get(p, np.nan)):
                open_ += 1
            else:
                unscored += 1
            continue
        lt = lead_time(tg.paths, tg.pos[p], tg.L[p], tg.dir) if hv == 1 else None
        out.append((p, float(hv), lt))
    return out, {"window_crosses_half_end": crossing, "open_or_missing": open_, "no_line": unscored}


def boot_d(hv, usual, n=10000, seed=SP.SEED, clusters=None):
    """90% interval of D = mean(hits) - usual, resampling episodes (or clusters of episodes)."""
    hv = np.asarray(hv, float)
    if len(hv) == 0:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    if clusters is None:
        idx = rng.integers(0, len(hv), size=(n, len(hv)))
        d = hv[idx].mean(axis=1) - usual
    else:
        cl = np.asarray(clusters)
        keys = sorted(set(cl.tolist()))
        groups = [hv[cl == k] for k in keys]
        sums = np.array([g.sum() for g in groups])
        cnts = np.array([len(g) for g in groups], float)
        pick = rng.integers(0, len(keys), size=(n, len(keys)))
        d = sums[pick].sum(axis=1) / cnts[pick].sum(axis=1) - usual
    return float(np.percentile(d, 5)), float(np.percentile(d, 95))


def placebo_p(path, tg, half, h, actual_d, usual):
    """Date-shift placebo (2.8): circular shifts of the ON/OFF path over the half's scorable months. Offsets that give
    no counted episode are dropped from numerator and denominator (2.22 S3). -> (p, offsets used); NaN when none."""
    months = [p for p in path.index if in_half(p, half) and not np.isnan(path[p])]
    N = len(months)
    offs = list(range(h + 12, N - h - 12 + 1))
    if not offs or np.isnan(actual_d):
        return float("nan"), 0
    v = np.array([path[p] for p in months])
    ge, used = 0, 0
    for o in offs:
        sh = pd.Series(np.roll(v, o), index=pd.PeriodIndex(months, freq="M"))
        eps = counted(episodes(sh, first=months[0]), h)
        eh, _ = episode_hits(eps, tg, half)
        if not eh:
            continue
        used += 1
        if np.mean([x[1] for x in eh]) - usual >= actual_d - 1e-12:
            ge += 1
    if not used:
        return float("nan"), 0
    return (1 + ge) / (1 + used), used


def holm(pvals):
    """Holm adjusted p-values; NaN counts as 1. Tied p-values get the same adjusted value (2.17 G10)."""
    items = sorted(pvals.items(), key=lambda kv: ((kv[1] if kv[1] == kv[1] else 1.0), kv[0]))
    m, out, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        p = 1.0 if p != p else p
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1.0 - p) ** (n - i) for i in range(int(k) + 1))


def cp_upper(k, n, alpha=0.05):
    """Exact one-sided (1 - alpha) Clopper-Pearson upper bound of a binomial rate: the largest p with
    P(X <= k | n, p) >= alpha; 1 when k = n (2.22 M4)."""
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


def not_work(n, k, usual):
    """'Shown not to work' test of 2.22 M4: exact upper bound of the hit rate minus the usual rate below +0.10."""
    if n <= 0 or usual != usual:
        return False
    return cp_upper(k, n) - usual < SP.NOT_WORK


def label(n, k, usual, ci, p_holm):
    """Three-way reading + too few cases (2.8 with 2.22 M4). n counted episodes, k hits, usual rate, ci = the episode
    bootstrap 90% interval of D (its lower end decides 'shown'), p_holm = Holm-adjusted placebo p. 'shown' takes
    precedence when both conditions hold (2.21); strict < 0.05 (2.17 G10)."""
    lo = ci[0]
    if n < SP.MIN_EPISODES:
        return "too few cases"
    if p_holm == p_holm and p_holm < 0.05 and lo == lo and lo > 0:
        return "shown"
    if not_work(n, k, usual):
        return "shown not to work"
    return "undecided"


def evaluate(path, first, tg, half, h, with_placebo=True, seed=SP.SEED):
    """Main-claim read-outs for one version and half (before Holm)."""
    eps = counted(episodes(path, first), h)
    eh, excl = episode_hits(eps, tg, half)
    u, n_el = usual_rate(path, tg, half)
    hv = [x[1] for x in eh]
    n = len(hv)
    rate = float(np.mean(hv)) if n else float("nan")
    d = rate - u if n else float("nan")
    lo, hi = boot_d(hv, u, seed=seed) if n else (float("nan"), float("nan"))
    p, n_off = placebo_p(path, tg, half, h, d, u) if (with_placebo and n) else (float("nan"), 0)
    leads = [x[2] for x in eh if x[2] is not None]
    retrig = sum(1 for e in eps if not e["counted"] and e.get("why") == "re-trigger" and in_half(e["on"], half))
    k = int(sum(hv))
    return {"episodes": n, "hits": k, "false_alarms": n - k, "hit_rate": rate, "usual": u,
            "eligible_months": n_el, "D": d, "ci": (lo, hi), "placebo_p": p, "placebo_offsets": n_off,
            "placebo_computable": p == p, "cp_upper": cp_upper(k, n) if n else float("nan"),
            "not_work": not_work(n, k, u),
            "min_attainable_p": (1.0 / (1 + n_off)) if n_off else float("nan"),
            "lead_median": float(np.median(leads)) if leads else None,
            "lead_range": (min(leads), max(leads)) if leads else None, "re_triggers": retrig, **excl}


def ma_path(r, direction, n=10):
    """Yardstick 2: target below (fall) / above (rise) its 10-month average of month-end total-return levels."""
    lv = (1 + r.fillna(0)).cumprod().where(r.notna().cummax())
    ma = lv.rolling(n, min_periods=n).mean()
    st = (lv < ma) if direction == "fall" else (lv > ma)
    return st.astype(float).where(ma.notna() & lv.notna())


# ------------------------------------------------------------------ misses (2.7)
def fall_episodes(r, min_vol_n=120):
    lv = (1 + r.fillna(0)).cumprod().where(r.notna().cummax()).dropna()
    out = []
    v, idx = lv.values, lv.index
    peak = 0
    t = 1
    while t < len(v):
        if v[t] >= v[peak]:
            peak = t
            t += 1
            continue
        s = t
        while t < len(v) and v[t] < v[peak]:
            t += 1
        tr = s + int(np.argmin(v[s:t]))
        rr = r.reindex(idx[max(0, peak - min_vol_n + 1):peak + 1]).dropna()
        if len(rr) >= min_vol_n:
            vol = float(rr.std(ddof=1) * math.sqrt(12))
            depth = v[tr] / v[peak] - 1
            if depth <= -vol:
                out.append({"peak": idx[peak], "trough": idx[tr], "depth": float(depth), "vol": vol,
                            "recovered": t < len(v)})
        if t < len(v):
            peak = t
        t += 1
    return out


def classify_misses(falls, switch_ons):
    """switch_ons: {situation id: [Period, ...]} of situations listing the target as falling."""
    out = []
    for f in falls:
        early = sorted(s for s, ons in switch_ons.items() if any(f["peak"] - 12 <= p <= f["peak"] for p in ons))
        late = sorted(s for s, ons in switch_ons.items() if any(f["peak"] < p <= f["trough"] for p in ons))
        out.append(dict(f, early=early, late=late, miss=not early and not late))
    return out


# ------------------------------------------------------------------ behaving as expected (2.11)
def bae_line(eps, lr, hitmap, expected, half):
    """Per counted episode in the half: 'wrong way' at month 1 or 2 (beyond 1 sd against the expected direction),
    sd = monthly sd of lr over the 36 months up to switch-on. -> (n wrong, share no-hit among wrong, among others,
    90% interval of the difference by episode bootstrap)."""
    rows = []
    for e in eps:
        if not e.get("counted") or not in_half(e["on"], half):
            continue
        p = e["on"]
        hv = hitmap.get(p)
        if hv is None or hv != hv:
            continue
        past = lr.reindex(pd.period_range(p - 35, p, freq="M")).dropna()
        nxt = lr.reindex([p + 1, p + 2])
        if len(past) < 24 or nxt.isna().any():
            continue
        sd = float(past.std(ddof=1))
        c1, c2 = float(nxt.iloc[0]), float(nxt.iloc[0] + nxt.iloc[1])
        if expected == "down":
            wrong = c1 > sd or c2 > sd * math.sqrt(2)
        else:
            wrong = c1 < -sd or c2 < -sd * math.sqrt(2)
        rows.append((wrong, 1.0 - hv))
    w = np.array([x[0] for x in rows], bool)
    miss = np.array([x[1] for x in rows], float)
    if w.sum() == 0 or (~w).sum() == 0:
        return {"n": len(rows), "n_wrong": int(w.sum()), "diff": float("nan"), "ci": (float("nan"), float("nan"))}
    diff = miss[w].mean() - miss[~w].mean()
    rng = np.random.default_rng(SP.SEED)
    ds = []
    for _ in range(10000):
        k = rng.integers(0, len(rows), len(rows))
        ww, mm = w[k], miss[k]
        if ww.sum() and (~ww).sum():
            ds.append(mm[ww].mean() - mm[~ww].mean())
    return {"n": len(rows), "n_wrong": int(w.sum()), "no_hit_wrong": float(miss[w].mean()),
            "no_hit_other": float(miss[~w].mean()), "diff": float(diff),
            "ci": (float(np.percentile(ds, 5)), float(np.percentile(ds, 95)))}


# ------------------------------------------------------------------ pooled units (outside checks 2.10)
def pooled_eval(units, half, h, with_placebo=True, seed=SP.SEED):
    """units = {name: (path, first, Target)}. Pooled counted episodes (each unit's own re-trigger rule), usual rate over
    all units' eligible months, D with the calendar-year cluster bootstrap, placebo = one common circular shift of all
    units' paths over the half's calendar months (grey kept grey). Descriptive (2.10)."""
    def collect(paths):
        eh_all, el = [], []
        for name, (path, first, tg) in units.items():
            pth = paths[name] if paths is not None else path
            eps = counted(episodes(pth, first if paths is None else None), h)
            eh, _ = episode_hits(eps, tg, half)
            eh_all += [(name, p, hv) for p, hv, _ in eh]
            el += [tg.hit[p] for p in eligible(pth, tg, half)]
        return eh_all, el
    eh, el = collect(None)
    u = float(np.mean(el)) if el else float("nan")
    n = len(eh)
    k = int(sum(x[2] for x in eh))
    d = k / n - u if n else float("nan")
    lo, hi = (boot_d([x[2] for x in eh], u, seed=seed, clusters=[x[1].year for x in eh]) if n
              else (float("nan"), float("nan")))
    p, used = float("nan"), 0
    if with_placebo and n:
        months = [q for q in pd.period_range(half[0], half[1], freq="M")]
        N = len(months)
        ge = 0
        for o in range(h + 12, N - h - 12 + 1):
            paths = {}
            for name, (path, first, tg) in units.items():
                v = path.reindex(months).values
                paths[name] = pd.Series(np.roll(v, o), index=pd.PeriodIndex(months, freq="M"))
            e2, _ = collect(paths)
            if not e2:
                continue
            used += 1
            if np.mean([x[2] for x in e2]) - u >= d - 1e-12:
                ge += 1
        p = (1 + ge) / (1 + used) if used else float("nan")
    return {"episodes": n, "hits": k, "hit_rate": k / n if n else float("nan"), "usual": u, "D": d, "ci": (lo, hi),
            "placebo_p": p, "placebo_offsets": used}


# ------------------------------------------------------------------ one situation, both halves
def halves(last):
    return {"design": SP.DESIGN, "second": (SP.SECOND_START, str(last))}


def run_situation(sit, scores, returns, last, with_placebo=True):
    """Main claim of both versions in both halves (raw placebo p; Holm is applied across situations by the caller)."""
    tkey, direction, h = sit["main"]
    tg = Target(returns[tkey], h, direction)
    res = {}
    for version in ("with", "without"):
        path, first = state_path(scores, SP.version_legs(sit, version))
        for hname, half in halves(last).items():
            res[(version, hname)] = evaluate(path, first, tg, half, h, with_placebo=with_placebo)
    return res


def target_avail(r, h, min_n=SP.MIN_WINDOWS):
    """Target-only fact (2.22 S2): at which start months a hit can be scored, from the PRESENCE of returns only (no
    value is used): the window m+1..m+h has every return, and at least min_n earlier windows were complete by m.
    -> (bool Series, first month with a line or None)."""
    ok = r.notna().values
    T = len(ok)
    win = np.zeros(T, bool)
    for m in range(T - h):
        win[m] = ok[m + 1:m + 1 + h].all()
    done = np.zeros(T, int)
    c = 0
    for m in range(T):
        j = m - h
        if j >= 0 and win[j]:
            c += 1
        done[m] = c
    line = done >= min_n
    first = r.index[int(np.argmax(line))] if line.any() else None
    return pd.Series(win & line, index=r.index), first


def trigger_facts(sit, scores, last, avail=None, line_start=None):
    """Trigger-only facts (2.1 step 3): no return VALUE is read. Counted = counted, switch-on in the half, window
    complete inside the half and (when `avail` is given: target_avail of the main target) a line and a complete window
    at the switch-on month (2.22 S2: the definition used everywhere)."""
    h = sit["main"][2]
    out = {}
    for version in ("with", "without"):
        path, first = state_path(scores, SP.version_legs(sit, version))
        eps = counted(episodes(path, first), h)
        for hname, half in halves(last).items():
            end = pd.Period(half[1], "M")
            c = [e for e in eps if e["counted"] and in_half(e["on"], half)]
            comp = [e for e in c if e["on"] + h <= end]
            ok = [e for e in comp if avail is None or bool(avail.get(e["on"], False))]
            N = int(sum(1 for p in path.index if in_half(p, half) and not np.isnan(path[p])))
            n_off = max(0, N - 2 * h - 24 + 1)
            out[(version, hname)] = {"first_scorable": str(first) if first is not None else None,
                                     "line_start": str(line_start) if line_start is not None else None,
                                     "scorable_months": N,
                                     "episodes": sum(1 for e in eps if in_half(e["on"], half) and not e["censored"]),
                                     "counted": len(c),
                                     "counted_complete": len(ok),
                                     "complete_without_line": len(comp) - len(ok),
                                     "min_attainable_p": (1.0 / (1 + n_off)) if n_off else float("nan"),
                                     "too_few": len(ok) < SP.MIN_EPISODES}
    return out
