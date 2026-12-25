"""Referee: the t of comparison B with the standard error taken as the larger of the plain one and the one-lag one
(the form in the text to register), and the rates of the labels with it. python3 -I ref_r3.py"""
import numpy as np
from ref_r2 import gen, SEED


def t_reg(d):
    """registered form: se^2 = max(g0*T/(T-1), g0+g1)/T."""
    Tn = d.shape[1]
    m = d.mean(1, keepdims=True)
    e = d - m
    g0 = (e * e).sum(1) / Tn
    g1 = (e[:, 1:] * e[:, :-1]).sum(1) / Tn
    v = np.maximum(g0 * Tn / (Tn - 1.0), g0 + g1)
    return m[:, 0] / np.sqrt(v / Tn)


def part1():
    print("PART 1. Comparison B alone, true mean zero, 40,000 runs. t with the larger of the two standard errors.")
    print("  data       | t>=2.0 at reading 1 | 2 | 3 | 5 | 10 | at one or more of ten | of five | two-sided at reading 10")
    for kind in ("normal", "t3", "ar0.1", "ar0.2", "ar0.4", "ar-0.2", "volwander"):
        rng = np.random.default_rng(SEED)
        d = gen(rng, 40000, 120, kind)
        Tm = np.array([t_reg(d[:, :12 * k]) for k in range(1, 11)]).T
        H = Tm >= 2.0
        print("  %-10s | %4.1f%% | %4.1f%% | %4.1f%% | %4.1f%% | %4.1f%% | %5.1f%% | %5.1f%% | %4.1f%%" % (
            kind, 100 * H[:, 0].mean(), 100 * H[:, 1].mean(), 100 * H[:, 2].mean(), 100 * H[:, 4].mean(),
            100 * H[:, 9].mean(), 100 * H.any(1).mean(), 100 * H[:, :5].any(1).mean(),
            100 * (np.abs(Tm[:, 9]) >= 2.0).mean()))


def joint(kind="normal", rho=0.6, a=0.0, s=0.0, common=0.0, paths=4000, looks=10, nrand=1000, seed=SEED + 1):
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
    t = np.array([t_reg(d[:, :12 * k]) for k in range(1, looks + 1)]).T
    return place, t


def part2():
    print("\nPART 2. Labels with the registered t. 4,000 runs, 1,000 random books. No skill unless said.")
    print("  case | AHEAD reading 1 | by 3 | by 5 | by 10 | BEHIND by 10 | 'ahead of chance, not of figures' at one or more of ten |"
          " 'behind chance, not behind figures' same | review (behind or behind chance twice in a row) by 10 | review on 'behind' alone")

    def show(name, **kw):
        p, t = joint(**kw)
        ah = (p >= 0.95) & (t >= 2.0)
        be = (p <= 0.05) & (t <= -2.0)
        ac = (p >= 0.95) & (t < 2.0)
        bc = (p <= 0.05) & (t > -2.0)
        low = p <= 0.05
        rev = (low[:, 1:] & low[:, :-1]).any(1)
        rev0 = (be[:, 1:] & be[:, :-1]).any(1)
        print("  %-60s | %4.1f%% | %4.1f%% | %4.1f%% | %4.1f%% | %4.1f%% | %5.1f%% | %5.1f%% | %5.1f%% | %4.1f%%" % (
            name, 100 * ah[:, 0].mean(), 100 * ah[:, :3].any(1).mean(), 100 * ah[:, :5].any(1).mean(),
            100 * ah.any(1).mean(), 100 * be.any(1).mean(), 100 * ac.any(1).mean(), 100 * bc.any(1).mean(),
            100 * rev.mean(), 100 * rev0.mean()))
    for rho in (0.0, 0.3, 0.6, 0.8, 0.95):
        show("book and figures book correlated %.2f" % rho, rho=rho)
    show("fat tails, 0.6", kind="t3")
    show("months autocorrelated 0.2, 0.6", kind="ar0.2")
    show("book leans where random books do not (half common), 0.6", common=0.5)
    show("same, 0.3", common=0.5, rho=0.3)
    show("figures truly good (0.5 against chance), nothing added, 0.6", a=0.5, s=0.0)
    show("figures truly good (1.0), nothing added, 0.6", a=1.0, s=0.0)
    show("figures truly good (1.5), nothing added, 0.3", a=1.5, s=0.0, rho=0.3)
    show("figures truly bad (-1.0), nothing added, 0.6", a=-1.0, s=0.0)
    show("skill 0.5 against chance, 0.3 against figures, 0.6", a=0.5, s=0.3)
    show("skill 0.7 / 0.5", a=0.7, s=0.5)
    show("skill 1.0 / 0.7", a=1.0, s=0.7)
    show("worse: -0.5 / -0.3", a=-0.5, s=-0.3)


if __name__ == "__main__":
    part1()
    part2()
