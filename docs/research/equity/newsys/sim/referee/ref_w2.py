"""Referee: the yearly weight rule exactly as in 'the text to register' (section 17.7), with months that some
families lack, families outside the calculation, the floor and whole points. python3 -I ref_w2.py"""
import numpy as np
from ref_w import w_rule as lead_rule, BASE_R, BASE_C

FAMS = ("P", "F", "J", "S")


def reg_rule(fig, cost, start, own=None, a=0.3, lo=0.6, hi=1.4, floor=5.0):
    """fig: months x 4 monthly figures (nan = no figure). cost: months x 4 monthly costs (nan where no figure).
    own: months x 4 excess of each family's own plain book, for the correlations (default: fig).
    start: starting weights in points. Returns whole points."""
    start = np.array(start, float)
    own = fig if own is None else own
    has = ~np.isnan(fig)
    n_f = has.sum(0)
    inn = [f for f in range(4) if n_f[f] >= 12]
    w = start.copy()
    if len(inn) >= 2:
        q = np.full(4, np.nan)
        u = np.full(4, np.nan)
        for f in inn:
            x = fig[has[:, f], f]
            sd = x.std(ddof=1) * np.sqrt(12)
            q[f] = 12 * x.mean() / sd
        qbar = np.nanmean(q[inn])
        for f in inn:
            x = fig[has[:, f], f]
            sd = x.std(ddof=1) * np.sqrt(12)
            u[f] = 0.5 * (q[f] + qbar) - 12 * np.nanmean(cost[has[:, f], f]) / sd
        ubar = np.mean(u[inn])
        pair = {}
        for i, f in enumerate(inn):
            for g in inn[i + 1:]:
                both = ~np.isnan(own[:, f]) & ~np.isnan(own[:, g])
                if both.sum() >= 12:
                    pair[(f, g)] = np.corrcoef(own[both, f], own[both, g])[0, 1]
        cbar = np.mean(list(pair.values())) if pair else 0.0
        raw = np.zeros(4)
        for f in inn:
            cs = []
            for g in inn:
                if g == f:
                    continue
                c = pair.get((min(f, g), max(f, g)), cbar)
                cs.append(0.25 * c + 0.75 * cbar)
            D = (1.0 - np.mean(cs)) if pair else 1.0
            z = (u[f] - ubar) * np.sqrt(n_f[f] / 12.0)
            G = min(max(1.0 + a * z, lo), hi)
            raw[f] = start[f] * D * G
        rest = 100.0 - sum(start[f] for f in range(4) if f not in inn)
        for f in inn:
            w[f] = rest * raw[f] / raw[inn].sum()
        fixed = set()
        for _ in range(4):
            low = [f for f in inn if f not in fixed and w[f] < floor - 1e-12]
            if not low:
                break
            fixed.update(low)
            free = [f for f in inn if f not in fixed]
            tot = rest - floor * len(fixed)
            s = sum(w[f] for f in free)
            for f in fixed:
                w[f] = floor
            for f in free:
                w[f] = tot * w[f] / s
    fl = np.floor(w + 1e-9)
    k = int(round(100 - fl.sum()))
    rem = w - fl
    for i in sorted(range(4), key=lambda i: (-rem[i], i))[:k]:
        fl[i] += 1
    return fl


def check_same():
    rng = np.random.default_rng(5)
    L = np.linalg.cholesky(BASE_R)
    worst = 0.0
    for _ in range(500):
        T = int(rng.choice([12, 24, 60, 120]))
        x = rng.standard_normal((T, 4)) @ L.T
        start = (40, 40, 10, 10) if rng.random() < 0.5 else (10, 70, 10, 10)
        a = lead_rule(x, BASE_C, np.array(start, float))
        sd = x.std(0, ddof=1) * np.sqrt(12)
        cost = np.tile(BASE_C * sd / 12.0, (T, 1))
        b = reg_rule(x, cost, start)
        worst = max(worst, np.abs(a - b).max())
    print("balanced data: largest difference between the lead's function (whole points) and the registered text: %.0f points" % worst)


def unbalanced(title, start, months, paths=4000, seed=11):
    """months: number of monthly figures each family has, all ending at the same last month. No skill."""
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(BASE_R)
    T = max(months)
    out = []
    for _ in range(paths):
        x = rng.standard_normal((T, 4)) @ L.T
        for f in range(4):
            x[:T - months[f], f] = np.nan
        sd = np.nanstd(x, axis=0, ddof=1) * np.sqrt(12)
        cost = np.where(np.isnan(x), np.nan, BASE_C * sd / 12.0)
        out.append(reg_rule(x, cost, start))
    w = np.array(out)
    p5, p95 = np.percentile(w, [5, 95], axis=0)
    print("%s | start %s | months of figures %s" % (title, start, months))
    print("   mean %s | 5th-95th P %d-%d, F %d-%d, J %d-%d, S %d-%d | P outside a quarter of its start %.1f%% | lowest weight seen %d" % (
        " ".join("%5.1f" % v for v in w.mean(0)), p5[0], p95[0], p5[1], p95[1], p5[2], p95[2], p5[3], p95[3],
        100 * np.mean(np.abs(w[:, 0] / start[0] - 1) > 0.25), w.min()))


if __name__ == "__main__":
    check_same()
    unbalanced("all families 60 months", (40, 40, 10, 10), (60, 60, 60, 60))
    unbalanced("judgment only 12 months", (40, 40, 10, 10), (60, 60, 12, 60))
    unbalanced("judgment only 12 months, long record", (40, 40, 10, 10), (120, 120, 12, 120))
    unbalanced("judgment 11 months: outside", (40, 40, 10, 10), (60, 60, 11, 60))
    unbalanced("purchases and judgment outside", (40, 40, 10, 10), (0, 60, 5, 60))
    unbalanced("only figures inside", (10, 70, 10, 10), (0, 60, 0, 0))
    unbalanced("two families 12 months", (10, 70, 10, 10), (12, 12, 0, 0))
    unbalanced("purchases 24 of 60 months", (10, 70, 10, 10), (24, 60, 60, 60))
    unbalanced("all 12 months", (10, 70, 10, 10), (12, 12, 12, 12))
