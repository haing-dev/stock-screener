"""Score the split verdict read from holders' share counts (funds.filing_split) against the daily price files.
A quarter where the file's price ratio equals the filings' ratio times a known factor is a split the file carries.
Quarters where holders are unchanged while the file differs (spin-offs) and where no factor explains the gap are
set aside. Run from crash-triage/pipeline: python3 splits_score.py"""
import os, sys, json, collections
os.environ["FUNDS_BOOK"] = "biotech"
sys.path.insert(0, ".")
import funds as F
P, N, SH = F.filing_prices()
fg = json.loads(F.FIGI.read_text())
res = collections.Counter(); wrong = []
for c, d in P.items():
    for a in sorted(d):
        b = F.nextq(a)
        if b not in d or min(N[c][a], N[c][b]) < 2: continue
        raw = d[b] / d[a]
        v = F.filing_split(c, a, b, raw)
        k = F.security(c, fg, "", a)
        x = F.qret(k[0], a, b)
        if x is None: continue
        m = 1 + x
        truth = 1.0
        if abs(m / raw - 1) > 0.03:
            truth = next((f for f in F.FACTORS + [1 / 80, 1 / 100, 1 / 35, 1 / 60] if abs(m / (raw * f) - 1) < 0.03), "other")
        rat = sorted(round(z[b] / z[a], 4) for z in SH[c].values() if a in z and b in z)
        if truth == "other": res["set aside: file and filings differ, no factor explains it"] += 1; continue
        if truth != 1.0 and any(abs(r - 1) < 0.001 for r in rat): res["set aside: file adjusted by a factor, holders unchanged (spin-off)"] += 1; continue
        res[("split" if truth != 1.0 else "no split") + " -> " + ("unclear" if v is None else ("right" if v == truth else "missed"))] += 1
        if v is not None and v != truth: wrong.append((a, k[1], "factor", round(truth, 3), "filings' price ratio", round(raw, 3), "holders", rat[:6]))
for k, v in sorted(res.items()): print(f"{v:7}  {k}")
print("missed:"); [print("   ", w) for w in wrong]
