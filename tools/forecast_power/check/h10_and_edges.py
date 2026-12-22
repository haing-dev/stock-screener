"""Independent code check of part 4 (CHECK_PART4_CODE.md): reproducible demonstrations on INVENTED data.

D1  Fed H.10 series (DEXUSEU, DEXJPUS, DTWEXBGS) are published weekly: on a Saturday run their last observation is
    the previous Friday, 7-8 calendar days before o, so the 5-day value rule makes X(o) missing at every live origin.
    Shown: the frozen trend sign of C1_USD_DOWN / C2_EUR_UP / C2_YEN_UP is empty, the trend rate silently falls back
    to the usual rate, and C3_MOVE_EXTENDS can never choose a currency live although its past origins (the usual rate)
    do choose them.
D2  C1_LEADERS_DOWN: past origins start before a 252-day look-back window exists (4.7 "first day at which every input
    of the event and its look-backs exist").
D3  Truncation with a future row planted in EVERY file of both stores (all file classes), at 4 cut dates.

    python3 tools/forecast_power/check/h10_and_edges.py
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import forecasts_fixtures as FX  # noqa: E402
from macro.forecasts import baselines as BL, cycle as CY, data as D, events as E, resolve as RS  # noqa: E402

EV, _ = E.load()
EVS = {e["id"]: e for e in EV["events"]}
SM = D.series_map(EV)


def rows(p):
    return D.read_csv(p)


def main():
    tmp = tempfile.mkdtemp(prefix="h10_")
    mon, fc = FX.make(tmp, start=dt.date(1988, 1, 4), end=dt.date(2026, 12, 18))
    o = dt.date(2026, 12, 18)                                   # a Friday; the Saturday run's origin
    # D1: H.10 files end on the previous Friday (published the Monday before the run), as on monitor-data 2026-12-19
    for fn, store in (("DEXUSEU.csv", fc), ("DEXJPUS.csv", fc), ("DTWEXBGS.csv", mon)):
        p = os.path.join(store, fn)
        FX._w(p, [r for r in rows(p) if r[0] <= dt.date(2026, 12, 11)])
    ctx = RS.Ctx(D.Data(mon, fc, SM, cut=o))
    i0 = ctx.n - 1
    out = {}
    for eid in ("C1_USD_DOWN", "C2_EUR_UP", "C2_YEN_UP"):
        F = RS.freeze(ctx, EVS[eid], np.array([i0]))
        r = BL.rates(ctx, EVS[eid], F["trend_sign"][0])["4"]
        out[eid] = (F["trend_sign"][0], r["trend_sign"], r["fell_back"], r["trend_rate"] == r["usual_rate"], r["usual_n"])
        print("D1 %-12s frozen trend sign %s | sheet 'today' %s | fell back %s | trend rate = usual %s | usual n %d" % (
            (eid,) + out[eid]))
    q = [RS.MOVE_MARKETS[k] for k in range(len(RS.MOVE_MARKETS))
         if not np.isnan(ctx.at(RS.MOVE_MARKETS[k], np.arange(i0 - 126, i0 + 1))).any()]
    print("D1 C3_MOVE_EXTENDS: markets that can qualify at o:", q)
    pst = BL.past(ctx, EVS["C3_MOVE_EXTENDS"])
    F = RS.freeze(ctx, EVS["C3_MOVE_EXTENDS"], pst["4"]["I"])
    fxk = {RS.MOVE_MARKETS.index(x) for x in ("DEXUSEU", "DEXJPUS", "DTWEXBGS")}
    share = float(np.mean([k in fxk for k in F["mk"]]))
    print("D1 C3_MOVE_EXTENDS: share of past origins (usual rate) whose chosen market is a currency: %.3f" % share)
    d1 = all(np.isnan(v[0]) and v[1] is None and v[2] and v[3] for v in out.values()) and \
        not any(x in q for x in ("DEXUSEU", "DEXJPUS", "DTWEXBGS")) and share > 0
    print("D1 DEMONSTRATED" if d1 else "D1 not reproduced")

    # D2: leaders past origins before a 252-day window exists
    full = RS.Ctx(D.Data(mon, fc, SM))
    first = {nm: full.data.first_date(nm) for nm in RS.LEADERS}
    start_all = max(first.values())
    p2 = BL.past(full, EVS["C1_LEADERS_DOWN"])["4"]
    days = [full.days[i] for i in p2["I"]]
    k_start = full.days.index(start_all)
    early = sum(1 for d in days if d < full.days[k_start + 251])
    print("D2 leaders: last fund starts %s; past origins %d, of which %d before its 252-day window is full (first %s)" % (
        start_all, len(days), early, min(days)))

    # D3: plant a future row in every file of both stores; nothing at o may change
    ok_all = True
    for cut in (dt.date(1999, 3, 12), dt.date(2008, 10, 10), dt.date(2016, 6, 17), dt.date(2024, 2, 9)):
        oc = max(d for d in full.days if d <= cut)
        a = CY.prepare(mon, fc, oc, {"cycle": "t"})
        t2 = tempfile.mkdtemp()
        for src, dst in ((mon, "m"), (fc, "f")):
            os.makedirs(os.path.join(t2, dst))
            for fn in os.listdir(src):
                rr = rows(os.path.join(src, fn))
                # wild values after o in every file; monthly files get o's own month and the next one
                new = [(d, v * (7.0 if d > oc else 1.0)) for d, v in rr]
                new.append((oc + dt.timedelta(days=1), 1e6))
                new.append((dt.date(oc.year, oc.month, 1), -999.0) if fn in ("CPILFENS.csv", "UNRATE_FR.csv", "GS10.csv",
                                                                             "GS2.csv", "FEDFUNDS.csv", "TB3MS.csv")
                           and dt.date(oc.year, oc.month, 1) not in dict(rr) else (oc + dt.timedelta(days=2), 2e6))
                FX._w(os.path.join(t2, dst, fn), sorted(dict(new).items()))
        b = CY.prepare(os.path.join(t2, "m"), os.path.join(t2, "f"), oc, {"cycle": "t"})
        same = a["fp"] == b["fp"] and json.dumps(a["rates"], sort_keys=True) == json.dumps(b["rates"], sort_keys=True) \
            and all(json.dumps(CY.frozen_json(a["frozen"][k]), sort_keys=True) ==
                    json.dumps(CY.frozen_json(b["frozen"][k]), sort_keys=True) for k in a["frozen"])
        print("D3 cut %s: sheet, rates, frozen identical with future rows planted in all %d files: %s" % (
            oc, len(os.listdir(mon)) + len(os.listdir(fc)), same))
        ok_all &= same
        shutil.rmtree(t2)
    print("D3 PASS" if ok_all else "D3 FAIL")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
