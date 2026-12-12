"""Recheck S1 on 15cdc93: one captured record run (complete d5_world), then the flag for (a) A1 world, (c) plain early
world, (d) mixed, (e) held by an earlier run and not rewritten."""
import sys, os, tempfile
REPO = sys.argv[1]; S = sys.argv[2]
sys.path[:0] = [REPO, os.path.join(REPO, "tests")]; os.chdir(REPO)
import pandas as pd
import gm_store_smoke as GS, gm_sources_smoke as SS
from tools.gm_live import record as RC, sources as SRC, store as ST
tmp = tempfile.mkdtemp(dir=S)
card = GS._card_files()
st = os.path.join(tmp, "store"); ST.seed(SS.CACHE, st, "seed")
base = SS.d5_world(os.path.join(tmp, "w"), card)
r = SS._run(tmp, "c", GS._copy(base, os.path.join(tmp, "c")), st, True)
print("run rc", r["rc"])
res = r["res"]; days = res["run"]["days"]; NOV = "2026-11"; dm = pd.Period(NOV, "M")
lines = [ln for ln in RC.ALL + (RC.RISK,) if ln not in RC.EXTRA]
gr = SS._gr_ok()
eve = SS._ev(base, {s.name: "2026-11-23" for s in SRC.series_list() if s.group == "fed"}, days)
me = SRC.line_reasons(res, eve, lines)
def flag(rows_after, recorded=True):
    held = SRC.held_pairs(me, rows_after, RC.HELD) if recorded else set()
    f = [x for x in SRC.health_flags(eve, dm, me, RC.NAMES, held=held, recorded=recorded) if x["id"] == "early_source"]
    t = f[0]["text"]
    return sorted(held), f[0]["level"], t[t.index("checked.") + 9:]
c0 = RC.compute_returns(res, dm, gr, True)
off, _a, _r = RC.returns_update([], c0, "t0", RC.D5_VERSION)
# (a) A1 world
c1 = RC.compute_returns(res, dm, gr, True, off, [], d5=me); ra, add, rs = RC.returns_update(off, c1, "t1", RC.D5_VERSION)
print("(a) A1: added %d restated %d ->" % (len(add), len(rs)), flag(ra))
# (c) plain early world, no earlier rows
c2 = RC.compute_returns(res, dm, gr, True, [], [], d5=me); rc_, _a, _r = RC.returns_update([], c2, "t2", RC.D5_VERSION)
print("(c) plain early: map pairs Nov %s ->" % sorted(ln for (m, ln) in me if m == NOV), flag(rc_))
# (d) mixed: earlier official rows; carry/value/econ/risk with a different value (beyond tolerance) -> restated held
mixed = [list(x) for x in off]
for x in mixed:
    if x[0] == NOV and x[2] in ("carry", "value", "econ", "risk"):
        x[3] = "%.8f" % (float(x[3]) + 0.01)
c3 = RC.compute_returns(res, dm, gr, True, mixed, [], d5=me); rd, add, rs = RC.returns_update(mixed, c3, "t3", RC.D5_VERSION)
print("(d) mixed: added %d, restated %s ->" % (len(add), sorted(rs)), flag(rd))
# (e) held by an earlier run with the same D5 text; this run writes nothing new
c4 = RC.compute_returns(res, dm, gr, True, rc_, [], d5=me); re_, add, rs = RC.returns_update(rc_, c4, "t4", RC.D5_VERSION)
print("(e) earlier held, same text: added %d restated %d ->" % (len(add), len(rs)), flag(re_))
# gate FAIL wording
print("(b) gate FAIL ->", flag(off, recorded=False))
