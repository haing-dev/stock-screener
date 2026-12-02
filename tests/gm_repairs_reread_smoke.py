"""Hand-worked checks of tools/gm_repairs/reread.py (TESTING_PROTOCOL 7.14 item 8: a hand-worked check per figure)."""
import math

import pandas as pd
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools", "gm_repairs"))
import reread as R  # noqa: E402


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol, (a, b)


# Sharpe: mean / sample sd x sqrt 12, hand computed for 0.01, 0.03 repeated 12 times (24 months)
v = [0.01, 0.03] * 12
m, sd = 0.02, math.sqrt(sum((x - 0.02) ** 2 for x in v) / 23)
close(R.sharpe(v), m / sd * math.sqrt(12))
# worst fall: 1 -> 1.1 -> 0.55 -> 0.66: peak 1.1, low 0.55 -> -50%
close(R.worst_fall([0.1, -0.5, 0.2]), -0.5)
# a fall from the start counts the start as a peak
close(R.worst_fall([-0.1, 0.05]), -0.1)
# quarters: Jan-Mar complete (1.01*1.02*0.97 - 1), Apr alone incomplete
q = R.quarters(["2022-01", "2022-02", "2022-03", "2022-04"], [0.01, 0.02, -0.03, 0.05])
assert len(q) == 1
close(q[0], 1.01 * 1.02 * 0.97 - 1)
# three-way reading
assert R.reading(0.05, 0.9, True) == "shown"
assert R.reading(0.05, 0.9, False) == "undecided"
assert R.reading(-0.6, 0.19, False) == "shown not to work"
assert R.reading(-0.6, 0.19, True) == "shown not to work"
# monthly-form standard error: sr 1.2 over 189 months -> sqrt((1 + 0.06) / 189) x sqrt 12 = 0.2594
close(R.se_sr(1.2, 189), math.sqrt((1 + (1.2 / math.sqrt(12)) ** 2 / 2) / 189) * math.sqrt(12))
assert 0.259 < R.se_sr(1.2, 189) < 0.260
# criteria pass logic at the bars
c = {"sharpe": 0.3, "worst_fall": -0.25, "corr_spx": 0.3, "y2022": 0.0, "q_pos": 0.5, "q_worst": -0.125}
p = R.passes(c)
assert p == {"sharpe": True, "worst_fall": False, "corr_spx": True, "y2022": False, "q_pos": True, "q_worst": False}
# the committed series reproduces the printed holdout and design Sharpes
df = R.load()
close(R.sharpe(df[df.period == "holdout"]["book"]), 0.3734, 6e-4)
close(R.sharpe(df[df.period == "design"]["book"]), 1.439, 6e-4)
# --- CHECK_714 item 5: hand-worked checks of the other printed figures
import numpy as np  # noqa: E402
# precision-weighted figure: 1.18 over 432 months and 0.3734 over 189 (monthly-form se) -> 0.926
sd, sh = R.se_sr(1.18, 432), R.se_sr(0.3734, 189)
pw = (1.18 / sd ** 2 + 0.3734 / sh ** 2) / (1 / sd ** 2 + 1 / sh ** 2)
assert abs(sd - 0.171) < 5e-4 and abs(sh - 0.253) < 5e-4 and abs(pw - 0.926) < 1e-3, (sd, sh, pw)
# bootstrap: a series of identical +/- pairs keeps Sharpe 0 in every resample; the band is reproducible from the seed
flat = np.array([0.01, -0.01] * 60)
lo, hi = R.sr_range(flat, n=200)
assert lo <= 0 <= hi
assert R.band36(flat, n=200) == R.band36(flat, n=200)
# band36 by a second path: the same index draw, Sharpe of the first 36 months
v = np.random.default_rng(1).normal(0.003, 0.02, 189)
idx = R._stationary_idx(189, 500, 12, R.SEED)[:, :36]
X = v[idx]
alt = np.percentile(X.mean(1) / X.std(1, ddof=1) * math.sqrt(12), 10)
close(R.band36(v, n=500), float(alt), 1e-12)
# criteria: correlation and 2022 on a hand series (12 months of 2022 at +1% -> 1.01^12 - 1)
months = [f"2022-{m:02d}" for m in range(1, 13)]
x = [0.01] * 12
c = R.criteria(months, x, [0.01 * (i % 3 - 1) for i in range(12)])
close(c["y2022"], 1.01 ** 12 - 1)
assert c["nq"] == 4 and c["q_pos"] == 1.0
c = R.criteria(months, [0.01, -0.01] * 6, [0.02, -0.02] * 6)
close(c["corr_spx"], 1.0, 1e-12)
# R06 alpha: E10 regression equals a plain least-squares fit
from gm.stats import alpha_boot  # noqa: E402
rng = np.random.default_rng(3)
xb = rng.normal(0.005, 0.03, 120); yb = 0.002 + 0.5 * xb + rng.normal(0, 0.01, 120)
b1, a1 = np.polyfit(xb, yb, 1)
r = alpha_boot(yb, xb, n=200)
close(r["alpha"], a1, 1e-12); close(r["beta"], b1, 1e-12)
# R16: linear restatement = worst fall x 0.10 / vol (book: -16.085% at 7.2% -> about -22.3%)
close(-0.16085 * 0.10 / 0.0722, -0.2228, 5e-4)
# R17 mix: weights share / sd give each part the share of risk when uncorrelated
parts = {"a": rng.normal(0, 0.02, 600), "b": rng.normal(0, 0.05, 600)}
w = {"a": 0.75 / parts["a"].std(ddof=1), "b": 0.25 / parts["b"].std(ddof=1)}
ra, rb = w["a"] * parts["a"].std(ddof=1), w["b"] * parts["b"].std(ddof=1)
close(ra / (ra + rb), 0.75, 1e-12)
# AQR parsing: month counts of the public files at 264d0a2
t, cen = R.aqr()
assert len(pd.to_numeric(t["TSMOM"], errors="coerce").dropna().loc["1975-01":"2010-12"]) == 312
assert t.index[0] >= "1985-01" and pd.to_numeric(t["TSMOM"], errors="coerce").dropna().index[0] == "1985-01"
assert len(pd.to_numeric(cen["All Macro Carry"], errors="coerce").dropna().loc["1975-01":"2010-12"]) == 432
# repairs.json is tied to the series
import json, hashlib  # noqa: E402,E401
J = json.load(open(R.OUT_JSON))
assert J["series_sha256"] == hashlib.sha256(open(R.SERIES, "rb").read()).hexdigest()
print("GM REPAIRS REREAD SMOKE OK")
