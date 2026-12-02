"""INVENTED monthly series in the shape of gm/site_data/series.csv (1975-01..2026-09 + optional live months), for the
site smoke test and local previews only. No real value: random numbers with a fixed seed."""
import csv
import math
import random

COLS = ("book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5", "spx", "cash")
STARTS = {"value": "1982-04", "carry": "1977-06", "c2r1": "1975-02", "c3r2": "1976-07", "c4r5": "1976-07"}


def months(a="1975-01", b="2026-09", live=0):
    out, y, m = [], int(a[:4]), int(a[5:7])
    while "%04d-%02d" % (y, m) <= b:
        out.append("%04d-%02d" % (y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    for _ in range(live):
        out.append("%04d-%02d" % (y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def write(path, live=0, seed=11, end="2026-09"):
    rnd = random.Random(seed)
    M = months("1975-01", end, live)
    rows = []
    for mo in M:
        per = "design" if mo <= "2010-12" else ("holdout" if mo <= end else "live")
        mkt = rnd.gauss(0.005, 0.044)
        edge = 0.011 if per == "design" else 0.003
        pods = {k: rnd.gauss(edge * f, 0.029) - 0.1 * mkt for k, f in (("trend", 1.0), ("carry", 0.8), ("econ", 0.5),
                                                                         ("value", 0.2))}
        book = 0.45 * pods["trend"] + 0.25 * pods["carry"] + 0.15 * pods["econ"] + 0.15 * pods["value"] + \
            rnd.gauss(0, 0.012)
        base = 0.9 * book + rnd.gauss(0, 0.006)
        cards = {"c2r1": rnd.gauss(0.001, 0.016), "c3r2": rnd.gauss(0.0015, 0.017),
                 "c4r1": (rnd.gauss(0.008, 0.02) if mo[5:7] in ("11", "12", "01") else 0.0),
                 "c4r5": rnd.gauss(0.001, 0.014)}
        cash = max(0.0, 0.004 + 0.003 * math.sin(int(mo[:4]) / 6.0))
        v = dict(pods, book=book, base=base, spx=mkt, cash=cash, **cards)
        for k, s in STARTS.items():
            if mo < s:
                v[k] = None
        rows.append([mo, per] + ["" if v[c] is None else "%.8f" % v[c] for c in COLS])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("month", "period") + COLS)
        w.writerows(rows)
    return path
