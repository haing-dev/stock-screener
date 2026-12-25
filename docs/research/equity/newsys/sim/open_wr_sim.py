"""Simulations for the proposal that closes OPEN-W (yearly weight rule) and OPEN-R (reading rule) of
SYSTEM_REGISTRATION_v1. Invented data only: no return, no ledger, no study figure is read.

  python3 open_wr_sim.py > open_wr_sim_output.txt        (seeded; about a minute)

Part W: four family series of monthly "plain book" excess returns in units of their own standard deviation.
Part R: one book, its figures-only shadow and 1,000 random books, read once a year for ten years.
"""
import numpy as np

SEED = 20261225
FAM = ("P", "F", "J", "S")


# ---------------------------------------------------------------- part W: the yearly weight rule as proposed
def w_rule(x, cost, start, a=0.3, b=0.4, floor=5.0):
    """x: months x families (excess of each family's plain book); cost: yearly cost in the same units as the yearly
    information ratio; start: starting weights in points. Returns weights in points (sum 100)."""
    T = x.shape[0]
    q = np.sqrt(12) * x.mean(0) / x.std(0, ddof=1)       # yearly information ratio of each family
    q1 = 0.5 * q + 0.5 * q.mean()                        # performance shrunk by half toward the pooled value
    u = q1 - cost                                        # costs off after shrinking
    C = np.corrcoef(x, rowvar=False)
    n = len(u)
    off = (C.sum() - n) / (n * (n - 1))                  # pooled value of the correlations
    C1 = 0.25 * C + 0.75 * off                           # correlations shrunk by three quarters
    c_f = (C1.sum(1) - np.diag(C1)) / (n - 1)            # each family's average shrunk correlation with the others
    D = 1.0 - c_f                                        # a family that moves with the others counts for less
    z = (u - u.mean()) * np.sqrt(T / 12.0)               # in units that do not grow or shrink with the record's length
    G = np.clip(1.0 + a * z, 1.0 - b, 1.0 + b)
    w = start * D * G
    w = 100.0 * w / w.sum()
    for _ in range(8):                                   # floor of 5 points, the rest rescaled
        low = w < floor
        if not low.any():
            break
        w[low] = floor
        w[~low] *= (100.0 - floor * low.sum()) / w[~low].sum()
    return w


def sim_w(start, ir, a, b, paths=4000, years=(1, 3, 5, 10, 15), seed=SEED):
    rng = np.random.default_rng(seed)
    R = np.array([[1, .2, .1, .1], [.2, 1, .5, .1], [.1, .5, 1, .1], [.1, .1, .1, 1.0]])
    L = np.linalg.cholesky(R)
    cost = np.array([0.05, 0.10, 0.05, 0.05])
    mu = np.array(ir) / np.sqrt(12)
    out = {y: [] for y in years}
    for _ in range(paths):
        x = rng.standard_normal((12 * max(years), 4)) @ L.T + mu
        for y in years:
            out[y].append(w_rule(x[:12 * y], cost, np.array(start, float), a, b))
    return {y: np.array(v) for y, v in out.items()}


def show_w(title, start, ir, a, b):
    res = sim_w(start, ir, a, b)
    print("\n%s | start %s | true yearly information ratios %s | slope %.1f, limit %.0f%%" % (
        title, "/".join(str(s) for s in start), "/".join("%.1f" % v for v in ir), a, 100 * b))
    print("  year | mean weight P F J S | 5th-95th percentile of P | of F | share of runs with P outside +-25%% of its start")
    for y, w in res.items():
        m = w.mean(0)
        p5, p95 = np.percentile(w, [5, 95], axis=0)
        outside = np.mean(np.abs(w[:, 0] / start[0] - 1) > 0.25)
        print("  %4d | %5.1f %5.1f %5.1f %5.1f | %5.1f-%5.1f | %5.1f-%5.1f | %4.1f%%" % (
            y, m[0], m[1], m[2], m[3], p5[0], p95[0], p5[1], p95[1], 100 * outside))


# ---------------------------------------------------------------- part R: the reading rule as proposed
def sim_r(ir_vs_chance=0.0, ir_vs_shadow=0.0, rho=0.6, paths=4000, looks=10, nrand=1000, seed=SEED + 1):
    """monthly active returns in units of their own standard deviation. Returns, per path and look: the book's place
    among the random books (share of random books behind it, on the running sum) and the t of book minus shadow."""
    rng = np.random.default_rng(seed)
    place = np.empty((paths, looks))
    tstat = np.empty((paths, looks))
    for i in range(paths):
        b = rng.standard_normal(12 * looks) + ir_vs_chance / np.sqrt(12)
        s = rho * (b - ir_vs_chance / np.sqrt(12)) + np.sqrt(1 - rho ** 2) * rng.standard_normal(12 * looks) \
            + (ir_vs_chance - ir_vs_shadow * np.sqrt(2 - 2 * rho)) / np.sqrt(12)
        r = np.cumsum(rng.standard_normal((looks, nrand)) * np.sqrt(12), axis=0)      # random books, yearly sums
        cb = np.cumsum(b)[11::12]
        place[i] = (r < cb[:, None]).mean(1)
        d = b - s
        for k in range(looks):
            dk = d[:12 * (k + 1)]
            tstat[i, k] = dk.mean() / (dk.std(ddof=1) / np.sqrt(len(dk)))
    return place, tstat


def show_r():
    print("\n\nPART R. Share of runs with the label 'ahead' at one or more of the first n yearly readings")
    print("(ahead = place among the random books at or above the bar AND t of book minus shadow at or above the bar)")
    for rho in (0.3, 0.6, 0.8):
        place, t = sim_r(0.0, 0.0, rho)
        print("\n no skill, correlation of book and shadow %.1f" % rho)
        print("   place bar | t bar | by reading 1 | 3 | 5 | 10 | place alone by 10 | t alone by 10")
        for pb in (0.95, 0.975, 0.99):
            for tb in (1.65, 2.0, 2.3):
                both = (place >= pb) & (t >= tb)
                print("   %9.3f | %5.2f | %5.1f%% | %5.1f%% | %5.1f%% | %5.1f%% | %5.1f%% | %5.1f%%" % (
                    pb, tb, 100 * both[:, :1].any(1).mean(), 100 * both[:, :3].any(1).mean(),
                    100 * both[:, :5].any(1).mean(), 100 * both.any(1).mean(),
                    100 * (place >= pb).any(1).mean(), 100 * (t >= tb).any(1).mean()))
    print("\n the proposed bars (place 0.95 or 0.05, t 2.0 or -2.0), correlation of book and shadow 0.6")
    print("   yearly information ratio against chance / against the shadow | 'ahead' by reading 1 | 3 | 5 | 10 |"
          " 'figures carry it' at reading 10 | 'behind' by 10")
    for a, s in ((0.0, 0.0), (0.5, 0.0), (0.5, 0.3), (0.7, 0.5), (1.0, 0.7), (-0.5, -0.3)):
        place, t = sim_r(a, s, 0.6)
        both = (place >= 0.95) & (t >= 2.0)
        behind = (place <= 0.05) & (t <= -2.0)
        carry = (place[:, -1] >= 0.95) & (t[:, -1] < 2.0)
        print("   %4.1f / %4.1f | %5.1f%% | %5.1f%% | %5.1f%% | %5.1f%% | %5.1f%% | %5.1f%%" % (
            a, s, 100 * both[:, :1].any(1).mean(), 100 * both[:, :3].any(1).mean(),
            100 * both[:, :5].any(1).mean(), 100 * both.any(1).mean(), 100 * carry.mean(), 100 * behind.any(1).mean()))


if __name__ == "__main__":
    print("PART W. The yearly weight rule on invented data (4,000 runs each)")
    for a in (0.2, 0.3, 0.4):
        show_w("no skill anywhere", (40, 40, 10, 10), (0, 0, 0, 0), a, 0.4)
    show_w("no skill anywhere", (10, 70, 10, 10), (0, 0, 0, 0), 0.3, 0.4)
    show_w("purchases truly better", (40, 40, 10, 10), (0.5, 0, 0, 0), 0.3, 0.4)
    show_w("purchases truly better", (10, 70, 10, 10), (0.5, 0, 0, 0), 0.3, 0.4)
    show_w("purchases truly worse", (40, 40, 10, 10), (-0.5, 0, 0, 0), 0.3, 0.4)
    show_w("judgment truly better", (40, 40, 10, 10), (0, 0, 0.5, 0), 0.3, 0.4)
    show_w("all equally good", (40, 40, 10, 10), (0.4, 0.4, 0.4, 0.4), 0.3, 0.4)
    show_r()
