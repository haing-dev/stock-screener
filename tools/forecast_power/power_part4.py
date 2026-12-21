"""Power check for MONITOR_PROTOCOL part 4 (scored forecasts), on INVENTED forecasts only. Version 2 (2026-12-21).

Version 1 (commit 8de64b9; outputs out/power_part4_rho*.txt, out/power_part4_boot4_null_rho0.30.txt, kept unchanged)
compared answer sets and tests and led to the choice "4-week answers decide, t-test on cycle means". Version 2 simulates
the test AS IT WILL BE REGISTERED after the independent check (CHECK_PART4_REGISTRATION.md, 95af266):
  - M1  comparison 1 (control against the base rates) leaves out the three level events (field "comparison1": false in
        macro/forecasts/events_v1.json); they stay in comparisons 2a-2e and 3;
  - M6  "shown" only for comparisons 1 and 3: Holm over these two at 0.05/3 per look AND the 90% interval of the skill
        above 0; "shown not to work" for 1 and 3: one-sided test of "skill >= 0.02" rejected with a Holm-adjusted p (over
        1 and 3) below 0.05/3; both at once = "shown, but below the useful size" (not shown); single playbooks: no
        label at 26 and 39 cycles, at 52 cycles "shown not to work" if the one-sided test of "skill >= 0.02" rejects at
        0.05/5, never "shown";
  - M10 Newey-West lag 1 cycle in every deciding comparison;
  - S2  both baselines clipped to [0.02, 0.98] before any Brier score (no effect here: invented usual rates lie in
        0.15-0.85);
  - S3  the skill = mean d / mean over the same cycles of the per-cycle mean Brier of B; the interval is centred on it.
The world (unchanged from version 1): structure read from events_v1.json (who answers which event, at which windows);
one cycle every 28 days; per event a usual rate p0 ~ U(P0_LO, P0_HI); outcome over k four-week blocks y = 1{X > z},
X = sum of k block shocks / sqrt(k), block shock = sqrt(RHO) * s_e * G_b + sqrt(1 - RHO) * eps; the control sees
X + sigma_c * eta, a playbook sees the same and its own X + sigma_p * eta'; each states the exact conditional chance;
three runs add logit noise TAU, are clipped to [0.02, 0.98] and averaged. sigma_c and sigma_p are calibrated so that
the control's Brier skill against the usual rate, and each playbook's against the control, equal S.
The trend-conditional rate is taken equal to the usual rate (comparison 1 is run once).
This model is the pessimistic end of the range; the independent check's own model (tools/forecast_power/check/) is the
optimistic end (POWER_PART4.md section 6).

Run: python3 tools/forecast_power/power_part4.py                  (rho 0.30, 2,000 worlds per skill level, a few minutes)
     python3 tools/forecast_power/power_part4.py --rho 0.1 --reps 1000   (and --rho 0.5)
Seed fixed (SEED); output tools/forecast_power/out/power_part4_v2_rho<rho>.txt. Needs numpy and scipy.
"""
import argparse
import json
import os
import time

import numpy as np
from scipy.stats import norm
from scipy.stats import t as tdist

SEED = 20261221
P0_LO, P0_HI = 0.15, 0.85      # assumption: spread of usual rates over events
RHO = 0.30                     # assumption: correlation of different events' shocks inside one 4-week block
TAU = 0.25                     # assumption: run-to-run noise of one AI answer on the logit scale
RUNS = 3
CLIP = (0.02, 0.98)
SKILLS = [0.0, 0.02, 0.05, 0.10]
LOOKS = [26, 39, 52]
REPORT = 13                    # descriptive report, no label
SMALLEST = 0.02                # smallest useful Brier skill (convention of part 4)
ALPHA = 0.05
NLOOKS = 3
NWLAG = 1                      # M10
DECIDING = ("4", "to X", "X to X+5")          # 4-week answers (4.8 item 3)
CLASS = {"4": (1, 1), "to X": (1, 1), "X to X+5": (1, 2)}   # (span in 4-week blocks, cycles until resolved)
ANALYSTS = ["card1", "card2", "card3", "card4", "card5"]
COMPS = ["control vs base rates"] + ["%s vs control" % a for a in ANALYSTS] + ["five playbooks pooled vs control"]


def load_structure(path):
    ev = json.load(open(path))["events"]
    out = []
    for e in ev:
        hs = [str(h) for h in e["horizons"] if str(h) in DECIDING]
        if not hs:
            continue
        out.append(dict(id=e["id"], cards=["card%d" % c for c in e["cards"]], classes=hs,
                        comp1=e.get("comparison1", True)))
    return out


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


# ------------------------------------------------------------------------------------------------ test (4.8 items 4-6)
def nw_test(SA, SB, CN, lag=NWLAG):
    """Per-cycle mean differences d_c = (SB_c - SA_c) / CN_c over cycles with answers. -> dict with
    p (one-sided, H0 mean d <= 0), p_nw (one-sided, H0 skill >= SMALLEST), skill, lo, hi (90% interval of the skill)."""
    ok = CN > 0
    n = int(ok.sum())
    if n < 3:
        return None
    d = (SB[ok] - SA[ok]) / CN[ok]
    bb = np.mean(SB[ok] / CN[ok])                       # S3: mean over cycles of the per-cycle mean Brier of B
    m = d.mean()
    e = d - m
    v = np.dot(e, e) / n
    for j in range(1, min(lag, n - 1) + 1):
        v += 2 * (1 - j / (lag + 1)) * np.dot(e[j:], e[:-j]) / n
    se = np.sqrt(max(v, 1e-18) / n)
    q = tdist.ppf(0.95, n - 1)
    return dict(p=tdist.sf(m / se, n - 1), p_nw=tdist.cdf((m - SMALLEST * bb) / se, n - 1),
                skill=m / bb, lo=(m - q * se) / bb, hi=(m + q * se) / bb)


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


def labels(res, N):
    """Registered labels at look N for the seven comparisons: 'shown', 'shown_small', 'notwork', 'undecided', 'none'."""
    out = ["none"] * 7
    a = ALPHA / NLOOKS
    two = [0, 6]
    if all(res[i] is not None for i in two):
        ps = holm([res[i]["p"] for i in two])
        pn = holm([res[i]["p_nw"] for i in two])
        for k, i in enumerate(two):
            sh = ps[k] < a and res[i]["lo"] > 0
            nw = pn[k] < a
            out[i] = "shown_small" if (sh and nw) else "shown" if sh else "notwork" if nw else "undecided"
    for i in range(1, 6):
        if N == 52 and res[i] is not None:
            out[i] = "notwork" if res[i]["p_nw"] < ALPHA / 5 else "undecided"
    return out


# ------------------------------------------------------------------------------------------------ one world
def replicate(events, sig, rng, n_cycles, rho):
    ne = len(events)
    nb = n_cycles + 4
    p0 = rng.uniform(P0_LO, P0_HI, ne)
    z = norm.isf(p0)
    sgn = rng.choice([-1.0, 1.0], ne)
    G = rng.standard_normal(nb)
    U = np.sqrt(rho) * sgn[:, None] * G[None, :] + np.sqrt(1 - rho) * rng.standard_normal((ne, nb))
    cs = np.concatenate([np.zeros((ne, 1)), np.cumsum(U, 1)], 1)
    sc, sp = sig
    rows = []
    for ei, e in enumerate(events):
        for cl in e["classes"]:
            span, lag = CLASS[cl]
            for c in range(n_cycles):
                rows.append((c, lag, ei, span))
    c_, lag_, ei_, span_ = np.array(rows).T
    x = (cs[ei_, c_ + span_] - cs[ei_, c_]) / np.sqrt(span_)
    y = (x > z[ei_]).astype(float)
    tc = x + sc * rng.standard_normal(len(x))
    pc = runs_mean(cond_prob(tc / sc ** 2, 1 / sc ** 2, z[ei_]), rng)
    bs_u = (np.clip(p0[ei_], *CLIP) - y) ** 2           # S2
    bs_c = (pc - y) ** 2
    bs_p = {}
    for a in ANALYSTS:
        tp = x + sp * rng.standard_normal(len(x))
        pp = runs_mean(cond_prob(tc / sc ** 2 + tp / sp ** 2, 1 / sc ** 2 + 1 / sp ** 2, z[ei_]), rng)
        bs_p[a] = (pp - y) ** 2
    comp1 = np.array([events[i]["comp1"] for i in ei_])
    mine = {a: np.array([a in events[i]["cards"] for i in ei_]) for a in ANALYSTS}
    res = {}
    for N in [REPORT] + LOOKS:
        done = (c_ + lag_) <= N

        def sums(mask, a_bs, b_bs):
            return (np.bincount(c_[mask], a_bs[mask], N), np.bincount(c_[mask], b_bs[mask], N),
                    np.bincount(c_[mask], None, N).astype(float))
        groups = [sums(done & comp1, bs_c, bs_u)]
        for a in ANALYSTS:
            groups.append(sums(done & mine[a], bs_p[a], bs_c))
        pooled = [sum(g[k] for g in groups[1:]) for k in range(3)]
        groups.append(tuple(pooled))
        res[N] = ([nw_test(*g) for g in groups], [g[2].sum() for g in groups])
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=2000)
    ap.add_argument("--rho", type=float, default=RHO)
    ap.add_argument("--events", default=os.path.join(os.path.dirname(__file__), "..", "..", "macro", "forecasts", "events_v1.json"))
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "out"))
    ap.add_argument("--skills", default=",".join(str(s) for s in SKILLS))
    a = ap.parse_args()
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    events = load_structure(a.events)
    skills = [float(s) for s in a.skills.split(",")]
    cal = {}
    for s in skills:
        sc = calibrate(s, lambda sg: skill_of(sg, None, 600000, np.random.default_rng(SEED + 1)))
        sp = 1e6 if s == 0 else calibrate(s, lambda sg: skill_of(sc, sg, 600000, np.random.default_rng(SEED + 2), "control"))
        chk_c = skill_of(sc, None, 600000, np.random.default_rng(SEED + 3))
        chk_p = skill_of(sc, sp, 600000, np.random.default_rng(SEED + 3), "control") if s > 0 else 0.0
        cal[s] = (sc, sp, chk_c, chk_p)
        print("calibration S=%.2f: sigma_c %.3f (skill %.4f), sigma_p %.3g (skill %.4f)" % (s, sc, chk_c, sp, chk_p), flush=True)
    cnt = {k: sum(k in e["cards"] for e in events) for k in ANALYSTS}
    lines = ["# power_part4 v2 (registered test; seed %d, worlds %d per skill, rho %.2f, tau %.2f)" % (SEED, a.reps, a.rho, TAU),
             "deciding events (4-week windows): control %d, of which %d in comparison 1 (level events out); per card %s"
             % (len(events), sum(e["comp1"] for e in events), cnt),
             "calibration: " + "; ".join("S=%.2f control skill %.4f, playbook skill %.4f" % (s, cal[s][2], cal[s][3]) for s in skills), ""]
    for s in skills:
        L = {N: {k: np.zeros(7) for k in ("shown", "shown_small", "notwork", "rawpass")} for N in LOOKS}
        nsum = {N: np.zeros(7) for N in [REPORT] + LOOKS}
        ever13 = 0
        any_pb_nw52 = 0
        for r in range(a.reps):
            res = replicate(events, cal[s][:2], rng, max(LOOKS), a.rho)
            ev = False
            for N in LOOKS:
                R, n = res[N]
                nsum[N] += np.array(n)
                lab = labels(R, N)
                for i, l in enumerate(lab):
                    if l in ("shown", "shown_small", "notwork"):
                        L[N][l][i] += 1
                    if R[i] is not None and R[i]["p"] < ALPHA / NLOOKS:
                        L[N]["rawpass"][i] += 1
                if lab[0] == "shown" or lab[6] == "shown":
                    ev = True
                if N == 52 and any(lab[i] == "notwork" for i in range(1, 6)):
                    any_pb_nw52 += 1
            ever13 += ev
            nsum[REPORT] += np.array(res[REPORT][1])
            if (r + 1) % 500 == 0:
                print("  S=%.2f world %d (%.0f s)" % (s, r + 1, time.time() - t0), flush=True)
        R_ = a.reps
        lines.append("## true skill S = %.2f" % s)
        lines.append("look | comparison 1: shown / shown-small / not-to-work | pooled: shown / shown-small / not-to-work | "
                     "single playbooks card1..card5: not-to-work (52 only) | single playbooks: p below 0.05/3 (printed only, never a label) | answers: comp1 / card1..5 / pooled")
        for N in LOOKS:
            g = L[N]
            lines.append("%d | %.3f / %.3f / %.3f | %.3f / %.3f / %.3f | %s | %s | %s" % (
                N, g["shown"][0] / R_, g["shown_small"][0] / R_, g["notwork"][0] / R_,
                g["shown"][6] / R_, g["shown_small"][6] / R_, g["notwork"][6] / R_,
                " ".join("%.3f" % (g["notwork"][i] / R_) for i in range(1, 6)),
                " ".join("%.3f" % (g["rawpass"][i] / R_) for i in range(1, 6)),
                " / ".join("%.0f" % (x / R_) for x in nsum[N])))
        lines.append("any 'shown' (comparison 1 or 3) at any of the three looks: %.3f" % (ever13 / R_))
        lines.append("any single playbook 'shown not to work' at 52 cycles: %.3f" % (any_pb_nw52 / R_))
        lines.append("answers at the 13-cycle report: %s" % " / ".join("%.0f" % (x / R_) for x in nsum[REPORT]))
        lines.append("")
    lines.append("runtime %.0f s" % (time.time() - t0))
    os.makedirs(a.out, exist_ok=True)
    txt = "\n".join(lines)
    open(os.path.join(a.out, "power_part4_v2_rho%.2f.txt" % a.rho), "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
