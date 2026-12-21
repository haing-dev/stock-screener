"""Checker's RECHECK simulation of part 4 (invented data only), rules as written in PART4_DRAFT.md after 5ae04bb:
deciding set = 4-week answers; comparison 1 without the events whose field comparison1 is false; comparison 1 against
the usual rate AND a trend rate with skill of its own; Newey-West lag 1; skill = mean d / mean of per-cycle mean Brier of B;
'shown' for comparisons 1 and 3 only (Holm over the two at 0.05/3 per look, lower end of the 90% interval > 0);
'shown not to work' for 1 and 3 by the one-sided test of skill >= 0.02 with Holm over the two at 0.05/3 (comparison 1:
p = min of the two baselines' p as drafted, or 2 x min = Bonferroni as the check proposes); single playbooks: only at 52
cycles, 'shown not to work' if that test rejects at 0.05/5; their p < 0.05/3 printed only.
Forecaster world as in check_power_part4.py (shrunk true probability, run noise 0.30, 7.5% shock leak, optional
clustered views). Run: python3 recheck_part4.py [--reps 1500] [--clustered]"""
import argparse, json, os, time
import numpy as np
from scipy.stats import norm, t as tdist, multivariate_normal
import check_power_part4 as C

SEED = 9_2026_1221
LOOKS = (26, 39, 52)
A3 = 0.05 / 3
SMALL = 0.02
TR_W = 0.35                       # trend signal T = 0.35 Z + noise (as check_power_part4)


def structure(path):
    ev = json.load(open(path))["events"]
    out = []
    for e in ev:
        hs = [str(h) for h in e["horizons"]]
        if any(h in ("4", "to X", "X to X+5") for h in hs):
            out.append((["card%d" % c for c in e["cards"]], bool(e.get("comparison1", True))))
    return out


def trend_rate(u, a):
    """P(X > z | sign of T) for X = a Z + ..., T = TR_W Z + ...: corr(X, T) = a * TR_W. Returns (up, down)."""
    r = a * TR_W
    z = norm.isf(u)
    p_both = np.array([multivariate_normal(mean=[0, 0], cov=[[1, r], [r, 1]]).cdf([-zz, 0]) for zz in z])
    # P(X > z, T >= 0) = P(-X < -z, -T <= 0) = Phi2(-z, 0; r)
    up = p_both / 0.5
    dn = (u - p_both) / 0.5
    return up, dn


def skill_vs_trend_mc(world, rng, n=300_000):
    u = rng.uniform(0.05, 0.85, n)
    grid = np.linspace(0.05, 0.85, 81)
    gu, gd = trend_rate(grid, world.a)
    z = norm.isf(u)
    Z, V, W = rng.standard_normal((3, n))
    X = world.a * Z + world.b * V + world.c * W
    y = (X > z).astype(float)
    T = TR_W * Z + np.sqrt(1 - TR_W ** 2) * rng.standard_normal(n)
    tr = np.where(T >= 0, np.interp(u, grid, gu), np.interp(u, grid, gd))
    pc, _ = world.probs(Z, V, z, u)
    bc = np.mean((C.runs(pc, rng) - y) ** 2)
    return 1 - bc / np.mean((np.clip(u, .02, .98) - y) ** 2), 1 - bc / np.mean((np.clip(tr, .02, .98) - y) ** 2)


def calibrate_trend_bar(rng):
    """Control lam such that its skill against the TREND rate is 0.02 (the bar binds on the stronger baseline)."""
    a = 0.45; lo, hi = 0.0, 1.0
    for _ in range(22):
        mid = (lo + hi) / 2
        if skill_vs_trend_mc(C.World(a, 0.0, mid, 0.3), np.random.default_rng(31))[1] < SMALL:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def tt(d, bpc):
    n = len(d); m = d.mean(); e = d - m
    v = e @ e / n + (e[1:] @ e[:-1]) / n            # Newey-West lag 1, Bartlett weight 1/2 (x2)
    se = np.sqrt(max(v, 1e-18) / n); b = bpc.mean(); q = tdist.ppf(0.95, n - 1)
    return dict(p=tdist.sf(m / se, n - 1), lo=(m - q * se) / b, hi=(m + q * se) / b, pn=tdist.cdf((m - SMALL * b) / se, n - 1))


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1, run)
    return adj


def world_run(ev, w, rng, clustered, rho=0.3):
    ne, NC = len(ev), max(LOOKS)
    u = np.clip(rng.beta(1.3, 2.2, ne), 0.03, 0.9); z = norm.isf(u); s = rng.choice([-1, 1], ne)
    gu, gd = trend_rate(u, w.a)
    H = rng.standard_normal(NC + 1); G = np.sqrt(1 - C.LEAK) * H[1:] + np.sqrt(C.LEAK) * H[:-1]
    Z, V, W = rng.standard_normal((3, ne, NC))
    if clustered:
        Z = np.sqrt(rho) * s[:, None] * rng.standard_normal(NC)[None, :] + np.sqrt(1 - rho) * Z
        V = np.sqrt(rho) * s[:, None] * rng.standard_normal(NC)[None, :] + np.sqrt(1 - rho) * V
    X = w.a * Z + w.b * V + w.c * (np.sqrt(rho) * s[:, None] * G[None, :] + np.sqrt(1 - rho) * W)
    y = (X > z[:, None]).astype(float)
    T = TR_W * Z + np.sqrt(1 - TR_W ** 2) * rng.standard_normal((ne, NC))
    tr = np.clip(np.where(T >= 0, gu[:, None], gd[:, None]), .02, .98)
    pc0, pp0 = w.probs(Z, V, z[:, None], u[:, None])
    pc = C.runs(pc0, rng)
    bu = (np.clip(u, .02, .98)[:, None] - y) ** 2; bt = (tr - y) ** 2; bc = (pc - y) ** 2
    bp = {k: (C.runs(pp0, rng) - y) ** 2 for k in C.CARDS}
    c1 = np.array([f for _, f in ev]); mine = {k: np.array([k in cs for cs, _ in ev]) for k in C.CARDS}
    out = {}
    for N in LOOKS:
        sl = slice(0, N)
        ru = tt((bu[c1][:, sl] - bc[c1][:, sl]).mean(0), bu[c1][:, sl].mean(0))
        rt = tt((bt[c1][:, sl] - bc[c1][:, sl]).mean(0), bt[c1][:, sl].mean(0))
        pa = np.zeros(N); pb = np.zeros(N); cnt = 0; singles = []
        for k in C.CARDS:
            mk = mine[k]
            singles.append(tt((bc[mk][:, sl] - bp[k][mk][:, sl]).mean(0), bc[mk][:, sl].mean(0)))
            pa += bp[k][mk][:, sl].sum(0); pb += bc[mk][:, sl].sum(0); cnt += mk.sum()
        pool = tt((pb - pa) / cnt, pb / cnt)
        out[N] = (ru, rt, pool, singles)
    return out


def labels(ru, rt, pool, nw_rule):
    p1 = max(ru["p"], rt["p"]); lo1 = min(ru["lo"], rt["lo"])
    pn1 = min(ru["pn"], rt["pn"]) if nw_rule == "min" else min(1.0, 2 * min(ru["pn"], rt["pn"]))
    adj = holm([p1, pool["p"]]); nadj = holm([pn1, pool["pn"]])
    sh = [adj[0] < A3 and lo1 > 0, adj[1] < A3 and pool["lo"] > 0]
    nw = [nadj[0] < A3, nadj[1] < A3]
    return sh, nw


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=1500); ap.add_argument("--clustered", action="store_true")
    A = ap.parse_args()
    ev = structure(os.path.join(os.path.dirname(__file__), "..", "..", "..", "macro", "forecasts", "events_v1.json"))
    rng = np.random.default_rng(SEED); t0 = time.time()
    L = ["# recheck_part4 (seed %d, reps %d, clustered views %s); deciding events %d, in comparison 1: %d; per card %s"
         % (SEED, A.reps, A.clustered, len(ev), sum(f for _, f in ev), {k: sum(k in cs for cs, _ in ev) for k in C.CARDS})]
    worlds = [("S=0 (no skill)", *C.calibrate(0.0, 0.0, np.random.default_rng(5))),
              ("S=0.02 vs usual and vs control", *C.calibrate(0.02, 0.02, np.random.default_rng(5))),
              ("S=0.05", *C.calibrate(0.05, 0.05, np.random.default_rng(5))),
              ("S=0.10", *C.calibrate(0.10, 0.10, np.random.default_rng(5)))]
    lam_bar = calibrate_trend_bar(np.random.default_rng(7))
    worlds.append(("control at the bar against the TREND rate (playbooks 0.02)", 0.45, C.calibrate(0.02, 0.02, np.random.default_rng(5))[1], lam_bar))
    for name, a, b, lam in worlds:
        w = C.World(a, b, lam, 0.3)
        su, st = skill_vs_trend_mc(w, np.random.default_rng(41))
        acc = {}
        for r in range(A.reps):
            res = world_run(ev, w, rng, A.clustered)
            ever_sh = False; ever_nw = {"min": [False, False], "bonf": [False, False]}
            for N in LOOKS:
                ru, rt, pool, singles = res[N]
                for rule in ("min", "bonf"):
                    sh, nw = labels(ru, rt, pool, rule)
                    if rule == "min":
                        ever_sh |= any(sh)
                        for i, x in enumerate(sh): acc[("sh", N, i)] = acc.get(("sh", N, i), 0) + x
                    for i, x in enumerate(nw):
                        acc[("nw", rule, N, i)] = acc.get(("nw", rule, N, i), 0) + x
                        ever_nw[rule][i] |= x
                ps = np.array([s_["p"] for s_ in singles])
                acc[("sp", N)] = acc.get(("sp", N), np.zeros(5)) + (ps < A3)
            singles52 = res[52][3]
            hits = np.array([s_["pn"] < 0.05 / 5 for s_ in singles52])
            acc["s52"] = acc.get("s52", np.zeros(5)) + hits; acc["s52any"] = acc.get("s52any", 0) + hits.any()
            acc["ever_sh"] = acc.get("ever_sh", 0) + ever_sh
            for rule in ("min", "bonf"):
                for i in range(2):
                    acc[("ever_nw", rule, i)] = acc.get(("ever_nw", rule, i), 0) + ever_nw[rule][i]
        R = A.reps
        L.append("\n## %s: control skill vs usual %.3f, vs trend %.3f" % (name, su, st))
        L.append("ever 'shown' (comparison 1 or 3, any look): %.3f" % (acc["ever_sh"] / R))
        for N in LOOKS:
            L.append("look %d: shown comp1 %.3f pooled %.3f | not-work (min) comp1 %.3f pooled %.3f | not-work (2 x min) comp1 %.3f pooled %.3f | single p<0.05/3 %s"
                     % (N, acc[("sh", N, 0)] / R, acc[("sh", N, 1)] / R, acc[("nw", "min", N, 0)] / R, acc[("nw", "min", N, 1)] / R,
                        acc[("nw", "bonf", N, 0)] / R, acc[("nw", "bonf", N, 1)] / R, " ".join("%.3f" % x for x in acc[("sp", N)] / R)))
        L.append("ever 'shown not to work', any look: comp1 min %.3f / 2 x min %.3f; pooled %.3f"
                 % (acc[("ever_nw", "min", 0)] / R, acc[("ever_nw", "bonf", 0)] / R, acc[("ever_nw", "min", 1)] / R))
        L.append("single playbooks at 52, 'shown not to work' (0.05/5): %s; any of five %.3f"
                 % (" ".join("%.3f" % x for x in acc["s52"] / R), acc["s52any"] / R))
        print("\n".join(L[-7:]), flush=True)
    L.append("\nruntime %.0f s" % (time.time() - t0))
    od = os.path.join(os.path.dirname(__file__), "out"); os.makedirs(od, exist_ok=True)
    open(os.path.join(od, "recheck_part4%s.txt" % ("_clustered" if A.clustered else "")), "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
