#!/usr/bin/env python3
"""Smoke test of tools/equity/wrds/eq_shf.py (SQL build + report on invented data; no WRDS)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "equity", "wrds"))
import eq_shf  # noqa: E402

sql = eq_shf.Q_SQL % dict(eq_shf._sql_parts(), d="2025-12-31", ym=202512, top=20, qe="select 1", qx="select 1")
for s in eq_shf.ORDER:
    assert "as f_%s" % s in sql and "as vb_%s" % s in sql and "as v20b_%s" % s in sql
assert "'XLE'" in eq_shf.ETF_SQL and "'IWM'" in eq_shf.ETF_SQL and "'V'" in sql and "'LRCX'" in sql

rng = np.random.default_rng(1)
D = {}
ids = [1, 2, 3, 4, 5]
names = ["OIL ALPHA", "MINER BETA", "BANK GAMMA", "TECH DELTA", "GENERALIST"]
share = {1: (.9, 0, 0, 0), 2: (0, .9, 0, 0), 3: (0, 0, .9, 0), 4: (0, 0, 0, .9), 5: (.1, .1, .1, .1)}
D["eq_shf_names"] = pd.DataFrame({"mgrno": ids, "mgrname": names, "country": "UNITED STATES",
                                  "rdate1": "2000-03-31", "rdate2": "2026-03-31"})
months = [y * 100 + m for y in range(2020, 2026) for m in range(1, 13) if y * 100 + m >= 202010]
D["eq_shf_etf"] = pd.concat([pd.DataFrame({"permno": 80000 + i, "ticker": t, "yyyymm": months, "mthretx": 0.005,
                                           "mthret": 0.005}) for i, t in enumerate(eq_shf.ETFS)])
D["eq_shf_last"] = pd.DataFrame({"mgrno": ids, "nall": 30, "vall": 2e9})
for d in eq_shf.QENDS:
    vc = np.array([1e9] * 5)
    f = {"mgrno": ids, "nall": 30, "vall": 1.2e9, "ncrsp": 25, "vcrsp": vc, "n20": 20, "v20": vc * 0.7,
         "mw_end": rng.normal(0.05, 0.1, 5), "ew_end": rng.normal(0.03, 0.1, 5), "n_end": 20,
         "mw_next": [0.08, 0.08, 0.08, 0.08, 0.06], "ew_next": rng.normal(0.03, 0.1, 5), "n_next": 20}
    for j, s in enumerate(eq_shf.ORDER):
        f["vb_" + s] = np.array([share[k][j] for k in ids]) * vc
        f["v20b_" + s] = f["vb_" + s] * 0.7
    D[eq_shf.QPRE + d[:7].replace("-", "")] = pd.DataFrame(f)
lines = []
for k in range(1, 10):
    lines.append("@@part%d" % k)
    eq_shf.report(lambda nm: D[nm].copy(), lines.append, k, 9)
txt = "\n".join(lines)
parts = txt.split("@@part")
for k, nm in ((2, "OIL ALPHA"), (4, "MINER BETA"), (6, "BANK GAMMA"), (8, "TECH DELTA")):
    p = parts[k]
    assert nm in p and "GENERALIST" not in p, (k, p[:400])
    assert sum(n in p for n in names) == 1, k
    line = [l for l in p.splitlines() if nm in l][0]
    assert line.rstrip().endswith("5 5 C"), line
assert "XLK permno [80004] months 63" in txt
g = []
eq_shf.report(lambda nm: D[nm].copy(), g.append, 10, 10)
gt = "\n".join(g)
assert "GENERALIST" in gt and "NOT FOUND" in gt, gt[:500]
rows = [l for l in g if l[:4].strip().isdigit()]
assert len(rows) == 1 and "GENERALIST" in rows[0] and " 5 C " in rows[0], gt
print(txt[:1200])
print(gt)
print("EQ_SHF SMOKE PASSED")
