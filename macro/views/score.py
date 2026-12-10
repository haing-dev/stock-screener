"""Scoring a view, chance and the labels (MONITOR_PROTOCOL.md 3.6, 3.7), the baselines B1 / B2 and the weighted
combination E2 (3.5, 3.12 items 7-10).

NOTHING in this module may be run on the real data outside the logged replay run T08 (runner --step replay
--i-am-the-logged-run T08). It is exercised on synthetic data by tests/views_smoke.py.

Definitions (3.6, 3.12 item 7):
- R_i(t, h) = the item's total return from month-end t to month-end t+h; full window = a return in each month t+1..t+h.
- M(t, h) = median of R_i over the level's items with a full window (at least 5 at A, 6 at B, else the start month is not
  scored at that level and horizon). U_i(t, h) = sign(R_i - M) in {+1, 0, -1}; NaN = not eligible.
- A call = a non-zero stance on an item with a full window (and M). Right: (stance > 0 and R > M) or (stance < 0 and
  R < M); R = M counts half.
- Base rate of a call on item i with sign s in a sample: among the sample's start months in which i has a full window and
  M exists, the share with R > M (s = +) or R < M (s = -), plus half the share with R = M.
- Edge = (right - sum of the calls' base rates) / calls. Score = 100 x (edge_6 + edge_12) / 2 (points).
Every quantity is a count-weighted sum over start months, so a bootstrap draw is a vector of counts c_t: the base rates
are recomputed inside each draw by the same formulas."""
import numpy as np
import pandas as pd

from . import registry as VR

# ================================================================== windows, medians, outcomes
def windows(returns, h):
    """R(t, h) on the returns' monthly index: prod(1 + r[t+1..t+h]) - 1 where all h returns are present."""
    r = returns.values.astype(float)
    T, n = r.shape
    out = np.full((T, n), np.nan)
    lg = np.log1p(r)
    for t in range(T - h):
        blk = lg[t + 1:t + h + 1]
        ok = ~np.isnan(blk).any(axis=0)
        out[t, ok] = np.expm1(blk[:, ok].sum(axis=0))
    return pd.DataFrame(out, index=returns.index, columns=returns.columns)


def outcome(returns, L, h):
    """-> (U, R, M): U DataFrame in {+1, 0, -1, NaN}; R the window returns; M the level median (NaN if too few items).
    U is exact at ties: with an odd number of items the median IS one item's return."""
    items = VR.LEVELS[L]
    R = windows(returns[items], h)
    cnt = R.notna().sum(axis=1)
    M = R.median(axis=1, skipna=True).where(cnt >= VR.MIN_MEDIAN[L])
    U = np.sign(R.sub(M, axis=0))
    return U, R, M


# ================================================================== the edge as count-weighted sums
class Parts:
    """Per-month arrays of one member at one horizon (start-month axis), for count-weighted sums."""

    def __init__(self, U, S):
        U = np.asarray(U, float)
        S = np.asarray(S, float)
        self.elig = ~np.isnan(U)
        Uz = np.where(self.elig, U, 0.0)
        self.hp = np.where(self.elig, (Uz + 1.0) / 2.0, 0.0)          # R > M -> 1, = -> 0.5, < -> 0
        self.hm = np.where(self.elig, (1.0 - Uz) / 2.0, 0.0)
        Sz = np.where(np.isnan(S), 0.0, S)
        self.cp = ((Sz > 0) & self.elig).astype(float)
        self.cm = ((Sz < 0) & self.elig).astype(float)
        self.right_t = (self.cp * self.hp + self.cm * self.hm).sum(axis=1)
        self.n_t = (self.cp + self.cm).sum(axis=1)
        self.ef = self.elig.astype(float)
        self.ehp = self.ef * self.hp
        self.ehm = self.ef * self.hm

    def edge(self, C):
        """C: (T,) or (D, T) count weights -> edge(s); NaN where no call."""
        C = np.atleast_2d(np.asarray(C, float))
        right = C @ self.right_t
        n = C @ self.n_t
        den = C @ self.ef
        with np.errstate(invalid="ignore", divide="ignore"):
            bp = np.where(den > 0, (C @ self.ehp) / np.where(den > 0, den, 1), 0.0)
            bm = np.where(den > 0, (C @ self.ehm) / np.where(den > 0, den, 1), 0.0)
            base = ((C @ self.cp) * bp).sum(axis=1) + ((C @ self.cm) * bm).sum(axis=1)
            e = np.where(n > 0, (right - base) / np.where(n > 0, n, 1), np.nan)
        return e

    def counts(self, w):
        w = np.asarray(w, float)
        return {"calls": float(w @ self.n_t), "right": float(w @ self.right_t),
                "call_months": int(((self.n_t > 0) & (w > 0)).sum())}


# ================================================================== samples, spells
def axis_months(returns, start=VR.SCORE_START):
    """Start-month axis of the replay (the bootstrap resamples it): 1975-01 to the last start month with a full 6-month
    window (the returns' last month minus 6); 12-month windows that have not ended simply hold no call."""
    m = returns.index
    last = returns.dropna(how="all").index[-1] - min(VR.HORIZONS)
    return m[(m >= pd.Period(start, "M")) & (m <= last)]


def sample_mask(axis, which, h, pub=None, live_start=None):
    a = np.asarray([p.ordinal for p in axis])
    if which == "all":
        return np.ones(len(axis), bool)
    if which == "first":
        return a + h <= pd.Period(VR.FIRST_HALF_END, "M").ordinal
    if which == "second":
        return a >= pd.Period(VR.SECOND_START, "M").ordinal
    if which == "clean":
        return a > pd.Period(pub, "M").ordinal
    if which == "live":
        return a >= pd.Period(live_start, "M").ordinal if live_start else np.zeros(len(axis), bool)
    raise ValueError(which)


def spells(U, S, mask):
    """Runs of consecutive start months (inside mask) with the same non-zero stance on the same item AND a call (full
    window and M), counted over all items."""
    U = np.asarray(U, float)
    S = np.asarray(S, float)
    call = (~np.isnan(U)) & (~np.isnan(S)) & (np.nan_to_num(S) != 0) & mask[:, None]
    n = 0
    for j in range(S.shape[1]):
        prev = None
        for t in range(S.shape[0]):
            v = S[t, j] if call[t, j] else None
            if v is not None and v != prev:
                n += 1
            prev = v
    return n


def eligibility(U6, U12, S6, S12, masks6, masks12):
    """M6 (3.7): in each mask pair (e.g. both halves), >= 60 start months with a call at each horizon and >= 3 spells at
    each horizon. -> (ok, detail)."""
    det = {}
    ok = True
    for name in masks6:
        for h, U, S, mk in ((6, U6, S6, masks6[name]), (12, U12, S12, masks12[name])):
            p = Parts(U, S)
            cm = int(((p.n_t > 0) & mk).sum())
            sp = spells(U, S, mk)
            det["%s|%d" % (name, h)] = {"call_months": cm, "calls": float(p.n_t[mk].sum()), "spells": sp}
            ok &= cm >= VR.MIN_CALL_MONTHS and sp >= VR.MIN_SPELLS
    return ok, det


# ================================================================== bootstrap
def stationary_counts(T, n, block, seed):
    """Count matrix (n x T) of a stationary bootstrap of T start months (mean block `block`), using the situations
    engine's index generator (macro.monitor.situations.portfolio._stationary_idx)."""
    from ..monitor.situations.portfolio import _stationary_idx
    idx = _stationary_idx(T, n, block, seed)
    flat = (idx + (np.arange(n, dtype=np.int64) * T)[:, None]).ravel()
    return np.bincount(flat, minlength=n * T).reshape(n, T).astype(np.float64)


def romano_wolf(T_obs, Tstar):
    """One-sided Romano-Wolf step-down. T_obs: {member: T}; Tstar: {member: (D,) centred studentised draws}.
    adjusted p of the k-th largest = (1 + #draws with max over members ranked k.. of T* >= T_(k)) / (D + 1), monotone."""
    names = sorted(T_obs, key=lambda k: (-T_obs[k], k))
    if not names:
        return {}
    D = len(next(iter(Tstar.values())))
    M = np.vstack([np.where(np.isnan(Tstar[k]), -np.inf, Tstar[k]) for k in names])     # (m, D)
    # suffix maxima: row k = max over members k..m-1
    suf = np.maximum.accumulate(M[::-1], axis=0)[::-1]
    out, run = {}, 0.0
    for k, nm in enumerate(names):
        p = (1.0 + float((suf[k] >= T_obs[nm]).sum())) / (D + 1.0)
        run = max(run, p)
        out[nm] = run
    return out


def holm(p):
    from ..monitor.situations.engine import holm as _h
    return _h(p)


# ================================================================== B1, B2, E2 (as-of, no look-ahead)
def b1_stance(returns, L, h, out_months):
    """B1 (3.12 item 9): item +1 at t if among all windows (s, s+h) with s + h <= t (item and M full) it beat M in more
    than 55% (ties half), -1 if fewer than 45%; at least 60 windows. -> DataFrame on out_months (NaN = no stance)."""
    U, _, _ = outcome(returns, L, h)
    Uv = U.values
    el = ~np.isnan(Uv)
    hp = np.where(el, (np.nan_to_num(Uv) + 1) / 2, 0.0)
    ce, ch = np.cumsum(el, axis=0), np.cumsum(hp, axis=0)
    pos = {p: k for k, p in enumerate(U.index)}
    out = np.full((len(out_months), U.shape[1]), np.nan)
    for j, t in enumerate(out_months):
        k = pos.get(t)
        if k is None or k - h < 0:
            continue
        n, s = ce[k - h], ch[k - h]                 # windows with s + h <= t: s <= t - h
        with np.errstate(invalid="ignore", divide="ignore"):
            sh = s / n
        st = np.where(n >= VR.B1_MIN, np.where(sh > VR.B1_UP, 1.0, np.where(sh < VR.B1_DOWN, -1.0, 0.0)), 0.0)
        if (n >= VR.B1_MIN).any():
            out[j] = st
    return pd.DataFrame(out, index=out_months, columns=VR.LEVELS[L])


def ridge(Z, y, lam):
    """argmin sum (y - a - Z b)^2 + lam * sum b^2 (intercept free). Z already standardised. -> (a, b)."""
    zc = Z - Z.mean(axis=0)
    yc = y - y.mean()
    b = np.linalg.solve(zc.T @ zc + lam * np.eye(Z.shape[1]), zc.T @ yc)
    a = y.mean() - Z.mean(axis=0) @ b
    return a, b


def b2_stance(returns, groups, L, h, out_months):
    """B2 (3.12 item 10): per item, ridge (penalty 10, standardised inputs, intercept free) of R_i - M on the eight
    group scores at the start month; fitted each December y on start months s with s + h <= December y and all eight
    scores present (>= 120); used for start months January..December of y + 1; stance +1 / -1 when the prediction is
    above / below 0.25 x the target's standard deviation in the fitting sample (ddof 0, like the standardisation)."""
    _, R, M = outcome(returns, L, h)
    Y = R.sub(M, axis=0)
    G = groups.reindex(R.index)[VR.B2_GROUPS]
    gok = G.notna().all(axis=1).values
    Gv = G.values.astype(float)
    out = pd.DataFrame(np.nan, index=out_months, columns=VR.LEVELS[L])
    ords = np.asarray([p.ordinal for p in R.index])
    years = sorted({p.year for p in out_months})
    for y1 in years:
        dec = pd.Period("%d-12" % (y1 - 1), "M").ordinal
        fit_rows = (ords + h <= dec) & gok
        tgt_months = [p for p in out_months if p.year == y1]
        for it in VR.LEVELS[L]:
            yv = Y[it].values
            rows = fit_rows & ~np.isnan(yv)
            if rows.sum() < VR.B2_MIN:
                continue
            Z = Gv[rows]
            mu, sd = Z.mean(axis=0), Z.std(axis=0)
            sd = np.where(sd > 0, sd, 1.0)
            a, b = ridge((Z - mu) / sd, yv[rows], VR.B2_PENALTY)
            bar = VR.B2_BAR * yv[rows].std()
            for p in tgt_months:
                k = R.index.get_loc(p) if p in R.index else None
                if k is None or not gok[k]:
                    continue
                pred = a + ((Gv[k] - mu) / sd) @ b
                out.loc[p, it] = 1.0 if pred > bar else (-1.0 if pred < -bar else 0.0)
    return out


def asof_scores(U6, U12, S, axis):
    """E2 as-of score of one view at every t of `axis` (3.5 M3): the average of the 6-month edge over calls with
    s + 6 <= t and the 12-month edge over calls with s + 12 <= t, base rates on start months whose window ended by t;
    NaN unless >= 60 start months with a 12-month call whose window ended by t. U6, U12, S: arrays on the axis."""
    out = np.full(len(axis), np.nan)
    acc = {}
    for h, U in ((6, U6), (12, U12)):
        p = Parts(U, S)
        acc[h] = {k: np.cumsum(v, axis=0) for k, v in (("right", p.right_t), ("n", p.n_t), ("ef", p.ef),
                                                        ("ehp", p.ehp), ("ehm", p.ehm), ("cp", p.cp), ("cm", p.cm),
                                                        ("cmonth", (p.n_t > 0).astype(float)))}
    for k in range(len(axis)):
        es = []
        for h in (6, 12):
            j = k - h
            if j < 0:
                es = None
                break
            a = acc[h]
            n = a["n"][j]
            if h == 12 and a["cmonth"][j] < VR.E2_MIN_MONTHS:
                es = None
                break
            if n <= 0:
                es = None
                break
            den = a["ef"][j]
            with np.errstate(invalid="ignore", divide="ignore"):
                bp = np.where(den > 0, a["ehp"][j] / np.where(den > 0, den, 1), 0.0)
                bm = np.where(den > 0, a["ehm"][j] / np.where(den > 0, den, 1), 0.0)
            base = (a["cp"][j] * bp).sum() + (a["cm"][j] * bm).sum()
            es.append((a["right"][j] - base) / n)
        if es is not None:
            out[k] = 100.0 * (es[0] + es[1]) / 2.0
    return out


def asof_ready(U12, S, axis):
    """First-month facts of E2 from call counts only: at each t, the number of start months with a 12-month call whose
    window ended by t (no right / wrong is read)."""
    p = Parts(U12, S)
    c = np.cumsum((p.n_t > 0).astype(float))
    out = np.zeros(len(axis))
    for k in range(len(axis)):
        out[k] = c[k - 12] if k >= 12 else 0
    return out


def combine_weighted(stances, has, weights, e1_stance):
    """E2 (3.5): stances {v: (T, n) int}, has {v: (T,) bool}, weights {v: (T,) w >= 0}; e1_stance (T, n).
    m = sum_{v: has, w > 0} w * stance / 2 / sum w; same cuts; E2 = E1 where fewer than three views have w > 0 (and
    where no view with w > 0 has a stance). -> (stance (T, n), m (T, n))."""
    vs = list(stances)
    T, n = e1_stance.shape
    num = np.zeros((T, n))
    den = np.zeros(T)
    npos = np.zeros(T, int)
    for v in vs:
        w = np.nan_to_num(np.maximum(0.0, weights[v]))
        npos += (w > 0).astype(int)
        use = has[v] & (w > 0)
        num += np.where(use[:, None], w[:, None] * stances[v] / 2.0, 0.0)
        den += np.where(use, w, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = num / den[:, None]
    st = np.where(m >= VR.E_CUT, 1, np.where(m <= -VR.E_CUT, -1, 0))
    fall = (npos < VR.E2_MIN_VIEWS) | (den <= 0)
    st[fall] = e1_stance[fall]
    m[fall] = np.nan
    return st, m


# ================================================================== descriptive lines per member
def describe(U, R, S, mask):
    """Plain hit rate, calls, start months with a call, mean Spearman rank correlation of stance and R by month, mean
    (+ items minus - items) return. Descriptive only."""
    p = Parts(U, S)
    w = mask.astype(float)
    c = p.counts(w)
    S = np.asarray(S, float)
    Rv = np.asarray(R, float)
    rc, spread = [], []
    for t in np.where(mask)[0]:
        ok = ~np.isnan(S[t]) & ~np.isnan(Rv[t]) & ~np.isnan(np.asarray(U, float)[t])
        if ok.sum() >= 3 and np.nanstd(S[t][ok]) > 0:
            a = pd.Series(S[t][ok]).rank().values
            b = pd.Series(Rv[t][ok]).rank().values
            if a.std() > 0 and b.std() > 0:
                rc.append(float(np.corrcoef(a, b)[0, 1]))
        pl, mi = ok & (S[t] > 0), ok & (S[t] < 0)
        if pl.any() and mi.any():
            spread.append(float(Rv[t][pl].mean() - Rv[t][mi].mean()))
    return {"hit_rate": c["right"] / c["calls"] if c["calls"] else float("nan"), "calls": c["calls"],
            "call_months": c["call_months"], "rank_corr": float(np.mean(rc)) if rc else float("nan"),
            "plus_minus": float(np.mean(spread)) if spread else float("nan")}


# ================================================================== the replay of one level
def replay_level(L, returns, members, views_dated, kinds, live_start=None, draws=VR.DRAWS, seed=VR.SEED,
                 blocks=VR.BLOCKS, placebo_n=VR.PLACEBO_N, faber=None, log=print):
    """members: {name: {6: DataFrame stance, 12: DataFrame stance}} on any month index (reindexed to the axis);
    kinds: {name: 'view' | 'B1' | 'B2' | 'E1' | 'E2'}; views_dated: {name: 'YYYY-MM'} for dated views.
    -> dict of results per member and the families. Labels exactly as 3.7."""
    axis = axis_months(returns)
    U, Rw = {}, {}
    for h in VR.HORIZONS:
        u, r, _ = outcome(returns, L, h)
        U[h], Rw[h] = u.reindex(axis).values, r.reindex(axis).values
    Tn = len(axis)
    masks = {h: {s: sample_mask(axis, s, h, live_start=live_start) for s in ("all", "first", "second", "live")}
             for h in VR.HORIZONS}
    S = {nm: {h: m[h].reindex(axis).values.astype(float) for h in VR.HORIZONS} for nm, m in members.items()}
    parts = {nm: {h: Parts(U[h], S[nm][h]) for h in VR.HORIZONS} for nm in members}
    res = {"level": L, "axis": [str(axis[0]), str(axis[-1])], "members": {}, "notes": [VR.REPLAY_NOTE]}
    for nm in members:
        r = {"kind": kinds[nm]}
        for s in ("all", "first", "second", "live"):
            w6, w12 = masks[6][s].astype(float), masks[12][s].astype(float)
            e6 = float(parts[nm][6].edge(w6)[0])
            e12 = float(parts[nm][12].edge(w12)[0])
            r["score_" + s] = 100.0 * (e6 + e12) / 2.0 if (e6 == e6 and e12 == e12) else float("nan")
            r["edge6_" + s], r["edge12_" + s] = e6, e12
            r["describe_" + s] = {h: describe(U[h], Rw[h], S[nm][h], masks[h][s]) for h in VR.HORIZONS}
        ok, det = eligibility(U[6], U[12], S[nm][6], S[nm][12], {k: masks[6][k] for k in ("first", "second")},
                              {k: masks[12][k] for k in ("first", "second")})
        r["eligible"], r["eligibility"] = ok, det
        res["members"][nm] = r
    # bootstrap draws (shared by every member and both families), two block lengths
    boots = {}
    for b in blocks:
        C = stationary_counts(Tn, draws, b, seed)
        boots[b] = {}
        for nm in members:
            w6 = C * masks[6]["all"][None, :]
            w12 = C * masks[12]["all"][None, :]
            sc = 100.0 * (parts[nm][6].edge(w6) + parts[nm][12].edge(w12)) / 2.0
            boots[b][nm] = sc
        # clean months: the same draws restricted to clean start months
        for nm, pub in views_dated.items():
            if nm not in members:
                continue
            ck = {h: sample_mask(axis, "clean", h, pub=pub) for h in VR.HORIZONS}
            sc = 100.0 * (parts[nm][6].edge(C * ck[6][None, :]) + parts[nm][12].edge(C * ck[12][None, :])) / 2.0
            boots[b]["clean:" + nm] = sc
            if faber and nm == faber[0]:
                Sf = {h: S[nm][h].copy() for h in VR.HORIZONS}
                keep = [VR.LEVELS[L].index(i) for i in faber[1]]
                for h in VR.HORIZONS:
                    drop = [j for j in range(Sf[h].shape[1]) if j not in keep]
                    Sf[h][:, drop] = np.where(np.isnan(Sf[h][:, drop]), np.nan, 0.0)
                pf = {h: Parts(U[h], Sf[h]) for h in VR.HORIZONS}
                res["members"][nm]["faber_parts"] = True
                boots[b]["clean_faber:" + nm] = 100.0 * (pf[6].edge(C * ck[6][None, :]) + pf[12].edge(C * ck[12][None, :])) / 2.0
                if b == blocks[0]:
                    e6 = float(pf[6].edge(ck[6].astype(float))[0])
                    e12 = float(pf[12].edge(ck[12].astype(float))[0])
                    res["members"][nm]["clean_faber_score"] = 100.0 * (e6 + e12) / 2.0
        del C
    # families: ahead / behind (Romano-Wolf), per block, larger p decides
    fam = [nm for nm in members if (kinds[nm] == "view" and res["members"][nm]["eligible"]) or kinds[nm] in ("B2", "E1", "E2")]
    left_out = {}
    for direction in ("ahead", "behind"):
        sign = 1.0 if direction == "ahead" else -1.0
        padj = {}
        for b in blocks:
            Tobs, Tst = {}, {}
            for nm in fam:
                sc = sign * res["members"][nm]["score_all"]
                bs = sign * boots[b][nm]
                sd = float(np.nanstd(bs, ddof=1)) if np.isfinite(bs).sum() > 1 else float("nan")
                if not (sc == sc) or not (sd == sd) or sd <= 0:
                    left_out[nm] = "score or sd* not computable"
                    continue
                Tobs[nm] = sc / sd
                Tst[nm] = (bs - sc) / sd
                res["members"][nm]["sd_star_%d" % b] = sd
            res["family_size_%s_%d" % (direction, b)] = len(Tobs)
            if len(Tobs) < 2:
                res["family_note_%s_%d" % (direction, b)] = "fewer than two members with a score: not tested"
                continue
            padj[b] = romano_wolf(Tobs, Tst)
        for nm in fam:
            ps = [padj[b][nm] for b in blocks if b in padj and nm in padj[b]]
            res["members"][nm]["p_%s" % direction] = max(ps) if len(ps) == len(blocks) else float("nan")
            for b in blocks:
                res["members"][nm]["p_%s_%d" % (direction, b)] = padj.get(b, {}).get(nm, float("nan"))
    res["left_out"] = left_out
    for nm in members:
        r = res["members"][nm]
        # 90% interval of the all-months score (basic interval from the block-24 draws, centred)
        bs = boots[blocks[0]][nm]
        sc = r["score_all"]
        if sc == sc and np.isfinite(bs).sum() > 10:
            d = bs[np.isfinite(bs)] - sc
            r["ci90"] = (sc - float(np.percentile(d, 95)), sc - float(np.percentile(d, 5)))
        else:
            r["ci90"] = (float("nan"), float("nan"))
        r["label"] = label(r, nm in fam)
    # clean-months family (Holm), dated views with >= 120 clean start months with a full 12-month window
    clean_p = {}
    for nm, pub in views_dated.items():
        if nm not in members:
            continue
        r = res["members"][nm]
        ck = {h: sample_mask(axis, "clean", h, pub=pub) for h in VR.HORIZONS}
        n12 = int((ck[12] & ~np.isnan(U[12]).all(axis=1)).sum())
        r["clean_months_12"] = n12
        if n12 < VR.MIN_CLEAN_MONTHS:
            r["clean_label"] = "too few clean months"
            continue
        e6 = float(parts[nm][6].edge(ck[6].astype(float))[0])
        e12 = float(parts[nm][12].edge(ck[12].astype(float))[0])
        cs = 100.0 * (e6 + e12) / 2.0
        r["clean_score"] = cs
        ok, det = eligibility(U[6], U[12], S[nm][6], S[nm][12], {"clean": ck[6]}, {"clean": ck[12]})
        r["clean_eligibility"] = det
        bs = boots[blocks[0]]["clean:" + nm]
        if cs == cs and np.isfinite(bs).sum() > 10:
            d = bs[np.isfinite(bs)] - cs
            r["clean_ci90"] = (cs - float(np.percentile(d, 95)), cs - float(np.percentile(d, 5)))
        if not ok:
            r["clean_label"] = "too few calls"
            continue
        ps = []
        for b in blocks:
            bs = boots[b]["clean:" + nm]
            sd = float(np.nanstd(bs, ddof=1))
            if not (cs == cs) or not (sd == sd) or sd <= 0:
                ps = []
                break
            Tc = cs / sd
            Ts = (bs - cs) / sd
            ps.append((1.0 + float(np.sum(np.where(np.isnan(Ts), -np.inf, Ts) >= Tc))) / (len(bs) + 1.0))
        clean_p[nm] = max(ps) if ps else float("nan")
        r["clean_p_raw"] = clean_p[nm]
    adj = holm(clean_p) if clean_p else {}
    for nm, p in adj.items():
        r = res["members"][nm]
        r["clean_p_holm"] = p
        if p < 0.05 and r["clean_score"] > 0:
            r["clean_label"] = "held up after it was published"
        elif r["clean_score"] <= 0:
            r["clean_label"] = "did not hold up"
        else:
            r["clean_label"] = "undecided after publication"
    # placebo (printed; no label depends on it)
    rng = np.random.default_rng(seed)
    n_items = len(VR.LEVELS[L])
    perms = [rng.permutation(n_items) for _ in range(placebo_n)]
    for nm in members:
        if kinds[nm] == "E2" or kinds[nm] == "E1":
            continue
        sc = res["members"][nm]["score_all"]
        if not (sc == sc):
            res["members"][nm]["placebo_p"] = float("nan")
            continue
        cnt = 0
        for pi in perms:
            pp6 = Parts(U[6], S[nm][6][:, pi])
            pp12 = Parts(U[12], S[nm][12][:, pi])
            e6 = pp6.edge(masks[6]["all"].astype(float))[0]
            e12 = pp12.edge(masks[12]["all"].astype(float))[0]
            s2 = 100.0 * (e6 + e12) / 2.0
            cnt += int(s2 == s2 and s2 >= sc)
        res["members"][nm]["placebo_p"] = (1.0 + cnt) / (placebo_n + 1.0)
    # 3.10 "counted": non-zero stances on items without a full window (no return in some month of the window)
    for nm in members:
        res["members"][nm]["stances_without_full_window"] = {
            h: int(((np.nan_to_num(S[nm][h]) != 0) & ~np.isnan(S[nm][h]) & np.isnan(Rw[h])).sum()) for h in VR.HORIZONS}
    res["flags"] = flags_310(res["members"], kinds)
    for nm, r in res["members"].items():                     # 3.7 / 3.10 words printed beside the labels
        r["label_words"] = VR.HINDSIGHT
        if r["label"] == "ahead of chance (replay)" and r.get("placebo_p", 0.0) >= 0.10:
            r["placebo_note"] = "the item choice may not matter"
    return res


def flags_310(mem, kinds):
    """3.10's plain-words rows, from the all-months scores (CHECK_VIEWS_CODE S3): written by the code, so the write-up
    copies them rather than picks them."""
    sc = lambda k: mem[k]["score_all"] if k in mem else float("nan")
    views = [k for k in mem if kinds.get(k) == "view"]
    vs = [sc(k) for k in views if sc(k) == sc(k)]
    out = {}
    b2, b1, e1, e2 = sc("B2"), sc("B1"), sc("E1"), sc("E2")
    if b2 == b2 and vs:
        out["b2_above_every_view"] = bool(b2 > max(vs))
        out["b2_text"] = ("B2 (the machine) scored above every investor view: printed in plain words; nothing changes"
                          if b2 > max(vs) else "B2 (the machine) did not score above every investor view")
    else:
        out["b2_text"] = "B2 vs the views: not computed"
    if b1 == b1:
        out["b1_above_e1"] = bool(e1 == e1 and b1 > e1)
        out["b1_above_every_view"] = bool(vs and b1 > max(vs))
        out["b1_text"] = ("B1 (the standing ranking) scored above %s: printed in plain words; nothing changes" % (
            "E1 and every view" if out["b1_above_e1"] and out["b1_above_every_view"] else
            "E1" if out["b1_above_e1"] else "every view") if (out["b1_above_e1"] or out["b1_above_every_view"])
            else "B1 scored neither above E1 nor above every view")
    else:
        out["b1_text"] = "B1: not computed"
    if e2 == e2 and e1 == e1:
        out["e2_vs_e1"] = "above" if e2 > e1 else "below" if e2 < e1 else "equal"
        out["e2_text"] = "E2 scored %s E1 on the replay: printed; the headline stays E1 until the first live review" % (
            {"above": "above", "below": "below", "equal": "the same as"}[out["e2_vs_e1"]])
    else:
        out["e2_text"] = "E2 vs E1: not computed"
    return out


def label(r, in_family):
    """3.7 labels."""
    if r["kind"] == "view" and not r["eligible"]:
        return "too few calls"
    if not in_family:
        return "not tested"
    sa, s1, s2 = r["score_all"], r["score_first"], r["score_second"]
    pa, pb = r.get("p_ahead", float("nan")), r.get("p_behind", float("nan"))
    if not (sa == sa):
        return "undecided (not computed)"
    if pa == pa and pa < 0.05 and sa > 0 and s1 > 0 and s2 > 0:
        return "ahead of chance (replay)"
    if pb == pb and pb < 0.05 and sa < 0 and s1 < 0 and s2 < 0:
        return "behind chance (replay)"
    return "undecided"
