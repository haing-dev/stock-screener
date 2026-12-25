"""Referee, v1.6: what a missing period return counts as. Two ways side by side on the same invented desk:
  Z  the period counts as a return of zero (proposal 1.3): in the book, in every list, in the size group;
  G  the period counts as the mean return, for that period, of the other companies of the company's size group.
A third line, T, uses the return the company really had (it is known here because the data are invented): the
yardstick for a company that went on trading and whose return is simply not on file.
For a company that left for cash, Z is what a holder really got; G puts the proceeds with its size neighbours.

The desk, the scores, the portfolio rule, the size groups of 8, the random books with one fixed number per company,
the size-matched line and the t of comparison B are those of registration sections 6, 7, 17 and 18 (as in ref_r_e.py).
A month is two periods (the panel has two scan days a month). No score has any skill.

  python3 -I ref_m.py CASE paths seed
"""
import sys
import numpy as np

N_CO = 169
B = 200
T = 120
PRE = 12
GROUPS = 8
N_BOOK = 40


def size_groups(lsz):
    n = len(lsz)
    order = np.argsort(-lsz, kind="stable")
    g = np.empty(n, int)
    k = n // GROUPS
    rest = n - k * GROUPS
    ng = max(k + (1 if rest >= GROUPS // 2 else 0), 1)
    for j in range(ng):
        g[order[j * GROUPS:(j + 1) * GROUPS]] = j
    g[order[ng * GROUPS:]] = ng - 1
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


def ar1(rng, n, Tn, rho):
    out = np.empty((Tn, n))
    out[0] = rng.standard_normal(n)
    for t in range(1, Tn):
        out[t] = rho * out[t - 1] + np.sqrt(1 - rho * rho) * rng.standard_normal(n)
    return out


def build(held, S, vol):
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


# mu = mean return of the desk a month; m = companies without a return each month; tie = what the missing companies
# lean to (none, the book's combined score, the purchases score, the figures score); kappa = how strongly;
# periods = 1 (the second period of the month is missing) or 2 (the whole month).
CASES = {
    "none_m2_up": dict(mu=0.02, m=2, tie="none"),
    "none_m8_up": dict(mu=0.02, m=8, tie="none"),
    "none_m8_down": dict(mu=-0.02, m=8, tie="none"),
    "book_m2_up": dict(mu=0.02, m=2, tie="comb"),
    "book_m2_down": dict(mu=-0.02, m=2, tie="comb"),
    "book_m8_up": dict(mu=0.02, m=8, tie="comb"),
    "book_m8_down": dict(mu=-0.02, m=8, tie="comb"),
    "book_m8_mixed": dict(mu=0.01, m=8, tie="comb"),
    "book_m8_up_month": dict(mu=0.02, m=8, tie="comb", periods=2),
    "book_m8_down_month": dict(mu=-0.02, m=8, tie="comb", periods=2),
    "p_m8_up": dict(mu=0.02, m=8, tie="p"),
    "p_m8_down": dict(mu=-0.02, m=8, tie="p"),
    "p_m2_up": dict(mu=0.02, m=2, tie="p"),
    "fig_m8_up": dict(mu=0.02, m=8, tie="f"),
    "book_m1_up": dict(mu=0.02, m=1, tie="comb"),
    "book_m1_mixed": dict(mu=0.01, m=1, tie="comb"),
}
CONV = ("Z", "G", "T")


def one_path(rng, cfg):
    n = N_CO
    mu = cfg.get("mu", 0.01)
    m_miss = cfg.get("m", 2)
    tie = cfg.get("tie", "none")
    kappa = cfg.get("kappa", 1.0)
    periods = cfg.get("periods", 1)
    wts = np.array(cfg.get("wts", (40, 40, 10, 10)), float) / 100.0
    lsz0 = rng.standard_normal(n)
    c = rng.standard_normal(n)
    sig = 0.10 * np.exp(-0.2 * np.clip(lsz0, -3, 3) + 0.25 * rng.standard_normal(n))
    TT = PRE + T
    lszt = lsz0[None, :] + np.vstack([np.zeros((PRE, n)), np.cumsum(0.05 * rng.standard_normal((T, n)), axis=0)])
    h = np.empty((2, TT, n))                       # the two period returns of every month
    hs = np.sqrt(0.5)
    for p in range(2):
        e = rng.standard_t(3, size=(TT, n)) / np.sqrt(3.0)
        mk = mu / 2.0 + 0.05 * hs * rng.standard_normal(TT)
        fs = 0.010 * hs * rng.standard_normal(TT)
        fc = 0.015 * hs * rng.standard_normal(TT)
        h[p] = np.maximum(mk[:, None] + fs[:, None] * lszt + fc[:, None] * c[None, :] + hs * sig[None, :] * e, -0.95)
    r_true = (1 + h[0]) * (1 + h[1]) - 1
    lean = 0.6
    aF = ar1(rng, n, T, 0.95)
    aP = ar1(rng, n, T, 0.90)
    aJ = ar1(rng, n, T, 0.90)
    aS = ar1(rng, n, T, 0.90)
    keys = rng.random((B, n))
    K = 2 + B
    held = np.zeros((K, n), bool)
    wprev = np.zeros((K, n))
    ret = {cv: np.empty((T, K)) for cv in CONV}
    exc = {cv: np.empty((T, 2)) for cv in CONV}
    cost = np.empty((T, 2))
    wmiss = np.empty((T, 3))                       # weight in the missing companies: book, figures book, mean random book
    up = np.empty(T, bool)                         # did the desk rise in the missing period(s)
    for t in range(T):
        lsz = lszt[PRE + t]
        g, ng = size_groups(lsz)
        idx = [np.where(g == k)[0] for k in range(ng)]
        hist = r_true[t:t + PRE]
        vol = hist.std(0, ddof=1)
        vol = np.maximum(vol, 0.5 * np.median(vol))
        zF = x_of(0.7 * c + np.sqrt(1 - 0.49) * aF[t])
        zl = (lsz - lsz.mean()) / lsz.std()
        praw = lean * zl + np.sqrt(1 - lean * lean) * aP[t]
        cut = np.quantile(praw, 0.43)
        zP = x_of(np.where(praw <= cut, 0.0, np.ceil((praw - cut) * 4)))
        zJ = x_of(aJ[t])
        zS = x_of(aS[t])
        comb = wts[0] * zP + wts[1] * zF + wts[2] * zJ + wts[3] * zS
        S = np.empty((K, n))
        S[0] = comb
        S[1] = zF
        for k in range(ng):
            ii = idx[k]
            vs = np.sort(comb[ii])[::-1]
            o = np.argsort(-keys[:, ii], axis=1)
            tmp = np.empty((B, len(ii)))
            np.put_along_axis(tmp, o, np.broadcast_to(vs, (B, len(ii))).copy(), axis=1)
            S[2:, ii] = tmp
        held, w = build(held, S, vol)
        # which companies lack a return this month
        if tie == "none" or m_miss == 0:
            pr = np.ones(n)
        else:
            sel = {"comb": comb, "p": zP, "f": zF}[tie]
            sel = (sel - sel.mean()) / sel.std()
            pr = np.exp(kappa * sel)
        miss = rng.choice(n, size=m_miss, replace=False, p=pr / pr.sum()) if m_miss else np.array([], int)
        isin = np.zeros(n, bool)
        isin[miss] = True
        h1, h2 = h[0, PRE + t], h[1, PRE + t]
        # G: the mean of the other companies of the size group that have a return for the period
        g1 = h1.copy()
        g2 = h2.copy()
        for i in miss:
            oth = idx[g[i]]
            oth = oth[~isin[oth]]
            if len(oth) == 0:
                oth = np.where(~isin)[0]
            g2[i] = h2[oth].mean()
            g1[i] = h1[oth].mean()
        rT = r_true[PRE + t]
        rZ = rT.copy()
        rG = rT.copy()
        if periods == 1:
            rZ[miss] = h1[miss]
            rG[miss] = (1 + h1[miss]) * (1 + g2[miss]) - 1
            up[t] = h2.mean() > 0
        else:
            rZ[miss] = 0.0
            rG[miss] = (1 + g1[miss]) * (1 + g2[miss]) - 1
            up[t] = rT.mean() > 0
        share = np.stack([w[:2, ii].sum(1) for ii in idx], axis=1)
        for cv, rr in (("Z", rZ), ("G", rG), ("T", rT)):
            ret[cv][t] = w @ rr
            gret = np.array([rr[ii].mean() for ii in idx])
            exc[cv][t] = ret[cv][t, :2] - share @ gret
        cost[t] = 0.001 * np.abs(w[:2] - wprev[:2]).sum(1)
        wprev = w
        wm = w[:, miss].sum(1)
        wmiss[t] = (wm[0], wm[1], wm[2:].mean())
    looks = np.arange(12, T + 1, 12)
    out = {"wmiss": wmiss.mean(0), "up": up.mean()}
    for cv in CONV:
        cum = np.cumsum(np.log1p(ret[cv]), axis=0)
        out["place_" + cv] = np.array([(cum[L - 1, 2:] < cum[L - 1, 0]).mean() for L in looks])
        d = (exc[cv][:, 0] - cost[:, 0]) - (exc[cv][:, 1] - cost[:, 1])
        out["t_" + cv] = np.array([t_reg(d[:L]) for L in looks])
        out["d_" + cv] = d
        out["a_" + cv] = ret[cv][:, 0] - ret[cv][:, 2:].mean(1)      # book minus the mean random book, by month
        out["e_" + cv] = exc[cv][:, 0]                               # the book's excess, by month
    out["upm"] = up
    return out


def main():
    case = sys.argv[1]
    paths = int(sys.argv[2]) if len(sys.argv) > 2 else 250
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 616
    cfg = CASES[case]
    rng = np.random.default_rng(seed + sum(map(ord, case)))
    res = [one_path(rng, cfg) for _ in range(paths)]
    wm = np.mean([x["wmiss"] for x in res], axis=0)
    print("\nCASE %s %s | %d runs of 120 months, %d random books" % (case, cfg, paths, B))
    print("  weight that sits in the companies without a return, mean over months: book %.2f%%, figures book %.2f%%, mean random book %.2f%%; the desk rose in %.0f%% of the missing periods" % (
        100 * wm[0], 100 * wm[1], 100 * wm[2], 100 * np.mean([x["up"] for x in res])))
    P = {cv: np.array([x["place_" + cv] for x in res]) for cv in CONV}
    Tt = {cv: np.array([x["t_" + cv] for x in res]) for cv in CONV}
    A = {cv: np.array([x["a_" + cv] for x in res]) for cv in CONV}
    E = {cv: np.array([x["e_" + cv] for x in res]) for cv in CONV}
    D = {cv: np.array([x["d_" + cv] for x in res]) for cv in CONV}
    U = np.array([x["upm"] for x in res])
    se = lambda v: v.std(ddof=1) / np.sqrt(len(v))
    print("  %-2s | book minus mean random book, a year | book's excess, a year | book minus figures book after costs, a year | mean place at reading 10 | place >=0.95 / <=0.05 at reading 10 | at one or more of ten | mean t at reading 10 | t>=2 / t<=-2 at one or more of ten | AHEAD / BEHIND at one or more of ten" % "")
    names = {"Z": "zero", "G": "group mean", "T": "true return"}
    for cv in CONV:
        a = 12 * A[cv].mean(1)
        e = 12 * E[cv].mean(1)
        d = 12 * D[cv].mean(1)
        p, tt = P[cv], Tt[cv]
        ah = (p >= 0.95) & (tt >= 2.0)
        be = (p <= 0.05) & (tt <= -2.0)
        print("  %-11s | %+.3f%% (se %.3f) | %+.3f%% (se %.3f) | %+.3f%% (se %.3f) | %.3f (se %.3f) | %4.1f%% / %4.1f%% | %4.1f%% / %4.1f%% | %+.3f (se %.3f) | %4.1f%% / %4.1f%% | %4.1f%% / %4.1f%%" % (
            names[cv], 100 * a.mean(), 100 * se(a), 100 * e.mean(), 100 * se(e), 100 * d.mean(), 100 * se(d),
            p[:, 9].mean(), se(p[:, 9]), 100 * (p[:, 9] >= 0.95).mean(), 100 * (p[:, 9] <= 0.05).mean(),
            100 * (p >= 0.95).any(1).mean(), 100 * (p <= 0.05).any(1).mean(), tt[:, 9].mean(), se(tt[:, 9]),
            100 * (tt >= 2.0).any(1).mean(), 100 * (tt <= -2.0).any(1).mean(), 100 * ah.any(1).mean(), 100 * be.any(1).mean()))
    print("  paired, same runs (what the choice itself does):")
    for x, y in (("Z", "G"), ("Z", "T"), ("G", "T")):
        dp = P[x][:, 9] - P[y][:, 9]
        dt = Tt[x][:, 9] - Tt[y][:, 9]
        da = 12 * (A[x] - A[y]).mean(1)
        dd = 12 * (D[x] - D[y]).mean(1)
        lab = lambda p, tt: np.where((p >= 0.95) & (tt >= 2), 2, np.where(p >= 0.95, 1, np.where((p <= 0.05) & (tt <= -2), -2, np.where(p <= 0.05, -1, 0))))
        diff = (lab(P[x], Tt[x]) != lab(P[y], Tt[y])).any(1).mean()
        strong = ((np.abs(lab(P[x], Tt[x])) == 2) != (np.abs(lab(P[y], Tt[y])) == 2)).any(1).mean()
        mu_up = 100 * (A[x] - A[y])[U].mean() if U.any() else float("nan")
        mu_dn = 100 * (A[x] - A[y])[~U].mean() if (~U).any() else float("nan")
        du_up = 100 * (D[x] - D[y])[U].mean() if U.any() else float("nan")
        du_dn = 100 * (D[x] - D[y])[~U].mean() if (~U).any() else float("nan")
        print("    %-10s minus %-11s | place at reading 10: %+.4f (se %.4f), largest %.3f | t at reading 10: %+.3f (se %.3f), largest %.2f | book minus mean random book: %+.3f%% a year (se %.3f) | book minus figures book: %+.3f%% a year (se %.3f) | some label differs at some reading in %.1f%% of runs; 'ahead' or 'behind' given by one and not the other in %.1f%%" % (
            names[x], names[y], dp.mean(), se(dp), np.abs(dp).max(), dt.mean(), se(dt), np.abs(dt).max(),
            100 * da.mean(), 100 * se(da), 100 * dd.mean(), 100 * se(dd), 100 * diff, 100 * strong))
        print("       by month: book minus mean random book, when the desk rose in the missing period %+.4f%%, when it fell %+.4f%% | book minus figures book: %+.4f%% / %+.4f%%" % (
            mu_up, mu_dn, du_up, du_dn))


if __name__ == "__main__":
    main()
