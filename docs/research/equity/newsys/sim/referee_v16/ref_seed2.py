"""Referee, v1.6: a larger look at the tails of the pair test of ref_seed.py (which of two companies of a group of 8
is the higher one, over the 1,000 books), for the hashed numbers and for a numpy generator. Invented company numbers.
python3 -I ref_seed2.py > ref_seed2_output.txt"""
import math
import numpy as np
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_seed import num_int, K, DESK


def pairs_z(U):
    n = U.shape[1]
    out = []
    for i in range(0, n - n % 8, 8):
        sub = U[:, i:i + 8]
        for a in range(8):
            for b in range(a + 1, 8):
                w = (sub[:, a] > sub[:, b]).sum()
                out.append((w - K / 2.0) / math.sqrt(K / 4.0))
    return np.array(out)


def line(name, z):
    print("  %-38s pairs %5d | mean %+.3f | sd %.3f | beyond 1.96: %4.1f%% (5.0) | beyond 2.58: %4.2f%% (1.0) | beyond 3.29: %4.2f%% (0.10) | largest %.2f" % (
        name, len(z), z.mean(), z.std(), 100 * (np.abs(z) > 1.96).mean(), 100 * (np.abs(z) > 2.58).mean(),
        100 * (np.abs(z) > 3.29).mean(), np.abs(z).max()))


if __name__ == "__main__":
    rng = np.random.default_rng(99)
    print("Pair test on 2,000 invented company numbers (250 groups of 8, 7,000 pairs), 1,000 books")
    for rep in range(3):
        ciks = sorted(int(x) for x in rng.choice(np.arange(1000, 2_100_000), size=2000, replace=False))
        U = np.array([[num_int(DESK, k, c) / 2.0 ** 64 for c in ciks] for k in range(1, K + 1)])
        line("hashed numbers, set %d" % (rep + 1), pairs_z(U))
        line("numpy generator, same shape", pairs_z(rng.random((K, 2000))))
    print("\nNote: the pairs of one group share companies, so the z values are not independent of each other;")
    print("the generator's lines show what that does to the tails.")
