"""States of the D5 series for runs on 2027-01-04, 2027-01-10 (Fed files to 2026-12-31) and 2027-01-12 (all to 2027-01-11)."""
import sys, os, tempfile, contextlib, io
REPO = sys.argv[1]; S = sys.argv[2]
sys.path[:0] = [REPO, os.path.join(REPO, "tests")]; os.chdir(REPO)
import pandas as pd
import gm_store_smoke as GS, gm_sources_smoke as SS
from tools.gm_live import live as L, sources as SRC
from gm import execution as EX
card = GS._card_files(); tmp = tempfile.mkdtemp(dir=S)
def states(raw, today):
    with contextlib.redirect_stdout(io.StringIO()):
        M = L.setup(raw)
    sl = SRC.series_list(M["P"], M["DL"]); days = EX.nyse_days(seal=None, gspc=M["DL"].yahoo_daily("^GSPC"))
    ev = SRC.evaluate(sl, days, today, [pd.Period(m, "M") for m in ("2026-10", "2026-11", "2026-12")])
    out = {}
    for r in ev["rows"]:
        v = r["states"]["2026-12"]
        k = ("STALE" if v["stale"] else v["state"]) + ("" if v["has_f0"] else " (before f(t))")
        out.setdefault(k, []).append(r["series"].name)
    f1 = SRC.first_day(days, pd.Period("2027-01", "M"))
    fl = SRC.health_flags(ev, pd.Period("2026-12", "M"), {}, {})
    return f1, {k: (len(v), v[:4]) for k, v in out.items()}, [(f["id"], f["level"]) for f in fl]
w4 = SS.d5_world(os.path.join(tmp, "w4"), card, end="2027-01-04"); SS._cut_dex(w4, "2026-12-31")
print("run 2027-01-04:", states(w4, "2027-01-04"))
print("run 2027-01-10 (same files):", states(w4, "2027-01-10"))
w12 = SS.d5_world(os.path.join(tmp, "w12"), card, end="2027-01-11")
print("run 2027-01-12 (all files to 2027-01-11):", states(w12, "2027-01-12"))
