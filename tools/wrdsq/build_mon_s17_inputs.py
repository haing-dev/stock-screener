#!/usr/bin/env python3
"""Write tools/wrdsq/lib/mon_s17_inputs.py: the PUBLIC inputs of the S17 WRDS jobs (MONITOR_PROTOCOL.md part 2, 2.15
with the corrections of 2.22).

    python3 tools/wrdsq/build_mon_s17_inputs.py --french49 FRENCH_49_ZIP --siccodes SICCODES49_ZIP \
        --monthly MONTHLY_CSV --first-day FIRST_DAY_CSV \
        [--states STATES_CSV --menu MENU_CSV --menu-first MENU_FIRST_CSV --fund-start FUND_START_JSON \
         --selected S01,S17] [--out PATH]

FRENCH_49_ZIP   Kenneth French 49_Industry_Portfolios_CSV.zip (value-weighted monthly returns, number of firms,
                average firm size, Sum of BE / Sum of ME)
SICCODES49_ZIP  Kenneth French Siccodes49.zip
MONTHLY_CSV     month,mkt,rf,us_stocks,tsy_7_10,credit_leg   (written by macro/monitor/situations/runner.py)
FIRST_DAY_CSV   month,mkt,rf,us_stocks,tsy_7_10,<49 industries>: return of the first trading day after month-end
                month - 1 (2.22 M2; written by the runner from the French daily files, SPY / IEF daily, DGS10)
--states ...    only for mon_s17_port_v1 (S17 selected at step 6 of 2.1): the other selected situations' states
                (month,<ids> 1/0/blank), the menu monthly and first-day returns, the fund first months and the selected
                set; the move table of macro/monitor/situations/spec.py is embedded as SPEC.
The French and Siccodes zips are fetched where the host is reachable (GitHub Actions or the user's PC:
macro/monitor/situations/inputs.py fetch). Every input is public; nothing comes from WRDS."""
import argparse
import base64
import gzip
import io
import json
import os
import re
import sys
import time
import zipfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lib", "mon_s17_inputs.py")
REPO = os.path.dirname(os.path.dirname(HERE))




def parse_siccodes(text):
    """Siccodes49.txt -> [[short name, [[lo, hi], ...]], ...] in file order."""
    out, cur = [], None
    for line in text.splitlines():
        m = re.match(r"^\s*(\d{4})-(\d{4})", line)
        if m and cur is not None:
            cur[1].append([int(m.group(1)), int(m.group(2))])
            continue
        h = re.match(r"^\s*(\d{1,2})\s+([A-Za-z]+)\b", line)
        if h:
            cur = [h.group(2), []]
            out.append(cur)
    return out


def french_sections(text):
    """French CSV text -> {section title: DataFrame indexed by the first column (int)}."""
    secs, title, rows, header = {}, None, [], None
    lines = text.splitlines()

    def flush():
        if title and header and rows:
            df = pd.DataFrame(rows, columns=["key"] + header).set_index("key")
            secs[title] = df.replace([-99.99, -999.0, -999.99], np.nan)

    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        parts = [p.strip() for p in s.split(",")]
        if re.match(r"^\d{4,6}$", parts[0]) and header:
            try:
                rows.append([int(parts[0])] + [float(x) if x not in ("", None) else np.nan for x in parts[1:len(header) + 1]])
            except ValueError:
                pass
            continue
        if parts[0] == "" and len(parts) > 2:
            header = [p for p in parts[1:]]
            continue
        flush()
        title, rows, header = s.strip(", "), [], None
    flush()
    return secs


def _find(secs, *words):
    for t, df in secs.items():
        tl = t.lower()
        if all(w in tl for w in words):
            return df
    raise KeyError("section with %s not found" % (words,))


def blob(df):
    b = io.StringIO()
    df.to_csv(b, index=False, float_format="%.6g")
    return base64.b64encode(gzip.compress(b.getvalue().encode())).decode()




def read_zip_text(path, ext=(".csv", ".txt")):
    with zipfile.ZipFile(path) as z:
        name = [n for n in z.namelist() if n.lower().endswith(ext)][0]
        return z.read(name).decode("latin-1")


def spec_json():
    """The move table and constants of macro/monitor/situations/spec.py (2.13), for the port job."""
    sys.path.insert(0, REPO)
    from macro.monitor.situations import spec as SP
    return {"moves": SP.MOVES, "baseline": SP.BASELINE, "move_size": SP.MOVE_SIZE, "moves_cap": SP.MOVES_CAP,
            "stock_funds": sorted(SP.STOCK_FUNDS), "tsy_funds": sorted(SP.TSY_FUNDS), "double_cost": sorted(SP.DOUBLE_COST)}


def weight_rows(vw, nf, sz, monthly, log=print):
    """2.22 S11: industry weights for a state read at month-end t = the row of number of firms x average firm size that
    weights month t+1's value-weighted returns. Tested on the data: row t vs row t+1 weights x industry returns of
    t+1 against the French market return of t+1 (mean absolute difference, printed); the closer one is used. The last
    month, where row t+1 is not published, falls back to row t (marked). -> (DataFrame indexed by French month key of t,
    chosen offset, the two differences)."""
    cap = nf.reindex(vw.index) * sz.reindex(vw.index)
    w = cap.div(cap.sum(axis=1), axis=0)
    r = vw / 100.0
    mk = monthly.copy()
    mk["key"] = [int(str(m).replace("-", "")[:6]) for m in mk.iloc[:, 0]]
    mkt = mk.set_index("key")["mkt"]
    keys = list(vw.index)
    diffs = {}
    for off in (0, 1):
        d = []
        for j in range(1, len(keys)):
            t, t1 = keys[j - 1], keys[j]
            row = keys[j - 1 + off]
            if t1 not in mkt.index or mkt[t1] != mkt[t1]:
                continue
            est = float(np.nansum(w.loc[row].values * r.loc[t1].values))
            d.append(abs(est - float(mkt[t1])))
        diffs[off] = float(np.mean(d)) if d else float("nan")
    off = 1 if diffs[1] == diffs[1] and (diffs[0] != diffs[0] or diffs[1] <= diffs[0]) else 0
    rows = []
    for j, t in enumerate(keys):
        k = j + off
        rows.append(w.loc[keys[k]].values if k < len(keys) else w.loc[t].values)
    out = pd.DataFrame(rows, index=keys, columns=w.columns)
    log("S11 weight row: mean |weights x returns of t+1 - market of t+1| row t %.5f, row t+1 %.5f -> row %s used for "
        "a state at t (last month falls back to row t)" % (diffs[0], diffs[1], "t+1" if off else "t"))
    return out, off, diffs


def assemble(french_text, sic, monthly, first_day=None, states=None, menu=None, menu_first=None, fund_start=None,
             selected=None, spec=None, log=print):
    secs = french_sections(french_text)
    vw = [df for t, df in secs.items() if "value weighted returns" in t.lower() and "monthly" in t.lower()]
    vw = vw[0] if vw else _find(secs, "value weighted")
    nf = _find(secs, "number of firms")
    sz = _find(secs, "average firm size")
    be = _find(secs, "sum of be")
    names = [n for n, _ in sic]
    if len(names) != 49 or list(vw.columns) != names:
        raise SystemExit("industry names differ between Siccodes49 and the returns file: %s vs %s"
                         % (names[:5], list(vw.columns)[:5]))
    size_title = [t for t in secs if "average firm size" in t.lower()][0]
    log("French size section title: %r" % size_title)
    mi = lambda keys: [("%d-%02d" % (k // 100, k % 100)) for k in keys]
    ret = (vw / 100.0).copy()
    ret.insert(0, "month", mi(vw.index))
    w, off, diffs = weight_rows(vw, nf, sz, monthly, log)
    w.insert(0, "month", mi(w.index))
    bm = be.copy()
    bm.insert(0, "year", [str(k) for k in be.index])
    meta = {"built": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "industries": len(names),
            "returns": [mi(vw.index)[0], mi(vw.index)[-1]], "monthly": [str(monthly.iloc[0, 0]), str(monthly.iloc[-1, 0])],
            "weight_row": "t+1" if off else "t", "weight_row_diffs": diffs, "size_title": size_title,
            "first_day": [str(first_day.iloc[0, 0]), str(first_day.iloc[-1, 0])] if first_day is not None else None,
            "states": list(states.columns[1:]) if states is not None else [],
            "selected": list(selected or []), "fund_start": fund_start or {}}
    L = ['"""Public inputs of the S17 WRDS jobs (written by tools/wrdsq/build_mon_s17_inputs.py; free data only)."""',
         "import json", "", "META = json.loads(%r)" % json.dumps(meta), "FF49 = json.loads(%r)" % json.dumps(sic),
         "SPEC = json.loads(%r)" % json.dumps(spec) if spec is not None else "SPEC = None",
         "IND_RET = %r" % blob(ret), "IND_W = %r" % blob(w), "IND_BEME = %r" % blob(bm),
         "MONTHLY = %r" % blob(monthly), "FIRST_DAY = %r" % (blob(first_day) if first_day is not None else "")]
    for k, df in (("STATES", states), ("MENU", menu), ("MENU_FIRST", menu_first)):
        L.append("%s = %r" % (k, blob(df) if df is not None else ""))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--french49", required=True)
    ap.add_argument("--siccodes", required=True)
    ap.add_argument("--monthly", required=True)
    ap.add_argument("--first-day", required=True)
    ap.add_argument("--states")
    ap.add_argument("--menu")
    ap.add_argument("--menu-first")
    ap.add_argument("--fund-start")
    ap.add_argument("--selected", default="")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    sic = parse_siccodes(read_zip_text(a.siccodes, (".txt",)))
    port = bool(a.states)
    rd = lambda p: pd.read_csv(p) if p else None
    txt = assemble(read_zip_text(a.french49), sic, pd.read_csv(a.monthly), pd.read_csv(a.first_day),
                   rd(a.states), rd(a.menu), rd(a.menu_first),
                   json.load(open(a.fund_start)) if a.fund_start else None,
                   [s for s in a.selected.split(",") if s], spec_json() if port else None)
    open(a.out, "w").write(txt)
    print("written", a.out, "%.0f kB" % (len(txt) / 1024))


if __name__ == "__main__":
    main()
