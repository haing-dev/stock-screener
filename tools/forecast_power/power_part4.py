"""Power check for MONITOR_PROTOCOL part 4 (scored forecasts), on INVENTED forecasts only.

Written 2026-12-21 with the draft of part 4 (docs/research/monitor/part4/PART4_DRAFT.md), before any code of the forecast
layer and before any forecast exists. Nothing here reads a market series. Every assumption is a named constant below and
is restated in docs/research/monitor/part4/POWER_PART4.md.

Structure taken from macro/forecasts/events_v1.json: which analyst answers which event at which horizons. Per cycle (one
every 28 days) every analyst answers its events; the control answers all of them. An answer resolves after its window;
a checkpoint at cycle N reads every answer resolved by then.

Invented world (per replication):
  - each event e has a usual rate p0_e ~ U(P0_LO, P0_HI), known exactly (the comparator 'usual rate');
  - its outcome over a window of k four-week blocks starting at cycle c is y = 1{X > z_e}, X = sum of k block shocks / sqrt(k),
    block shock u_{e,b} = sqrt(RHO) * s_e * G_b + sqrt(1 - RHO) * eps_{e,b}  (G_b common to all events in block b, s_e = +-1),
    so windows that overlap share shocks (13 weeks: 3 blocks, 52 weeks: 13 blocks) and events of one cycle are correlated;
  - the control sees T_c = X + sigma_c * eta; a playbook analyst sees the same T_c and its own T_p = X + sigma_p * eta';
    each states the exact conditional probability, then each of three runs adds logit noise N(0, TAU^2), is clipped to
    [0.02, 0.98], and the three are averaged (part 4: three runs, mean, clipping);
  - sigma_c is set so that the control's Brier skill against the usual rate equals the target S, and sigma_p so that the
    playbook's Brier skill against the control equals S (skill = 1 - mean Brier(A) / mean Brier(B), measured on 600,000
    invented answers). S = 0 for the control means: some information exactly offset by run noise.
Deciding statistic per comparison (method "t", the one part 4 registers): d_c = mean over the comparison's resolved answers of
cycle c of Brier(B) - Brier(A); one-sided t-test of mean d_c > 0 with a Newey-West variance and N - 1 degrees of freedom;
90% interval of the skill = (mean d -+ t_0.95 x se) / mean Brier(B). Method "boot4" (stationary block bootstrap of whole
cycles, mean block 4, centred p) is kept only to show why it was not chosen: it rejects too often with 13-52 cycles.
Answer sets ("variants"): "4" = answers whose window is at most about 4 weeks (4-week horizon, to X, X to X+5): windows
of different cycles do not overlap; "4+13" adds 13-week and other windows up to about 4 months; "all" adds 52 weeks.
Labels: shown = Holm-adjusted p < alpha over the seven comparisons AND the interval's lower end > 0; shown not to work =
the interval's upper end < SMALLEST (0.02); else undecided. Two alpha settings: 0.05 at every look, and 0.05 / 3 at each
of three looks (26, 39, 52 cycles), which is what part 4 registers.

Run: python3 tools/forecast_power/power_part4.py                       (main run: rho 0.30, 2,000 replications, about 2 minutes)
     python3 tools/forecast_power/power_part4.py --rho 0.1 --reps 1000      (and --rho 0.5: sensitivity, about 1.5-2 minutes each)
     python3 tools/forecast_power/power_part4.py --skills 0 --reps 300 --methods t,boot4   (why not the bootstrap)
Seed fixed (SEED); output in tools/forecast_power/out/. Needs numpy and scipy.
"""
import argparse
import json
import os
import time

import numpy as np
from scipy.stats import norm

SEED = 20261221
P0_LO, P0_HI = 0.15, 0.85      # assumption: spread of usual rates over events
RHO = 0.30                     # assumption: correlation of outcome shocks of different events inside one block (sensitivity 0.10, 0.50)
TAU = 0.25                     # assumption: run-to-run noise of one AI answer on the logit scale
RUNS = 3
CLIP = (0.02, 0.98)
SKILLS = [0.0, 0.02, 0.05, 0.10]
CHECKS = [13, 26, 39, 52]
METHODS = ["boot4", "t"]        # stationary block bootstrap (mean block 4 cycles) | t-test with Newey-West variance
VARIANTS = {"4": ("4", "to X", "X to X+5"), "4+13": ("4", "to X", "X to X+5", "13", "to J", "month M+3", "J to XM+1"),
            "all": None}
NWLAG = {"4": 1, "4+13": 4, "all": 14}   # Newey-West lag (cycles) per variant: the longest resolution lag in it
SMALLEST = 0.02                # smallest useful Brier skill (convention of part 4)
ALPHA = 0.05
LOOKS = 3                      # deciding looks at 26, 39 and 52 cycles: a second label set uses ALPHA / LOOKS at each look
# window classes: (span in 4-week blocks, cycles until resolved)
CLASS = {"4": (1, 1), "13": (3, 4), "52": (13, 14), "to X": (1, 1), "X to X+5": (1, 2), "to J": (3, 4),
         "J to XM+1": (3, 7), "month M+3": (3, 5)}
SEASONAL_SHARE = 3.5 / 12.0    # share of cycles with an origin from 1 October to 14 January
ANALYSTS = ["card1", "card2", "card3", "card4", "card5"]
COMPS = ["control vs usual rate"] + ["%s vs control" % a for a in ANALYSTS] + ["five playbooks pooled vs control"]


def load_structure(path):
    ev = json.load(open(path))["events"]
    events = []
    for e in ev:
        hs = [str(h) for h in e["horizons"]]
        events.append(dict(id=e["id"], cards=["card%d" % c for c in e["cards"]], classes=hs,
                           seasonal=e["asked"].startswith("only in cycles")))
    return events


# ------------------------------------------------------------------------------------------------ forecasts
def cond_prob(t, prec_sig, z):
    """P(X > z | signals), X ~ N(0,1), signals X + noise with total signal precision prec_sig and precision-weighted
    signal sum t (= sum of T_i / sigma_i^2)."""
    v = 1.0 / (1.0 + prec_sig)
    m = t * v
    return norm.sf((z - m) / np.sqrt(v))


def runs_mean(p, rng):
    lp = np.log(np.clip(p, 1e-9, 1 - 1e-9) / np.clip(1 - p, 1e-9, 1))
    out = np.zeros_like(p)
    for _ in range(RUNS):
        q = 1.0 / (1.0 + np.exp(-(lp + TAU * rng.standard_normal(p.shape))))
        out += np.clip(q, *CLIP)
    return out / RUNS


def skill_of(sig_c, sig_p, n, rng, against="usual"):
    """Monte Carlo skill: control against usual (sig_p None) or playbook against control."""
    p0 = rng.uniform(P0_LO, P0_HI, n)
    z = norm.isf(p0)
    x = rng.standard_normal(n)
    y = (x > z).astype(float)
    tc = x + sig_c * rng.standard_normal(n)
    pc = runs_mean(cond_prob(tc / sig_c ** 2, 1 / sig_c ** 2, z), rng)
    bc = np.mean((pc - y) ** 2)
    if against == "usual":
        return 1 - bc / np.mean((p0 - y) ** 2)
    tp = x + sig_p * rng.standard_normal(n)
    pp = runs_mean(cond_prob(tc / sig_c ** 2 + tp / sig_p ** 2, 1 / sig_c ** 2 + 1 / sig_p ** 2, z), rng)
    return 1 - np.mean((pp - y) ** 2) / bc


def calibrate(target, f, lo=-3.0, hi=6.0, it=30):
    """log-sigma bisection: skill falls as sigma rises."""
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if f(np.exp(mid)) > target:
            lo = mid
        else:
            hi = mid
    return np.exp(0.5 * (lo + hi))


# ------------------------------------------------------------------------------------------------ bootstrap
def stationary_idx(n, L, B, rng):
    """B x n matrix of cycle indices (circular stationary bootstrap, mean block L)."""
    idx = np.empty((B, n), dtype=np.int64)
    idx[:, 0] = rng.integers(0, n, B)
    newb = rng.random((B, n)) < 1.0 / L
    starts = rng.integers(0, n, (B, n))
    for j in range(1, n):
        idx[:, j] = np.where(newb[:, j], starts[:, j], (idx[:, j - 1] + 1) % n)
    return idx


def test(SA, SB, CN, idx):
    """SA, SB: per-cycle sums of Brier (analyst, comparator); CN: per-cycle counts. -> p, skill, lo, hi."""
    n = CN.sum()
    if n == 0:
        return 1.0, np.nan, np.nan, np.nan
    D = (SB.sum() - SA.sum()) / n
    sk = 1 - SA.sum() / SB.sum()
    a, b, c = SA[idx].sum(1), SB[idx].sum(1), CN[idx].sum(1)
    ok = c > 0
    Ds = (b[ok] - a[ok]) / c[ok]
    p = (1 + np.sum(Ds - D >= D)) / (1 + ok.sum())
    sks = 1 - a[ok] / b[ok]
    lo, hi = np.percentile(sks, [5, 95])
    return p, sk, lo, hi


def ttest_nw(SA, SB, CN, lag):
    """Per-cycle mean differences d_c = (SB_c - SA_c) / CN_c (cycles with answers, equal weight); one-sided t-test of
    mean d > 0 with a Newey-West (Bartlett) variance of the given lag and N - 1 degrees of freedom. -> p, skill, lo, hi
    (lo, hi = 90% interval of the skill: (mean d -+ t_0.95 x se) / mean per-answer Brier of the comparator)."""
    from scipy.stats import t as tdist
    ok = CN > 0
    n = int(ok.sum())
    if n < 3:
        return 1.0, np.nan, np.nan, np.nan
    d = (SB[ok] - SA[ok]) / CN[ok]
    m = d.mean()
    e = d - m
    v = np.dot(e, e) / n
    for j in range(1, min(lag, n - 1) + 1):
        v += 2 * (1 - j / (lag + 1)) * np.dot(e[j:], e[:-j]) / n
    se = np.sqrt(max(v, 1e-18) / n)
    tt = m / se
    p = tdist.sf(tt, n - 1)
    bb = SB[ok].sum() / CN[ok].sum()
    q = tdist.ppf(0.95, n - 1)
    sk = 1 - SA[ok].sum() / SB[ok].sum()
    return p, sk, (m - q * se) / bb, (m + q * se) / bb


def holm(ps):
    ps = np.asarray(ps)
    o = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i])
        adj[i] = min(1.0, run)
    return adj


# ------------------------------------------------------------------------------------------------ one replication
def replicate(events, sig, rng, Bn, n_cycles, rho):
    ne = len(events)
    nb = n_cycles + 20
    p0 = rng.uniform(P0_LO, P0_HI, ne)
    z = norm.isf(p0)
    sgn = rng.choice([-1.0, 1.0], ne)
    G = rng.standard_normal(nb)
    U = np.sqrt(rho) * sgn[:, None] * G[None, :] + np.sqrt(1 - rho) * rng.standard_normal((ne, nb))
    cs = np.concatenate([np.zeros((ne, 1)), np.cumsum(U, 1)], 1)
    seasonal_on = rng.random(n_cycles) < SEASONAL_SHARE
    sc, sp = sig
    # items: list of arrays per comparison key
    rows = []   # (cycle, lag, class number, event index, span)
    cls = list(CLASS)
    for ei, e in enumerate(events):
        for cl in e["classes"]:
            span, lag = CLASS[cl]
            for c in range(n_cycles):
                if e["seasonal"] and not seasonal_on[c]:
                    continue
                rows.append((c, lag, cls.index(cl), ei, span))
    rows = np.array(rows)
    c_, lag_, cl_, ei_, span_ = rows.T
    x = (cs[ei_, c_ + span_] - cs[ei_, c_]) / np.sqrt(span_)
    y = (x > z[ei_]).astype(float)
    tc = x + sc * rng.standard_normal(len(x))
    pc = runs_mean(cond_prob(tc / sc ** 2, 1 / sc ** 2, z[ei_]), rng)
    bs_u = (p0[ei_] - y) ** 2
    bs_c = (pc - y) ** 2
    bs_p = {}
    for a in ANALYSTS:   # each playbook analyst: own information and own runs on its own events
        tp = x + sp * rng.standard_normal(len(x))
        pp = runs_mean(cond_prob(tc / sc ** 2 + tp / sp ** 2, 1 / sc ** 2 + 1 / sp ** 2, z[ei_]), rng)
        bs_p[a] = (pp - y) ** 2
    card_of = [set(e["cards"]) for e in events]
    mine = {a: np.array([a in card_of[i] for i in ei_]) for a in ANALYSTS}
    res = {}
    for N in CHECKS:
        done = (c_ + lag_) <= N
        idx4 = stationary_idx(N, 4, Bn, rng) if "boot4" in METHODS else None
        for variant, keep in VARIANTS.items():
            use = done if keep is None else done & np.isin(cl_, [cls.index(k) for k in keep])
            def sums(mask, a_bs, b_bs):
                SA = np.bincount(c_[mask], a_bs[mask], N)
                SB = np.bincount(c_[mask], b_bs[mask], N)
                CN = np.bincount(c_[mask], None, N).astype(float)
                return SA, SB, CN
            groups = [sums(use, bs_c, bs_u)]
            for a in ANALYSTS:
                groups.append(sums(use & mine[a], bs_p[a], bs_c))
            pooled = [np.zeros(N), np.zeros(N), np.zeros(N)]
            for g in groups[1:]:
                for k in range(3):
                    pooled[k] = pooled[k] + g[k]
            groups.append(tuple(pooled))
            for M in METHODS:
                out = [test(*g, idx4) if M == "boot4" else ttest_nw(*g, NWLAG[variant]) for g in groups]
                ps = np.array([o[0] for o in out])
                adj = holm(ps)
                for al, tag in ((ALPHA, M), (ALPHA / LOOKS, M + "/looks")):
                    lab = []
                    for o, pa in zip(out, adj):
                        if pa < al and o[2] > 0:
                            lab.append(1)
                        elif o[3] < SMALLEST:
                            lab.append(-1)
                        else:
                            lab.append(0)
                    res[(N, variant, tag)] = (np.array(lab), np.array([o[1] for o in out]), np.array([g[2].sum() for g in groups]),
                                              ps)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=2000)
    ap.add_argument("--boot", type=int, default=999, help="bootstrap resamples (method boot4 only)")
    ap.add_argument("--rho", type=float, default=RHO)
    ap.add_argument("--events", default=os.path.join(os.path.dirname(__file__), "..", "..", "macro", "forecasts", "events_v1.json"))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "out"))
    ap.add_argument("--skills", default=",".join(str(s) for s in SKILLS))
    ap.add_argument("--methods", default="t", help="t and/or boot4, comma-separated (boot4 is slow and over-rejects: section 3 of POWER_PART4.md)")
    a = ap.parse_args()
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    events = load_structure(a.events)
    global METHODS
    METHODS = a.methods.split(",")
    skills = [float(s) for s in a.skills.split(",")]
    # calibration (independent of rho: skill is a property of one answer)
    cal = {}
    for s in skills:
        sc = calibrate(s, lambda sg: skill_of(sg, None, 600000, np.random.default_rng(SEED + 1)))
        if s == 0:
            sp = 1e6      # no extra information: the playbook equals the control in expectation (own runs)
        else:
            sp = calibrate(s, lambda sg: skill_of(sc, sg, 600000, np.random.default_rng(SEED + 2), "control"))
        chk_c = skill_of(sc, None, 600000, np.random.default_rng(SEED + 3))
        chk_p = skill_of(sc, sp, 600000, np.random.default_rng(SEED + 3), "control") if s > 0 else 0.0
        cal[s] = (sc, sp, chk_c, chk_p)
        print("calibration S=%.2f: sigma_c %.3f (check %.4f), sigma_p %.3g (check %.4f)" % (s, sc, chk_c, sp, chk_p), flush=True)
    results = {}
    for s in skills:
        acc = {}
        for r in range(a.reps):
            res = replicate(events, cal[s][:2], rng, a.boot, max(CHECKS), a.rho)
            for k, (lab, sk, n, ps) in res.items():
                A = acc.setdefault(k, dict(shown=np.zeros(7), notwork=np.zeros(7), any_shown=0, n=np.zeros(7), sk=np.zeros(7), raw=np.zeros(7)))
                A["raw"] += ps < ALPHA
                A["shown"] += lab == 1
                A["notwork"] += lab == -1
                A["any_shown"] += int((lab == 1).any())
                A["n"] += n
                A["sk"] += np.nan_to_num(sk)
            if s == 0:   # looks across checkpoints: ever 'shown' at 26, 39 or 52 (sequential looks)
                for variant in VARIANTS:
                    for M in [m + x for m in METHODS for x in ("", "/looks")]:
                        for looks in ((26, 39, 52), (26, 52), (39, 52)):
                            ever = any((res[(N, variant, M)][0] == 1).any() for N in looks)
                            key = ("ever", looks, variant, M)
                            acc.setdefault(key, dict(count=0))["count"] += int(ever)
            if (r + 1) % 100 == 0:
                print("  S=%.2f rep %d (%.0f s)" % (s, r + 1, time.time() - t0), flush=True)
        results[s] = acc
    os.makedirs(a.out, exist_ok=True)
    lines = ["# power_part4 output (seed %d, reps %d, bootstrap %d, rho %.2f, tau %.2f, %d events)" % (SEED, a.reps, a.boot, a.rho, TAU, len(events)),
             "calibration: " + "; ".join("S=%.2f sigma_c=%.3f (control skill %.4f) sigma_p=%.3g (playbook skill %.4f)" % (s, cal[s][0], cal[s][2], cal[s][1], cal[s][3]) for s in skills), ""]
    for s in skills:
        acc = results[s]
        for variant in VARIANTS:
            for M in [m + x for m in METHODS for x in ("", "/looks")]:
                lines.append("## S=%.2f variant=%s method=%s   (cells: P(shown) / P(shown not to work) / P(raw one-sided p < 0.05); mean resolved answers)" % (s, variant, M))
                lines.append("cycles | " + " | ".join(COMPS) + " | any shown")
                for N in CHECKS:
                    A = acc[(N, variant, M)]
                    sh, nw, rw, nn = A["shown"] / a.reps, A["notwork"] / a.reps, A["raw"] / a.reps, A["n"] / a.reps
                    lines.append("%d | " % N + " | ".join("%.3f/%.3f/%.3f (n %.0f)" % (x, y, w, m) for x, y, w, m in zip(sh, nw, rw, nn))
                                 + " | %.3f" % (A["any_shown"] / a.reps))
                if s == 0:
                    for looks in ((26, 39, 52), (26, 52), (39, 52)):
                        lines.append("ever shown at looks %s (any comparison): %.3f" % (looks, acc[("ever", looks, variant, M)]["count"] / a.reps))
                lines.append("")
    txt = "\n".join(lines)
    open(os.path.join(a.out, "power_part4_rho%.2f.txt" % a.rho), "w").write(txt + "\n")
    print(txt)
    print("runtime %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
