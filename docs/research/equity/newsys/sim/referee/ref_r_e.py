"""Referee's cross-sectional simulation, second form: the reading rule as in 'the text to register'.
Size groups (thirds as proposed, or groups of 8 from the top), random books of two kinds side by side
(dealt again at every scan, as proposed; and with one fixed random number per company, as in the text to
register), the registered t, sizes that wander so that companies change group. Invented data only.

  python3 -I ref_r_e.py WORLD paths seed GROUPS     GROUPS: 3 = thirds, 8 = groups of 8
"""
import sys
import numpy as np

N_CO = 169
B = 200
T = 120
PRE = 12
GROUPS = 8


def size_groups(lsz):
    n = len(lsz)
    order = np.argsort(-lsz, kind="stable")
    g = np.empty(n, int)
    if GROUPS == 3:
        a = -(-n // 3)
        b = -(-(n - a) // 2)
        g[order[:a]] = 0
        g[order[a:a + b]] = 1
        g[order[a + b:]] = 2
        return g, 3
    k = n // GROUPS
    rest = n - k * GROUPS
    ng = k + (1 if rest >= GROUPS // 2 else 0)
    ng = max(ng, 1)
    for j in range(ng):
        g[order[j * GROUPS:(j + 1) * GROUPS]] = j
    g[order[ng * GROUPS:]] = ng - 1          # fewer than half a group left: they join the last group
    return g, ng


def x_of(v):
    n = len(v)
    order = np.argsort(v, kind="stable")
    rk = np.empty(n)
    rk[order] = np.arange(1, n + 1)
    vs = v[order]
    i = 0
    while i < n:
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


def build(held, S, vol, N_BOOK):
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


def t_reg(d):
    Tn = len(d)
    m = d.mean()
    e = d - m
    g0 = (e * e).sum() / Tn
    g1 = (e[1:] * e[:-1]).sum() / Tn
    v = max(g0 * Tn / (Tn - 1.0), g0 + g1)
    if v <= 0:
        return 0.0
    return m / np.sqrt(v / Tn)


BASE = dict(unequal=True, fat=True, walk=0.05)
WORLDS = {
    "plain": dict(),
    "plainwalk": dict(walk=0.05),
    "real": dict(BASE),
    "style": dict(BASE, sd_c=0.015),
    "size0": dict(BASE, sd_s=0.010, lean=0.6),
    "sizeprem": dict(BASE, sd_s=0.010, mu_s=0.0025, lean=0.6),
    "mega": dict(BASE, sd_s=0.010, mega=0.008, lean=0.6, skew=True),
    "mega2": dict(BASE, sd_s=0.010, mega=0.02, lean=0.8, skew=True),
    "megavol": dict(BASE, sd_s=0.010, megasd=0.04, lean=0.8, skew=True),
    "drift": dict(BASE, drift_sd=0.005),
    "all0": dict(BASE, sd_c=0.015, sd_s=0.010, megasd=0.03, lean=0.7, drift_sd=0.003, skew=True),
    "figskill": dict(BASE, sd_c=0.015, alpha_f=0.003),
    "figskill10": dict(BASE, sd_c=0.015, alpha_f=0.003, wts=(10, 70, 10, 10)),
    "pskill": dict(BASE, sd_c=0.015, sd_s=0.010, lean=0.6, alpha_p=0.003),
    "pskill_in": dict(BASE, sd_c=0.015, sd_s=0.010, lean=0.6, alpha_p_in=0.003),
    "small": dict(BASE, sd_c=0.015, sd_s=0.010, megasd=0.03, lean=0.7, n=42, skew=True),
}


def one_path(rng, cfg):
    n = cfg.get("n", N_CO)
    N_BOOK = 40 if n >= 160 else int(round(n / 4))
    wts = np.array(cfg.get("wts", (40, 40, 10, 10)), float) / 100.0
    lsz0 = rng.standard_normal(n)
    if cfg.get("skew"):
        lsz0 = np.where(lsz0 > 1, 1 + 2.0 * (lsz0 - 1), lsz0)
    walk = cfg.get("walk", 0.0)
    c = rng.standard_normal(n)
    sig = 0.10 * np.exp(-0.2 * np.clip(lsz0, -3, 3) + 0.25 * rng.standard_normal(n)) if cfg.get("unequal") \
        else np.full(n, 0.10)
    TT = PRE + T
    e = rng.standard_t(3, size=(TT, n)) / np.sqrt(3.0) if cfg.get("fat") else rng.standard_normal((TT, n))
    m = 0.01 + 0.05 * rng.standard_normal(TT)
    fs = cfg.get("mu_s", 0.0) + cfg.get("sd_s", 0.0) * rng.standard_normal(TT)
    fc = cfg.get("sd_c", 0.0) * rng.standard_normal(TT)
    fm = cfg.get("mega", 0.0) + cfg.get("megasd", 0.0) * rng.standard_normal(TT)
    drift = cfg.get("drift_sd", 0.0) * rng.standard_normal(n)
    lszt = lsz0[None, :] + np.vstack([np.zeros((PRE, n)), np.cumsum(walk * rng.standard_normal((T, n)), axis=0)])
    r = m[:, None] + fs[:, None] * lszt + fc[:, None] * c[None, :] + sig[None, :] * e + drift[None, :]
    if cfg.get("mega") or cfg.get("megasd"):
        for t in range(TT):
            top = np.argsort(-lszt[t])[:10]
            r[t, top] += fm[t]
    r = np.maximum(r, -0.95)
    lean = cfg.get("lean", 0.0)
    aF = ar1(rng, n, T, 0.95)
    aP = ar1(rng, n, T, 0.90)
    aJ = ar1(rng, n, T, 0.90)
    aS = ar1(rng, n, T, 0.90)
    keys = rng.random((B, n))
    K = 2 + 2 * B
    held = np.zeros((K, n), bool)
    wprev = np.zeros((K, n))
    ret = np.empty((T, K))
    exc = np.empty((T, K))
    cost = np.empty((T, K))
    for t in range(T):
        lsz = lszt[PRE + t]
        g, ng = size_groups(lsz)
        idx = [np.where(g == k)[0] for k in range(ng)]
        hist = r[t:t + PRE]
        vol = hist.std(0, ddof=1)
        vol = np.maximum(vol, 0.5 * np.median(vol))
        zF = x_of(0.7 * c + np.sqrt(1 - 0.49) * aF[t])
        zl = (lsz - lsz.mean()) / lsz.std()
        praw = lean * zl + np.sqrt(1 - lean * lean) * aP[t]
        cut = np.quantile(praw, 0.43)
        cnt = np.where(praw <= cut, 0.0, np.ceil((praw - cut) * 4))
        zP = x_of(cnt)
        zJ = x_of(aJ[t])
        zS = x_of(aS[t])
        comb = wts[0] * zP + wts[1] * zF + wts[2] * zJ + wts[3] * zS
        S = np.empty((K, n))
        S[0] = comb
        S[1] = zF
        for k in range(ng):
            ii = idx[k]
            vals = comb[ii]
            p = np.argsort(rng.random((B, len(vals))), axis=1)
            S[2:2 + B, ii] = vals[p]                                   # dealt again at this scan
            vs = np.sort(vals)[::-1]
            o = np.argsort(-keys[:, ii], axis=1)                       # each book's own fixed numbers
            tmp = np.empty((B, len(vals)))
            np.put_along_axis(tmp, o, np.broadcast_to(vs, (B, len(vals))).copy(), axis=1)
            S[2 + B:, ii] = tmp
        held, w = build(held, S, vol, N_BOOK)
        rt = r[PRE + t].copy()
        if cfg.get("alpha_f"):
            rt = rt + cfg["alpha_f"] * zF
        if cfg.get("alpha_p"):
            rt = rt + cfg["alpha_p"] * zP
        if cfg.get("alpha_p_in"):                                      # skill only inside size neighbours
            resid = zP - np.polyval(np.polyfit(zl, zP, 3), zl)
            rt = rt + cfg["alpha_p_in"] * resid / resid.std()
        ret[t] = w @ rt
        gret = np.array([rt[ii].mean() for ii in idx])
        share = np.stack([w[:, ii].sum(1) for ii in idx], axis=1)
        exc[t] = ret[t] - share @ gret
        cost[t] = 0.001 * np.abs(w - wprev).sum(1)
        wprev = w
    cum = np.cumsum(np.log1p(ret), axis=0)
    looks = np.arange(12, T + 1, 12)
    out = {}
    out["place_redeal"] = np.array([(cum[L - 1, 2:2 + B] < cum[L - 1, 0]).mean() for L in looks])
    out["place_fixed"] = np.array([(cum[L - 1, 2 + B:] < cum[L - 1, 0]).mean() for L in looks])
    d = (exc[:, 0] - cost[:, 0]) - (exc[:, 1] - cost[:, 1])
    out["t"] = np.array([t_reg(d[:L]) for L in looks])
    out["turn"] = np.array([cost[1:, 0].mean(), cost[1:, 1].mean(), cost[1:, 2:2 + B].mean(), cost[1:, 2 + B:].mean()]) / 0.001
    out["ann"] = np.array([12 * exc[:, 0].mean(), 12 * exc[:, 1].mean(), 12 * d.mean(), np.sqrt(12) * d.std(ddof=1),
                           12 * (ret[:, 0].mean() - ret[:, 2:2 + B].mean()), 12 * (ret[:, 0].mean() - ret[:, 2 + B:].mean()),
                           np.sqrt(12) * (ret[:, 2:2 + B] - ret[:, 2:2 + B].mean(1, keepdims=True)).std(),
                           np.sqrt(12) * (ret[:, 2 + B:] - ret[:, 2 + B:].mean(1, keepdims=True)).std()])
    return out


def main():
    global GROUPS
    world = sys.argv[1]
    paths = int(sys.argv[2]) if len(sys.argv) > 2 else 250
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 5150
    GROUPS = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    cfg = WORLDS[world]
    rng = np.random.default_rng(seed + sum(map(ord, world)))
    res = [one_path(rng, cfg) for _ in range(paths)]
    P = np.array([x["place_redeal"] for x in res])
    PF = np.array([x["place_fixed"] for x in res])
    Tt = np.array([x["t"] for x in res])
    turn = np.mean([x["turn"] for x in res], axis=0)
    ann = np.mean([x["ann"] for x in res], axis=0)
    print("\nWORLD %s %s | %d runs, %d random books a kind | size groups: %s" % (
        world, cfg, paths, B, "thirds" if GROUPS == 3 else "groups of %d" % GROUPS))
    print("  traded a month: book %.2f, figures book %.2f, random dealt again %.2f, random fixed numbers %.2f" % tuple(turn))
    print("  a year: book excess %+.2f%%, figures-book excess %+.2f%%, book minus figures book after costs %+.2f%% (sd %.1f%%); book minus mean random book: dealt again %+.2f%%, fixed numbers %+.2f%%; spread of random books: %.1f%% / %.1f%%"
          % tuple(100 * ann))

    def line(name, hit):
        print("  %-52s reading 1: %5.1f%% | 5: %5.1f%% | 10: %5.1f%% | one or more of ten: %5.1f%%" % (
            name, 100 * hit[:, 0].mean(), 100 * hit[:, 4].mean(), 100 * hit[:, 9].mean(), 100 * hit.any(1).mean()))
    line("A place >= 0.95, dealt again every scan", P >= 0.95)
    line("A place <= 0.05, dealt again every scan", P <= 0.05)
    line("A place >= 0.95, fixed numbers", PF >= 0.95)
    line("A place <= 0.05, fixed numbers", PF <= 0.05)
    line("B t >= 2.0", Tt >= 2.0)
    line("B t <= -2.0", Tt <= -2.0)
    line("AHEAD, dealt again", (P >= 0.95) & (Tt >= 2.0))
    line("AHEAD, fixed numbers", (PF >= 0.95) & (Tt >= 2.0))
    line("BEHIND, fixed numbers", (PF <= 0.05) & (Tt <= -2.0))
    line("ahead of chance only, fixed numbers", (PF >= 0.95) & (Tt < 2.0))
    line("behind chance only, fixed numbers", (PF <= 0.05) & (Tt > -2.0))
    low = PF <= 0.05
    print("  %-52s %5.1f%%" % ("place <= 0.05 at two readings in a row, within ten", 100 * (low[:, 1:] & low[:, :-1]).any(1).mean()))


if __name__ == "__main__":
    main()
