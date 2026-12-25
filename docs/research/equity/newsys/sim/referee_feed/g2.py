"""13.11 (a) end to end through run.feed, on the real path (form index -> failed reads on several days -> stored as not
readable -> the limit), old code beside the corrected build; then the server comes back. And the same with a read error."""
import os, json, tempfile, itertools, sys
sys.path.insert(0, "/tmp/feed131_check/scratch")
import world
W = world.W
G = world.G
TMP = tempfile.mkdtemp(prefix="chk_ed_")
cnt = itertools.count()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 30

len0 = len(G["SPECS"])
mgrs = []
for k in range(N):
    mgr = "95%05d" % (k + 1)
    mgrs.append(mgr)
    W.history(W.F, mgr, W.QS[:-1], lambda q: W.mix())
    W.fil(W.F, mgr, W.Q, dict(W.mix(), **{"it%d" % (50 + k): 5e6}))
added = G["SPECS"][len0:]
DS2 = W.DS_SPECS + [s for s in added if s["filed"] <= W.DS_END]
ED_NEW = [s for s in added if s["filed"] > W.DS_END]
zip2 = W.make_zip(DS2, os.path.join(TMP, W.ZIPNAME))
IDX2 = list(W.IDX) + ["%-10s  %s  %s  %s  edgar/data/%s/%s.txt" % (s["form"], "X", s["mgr"], s["filed"], s["mgr"], s["accn"])
                      for s in ED_NEW]

def pages(mode):
    """mode: healthy | dead (the folders of the new managers' filings cannot be reached) | raise (reading them raises)"""
    p = dict(W.PAGES)
    p[W.ZBASE + W.ZIPNAME] = lambda: open(zip2, "rb").read()
    p[W.S.FULL_INDEX.format(y=2025, q=4)] = "\n".join(IDX2).encode()
    for s in ED_NEW:
        ep = W.edgar_pages(s)
        if mode == "healthy":
            p.update(ep)
        elif mode == "html":
            p.update(ep)
            p[W.folder(s) + "index.json"] = b"<html><body>Request Rate Threshold Exceeded</body></html>"
        elif mode == "nocover":
            p.update(ep)
            p[W.folder(s) + "index.json"] = json.dumps({"directory": {"item": [{"name": "infotable_x.xml"}]}}).encode()
        elif mode == "jsonobj":
            p.update(ep)
            p[W.folder(s) + "index.json"] = b'{"message": "busy, try later"}'
        elif mode == "raise":
            def boom():
                raise RuntimeError("layout")
            p.update(ep)
            p[W.folder(s) + "index.json"] = boom
    return p

def run(B, pg, today, root):
    W.set_root(B.R, root)
    st, log, net = W.run_feed(B, pg, post=W.post_ok, today=today)
    return st

def nsig(B):
    st = B.S.read_gz(os.path.join(B.R.OUT, "signals_%s.json.gz" % W.SCAN))
    return len(st["signals"]) if st else None

def seq(label, B, plan):
    root = os.path.join(TMP, "r%d" % next(cnt))
    print(label)
    for today, mode in plan:
        st = run(B, pages(mode), today, root)
        i = st["info"]
        print("   %s %-8s complete %-5s EDGAR filings read %s, not readable %s, faults %s; companies with a signal %s; missing %s" % (
            today, mode, st["complete"], i.get("filings_edgar"), i.get("edgar_unreadable"), i.get("edgar_faults", "-"),
            len(st["counts"]["signals"]) and nsig(B) if st["complete"] else None, i.get("missing")))

print("%d more managers, each with one filing in the scan's EDGAR days; listed in the form index: %d lines" % (N, len(IDX2) - 2))
plan = [("2025-12-02", "dead"), ("2025-12-03", "dead"), ("2025-12-04", "dead"), ("2025-12-05", "dead"), ("2025-12-06", "dead"),
        ("2025-12-07", "healthy"), ("2025-12-08", "healthy")]
seq("healthy from the start (corrected build)", world.fixed_bundle(), [("2025-12-02", "healthy")])
seq("folders dead for five days, then back: feed-1.3.0", world.old_bundle(), plan)
seq("folders dead for five days, then back: corrected build", world.fixed_bundle(), plan)
if len(sys.argv) > 2:
    for mode in sys.argv[2:]:
        seq("mode %s for five days, then healthy: corrected build" % mode, world.fixed_bundle(),
            [(d, mode if m == "dead" else m) for d, m in plan] + [("2025-12-20", "healthy")])
    sys.exit(0)
plan2 = [(d, "raise" if m == "dead" else m) for d, m in plan] + [("2025-12-20", "healthy")]
seq("reading raises for five days, then healthy: corrected build", world.fixed_bundle(), plan2)
