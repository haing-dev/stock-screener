"""Referee's stylised checks of the reading rule: the t of comparison B as the text writes it (one lag), and the
lead's own simulation re-run with that t and with other kinds of invented data. python3 -I ref_r2.py"""
import numpy as np

SEED = 88001


def nw_t_rows(d):
    """d: paths x T. t with one lag (Bartlett weight one half), as the text says."""
    Tn = d.shape[1]
    m = d.mean(1, keepdims=True)
    e = d - m
    g0 = (e * e).sum(1) / Tn
    g1 = (e[:, 1:] * e[:, :-1]).sum(1) / Tn
    v = np.where(g0 + g1 > 0, g0 + g1, g0)
    return m[:, 0] / np.sqrt(v / Tn)


def plain_t_rows(d):
    return d.mean(1) / (d.std(1, ddof=1) / np.sqrt(d.shape[1]))


def gen(rng, paths, T, kind):
    if kind == "normal":
        return rng.standard_normal((paths, T))
    if kind == "t3":
        return rng.standard_t(3, size=(paths, T)) / np.sqrt(3)
    if kind.startswith("ar"):
        phi = float(kind[2:])
        e = rng.standard_normal((paths, T))
        y = np.empty_like(e)
        y[:, 0] = e[:, 0]
        for t in range(1, T):
            y[:, t] = phi * y[:, t - 1] + np.sqrt(1 - phi * phi) * e[:, t]
        return y
    if kind == "volwander":
        v = np.exp(np.cumsum(rng.standard_normal((paths, T)), axis=1) * 0.15)
        return rng.standard_normal((paths, T)) * v
    if kind == "t3ar0.2vol":
        e = rng.standard_t(3, size=(paths, T)) / np.sqrt(3)
        y = np.empty_like(e)
        y[:, 0] = e[:, 0]
        for t in range(1, T):
            y[:, t] = 0.2 * y[:, t - 1] + np.sqrt(1 - 0.04) * e[:, t]
        v = np.exp(np.cumsum(rng.standard_normal((paths, T)), axis=1) * 0.15)
        return y * v
    raise ValueError(kind)


def part1():
    print("PART 1. Comparison B alone on a monthly difference with a true mean of zero (40,000 runs).")
    print("Share of runs with t at or above 2.0, with one lag as the text says [and with the plain t the lead's code uses]")
    print("  data            | reading 1 (12 months) | 2 | 3 | 5 | 10 | at one or more of the first ten | of the first five")
    for kind in ("normal", "t3", "ar0.1", "ar0.2", "ar0.4", "ar-0.2", "volwander", "t3ar0.2vol"):
        rng = np.random.default_rng(SEED)
        d = gen(rng, 40000, 120, kind)
        hits, hitp = [], []
        for k in range(1, 11):
            hits.append(nw_t_rows(d[:, :12 * k]) >= 2.0)
            hitp.append(plain_t_rows(d[:, :12 * k]) >= 2.0)
        H = np.array(hits).T
        Hp = np.array(hitp).T
        print("  %-15s | %4.1f%% [%4.1f%%] | %4.1f%% | %4.1f%% | %4.1f%% | %4.1f%% [%4.1f%%] | %5.1f%% [%5.1f%%] | %5.1f%%" % (
            kind, 100 * H[:, 0].mean(), 100 * Hp[:, 0].mean(), 100 * H[:, 1].mean(), 100 * H[:, 2].mean(),
            100 * H[:, 4].mean(), 100 * H[:, 9].mean(), 100 * Hp[:, 9].mean(), 100 * H.any(1).mean(),
            100 * Hp.any(1).mean(), 100 * H[:, :5].any(1).mean()))
    print("  bars other than 2.0, normal data, one lag: share at one or more of the first ten readings")
    rng = np.random.default_rng(SEED)
    d = gen(rng, 40000, 120, "normal")
    Tm = np.array([nw_t_rows(d[:, :12 * k]) for k in range(1, 11)]).T
    for bar in (1.65, 2.0, 2.3, 2.5, 2.8, 3.0):
        print("    t bar %.2f: reading 1 %4.1f%%, at one or more of ten %5.1f%%" % (bar, 100 * (Tm[:, 0] >= bar).mean(),
                                                                             100 * (Tm >= bar).any(1).mean()))


def sim_joint(kind="normal", rho=0.6, a=0.0, s=0.0, common=0.0, paths=4000, looks=10, nrand=1000, seed=SEED + 1,
              nw=True):
    """the lead's part R with options: kind of data; 'common' = share of the random books' variance that is common
    to them and NOT to the real book (a real book that leans somewhere the random books do not)."""
    rng = np.random.default_rng(seed)
    T = 12 * looks
    b = gen(rng, paths, T, kind)
    b = b / b.std() + a / np.sqrt(12)
    z = gen(rng, paths, T, kind)
    z = z / z.std()
    sh = rho * (b - a / np.sqrt(12)) + np.sqrt(1 - rho ** 2) * z + (a - s * np.sqrt(2 - 2 * rho)) / np.sqrt(12)
    d = b - sh
    place = np.empty((paths, looks))
    for i in range(paths):
        r = rng.standard_normal((T, nrand)) * np.sqrt(1 - common)
        if common:
            r = r + np.sqrt(common) * rng.standard_normal((T, 1))
        cr = np.cumsum(r, axis=0)[11::12]
        cb = np.cumsum(b[i])[11::12]
        place[i] = (cr < cb[:, None]).mean(1)
    f = nw_t_rows if nw else plain_t_rows
    t = np.array([f(d[:, :12 * k]) for k in range(1, looks + 1)]).T
    return place, t


def part2():
    print("\nPART 2. The lead's simulation of the labels, re-run. No skill unless said. 4,000 runs, 1,000 random books.")
    print("  case | AHEAD at reading 1 | by 5 | by 10 | place>=0.95 by 10 | t>=2 by 10 | BEHIND by 10 | behind twice in a row by 10")

    def show(name, **kw):
        p, t = sim_joint(**kw)
        ah = (p >= 0.95) & (t >= 2.0)
        be = (p <= 0.05) & (t <= -2.0)
        two = (be[:, 1:] & be[:, :-1]).any(1)
        print("  %-62s | %4.1f%% | %4.1f%% | %4.1f%% | %5.1f%% | %5.1f%% | %4.1f%% | %4.1f%%" % (
            name, 100 * ah[:, 0].mean(), 100 * ah[:, :5].any(1).mean(), 100 * ah.any(1).mean(),
            100 * (p >= 0.95).any(1).mean(), 100 * (t >= 2.0).any(1).mean(), 100 * be.any(1).mean(), 100 * two.mean()))
    show("lead's case, plain t (as the lead's code), corr 0.6", nw=False)
    for rho in (0.0, 0.3, 0.6, 0.8, 0.95):
        show("one-lag t (as the text), corr %.2f" % rho, rho=rho)
    show("fat tails, corr 0.6", kind="t3")
    show("autocorrelated 0.2, corr 0.6", kind="ar0.2")
    show("fat tails + autocorrelation + wandering volatility", kind="t3ar0.2vol")
    for c in (0.2, 0.5, 0.8):
        show("book leans where the random books do not (%.0f%% common), corr 0.6" % (100 * c), common=c)
        show("  same, corr 0.3", common=c, rho=0.3)
    show("figures truly good (1.0 against chance), nothing added, corr 0.6", a=1.0, s=0.0)
    show("figures truly good (1.5 against chance), nothing added, corr 0.3", a=1.5, s=0.0, rho=0.3)
    show("skill 0.5 against chance, 0.3 against the figures book", a=0.5, s=0.3)
    show("skill 1.0 / 0.7", a=1.0, s=0.7)


if __name__ == "__main__":
    part1()
    part2()
