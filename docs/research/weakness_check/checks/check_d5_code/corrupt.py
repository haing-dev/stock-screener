import sys, os, shutil, contextlib, io, traceback
REPO = sys.argv[1]; S = sys.argv[2]
sys.path[:0] = [REPO]; os.chdir(REPO)
import pandas as pd
from tools.gm_live import live as L, sources as SRC
from gm import execution as EX
base = os.path.join(S, "A", "w_pass")
variants = {"empty": b"", "header": b"date,value\n", "garbage": bytes(range(256)) * 4, "baddates": b"date,value\nfoo,1\nbar,2\n",
            "badvalue": b"date,value\n2026-12-01,abc\n"}
targets = ["DEXUSEU.csv", "DGS10.csv", "cb_de_10y.csv", "cb_gb_yields.csv", "cb_jp_jgb_all.csv", "cb_ca_yields.csv",
           "cb_au_f2.csv", "cb_au_f2_hist.xls", "D_GC_F.csv", "D__GSPC.csv", "eia_cl1.xls"]
for v, b in variants.items():
    for f in targets:
        raw = os.path.join(S, "corr")
        if os.path.exists(raw): shutil.rmtree(raw)
        shutil.copytree(base, raw)
        found = [p for p in (os.path.join(raw, "research", f), os.path.join(raw, f)) if os.path.exists(p)]
        if not found: print(v, f, "NOT PRESENT"); continue
        for p in found: open(p, "wb").write(b)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                M = L.setup(raw)
            sl = SRC.series_list(M["P"], M["DL"])
            days = EX.nyse_days(seal=None, gspc=M["DL"].yahoo_daily("^GSPC"))
            ev = SRC.evaluate(sl, days, "2026-12-11", [pd.Period("2026-11", "M")])
            st = {r["series"].name: (r["states"]["2026-11"]["state"], r["states"]["2026-11"]["stale"]) for r in ev["rows"] if any(fn == f for fn in r["series"].files)}
            print(v, f, "OK", st, "bad scope" if SRC.check_scope(sl) else "")
        except Exception as e:
            print(v, f, "RAISES", type(e).__name__, str(e)[:120])
