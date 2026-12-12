"""D4 builder's rehearsal script (kept as a record; it ran in the builder's scratch folder, where ../repo/cache is the
frozen inputs and ../card the card input files of branch macro-data 264d0a2). INVENTED data only.
Rehearsal raw folder: frozen inputs + card inputs + INVENTED later months (to 2026-12-10). Usage: make_raw.py OUT [variant]
variant 'changed': the invented fresh Y files also change old months (history revised by the source)."""
import os, shutil, sys, csv, re
import numpy as np, pandas as pd
D = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(D)
CACHE = os.path.join(B, "repo", "cache", "macro", "raw")
CARD = os.path.join(B, "card")
out = sys.argv[1]
variant = sys.argv[2] if len(sys.argv) > 2 else ""
if os.path.exists(out):
    shutil.rmtree(out)
shutil.copytree(CACHE, out)
for dp, _d, fs in os.walk(CARD):
    for f in fs:
        src = os.path.join(dp, f)
        dst = os.path.join(out, os.path.relpath(src, CARD))
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(src, dst)
BDAYS = pd.bdate_range("2026-10-01", "2026-12-10")
BDAYS = BDAYS[~BDAYS.isin(pd.to_datetime(["2026-11-26", "2026-12-25"]))]      # Thanksgiving
sys.path.insert(0, os.path.join(B, "repo"))
from tools.gm_live import store as ST
names = dict(ST.scope())
KF = ST.kind_f_names()
SUN = {"2026-11"}                         # Nov 2026 starts on a Sunday
rng = np.random.default_rng(7)

def read(p):
    x = pd.read_csv(p)
    return x

def write(p, rows):
    with open(p, "w") as f:
        f.write("date,value\n" + "".join("%s,%s\n" % (d, v) for d, v in rows))

def walk(last, n):
    return last * np.cumprod(1 + rng.normal(0.0002, 0.008, n))

# daily files: ^GSPC and the other D_ files, the 12 futures' D files + invented CL, NG (HO, RB keep none)
dailies = {}
for f in sorted(os.listdir(os.path.join(out, "research"))):
    if f.startswith("D_") and f.endswith(".csv"):
        p = os.path.join(out, "research", f)
        x = read(p)
        x = x[pd.to_datetime(x["date"]) < pd.Timestamp("2026-10-30")]
        last = float(x["value"].iloc[-1])
        new = walk(last, len(BDAYS[BDAYS >= "2026-10-30"]))
        rows = list(zip(x["date"], x["value"])) + [(d.strftime("%Y-%m-%d"), round(v, 6)) for d, v in
                                                     zip(BDAYS[BDAYS >= "2026-10-30"], new)]
        write(p, rows)
        dailies[f] = pd.Series([float(v) for _d, v in rows], index=pd.to_datetime([d for d, _v in rows]))
for f in ("D_CL_F.csv", "D_NG_F.csv"):
    y = read(os.path.join(out, "research", "Y" + f[1:]))
    y = y[pd.to_datetime(y["date"]) <= pd.Timestamp("2026-09-01")]
    rows = []
    for d, v in zip(y["date"], y["value"]):             # one row per month end = the bar (match 100%) from 2000
        if d >= "2000-01-01":
            me = (pd.Timestamp(d) + pd.offsets.BMonthEnd(0))
            rows.append((me.strftime("%Y-%m-%d"), v))
    last = float(y["value"].iloc[-1])
    new = walk(last, len(BDAYS))
    rows += [(d.strftime("%Y-%m-%d"), round(v, 6)) for d, v in zip(BDAYS, new)]
    write(os.path.join(out, "research", f), rows)
    dailies[f] = pd.Series([float(v) for _d, v in rows], index=pd.to_datetime([d for d, _v in rows]))

# the 78 Y files: history as frozen (up to the 2026-09 bar), then Oct, Nov, Dec bars + the live row 2026-12-10
for n, where in names.items():
    p = os.path.join(out, "research", n) if where == "research" else os.path.join(out, n)
    x = read(p)
    x = x[pd.to_datetime(x["date"]) < pd.Timestamp("2026-10-01")]
    rows = list(zip(x["date"], x["value"]))
    dn = "D_" + n[2:]
    if dn in dailies:
        s = dailies[dn]
        bars = {m: float(s[s.index.to_period("M") == pd.Period(m)].iloc[-1]) for m in ("2026-10", "2026-11")}
        dec = float(s[s.index <= "2026-12-10"].iloc[-1])
    else:
        last = float(x["value"].iloc[-1])
        v = walk(last, 3)
        bars, dec = {"2026-10": round(v[0], 6), "2026-11": round(v[1], 6)}, round(v[2], 6)
    for m in ("2026-10", "2026-11"):
        if n in KF and n != "Y_CT_F.csv" and m in SUN:
            continue                                     # the Sunday month: no bar for 15 of the 16 futures
        rows.append((m + "-01", bars[m]))
    rows += [("2026-12-01", dec), ("2026-12-10", dec)]
    scale = 1 / 0.985 if n == "Y_EWJ.csv" else 1.0       # one fund re-scaled for a dividend (k = 0.985)
    if variant == "changed":
        rows = [(d, float(v) * (1.03 if "2019-01-01" <= d <= "2026-09-01" else 1.0)) for d, v in rows]
        rows = [r for r in rows if r[0] != "2024-05-01"]   # and a month the source no longer gives
        rows.append(("2023-01-01", 99.0)) if n == "Y_LE_F.csv" else None
        rows.sort()
    write(p, [(d, round(float(v) * scale, 6)) for d, v in rows])

# other date,value files ending Sep-Oct 2026: invented months / days to 2026-12-10 (last value repeated)
for dp, _d, fs in os.walk(out):
    for f in fs:
        if not f.endswith(".csv") or f.startswith(("Y_", "D_")):
            continue
        p = os.path.join(dp, f)
        try:
            x = pd.read_csv(p)
        except Exception:
            continue
        if list(x.columns)[:2] != ["date", "value"] or not len(x):
            continue
        d = pd.to_datetime(x["date"], errors="coerce")
        if d.isna().any() or not (pd.Timestamp("2026-08-31") <= d.max() < pd.Timestamp("2026-11-01")):
            continue
        last = x["value"].iloc[-1]
        if (d.dt.day == 1).all():
            add = pd.period_range(d.max().to_period("M") + 1, "2026-11", freq="M")
            rows = [(str(m) + "-01", last) for m in add]
        else:
            rows = [(t.strftime("%Y-%m-%d"), last) for t in BDAYS if t > d.max()]
        with open(p, "a") as fh:
            txt = open(p).read()
            if not txt.endswith("\n"):
                fh.write("\n")
            fh.write("".join("%s,%s\n" % r for r in rows))
print("rehearsal raw folder:", out, variant)

# central-bank yield files (CA, DE, GB, JP): last line repeated on the invented days / months (AU left as it is)
def ext(f, fmt, monthly=False):
    p = os.path.join(out, "research", f)
    lines = [l for l in open(p, encoding="utf-8", errors="replace").read().splitlines() if l.strip()]
    last = lines[-1]
    head, rest = last.split(",", 1)
    q = '"' if head.startswith('"') else ""
    d0 = head.strip('"')
    if monthly:
        add = [str(m) for m in pd.period_range(pd.Period(d0, "M") + 1, "2026-11", freq="M")]
    else:
        t0 = pd.to_datetime(d0, format=fmt)
        add = [fmt_d(t, fmt) for t in BDAYS if t > t0]
    with open(p, "a", encoding="utf-8") as fh:
        fh.write("".join("%s%s%s,%s\n" % (q, a, q, rest) for a in add))

def fmt_d(t, fmt):
    if fmt == "%Y/%m/%d":
        return "%d/%d/%d" % (t.year, t.month, t.day)
    if fmt == "%d %b %Y":
        return t.strftime("%d %b %Y")
    return t.strftime(fmt)

ext("cb_ca_yields.csv", "%Y-%m-%d")
ext("cb_de_10y.csv", "%Y-%m-%d"); ext("cb_de_2y.csv", "%Y-%m-%d")
ext("cb_de_10y_m.csv", None, monthly=True); ext("cb_de_2y_m.csv", None, monthly=True)
ext("cb_gb_yields.csv", "%d %b %Y")
ext("cb_jp_jgb_all.csv", "%Y/%m/%d")
print("central-bank files extended")
