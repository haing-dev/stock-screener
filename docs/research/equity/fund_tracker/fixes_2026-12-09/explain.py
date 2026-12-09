"""Why did a fund's figure change? Row by row, old rule (last close whatever its age, no filing prices, no fit check)
against the new one. python3 explain.py <book> <name fragment> [min weighted change in pts]"""
import os, sys, json
from bisect import bisect_right
book, frag = sys.argv[1], sys.argv[2].lower()
thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
os.environ["FUNDS_BOOK"] = book
sys.path.insert(0, ".")
import funds as F
fg = json.loads(F.FIGI.read_text())
F.LAST_Q = F.last_quarter(fg)
qs = F.qends("2021-03-31", F.LAST_Q); q5 = qs[-20:]

def old_security(cusip, name, asof):
    fits, rep = F.fits, F.repair
    F.fits, F.repair = (lambda *a, **k: True), (lambda *a, **k: None)
    try:
        return F.security(cusip, fg, name, asof)
    finally:
        F.fits, F.repair = fits, rep
RAW = {}
def old_qret(key, a, b):
    if not key: return None
    if key not in RAW: RAW[key] = F._series(key)
    ds, cs = RAW[key]
    i, j = bisect_right(ds, a) - 1, bisect_right(ds, b) - 1
    if i < 0 or j < 0 or not cs[i] or not cs[j]: return None
    return cs[j] / cs[i] - 1

for c in F.candidates():
    if frag not in c["name"].lower(): continue
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    print(f"\n##### {c['name']} ({book})")
    tot_old, tot_new = 1.0, 1.0
    for b in q5:
        a = F.prevq(b)
        if a not in h: print(b, "no 13F at", a); continue
        rows = F.top20(h[a]["rows"]); tot = sum(r[3] for r in rows)
        no = do = nn = dn = 0.0; L = []
        for r in rows:
            ko, to, _ = old_security(r[0], r[1], a)
            kn, tn, _ = F.security(r[0], fg, r[1], a)
            xo = old_qret(ko, a, b)
            xn, src = F.row_ret(r[0], kn, a, b)
            w = r[3] / tot
            if xo is not None: no += r[3] * xo; do += r[3]
            if xn is not None: nn += r[3] * xn; dn += r[3]
            L.append((w, tn or to or r[0], r[1][:24], ko, kn, xo, xn, src))
        ro, rn = (no / do if do else None), (nn / dn if dn else None)
        if ro is not None: tot_old *= 1 + ro
        if rn is not None: tot_new *= 1 + rn
        flag = "" if ro is None or rn is None or abs(ro - rn) < thr / 100 else "  <<<"
        print(f"{b}: old {ro if ro is None else round(ro * 100, 1)}% (cov {do / tot:.0%})  new {rn if rn is None else round(rn * 100, 1)}% (cov {dn / tot:.0%}){flag}")
        if flag:
            for w, t, nm, ko, kn, xo, xn, src in sorted(L, key=lambda e: -e[0]):
                if (xo is None) != (xn is None) or (xo is not None and abs(xo - xn) > 0.005) or ko != kn:
                    print(f"      {w:5.1%} {t:10} {nm:24} key {ko} -> {kn} | ret {xo if xo is None else round(xo, 3)} -> {xn if xn is None else round(xn, 3)} [{src}]")
    print(f"5y: old {(tot_old ** 0.2 - 1) * 100:.1f}%/yr  new {(tot_new ** 0.2 - 1) * 100:.1f}%/yr")
