"""How much of the still-unpriced weight is a CUSIP change (same issuer name under a new CUSIP held by the same
filers at the next quarter end)?"""
import os, sys, json, collections, statistics
book = sys.argv[1]
os.environ["FUNDS_BOOK"] = book
sys.path.insert(0, ".")
import funds as F
fg = json.loads(F.FIGI.read_text())
F.LAST_Q = F.last_quarter(fg)
qs = F.qends("2021-03-31", F.LAST_Q); q5 = qs[-20:]
P, N, SH = F.filing_prices()
# name index: filer -> quarter -> norm name -> [(cusip, shares, value)]
IDX = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
for p in F.DATA.glob("funds*/13f/*/*.json"):
    if p.name.startswith("_"): continue
    j = json.loads(p.read_text())
    if j["period"] < F.WINDOW_FROM: continue
    for r in F.units_fix(j["rows"]):
        if r[3] > 0 and r[4] > 0:
            IDX[p.parent.name][j["period"]][F.norm_name(r[1])].append((r[0], r[4], r[3], r[2]))
tot = unp = rec = 0.0; ex = []
for c in F.candidates():
    if c.get("type") == "honorary": continue
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    if not h or sum(r[3] for r in h[max(h)]["rows"]) < F.MIN_VAL: continue
    for b in q5:
        a = F.prevq(b)
        if a not in h: continue
        rows = F.top20(h[a]["rows"]); tv = sum(r[3] for r in rows) or 1
        for r in rows:
            w = r[3] / tv; tot += w
            k, t, nm = F.security(r[0], fg, r[1], a)
            x, src = F.row_ret(r[0], k, a, b)
            if x is not None: continue
            unp += w
            nn = F.norm_name(r[1])
            if not nn: continue
            # filers holding the old CUSIP at a and a different CUSIP with the same name at b
            votes = []
            for filer, d in SH.get(r[0], {}).items():
                if a in d and b not in d:
                    alt = [z for z in IDX[filer][b].get(nn, []) if z[0] != r[0]]
                    if len(alt) == 1:
                        votes.append((alt[0][0], alt[0][1] / d[a], alt[0][2] / alt[0][1]))
            if votes:
                newc = collections.Counter(v[0] for v in votes).most_common(1)[0]
                rat = sorted(round(v[1], 3) for v in votes if v[0] == newc[0])
                rec += w
                ex.append((round(w, 3), c["name"][:20], a, r[1][:24], r[0], "->", newc[0], "filers", newc[1], "share ratios", rat[:6]))
print(f"{book}: unpriced {unp / tot:.2%} of weight; of that, a same-name CUSIP held by the same filer at the next quarter end: {rec / unp if unp else 0:.1%}")
for e in sorted(ex, reverse=True)[:14]: print("   ", e)
