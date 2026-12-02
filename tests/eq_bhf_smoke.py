#!/usr/bin/env python3
"""Smoke test of tools/equity/wrds/eq_bhf.py report on invented data (no WRDS)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "equity", "wrds"))
import eq_bhf  # noqa: E402

rng = np.random.default_rng(1)
D = {}
names = ["COMMODORE CAPITAL", "BIO ALPHA LP", "GENERALIST LP", "LONDON BIO", "YOUNG BIO", "SMALL BIO"]
D["eq_bhf_names"] = pd.DataFrame({"mgrno": [1, 2, 3, 4, 5, 6], "mgrname": names,
                                  "country": ["UNITED STATES", "UNITED STATES", "UNITED STATES", "UNITED KINGDOM",
                                              "UNITED STATES", "UNITED STATES"], "rdate1": "2000-03-31", "rdate2": "2026-03-31"})
months = [y * 100 + m for y in range(2020, 2026) for m in range(1, 13) if y * 100 + m >= 202010]
D["eq_bhf_etf"] = pd.concat([pd.DataFrame({"permno": p, "ticker": t, "yyyymm": months, "mthretx": r, "mthret": r})
                             for p, t, r in ((84398, "SPY", 0.01), (90001, "XBI", 0.005), (90002, "IBB", 0.006))])
D["eq_bhf_last"] = pd.DataFrame({"mgrno": [1, 2, 3, 4, 5, 6], "nall": 30, "vall": [3e9, 2e9, 9e9, 2e9, 1e9, 3e8]})
for i, d in enumerate(eq_bhf.QENDS):
    ids = [1, 2, 3, 4, 6] + ([5] if d >= "2022-12-31" else [])
    n = len(ids)
    vc = np.array([1e9] * n)
    bio = np.array([{1: .9, 2: .8, 3: .1, 4: .9, 5: .95, 6: .9}[k] for k in ids]) * vc
    D["eq_bhf_q_%s" % d[:7].replace("-", "")] = pd.DataFrame({
        "mgrno": ids, "nall": 30, "vall": [{1: 3e9, 2: 2e9, 3: 9e9, 4: 2e9, 5: 1e9, 6: 3e8}[k] for k in ids],
        "ncrsp": 25, "vcrsp": vc, "vbio": bio, "n20": 20, "v20": vc * 0.7, "v20bio": bio * 0.7,
        "mw_end": rng.normal(0.05, 0.1, n), "ew_end": rng.normal(0.03, 0.1, n), "n_end": 20,
        "mw_next": [0.08 if k == 1 else rng.normal(0.02, 0.1) for k in ids], "ew_next": rng.normal(0.03, 0.1, n), "n_next": 20})
lines = []
for k in (1, 2, 3):
    eq_bhf.report(lambda nm: D[nm].copy(), lines.append, k, 3)
txt = "\n".join(lines)
p2, p3 = txt.split("part 2 of")[1].split("part 3 of")
assert "COMMODORE" in p2 and "BIO ALPHA" in p2 and "GENERALIST" not in p2 and "LONDON" not in p2 and "SMALL BIO" not in p2
assert "YOUNG BIO" not in p2 and "YOUNG BIO" in p3
assert "XBI permno [90001] months 63" in txt
line = [l for l in p2.splitlines() if "COMMODORE" in l][0]
assert line.rstrip().endswith("5 5 C"), line
# chaining check against the website's published Gendell quarters (eq_hf method)
mw = [13.72, 31.49, 4.03, 26.5, -1.59, -18.07, 66.4, 33.28, 1.3, 21.38, 51.32, -11.94]
c = eq_bhf._chain(np.array(mw) / 100)
assert abs(c - 4.7652) < 1e-3 and abs(eq_bhf._ann(c, 3) - 0.7931) < 1e-3
print(txt[:2500])
print("EQ_BHF SMOKE PASSED")
