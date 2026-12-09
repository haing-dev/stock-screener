"""What is still unpriced, and why. python3 unpriced.py <book> [name fragment]"""
import os, sys, json, collections
book = sys.argv[1]; frag = sys.argv[2].lower() if len(sys.argv) > 2 else None
os.environ["FUNDS_BOOK"] = book
sys.path.insert(0, ".")
import funds as F
fg = json.loads(F.FIGI.read_text())
F.LAST_Q = F.last_quarter(fg)
qs = F.qends("2021-03-31", F.LAST_Q); q5 = qs[-20:]
P, N, SH = F.filing_prices()
why_w = collections.Counter(); tot_w = 0.0
def why(c, k, a, b):
    d = P.get(c) or {}
    nb = len([1 for f in SH.get(c, {}).values() if b in f]); na = len([1 for f in SH.get(c, {}).values() if a in f])
    if a not in d: return f"filers disagree at start ({na})"
    if b not in d and nb: return f"filers disagree at end ({nb})"
    if nb == 0: return "nobody holds it at the end (bought out, delisted, sold by all)"
    y, n = F.filing_ret(c, a, b)
    if y is None:
        raw = d[b] / d[a]; f = F.filing_split(c, a, b, raw)
        return "split unclear" if f is None else f"filing return out of bounds ({raw * (f or 1) - 1:+.2f})"
    if n < F.FIL_MIN: return "one filer only"
    return "?"
for c in F.candidates():
    if c.get("type") == "honorary" or (frag and frag not in c["name"].lower()): continue
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    if not h or sum(r[3] for r in h[max(h)]["rows"]) < F.MIN_VAL: continue
    for b in q5:
        a = F.prevq(b)
        if a not in h: continue
        rows = F.top20(h[a]["rows"]); tot = sum(r[3] for r in rows) or 1
        miss = []
        for r in rows:
            k, t, nm = F.security(r[0], fg, r[1], a)
            x, src = F.row_ret(r[0], k, a, b)
            tot_w += r[3] / tot
            if x is None:
                w = why(r[0], k, a, b); why_w[w.split(" (")[0]] += r[3] / tot
                miss.append((round(r[3] / tot, 3), t or r[0], r[1][:26], r[2][:10], k, w))
        if frag and miss and sum(m[0] for m in miss) > 0.05:
            print(f"{c['name'][:30]} {a}->{b}: unpriced {sum(m[0] for m in miss):.0%}")
            for m in sorted(miss, reverse=True)[:8]: print("     ", m)
print(f"\n{book}: unpriced {sum(why_w.values()) / tot_w:.2%} of top-20 weight; by reason (share of all weight):")
for k, v in why_w.most_common(): print(f"   {v / tot_w:6.2%}  {k}")
