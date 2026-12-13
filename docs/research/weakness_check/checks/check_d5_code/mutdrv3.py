"""Mutation driver: one process; each mutation = a textual change to a file of the mutation tree, modules reloaded,
tests/gm_sources_smoke.run(check) executed; the engine (record.run_lines) memoised by raw-dir content hash (the engine
does not depend on any mutated code). Restores each file after its mutation."""
import sys, os, importlib, hashlib, copy, traceback, json, time
sys.dont_write_bytecode = True
TREE = sys.argv[1]; WANT = sys.argv[2].split(",") if len(sys.argv) > 2 else None
sys.path[:0] = [TREE, os.path.join(TREE, "tests")]; os.chdir(TREE)
SRCF, RECF, STOF = "tools/gm_live/sources.py", "tools/gm_live/record.py", "tools/gm_live/store.py"
MUT = {
 "N6_record_passes_held_None": (RECF, 'held=SRC.held_pairs(d5["map"], rr, HELD) if recorded else set(),', "held=None,"),
 "P1_fail_earlier_None": (RECF, "earlier=None if recorded else SRC.held_on_record(rr, HELD))", "earlier=None)"),
 "P2_fail_reads_this_runs_map": (RECF, "earlier=None if recorded else SRC.held_on_record(rr, HELD))", 'earlier=None if recorded else set(d5["map"]))'),
 "P3_hor_ignores_status": (SRCF, "return {k for k, r in nw.items() if r[4] == held_status and (REASON_OPEN + r[0]) in r[5]}", "return {k for k, r in nw.items() if (REASON_OPEN + r[0]) in r[5]}"),
 "P4_hor_ignores_month": (SRCF, "return {k for k, r in nw.items() if r[4] == held_status and (REASON_OPEN + r[0]) in r[5]}", "return {k for k, r in nw.items() if r[4] == held_status and REASON_OPEN in r[5]}"),
 "P5_hor_oldest_row": (SRCF, "        nw[(r[0], r[2])] = r\n    return {k for k, r in nw.items() if r[4]", "        nw.setdefault((r[0], r[2]), r)\n    return {k for k, r in nw.items() if r[4]"),
 "P6_open_altered_in_line_reasons": (SRCF, 'txt = REASON_OPEN + "%s (needs', 'txt = "daily source incomplete for " + "%s (needs'),
 "P7_open_altered_in_hor": (SRCF, "(REASON_OPEN + r[0]) in r[5]}", '("daily source not complete for" + r[0]) in r[5]}'),
 "P8_fail_list_dropped": (SRCF, "                if el:\n", "                if False:\n"),
 "P9_fail_old_wording_back": (SRCF, 'txt += "This run recorded nothing (the positions check failed) and published no new positions."', 'txt += "This run recorded nothing (the positions check failed), so no result is held for this and no new positions were published."'),
}
import pandas as pd
memo = {}
def rawhash(raw):
    h = hashlib.sha256()
    for dp, dn, fs in sorted(os.walk(raw)):
        dn.sort()
        for f in sorted(fs):
            p = os.path.join(dp, f); h.update(os.path.relpath(p, raw).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()
ORIG_RL = None
def load():
    global ORIG_RL
    import tools.gm_live.store as a; importlib.reload(a)
    import tools.gm_live.sources as b; importlib.reload(b)
    import tools.gm_live.record as c; importlib.reload(c)
    if ORIG_RL is None:
        ORIG_RL = c.run_lines
    def rl(M, raw, fills, risk=True):
        k = (rawhash(raw), repr(sorted((str(x), repr(y)) for x, y in (fills or {}).items())) if isinstance(fills, dict) else repr(fills), risk)
        if k not in memo:
            memo[k] = ORIG_RL(M, raw, fills, risk)
        return copy.deepcopy(memo[k])
    c.run_lines = rl
    import gm_store_smoke as g; importlib.reload(g)
    import gm_sources_smoke as s; importlib.reload(s)
    return s
def go(name):
    s = load()
    if name != "BASELINE_FULL":
        s.t8 = lambda check, tmp: None
        s.t9 = lambda check, tmp: None
    fails, oks = [], []
    def check(n, cond, detail=""):
        w = n.split(" ")
        (oks if cond else fails).append(w[0] + (" " + w[1] if len(w) > 1 and w[1].startswith("(") else ""))
    t0 = time.time()
    try:
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            s.run(check)
        err = ""
    except Exception as e:
        err = "%s: %s" % (type(e).__name__, str(e)[:150])
    print("%s | FAIL %s | ok %d | %s | %.0fs" % (name, fails, len(oks), err, time.time() - t0), flush=True)
    return buf.getvalue() if not err else ""
names = ["BASELINE"] + [k for k in MUT if WANT is None or k in WANT]
for n in names:
    if n != "BASELINE":
        f, a, b = MUT[n]; txt = open(f).read()
        assert txt.count(a) == 1, (n, txt.count(a))
        open(f, "w").write(txt.replace(a, b))
    try:
        out = go(n)
        if n == "BASELINE":
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mut3_baseline.txt"), "w").write(out)
    finally:
        if n != "BASELINE":
            open(f, "w").write(txt)
