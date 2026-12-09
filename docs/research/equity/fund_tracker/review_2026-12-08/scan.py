"""Scan every top-20 position-quarter of one book: priced / missing / stale / extreme. Prints a summary (no file written)."""
import os, sys, json, collections
from datetime import date, timedelta
book = sys.argv[1]
os.environ["FUNDS_BOOK"] = book
sys.path.insert(0, ".")
import funds as F
from common import closes
fg = json.loads(F.FIGI.read_text())
xl = closes("XBI")[0][-1]
F.LAST_Q = [q for q in F.qends("2020-12-31", xl) if q <= xl][-1]
qs = F.qends("2021-03-31", F.LAST_Q); q5 = qs[-20:]
pst = json.loads((F.D0 / "prices_state.json").read_text())
tot_w = collections.Counter(); n = collections.Counter(); miss_names = collections.Counter(); ext = []; stale = []
def dminus(d, k): return (date.fromisoformat(d) - timedelta(days=k)).isoformat()
per_fund = {}
for c in F.candidates():
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    for a in sorted(h):
        b = F.nextq(a) if a >= F.WINDOW_FROM else None
        if not b or b not in q5: continue
        rows = F.top20(h[a]["rows"]); tot = sum(r[3] for r in rows) or 1
        for r in rows:
            w = r[3] / tot
            k, t, nm = F.security(r[0], fg, r[1], a)
            x = F.qret(k, a, b)
            if x is None:
                if not k: cls = "missing: no ticker for the CUSIP"
                elif k.startswith("T:") and not (F.PX / f"{k[2:]}.csv").exists(): cls = "missing: ticker known, no price file" + (" (provider has none)" if pst.get(k[2:], "").startswith("none:") else " (not fetched yet)")
                else: cls = "missing: price file does not cover the quarter start"
                miss_names[(r[1][:22], t or "-", cls[9:30])] += w
            else:
                pa, da = F.close_on(k, a); pb, db = F.close_on(k, b)
                if da < dminus(a, 7):
                    cls = "priced from a STALE start price (>7 days old)"; stale.append((c["name"][:22], a, r[1][:18], t, da, db, round(x*100), round(w*100,1)))
                elif db < dminus(b, 7): cls = "priced to a last close before the quarter end (stopped trading)"
                else: cls = "priced normally"
                if abs(x) > 3: ext.append((c["name"][:22], a, r[1][:18], t, f"{pa:.3g}@{da}", f"{pb:.3g}@{db}", round(x*100), round(w*100,1)))
            tot_w[cls] += w; n[cls] += 1
            per_fund.setdefault(c["name"], collections.Counter())[cls.split(":")[0].split(" ")[0]] += w
T = sum(tot_w.values())
print(f"\n=== {book}: {sum(n.values())} top-20 position-quarters in the 20-quarter window ({len(per_fund)} funds with filings)")
for k, v in tot_w.most_common(): print(f"  {v/T*100:5.1f}% of weight  {n[k]:6d} rows  {k}")
print("  largest unpriced names (sum of weights over fund-quarters):")
for (nm, t, cls), v in miss_names.most_common(14): print(f"    {v:6.2f}  {nm:22} {t:6} {cls}")
print("  STALE starts:", len(stale)); [print("    ", s) for s in stale[:12]]
print("  quarter returns above +300% or below -300%:", len(ext)); [print("    ", s) for s in ext[:12]]
