"""Referee, v1.6: does the seed of proposal 4.1 give numbers that behave as uniform and independent?
number(desk, k, cik) = first 8 bytes of sha256("desk-random-book|" + desk + "|" + k + "|" + cik) / 2**64.
No data of the desk is read: the company numbers below are invented (three kinds of sets).
python3 -I ref_seed.py > ref_seed_output.txt
"""
import hashlib
import math
import numpy as np

DESK = "hardtech"
K = 1000


def num_int(desk, k, cik, order="big"):
    h = hashlib.sha256(("desk-random-book|%s|%d|%d" % (desk, k, cik)).encode("ascii")).digest()
    return int.from_bytes(h[:8], order)


def table(ciks, desk=DESK, order="big"):
    """K x n table of whole numbers (as Python ints in an object array) and of floats."""
    I = np.empty((K, len(ciks)), dtype=object)
    for k in range(1, K + 1):
        for j, c in enumerate(ciks):
            I[k - 1, j] = num_int(desk, k, c, order)
    U = np.array([[v / 2.0 ** 64 for v in row] for row in I], dtype=float)
    return I, U


def ks_uniform(u):
    """Kolmogorov-Smirnov distance from the uniform and its asymptotic p-value."""
    x = np.sort(np.asarray(u, float).ravel())
    n = len(x)
    d = max(np.max(np.arange(1, n + 1) / n - x), np.max(x - np.arange(0, n) / n))
    t = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * d
    p = 2 * sum((-1) ** (j - 1) * math.exp(-2 * j * j * t * t) for j in range(1, 101))
    return d, min(max(p, 0.0), 1.0)


def chi2_p(stat, df):
    # Wilson-Hilferty normal approximation, good for df >= 30
    z = ((stat / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(z / math.sqrt(2))


def report(name, ciks, rng_control):
    n = len(ciks)
    I, U = table(ciks)
    print("\n=== %s: %d company numbers (smallest %d, largest %d), %d books ===" % (name, n, min(ciks), max(ciks), K))
    # 0. plumbing
    flat = [v for row in I for v in row]
    print("0. distinct whole numbers: %d of %d; float order equals whole-number order in every book: %s" % (
        len(set(flat)), len(flat),
        all(list(np.argsort(U[k], kind="stable")) == sorted(range(n), key=lambda j: I[k, j]) for k in range(K))))
    # 1. uniform
    d, p = ks_uniform(U)
    cnt, _ = np.histogram(U.ravel(), bins=100, range=(0, 1))
    e = U.size / 100.0
    c2 = ((cnt - e) ** 2 / e).sum()
    print("1. all %d numbers against the uniform: KS distance %.5f (p %.2f); chi-square on 100 equal bins %.1f on 99 df (p %.2f); mean %.5f (0.5), variance %.5f (%.5f)" % (
        U.size, d, p, c2, chi2_p(c2, 99), U.mean(), U.var(), 1 / 12))
    pk = np.array([ks_uniform(U[k])[1] for k in range(K)])
    pc = np.array([ks_uniform(U[:, j])[1] for j in range(n)])
    print("   KS test book by book: share of the %d books with p below 0.05: %.1f%% (expected 5); below 0.01: %.1f%% (1). Company by company (%d): %.1f%% and %.1f%%" % (
        K, 100 * (pk < 0.05).mean(), 100 * (pk < 0.01).mean(), n, 100 * (pc < 0.05).mean(), 100 * (pc < 0.01).mean()))
    # 2. independent across books (k): correlation of two books' numbers across the companies
    Ck = np.corrcoef(U)
    off = Ck[np.triu_indices(K, 1)]
    Cc = rng_control.random((K, n))
    offc = np.corrcoef(Cc)[np.triu_indices(K, 1)]
    print("2. correlation between two books, all %d pairs: mean %+.5f, sd %.4f (theory %.4f), largest %.3f, smallest %.3f | a numpy generator on the same shape: sd %.4f, largest %.3f, smallest %.3f" % (
        len(off), off.mean(), off.std(), 1 / math.sqrt(n - 1), off.max(), off.min(), offc.std(), offc.max(), offc.min()))
    nb = np.array([Ck[k, k + 1] for k in range(K - 1)])
    print("   neighbouring books k and k+1 (%d pairs): mean %+.4f, sd %.4f; share beyond 2 sd: %.1f%% (expected 4.6)" % (
        len(nb), nb.mean(), nb.std(), 100 * (np.abs(nb) > 2 / math.sqrt(n - 1)).mean()))
    # rank form too
    R = np.argsort(np.argsort(U, axis=1), axis=1).astype(float)
    offr = np.corrcoef(R)[np.triu_indices(K, 1)]
    print("   the same on ranks: mean %+.5f, sd %.4f, largest %.3f, smallest %.3f" % (offr.mean(), offr.std(), offr.max(), offr.min()))
    # 3. independent across companies: correlation of two companies' numbers across the books
    Cj = np.corrcoef(U.T)
    offj = Cj[np.triu_indices(n, 1)]
    print("3. correlation between two companies across the books, %d pairs: mean %+.5f, sd %.4f (theory %.4f), largest %.3f, smallest %.3f" % (
        len(offj), offj.mean(), offj.std(), 1 / math.sqrt(K - 1), offj.max(), offj.min()))
    order = np.argsort(ciks)
    nbj = np.array([Cj[order[i], order[i + 1]] for i in range(n - 1)])
    print("   companies next to each other in SEC number (%d pairs): mean %+.4f, sd %.4f" % (len(nbj), nbj.mean(), nbj.std()))
    # 4. a company's numbers along k: lag-1 and lag-2 autocorrelation
    V = U - U.mean(0)
    ac1 = (V[1:] * V[:-1]).sum(0) / (V * V).sum(0)
    ac2 = (V[2:] * V[:-2]).sum(0) / (V * V).sum(0)
    print("4. one company's numbers along k = 1..%d: lag-1 autocorrelation mean %+.4f, sd %.4f (theory 0, %.4f); lag-2 mean %+.4f" % (
        K, ac1.mean(), ac1.std(), 1 / math.sqrt(K), ac2.mean()))
    # 5. no link with the size of the SEC number or with k
    lc = np.log(np.array(ciks, float))
    r_c = np.array([np.corrcoef(U[k], lc)[0, 1] for k in range(K)])
    r_k = np.array([np.corrcoef(U[:, j], np.arange(1, K + 1))[0, 1] for j in range(n)])
    print("5. correlation of the number with the size of the SEC number, by book: mean %+.4f, sd %.4f (theory %.4f); with k, by company: mean %+.4f, sd %.4f (theory %.4f)" % (
        r_c.mean(), r_c.std(), 1 / math.sqrt(n - 1), r_k.mean(), r_k.std(), 1 / math.sqrt(K - 1)))
    # 6. inside groups of 8: each company's rank inside its group should be uniform on 1..8 across the books,
    #    and each of two companies should be the higher one in half of the books
    g = [list(range(i, i + 8)) for i in range(0, n - n % 8, 8)]
    stats, pair_z = [], []
    for grp in g:
        sub = U[:, grp]
        rk = np.argsort(np.argsort(sub, axis=1), axis=1)          # 0..7
        for j in range(8):
            c = np.bincount(rk[:, j], minlength=8)
            stats.append(((c - K / 8.0) ** 2 / (K / 8.0)).sum())
        for a in range(8):
            for b in range(a + 1, 8):
                w = (sub[:, a] > sub[:, b]).sum()
                pair_z.append((w - K / 2.0) / math.sqrt(K / 4.0))
    stats = np.array(stats)
    pair_z = np.array(pair_z)
    # chi-square with 7 df: mean 7, 95% point 14.07, 99% point 18.48
    print("6. inside %d groups of 8: a company's place in its group over the books, chi-square on 7 df: mean %.2f (7), share above 14.07: %.1f%% (5), above 18.48: %.1f%% (1)" % (
        len(g), stats.mean(), 100 * (stats > 14.07).mean(), 100 * (stats > 18.48).mean()))
    print("   which of two companies of a group is higher, %d pairs: z mean %+.3f, sd %.3f (1), share beyond 1.96: %.1f%% (5), largest |z| %.2f" % (
        len(pair_z), pair_z.mean(), pair_z.std(), 100 * (np.abs(pair_z) > 1.96).mean(), np.abs(pair_z).max()))
    # the first group's 8 companies: how many different orders in 1,000 books, and the most frequent first-three
    perms = set(tuple(np.argsort(-U[k, g[0]])) for k in range(K))
    top3 = {}
    for k in range(K):
        t3 = tuple(np.argsort(-U[k, g[0]])[:3])
        top3[t3] = top3.get(t3, 0) + 1
    c3 = np.array(list(top3.values()))
    print("   first group: %d different orders of its 8 companies in %d books (of 40,320 possible); its 336 possible top-three: %d seen, counts chi-square %.0f on 335 df (p %.2f)" % (
        len(perms), K, len(top3), ((np.array([top3.get(t, 0) for t in all_top3()]) - K / 336.0) ** 2 / (K / 336.0)).sum(),
        chi2_p(((np.array([top3.get(t, 0) for t in all_top3()]) - K / 336.0) ** 2 / (K / 336.0)).sum(), 335)))
    return I, U


def all_top3():
    out = []
    for a in range(8):
        for b in range(8):
            for c in range(8):
                if len({a, b, c}) == 3:
                    out.append((a, b, c))
    return out


if __name__ == "__main__":
    rng = np.random.default_rng(20261225)
    print("REFEREE, v1.6: the seed of proposal 4.1. Invented company numbers; desk id '%s'; books 1 to %d." % (DESK, K))
    # three kinds of invented company-number sets
    spread = sorted(int(x) for x in rng.choice(np.arange(1000, 2_100_000), size=176, replace=False))
    block = list(range(1_045_800, 1_045_800 + 176))                       # neighbours: numbers that differ by one
    short = list(range(1, 177))                                           # 1..176
    I1, U1 = report("A. spread over 1,000 to 2,100,000", spread, rng)
    report("B. 176 numbers in a row from 1,045,800", block, rng)
    report("C. the numbers 1 to 176", short, rng)
    # 7. things the text has to pin
    k, c = 7, 320193
    b = num_int(DESK, k, c, "big")
    l = num_int(DESK, k, c, "little")
    hx = hashlib.sha256(("desk-random-book|%s|%d|%d" % (DESK, k, c)).encode("ascii")).hexdigest()
    print("\n7. what the text has to pin (example: desk '%s', k %d, SEC number %d)" % (DESK, k, c))
    print("   text hashed: 'desk-random-book|%s|%d|%d'" % (DESK, k, c))
    print("   sha256: %s" % hx)
    print("   first 8 bytes read high byte first (= the first 16 hex digits as one number): %d -> %.15f" % (b, b / 2.0 ** 64))
    print("   the same 8 bytes read low byte first: %d -> %.15f" % (l, l / 2.0 ** 64))
    z = hashlib.sha256(("desk-random-book|%s|%d|%s" % (DESK, k, "0000320193")).encode("ascii")).digest()
    print("   with the SEC number written with leading zeros (0000320193): %.15f" % (int.from_bytes(z[:8], "big") / 2.0 ** 64))
    # how often would the two byte orders give a different ORDER of two companies?  (half the time)
    Il, Ul = table(spread[:40], order="little")
    Ib, Ub = table(spread[:40], order="big")
    same = np.mean([(Ub[k, a] > Ub[k, a + 1]) == (Ul[k, a] > Ul[k, a + 1]) for k in range(K) for a in range(39)])
    print("   two companies keep the same order under the two byte orders in %.1f%% of cases (50%% = unrelated)" % (100 * same))
    # 8. two desks: numbers of the same k and company under two desk ids are unrelated
    I2, U2 = table(spread, desk="banks")
    r = np.array([np.corrcoef(U1[k], U2[k])[0, 1] for k in range(K)])
    print("8. the same book number and companies under desk id 'banks': correlation with 'hardtech' by book: mean %+.4f, sd %.4f (theory %.4f)" % (
        r.mean(), r.std(), 1 / math.sqrt(len(spread) - 1)))
    # 9. float resolution: 2**64 whole numbers into 2**53 floats; ties in float?
    print("9. the division by 2**64 keeps 53 of the 64 bits; ties after the division among %d numbers: %d" % (
        U1.size, U1.size - len(set(U1.ravel().tolist()))))
