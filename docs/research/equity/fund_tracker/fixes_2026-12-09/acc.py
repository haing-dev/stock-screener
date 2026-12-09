"""Accuracy of filing returns against the guarded market return, by number of agreeing filers, all books, each
CUSIP-quarter once. Also: could a CUSIP change be bridged by name?"""
import os, sys, json, collections, statistics
os.environ["FUNDS_BOOK"] = "biotech"
sys.path.insert(0, ".")
import funds as F
fg = json.loads(F.FIGI.read_text())
F.LAST_Q = F.last_quarter(fg)
qs = F.qends("2021-03-31", F.LAST_Q); q5 = qs[-20:]
P, N, SH = F.filing_prices()
names = {}
ACC = collections.defaultdict(list); bad1 = []
seen = set()
for book, cfg in F.BOOKS.items():
    for p in (F.DATA / cfg["dir"] / "13f").glob("*/*.json"):
        if p.name.startswith("_"): continue
        j = json.loads(p.read_text()); a = j["period"]
        if a < F.WINDOW_FROM: continue
        b = F.nextq(a)
        if b > F.LAST_Q: continue
        for r in F.top20(F.units_fix(j["rows"])):
            if (r[0], a) in seen: continue
            seen.add((r[0], a)); names[r[0]] = r[1]
            k, t, _ = F.security(r[0], fg, r[1], a)
            x = F.qret(k, a, b)
            y, n = F.filing_ret(r[0], a, b)
            if x is None or y is None: continue
            d = abs((1 + y) / (1 + x) - 1)
            ACC[min(n, 3)].append(d)
            if n == 1 and d > 0.05: bad1.append((round(d, 2), t, r[1][:26], a, round(x, 3), round(y, 3)))
print("filing return vs market return, each CUSIP-quarter once (top-20 rows of all books):")
for n in sorted(ACC):
    v = ACC[n]; print(f"  filers agreeing = {n}{'+' if n == 3 else ' '}: {len(v):6} quarters | within 2% {sum(d <= .02 for d in v)/len(v):6.1%} | within 5% {sum(d <= .05 for d in v)/len(v):6.1%} | beyond 20% {sum(d > .2 for d in v)/len(v):5.2%}")
print("single-filer misses beyond 5%:", len(bad1))
for e in sorted(bad1, reverse=True)[:45]: print("    ", e)
