"""gm_live: the monthly paper portfolio of the Global Macro Book (gm/CHANGES.md "Site v4 and the monthly paper portfolio",
item 5, registered 2026-12-03 at 031674e; TESTING_PROTOCOL 7.10). Paper research only.

python -m tools.gm_live.live OUT_DIR [--raw RAW_DIR] [--ledger PATH] [--ref-detail PATH] [--ref-series PATH]
                             [--today YYYY-MM-DD]
  RAW_DIR      the free downloads as the macro workflow lays them out (cache/macro/raw with research/ inside; default the
               repo's cache/macro/raw)
  --ledger     the previous ledger (default OUT_DIR/ledger.csv.gz when it exists; none = first run)
  --ref-detail the PC export the gate compares with (default gm/site_data/rules_detail.csv.gz)
  --ref-series the site series the gate compares with (default gm/site_data/series.csv, column book)

What it does, in order:
  1. builds the panel, the daily returns and the signals from the free downloads with the gm loaders unchanged
     (gm.panel.build, gm.daily.build, gm.signals econ_scores / carry_values / value_values: the three signals the
     A2-final book reads), then runs the A2-final book gm.config.A1_INCUMBENT (gm-2.0.4-candidate-x1) at k = 1
     (gm.execution.run_k1) with seal=None: a live run, not a design run. No vendor cell exists in the cloud (added = {}).
  2. forms the per-market rows in the rules_detail format for every month 1975-01 .. the decision month with the
     site export's own functions (tools/bbgq/lib/site_export3.py market_frame, long_rows, mk_line: positions x
     volatility by rule, scores and readings at 4 / 6 decimals, ranks k/n).
  3. GATE CONTINUITY (registered): for 2024-01..2026-09, every market-month printed in either the new rows or the PC
     export: |position x volatility| difference <= 0.002 for book, trend, carry, value and econ in EVERY cell, and the
     same sign in >= 98% of the cells non-zero in either (each of the five fields on its own); and the book's monthly
     net return 2011-01..2026-09 correlates >= 0.99 with series.csv book (all 189 months present). Values are compared
     as printed (4 decimals, the PC export's own form). FAIL -> status.md says FAIL and why, nothing else is written,
     exit 1.
  4. PASS -> ledger = the previous ledger's rows unchanged + the rows of each month after 2026-09 (up to the decision
     month) not yet in it (period 'live'); a month already in it whose newest block now differs beyond the same
     tolerance gets the new rows appended with period 'live-restated' (old rows never rewritten; the newest block of a
     month is the one that counts). Writes OUT_DIR/ledger.csv.gz (deterministic gzip, columns = rules_detail),
     OUT_DIR/status.md (plain words) and OUT_DIR/latest.json (the decision month's rows).

Decision month = the latest month t before the run's month whose month-end is covered by the daily data (the ^GSPC
dates reach the last weekday of t), with an S&P 500 return in t, a return in t for at least 90% of the markets that
had one in t - 1, and a non-zero book position at t.

Nothing here prints a 2011+ performance statistic other than the gate's correlation (the holdout is spent).
"""
import argparse
import contextlib
import csv
import datetime as dt
import gzip
import io
import hashlib
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LIB = os.path.join(REPO, "tools", "bbgq", "lib")
for p in (os.path.join(REPO, "tools", "bbgq"), LIB, REPO):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

VERSION = "gm_live-1.2.0"   # 1.1.0: the 14 MSCI-source stock markets reported, not gated (CHANGES item 5 addendum)
COLUMNS = ("month", "period", "market", "book", "trend", "carry", "value", "econ", "s_trend", "s_carry", "s_value",
           "s_econ", "r1", "r3", "r12", "carry_m", "carry_rank", "value_m", "value_rank", "infl", "trade", "monetary",
           "risk", "flags")                       # = tools/bbgq/site_rules_from_report.py COLUMNS (checked in the smoke)
POS_FIELDS = ("book", "trend", "carry", "value", "econ")
FIRST = "1975-01"
DESIGN_END = "2010-12"
HOLDOUT_END = "2026-09"
GATE_FIRST, GATE_LAST = "2024-01", "2026-09"
CORR_FIRST, CORR_LAST = "2011-01", "2026-09"
POS_TOL = 0.002
# item 5 addendum: 2001+ returns of these came from the licensed MSCI file on the PC (gm.panel MSCI_NAME); the cloud has
# the free ETF path instead, so their cells are printed and not gated
REPORTED_ONLY = frozenset(("eq_de_dax", "eq_gb_ftse", "eq_fr_cac", "eq_jp_nikkei", "eq_ca_tsx", "eq_au_asx", "eq_hk_hsi",
                           "eq_cn", "eq_kr_kospi", "eq_tw", "eq_in", "eq_br_ibov", "eq_mx_ipc", "eq_za"))
SIGN_MIN = 0.98
CORR_MIN = 0.99
COVER = 0.90
EPS = 1e-9                                       # printed 4-decimal values: a difference of exactly 0.0020 passes
TYPES = (("eq", "stock indexes"), ("bd", "bonds and notes"), ("fx", "currencies"), ("cm", "commodities"))


# =====================================================================================================================
# formats
# =====================================================================================================================
def period_of(m):
    m = str(m)
    if m <= DESIGN_END:
        return "design"
    if m <= HOLDOUT_END:
        return "holdout"
    return "live"


def type_of(market):
    for t, pre in (("eq", ("eq_",)), ("bd", ("bd_", "st_")), ("fx", ("fx_",)), ("cm", ("cm_",))):
        if market.startswith(pre):
            return t
    return ""


def _num(s):
    """A printed field -> float ('' = 0: no position printed)."""
    if s is None or s == "":
        return 0.0
    return float(s)


def read_csv_gz(path):
    """-> (header tuple, rows as lists of strings); '#' comment lines skipped."""
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        lines = [x for x in f.read().splitlines() if not x.startswith("#")]
    rd = list(csv.reader(lines))
    if not rd:
        return (), []
    return tuple(rd[0]), [list(r) for r in rd[1:]]


def write_csv_gz(path, rows):
    """Deterministic gzip (mtime 0, no file name), header = COLUMNS."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    w.writerows(rows)
    with open(path, "wb") as f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0, compresslevel=9) as g:
            g.write(buf.getvalue().encode("utf-8"))


# =====================================================================================================================
# the gate (pure functions on rows in the rules_detail format)
# =====================================================================================================================
def compare(ref_rows, new_rows, first, last, reported=False, every=False):
    """Positions x volatility by rule, months first..last, over every market-month printed in either set; the gated
    markets (all but REPORTED_ONLY), or with reported=True the REPORTED_ONLY markets (printed, never gating).
    -> dict: keys, only_ref, only_new, fields {field: {cells, nonzero, maxdiff, over, same_sign, share, ok}}, ok."""
    keep = (lambda m: True) if every else (lambda m: m in REPORTED_ONLY) if reported else (lambda m: m not in REPORTED_ONLY)
    A = {(r[0], r[2]): r for r in ref_rows if first <= r[0] <= last and keep(r[2])}
    Bn = {(r[0], r[2]): r for r in new_rows if first <= r[0] <= last and keep(r[2])}
    keys = sorted(set(A) | set(Bn))
    out = {"keys": len(keys), "only_ref": len(set(A) - set(Bn)), "only_new": len(set(Bn) - set(A)), "fields": {}}
    ok = len(keys) > 0
    for f in POS_FIELDS:
        i = COLUMNS.index(f)
        nz = over = same = 0
        mx = 0.0
        for k in keys:
            a = _num(A[k][i]) if k in A else 0.0
            b = _num(Bn[k][i]) if k in Bn else 0.0
            d = abs(a - b)
            mx = max(mx, d)
            over += d > POS_TOL + EPS
            if a != 0 or b != 0:
                nz += 1
                same += int(np.sign(a) == np.sign(b))
        share = float(same) / nz if nz else 1.0
        fok = over == 0 and share >= SIGN_MIN
        out["fields"][f] = {"cells": len(keys), "nonzero": nz, "maxdiff": mx, "over": over, "same_sign": same,
                            "share": share, "ok": fok}
        ok = ok and fok
    out["ok"] = ok
    return out


def read_series_book(path):
    s = pd.read_csv(path, dtype={"month": str})
    return pd.Series(pd.to_numeric(s["book"], errors="coerce").values, index=pd.PeriodIndex(s["month"], freq="M"))


def corr_gate(net, ref_book, first=CORR_FIRST, last=CORR_LAST):
    """The book's monthly net return (earning month) against series.csv book, first..last, every month present.
    -> dict months, missing, corr, ok."""
    idx = pd.period_range(first, last, freq="M")
    a = ref_book.reindex(idx)
    b = pd.Series(net).reindex(idx)
    miss = int(a.isna().sum() + b.isna().sum())
    c = float(np.corrcoef(a.values, b.values)[0, 1]) if miss == 0 and len(idx) > 2 else float("nan")
    return {"months": len(idx), "missing": miss, "corr": c, "ok": miss == 0 and c == c and c >= CORR_MIN}


def gate(ref_rows, new_rows, net, ref_book):
    pos = compare(ref_rows, new_rows, GATE_FIRST, GATE_LAST)
    rep_only = compare(ref_rows, new_rows, GATE_FIRST, GATE_LAST, reported=True)
    cg = corr_gate(net, ref_book)
    why = []
    if pos["keys"] == 0:
        why.append("no market-month to compare in %s..%s" % (GATE_FIRST, GATE_LAST))
    for f, v in pos["fields"].items():
        if v["over"]:
            why.append("%s: %d of %d market-months differ from the PC export by more than %.3f (largest %.4f)" % (
                f, v["over"], v["cells"], POS_TOL, v["maxdiff"]))
        if v["share"] < SIGN_MIN:
            why.append("%s: same sign in %.2f%% of %d non-zero market-months (needs %.0f%%)" % (
                f, 100 * v["share"], v["nonzero"], 100 * SIGN_MIN))
    if cg["missing"]:
        why.append("book return missing in %d of %d months %s..%s" % (cg["missing"], cg["months"], CORR_FIRST,
                                                                     CORR_LAST))
    elif not cg["ok"]:
        why.append("book return correlation %.4f < %.2f" % (cg["corr"], CORR_MIN))
    return {"pos": pos, "reported": rep_only, "corr": cg, "ok": pos["ok"] and cg["ok"], "why": why}


def gate_lines(g):
    L = ["positions x volatility %s..%s against the PC export: %d market-months (only in the export %d, only in this "
         "run %d)" % (GATE_FIRST, GATE_LAST, g["pos"]["keys"], g["pos"]["only_ref"], g["pos"]["only_new"])]
    for f, v in g["pos"]["fields"].items():
        L.append("  %-5s non-zero %4d | largest difference %.4f | over %.3f: %d | same sign %d (%.2f%%) | %s" % (
            f, v["nonzero"], v["maxdiff"], POS_TOL, v["over"], v["same_sign"], 100 * v["share"],
            "PASS" if v["ok"] else "FAIL"))
    r = g.get("reported")
    if r:
        L.append("reported only, not gated (the 14 stock markets on the licensed MSCI path in the PC export): %d market-months"
                 % r["keys"])
        for f, v in r["fields"].items():
            L.append("  %-5s non-zero %4d | largest difference %.4f | over %.3f: %d | same sign %.2f%%" % (
                f, v["nonzero"], v["maxdiff"], POS_TOL, v["over"], 100 * v["share"]))
    c = g["corr"]
    L.append("book monthly net return %s..%s vs series.csv book: months %d, missing %d, correlation %s (needs >= %.2f)"
             " | %s" % (CORR_FIRST, CORR_LAST, c["months"], c["missing"], "%.5f" % c["corr"] if c["corr"] == c["corr"]
                        else "n/a", CORR_MIN, "PASS" if c["ok"] else "FAIL"))
    L.append("GATE CONTINUITY: %s" % ("PASS" if g["ok"] else "FAIL"))
    return L


# =====================================================================================================================
# the ledger (append-only)
# =====================================================================================================================
def newest_blocks(rows):
    """{month: rows of the LAST contiguous block of that month} (a restatement is a later block)."""
    out, cur_m, cur = {}, None, []
    for r in rows:
        if r[0] != cur_m:
            if cur_m is not None:
                out[cur_m] = cur
            cur_m, cur = r[0], []
        cur.append(r)
    if cur_m is not None:
        out[cur_m] = cur
    return out


def ledger_update(old_rows, new_rows, decision_month):
    """-> (rows = old rows unchanged + appended rows, added months, restated months, months in the ledger after the
    decision month (not re-derived this run)). New rows are taken for months HOLDOUT_END < m <= decision_month."""
    dm = str(decision_month)
    by_m = {}
    for r in new_rows:
        if HOLDOUT_END < r[0] <= dm:
            by_m.setdefault(r[0], []).append(r)
    blocks = newest_blocks(old_rows)
    app, added, restated = [], [], []
    for m in sorted(by_m):
        rows = by_m[m]
        if m not in blocks:
            app += [[m, "live"] + list(r[2:]) for r in rows]
            added.append(m)
        elif not compare(blocks[m], rows, m, m, every=True)["ok"]:   # live months: every market counts
            app += [[m, "live-restated"] + list(r[2:]) for r in rows]
            restated.append(m)
    later = sorted(m for m in blocks if m > dm)
    return [list(r) for r in old_rows] + app, added, restated, later


# =====================================================================================================================
# the engine run (free data, live)
# =====================================================================================================================
def setup(raw_dir):
    import gm_engine as GE
    M = GE.setup(None)
    P, G, BBG = M["P"], M["G"], M["BBG"]
    P.RAW = os.path.abspath(raw_dir)
    P.RD = os.path.join(P.RAW, "research")
    BBG.PATH = os.path.join(P.RD, "bloomberg", "_free_data_reference_run_no_file_.xlsx")   # no vendor file is read
    BBG._CACHE.clear()
    G._SDMX.clear()
    G._PIT.clear()
    return M


def compute(M):
    """-> dict R, D, S, days, bk (run_k1 output), mf (site_export3.market_frame), cfg, config_problems."""
    import site_export3 as X3
    from gm import execution as EX
    P, G, DL, B, CF = M["P"], M["G"], M["DL"], M["B"], M["CF"]
    cfg = CF.A1_INCUMBENT
    with contextlib.redirect_stdout(io.StringIO()):       # gm prints full-sample counts: discarded
        R, _src, _flag, _rf = P.build()
        D = DL.build()
        gspc = DL.yahoo_daily("^GSPC")
        S = {"E": G.econ_scores(R), "C": G.carry_values(R), "V": G.value_values(R)}
        days = EX.nyse_days(seal=None, gspc=gspc)
        bk = EX.run_k1(R, cfg, D, S, days, seal=None)
        G._SDMX.clear()
        G._PIT.clear()
        th = X3.econ_readings(G.themes, R)
        mf = X3.market_frame(B, None, bk, R, cfg, D, S, {}, th)
    return {"R": R, "D": D, "S": S, "days": days, "bk": bk, "mf": mf, "cfg": cfg,
            "config_problems": X3.config_problems(cfg)}


def decision_month(R, days, pos, today):
    """See the module docstring. -> Period or None."""
    cur = pd.Period(pd.Timestamp(today), "M")
    days = pd.DatetimeIndex(days)
    if not len(days):
        return None
    last_day = days.max().normalize()
    for t in sorted(R.index, reverse=True):
        if t >= cur:
            continue
        me = t.to_timestamp(how="end").normalize()
        while me.dayofweek >= 5:
            me -= pd.Timedelta(days=1)
        if last_day < me:
            continue
        if t not in R.index or (t - 1) not in R.index or pd.isna(R.at[t, "eq_us_spx"]):
            continue
        base = R.loc[t - 1].notna()
        if base.sum() == 0 or R.loc[t, base].notna().sum() < COVER * base.sum():
            continue
        if t not in pos.index or not (pos.loc[t].fillna(0) != 0).any():
            continue
        return t
    return None


def rows_from_frame(mf, first, last):
    """The per-market rows in the rules_detail format (strings as the PC export prints them)."""
    import site_export3 as X3
    out = []
    for x in X3.long_rows(mf, first, last, period_of):
        p = X3.mk_line(*x).split(" | ")
        out.append([p[1], p[2], p[3]] + p[4:])
    return out


# =====================================================================================================================
# reports
# =====================================================================================================================
def holdings(rows):
    """Rows of one month -> {type: {markets, long, short, net, gross, rules {rule: net}}} (positions x volatility)."""
    out = {}
    for r in rows:
        t = type_of(r[2])
        h = out.setdefault(t, {"markets": 0, "long": 0, "short": 0, "net": 0.0, "gross": 0.0,
                               "rules": {f: 0.0 for f in POS_FIELDS[1:]}})
        b = _num(r[COLUMNS.index("book")])
        h["markets"] += 1
        h["long"] += b > 0
        h["short"] += b < 0
        h["net"] += b
        h["gross"] += abs(b)
        for f in POS_FIELDS[1:]:
            h["rules"][f] += _num(r[COLUMNS.index(f)])
    return out


def _pct(x, sign=True):
    v = round(100.0 * x, 2) + 0.0                       # no '-0.00%'
    return ("%+.2f%%" if sign else "%.2f%%") % v


def status_text(run_utc, ok, g, why, dm, added, restated, later, hold, stale, ledger_rows, extra=()):
    L = ["# Global Macro Book: monthly paper portfolio", "",
         "Run %s UTC by %s. Book: the A2-final book gm-2.0.4-candidate-x1 (rules frozen; positions set at a month-end, "
         "traded at the close of the next NYSE day). Free public data only. Paper research only, not investment "
         "advice." % (run_utc, VERSION), "",
         "## Result: %s" % ("PASS - new months recorded" if ok else "FAIL - nothing written"), ""]
    if not ok:
        L += ["Why:"] + ["- " + w for w in why] + ["",
              "Nothing was added to the ledger. The page keeps showing the latest decision on file.", ""]
    L += ["## Continuity check (this run against the frozen record, months the record already holds)", "", "```"]
    L += gate_lines(g) if g else ["not reached"]
    L += ["```", ""]
    if extra:
        L += list(extra) + [""]
    if ok:
        L += ["## Ledger", "",
              "- months added: %s" % (", ".join("%s (first recorded in this run)" % m for m in added) or "none"),
              "- months restated (new rows appended, old rows kept): %s" % (", ".join(restated) or "none"),
              "- ledger rows in total: %d" % len(ledger_rows)]
        if later:
            L.append("- months in the ledger after this run's decision month (not re-derived; data behind): %s" %
                     ", ".join(later))
        L.append("")
    if dm is not None and hold:
        L += ["## Latest decision: positions set at the end of %s" % dm, "",
              "Position x volatility = the share of capital at risk the book puts on a market (the book aims at 10% a "
              "year in all). Plus = long, minus = short.", "",
              "| Type of market | Markets with a position | Long | Short | Net | Gross | Trend | Carry | Value | Economic trend |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for t, lab in TYPES:
            h = hold.get(t)
            if not h:
                continue
            L.append("| %s | %d | %d | %d | %s | %s | %s | %s | %s | %s |" % (
                lab, h["markets"], h["long"], h["short"], _pct(h["net"]), _pct(h["gross"], False),
                _pct(h["rules"]["trend"]), _pct(h["rules"]["carry"]), _pct(h["rules"]["value"]),
                _pct(h["rules"]["econ"])))
        L.append("")
        if stale:
            L.append("Markets held without a return in %s (positions read from older data): %s" % (dm, ", ".join(stale)))
            L.append("")
    return "\n".join(L) + "\n"


# =====================================================================================================================
# main
# =====================================================================================================================
def run(args):
    os.makedirs(args.out, exist_ok=True)
    run_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    today = pd.Timestamp(args.today) if args.today else pd.Timestamp(dt.datetime.now(dt.timezone.utc).date())
    st_path = os.path.join(args.out, "status.md")
    led_in = args.ledger or os.path.join(args.out, "ledger.csv.gz")
    old_rows = []
    if os.path.exists(led_in):
        hdr, old_rows = read_csv_gz(led_in)
        if hdr != COLUMNS:
            raise ValueError("the previous ledger's columns are not the rules_detail columns")
    ref_hdr, ref_rows = read_csv_gz(args.ref_detail)
    if ref_hdr != COLUMNS:
        raise ValueError("the PC export's columns are not the registered rules_detail columns")
    ref_book = read_series_book(args.ref_series)

    M = setup(args.raw)
    run_ = compute(M)
    R, bk = run_["R"], run_["bk"]
    dm = decision_month(R, run_["days"], bk["pos"], today)
    print("%s | book %s | engine %s | data through %s | decision month %s | previous ledger rows %d" % (
        VERSION, run_["cfg"]["name"], M["CF"].ENGINE_VERSION, pd.DatetimeIndex(run_["days"]).max().date(), dm,
        len(old_rows)))
    last = str(max(dm, pd.Period(GATE_LAST, "M"))) if dm is not None else GATE_LAST
    new_rows = rows_from_frame(run_["mf"], FIRST, last)
    g = gate(ref_rows, new_rows, bk["net"], ref_book)
    why = list(g["why"])
    if run_["config_problems"]:
        why += ["code path: " + p for p in run_["config_problems"]]
    if dm is None:
        why.append("no complete decision month in the data")
    ok = g["ok"] and not run_["config_problems"] and dm is not None
    for x in gate_lines(g):
        print(x)
    if not ok:
        for w in why:
            print("FAIL: " + w)
        open(st_path, "w", encoding="utf-8").write(status_text(run_utc, False, g, why, None, [], [], [], {}, [], []))
        print("nothing written except status.md")
        return 1

    rows, added, restated, later = ledger_update(old_rows, new_rows, dm)
    out_led = os.path.join(args.out, "ledger.csv.gz")
    write_csv_gz(out_led, rows)
    hdr2, back = read_csv_gz(out_led)
    if hdr2 != COLUMNS or back[:len(old_rows)] != [list(r) for r in old_rows] or len(back) != len(rows):
        raise RuntimeError("append-only check failed after writing the ledger")
    latest = [r for r in new_rows if r[0] == str(dm)]
    hold = holdings(latest)
    held = [r[2] for r in latest if _num(r[COLUMNS.index("book")]) != 0]
    stale = sorted(k for k in held if k in R.columns and pd.isna(R.at[dm, k]))
    expected = pd.Period(today, "M") - 1
    behind = dm < expected
    digest = inputs_digest(args.raw)
    extra = ["Inputs: %d raw files, sha256 %s (the free downloads this month was decided from)." % digest]
    if behind:
        extra.insert(0, "DATA BEHIND: the latest complete month in the data is %s, but %s has ended; some data (often "
                        "the 3-month T-bill rate or month-end prices) is not out yet. The next run adds it." % (dm, expected))
        print("WARNING DATA BEHIND: decision month %s, expected %s" % (dm, expected))
    txt = status_text(run_utc, True, g, why, dm, added, restated, later, hold, stale, rows)
    open(st_path, "w", encoding="utf-8").write(txt.rstrip("\n") + "\n\n" + "\n".join(extra) + "\n")
    from gm import config as CF
    js = {"tool": VERSION, "run_utc": run_utc, "book": run_["cfg"]["name"], "config_hash": CF.cfg_hash(run_["cfg"]),
          "engine": CF.ENGINE_VERSION, "decision_month": str(dm), "period": period_of(dm),
          "timing": "positions set at the close of the last NYSE day of the decision month, traded at the close of "
                    "the first NYSE day of the next month and held through it",
          "units": "book / trend / carry / value / econ = position x volatility (fraction of capital at risk a year)",
          "gate": {"ok": True, "corr": g["corr"]["corr"],
                   "fields": {f: {k: v[k] for k in ("nonzero", "maxdiff", "over", "share")}
                              for f, v in g["pos"]["fields"].items()}},
          "added": added, "restated": restated, "stale_markets": stale, "data_behind": bool(behind),
          "inputs": {"files": digest[0], "sha256": digest[1]},
          "by_type": hold, "columns": list(COLUMNS), "markets": [dict(zip(COLUMNS, r)) for r in latest]}
    with open(os.path.join(args.out, "latest.json"), "w", encoding="utf-8") as f:
        json.dump(js, f, indent=1)
    print("PASS | decision month %s | months added %s | restated %s | ledger rows %d (previous %d) | markets held %d" % (
        dm, ",".join(added) or "none", ",".join(restated) or "none", len(rows), len(old_rows), len(held)))
    return 0


def inputs_digest(raw_dir):
    """(file count, sha256 over the sorted relative paths and contents) of the raw store the month was decided from."""
    h, n = hashlib.sha256(), 0
    for dp, _d, fs in sorted(os.walk(raw_dir)):
        for f in sorted(fs):
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, raw_dir).encode("utf-8") + b"\0")
            with open(p, "rb") as fh:
                h.update(fh.read())
            n += 1
    return n, h.hexdigest()


def parse_args(argv):
    ap = argparse.ArgumentParser(prog="python -m tools.gm_live.live")
    ap.add_argument("out")
    ap.add_argument("--raw", default=os.path.join(REPO, "cache", "macro", "raw"))
    ap.add_argument("--ledger", default=None)
    ap.add_argument("--ref-detail", default=os.path.join(REPO, "gm", "site_data", "rules_detail.csv.gz"))
    ap.add_argument("--ref-series", default=os.path.join(REPO, "gm", "site_data", "series.csv"))
    ap.add_argument("--today", default=None)
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run(args)
    except Exception as e:                                       # noqa: BLE001
        traceback.print_exc()
        os.makedirs(args.out, exist_ok=True)
        open(os.path.join(args.out, "status.md"), "w", encoding="utf-8").write(
            "# Global Macro Book: monthly paper portfolio\n\n## Result: ERROR - nothing written\n\n%s: %s\n\nThe page "
            "keeps showing the latest decision on file.\n" % (type(e).__name__, str(e)[:300]))
        return 2


if __name__ == "__main__":
    sys.exit(main())
