"""Data-quality sweep of the fund tracker (public data, read-only). Run per book: FUNDS_BOOK=<book> python3 sweep.py"""
import json, sys, statistics, os
from datetime import date, timedelta
sys.path.insert(0, os.path.join(os.environ.get("CRASH_TRIAGE", "../crash-triage"), "pipeline"))
import funds as F
fg = json.loads(F.FIGI.read_text())
J = json.loads(F.OUT.read_text())
if J.get("pending"):
    print(F.BOOK, "pending"); sys.exit()
xbi_last = F.closes("XBI")[0][-1]
F.LAST_Q = [q for q in F.qends("2020-12-31", xbi_last) if q <= xbi_last][-1]
qs = F.qends("2021-03-31", F.LAST_Q); q5 = qs[-20:]
shown = {f["cik"]: f for f in J["funds"]}
def d(s): return date.fromisoformat(s)
res = {}
for c in F.candidates():
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    if not h: continue
    rows_out = []
    for a in sorted(h):
        b = F.nextq(a) if a >= F.WINDOW_FROM else None
        if not b or b not in q5: continue
        rows = F.top20(h[a]["rows"]); tot = sum(r[3] for r in rows)
        for r in rows:
            k, t, nm = F.security(r[0], fg, r[1], a)
            pa, da = F.close_on(k, a) if k else (None, None)
            pb, db = F.close_on(k, b) if k else (None, None)
            x = (pb / pa - 1) if pa and pb else None
            rows_out.append({"q": b, "cu": r[0], "n": r[1], "t": t, "k": k, "w": r[3] / tot if tot else 0, "x": x,
                             "stale_a": bool(da) and (d(a) - d(da)).days > 7, "stale_b": bool(db) and (d(b) - d(db)).days > 7,
                             "da": da, "db": db})
    res[cik] = (c, rows_out)
def fund_stats(rows_out, guard=False):
    out = {}
    for q in q5:
        rr = [r for r in rows_out if r["q"] == q]
        if not rr: return None
        ok = [r for r in rr if r["x"] is not None and not (guard and r["stale_a"])]
        den = sum(r["w"] for r in ok)
        if den <= 0: return None
        out[q] = (sum(r["w"] * r["x"] for r in ok) / den, den)
    return out
tot_pos = sum(len(v[1]) for v in res.values())
nop = sum(1 for v in res.values() for r in v[1] if r["x"] is None)
st_a = [(v[0]["name"], r) for v in res.values() for r in v[1] if r["x"] is not None and r["stale_a"]]
st_b = [(v[0]["name"], r) for v in res.values() for r in v[1] if r["x"] is not None and r["stale_b"] and not r["stale_a"]]
big = [(v[0]["name"], r) for v in res.values() for r in v[1] if r["x"] is not None and (r["x"] > 3 or r["x"] < -0.9)]
print("== %s: candidates with 13F %d, top-20 position-quarters %d, unpriced %d (%.1f%%), weight unpriced avg %.1f%%" % (
    F.BOOK, len(res), tot_pos, nop, 100 * nop / max(1, tot_pos),
    100 * statistics.mean(sum(r["w"] for r in v[1] if r["x"] is None) / max(1, len({r["q"] for r in v[1]})) for v in res.values() if v[1])))
print("   stale START price (>7 days before quarter end) used in a return: %d rows; stale END only (stopped trading, last close): %d rows; |quarter return| > 300%% or < -90%%: %d rows" % (len(st_a), len(st_b), len(big)))
for nm, r in sorted(st_a, key=lambda z: -abs(z[1]["x"] * z[1]["w"]))[:8]:
    print("     STALE-START %-34s %s %-6s w %.3f ret %+.2f start %s end %s%s" % (nm[:34], r["q"], r["t"], r["w"], r["x"], r["da"], r["db"], "  SHOWN" if any(v[0]["name"] == nm and c in shown for c, v in res.items()) else ""))
for nm, r in sorted(big, key=lambda z: -abs(z[1]["x"] * z[1]["w"]))[:8]:
    print("     EXTREME     %-34s %s %-6s w %.3f ret %+.2f start %s end %s" % (nm[:34], r["q"], r["t"], r["w"], r["x"], r["da"], r["db"]))
# shown funds: coverage, effect of the stale-start guard, dependence on the best single position-quarter
bs = J["bench"]; SB = J["bench_name"]
print("   shown funds: a5 as built | a5 with stale-start rows dropped | a5 without best single position-quarter | min / median coverage | max single-position weight (median)")
for cik, f in shown.items():
    c, ro = res[cik]
    s0, s1 = fund_stats(ro), fund_stats(ro, guard=True)
    a = lambda s: (F.chain([s[q][0] for q in q5]) + 1) ** 0.2 - 1 if s else None
    # drop the single largest contribution w*x
    best = max((r for r in ro if r["x"] is not None), key=lambda r: r["w"] * r["x"])
    ro2 = [dict(r, x=None) if r is best else r for r in ro]
    s2 = fund_stats(ro2, guard=True)
    cov = [s0[q][1] for q in q5]
    mx = statistics.median(max(r["w"] for r in ro if r["q"] == q) for q in q5)
    flag = ""
    if a(s1) is not None and (a(s1) < bs[SB]["a5"] or a(s1) < bs["SPY"]["a5"]): flag += " FAILS-RULE-AFTER-GUARD"
    if min(cov) < 0.8: flag += " LOWCOV"
    print("     #%-2s %-36s %6.1f%% | %6.1f%% | %6.1f%% | %.2f / %.2f | %.2f%s  [best: %s %s %+.0f%% w %.2f]" % (
        f["rank"], f["name"][:36], 100 * f["a5"], 100 * a(s1), 100 * (a(s2) if s2 and a(s2) is not None else float('nan')), min(cov), statistics.median(cov), mx, flag,
        best["t"] or best["n"][:10], best["q"], 100 * best["x"], best["w"]))
