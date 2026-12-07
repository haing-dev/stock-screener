import os, json, sys, collections
sys.path.insert(0, os.path.join(os.environ.get("CRASH_TRIAGE", "../crash-triage"), "pipeline"))
import funds as F
fg = json.loads(F.FIGI.read_text())
pst = json.loads((F.D0 / "prices_state.json").read_text())
xbi_last = F.closes("XBI")[0][-1]
F.LAST_Q = [q for q in F.qends("2020-12-31", xbi_last) if q <= xbi_last][-1]
q5 = F.qends("2021-03-31", F.LAST_Q)[-20:]
why = collections.Counter(); wsum = collections.Counter(); n = 0
ex = collections.defaultdict(collections.Counter)
for c in F.candidates():
    cik = c["cik"].zfill(10); h = F.holdings(cik)
    for a in sorted(h):
        if a < F.WINDOW_FROM: continue
        b = F.nextq(a)
        if b not in q5: continue
        rows = F.top20(h[a]["rows"]); tot = sum(r[3] for r in rows) or 1
        for r in rows:
            n += 1
            k, t, nm = F.security(r[0], fg, r[1], a)
            x = F.qret(k, a, b) if k else None
            if x is not None: continue
            if not k:
                f = fg.get(r[0])
                w = "no ticker for the CUSIP (not mapped yet)" if not f else "no ticker for the CUSIP (OpenFIGI has no US listing: delisted / foreign / fund unit)"
            elif k.startswith("T:"):
                s = pst.get(t, "")
                if s.startswith("none:"): w = "ticker known, vendor has no price series"
                elif not s: w = "ticker known, price not fetched yet (daily budget)"
                else: w = "price file exists but no close on/before the dates"
            else: w = "universe file without a close on/before the dates"
            why[w] += 1; wsum[w] += r[3] / tot; ex[w][(t or r[1][:22])] += 1
print("==", F.BOOK, "top-20 position-quarters", n, "unpriced", sum(why.values()))
for w, k in why.most_common():
    print("   %5d (%.1f%%)  %s   e.g. %s" % (k, 100 * k / n, w, ", ".join(x for x, _ in ex[w].most_common(6))))
