"""Recompute one book's ranking as the page does, then with a staleness guard on prices and a coverage gate.
Reads the repo's data only; writes nothing."""
import os, sys, json, statistics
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
bench = {t: [F.qret(k, F.prevq(q), q) for q in q5] for t, k in (("SPY", "SPY"), (SB, KEY))}
def st(r):
    c = F.chain(r); return F.ann(c, 5), [F.chain(r[4*i:4*i+4]) for i in range(5)]
ba, bb = st(bench[SB]); sa, _ = st(bench["SPY"])
orig_qret = F.qret
def guarded(key, a, b):
    pa, da = F.close_on(key, a); pb, db = F.close_on(key, b)
    if not pa or not pb: return None
    if da < (date.fromisoformat(a) - timedelta(days=7)).isoformat(): return None     # start price is stale
    return pb / pa - 1
def run(guard):
    F.qret = guarded if guard else orig_qret
    out = {}
    for c in F.candidates():
        if c.get("type") == "honorary": continue
        cik = c["cik"].zfill(10); h = F.holdings(cik)
        if not h or sum(r[3] for r in h[max(h)]["rows"]) < F.MIN_VAL: continue
        rq = F.fund_returns(h, fg)
        if not all(q in rq for q in q5): continue
        r = [rq[q][0] for q in q5]; a5, bl = st(r)
        beat = sum(bl[i] > bb[i] for i in range(5))
        cov = [rq[q][2] for q in q5]
        out[c["name"]] = dict(a5=a5, beat=beat, cons=(a5 > ba and a5 > sa and beat >= 3), covmed=statistics.median(cov), covmin=min(cov), venture=c.get("type") == "venture")
    return out
A, B = run(False), run(True)
show = F.CFG.get("show", F.SHOW)
def top(R, gate=None):
    L = [n for n, v in sorted(R.items(), key=lambda kv: -kv[1]["a5"]) if v["cons"] and not v["venture"] and (gate is None or gate(v))]
    return L[:show]
t0 = top(A); t1 = top(B); t2 = top(B, lambda v: v["covmin"] >= 0.80); t3 = top(B, lambda v: v["covmed"] >= 0.90 and v["covmin"] >= 0.75)
print(f"\n=== {book}: bench {SB} a5 {ba*100:.1f}%  SPY {sa*100:.1f}% | funds with 20 quarters {len(A)} | consistent as built {sum(v['cons'] for v in A.values())}, with staleness guard {sum(v['cons'] for v in B.values())}")
print(f"  shown now {len(t0)} | guard only {len(t1)} | guard + every quarter >=80% priced {len(t2)} | guard + median >=90% and every quarter >=75% {len(t3)}")
chg = [(n, A[n]['a5'], B[n]['a5']) for n in A if abs(A[n]['a5'] - B[n]['a5']) > 0.005]
print("  funds whose 5y/yr changes by >0.5 pt with the guard:", [(n[:24], f"{a*100:.1f}->{b*100:.1f}") for n, a, b in sorted(chg, key=lambda x: -abs(x[1]-x[2]))[:10]])
print("  shown now but dropped by guard + >=80% every quarter:", [(n[:26], f"a5 {A[n]['a5']*100:.0f}", f"covmin {B[n]['covmin']:.2f}") for n in t0 if n not in t2])
print("  new entrants under that rule:", [n[:26] for n in t2 if n not in t0])
print("  consistent funds, coverage (median / worst quarter):")
for n in top(B):
    v = B[n]; print(f"    {n[:36]:36} a5 {v['a5']*100:6.1f}  beat {v['beat']}  cov med {v['covmed']:.2f} min {v['covmin']:.2f}{'  <-- below 80% in a quarter' if v['covmin'] < 0.8 else ''}")
