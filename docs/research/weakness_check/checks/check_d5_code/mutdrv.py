"""Mutation driver: one process; each mutation = a textual change to a file of the mutation tree, modules reloaded,
tests/gm_sources_smoke.run(check) executed; the engine (record.run_lines) memoised by raw-dir content hash (the engine
does not depend on any mutated code). Restores each file after its mutation."""
import sys, os, importlib, hashlib, copy, traceback, json, time
sys.dont_write_bytecode = True
TREE = sys.argv[1]; WANT = sys.argv[2].split(",") if len(sys.argv) > 2 else None
sys.path[:0] = [TREE, os.path.join(TREE, "tests")]; os.chdir(TREE)
SRCF, RECF, STOF = "tools/gm_live/sources.py", "tools/gm_live/record.py", "tools/gm_live/store.py"
MUT = {
 "M01_f1_minus_1day": (SRCF, 'return ("complete" if last is not None and last >= f1 else "early"), f1, has_f0',
                       'return ("complete" if last is not None and last >= f1 - pd.Timedelta(days=1) else "early"), f1, has_f0'),
 "M02_last_month_end": (SRCF, 'return ("complete" if last is not None and last >= f1 else "early"), f1, has_f0',
                       'return ("complete" if last is not None and last >= pd.DatetimeIndex(days)[pd.DatetimeIndex(days) < f1].max() else "early"), f1, has_f0'),
 "M03_drop_clause_b": (SRCF, "b = pos_clause if ln in ENGINE_LINES else []", "b = []"),
 "M04_drop_A1_guard_under_d5": (RECF, "if unchanged_official(nw.get((str(t), ln)), v):", "if d5 is None and unchanged_official(nw.get((str(t), ln)), v):"),
 "M05_d5_changes_value": (RECF, "        why.append(d5_reason)", "        why.append(d5_reason)\n        val = None if val is None else val + 1e-6"),
 "M06_store_incomplete_kindF": (STOF, "if d5 and n in kf and cand[m][1] in (DAILY, D3):", "if False and d5 and n in kf and cand[m][1] in (DAILY, D3):"),
 "M07_run_date_in_reason": (SRCF, "            if parts:", "            parts = [p + ' (seen %s)' % ev['today'].date() for p in parts]\n            if parts:"),
 "M08_drop_family_real_and_count": (SRCF, '    for sid, lab in (("DFII10", "10-year real yield"), ("T10YIE", "10-year breakeven inflation")):',
                                    '    REG_COUNTS["real"] = 0\n    for sid, lab in ():'),
 "M09_missing_file_complete": (SRCF, "    f0 = first_day(days, t)\n    has_f0", "    if last is None:\n        return 'complete', f1, True\n    f0 = first_day(days, t)\n    has_f0"),
 "M10_level_ignores_stale": (SRCF, '"level": "on" if stale else "waiting"', '"level": "waiting"'),
 "M11_d5_before_cut": (RECF, "    elif d5_reason:", "    if d5_reason:"),
 "M13_invariant_skips_all_kindF": (RECF, 'skip={(n, m) for n, ms in d5["waiting"].items() for m in ms})',
                                   'skip={(n, str(m)) for n in ST.kind_f_names() for m in pd.period_range("2026-10", "2027-12", freq="M")})'),
 "M12_f_from_calendar_not_gspc": (SRCF, "def state_for(obs, t, days, dead=None):", "def state_for(obs, t, days, dead=None):\n    days = pd.bdate_range('2020-01-01', '2028-12-31')"),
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
    if name not in ("BASELINE", "M08_drop_family_real_and_count"):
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
            open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mut_baseline.txt"), "w").write(out)
    finally:
        if n != "BASELINE":
            open(f, "w").write(txt)
