"""Peer-rule scan: per fund with a 5-year record, median over the 20 quarters of (positions in the 13F, largest weight in
the top 20, share of the 13F value in funds/ETFs). Run from crash-triage/pipeline: FUNDS_BOOK=<book> python3 peer_scan.py"""
import json, os, re, statistics, sys
sys.path.insert(0, os.getcwd())
import funds as F
out = json.loads(F.OUT.read_text())
shown = {f["name"] for f in out["funds"]}
fg = json.loads(F.FIGI.read_text())
q5 = F.qends("2021-03-31", out["last_q"])[-20:]
COMM = re.compile(r"PHYSICAL|GOLD TR|SILVER TR|PLATINUM|PALLADIUM|URANIUM|BULLION|GOLD SHARES|ISHARES GOLD|ISHARES SILVER")
for c in F.candidates():
    if c.get("type") == "honorary":
        continue
    cik = c["cik"].zfill(10)
    h = F.holdings(cik)
    qs = [F.prevq(b) for b in q5 if F.prevq(b) in h]
    if len(qs) < 20:
        continue
    n, lw, fs = [], [], []
    for a in qs:
        rows = h[a]["rows"]
        tot = sum(r[3] for r in rows) or 1
        t20 = F.top20(rows)
        t20v = sum(r[3] for r in t20) or 1
        n.append(len(rows))
        lw.append(max(r[3] for r in t20) / t20v)
        fs.append(sum(r[3] for r in rows if (fg.get(r[0]) or {}).get("k") == "Mutual Fund"
                      and not (F.BOOK == "resources" and COMM.search((r[1] or "").upper()))) / tot)
    mn, ml, mf = statistics.median(n), statistics.median(lw), statistics.median(fs)
    fail = [x for x, bad in (("positions %d" % mn, mn < 8), ("largest %.0f%%" % (100 * ml), ml > 0.40), ("funds %.0f%%" % (100 * mf), mf >= 0.20)) if bad]
    if fail or c["name"] in shown:
        print(f"{F.BOOK:10s} {'SHOWN' if c['name'] in shown else '     '} {c['name'][:38]:38s} n {mn:5.0f} largest {100*ml:4.0f}% funds {100*mf:4.0f}%  {'FAIL: ' + ', '.join(fail) if fail else ''}")
