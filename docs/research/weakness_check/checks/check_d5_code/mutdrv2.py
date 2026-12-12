"""Mutation driver: one process; each mutation = a textual change to a file of the mutation tree, modules reloaded,
tests/gm_sources_smoke.run(check) executed; the engine (record.run_lines) memoised by raw-dir content hash (the engine
does not depend on any mutated code). Restores each file after its mutation."""
import sys, os, importlib, hashlib, copy, traceback, json, time
sys.dont_write_bytecode = True
TREE = sys.argv[1]; WANT = sys.argv[2].split(",") if len(sys.argv) > 2 else None
sys.path[:0] = [TREE, os.path.join(TREE, "tests")]; os.chdir(TREE)
SRCF, RECF, STOF = "tools/gm_live/sources.py", "tools/gm_live/record.py", "tools/gm_live/store.py"
MUT = {
 "M09_missing_file_complete": (SRCF, "    f0 = first_day(days, t)\n    has_f0", "    if last is None:\n        return 'complete', f1, True\n    f0 = first_day(days, t)\n    has_f0"),
 "M13_invariant_skips_all_kindF": (RECF, 'skip={(n, m) for n, ms in d5["waiting"].items() for m in ms})',
                                   'skip={(n, str(m)) for n in ST.kind_f_names() for m in pd.period_range("2026-10", "2027-12", freq="M")})'),
 "N1_held_pairs_ignores_status_and_text": (SRCF, "if k in nw and nw[k][4] == held_status and txt in nw[k][5]}", "if k in nw}"),
 "N2_held_pairs_ignores_text": (SRCF, "if k in nw and nw[k][4] == held_status and txt in nw[k][5]}", "if k in nw and nw[k][4] == held_status}"),
 "N3_held_pairs_ignores_status": (SRCF, "if k in nw and nw[k][4] == held_status and txt in nw[k][5]}", "if k in nw and txt in nw[k][5]}"),
 "N4_recorded_always_true": (RECF, "recorded = bool(pos_ok)", "recorded = True"),
 "N5_count_12_without_d5": (STOF, "d5_waiting=None, running_count=RUNNING_COUNT):", "d5_waiting=None, running_count=12):"),
 "N6_record_passes_held_None": (RECF, 'held=SRC.held_pairs(d5["map"], rr, HELD) if recorded else set(),', "held=None,"),
 "N7_held_from_old_rows_only": (RECF, 'held=SRC.held_pairs(d5["map"], rr, HELD) if recorded else set(),', 'held=SRC.held_pairs(d5["map"], old_ret, HELD) if recorded else set(),'),
 "N8_count_11_under_d5": (SRCF, "RUNNING_COUNT = 12 ", "RUNNING_COUNT = 11 "),
 "N9_failed_gate_wording_dropped": (SRCF, "            if not recorded:\n", "            if False:\n"),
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
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mut2_baseline.txt"), "w").write(out)
    finally:
        if n != "BASELINE":
            open(f, "w").write(txt)
