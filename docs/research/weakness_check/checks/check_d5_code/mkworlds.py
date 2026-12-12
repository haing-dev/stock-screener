import sys, os
REPO = sys.argv[1]; OUT = sys.argv[2]
sys.path[:0] = [REPO, os.path.join(REPO, "tests")]
os.chdir(REPO)
import gm_store_smoke as GS, gm_sources_smoke as SS
card = GS._card_files(); assert card
GS.real_world(os.path.join(OUT, "w_pass"), card)
GS.real_world(os.path.join(OUT, "w_fail"), card, fail=True)
GS._copy(os.path.join(OUT, "w_pass"), os.path.join(OUT, "w_early"))
SS._cut_dex(os.path.join(OUT, "w_early"), "2026-11-23")
print("worlds ok")
