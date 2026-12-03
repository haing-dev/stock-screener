"""Mask the trend readings derived from the licensed MSCI file (gm/CHANGES.md "Site v4", item 5 addendum, note on the
public detail file): for the 14 stock markets of gm.panel.MSCI_NAME, months 2001-01 on, r1 / r3 / r12 in
gm/site_data/rules_detail.csv.gz become directions (+1 / -1 / 0) and the row is flagged vendor_return, as the export
does for other licensed cells. Positions, scores and every other field are unchanged. Idempotent.

python3 tools/gm_site_data/mask_msci.py
"""
import csv
import gzip
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from gm.panel import MSCI_NAME  # noqa: E402

PATH = os.path.join(ROOT, "gm", "site_data", "rules_detail.csv.gz")
FIRST = "2001-01"


def _dir(x):
    if x in ("", "+1", "-1", "0"):
        return x
    v = float(x)
    return "+1" if v > 0 else "-1" if v < 0 else "0"


def main():
    raw = gzip.open(PATH, "rt", encoding="utf-8", newline="").read()
    head = ""
    if raw.startswith("#"):
        head, raw = raw.split("\n", 1)
        head += "\n"
    rd = csv.DictReader(io.StringIO(raw))
    rows, n = list(rd), 0
    for r in rows:
        if r["market"] in MSCI_NAME and r["month"] >= FIRST and any(r[f] not in ("", "+1", "-1", "0") for f in ("r1", "r3", "r12")):
            for f in ("r1", "r3", "r12"):
                r[f] = _dir(r[f])
            fl = set(x for x in r["flags"].split("+") if x) | {"vendor_return"}
            r["flags"] = "+".join(sorted(fl))
            n += 1
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=rd.fieldnames, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    with gzip.GzipFile(PATH, "wb", mtime=0) as f:
        f.write((head + out.getvalue()).encode("utf-8"))
    print("masked %d rows" % n)


if __name__ == "__main__":
    main()
