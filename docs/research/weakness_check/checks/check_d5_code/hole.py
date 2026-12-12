import sys, os, tempfile
sys.path[:0] = [sys.argv[1], os.path.join(sys.argv[1], "tests")]
os.chdir(sys.argv[1])
import pandas as pd
import gm_store_smoke as GS
from tools.gm_live import store as ST
tmp = tempfile.mkdtemp(dir=sys.argv[2])
w = GS.World(tmp, end="2027-01-06")
st = GS._seeded(tmp, w)
raw = w.fresh(os.path.join(tmp, "raw"))
le = "Y_LE_F.csv"
w.write_d(raw, le, cut="2026-11-30")
rb = ST.rebuild(raw, st, raw + "_fresh", w.days)
waiting = {}
plan, op = ST.append_plan(ST.load(st), rb, {}, w.days, pd.Timestamp("2027-01-06"), "t", d5=True, waiting=waiting)
print("LE rows appended:", [(r[1], r[3]) for r in plan if r[0] == le])
print("waiting:", {k: v for k, v in waiting.items() if k == le})
print("LE new months in run:", {str(m): v[1] for m, v in rb["files"][le]["new"].items()})
ST.apply_append(st, plan)
print("store LE months >= 2026-10:", sorted(m for m in ST.load(st)[le] if m >= "2026-10"))
