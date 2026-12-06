"""Truncation test of the monitor board on the stored free data (branch macro-data): the raw data cut at eight dates must
leave every earlier reading (values, data months, ranks, group scores) unchanged. Dates and counts only.
usage (repo root, RAW = macro-data extracted): python3 docs/research/monitor/step2_coverage/truncation_real.py RAW"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, ".")
from macro.monitor import board as B
raw = sys.argv[1]
full = B.compute(raw, asof="2026-10-31")
for cut in ["1979-06-30", "1987-09-30", "1994-12-31", "2000-02-29", "2007-06-30", "2012-08-31", "2019-12-31", "2024-03-31"]:
    r = B.compute(raw, cut=cut)
    bad = []
    for key in ("values", "dates", "scores", "groups"):
        a, b = full[key].loc[:r[key].index[-1]], r[key]
        for c in b.columns:
            x, y = a[c].values, b[c].values
            same = (np.isnan(x) & np.isnan(y)) | np.isclose(x, y, rtol=1e-9, atol=1e-12, equal_nan=True)
            if not same.all():
                k = np.where(~same)[0]
                bad.append((key, c, len(k), str(b.index[k[0]]), str(b.index[k[-1]])))
    print(cut, "mismatches:", len(bad), bad[:12])
