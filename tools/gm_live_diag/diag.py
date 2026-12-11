"""One-off, READ-ONLY diagnostic for a failed positions gate of the strategy record (tools/gm_live).

Why: run 48742124858 (2026-12-11, gm_live-2.3.0) ended "FAIL - nothing written": 18 of 1,551 market-months of the book
and of Trend differ from the PC export by more than 0.002, and the decision month fell back from 2026-11 to 2026-10,
while the runs of 2026-12-07 and 2026-12-09 passed on the same code path. The same code on the cached store matches
the PC export exactly (lead's check, 2026-12-11), so the freshly fetched free data differ. The gate prints totals only;
this prints which markets and months, and which input files end early.

It runs the engine part of the record (tools.gm_live.record.engine_lines, no risk line, no card rules) on the raw store
it is given, exactly as the record does, and writes NOTHING to any ledger. Printed: file facts (names, row counts,
dates), free public values (FRED rates, returns computed from free prices) and the PC export's rows as already
published in gm/site_data/rules_detail.csv.gz (vendor-derived cells are masked there and are not opened here).

    python -m tools.gm_live_diag.diag OUT_DIR --raw cache/macro/raw
"""
import argparse
import contextlib
import csv
import datetime as dt
import io
import os
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import pandas as pd  # noqa: E402

from tools.gm_live import live as L  # noqa: E402
from tools.gm_live import record as RC  # noqa: E402

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s, flush=True)


def section(title, fn):
    say("")
    say("## " + title)
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        say("SECTION FAILED: %s: %s" % (type(e).__name__, str(e)[:300]))
        say(traceback.format_exc().strip().splitlines()[-3:])


def fnum(s):
    """A printed cell -> float or None ('' and the masked '+1' / '-1' directions -> None)."""
    if s is None or s == "" or s in ("+1", "-1", "0"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def file_facts(path):
    """rows, first date, last date, last three values of a 'date,value' csv (None if unreadable)."""
    try:
        rows = [r for r in csv.reader(open(path, encoding="utf-8", errors="replace")) if len(r) >= 2]
        rows = [r for r in rows[1:] if r[0][:2] in ("19", "20")]
        if not rows:
            return {"rows": 0}
        return {"rows": len(rows), "first": rows[0][0][:10], "last": rows[-1][0][:10],
                "tail": ", ".join("%s=%s" % (r[0][:7], r[1][:8]) for r in rows[-3:])}
    except Exception as e:  # noqa: BLE001
        return {"error": "%s: %s" % (type(e).__name__, str(e)[:80])}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--raw", default=os.path.join(ROOT, "cache", "macro", "raw"))
    ap.add_argument("--today", default=None)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    today = pd.Timestamp(a.today) if a.today else pd.Timestamp(dt.datetime.now(dt.timezone.utc).date())
    cur = pd.Period(today, "M")
    say("# gm_live diagnostic (read-only; nothing recorded)")
    say("Run %s UTC | record code %s | today %s" % (dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                                                   RC.VERSION, today.date()))

    M = L.setup(a.raw)
    P = M["P"]
    box = {}

    def s_files():
        rd, raw = P.RD, P.RAW
        say("raw folder: %d files; research folder: %d files" % (
            len([f for f in os.listdir(raw) if os.path.isfile(os.path.join(raw, f))]),
            len([f for f in os.listdir(rd) if os.path.isfile(os.path.join(rd, f))]) if os.path.isdir(rd) else 0))
        ids = ["TB3MS", "IR3TIB01USM156N", "IR3TIB01EZM156N", "IR3TIB01DEM156N", "IR3TIB01GBM156N", "IR3TIB01JPM156N",
               "IRSTCI01JPM156N", "IR3TIB01CHM156N", "IRSTCI01CHM156N", "IR3TIB01AUM156N", "IR3TIB01NZM156N",
               "IR3TIB01CAM156N", "IR3TIB01SEM156N", "IR3TIB01NOM156N", "IR3TIB01MXM156N", "IRSTCI01BRM156N",
               "IR3TIB01KRM156N", "IR3TIB01ZAM156N", "FEDFUNDS", "GS10", "DGS10", "DGS2"]
        say("FRED-style files the rates read (research folder is read before the raw folder):")
        for sid in ids:
            for lab, d in (("research", rd), ("raw", raw)):
                p = os.path.join(d, sid + ".csv")
                if os.path.exists(p):
                    say("  %-18s %-8s %s" % (sid, lab, file_facts(p)))
        man = os.path.join(rd, "manifest.json")
        if os.path.exists(man):
            import json
            mj = json.load(open(man))
            ser = mj.get("series", {})
            bad = sorted(k for k, v in ser.items() if isinstance(v, dict) and not v.get("ok", True))
            say("research manifest: fetched %s; %d series; not ok (%d): %s" % (mj.get("fetched"), len(ser), len(bad),
                                                                              ", ".join(bad)))
        # monthly (Y_) and daily (D_) Yahoo files: where they end
        lastm = str(cur - 1)
        for pre, lab in (("Y_", "monthly"), ("D_", "daily")):
            names = sorted(f for f in os.listdir(rd) if f.startswith(pre) and f.endswith(".csv"))
            stale, n = [], 0
            for f in names:
                ff = file_facts(os.path.join(rd, f))
                n += 1
                if ff.get("rows", 0) == 0 or ff.get("last", "0")[:7] < lastm:
                    stale.append("%s(%s, %s rows)" % (f[:-4], ff.get("last", "none"), ff.get("rows", "?")))
            say("Yahoo %s files: %d; ending before %s (%d): %s" % (lab, n, lastm, len(stale), "; ".join(stale)))

    section("Input files", s_files)

    def s_rates():
        for cc in ("US", "EZ", "GB", "JP", "CH", "AU", "NZ", "CA", "SE", "NO", "MX", "BR", "KR", "ZA"):
            r = P.rate3m(cc)
            t = r.dropna()
            say("  rate3m(%s): last month with a value %s | last 5: %s" % (
                cc, t.index[-1] if len(t) else None, ", ".join("%s=%.2f" % (i, v) for i, v in t.tail(5).items())))
        for sid in ("TB3MS", "IR3TIB01USM156N"):
            t = P.F(sid).dropna()
            say("  F(%s): last %s | last 4: %s" % (sid, t.index[-1] if len(t) else None,
                                                  ", ".join("%s=%.2f" % (i, v) for i, v in t.tail(4).items())))

    section("Short rates as the panel reads them", s_rates)

    def s_engine():
        from gm import daily as DLm
        from gm import execution as EX
        gs = RC._quiet(DLm.yahoo_daily, "^GSPC")
        days0 = EX.nyse_days(seal=None, gspc=gs)
        fills_rows, fills = RC._quiet(RC.fill_plan, M["P"], M["DL"], days0)
        with contextlib.redirect_stdout(io.StringIO()):
            run_, rf, runs = RC.engine_lines(M, a.raw, fills, risk=False)
        box.update(run=run_, rf=rf, runs=runs)
        R, bk = run_["R"], run_["bk"]
        dm = L.decision_month(R, run_["days"], bk["pos"], today)
        say("data through %s | decision month %s | UK fallback from %s | fills %s" % (
            pd.DatetimeIndex(run_["days"]).max().date(), dm, run_["uk_fallback_from"],
            {k: [str(i) for i in v.index] for k, v in (fills or {}).items()}))
        for t in [cur - 3, cur - 2, cur - 1]:
            if t not in R.index or (t - 1) not in R.index:
                say("  %s: not in the panel" % t)
                continue
            base = R.loc[t - 1].notna()
            have = R.loc[t, base].notna()
            miss = sorted(have.index[~have.values])
            say("  %s: S&P excess return %s | markets with a return the month before %d, of them with a return this "
                "month %d (%.1f%%, needs %.0f%%) | cash %s | positions non-zero %d" % (
                    t, "present" if pd.notna(R.at[t, "eq_us_spx"]) else "MISSING", int(base.sum()), int(have.sum()),
                    100.0 * have.sum() / max(1, base.sum()), 100 * L.COVER,
                    "%.6f" % rf.get(t) if t in rf.index and pd.notna(rf.get(t)) else "MISSING",
                    int((bk["pos"].loc[t].fillna(0) != 0).sum()) if t in bk["pos"].index else -1))
            say("     without a return in %s (had one in %s): %s" % (t, t - 1, ", ".join(miss) or "none"))

    section("Engine run and the decision month", s_engine)

    def s_gate():
        run_ = box["run"]
        bk = run_["bk"]
        ref_hdr, ref_rows = L.read_csv_gz(os.path.join(ROOT, "gm", "site_data", "rules_detail.csv.gz"))
        ref_book = L.read_series_book(os.path.join(ROOT, "gm", "site_data", "series.csv"))
        new_rows = L.rows_from_frame(run_["mf"], L.FIRST, L.GATE_LAST)
        g = L.gate(ref_rows, new_rows, bk["net"], ref_book)
        for x in L.gate_lines(g):
            say(x)
        C = {c: i for i, c in enumerate(L.COLUMNS)}
        A = {(r[0], r[2]): r for r in ref_rows if r[2] not in L.REPORTED_ONLY}
        B = {(r[0], r[2]): r for r in new_rows if r[2] not in L.REPORTED_ONLY}
        box.update(A=A, B=B, C=C)
        bad_markets = {}
        for f in L.POS_FIELDS:
            cells = []
            for k in sorted(set(A) | set(B)):
                if not (L.GATE_FIRST <= k[0] <= L.GATE_LAST):
                    continue
                x = L._num(A[k][C[f]]) if k in A else 0.0
                y = L._num(B[k][C[f]]) if k in B else 0.0
                if abs(x - y) > L.POS_TOL + L.EPS:
                    cells.append((k[0], k[1], x, y))
            say("%s: %d cells over %.3f%s" % (f, len(cells), L.POS_TOL, ":" if cells else ""))
            for m, k, x, y in cells[:60]:
                say("    %s %-14s export %+.4f | this run %+.4f | diff %+.4f" % (m, k, x, y, y - x))
            if f == "trend":
                for m, k, x, y in cells:
                    bad_markets[k] = bad_markets.get(k, 0) + 1
        say("markets with Trend cells over the tolerance: %s" % (bad_markets or "none"))
        box["bad"] = bad_markets

    section("Positions gate, cell by cell (gated markets, 2024-01..2026-09)", s_gate)

    def s_returns():
        A, B, C = box["A"], box["B"], box["C"]
        markets = sorted({k[1] for k in B})
        summ = []
        for mk in markets:
            n = 0
            mx = (0.0, None)
            for (m, k), rb in B.items():
                if k != mk or (m, k) not in A or m < "2011-01":
                    continue
                x, y = fnum(A[(m, k)][C["r1"]]), fnum(rb[C["r1"]])
                if x is None or y is None:
                    continue
                d = abs(x - y)
                if d > 0.00055:
                    n += 1
                    if d > mx[0]:
                        mx = (d, m)
            if n:
                summ.append((mx[0], mk, n, mx[1]))
        summ.sort(reverse=True)
        say("1-month returns 2011-01..2026-09, this run against the export (cells with both printed; differences over "
            "0.0005): %d of %d gated markets differ" % (len(summ), len(markets)))
        for d, mk, n, m in summ[:30]:
            say("    %-14s months that differ %3d | largest %.4f in %s" % (mk, n, d, m))
        show = list(box.get("bad", {})) or [x[1] for x in summ[:3]]
        for mk in show[:6]:
            say("  %s, months from 2022-07 where a return or the Trend score differs (export | this run):" % mk)
            shown = 0
            for (m, k) in sorted(B):
                if k != mk or (m, k) not in A or m < "2022-07":
                    continue
                ra, rb = A[(m, k)], B[(m, k)]
                diffs = []
                for f, tol in (("r1", 0.00055), ("r3", 0.00055), ("r12", 0.00055), ("s_trend", 0.00055),
                               ("trend", 0.00055)):
                    x, y = fnum(ra[C[f]]), fnum(rb[C[f]])
                    if (x is None) != (y is None) or (x is not None and abs(x - y) > tol):
                        diffs.append("%s %s | %s" % (f, ra[C[f]] or "blank", rb[C[f]] or "blank"))
                if diffs and shown < 45:
                    shown += 1
                    say("    %s  %s" % (m, " ; ".join(diffs)))
            if not shown:
                say("    none")

    section("Where the returns differ from the export", s_returns)

    def s_gate_r():
        ref = RC.read_series(os.path.join(ROOT, "gm", "site_data", "series.csv"))
        runs = box["runs"]
        idx = pd.period_range(RC.R_FIRST, RC.R_LAST, freq="M")
        for ln in ("book", "base", "trend", "econ", "carry", "value"):
            x = pd.Series(runs[ln]["net"], dtype=float)
            if not isinstance(x.index, pd.PeriodIndex):
                x.index = pd.PeriodIndex(x.index, freq="M")
            x = x[~x.index.duplicated(keep="last")].reindex(idx)
            y = pd.to_numeric(ref[ln], errors="coerce").reindex(idx)
            d = (x - y).abs().sort_values(ascending=False)
            say("  %-5s largest monthly differences from series.csv: %s" % (
                ln, "; ".join("%s %+.4f vs %+.4f" % (i, x[i], y[i]) for i in d.index[:5])))

    section("Returns of the engine lines against series.csv (2011-01..2026-09)", s_gate_r)

    with open(os.path.join(a.out, "diag.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
