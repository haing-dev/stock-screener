"""Independent re-derivation of the part 4 power table (checker, 2026-12-21). INVENTED data only; no market series.

Written without reusing tools/forecast_power/power_part4.py. Differences on purpose: other seed; another forecaster
model (shrunk true probability plus logit run noise, instead of a noisy view of the outcome); usual and trend rates
ESTIMATED from a simulated history of 2,000 past origins per event (not known exactly); the trend baseline has skill of
its own (it is the rate given the sign of a weak trend signal); the cycle's common shock leaks 7.5% into the next cycle
(1-2 shared NYSE days of 20, holidays, CHECK_PART4_REGISTRATION section 3.2); run noise 0.30 on the logit scale.

Deciding set = 4-week answers as in the draft (4.8 item 3): counts per analyst from macro/forecasts/events_v1.json
(events with horizon 4, 'to X' or 'X to X+5'); optionally without the three level events (C1_LEADERS_DOWN,
C2_CORE_CPI_GE3, C3_VIX_ABOVE25) as the check's M2 asks.

Skill = Brier skill 1 - Brier(A)/Brier(B) over all answers of the comparison (the draft's 4.8 item 1). Test = draft 4.8
item 4: per-cycle mean Brier difference, one-sided t-test, Newey-West lag 1, N-1 degrees of freedom; 90% interval of the
skill = (mean d -+ t x se) / mean Brier(B). Labels at looks 26, 39, 52 with Holm at 0.05/3 per look.

Run: python3 tools/forecast_power/check/check_power_part4.py [--reps 1500] [--quick]
"""
import argparse, json, os, time
import numpy as np
from scipy.stats import norm, t as tdist

SEED = 777_2026
RUNS, TAU, CLIP = 3, 0.30, (0.02, 0.98)
HIST = 2000
LOOKS = (26, 39, 52)
ALPHA = 0.05
SMALL = 0.02
CLU = False
LEAK = 0.075            # share of a cycle's common shock that falls in the next cycle's 4-week window
LEVEL = {"C1_LEADERS_DOWN", "C2_CORE_CPI_GE3", "C3_VIX_ABOVE25"}
CARDS = ["card1", "card2", "card3", "card4", "card5"]


def structure(path, drop_level):
    ev = json.load(open(path))["events"]
    out = []
    for e in ev:
        hs = [str(h) for h in e["horizons"]]
        if not any(h in ("4", "to X", "X to X+5") for h in hs):
            continue
        if drop_level and e["id"] in LEVEL:
            continue
        out.append(["card%d" % c for c in e["cards"]])
    return out


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def runs(p, rng):
    lp = logit(p)
    return np.mean([np.clip(expit(lp + TAU * rng.standard_normal(p.shape)), *CLIP) for _ in range(RUNS)], axis=0)


class World:
    """Latent X = a*Z + b*V + c*(sqrt(rho)*s*G + sqrt(1-rho)*W). Control knows Z; playbook knows Z and V.
    Control states u + lam*(P(Y|Z) - u) (lam < 1 = too timid: some information wasted); playbook states P(Y|Z,V)
    shrunk the same way. Y = 1{X > z}, z from the event's usual rate."""

    def __init__(self, a, b, lam, rho):
        self.a, self.b, self.lam, self.rho = a, b, lam, rho
        self.c = np.sqrt(max(1 - a * a - b * b, 1e-9))

    def probs(self, Z, V, z, u):
        a, b, c = self.a, self.b, self.c
        pc = norm.sf((z - a * Z) / np.sqrt(b * b + c * c))
        pp = norm.sf((z - a * Z - b * V) / c)
        return u + self.lam * (pc - u), u + self.lam * (pp - u)


def skill_mc(world, rng, n=400_000, kind="control"):
    u = rng.uniform(0.05, 0.85, n)
    z = norm.isf(u)
    Z, V, W = rng.standard_normal((3, n))
    X = world.a * Z + world.b * V + world.c * W
    y = (X > z).astype(float)
    pc, pp = world.probs(Z, V, z, u)
    bc = np.mean((runs(pc, rng) - y) ** 2)
    if kind == "control":
        return 1 - bc / np.mean((u - y) ** 2)
    return 1 - np.mean((runs(pp, rng) - y) ** 2) / bc


def calibrate(S_c, S_p, rng):
    """Control: a = 0.45 fixed, lam solved so control skill vs usual = S_c (lam small -> skill < 0 from run noise).
    Playbook: b solved so playbook skill vs control = S_p (b = 0 -> equal in expectation)."""
    a = 0.45
    lo, hi = 0.0, 1.0
    for _ in range(26):
        mid = (lo + hi) / 2
        if skill_mc(World(a, 0.0, mid, 0.3), np.random.default_rng(11)) < S_c:
            lo = mid
        else:
            hi = mid
    lam = (lo + hi) / 2
    if S_p <= 0:
        return a, 0.0, lam
    lo, hi = 0.0, np.sqrt(1 - a * a) * 0.99
    for _ in range(26):
        mid = (lo + hi) / 2
        if skill_mc(World(a, mid, lam, 0.3), np.random.default_rng(12), kind="playbook") < S_p:
            lo = mid
        else:
            hi = mid
    return a, (lo + hi) / 2, lam


def ttest(d, bmean):
    n = len(d)
    m = d.mean(); e = d - m
    v = e @ e / n + 2 * (0.5) * (e[1:] @ e[:-1]) / n      # Newey-West, lag 1, Bartlett weight 1/2
    se = np.sqrt(max(v, 1e-18) / n)
    q = tdist.ppf(0.95, n - 1)
    return tdist.sf(m / se, n - 1), (m - q * se) / bmean, (m + q * se) / bmean, tdist.cdf((m - SMALL * bmean) / se, n - 1)


def boot_p(d, rng, B=999, L=4):
    """Stationary bootstrap (mean block L, circular) of the cycle means; centred p as the proposal's method."""
    n = len(d); m = d.mean()
    idx = np.empty((B, n), dtype=int); idx[:, 0] = rng.integers(0, n, B)
    nb = rng.random((B, n)) < 1 / L; st = rng.integers(0, n, (B, n))
    for j in range(1, n):
        idx[:, j] = np.where(nb[:, j], st[:, j], (idx[:, j - 1] + 1) % n)
    ms = d[idx].mean(1)
    return (1 + np.sum(ms - m >= m)) / (B + 1)


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); adj[i] = min(1, run)
    return adj


def one_world(ev, world, rng, rho, with_trend, boot=False):
    ne, NC = len(ev), max(LOOKS)
    u_true = np.clip(rng.beta(1.3, 2.2, ne), 0.03, 0.9)
    z = norm.isf(u_true)
    s = rng.choice([-1, 1], ne)
    # history: estimated usual rate and trend-conditional rate (trend signal T = 0.35*Z + noise)
    Zh = rng.standard_normal((ne, HIST)); Xh = world.a * Zh + np.sqrt(1 - world.a ** 2) * rng.standard_normal((ne, HIST))
    yh = Xh > z[:, None]
    Th = 0.35 * Zh + np.sqrt(1 - 0.35 ** 2) * rng.standard_normal((ne, HIST))
    u_hat = yh.mean(1)
    t_up = np.array([yh[e][Th[e] >= 0].mean() for e in range(ne)]); t_dn = np.array([yh[e][Th[e] < 0].mean() for e in range(ne)])
    H = rng.standard_normal(NC + 1)
    G = np.sqrt(1 - LEAK) * H[1:] + np.sqrt(LEAK) * H[:-1]
    G = G / np.sqrt(1 - LEAK + LEAK)
    Z, V, W = rng.standard_normal((3, ne, NC))
    if CLU:   # the forecasters' information is clustered too: one common view per cycle (a 'macro view')
        K = rng.standard_normal(NC)
        Z = np.sqrt(rho) * s[:, None] * K[None, :] + np.sqrt(1 - rho) * Z
        V = np.sqrt(rho) * s[:, None] * rng.standard_normal(NC)[None, :] + np.sqrt(1 - rho) * V
    X = world.a * Z + world.b * V + world.c * (np.sqrt(rho) * s[:, None] * G[None, :] + np.sqrt(1 - rho) * W)
    y = (X > z[:, None]).astype(float)
    T = 0.35 * Z + np.sqrt(1 - 0.35 ** 2) * rng.standard_normal((ne, NC))
    tr = np.where(T >= 0, t_up[:, None], t_dn[:, None])
    pc0, pp0 = world.probs(Z, V, z[:, None], u_true[:, None])
    # the analyst is told the ESTIMATED usual rate and starts from it
    shift = (u_hat - u_true)[:, None]
    pc = runs(np.clip(pc0 + shift, 1e-4, 1 - 1e-4), rng)
    bu = (u_hat[:, None] - y) ** 2; bt = (tr - y) ** 2; bc = (pc - y) ** 2
    bp = {}
    for k in CARDS:
        pp = runs(np.clip(pp0 + shift, 1e-4, 1 - 1e-4), rng)
        bp[k] = (pp - y) ** 2
    mine = {k: np.array([k in cs for cs in ev]) for k in CARDS}
    out = {}
    for N in LOOKS + ((13,) if boot else ()):
        sl = slice(0, N)
        comps = []
        # comparison 1: vs usual and vs trend; p = max
        d_u = (bu[:, sl] - bc[:, sl]).mean(0); d_t = (bt[:, sl] - bc[:, sl]).mean(0)
        pu, lou, hiu, _nu = ttest(d_u, bu[:, sl].mean())
        pt, lot, hit, _nt = ttest(d_t, bt[:, sl].mean())
        if with_trend:
            comps.append((max(pu, pt), min(lou, lot), min(hiu, hit), min(_nu, _nt)))
        else:
            comps.append((pu, lou, hiu, _nu))
        pool_a = np.zeros(N); pool_b = np.zeros(N); pool_n = 0
        for k in CARDS:
            mk = mine[k]
            d = (bc[mk][:, sl] - bp[k][mk][:, sl]).mean(0)
            comps.append(ttest(d, bc[mk][:, sl].mean()))
            pool_a += bp[k][mk][:, sl].sum(0); pool_b += bc[mk][:, sl].sum(0); pool_n += mk.sum()
        comps.append(ttest((pool_b - pool_a) / pool_n, pool_b.sum() / (pool_n * N)))
        out[N] = comps
        if boot and N in (13, 26):
            out[("boot", N)] = boot_p(d_u, rng)
            out[("traw", N)] = pu
    return out


def labels(comps, fam, alpha_look, nw_test=False):
    ps = [comps[i][0] for i in fam]
    adj = dict(zip(fam, holm(ps)))
    nadj = holm([c[3] for c in comps])          # 'shown not to work' as a test, Holm over all seven (check's S2)
    lab = []
    for i, (p, lo, hi, pn) in enumerate(comps):
        shown = i in adj and adj[i] < alpha_look and lo > 0
        notw = (nadj[i] < alpha_look) if nw_test else (hi < SMALL)
        lab.append(1 if shown else (-1 if notw else 0))
    return lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=1500)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--events", default=os.path.join(os.path.dirname(__file__), "..", "..", "..", "macro", "forecasts", "events_v1.json"))
    ap.add_argument("--clustered", action="store_true", help="forecasters' information clustered by cycle too")
    A = ap.parse_args()
    global CLU
    CLU = A.clustered
    reps = 300 if A.quick else A.reps
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    lines = ["# check_power_part4 (seed %d, reps %d, rho 0.30, tau %.2f, leak %.3f, clustered views %s)" % (SEED, reps, TAU, LEAK, CLU)]
    F7 = list(range(7)); F2 = [0, 6]
    for drop in (False, True):
        ev = structure(A.events, drop)
        cnt = {k: sum(k in cs for cs in ev) for k in CARDS}
        lines.append("\n## deciding set: %d events at 4 weeks%s; per card %s" % (len(ev), " (three level events dropped, M2)" if drop else " (as drafted)", cnt))
        for S in (0.0, 0.02, 0.05, 0.10):
            a, b, lam = calibrate(S, S, np.random.default_rng(5))
            w = World(a, b, lam, 0.3)
            chk_c = skill_mc(w, np.random.default_rng(99)); chk_p = skill_mc(w, np.random.default_rng(98), kind="playbook") if b > 0 else 0.0
            for with_trend in ((False, True) if S in (0.0, 0.05) else (False,)):
                acc = {}
                for r in range(reps):
                    res = one_world(ev, w, rng, 0.3, with_trend, boot=(S == 0 and not drop and not with_trend and r < 600))
                    ever7 = ever2 = 0
                    for N in LOOKS:
                        for tag, fam in (("H7", F7), ("H2", F2)):
                            lab = labels(res[N], fam, ALPHA / 3)
                            a_ = acc.setdefault((tag, N), np.zeros((2, 7)))
                            a_[0] += np.array(lab) == 1; a_[1] += np.array(lab) == -1
                            if tag == "H7" and any(l == 1 for l in lab): ever7 = 1
                            if tag == "H2" and any(lab[i] == 1 for i in F2): ever2 = 1
                    acc["ever7"] = acc.get("ever7", 0) + ever7; acc["ever2"] = acc.get("ever2", 0) + ever2
                    # 'shown not to work' at ANY look for any single playbook (no look correction)
                    nw_any = any(labels(res[N], F7, ALPHA / 3)[i] == -1 for N in LOOKS for i in range(1, 6))
                    acc["nw_any_pb"] = acc.get("nw_any_pb", 0) + nw_any
                    nw_any2 = any(labels(res[N], F7, ALPHA / 3, True)[i] == -1 for N in LOOKS for i in range(1, 6))
                    acc["nw_any_pb2"] = acc.get("nw_any_pb2", 0) + nw_any2
                    for N in LOOKS:
                        a2 = acc.setdefault(("NWT", N), np.zeros(7)); a2 += np.array(labels(res[N], F7, ALPHA / 3, True)) == -1
                    if (S == 0 and not drop and not with_trend and r < 600):
                        for N in (13, 26):
                            acc[("boot", N)] = acc.get(("boot", N), 0) + (res[("boot", N)] < 0.05)
                            acc[("traw", N)] = acc.get(("traw", N), 0) + (res[("traw", N)] < 0.05)
                lines.append("### S=%.2f (check: control %.3f, playbook %.3f) comparison 1 %s" % (S, chk_c, chk_p, "vs usual AND trend (p = max)" if with_trend else "vs usual only"))
                lines.append("look | Holm over | P(shown): comp1, card1..card5, pooled | P(shown not to work): comp1, card1..5, pooled")
                for N in LOOKS:
                    for tag in ("H7", "H2"):
                        sh, nw = acc[(tag, N)] / reps
                        lines.append("%d | %s | %s | %s" % (N, "seven" if tag == "H7" else "1 and 3", " ".join("%.3f" % x for x in sh), " ".join("%.3f" % x for x in nw)))
                lines.append("ever 'shown' at any look: Holm over seven %.3f; Holm over 1 and 3 %.3f; any single playbook 'shown not to work' at any look %.3f (draft rule) / %.3f (as a Holm test at 0.05/3)"
                             % (acc["ever7"] / reps, acc["ever2"] / reps, acc["nw_any_pb"] / reps, acc["nw_any_pb2"] / reps))
                for N in LOOKS:
                    lines.append("  'shown not to work' as a Holm test, look %d: %s" % (N, " ".join("%.3f" % x for x in acc[("NWT", N)] / reps)))
                if ("boot", 26) in acc:
                    nb = min(reps, 600)
                    lines.append("comparison 1 alone, raw one-sided rejection at 0.05 (%d worlds): 13 cycles t %.3f / bootstrap %.3f; 26 cycles t %.3f / bootstrap %.3f"
                                 % (nb, acc[("traw", 13)] / nb, acc[("boot", 13)] / nb, acc[("traw", 26)] / nb, acc[("boot", 26)] / nb))
                print("\n".join(lines[-12:]), flush=True)
    lines.append("\nruntime %.0f s" % (time.time() - t0))
    od = os.path.join(os.path.dirname(__file__), "out"); os.makedirs(od, exist_ok=True)
    open(os.path.join(od, "check_power_part4%s.txt" % ("_clustered" if CLU else "")), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
