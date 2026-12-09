"""Can the filings price themselves? Every 13F row carries value and shares, so value / shares is a quarter-end price for
that CUSIP, including CUSIPs that no longer map to a ticker. Build the median implied price per CUSIP and quarter end
from every stored filing (all seven books), then:
  1. accuracy: implied quarter return vs the vendor-price return on rows that have both;
  2. fill: how much of the unpriced top-20 weight gets a return;
  3. effect: each book's ranking with stale prices refused and the holes filled.
Reads the repo's data only; writes nothing."""
import os, sys, json, glob, statistics, collections
from datetime import date, timedelta
book = sys.argv[1]
os.environ["FUNDS_BOOK"] = book
sys.path.insert(0, ".")
import funds as F
from common import closes, DATA
fg = json.loads(F.FIGI.read_text())
xl = closes("XBI")[0][-1]
F.LAST_Q = [q for q in F.qends("2020-12-31", xl) if q <= xl][-1]
qs = F.qends("2021-03-31", F.LAST_Q); q5 = qs[-20:]
# ---- implied prices and share counts from every stored filing
px, shs = collections.defaultdict(lambda: collections.defaultdict(list)), collections.defaultdict(dict)
nfil = 0
for p in glob.glob(str(DATA / "funds*" / "13f" / "*" / "*.json")):
    if os.path.basename(p).startswith("_"): continue
    j = json.loads(open(p).read()); q = j["period"]
    if q < "2020-09-30": continue
    nfil += 1; filer = p.split(os.sep)[-2]
    for r in F.units_fix(j["rows"]):
        if r[3] > 0 and r[4] > 0:
            px[r[0]][q].append(r[3] / r[4]); shs[(r[0], filer)][q] = r[4]
P = {c: {q: statistics.median(v) for q, v in d.items()} for c, d in px.items()}
holders = collections.defaultdict(set)
for (c, f) in shs: holders[c].add(f)
def split_factor(c, a, b):
    """Whole-number split between two quarter ends, read from holders' share counts (same factor for every holder)."""
    rat = [shs[(c, f)][b] / shs[(c, f)][a] for f in holders[c] if a in shs[(c, f)] and b in shs[(c, f)]]
    if not rat: return 1.0
    m = statistics.median(rat)
    for n in (2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50):
        if abs(m / n - 1) < 0.01: return float(n)
        if abs(m * n - 1) < 0.01: return 1.0 / n
    return 1.0
def implied(c, a, b):
    if a in P.get(c, {}) and b in P[c] and P[c][a] > 0:
        return P[c][b] / P[c][a] * split_factor(c, a, b) - 1
    return None
def guarded(key, a, b):
    pa, da = F.close_on(key, a); pb, db = F.close_on(key, b)
    if not pa or not pb or da < (date.fromisoformat(a) - timedelta(days=7)).isoformat(): return None
    return pb / pa - 1
# ---- 1. accuracy on rows with both; 2. fill of the holes
diffs, w_missing, w_filled, n_missing, n_filled = [], 0.0, 0.0, 0, 0
SB, KEY = F.CFG["bench"], F.CFG["key"]
bench = {t: [guarded(k, F.prevq(q), q) for q in q5] for t, k in (("SPY", "SPY"), (SB, KEY))}
def st(r):
    c = F.chain(r); return F.ann(c, 5), [F.chain(r[4*i:4*i+4]) for i in range(5)]
ba, bb = st(bench[SB]); sa, _ = st(bench["SPY"])
res = {}
for c in F.candidates():
    if c.get("type") == "honorary": continue
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    if not h or sum(r[3] for r in h[max(h)]["rows"]) < F.MIN_VAL: continue
    rq = {}
    for a in sorted(h):
        if a < F.WINDOW_FROM: continue
        b = F.nextq(a)
        if b not in q5: continue
        rows = F.top20(h[a]["rows"]); tot = sum(r[3] for r in rows) or 1
        n0 = d0 = n1 = d1 = 0.0
        for r in rows:
            k, _, _ = F.security(r[0], fg, r[1], a)
            x = guarded(k, a, b) if k else None
            y = implied(r[0], a, b)
            if x is not None:
                n0 += r[3] * x; d0 += r[3]; n1 += r[3] * x; d1 += r[3]
                if y is not None: diffs.append(y - x)
            else:
                w_missing += r[3] / tot; n_missing += 1
                if y is not None and -0.95 < y < 4:
                    n1 += r[3] * y; d1 += r[3]; w_filled += r[3] / tot; n_filled += 1
        if d0 > 0: rq[b] = (n0 / d0, d0 / tot, n1 / d1, d1 / tot)
    if not all(q in rq for q in q5): continue
    A5, BL = st([rq[q][0] for q in q5]); A5f, BLf = st([rq[q][2] for q in q5])
    res[c["name"]] = dict(a5=A5, cons=A5 > ba and A5 > sa and sum(BL[i] > bb[i] for i in range(5)) >= 3,
                          covmin=min(rq[q][1] for q in q5), a5f=A5f, consf=A5f > ba and A5f > sa and sum(BLf[i] > bb[i] for i in range(5)) >= 3,
                          covminf=min(rq[q][3] for q in q5), venture=c.get("type") == "venture")
ad = sorted(abs(d) for d in diffs)
print(f"\n=== {book}: {nfil} stored filings, {len(P)} CUSIPs with an implied price")
print(f"  accuracy on {len(diffs)} rows priced both ways: median gap {statistics.median(ad)*100:.2f} pt, within 2 pt {sum(d < 0.02 for d in ad)/len(ad)*100:.0f}%, within 5 pt {sum(d < 0.05 for d in ad)/len(ad)*100:.0f}%, beyond 20 pt {sum(d > 0.2 for d in ad)/len(ad)*100:.1f}%")
print(f"  holes: {n_missing} rows; filled from the filings {n_filled} rows = {w_filled / w_missing * 100 if w_missing else 0:.0f}% of the unpriced weight")
show = F.CFG.get("show", F.SHOW)
g80 = lambda v, k: v[k] >= 0.80
t_guard = [n for n, v in sorted(res.items(), key=lambda kv: -kv[1]["a5"]) if v["cons"] and not v["venture"]][:show]
t_fill = [n for n, v in sorted(res.items(), key=lambda kv: -kv[1]["a5f"]) if v["consf"] and not v["venture"]][:show]
print(f"  funds with 20 quarters {len(res)} | every quarter >=80% priced: before {sum(v['covmin'] >= .8 for v in res.values())}, after the fill {sum(v['covminf'] >= .8 for v in res.values())} | >=90%: before {sum(v['covmin'] >= .9 for v in res.values())}, after {sum(v['covminf'] >= .9 for v in res.values())}")
print(f"  consistent: before {len(t_guard)}, after the fill {len(t_fill)}; leave {[n[:22] for n in t_guard if n not in t_fill]}; enter {[n[:22] for n in t_fill if n not in t_guard]}")
mv = sorted(((v['a5f'] - v['a5']) * 100, n) for n, v in res.items())
print("  largest moves in 5y %/yr after the fill:", [(n[:20], round(d, 1)) for d, n in mv[:4]], "...", [(n[:20], round(d, 1)) for d, n in mv[-4:]])
print(f"  mean move {statistics.mean(d for d, _ in mv):+.2f} pt, median {statistics.median(d for d, _ in mv):+.2f} pt")
