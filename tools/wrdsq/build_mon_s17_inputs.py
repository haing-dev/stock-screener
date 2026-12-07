#!/usr/bin/env python3
"""Write tools/wrdsq/lib/mon_s17_inputs.py: the PUBLIC inputs of the S17 WRDS job (MONITOR_PROTOCOL.md part 2, 2.15).

    python3 tools/wrdsq/build_mon_s17_inputs.py FRENCH_49_ZIP SICCODES49_ZIP MONTHLY_CSV [STATES_CSV]

FRENCH_49_ZIP   Kenneth French 49_Industry_Portfolios_CSV.zip (value-weighted monthly returns, number of firms,
                average firm size, Sum of BE / Sum of ME)
SICCODES49_ZIP  https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Siccodes49.zip (fetched where the host is
                reachable: GitHub Actions or the user's PC)
MONTHLY_CSV     month,mkt,rf,us_stocks,tsy_7_10,credit_leg: French market and RF, the monitor's US-stock and 7-10 year
                Treasury series (2.5, 2.13), and the board's S01 leg-1 score (baa, baa_speed, quality; half rule), all
                written by the history-test runner from free data (step 4 of 2.1)
STATES_CSV      only for mon_s17_port_v1: month,<selected situation ids...> states 1/0/blank
Run only after the board re-check (2.1 step 2); every input is public, nothing from WRDS."""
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


def build(french_zip, sic_zip, monthly_csv, states_csv=None):
    with zipfile.ZipFile(french_zip) as z:
        name = [n for n in z.namelist() if n.lower().endswith((".csv", ".txt"))][0]
        text = z.read(name).decode("latin-1")
    with zipfile.ZipFile(sic_zip) as z:
        name = [n for n in z.namelist() if n.lower().endswith(".txt")][0]
        sic = parse_siccodes(z.read(name).decode("latin-1"))
    return assemble(text, sic, pd.read_csv(monthly_csv), pd.read_csv(states_csv) if states_csv else None)


def assemble(french_text, sic, monthly, states=None):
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
    mi = lambda df: [("%d-%02d" % (k // 100, k % 100)) for k in df.index]
    ret = (vw / 100.0).copy()
    ret.insert(0, "month", mi(vw))
    cap = nf.reindex(vw.index) * sz.reindex(vw.index)
    w = cap.div(cap.sum(axis=1), axis=0)
    w.insert(0, "month", mi(vw))
    bm = be.copy()
    bm.insert(0, "year", [str(k) for k in be.index])
    meta = {"built": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "industries": len(names),
            "returns": [mi(vw)[0], mi(vw)[-1]], "monthly": [str(monthly.iloc[0, 0]), str(monthly.iloc[-1, 0])],
            "states": list(states.columns[1:]) if states is not None else []}
    L = ['"""Public inputs of the S17 WRDS job (written by tools/wrdsq/build_mon_s17_inputs.py; free data only)."""',
         "import json", "", "META = json.loads(%r)" % json.dumps(meta), "FF49 = json.loads(%r)" % json.dumps(sic),
         "IND_RET = %r" % blob(ret), "IND_W = %r" % blob(w), "IND_BEME = %r" % blob(bm),
         "MONTHLY = %r" % blob(monthly)]
    L.append("STATES = %r" % (blob(states) if states is not None else ""))
    return "\n".join(L) + "\n"


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        raise SystemExit(__doc__)
    txt = build(*a[:4])
    open(OUT, "w").write(txt)
    print("written", OUT, "%.0f kB" % (len(txt) / 1024))


if __name__ == "__main__":
    main()
