"""Every price file the fit check refuses, and every split repair, over all books' top-20 rows."""
import os, sys, json, collections
os.environ["FUNDS_BOOK"] = "biotech"
sys.path.insert(0, ".")
import funds as F
fg = json.loads(F.FIGI.read_text())
F.LAST_Q = F.last_quarter(fg)
u, by_t, by6 = F.uni_maps()
W = collections.Counter(); NM = {}
calls = []
orig = F.fits
def spy(cusip, key, proof=False):
    r = orig(cusip, key, proof)
    calls.append((cusip, key, proof, r))
    return r
F.fits = spy
totw = 0.0
for book, cfg in F.BOOKS.items():
    for p in (F.DATA / cfg["dir"] / "13f").glob("*/*.json"):
        if p.name.startswith("_"): continue
        j = json.loads(p.read_text()); a = j["period"]
        if a < F.WINDOW_FROM: continue
        rows = F.top20(F.units_fix(j["rows"])); tv = sum(r[3] for r in rows) or 1
        for r in rows:
            n0 = len(calls)
            F.security(r[0], fg, r[1], a)
            totw += r[3] / tv
            for c, k, pr, ok in calls[n0:]:
                if not ok: W[(c, k, pr)] += r[3] / tv; NM[c] = r[1]
print("refused price files:", len(W), "| weight share of all top-20 rows: %.2f%%" % (sum(W.values()) / totw * 100))
print("  with proof required (found by CUSIP prefix under another name):", sum(1 for k in W if k[2]), "| on the evidence alone:", sum(1 for k in W if not k[2]))
for (c, k, pr), w in sorted(W.items(), key=lambda kv: -kv[1])[:70]:
    n, m, n1, m1 = F._FIT[(c, k)]
    kn = u[k].get("name", "")[:26] if k in u else k
    print(f"   {w:6.2f} {c} {NM[c][:26]:26} -> {kn:26} quarters compared {n:2} matching {m:2}; with single filers {n1:2} matching {m1:2} {'(proof needed)' if pr else ''}")
