"""In-process checks on one captured record run (d5_world, complete): (1) flag text vs final statuses under A1;
(2) card lines held when DGS early; (3) which markets card lines hold."""
import sys, os, tempfile, contextlib, io, json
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
for ln in ("c2r1", "c3r2", "c4r5"):
    print("card", ln, "holds into 2026-11:", sorted(SRC.held_markets(ln, dm, res)), "into 2026-10:", sorted(SRC.held_markets(ln, pd.Period("2026-10", "M"), res)))
# (2) DGS early
ev = SS._ev(base, {s.name: "2026-11-23" for s in SRC.series_list() if s.group == "treasury"}, days)
m = SRC.line_reasons(res, ev, lines)
print("DGS early -> held (2026-11):", sorted(ln for (t, ln) in m if t == NOV))
for ln in ("c3r2", "c4r5", "c2r1"):
    print("  ", ln, m.get((NOV, ln)))
# (1) flag vs statuses under A1: previous official rows with the same values; run finds Fed early
gr = SS._gr_ok()
c0 = RC.compute_returns(res, dm, gr, True)
rows0, _a, _r = RC.returns_update([], c0, "t0", RC.D5_VERSION)
eve = SS._ev(base, {s.name: "2026-11-23" for s in SRC.series_list() if s.group == "fed"}, days)
me = SRC.line_reasons(res, eve, lines)
c1 = RC.compute_returns(res, dm, gr, True, rows0, [], d5=me)
stat = {(mm, ln): s for mm, ln, _v, s, _w in c1}
held_by_flag = sorted(k for k in me if k[0] == NOV)
print("D5 map pairs 2026-11:", len(held_by_flag), "of which final status held:", sum(1 for k in held_by_flag if stat[k] == RC.HELD))
fl = SRC.health_flags(eve, dm, me, RC.NAMES)
print("flag:", [(f["id"], f["level"], f["text"][-400:]) for f in fl])
