"""Referee's probes of the yearly weight rule (OPEN-W). Invented data only.
python3 -I ref_w.py > ref_w_output.txt
"""
import numpy as np

SEED = 77001


def round_points(w):
    """whole points by largest remainders (ties: order P, F, J, S)."""
    f = np.floor(w + 1e-12)
    k = int(round(100 - f.sum()))
    rem = w - f
    order = sorted(range(len(w)), key=lambda i: (-rem[i], i))
    for i in order[:k]:
        f[i] += 1
    return f


def w_rule(x, cost, start, a=0.3, lo=0.6, hi=1.4, floor=5.0, rnd=True, xcorr=None):
    """the rule as the proposal's W5 writes it. x: months x families; cost in information-ratio units a year.
    xcorr: series to take the correlations from (if None, x)."""
    T = x.shape[0]
    q = np.sqrt(12) * x.mean(0) / x.std(0, ddof=1)
    q1 = 0.5 * q + 0.5 * q.mean()
    u = q1 - cost
    C = np.corrcoef(x if xcorr is None else xcorr, rowvar=False)
    n = len(u)
    off = (C.sum() - n) / (n * (n - 1))
    C1 = 0.25 * C + 0.75 * off
    c_f = (C1.sum(1) - np.diag(C1)) / (n - 1)
    D = 1.0 - c_f
    z = (u - u.mean()) * np.sqrt(T / 12.0)
    G = np.clip(1.0 + a * z, lo, hi)
    w = start * D * G
    w = 100.0 * w / w.sum()
    for _ in range(8):
        low = w < floor - 1e-12
        if not low.any():
            break
        w[low] = floor
        fixed = np.isclose(w, floor)
        w[~fixed] *= (100.0 - floor * fixed.sum()) / w[~fixed].sum()
    return round_points(w) if rnd else w


def draws(rng, T, R, dist="normal", phi=0.0, vol=None):
    L = np.linalg.cholesky(R)
    n = R.shape[0]
    if dist == "normal":
        e = rng.standard_normal((T, n))
    else:                                   # Student t with 3 degrees of freedom, unit variance
        e = rng.standard_t(3, size=(T, n)) / np.sqrt(3.0)
    e = e @ L.T
    if phi:
        y = np.empty_like(e)
        y[0] = e[0]
        for t in range(1, T):
            y[t] = phi * y[t - 1] + np.sqrt(1 - phi ** 2) * e[t]
        e = y
    if vol is not None:                     # volatility that changes over time (same for all families)
        e = e * vol[:, None]
    return e


BASE_R = np.array([[1, .2, .1, .1], [.2, 1, .5, .1], [.1, .5, 1, .1], [.1, .1, .1, 1.0]])
HIGH_R = np.full((4, 4), 0.85) + 0.15 * np.eye(4)
ZERO_R = np.eye(4)
BASE_C = np.array([0.05, 0.10, 0.05, 0.05])


def run(title, start, ir=(0, 0, 0, 0), R=BASE_R, cost=BASE_C, dist="normal", phi=0.0, a=0.3, lo=0.6, hi=1.4,
        paths=4000, years=(1, 2, 3, 5, 10, 15), garch=False, rnd=True, seed=SEED):
    rng = np.random.default_rng(seed)
    start = np.array(start, float)
    mu = np.array(ir) / np.sqrt(12)
    res = {y: [] for y in years}
    for _ in range(paths):
        T = 12 * max(years)
        vol = None
        if garch:
            v = np.exp(np.cumsum(rng.standard_normal(T)) * 0.15)
            vol = v / np.sqrt((v ** 2).mean())
        x = draws(rng, T, R, dist, phi, vol) + mu
        for y in years:
            res[y].append(w_rule(x[:12 * y], cost, start, a, lo, hi, rnd=rnd))
    print("\n%s | start %s | IR %s | slope %.2f" % (title, "/".join("%g" % s for s in start),
                                                    "/".join("%g" % v for v in ir), a))
    print("  year | mean P F J S          | P 5-95th   | P outside a quarter of start | P moved 5+ points | J 5-95th | J outside a quarter")
    for y in years:
        w = np.array(res[y])
        m = w.mean(0)
        p5, p95 = np.percentile(w, [5, 95], axis=0)
        out0 = np.mean(np.abs(w[:, 0] / start[0] - 1) > 0.25)
        mv = np.mean(np.abs(w[:, 0] - start[0]) >= 5)
        out2 = np.mean(np.abs(w[:, 2] / start[2] - 1) > 0.25)
        print("  %4d | %5.1f %5.1f %5.1f %5.1f | %4.0f-%4.0f | %5.1f%% | %5.1f%% | %4.0f-%4.0f | %5.1f%%" % (
            y, m[0], m[1], m[2], m[3], p5[0], p95[0], 100 * out0, 100 * mv, p5[2], p95[2], 100 * out2))


def run_judge(title, start, mode, rho_js=0.6, rho_ss=0.5, paths=4000, years=(1, 3, 5, 10, 15), seed=SEED + 5,
              ir_shadow=(0.0, 0.0), ir_j=0.0):
    """J's figure is its own book minus a yardstick built from two shadow books. No skill unless stated.
    mode: 'better' (the shadow with the higher mean over the record), 'blend' (mean of the two), 'figs' (first only),
    'own' (no yardstick)."""
    rng = np.random.default_rng(seed)
    start = np.array(start, float)
    # order of series: P, F, S, J, shadow1 (figures only), shadow2 (name only)
    R = np.array([[1, .2, .1, .1, .2, .1],
                  [.2, 1, .1, .5, .6, .2],
                  [.1, .1, 1, .1, .1, .1],
                  [.1, .5, .1, 1, rho_js, rho_js],
                  [.2, .6, .1, rho_js, 1, rho_ss],
                  [.1, .2, .1, rho_js, rho_ss, 1.0]])
    L = np.linalg.cholesky(R)
    mu = np.array([0, 0, 0, ir_j, ir_shadow[0], ir_shadow[1]]) / np.sqrt(12)
    res = {y: [] for y in years}
    for _ in range(paths):
        e = rng.standard_normal((12 * max(years), 6)) @ L.T + mu
        for y in years:
            s = e[:12 * y]
            if mode == "better":
                k = 4 if s[:, 4].mean() >= s[:, 5].mean() else 5
                jfig = s[:, 3] - s[:, k]
            elif mode == "blend":
                jfig = s[:, 3] - 0.5 * (s[:, 4] + s[:, 5])
            elif mode == "figs":
                jfig = s[:, 3] - s[:, 4]
            else:
                jfig = s[:, 3]
            x = np.column_stack([s[:, 0], s[:, 1], jfig, s[:, 2]])
            own = np.column_stack([s[:, 0], s[:, 1], s[:, 3], s[:, 2]])
            res[y].append(w_rule(x, BASE_C * np.array([1, 1, 0, 1]), start, xcorr=own))
    print("\n%s | yardstick: %s | start %s | corr judge-shadow %.1f, shadow-shadow %.1f | IR judge %.1f, shadows %s" % (
        title, mode, "/".join("%g" % s for s in start), rho_js, rho_ss, ir_j, ir_shadow))
    print("  year | mean P F J S | J 5-95th | J below start | J above start")
    for y in years:
        w = np.array(res[y])
        m = w.mean(0)
        p5, p95 = np.percentile(w[:, 2], [5, 95])
        print("  %4d | %5.1f %5.1f %5.2f %5.1f | %4.0f-%4.0f | %5.1f%% | %5.1f%%" % (
            y, m[0], m[1], m[2], m[3], p5, p95, 100 * np.mean(w[:, 2] < start[2]), 100 * np.mean(w[:, 2] > start[2])))


if __name__ == "__main__":
    print("REFEREE, PART W. The rule as written, with whole points. 4,000 runs each.")
    run("A. lead's base case, whole points", (40, 40, 10, 10))
    run("A2. same, not rounded (the lead's own form)", (40, 40, 10, 10), rnd=False)
    run("B. start 10/70/10/10", (10, 70, 10, 10))
    run("C. fat tails (Student t, 3 degrees of freedom)", (40, 40, 10, 10), dist="t3")
    run("D. figures autocorrelated 0.2", (40, 40, 10, 10), phi=0.2)
    run("D2. figures autocorrelated 0.4", (40, 40, 10, 10), phi=0.4)
    run("E. volatility that wanders over time", (40, 40, 10, 10), garch=True)
    run("F. families correlated 0.85", (40, 40, 10, 10), R=HIGH_R)
    run("F2. families uncorrelated", (40, 40, 10, 10), R=ZERO_R)
    run("G. purchases costly (0.50 a year in IR units, others 0.05)", (40, 40, 10, 10), cost=np.array([0.5, .05, .05, .05]))
    run("G2. purchases costly, start 10/70/10/10", (10, 70, 10, 10), cost=np.array([0.5, .05, .05, .05]))
    run("H. fat tails + autocorrelation 0.2 + wandering volatility, start 10/70/10/10", (10, 70, 10, 10), dist="t3",
        phi=0.2, garch=True)
    run("I. all at once, start 40/40/10/10", (40, 40, 10, 10), dist="t3", phi=0.2, garch=True)
    run("J. purchases truly better by 0.5", (40, 40, 10, 10), ir=(0.5, 0, 0, 0))
    run("K. purchases truly worse by 0.5, start 10/70/10/10", (10, 70, 10, 10), ir=(-0.5, 0, 0, 0))
    for mode in ("own", "better", "blend", "figs"):
        run_judge("JUDGE no skill anywhere", (40, 40, 10, 10), mode)
    run_judge("JUDGE no skill, shadows nearly the same book as the judge", (40, 40, 10, 10), "better", rho_js=0.9, rho_ss=0.85)
    run_judge("JUDGE no skill, shadows unlike each other", (40, 40, 10, 10), "better", rho_js=0.4, rho_ss=0.0)
    run_judge("JUDGE copies a skilled figures shadow (both 0.5), name-only 0", (40, 40, 10, 10), "better", ir_j=0.5, ir_shadow=(0.5, 0.0))
    run_judge("JUDGE copies a skilled figures shadow (both 0.5), name-only 0", (40, 40, 10, 10), "blend", ir_j=0.5, ir_shadow=(0.5, 0.0))
    run_judge("JUDGE truly better than both shadows by 0.5", (40, 40, 10, 10), "better", ir_j=0.5)
