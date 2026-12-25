"""Referee's cross-sectional simulation of the reading rule (OPEN-R) as written: a desk of companies, scores,
the portfolio rule of registration section 7, random books dealt inside size thirds, the figures-only book,
the size-matched line. Invented data only.

  python3 -I ref_r.py WORLD [paths] [seed]     -> prints one block
"""
import sys
import numpy as np

N_CO = 169
N_BOOK = 40
B = 200            # random books per kind (the rule says 1,000; 200 keeps the run short, place in steps of 0.005)
T = 120
PRE = 12


NG = 3


def thirds(lsz):
    n = len(lsz)
    if NG != 3:
        order = np.argsort(-lsz)
        g = np.empty(n, int)
        for j, part in enumerate(np.array_split(order, NG)):
            g[part] = j
        return g
    order = np.argsort(-lsz)
    g = np.empty(n, int)
    a = -(-n // 3)
    b = -(-(n - a) // 2)
    g[order[:a]] = 0
    g[order[a:a + b]] = 1
    g[order[a + b:]] = 2
    return g


def x_of(v):
    """rank with ties at the mean rank, r = (rank-1)/(n-1), x = 2r-1, then standardised and cut at 3."""
    n = len(v)
    order = np.argsort(v, kind="stable")
    rk = np.empty(n)
    rk[order] = np.arange(1, n + 1)
    vs = v[order]
    i = 0
    while i < n:                                   # mean rank for ties
        j = i
        while j + 1 < n and vs[j + 1] == vs[i]:
            j += 1
        if j > i:
            rk[order[i:j + 1]] = 0.5 * (i + 1 + j + 1)
        i = j + 1
    x = 2 * (rk - 1) / (n - 1) - 1
    s = x.std()
    if s == 0:
        return np.zeros(n)
    return np.clip((x - x.mean()) / s, -3, 3)


def ar1(rng, n, T, rho):
    out = np.empty((T, n))
    out[0] = rng.standard_normal(n)
    for t in range(1, T):
        out[t] = rho * out[t - 1] + np.sqrt(1 - rho * rho) * rng.standard_normal(n)
    return out


def build(held, S, vol):
    """one scan of the portfolio rule for K books at once. held: K x n bool; S: K x n scores."""
    K, n = S.shape
    order = np.argsort(-S, axis=1, kind="stable")
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.broadcast_to(np.arange(n), (K, n)).copy(), axis=1)
    kept = held & (rank < 2 * N_BOOK)
    prio = np.where(kept, -1, rank)
    sel = np.argpartition(prio, N_BOOK - 1, axis=1)[:, :N_BOOK]
    new = np.zeros((K, n), bool)
    np.put_along_axis(new, sel, True, axis=1)
    raw = np.where(new, np.maximum(S, 0.05) / vol[None, :], 0.0)
    w = raw / raw.sum(1, keepdims=True)
    for _ in range(12):
        over = w > 0.05 + 1e-12
        if not over.any():
            break
        exc = np.where(over, w - 0.05, 0.0).sum(1, keepdims=True)
        w = np.where(over, 0.05, w)
        free = new & ~over & (w < 0.05 - 1e-12)
        base = np.where(free, w, 0.0)
        w = w + exc * base / np.maximum(base.sum(1, keepdims=True), 1e-300)
    return new, w


def nw_t(d):
    Tn = len(d)
    m = d.mean()
    e = d - m
    g0 = (e * e).sum() / Tn
    g1 = (e[1:] * e[:-1]).sum() / Tn
    v = max(g0 * Tn / (Tn - 1.0), g0 + g1)
    return m / np.sqrt(v / Tn)


WORLDS = {
    # name: dict of settings. All have NO skill unless alpha_* is set.
    "plain": dict(),
    "real": dict(unequal=True, fat=True),
    "style": dict(unequal=True, fat=True, sd_c=0.015),
    "style_start10": dict(unequal=True, fat=True, sd_c=0.015, wts=(10, 70, 10, 10)),
    "size0": dict(unequal=True, fat=True, sd_s=0.010, lean=0.6),
    "size0_start10": dict(unequal=True, fat=True, sd_s=0.010, lean=0.6, wts=(10, 70, 10, 10)),
    "sizeprem": dict(unequal=True, fat=True, sd_s=0.010, mu_s=0.0025, lean=0.6),
    "mega": dict(unequal=True, fat=True, sd_s=0.010, mega=0.008, lean=0.6, skew=True),
    "drift": dict(unequal=True, fat=True, drift_sd=0.005),
    "all0": dict(unequal=True, fat=True, sd_c=0.015, sd_s=0.010, lean=0.6, drift_sd=0.003),
    "figskill": dict(unequal=True, fat=True, sd_c=0.015, alpha_f=0.003),
    "figskill_start10": dict(unequal=True, fat=True, sd_c=0.015, alpha_f=0.003, wts=(10, 70, 10, 10)),
    "pskill": dict(unequal=True, fat=True, sd_c=0.015, sd_s=0.010, lean=0.6, alpha_p=0.003),
    "allskill": dict(unequal=True, fat=True, sd_c=0.015, sd_s=0.010, lean=0.6, alpha_p=0.003, alpha_f=0.003),
    "mega2": dict(unequal=True, fat=True, sd_s=0.010, mega=0.02, lean=0.8, skew=True),
    "megaonly": dict(unequal=True, fat=True, mega=0.02, lean=0.8, skew=True),
    "small": dict(unequal=True, fat=True, sd_c=0.015, sd_s=0.010, lean=0.6, n=42),
}


def one_path(rng, cfg):
    global N_BOOK
    n = cfg.get("n", N_CO)
    N_BOOK = 40 if n >= 160 else int(round(n / 4))
    wts = np.array(cfg.get("wts", (40, 40, 10, 10)), float) / 100.0
    lsz = rng.standard_normal(n)
    if cfg.get("skew"):
        lsz = np.where(lsz > 1, 1 + 2.0 * (lsz - 1), lsz)          # a long right tail: a few giants
    g = thirds(lsz)
    c = rng.standard_normal(n)
    sig = 0.10 * np.exp(-0.2 * np.clip(lsz, -3, 3) + 0.25 * rng.standard_normal(n)) if cfg.get("unequal") \
        else np.full(n, 0.10)
    TT = PRE + T
    e = rng.standard_t(3, size=(TT, n)) / np.sqrt(3.0) if cfg.get("fat") else rng.standard_normal((TT, n))
    m = 0.01 + 0.05 * rng.standard_normal(TT)
    fs = cfg.get("mu_s", 0.0) + cfg.get("sd_s", 0.0) * rng.standard_normal(TT)
    fc = cfg.get("sd_c", 0.0) * rng.standard_normal(TT)
    r = m[:, None] + fs[:, None] * lsz[None, :] + fc[:, None] * c[None, :] + sig[None, :] * e
    r = r + cfg.get("drift_sd", 0.0) * rng.standard_normal(n)[None, :]
    if cfg.get("mega"):
        top = np.argsort(-lsz)[:10]
        r[:, top] += cfg["mega"]
    r = np.maximum(r, -0.95)
    lean = cfg.get("lean", 0.0)
    aF = ar1(rng, n, T, 0.95)
    aP = ar1(rng, n, T, 0.90)
    aJ = ar1(rng, n, T, 0.90)
    aS = ar1(rng, n, T, 0.90)
    perm_fixed = [np.argsort(rng.random((B, (g == k).sum())), axis=1) for k in range(NG)]
    idx = [np.where(g == k)[0] for k in range(NG)]
    K = 2 + 2 * B
    held = np.zeros((K, n), bool)
    wprev = np.zeros((K, n))
    ret = np.empty((T, K))
    exc = np.empty((T, K))
    cost = np.empty((T, K))
    leanstat = np.empty(T)
    pos = np.zeros(n)
    for k in range(NG):
        o = np.argsort(lsz[idx[k]])
        pos[idx[k][o]] = np.arange(len(o)) / (len(o) - 1.0)
    sp = np.empty((T, K))
    for t in range(T):
        hist = r[t:t + PRE]                                  # the 12 months before the scan
        vol = hist.std(0, ddof=1)
        vol = np.maximum(vol, 0.5 * np.median(vol))
        zF = x_of(0.7 * c + np.sqrt(1 - 0.49) * aF[t])
        praw = lean * lsz + np.sqrt(1 - lean * lean) * aP[t]
        cut = np.quantile(praw, 0.43)
        cnt = np.where(praw <= cut, 0.0, np.ceil((praw - cut) * 4))   # a count with 43% zeros
        zP = x_of(cnt)
        zJ = x_of(aJ[t])
        zS = x_of(aS[t])
        comb = wts[0] * zP + wts[1] * zF + wts[2] * zJ + wts[3] * zS
        S = np.empty((K, n))
        S[0] = comb
        S[1] = zF
        for k in range(NG):
            vals = comb[idx[k]]
            p = np.argsort(rng.random((B, len(vals))), axis=1)
            S[2:2 + B, idx[k]] = vals[p]
            S[2 + B:, idx[k]] = vals[perm_fixed[k]]
        held, w = build(held, S, vol)
        rt = r[PRE + t].copy()
        if cfg.get("alpha_f"):
            rt = rt + cfg["alpha_f"] * zF
        if cfg.get("alpha_p"):
            rt = rt + cfg["alpha_p"] * zP
        ret[t] = w @ rt
        third_ret = np.array([rt[idx[k]].mean() for k in range(NG)])
        share = np.stack([w[:, idx[k]].sum(1) for k in range(NG)], axis=1)
        exc[t] = ret[t] - share @ third_ret
        cost[t] = 0.001 * np.abs(w - wprev).sum(1)
        wprev = w
        sp[t] = w @ pos
        leanstat[t] = (w[0] * lsz).sum() - (w[2:2 + B] * lsz[None, :]).sum(1).mean()
    cum = np.cumsum(np.log1p(ret), axis=0)
    looks = np.arange(12, T + 1, 12)
    out = {}
    out["place_redeal"] = np.array([(cum[L - 1, 2:2 + B] < cum[L - 1, 0]).mean() for L in looks])
    out["place_fixed"] = np.array([(cum[L - 1, 2 + B:] < cum[L - 1, 0]).mean() for L in looks])
    out["place_shadow"] = np.array([(cum[L - 1, 2:2 + B] < cum[L - 1, 1]).mean() for L in looks])
    d = (exc[:, 0] - cost[:, 0]) - (exc[:, 1] - cost[:, 1])
    out["t"] = np.array([nw_t(d[:L]) for L in looks])
    dg = exc[:, 0] - exc[:, 1]
    out["t_gross"] = np.array([nw_t(dg[:L]) for L in looks])
    # the same with total returns in place of excess (no size-matched line), to see what the line does
    dr = (ret[:, 0] - cost[:, 0]) - (ret[:, 1] - cost[:, 1])
    out["t_raw"] = np.array([nw_t(dr[:L]) for L in looks])
    out["turn"] = np.array([cost[1:, 0].mean(), cost[1:, 1].mean(), cost[1:, 2:2 + B].mean(), cost[1:, 2 + B:].mean()]) / 0.001
    out["lean"] = leanstat.mean()
    cs = np.cumsum(sp, axis=0)
    out["flag"] = np.array([(cs[L - 1, 2:2 + B] < cs[L - 1, 0]).mean() >= 0.95 for L in looks])
    out["ann"] = np.array([12 * exc[:, 0].mean(), 12 * exc[:, 1].mean(), 12 * d.mean(),
                           np.sqrt(12) * d.std(ddof=1), 12 * (ret[:, 0].mean() - ret[:, 2:2 + B].mean())])
    return out


def main():
    global NG
    world = sys.argv[1]
    NG = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    paths = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 9100
    cfg = WORLDS[world]
    rng = np.random.default_rng(seed + (abs(hash(world)) % 1000 if False else sum(map(ord, world))))
    res = [one_path(rng, cfg) for _ in range(paths)]
    P = np.array([x["place_redeal"] for x in res])
    PF = np.array([x["place_fixed"] for x in res])
    PS = np.array([x["place_shadow"] for x in res])
    Tt = np.array([x["t"] for x in res])
    Tg = np.array([x["t_gross"] for x in res])
    Tr = np.array([x["t_raw"] for x in res])
    turn = np.mean([x["turn"] for x in res], axis=0)
    FL = np.array([x["flag"] for x in res])
    ann = np.mean([x["ann"] for x in res], axis=0)
    print("\nWORLD %s  %s  | %d runs, %d random books a kind | %d size groups" % (world, cfg, paths, B, NG))
    print("  traded value a month (share of the book, one way x2): book %.2f, figures book %.2f, random re-dealt %.2f, random fixed deal %.2f"
          % tuple(turn))
    print("  mean a year: book excess %+.2f%%, figures-book excess %+.2f%%, book minus figures after costs %+.2f%% (sd %.1f%%), book minus mean random book %+.2f%%; book's size lean over the random books %+.2f"
          % (100 * ann[0], 100 * ann[1], 100 * ann[2], 100 * ann[3], 100 * ann[4], np.mean([x["lean"] for x in res])))

    def line(name, hit):
        print("  %-58s reading 1: %5.1f%% | 5: %5.1f%% | 10: %5.1f%% | at one or more of ten: %5.1f%%" % (
            name, 100 * hit[:, 0].mean(), 100 * hit[:, 4].mean(), 100 * hit[:, 9].mean(), 100 * hit.any(1).mean()))
    line("A place >= 0.95 (re-dealt every scan, as proposed)", P >= 0.95)
    line("A place <= 0.05 (re-dealt)", P <= 0.05)
    line("A place >= 0.95 (one fixed deal for the record)", PF >= 0.95)
    line("A place <= 0.05 (fixed deal)", PF <= 0.05)
    line("figures book: place >= 0.95 (re-dealt)", PS >= 0.95)
    line("B t >= 2.0 (after costs, one lag)", Tt >= 2.0)
    line("B t <= -2.0", Tt <= -2.0)
    line("B t >= 2.0 before costs", Tg >= 2.0)
    line("B t >= 2.0 without the size-matched line", Tr >= 2.0)
    line("label AHEAD (as proposed)", (P >= 0.95) & (Tt >= 2.0))
    line("label AHEAD with the fixed deal", (PF >= 0.95) & (Tt >= 2.0))
    line("label 'ahead of chance; figures did as well'", (P >= 0.95) & (Tt < 2.0))
    line("label BEHIND (as proposed)", (P <= 0.05) & (Tt <= -2.0))
    line("place <= 0.05 and t > -2.0 (no label of its own)", (P <= 0.05) & (Tt > -2.0))
    line("words 'leans to the largest companies' printed", FL)
    line("label AHEAD without those words", (P >= 0.95) & (Tt >= 2.0) & ~FL)
    line("label AHEAD with those words", (P >= 0.95) & (Tt >= 2.0) & FL)
    two = (P[:, 1:] <= 0.05) & (Tt[:, 1:] <= -2.0) & (P[:, :-1] <= 0.05) & (Tt[:, :-1] <= -2.0)
    print("  %-58s %5.1f%%" % ("BEHIND at two readings in a row, within ten", 100 * two.any(1).mean()))


if __name__ == "__main__":
    main()
