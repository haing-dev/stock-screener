"""Site v2 data (gm/CHANGES.md "Site v2: white paper, macro context, positions export", registered 3563ad1 before this
code). Two outputs, both descriptive:

  gm/site_data/macro.csv              public macro context series, monthly 1974-01..2026-09 (item 3)
  gm/site_data/positions.csv          INTERIM positions, design months only (item 4): the sealed free-data run in the
                                      cloud. Replaced entirely by tools/bbgq/site_positions_from_report.py once the PC
                                      job gm_site_export_v2 has run (then this script refuses to overwrite it).

    python3 tools/gm_site_data/context.py macro
    python3 tools/gm_site_data/context.py positions      (about a minute: one sealed engine run)
"""
import contextlib
import io
import os
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RD = os.path.join(ROOT, "cache", "macro", "raw", "research")
OUT_MACRO = os.path.join(ROOT, "gm", "site_data", "macro.csv")
OUT_POS = os.path.join(ROOT, "gm", "site_data", "positions.csv")
MACRO_COMMIT = "264d0a2"            # branch macro-data, the commit the card inputs and the AQR files are pinned to
START, END = "1974-01", "2026-09"
CLASSES = ("eq", "bd", "fx", "cm")
PARTS = ("trend", "carry", "value", "econ")
CLASS_OF = {"eq": "eq", "bd": "bd", "st": "bd", "fx": "fx", "cm": "cm"}
INTERIM_NOTE = "interim: sealed free-data run in the cloud, design months only (CHANGES Site v2 item 4)"


def _csv(text_or_path, from_git=False):
    if from_git:
        raw = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (MACRO_COMMIT, text_or_path)], capture_output=True,
                             check=True).stdout.decode()
        df = pd.read_csv(io.StringIO(raw))
    else:
        df = pd.read_csv(text_or_path)
    df["date"] = pd.to_datetime(df["date"])
    s = pd.to_numeric(df["value"], errors="coerce")
    s.index = df["date"]
    return s.dropna()


def month_end_last(s):
    return s.groupby(s.index.to_period("M")).last()


def month_avg(s):
    return s.groupby(s.index.to_period("M")).mean()


def macro():
    spx = month_end_last(_csv(os.path.join(RD, "D__GSPC.csv")))
    y10 = month_end_last(_csv(os.path.join(RD, "DGS10.csv")))
    ff = month_avg(_csv("FEDFUNDS.csv", True))
    cpi = month_avg(_csv("research/CPIAUCSL.csv", True))
    cpi_yoy = (cpi / cpi.shift(12) - 1) * 100
    oil = month_avg(_csv("WTISPLC.csv", True))
    gold = month_avg(_csv("GOLD.csv", True))
    un = month_avg(_csv("UNRATE.csv", True))
    rec = month_avg(_csv("USREC.csv", True))
    major = month_avg(_csv("TWEXMMTH.csv", True))
    broad = month_avg(_csv("DTWEXBGS.csv", True))
    link = pd.Period("2006-01", "M")
    usd = pd.concat([major.loc[:link - 1], broad.loc[link:] * (major.loc[link] / broad.loc[link])])
    idx = pd.period_range(START, END, freq="M")
    def r3m(c):                                     # OECD 3-month interbank rate (cache root or research folder)
        name = "IR3TIB01%sM156N.csv" % c
        hit = [d for d in (RD, os.path.dirname(RD)) if os.path.exists(os.path.join(d, name))]
        return month_avg(_csv(os.path.join(hit[0], name)))
    r3 = {c: r3m(c) for c in ("US", "AU", "JP")}
    df = pd.DataFrame({"spx": spx, "us10y": y10, "fedfunds": ff, "cpi_yoy": cpi_yoy, "oil": oil, "gold": gold,
                       "usd": usd, "unrate": un, "recession": rec, "r3m_us": r3["US"], "r3m_au": r3["AU"],
                       "r3m_jp": r3["JP"]}).reindex(idx)
    df.index.name = "month"
    out = df.copy()
    for c, nd in (("spx", 2), ("us10y", 2), ("fedfunds", 2), ("cpi_yoy", 2), ("oil", 2), ("gold", 1), ("usd", 2),
                  ("unrate", 1), ("recession", 0), ("r3m_us", 2), ("r3m_au", 2), ("r3m_jp", 2)):
        out[c] = out[c].map(lambda x, nd=nd: "" if pd.isna(x) else ("%.*f" % (nd, x)))
    out.to_csv(OUT_MACRO)
    print("macro.csv: %d months %s..%s | missing cells %s" % (len(df), df.index[0], df.index[-1],
                                                               df.isna().sum()[df.isna().sum() > 0].to_dict()))
    return df


def exposures(pos, vol, fam_pos):
    """-> DataFrame per month: 16 class x part exposures, 4 class totals, top1..top6 ("key:value")."""
    risk = pos * vol
    cls = pd.Series({k: CLASS_OF.get(k.split("_")[0]) for k in pos.columns})
    other = [k for k in pos.columns if cls[k] is None]
    if other and float(risk[other].abs().sum().sum()) > 0:
        raise SystemExit("a market outside the four classes carries a position: %s" % other)
    cols = {}
    for p in PARTS:
        r = fam_pos[p].reindex(index=pos.index, columns=pos.columns) * vol
        for c in CLASSES:
            cols["%s_%s" % (c, p)] = r[[k for k in pos.columns if cls[k] == c]].sum(axis=1, min_count=1)
    for c in CLASSES:
        cols["%s_net" % c] = risk[[k for k in pos.columns if cls[k] == c]].sum(axis=1, min_count=1)
    df = pd.DataFrame(cols)
    tops = []
    for t in pos.index:
        r = risk.loc[t].dropna()
        r = r[r != 0]
        order = r.abs().sort_values(ascending=False).index[:6]
        tops.append(["%s:%.4f" % (k, r[k]) for k in order] + [""] * (6 - len(order)))
    for i in range(6):
        df["top%d" % (i + 1)] = [x[i] for x in tops]
    return df


def positions():
    if os.path.exists(OUT_POS) and "interim" not in open(OUT_POS).readline():
        raise SystemExit("positions.csv is the PC export: not overwritten by the interim run")
    sys.path.insert(0, os.path.join(ROOT, "tools", "bbgq", "lib"))
    sys.path.insert(0, ROOT)
    import gm_engine as GE
    from gm import seal as SL
    res = GE.run(seal=True)
    M = GE.setup()
    with contextlib.redirect_stdout(io.StringIO()):
        bk = M["B"].run(res["R"], cfg=M["CF"].A1_INCUMBENT, daily=res["D"], S=res["S"], seal=SL.DESIGN)
    df = exposures(bk["pos"], bk["vol"], bk["fam_pos"]).loc["1974-12":"2010-12"]
    df.insert(0, "period", "design")
    df.index.name = "month"
    num = [c for c in df.columns if c[:2] in CLASSES and "_" in c and not c.startswith("top")]
    for c in num:
        df[c] = df[c].map(lambda x: "" if pd.isna(x) else "%.4f" % x)
    for c in ["c_%s" % x for x in CLASSES] + ["p_%s" % x for x in PARTS] + ["caps", "costs"]:
        df[c] = ""
    with open(OUT_POS, "w") as f:
        f.write("# %s\n" % INTERIM_NOTE)
        df.to_csv(f)
    net = bk["net"].loc["1975-01":"2010-12"]
    print("positions.csv (interim): %d months %s..%s | sealed free-data book k0 Sharpe 1975-2010 %.3f" % (
        len(df), df.index[0], df.index[-1], net.mean() / net.std() * np.sqrt(12)))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "macro"
    macro() if what == "macro" else positions()
