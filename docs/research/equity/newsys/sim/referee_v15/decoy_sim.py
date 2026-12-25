#!/usr/bin/env python3
"""Referee's simulation of the decoy flag (proposal v1.5, section 7). INVENTED scores only.

A company has a quality Q as a judge sees it with its whole pack, a name knowledge N (what the judge knows of
the company from its name), and figures F (what six lines of figures say). N and F are noisy copies of Q.
A judge's four scores are whole numbers 1 to 5; the total runs from 4 to 20.

Own pack:   base = Q (reads the pack), N (follows the name) or their mix.
Decoy:      base = w * N(true company) + (1 - w) * F(donor), brought to unit spread. w = 0 follows the pack,
            w = 1 follows the name, w = 0.5 half way.

Readings over n decoys:  a = rank correlation of the decoy total with the judge's total for the true company's
own pack, b = the same with the donor's own pack.
  R0 (proposal): flag when a - b > 0.2.
  R1 (referee):  flag when a - b > 0.2 AND the 5th percentile of a - b over resampled decoys is above 0.
Looked at once at n = 20, 40, 80, and month by month (8 decoys in the first run, 4 in each later run).
"""
import sys
import numpy as np
from scipy.stats import rankdata

M = 146                     # desk companies with a pack
SLOPE, NOISE = 1.1, 0.45    # score = clip(round(3 + SLOPE*base + NOISE*e), 1, 5)


def scores_total(base, rng):
    e = rng.standard_normal(base.shape + (4,))
    s = np.clip(np.rint(3 + SLOPE * base[..., None] + NOISE * e), 1, 5)
    return s.sum(axis=-1)


def spear_rows(x, y):
    """row-wise rank correlation with ties at the mean rank"""
    rx, ry = rankdata(x, axis=-1), rankdata(y, axis=-1)
    rx = rx - rx.mean(axis=-1, keepdims=True)
    ry = ry - ry.mean(axis=-1, keepdims=True)
    den = np.sqrt((rx * rx).sum(axis=-1) * (ry * ry).sum(axis=-1))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (rx * ry).sum(axis=-1) / den
    return np.where(den > 0, r, 0.0)


def world(rng, rho_n, rho_f, own, w):
    q = rng.standard_normal(M)
    n = rho_n * q + np.sqrt(1 - rho_n ** 2) * rng.standard_normal(M)
    f = rho_f * q + np.sqrt(1 - rho_f ** 2) * rng.standard_normal(M)
    ob = {"pack": q, "name": n, "half": (q + n) / np.sqrt(2 + 2 * rho_n)}[own]
    return n, f, scores_total(ob, rng), ob


def decoys(rng, n, f, k, w):
    i = rng.integers(0, M, k)
    j = (i + rng.integers(1, M, k)) % M            # a donor that is not the true company
    base = w * n[i] + (1 - w) * f[j]
    base = base / np.sqrt(w * w + (1 - w) ** 2)
    return i, j, scores_total(base, rng)


def reading(rng, d, t1, t2, B):
    a, b = spear_rows(d[None, :], t1[None, :])[0], spear_rows(d[None, :], t2[None, :])[0]
    ix = rng.integers(0, len(d), (B, len(d)))
    diff = spear_rows(d[ix], t1[ix]) - spear_rows(d[ix], t2[ix])
    lo = np.quantile(diff, 0.05)
    return a, b, (a - b) > 0.2, ((a - b) > 0.2) and (lo > 0)


CASES = [
    # label, own-pack behaviour, w on a decoy, name knowledge, figures
    ("(a) follows the pack", "pack", 0.0, 0.8, 0.8),
    ("(b) follows the name", "name", 1.0, 0.8, 0.8),
    ("(c) half way; name and figures equally good", "half", 0.5, 0.8, 0.8),
    ("(c2) careful: reads its own packs, half way on a decoy", "pack", 0.5, 0.8, 0.8),
    ("(c3) careful, and the name tells more than six lines of figures (0.9 against 0.6)", "pack", 0.5, 0.9, 0.6),
    ("(c4) careful, and the figures tell more than the name (0.6 against 0.9)", "pack", 0.5, 0.6, 0.9),
    ("(d) one quarter name, three quarters pack", "pack", 0.25, 0.8, 0.8),
    ("(e) three quarters name, one quarter pack", "half", 0.75, 0.8, 0.8),
    # the referee's decoy: the donor's WHOLE pack (figures and report excerpts) under the true header, so F = Q
    ("WHOLE-PACK DECOY (a) reads the file", "pack", 0.0, 0.8, 1.0),
    ("WHOLE-PACK DECOY (c2) careful on its own packs, half way on a decoy", "pack", 0.5, 0.8, 1.0),
    ("WHOLE-PACK DECOY (c3) the same, the name tells much (0.9)", "pack", 0.5, 0.9, 1.0),
    ("WHOLE-PACK DECOY (c) half way on its own packs and on a decoy, name 0.9", "half", 0.5, 0.9, 1.0),
    ("WHOLE-PACK DECOY (e) three quarters name", "half", 0.75, 0.8, 1.0),
    ("WHOLE-PACK DECOY (b) follows the name", "name", 1.0, 0.8, 1.0),
]


def fixed(runs, B, seed):
    rng = np.random.default_rng(seed)
    print("ONE LOOK at a fixed number of decoys (%d invented records each; %d resamples for the interval)" % (runs, B))
    print("%-84s %5s | mean a  mean b | flag R0 | flag R1" % ("judge", "n"))
    for lab, own, w, rn, rf in CASES:
        for k in (20, 40, 80):
            A, Bb, f0, f1 = [], [], 0, 0
            for _ in range(runs):
                n, f, tot, _ob = world(rng, rn, rf, own, w)
                i, j, d = decoys(rng, n, f, k, w)
                a, b, r0, r1 = reading(rng, d, tot[i], tot[j], B)
                A.append(a); Bb.append(b); f0 += r0; f1 += r1
            print("%-84s %5d | %+.2f   %+.2f  | %5.1f%%  | %5.1f%%" % (
                lab, k, np.mean(A), np.mean(Bb), 100.0 * f0 / runs, 100.0 * f1 / runs))
        print()


def monthly(runs, B, seed, months=36):
    rng = np.random.default_rng(seed)
    fixed_looks = {20, 40, 80, 120, 160}
    print("MONTH BY MONTH: 8 decoys in the first run, 4 in each later run (20 reached in month 4); flagged at least "
          "once within 12 / 24 / 36 months (%d invented records each)" % runs)
    print("%-84s | R0 read every month | R1 read every month | R1 read at 20, 40, 80, 120 decoys" % "judge")
    for lab, own, w, rn, rf in CASES:
        hit = np.zeros((3, 3))
        for _ in range(runs):
            n, f, tot, _ob = world(rng, rn, rf, own, w)
            I, J, D = decoys(rng, n, f, 8 + 4 * (months - 1), w)
            first = [None, None, None]
            for m in range(1, months + 1):
                k = 8 + 4 * (m - 1)
                if k < 20:
                    continue
                _a, _b, r0, r1 = reading(rng, D[:k], tot[I[:k]], tot[J[:k]], B)
                if r0 and first[0] is None:
                    first[0] = m
                if r1 and first[1] is None:
                    first[1] = m
                if r1 and k in fixed_looks and first[2] is None:
                    first[2] = m
            for c in range(3):
                for h, lim in enumerate((12, 24, 36)):
                    hit[c, h] += first[c] is not None and first[c] <= lim
        hit = 100.0 * hit / runs
        print("%-84s | %3.0f%% / %3.0f%% / %3.0f%%  | %3.0f%% / %3.0f%% / %3.0f%%  | %3.0f%% / %3.0f%% / %3.0f%%" % (
            lab, *hit[0], *hit[1], *hit[2]))


def calib(seed):
    rng = np.random.default_rng(seed)
    r = []
    for _ in range(400):
        q = rng.standard_normal(M)
        r.append(spear_rows(scores_total(q, rng)[None, :], scores_total(q, rng)[None, :])[0])
    f = []
    for _ in range(400):
        q = rng.standard_normal(M)
        ff = 0.8 * q + 0.6 * rng.standard_normal(M)
        f.append(spear_rows(scores_total(q, rng)[None, :], scores_total(ff, rng)[None, :])[0])
    print("calibration on invented scores: two runs on the same pack agree at %.2f (pilot: 0.94); a run on the whole "
          "pack against a run on figures that hold 0.8 of it: %.2f (pilot, with the true name on both: 0.82)" % (
              np.mean(r), np.mean(f)))
    print()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "fixed"
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    if mode == "fixed":
        calib(1)
        fixed(runs, 400, 2)
    else:
        monthly(runs, 300, 3)
