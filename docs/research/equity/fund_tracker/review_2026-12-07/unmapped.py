import os, json, sys, collections
sys.path.insert(0, os.path.join(os.environ.get("CRASH_TRIAGE", "../crash-triage"), "pipeline"))
import funds as F
fg = json.loads(F.FIGI.read_text())
xbi_last = F.closes("XBI")[0][-1]
F.LAST_Q = [q for q in F.qends("2020-12-31", xbi_last) if q <= xbi_last][-1]
q5 = F.qends("2021-03-31", F.LAST_Q)[-20:]
cnt = collections.Counter(); info = {}; lastq = {}
for c in F.candidates():
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    for a in sorted(h):
        if a < F.WINDOW_FROM: continue
        b = F.nextq(a)
        if b not in q5: continue
        rows = F.top20(h[a]["rows"]); tot = sum(r[3] for r in rows) or 1
        for r in rows:
            k, t, nm = F.security(r[0], fg, r[1], a)
            if not k:
                cnt[r[0]] += 1; info[r[0]] = (r[1], r[2]); lastq[r[0]] = max(lastq.get(r[0], ""), a)
print("==", F.BOOK, "unmapped CUSIPs in top-20:", len(cnt))
for cu, n in cnt.most_common(14):
    f = fg.get(cu)
    print("   %s x%-3d last held %s  %-30s %-14s figi=%s" % (cu, n, lastq[cu], info[cu][0][:30], info[cu][1][:14], json.dumps(f) if f else None))
