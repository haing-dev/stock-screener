"""Hand-worked checks of tools/gm_repairs/reread.py (TESTING_PROTOCOL 7.14 item 8: a hand-worked check per figure)."""
import math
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
print("GM REPAIRS REREAD SMOKE OK")
