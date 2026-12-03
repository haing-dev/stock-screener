"""Smoke test of the monthly paper portfolio (tools/gm_live/live.py; gm/CHANGES.md "Site v4 and the monthly paper
portfolio" item 5). Invented rows and series only; no engine run, no market data.

Checks:
  format      live.COLUMNS = the parser's rules_detail columns = site_export3's fields = the header of
              gm/site_data/rules_detail.csv.gz; a mk_line split gives one string per column; period labels
  gate        identical rows PASS; a planted difference of 0.0025 in one cell FAILS (0.0020 exactly passes); small sign
              flips in more than 2% of non-zero cells FAIL; a market-month only in one set counts with 0 on the other
              side; the correlation gate FAILS on a missing month and on a noisy series
  ledger      first run appends months after 2026-09 up to the decision month only ('live'); a re-run with the same
              rows appends nothing; a planted change beyond the tolerance appends a 'live-restated' block and leaves
              every earlier row untouched; the next run compares with the newest block; deterministic gzip round trip
  decision    the decision-month rule on a mock panel (month not over, daily data short, S&P missing, coverage < 90%)
python3 tests/gm_live_smoke.py      (also run from tests/run_tests.py)
"""
import gzip
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tools.gm_live import live as LV  # noqa: E402

MARKETS = ("eq_us_spx", "bd_us_10y", "fx_jpy", "cm_wti", "eq_de_dax")


def _msci_names():
    import importlib
    return importlib.import_module("gm.panel").MSCI_NAME.keys()


def _row(m, k, vals):
    r = [m, LV.period_of(m), k] + [""] * (len(LV.COLUMNS) - 3)
    for f, v in vals.items():
        r[LV.COLUMNS.index(f)] = "%.4f" % v
    return r


def _mock_rows(months, seed=1):
    rng = np.random.default_rng(seed)
    out = []
    for m in months:
        for k in MARKETS:
            v = {f: float(rng.normal(0, 0.01)) for f in LV.POS_FIELDS}
            v = {f: (0.0 if abs(x) < 1e-4 else x) for f, x in v.items()}
            v["value"] = 0.0 if k.startswith("cm_") else v["value"]
            out.append(_row(m, k, v))
    return out


def _set(rows, m, k, f, val):
    out = [list(r) for r in rows]
    for r in out:
        if r[0] == m and r[2] == k:
            r[LV.COLUMNS.index(f)] = "%.4f" % val
    return out


def _get(rows, m, k, f):
    for r in rows:
        if r[0] == m and r[2] == k:
            return float(r[LV.COLUMNS.index(f)] or 0)
    return None


def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_live_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _run(check, tmp):
    import site_export3 as X3
    import site_rules_from_report as SR
    # ---------------------------------------------------------------- format
    check("live: columns = the parser's rules_detail columns", tuple(LV.COLUMNS) == tuple(SR.COLUMNS))
    check("live: columns = site_export3 fields", tuple(LV.COLUMNS[3:]) == tuple(X3.FIELDS))
    pc = os.path.join(ROOT, "gm", "site_data", "rules_detail.csv.gz")
    if os.path.exists(pc):
        with gzip.open(pc, "rt", encoding="utf-8") as f:
            hdr = next(x for x in f.read(4000).splitlines() if not x.startswith("#"))
        check("live: columns = header of gm/site_data/rules_detail.csv.gz", hdr == ",".join(LV.COLUMNS))
    vals = {f: 0.0123 for f in X3.NUM4 + X3.NUM6}
    vals.update({"carry_rank": (2.0, 5.0, 0.0), "value_rank": (float("nan"), float("nan"), 0.0)})
    p = X3.mk_line(pd.Period("2026-10", "M"), "live", "fx_jpy", vals, set()).split(" | ")
    row = [p[1], p[2], p[3]] + p[4:]
    check("live: an mk_line gives one field per column", len(row) == len(LV.COLUMNS) and row[16] == "2/5", str(row[:5]))
    check("live: period labels", (LV.period_of("2010-12"), LV.period_of("2011-01"), LV.period_of("2026-09"),
                                  LV.period_of("2026-10")) == ("design", "holdout", "holdout", "live"))
    # ---------------------------------------------------------------- gate on positions
    months = [str(x) for x in pd.period_range("2023-11", "2026-12", freq="M")]
    ref = _mock_rows(months)
    g = LV.compare(ref, ref, LV.GATE_FIRST, LV.GATE_LAST)
    gated = [k for k in MARKETS if k not in LV.REPORTED_ONLY]
    check("gate: identical rows PASS", g["ok"] and g["keys"] == 33 * len(gated) and
          all(v["maxdiff"] == 0 for v in g["fields"].values()), str(g["keys"]))
    a = _get(ref, "2025-03", "bd_us_10y", "trend")
    bad = _set(ref, "2025-03", "bd_us_10y", "trend", a + 0.0025)
    g = LV.compare(ref, bad, LV.GATE_FIRST, LV.GATE_LAST)
    check("gate: a planted difference of 0.0025 in one cell FAILS", not g["ok"] and g["fields"]["trend"]["over"] == 1
          and g["fields"]["book"]["ok"], str(g["fields"]["trend"]))
    edge = _set(ref, "2025-03", "bd_us_10y", "trend", a + 0.0020)
    check("gate: a difference of exactly 0.0020 passes", LV.compare(ref, edge, LV.GATE_FIRST, LV.GATE_LAST)["ok"])
    out = _set(ref, "2023-12", "bd_us_10y", "trend", a + 0.05)
    out = _set(out, "2026-10", "bd_us_10y", "trend", a + 0.05)
    check("gate: differences outside 2024-01..2026-09 are not read", LV.compare(ref, out, LV.GATE_FIRST,
                                                                             LV.GATE_LAST)["ok"])
    ref2, flip = [list(r) for r in ref], [list(r) for r in ref]
    for m in ("2024-02", "2024-05", "2024-09", "2025-01", "2025-07"):      # 5 small flips: +0.0004 vs -0.0004
        ref2 = _set(ref2, m, "fx_jpy", "econ", 0.0004)
        flip = _set(flip, m, "fx_jpy", "econ", -0.0004)
    g = LV.compare(ref2, flip, LV.GATE_FIRST, LV.GATE_LAST)
    fe = g["fields"]["econ"]
    check("gate: 5 small sign flips of 165 cells (3%) FAIL on the 98% sign rule", not g["ok"] and fe["over"] == 0 and
          fe["share"] < 0.98, "share %.4f max %.4f" % (fe["share"], fe["maxdiff"]))
    one = [r for r in ref if not (r[0] == "2024-06" and r[2] == "cm_wti")]
    g = LV.compare(ref, one, LV.GATE_FIRST, LV.GATE_LAST)
    big = max(abs(_get(ref, "2024-06", "cm_wti", f)) for f in LV.POS_FIELDS)
    check("gate: a market-month only in the export counts against 0", g["only_ref"] == 1 and g["keys"] == 33 * len(gated) and
          (g["ok"] == (big <= 0.002)), "largest %.4f" % big)
    msci = _set(ref, "2025-03", "eq_de_dax", "trend", _get(ref, "2025-03", "eq_de_dax", "trend") + 0.01)
    gm_ = LV.compare(ref, msci, LV.GATE_FIRST, LV.GATE_LAST)
    gr_ = LV.compare(ref, msci, LV.GATE_FIRST, LV.GATE_LAST, reported=True)
    check("gate (addendum): a difference in one of the 14 MSCI-source stock markets is reported, not gated",
          gm_["ok"] and not gr_["ok"] and gr_["fields"]["trend"]["over"] == 1 and "eq_de_dax" in LV.REPORTED_ONLY and
          len(LV.REPORTED_ONLY) == 14 and LV.REPORTED_ONLY == frozenset(_msci_names()))
    # ---------------------------------------------------------------- gate on the book return
    idx = pd.period_range("2011-01", "2026-09", freq="M")
    rng = np.random.default_rng(7)
    b = pd.Series(rng.normal(0.005, 0.03, len(idx)), index=idx)
    c = LV.corr_gate(b, b)
    check("gate: correlation of identical series PASS", c["ok"] and c["months"] == 189 and abs(c["corr"] - 1) < 1e-12)
    c = LV.corr_gate(b.drop(idx[100]), b)
    check("gate: a missing month FAILS", not c["ok"] and c["missing"] == 1)
    c = LV.corr_gate(b + rng.normal(0, 0.01, len(idx)), b)
    check("gate: a noisy series (corr < 0.99) FAILS", not c["ok"] and c["corr"] < 0.99, "%.4f" % c["corr"])
    full = LV.gate(ref, ref, b, b)
    check("gate: both parts PASS -> PASS, no reason", full["ok"] and not full["why"])
    full = LV.gate(ref, bad, b, b)
    check("gate: a failing part -> FAIL with its reason", not full["ok"] and any("trend" in w for w in full["why"]))
    # ---------------------------------------------------------------- ledger (append-only)
    new = _mock_rows(months, seed=3)
    rows, added, restated, later = LV.ledger_update([], new, pd.Period("2026-11", "M"))
    check("ledger: first run adds the months after 2026-09 up to the decision month", added == ["2026-10", "2026-11"]
          and not restated and len(rows) == 2 * len(MARKETS) and all(r[1] == "live" for r in rows), str(added))
    p1 = os.path.join(tmp, "l1.csv.gz")
    LV.write_csv_gz(p1, rows)
    LV.write_csv_gz(os.path.join(tmp, "l1b.csv.gz"), rows)
    hdr, back = LV.read_csv_gz(p1)
    check("ledger: deterministic gzip, header = columns, round trip",
          open(p1, "rb").read() == open(os.path.join(tmp, "l1b.csv.gz"), "rb").read() and hdr == LV.COLUMNS and
          back == rows)
    rows2, added2, restated2, _l = LV.ledger_update(back, new, pd.Period("2026-11", "M"))
    check("ledger: a re-run with the same rows appends nothing", rows2 == back and not added2 and not restated2)
    rows3, added3, restated3, _l = LV.ledger_update(back, new, pd.Period("2026-12", "M"))
    check("ledger: a later decision month adds only the new month", added3 == ["2026-12"] and not restated3 and
          rows3[:len(back)] == back)
    v = _get(new, "2026-10", "eq_de_dax", "carry")
    chg = _set(new, "2026-10", "eq_de_dax", "carry", v + 0.003)
    rows4, added4, restated4, _l = LV.ledger_update(rows3, chg, pd.Period("2026-12", "M"))
    tail = rows4[len(rows3):]
    check("ledger: a change beyond the tolerance appends a 'live-restated' block, old rows untouched",
          restated4 == ["2026-10"] and not added4 and rows4[:len(rows3)] == rows3 and len(tail) == len(MARKETS) and
          all(r[0] == "2026-10" and r[1] == "live-restated" for r in tail), str(restated4))
    small = _set(new, "2026-11", "eq_de_dax", "carry", _get(new, "2026-11", "eq_de_dax", "carry") + 0.0015)
    rows5, _a, restated5, _l = LV.ledger_update(rows3, small, pd.Period("2026-12", "M"))
    check("ledger: a change within the tolerance (same sign) restates nothing", not restated5 and rows5 == rows3)
    rows6, _a, restated6, _l = LV.ledger_update(rows4, chg, pd.Period("2026-12", "M"))
    check("ledger: the next run compares with the newest block (no second restatement)", not restated6 and
          rows6 == rows4)
    rows7, _a, restated7, _l = LV.ledger_update(rows4, new, pd.Period("2026-12", "M"))
    check("ledger: going back to the first values restates again (appended)", restated7 == ["2026-10"] and
          rows7[:len(rows4)] == rows4)
    blk = LV.newest_blocks(rows4)
    check("ledger: newest block of a restated month is the restated one",
          all(r[1] == "live-restated" for r in blk["2026-10"]) and all(r[1] == "live" for r in blk["2026-11"]))
    _r, _a, _s, later8 = LV.ledger_update(rows3, new, pd.Period("2026-10", "M"))
    check("ledger: months after the decision month are reported, not re-derived", later8 == ["2026-11", "2026-12"] and
          _r == rows3)
    # ---------------------------------------------------------------- decision month
    grid = pd.period_range("2026-06", "2026-12", freq="M")
    R = pd.DataFrame(0.01, index=grid, columns=list(MARKETS) + ["bd_x%d" % i for i in range(15)])
    pos = pd.DataFrame(0.1, index=grid, columns=R.columns)
    days = pd.bdate_range("2026-06-01", "2026-12-03")
    check("decision: the month before the run's month", str(LV.decision_month(R, days, pos, "2026-12-03")) == "2026-11")
    check("decision: daily data short of the month's last weekday",
          str(LV.decision_month(R, pd.bdate_range("2026-06-01", "2026-11-27"), pos, "2026-12-03")) == "2026-10")
    R2 = R.copy()
    R2.loc[pd.Period("2026-11", "M"), "eq_us_spx"] = np.nan
    check("decision: no S&P return", str(LV.decision_month(R2, days, pos, "2026-12-03")) == "2026-10")
    R3 = R.copy()
    R3.loc[pd.Period("2026-11", "M"), R.columns[1:4]] = np.nan          # 3 of 20 missing: 85%
    R3.loc[pd.Period("2026-11", "M"), "eq_us_spx"] = 0.01
    check("decision: coverage below 90% of last month's markets", str(LV.decision_month(R3, days, pos,
                                                                                         "2026-12-03")) == "2026-10")
    hold = LV.holdings([_row("2026-10", "eq_us_spx", {"book": 0.01, "trend": 0.02, "econ": -0.01}),
                        _row("2026-10", "st_us_5y", {"book": -0.02, "carry": -0.02})])
    check("holdings: by type of market", hold["eq"]["long"] == 1 and hold["bd"]["short"] == 1 and
          abs(hold["bd"]["rules"]["carry"] + 0.02) < 1e-12 and abs(hold["eq"]["gross"] - 0.01) < 1e-12)


if __name__ == "__main__":
    fails = []

    def _check(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail else ""))
        if not cond:
            fails.append(name)
    run(_check)
    print("GM LIVE SMOKE OK" if not fails else "GM LIVE SMOKE FAILED: %d" % len(fails))
    sys.exit(1 if fails else 0)
