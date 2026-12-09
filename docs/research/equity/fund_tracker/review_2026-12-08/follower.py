"""What a follower could have earned. The page counts each quarter from the quarter end, when nobody outside the fund
knows the holdings. Here the same top-20 weights are bought at the first close AFTER the 13F was filed and held to the
first close after the next 13F was filed. Same priced rows both ways (stale prices refused). Reads the repo only."""
import os, sys, json, statistics
from bisect import bisect_right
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
SB, KEY = F.CFG["bench"], F.CFG["key"]
plus = lambda d, k: (date.fromisoformat(d) + timedelta(days=k)).isoformat()
def after(key, d):
    """First close strictly after d, if within 7 days (else None); a series that ended earlier gives its last close."""
    ds, cs = F.series(key)
    i = bisect_right(ds, d)
    if i < len(ds): return (cs[i], ds[i]) if ds[i] <= plus(d, 7) else (None, None)
    return (cs[-1], ds[-1]) if ds else (None, None)
def qe(key, a, b):
    pa, da = F.close_on(key, a); pb, db = F.close_on(key, b)
    if not pa or not pb or da < plus(a, -7): return None
    return pb / pa - 1
def fl(key, fa, fb):
    ds, _ = F.series(key)
    if not ds or ds[-1] <= fa: return None                      # stopped trading before the filing: cannot be bought
    pa, da = after(key, fa); pb, db = after(key, fb)
    if not pa or not pb or da > plus(fa, 7): return None
    return pb / pa - 1
out = []
for c in F.candidates():
    if c.get("type") in ("honorary", "venture"): continue
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    lp = F.F13 / cik / "_list.json"
    if not h or not lp.exists() or sum(r[3] for r in h[max(h)]["rows"]) < F.MIN_VAL: continue
    filed = {x[0]: x[1] for x in json.loads(lp.read_text())}      # ORIGINAL filing date of each period
    R = {"q": [], "f": [], "bq": [], "bf": [], "lag": []}
    ok = True
    for b in q5:
        a = F.prevq(b)
        if a not in h or a not in filed: ok = False; break
        fa = min(filed[a], plus(a, 60)); fb = min(filed.get(b, plus(b, 46)), plus(b, 60))
        if fb > F.series(KEY)[0][-1]: fb = F.series(KEY)[0][-1]
        nq = dq = nf = df = 0.0
        for r in F.top20(h[a]["rows"]):
            k, _, _ = F.security(r[0], fg, r[1], a)
            if not k: continue
            x, y = qe(k, a, b), fl(k, fa, fb)
            if x is None or y is None: continue                 # same rows both ways
            nq += r[3] * x; dq += r[3]; nf += r[3] * y; df += r[3]
        bx, by = qe(KEY, a, b), fl(KEY, fa, fb)
        if dq <= 0 or bx is None or by is None: ok = False; break
        R["q"].append(nq / dq); R["f"].append(nf / df); R["bq"].append(bx); R["bf"].append(by)
        R["lag"].append((date.fromisoformat(fa) - date.fromisoformat(a)).days)
    if not ok: continue
    a = {k: F.ann(F.chain(R[k]), 5) for k in ("q", "f", "bq", "bf")}
    blocks_q = sum(F.chain(R["q"][4*i:4*i+4]) > F.chain(R["bq"][4*i:4*i+4]) for i in range(5))
    out.append(dict(name=c["name"], xq=a["q"] - a["bq"], xf=a["f"] - a["bf"], aq=a["q"], af=a["f"], lag=statistics.median(R["lag"]),
                    cons=a["q"] > a["bq"] and blocks_q >= 3))
if not out: print(book, "no funds"); sys.exit()
W = [o for o in out if o["cons"]]
print(f"\n=== {book} (vs {SB}): {len(out)} funds with 20 quarters; ahead of {SB} on the page's quarter-end basis in 5y and 3 of 5 years: {len(W)}; median days from quarter end to filing {statistics.median(o['lag'] for o in out):.0f}")
for lab, L in (("those ahead", W), ("all funds", out)):
    if L: print(f"  {lab:12}: excess over {SB}, %/yr: quarter-end basis mean {statistics.mean(o['xq'] for o in L)*100:+.1f} median {statistics.median(o['xq'] for o in L)*100:+.1f} | bought after filing mean {statistics.mean(o['xf'] for o in L)*100:+.1f} median {statistics.median(o['xf'] for o in L)*100:+.1f} | still ahead after filing {sum(o['xf'] > 0 for o in L)} of {len(L)}")
for o in sorted(W, key=lambda o: -o["xq"])[:12]:
    print(f"    {o['name'][:34]:34} quarter-end {o['aq']*100:6.1f}%/yr (excess {o['xq']*100:+5.1f})   after filing {o['af']*100:6.1f}%/yr (excess {o['xf']*100:+5.1f})")
print("ROW", book, len(out), len(W), *(round(statistics.mean(o[k] for o in W) * 100, 2) if W else "" for k in ("xq", "xf")), sum(o["xf"] > 0 for o in W))
