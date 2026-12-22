"""Independent code check of part 4 (CHECK_PART4_CODE.md): truncation of the sheet's BOARD block (4.4 item 2) on the
real monitor raw store, with a future row planted after o in every date,value CSV of the store (and the next month's
row in monthly files). Prints PASS / FAIL per cut date and counts only: no value, no outcome, no base rate.

    python3 tools/forecast_power/check/board_truncation.py RAW_DIR
"""
import csv
import datetime as dt
import hashlib
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)


def plant(path, o):
    """Append rows dated after o to a date,value CSV (if it is one). -> True if planted."""
    try:
        with open(path, newline="", encoding="utf-8") as f:
            r = list(csv.reader(f))
    except (UnicodeDecodeError, OSError):
        return False
    if len(r) < 3 or len(r[0]) < 2 or len(r[-1]) != len(r[0]):
        return False
    try:
        dt.date.fromisoformat(r[-1][0][:10])
        float(r[-1][1])
    except (ValueError, IndexError):
        return False
    extra = []
    for k in (1, 2, 3, 7, 20, 40):
        d = o + dt.timedelta(days=k)
        row = list(r[-1])
        row[0] = d.isoformat()
        row[1] = "123456.0"
        extra.append(row)
    nm = dt.date(o.year + (o.month == 12), o.month % 12 + 1, 1)
    row = list(r[-1])
    row[0] = nm.isoformat()
    row[1] = "-98765.0"
    extra.append(row)
    raw = open(path, "rb").read()
    with open(path, "a", newline="", encoding="utf-8") as f:
        if raw and not raw.endswith(b"\n"):
            f.write("\n")
        csv.writer(f, lineterminator="\n").writerows(extra)
    return True


def block(raw, o):
    from macro.monitor import board as B, registry as MR
    from macro.forecasts.sheet import board_block, canonical
    res = B.compute(raw, cut=str(o))
    b = board_block(res, o, MR.INDICATORS, MR.GROUP_IDS)
    return hashlib.sha256(canonical(b).encode()).hexdigest(), len(b["tiles"]), sorted({t["cls"] for t in b["tiles"]})


def main(raw):
    ok = True
    for o in (dt.date(2026, 11, 13), dt.date(2026, 6, 12), dt.date(2025, 9, 19)):
        a = block(raw, o)
        t = tempfile.mkdtemp(prefix="btr_")
        cp = os.path.join(t, "raw")
        shutil.copytree(raw, cp)
        n = sum(plant(os.path.join(dp, f), o) for dp, _d, fs in os.walk(cp) for f in fs if f.endswith(".csv"))
        b = block(cp, o)
        same = a[0] == b[0]
        ok &= same
        print("cut %s: %d tiles (classes %s), %d CSV files planted, board block identical: %s" % (o, a[1], a[2], n, same))
        shutil.rmtree(t)
    print("BOARD TRUNCATION %s" % ("PASS" if ok else "FAIL"))


if __name__ == "__main__":
    main(sys.argv[1])
