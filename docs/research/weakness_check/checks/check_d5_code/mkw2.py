import sys, os
REPO = sys.argv[1]; OUT = sys.argv[2]
sys.path[:0] = [REPO, os.path.join(REPO, "tests")]; os.chdir(REPO)
import gm_store_smoke as GS, gm_sources_smoke as SS
d = GS._copy(os.path.join(OUT, "w_pass"), os.path.join(OUT, "w_dgs"))
for s in ("DGS2", "DGS5", "DGS10", "DGS30"):
    for p in SS.raw_files(d, s + ".csv"): SS.cut_after(p, "2026-11-23")
# restored-copy world (runner realism): Fed to 2026-10-23, DGS10 to 2026-10-28; Yahoo daily files left fresh
d = GS._copy(os.path.join(OUT, "w_pass"), os.path.join(OUT, "w_restored"))
SS._cut_dex(d, "2026-10-23")
for p in SS.raw_files(d, "DGS10.csv"): SS.cut_after(p, "2026-10-28")
print("ok")
