"""gm_live record: the strategy record of plan v1.1 step 1 (gm/CHANGES.md "Strategy record: live returns of the ten
lines, weekly estimate, health flags, two data entries, simple pages", registered 2026-12-06 in a7cbf2f BEFORE this
code). Paper research only. NOT switched on until the draft workflow tools/gm_live/gm_live.yml.draft replaces
.github/workflows/gm_live.yml after an independent check.

python -m tools.gm_live.record OUT_DIR [--raw RAW_DIR] [--ledger PATH] [--returns PATH] [--ref-detail PATH]
                               [--ref-series PATH] [--today YYYY-MM-DD] [--no-fill]

Everything tools/gm_live/live.py does (positions, GATE CONTINUITY, the append-only positions ledger ledger.csv.gz,
latest.json), unchanged, plus (entry items):
  1  the ten lines live (book, base, trend / carry / econ / value alone, the four watch-list card rules) + spx + cash
  3  GATE R per line against gm/site_data/series.csv, 2011-01..2026-09
  4  returns.csv (append-only; status "official" or "held, not verified" with the reason; restatements appended)
  7  D3 gap fill from the daily files, market-months from 2026-12 only (in-process; gm/ untouched)
  9  health flags -> status.md and health.json
  10 lines.json: per line, the latest decision's holdings (for the pages)
  addendum (gm/CHANGES.md risk candidate gm-3.0.0-risk, "ADDENDUM to the strategy-record entry: the eleventh line
  'risk'", items a-e): the line 'risk' = tools.gm_risk.risk.RISK_CANDIDATE at k = 1, seal=None, on the same inputs and
  data entries as the book line, the gm_risk wrappers installed only around that one run; GATE R against the deciding
  run's saved series (sha256 checked); rows of 2026-10..2026-12 have period "before the rules were written"; the first
  live earning month is 2027-01; no planning Sharpe, no health bands, no weekly estimate (--no-risk leaves it out; the
  ten lines are bit-identical either way, tested).
  risk2 (gm/CHANGES.md "risk version gm-3.1.0-risk2", item 9 under consequence 8e): the twelfth line 'risk2' =
  tools.gm_risk.risk2.RISK2 at k = 1, seal=None, on the same inputs and data entries as 'risk' (E1, the D2 fallback, D3,
  D4, D5; D6 as for 'risk' when switched on), run after 'risk' with the gm_risk wrappers installed only around it; GATE R
  against its deciding run's saved series (sha256 checked; item 3's thresholds); rows before 2027-01 "before the rules
  were written"; label B; no planning Sharpe, no health bands, no weekly estimate; 'risk' and 'risk2' are two tries at
  any live checkpoint (Holm over both). --no-risk2 leaves it out (tests only; the eleven lines are bit-identical either
  way, tested).
  D4 (gm/CHANGES.md data entry D4, registered 2026-12-11): with --store DIR (a checkout of branch gm-price-store) the
  78 Yahoo files are rebuilt from the store before anything is computed (tools/gm_live/store.py), the decision month is
  never an unsettled month, the positions gate is printed twice (fresh downloads alone = reported; rebuilt files =
  deciding), old beside new per symbol and per line, and the values to append go to OUT_DIR/d4_append.csv (the workflow
  appends and pushes the store BEFORE the ledgers). --dry-run (only with --store) computes and prints everything and
  writes no ledger, no returns file and no store file (the values it would store: OUT_DIR/d4_would_store.csv). Without
  --store every output is what gm_live-2.3.1 writes (gm_live-2.3.0 before the line 'risk2').
  D6 (gm/CHANGES.md data entry D6, registered 2026-12-22, NOT IN FORCE until its item 11 is done): with --d6 (needs
  --store and --d5) gm.panel.rate3m("GB") takes the Bank of England's 3-month OIS month-end value from month M on
  (tools/gm_live/d6.py), the three UK markets fall back per month, D5 gains series (g), the months to append to
  rates/boe_ois3m_GB.csv go to OUT_DIR/d6_append.csv (dry run: d6_would_store.csv) and health flag gb_rate comes from
  D6. A --d6 run without --dry-run refuses while SPLICE_M is unset (code check M3), and any --d6 run refuses when
  --d6-latest names a decision on or after SPLICE_M that no D6 run wrote (S5). Without --d6 every output is what the
  run without it writes (tests/gm_d6_smoke.py).
Exit 0 when the run finished (also when a gate failed: the returns are then recorded "held, not verified"), 2 on an
error. changes.json says what changed (the workflow pushes only what changed).
"""
import argparse
import contextlib
import csv
import datetime as dt
import hashlib
import io
import json
import math
import os
import sys
import traceback

from . import live as L

for _p in (os.path.join(L.REPO, "tools", "lseg"),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

VERSION = "gm_live-2.3.1"   # 2.3.1: the twelfth line 'risk2' (risk2 entry item 9); 2.3.0: the eleventh line 'risk' (risk candidate addendum); 2.2.0: D2 fallback (d35c35a item 4)
#                            the minor number names the data entry (2.4 D4, 2.5 D5, 2.6 D6: d6.D6_TOOL_RE reads it), so
#                            the line 'risk2' raises the last number of every tool string
D4_VERSION = "gm_live-2.4.2-d4"   # used ONLY with --store (data entry D4); without it every output carries VERSION
#                                  2.4.2: line 'risk2'; 2.4.1: a positions-gate FAIL records nothing (item 11 (b)); dry-run wording
D5_VERSION = "gm_live-2.5.3-d4"   # used ONLY with --d5 (data entry D5; ends in -d4: D4 item 8 reads the suffix); 2.5.3: line 'risk2'; 2.5.2: recheck R1; 2.5.1: check S1, M1
D6_VERSION = "gm_live-2.6.2-d4"   # 2.6.2: line 'risk2'; 2.6.1: code check M3 / S5 refusals; used ONLY with --d6 (data entry D6; needs --store and --d5; ends in -d4 as D5's)
D4_SUFFIX = "-d4"                  # every D4 tool string ends with it (rows written under D4, any version)
D4_REASON = "data entry D4"     # item 8: reason text of rows restated because of D4
LIVE_ENGINE = "gm-2.2.2-live (gm-2.2.1 + live data entries v1)"
LINES = ("book", "base", "trend", "carry", "econ", "value", "c2r1", "c3r2", "c4r1", "c4r5")
EXTRA = ("spx", "cash")
ALL = LINES + EXTRA
PODS = ("trend", "carry", "econ", "value")
CARD_COL = {"card 2 R1": "c2r1", "card 3 R2": "c3r2", "card 4 R1": "c4r1", "card 4 R5": "c4r5"}
NAMES = {"book": "Macro book", "base": "BASE book", "trend": "Trend", "carry": "Carry", "econ": "Economic trend",
         "value": "Value", "c2r1": "Not paid to hold (card 2 R1)", "c3r2": "Steepener (card 3 R2)",
         "c4r1": "Year-end window (card 4 R1)", "c4r5": "Disinflation steepener (card 4 R5)", "spx": "S&P 500",
         "cash": "Cash"}
LIVE_FIRST = "2026-10"                 # item 2: earned by the 2026-09 decision
R_FIRST, R_LAST = "2011-01", "2026-09"   # item 3
R_CORR = 0.99
R_NONZERO = 24
R_TOL = 0.0005
RESTATE_TOL = 0.00005                  # item 4
RET_COLS = ("month", "period", "line", "ret", "status", "reason", "run_utc", "tool")
FILL_FROM = "2026-12"                  # item 7 (D3)
MATCH_TOL, MATCH_MIN = 0.005, 0.95     # repairs2's registered match rule
STALE_DAYS = 7                         # item 9 (a)
BAND_N = 36                            # item 9 (b)
BOOT_N, BOOT_BLOCK, BOOT_SEED = 10000, 12, 20261101   # 7.14 item 1
OFFICIAL, HELD = "official", "held, not verified"
ENDED_INPUTS = {"TWEXMMTH.csv": "2019-12"}   # card input that ended by design (the rules switch to DTWEXBGS)
# the eleventh line (gm/CHANGES.md, risk candidate gm-3.0.0-risk, consequence 7b and its ADDENDUM, items a-e)
RISK = "risk"
RISK_LABEL = "shadow: lowered the 1975-2010 Sharpe by more than the 0.10 margin"
RISK_NOTE = "Rules written in December 2026 after seeing 1975-2026; these months are not a test."
RISK_REF = os.path.join(L.REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk_run",
                        "candidate_net_2011-01_2026-09.csv")
RISK_REF_SHA = "7582128610d1521850d8bdd344e95d4b5a2f1d92a1335450425d044238320bf4"
RISK_CFG_HASH = "ed349d7609"
RISK_LIVE_FIRST = "2027-01"            # addendum c: the first earning month that counts as live
RISK_BEFORE = "before the rules were written"
# the twelfth line (gm/CHANGES.md, "risk version gm-3.1.0-risk2", consequence 8e and item 9)
RISK2 = "risk2"
RISK2_LABEL = ("Shadow line. A second version of the risk rules, without the cost limit. On 1975-2010 it earned less "
               "per unit of risk than the main book, by more than the 0.10 we allow. We picked it in December 2026 "
               "after seeing how the first version and each of its three rules did on old data. Not tested.")   # 8e, label B
RISK2_NOTE = ("Rules written in December 2026 after seeing 1975-2026; these months are not a test. Leaving out the "
              "rule that cost the most on old data makes this history look better than it would have been.")  # item 9
RISK2_REF = os.path.join(L.REPO, "docs", "research", "global_macro", "review_2026-12-10", "risk2_run",
                         "risk2_net_2011-01_2026-09.csv")
RISK2_REF_SHA = "40d3bab146d39a4d38d9cba755b234d35387b17bc870704b7daecea9f29c0036"
RISK2_CFG_HASH = "3c0890a465"
RISK2_LIVE_FIRST = "2027-01"           # item 9: the first earning month that counts as live (entry on main 2026-12-21)
SHADOW = (RISK, RISK2)                 # the shadow lines, in this order (each optional in a run)
SHADOW_FIRST = {RISK: RISK_LIVE_FIRST, RISK2: RISK2_LIVE_FIRST}
SHADOW_REF = {RISK: (RISK_REF, RISK_REF_SHA), RISK2: (RISK2_REF, RISK2_REF_SHA)}
TWO_TRIES = ("'risk' and 'risk2' are two tries at any live checkpoint (Holm over both); neither is dropped, relabelled "
             "or hidden because of the other's results (risk2 entry items 8 (i) and 10).")


def _quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def P_(x):
    return pd.Period(x, "M")


# =====================================================================================================================
# item 7 (D3): gap fill from the daily files, market-months >= FILL_FROM only
# =====================================================================================================================
def month_complete(days, p):
    """The last NYSE day of month p if the trading days (the ^GSPC dates) reach the last weekday of p, else None."""
    days = pd.DatetimeIndex(days)
    if not len(days):
        return None
    me = p.to_timestamp(how="end").normalize()
    while me.dayofweek >= 5:
        me -= pd.Timedelta(days=1)
    if days.max().normalize() < me:
        return None
    inside = days[days.to_period("M") == p]
    return inside.max().normalize() if len(inside) else None


def fill_plan(P, DL, days, first=FILL_FROM):
    """-> (rows, fills): per commodity Yahoo symbol with a daily file, the match rate (|daily last close - monthly bar|
    <= 0.5% x |bar| over months with both), the months filled (>= first, after the monthly file's first bar, missing in
    gm.panel.Y, complete in the trading days, the daily file reaching that month's last NYSE day) and their values."""
    import repairs2 as R2
    rows, fills = [], {}
    f0 = P_(first)
    for k, sym, kind in R2.y_symbols(P):
        raw = DL.yahoo_daily(sym)
        raw = raw.dropna() if raw is not None else None
        if raw is None or not len(raw):
            continue
        raw.index = pd.DatetimeIndex(raw.index).normalize()
        d = raw.groupby(raw.index.to_period("M")).last()
        m = P.Y(sym)
        fb = m.first_valid_index()
        dd = d.reindex(m.index)
        both = m.notna() & dd.notna()
        n = int(both.sum())
        rate = float(((dd[both] - m[both]).abs() <= MATCH_TOL * m[both].abs()).mean()) if n else float("nan")
        ok = n > 0 and rate >= MATCH_MIN
        cand = []
        for p in m.index[m.isna()]:
            if p < f0 or fb is None or p <= fb:
                continue
            lastd = month_complete(days, p)
            if lastd is None or raw.index.max() < lastd or pd.isna(d.get(p)):
                continue
            inside = raw.index[raw.index.to_period("M") == p]
            near = pd.DatetimeIndex(days).normalize()
            near = near[(near.to_period("M") == p) & (near <= lastd)][-3:]
            if not len(inside) or inside.max() not in near:            # amendment A3: a close on one of the last 3 days
                continue
            cand.append(p)
        rows.append({"market": k, "symbol": sym, "kind": kind, "n_both": n, "rate": rate, "use": bool(ok),
                     "months": [str(p) for p in cand]})
        if ok and cand:
            fills[sym] = d.loc[cand].astype(float)
    return rows, fills


@contextlib.contextmanager
def filled(M, fills):
    """gm.panel.Y with the planned fills (repairs2.patched: module attribute swap, restored on exit)."""
    import repairs2 as R2
    with R2.patched(M, fills=fills or None):
        yield


# =====================================================================================================================
# item 1: the ten lines
# =====================================================================================================================
def card_files(raw_dir):
    """{name: bytes} of the 19 card input files (card_inputs.FILES names) found in the raw store."""
    import card_inputs as CIN
    out = {}
    for k in CIN.FILES:
        p = os.path.join(raw_dir, *k.split("/"))
        if os.path.exists(p):
            with open(p, "rb") as f:
                out[k] = f.read()
    return out


def card_inputs_live(files):
    """A card_inputs.Inputs object over the refreshed files, parsed without the 2010-12-31 drop, no lock check
    (entry item 1). Missing files parse as empty series."""
    import card_inputs as CIN
    import holdout as HO
    ci = object.__new__(CIN.Inputs)
    ci.lock_id = None
    ci._raw = {k: HO._parse_open(files.get(k, b"date,value\n")) for k in CIN.FILES if k.endswith(".csv")}
    ci._cache = {}
    return ci


def card_view(R, D, gspc, ci, days):
    """holdout._view (the holdout run's card view) on the live panel; for card 4 R1 the S&P's daily excess return is
    completed with its daily price return on days whose month has no panel return yet (item 8: estimates only)."""
    import holdout as HO
    v = _quiet(HO._view, R, D, gspc, ci, days)
    return v


def run_risk(R, D, S, days):
    """Addendum a: RISK_CANDIDATE at k = 1, seal=None, the gm_risk wrappers installed only around this one run."""
    from gm import config as CF
    from gm import execution as EX
    from tools.gm_risk import risk as RK
    if CF.cfg_hash(RK.RISK_CANDIDATE) != RISK_CFG_HASH:
        raise RuntimeError("RISK_CANDIDATE's config hash is %s, registered %s" % (CF.cfg_hash(RK.RISK_CANDIDATE),
                                                                               RISK_CFG_HASH))
    if RK.is_installed():
        raise RuntimeError("gm_risk wrappers installed before the risk run")
    with RK.installed():
        out = _quiet(EX.run_k1, R, RK.RISK_CANDIDATE, D, S, days, seal=None)
    if RK.is_installed():
        raise RuntimeError("gm_risk wrappers still installed after the risk run")
    return out


def run_risk2(R, D, S, days):
    """risk2 entry item 9: RISK2 at k = 1, seal=None, the gm_risk wrappers (risk.py's own) installed only around this
    one run; the config's definition (item 1) and hash (3c0890a465) checked first."""
    from gm import config as CF
    from gm import execution as EX
    from tools.gm_risk import risk as RK
    from tools.gm_risk import risk2 as RK2
    if CF.cfg_hash(RK2.RISK2) != RISK2_CFG_HASH:
        raise RuntimeError("RISK2's config hash is %s, registered %s" % (CF.cfg_hash(RK2.RISK2), RISK2_CFG_HASH))
    bad = RK2.check_definition()
    if bad:
        raise RuntimeError("RISK2 is not the registered definition: %s" % "; ".join(bad))
    if RK.is_installed():
        raise RuntimeError("gm_risk wrappers installed before the risk2 run")
    with RK.installed():
        out = _quiet(EX.run_k1, R, RK2.RISK2, D, S, days, seal=None)
    if RK.is_installed():
        raise RuntimeError("gm_risk wrappers still installed after the risk2 run")
    return out


def _shadow_runs(runs, R, D, S, days, risk, risk2):
    """The shadow lines, after the ten lines and in this order: 'risk', then 'risk2' (each with the wrappers only around
    its own run). risk2=None follows risk (a caller that leaves out 'risk' leaves out 'risk2' unless it asks for it)."""
    if risk:
        runs[RISK] = run_risk(R, D, S, days)
    if risk if risk2 is None else risk2:
        runs[RISK2] = run_risk2(R, D, S, days)


def engine_lines(M, raw_dir, fills=None, risk=True, d6=None, risk2=None):
    """The engine part of run_lines: live.compute (book) on the live data entries, BASE and the four pods alone, and,
    with risk=True, the line 'risk' run after them, then with risk2 (None = as risk) the line 'risk2', each with the
    gm_risk wrappers installed only around its own run. -> (run_, rf, runs).
    d6 (data entry D6, only with --d6): the state of tools.gm_live.d6.prepare; None = the code path before D6."""
    if d6 is not None:
        return engine_lines_d6(M, raw_dir, fills, risk, d6, risk2)
    from gm import execution as EX
    P, CF = M["P"], M["CF"]
    from . import rates as RT
    with filled(M, fills), RT.spliced(M, raw_dir) as spl:       # E1 (21872fd): euro 3-month rate from 2026-10
        m0 = RT.uk_stop_month(P)                                 # D2 fallback (d35c35a item 4)
        with RT.uk_fallback(M, m0):
            run_ = L.compute(M)
            _r, _s, _f, rf = _quiet(P.build)
    run_["rates_spliced"] = spl
    run_["uk_fallback_from"] = m0
    R, D, S, days = run_["R"], run_["D"], run_["S"], run_["days"]
    rf = pd.Series(rf, dtype=float)
    rf.index = pd.PeriodIndex(rf.index, freq="M")
    runs = {"book": run_["bk"]}
    with RT.uk_fallback(M, m0):
        runs["base"] = _quiet(EX.run_k1, R, CF.BASE, D, S, days, seal=None)
        for p in PODS:
            runs[p] = _quiet(EX.run_k1, R, run_["cfg"], D, S, days, seal=None, parts={"alone": [(p, "*", "*")]})
        _shadow_runs(runs, R, D, S, days, risk, risk2)
    return run_, rf, runs


def engine_lines_d6(M, raw_dir, fills, risk, d6, risk2=None):
    """Data entry D6 item 9: as engine_lines, with gm.panel.rate3m("GB") spliced from month M (item 9 (a)) and the
    third attempt's fallback applied per month (item 9 (e): the three UK markets hold no position at each decision month
    from 2026-10 at which the rate, as read here, has no value; a trailing gap = rates.uk_fallback from its first month)."""
    from gm import execution as EX
    from . import d6 as D6
    P, CF = M["P"], M["CF"]
    from . import rates as RT
    with filled(M, fills), RT.spliced(M, raw_dir) as spl, D6.spliced_gb(M, d6) as used:
        gaps = D6.uk_gaps(P)                                     # item 9 (e): as the live run reads the rate
        with D6.uk_fallback_months(M, gaps):
            run_ = L.compute(M)
            _r, _s, _f, rf = _quiet(P.build)
    run_["rates_spliced"] = spl
    run_["uk_fallback_from"] = gaps[0][0] if gaps else None
    run_["uk_gaps"] = list(gaps)
    run_["d6_used"] = list(used)
    R, D, S, days = run_["R"], run_["D"], run_["S"], run_["days"]
    rf = pd.Series(rf, dtype=float)
    rf.index = pd.PeriodIndex(rf.index, freq="M")
    runs = {"book": run_["bk"]}
    with D6.uk_fallback_months(M, gaps):
        runs["base"] = _quiet(EX.run_k1, R, CF.BASE, D, S, days, seal=None)
        for p in PODS:
            runs[p] = _quiet(EX.run_k1, R, run_["cfg"], D, S, days, seal=None, parts={"alone": [(p, "*", "*")]})
        _shadow_runs(runs, R, D, S, days, risk, risk2)
    return run_, rf, runs


def run_lines(M, raw_dir, fills=None, risk=True, d6=None, risk2=None):
    """-> dict: run (live.compute output), rf, lines {name: monthly Series}, runs {name: engine output or rule run},
    card (view, nets, held, rules), files (card input sha256). risk=True adds the eleventh line 'risk' (addendum a),
    risk2 (None = as risk) the twelfth line 'risk2' (risk2 entry item 9), both computed after the ten lines so they are
    unchanged. d6: data entry D6 (engine_lines)."""
    import holdout as HO
    import b2_batch as B2
    run_, rf, runs = engine_lines(M, raw_dir, fills, risk, risk2=risk2) if d6 is None else \
        engine_lines(M, raw_dir, fills, risk, d6, risk2=risk2)
    R, D, days = run_["R"], run_["D"], run_["days"]
    files = card_files(raw_dir)
    from gm import daily as DLm
    gspc = _quiet(DLm.yahoo_daily, "^GSPC")
    ci = card_inputs_live(files)
    view = card_view(R, D, gspc, ci, days)
    nets, held, rules = _quiet(HO.card_nets, view)
    lines = {k: runs[k]["net"] for k in ("book", "base") + PODS}
    cpos = {}
    for n, c in CARD_COL.items():
        lines[c] = nets[n]
        if n != "card 4 R1":
            cpos[c] = _quiet(B2.rule_run, rules[n], view)["pos"]
    lines["spx"] = R["eq_us_spx"]
    lines["cash"] = rf
    for k in SHADOW:
        if k in runs:
            lines[k] = runs[k]["net"]
    for k in list(lines):
        x = pd.Series(lines[k], dtype=float)
        if not isinstance(x.index, pd.PeriodIndex):
            x.index = pd.PeriodIndex(x.index, freq="M")
        lines[k] = x[~x.index.duplicated(keep="last")].sort_index()
    return {"run": run_, "rf": rf, "lines": lines, "runs": runs, "gspc": gspc,
            "card": {"view": view, "nets": nets, "held": held, "rules": rules, "pos": cpos},
            "files": {k: hashlib.sha256(v).hexdigest() for k, v in sorted(files.items())}}


# =====================================================================================================================
# item 3: GATE R
# =====================================================================================================================
def read_series(path):
    s = pd.read_csv(path, dtype={"month": str})
    s.index = pd.PeriodIndex(s["month"], freq="M")
    return s


def gate_r_line(new, ref, first=R_FIRST, last=R_LAST):
    """One line: new (this run) vs ref (series.csv column) over first..last. -> dict."""
    idx = pd.period_range(first, last, freq="M")
    a = pd.Series(ref, dtype=float).reindex(idx)
    b = pd.Series(new, dtype=float).reindex(idx)
    have = a.notna()
    miss = int((have & b.isna()).sum())
    nz = int((have & (a != 0)).sum())
    out = {"months": int(have.sum()), "missing": miss, "nonzero": nz, "corr": None, "maxdiff": None, "meandiff": None,
           "rule": "corr" if nz >= R_NONZERO else "tolerance", "ok": False}
    both = have & b.notna()
    if both.any():
        d = (a[both] - b[both]).abs()
        out["maxdiff"], out["meandiff"] = float(d.max()), float(d.mean())
    if miss or not have.any():
        return out
    if out["rule"] == "corr":
        x, y = a[have].values, b[have].values
        c = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else float("nan")
        out["corr"] = c
        out["ok"] = c == c and c >= R_CORR
    else:
        out["ok"] = out["maxdiff"] is not None and out["maxdiff"] <= R_TOL + 1e-12
    return out


def gate_r(lines, ref):
    return {k: gate_r_line(lines.get(k, pd.Series(dtype=float)), ref[k]) for k in ALL}


def read_risk_ref(path=RISK_REF, want=RISK_REF_SHA):
    """Addendum b: the deciding run's saved monthly net series 2011-01..2026-09 (sha256 checked). -> (Series or None,
    reason)."""
    if not os.path.exists(path):
        return None, "reference file missing"
    got = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if got != want:
        return None, "reference file sha256 %s differs from the registered %s" % (got[:12], want[:12])
    s = pd.read_csv(path, dtype={"month": str})
    out = pd.Series(s["net"].astype(float).values, index=pd.PeriodIndex(s["month"], freq="M"))
    return out, ""


def gate_r_risk(lines, path=RISK_REF, want=RISK_REF_SHA, line=RISK):
    """Addendum b: GATE R of the line 'risk' (item 3's thresholds) against the saved series. line=RISK2 with its own
    reference: the same gate for the line 'risk2' (risk2 entry item 9)."""
    ref, why = read_risk_ref(path, want)
    if ref is None:
        return {"months": 0, "missing": 0, "nonzero": 0, "corr": None, "maxdiff": None, "meandiff": None,
                "rule": "reference", "ok": False, "why": why}
    g = gate_r_line(lines.get(line, pd.Series(dtype=float)), ref)
    g["why"] = ""
    return g


def gate_r_risk2(lines, path=RISK2_REF, want=RISK2_REF_SHA):
    """risk2 entry item 9: GATE R of the line 'risk2', item 3 of the strategy-record entry, same thresholds, against the
    deciding run's saved series (189 months, sha256 checked; never re-made from other data)."""
    return gate_r_risk(lines, path, want, line=RISK2)


def shadow_here(d):
    """The shadow lines present in d (a dict keyed by line), in the order of SHADOW."""
    return tuple(k for k in SHADOW if k in d)


def gate_r_text(g):
    out = ["GATE R (returns continuity, %s..%s, each line against series.csv; corr >= %.2f when >= %d non-zero months, "
           "else every month within %.4f)" % (R_FIRST, R_LAST, R_CORR, R_NONZERO, R_TOL)]
    for k in ALL + shadow_here(g):
        v = g[k]
        if v.get("rule") == "reference":
            out.append("  %-5s %s | FAIL" % (k, v.get("why")))
            continue
        out.append("  %-5s months %3d | missing %d | non-zero %3d | %s | largest diff %s | mean diff %s | %s" % (
            k, v["months"], v["missing"], v["nonzero"],
            ("corr %.5f" % v["corr"]) if v["corr"] is not None and v["corr"] == v["corr"] else "rule %s" % v["rule"],
            "%.5f" % v["maxdiff"] if v["maxdiff"] is not None else "n/a",
            "%.5f" % v["meandiff"] if v["meandiff"] is not None else "n/a", "PASS" if v["ok"] else "FAIL"))
    return out


# =====================================================================================================================
# item 4: per-month checks and the returns ledger
# =====================================================================================================================
def first_days(days):
    from gm import execution as EX
    return EX.month_firsts(pd.DatetimeIndex(days))


def month_checks(name, t, res, gate_ok, pos_ok, gate_why="", d5_reason=""):
    """-> (value or None, status, reason) for line `name`, earning month t. d5_reason (data entry D5 item 6, only with
    --d5): a month-level reason added after the others, unless the holding-cut reason applies (item 6 (e))."""
    x = res["lines"][name].get(t, np.nan)
    val = None if x is None or x != x else float(x)
    why = []
    if name in EXTRA:
        return val, (OFFICIAL if val is not None else HELD), ("" if val is not None else "no value")
    if val is None:
        why.append("no value")
    if not gate_ok:
        why.append("this line failed the returns continuity check (GATE R)%s" % (": " + gate_why if gate_why else ""))
    if not pos_ok:
        why.append("the positions continuity check (GATE CONTINUITY) failed this run")
    held_wo = held_without_return(name, t, res)
    if held_wo:
        why.append("held without a return in %s: %s" % (t, ", ".join(held_wo)))
    fd = first_days(res["run"]["days"])
    if (t + 1) not in fd.index:
        why.append("holding cut at the month-end: the next month's first trading day is not in the data")
    elif d5_reason:
        why.append(d5_reason)
    return val, (HELD if why else OFFICIAL), "; ".join(why)


def held_without_return(name, t, res):
    """Markets the line held into month t (position decided at t-1 not zero) with no return in t."""
    if name == "c4r1":
        held = res["card"]["held"]["card 4 R1"]
        on = bool(held.get(t, False)) if hasattr(held, "get") else False
        r = res["run"]["R"]["eq_us_spx"].get(t, np.nan)
        return ["eq_us_spx"] if on and (r is None or r != r) else []
    if name in CARD_COL.values():
        pos = res["card"]["pos"].get(name)
        RE = res["card"]["view"]["R1"]
    else:
        pos = res["runs"][name]["pos"]
        RE = res["runs"][name].get("R_earn")
    if pos is None or RE is None or (t - 1) not in pos.index:
        return []
    p = pos.loc[t - 1].fillna(0)
    held = [k for k in p.index if p[k] != 0]
    if t not in RE.index:
        return sorted(held)
    return sorted(k for k in held if k not in RE.columns or pd.isna(RE.at[t, k]))


def fmt_ret(v):
    return "" if v is None else "%.8f" % v


def read_returns(path):
    if not path or not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        rd = list(csv.reader(f))
    if not rd:
        return []
    if tuple(rd[0]) != RET_COLS:
        raise ValueError("the previous returns.csv's columns are not the registered ones")
    return [list(r) for r in rd[1:] if r]


def write_returns(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(RET_COLS)
        w.writerows(rows)


def newest(rows):
    """{(month, line): newest row}."""
    out = {}
    for r in rows:
        out[(r[0], r[2])] = r
    return out


def differs(old, val, status, why=None):
    if old[4] != status:
        return True
    if status == HELD and why is not None and old[5] != why:      # amendment A2
        return True
    a = old[3]
    if (a == "") != (val is None):
        return True
    return val is not None and abs(float(a) - val) > RESTATE_TOL + 1e-12


def period_of(m, ln):
    """Addendum c: the line 'risk' before its first live month is "before the rules were written", never live; the
    same for the line 'risk2' before its own first live month (risk2 entry item 9)."""
    return RISK_BEFORE if ln in SHADOW_FIRST and m < SHADOW_FIRST[ln] else "live"


def returns_update(old, computed, run_utc, tool=VERSION):
    """computed: [(month, line, value, status, reason)] -> (rows = old unchanged + appended, added, restated)."""
    nw = newest(old)
    app, added, restated = [], [], []
    for m, ln, v, st, why in computed:
        key = (m, ln)
        per = period_of(m, ln)
        if key not in nw:
            app.append([m, per, ln, fmt_ret(v), st, why, run_utc, tool])
            added.append(key)
        elif differs(nw[key], v, st, why):
            app.append([m, per + "-restated", ln, fmt_ret(v), st, why, run_utc, tool])
            restated.append(key)
    return [list(r) for r in old] + app, added, restated


def live_months(dm):
    if dm is None or dm < P_(LIVE_FIRST):
        return []
    return list(pd.period_range(LIVE_FIRST, dm, freq="M"))


def unchanged_official(prev, val):
    """Amendment A1: the newest row is official and the value has not moved beyond the restatement tolerance."""
    if prev is None or prev[4] != OFFICIAL or (prev[3] == "") != (val is None):
        return False
    return val is None or abs(float(prev[3]) - val) <= RESTATE_TOL + 1e-12


def filled_by_month(fills_rows):
    """{month: ['market (symbol)', ...]} of the market-months data entry D3 filled."""
    out = {}
    for r in fills_rows or []:
        if r.get("use"):
            for m in r["months"]:
                out.setdefault(m, []).append("%s (%s)" % (r["market"], r["symbol"]))
    return out


def compute_returns(res, dm, gr, pos_ok, old_rows=(), fills_rows=(), d5=None):
    """Item 4 with amendment A1 (run-level checks decide only new or moved months) and A3 (filled market-months named).
    d5 (only with --d5): {(month, line): reason} of data entry D5; a month-level reason that A1's re-check drops like
    the gates (D5 item 6 (d))."""
    nw = newest(old_rows)
    fb = filled_by_month(fills_rows)
    out = []
    lines_here = ALL + shadow_here(res["lines"])
    for t in live_months(dm):
        for ln in lines_here:
            g = gr.get(ln, {"ok": True}) if ln not in SHADOW else \
                gr.get(ln, {"ok": False, "rule": "reference", "why": "no GATE R entry for this line"})   # check S6
            gw = ""
            if not g.get("ok", True) and g.get("rule") == "reference":
                gw = g.get("why", "")
            elif not g.get("ok", True):
                gw = "corr %.4f" % g["corr"] if g.get("corr") is not None and g["corr"] == g["corr"] else \
                    ("%d months missing" % g["missing"] if g.get("missing") else "largest difference %s" % (
                        "%.5f" % g["maxdiff"] if g.get("maxdiff") is not None else "n/a"))
            if d5 is None:
                v, st, why = month_checks(ln, t, res, g.get("ok", True), pos_ok, gw)
            else:
                v, st, why = month_checks(ln, t, res, g.get("ok", True), pos_ok, gw, d5.get((str(t), ln), ""))
            if unchanged_official(nw.get((str(t), ln)), v):
                v2, st2, why2 = month_checks(ln, t, res, True, True, "")
                v, st, why = v2, st2, why2
            note = ""
            if ln not in EXTRA and (str(t) in fb or str(t - 1) in fb):
                note = "filled from daily prices (D3): " + ", ".join(fb.get(str(t), []) + fb.get(str(t - 1), []))
            if note:
                why = (why + "; " + note) if why else note
            out.append((str(t), ln, v, st, why))
    return out


# =====================================================================================================================
# item 9: health flags
# =====================================================================================================================
def rolling_band_a(live, design, n=BAND_N):
    """7.10 item 5: live rolling n-month mean below the 10th percentile of the design-era rolling n-month means.
    -> dict (evaluated only with >= n live months)."""
    live = pd.Series(live, dtype=float).dropna()
    if len(live) < n:
        return {"state": "waiting", "live_months": int(len(live)), "need": n}
    d = pd.Series(design, dtype=float).dropna()
    ref = d.rolling(n).mean().dropna()
    lo = float(np.percentile(ref.values, 10)) if len(ref) else float("nan")
    cur = float(live.iloc[-n:].mean())
    return {"state": "on" if cur < lo else "off", "live_months": int(len(live)), "value": cur, "band": lo}


def boot_sharpe_p10(x, n=BAND_N, reps=BOOT_N, block=BOOT_BLOCK, seed=BOOT_SEED):
    """7.14 item 2: the 10th percentile of n-month Sharpes from the stationary block bootstrap of x (mean block
    `block`, `reps` resamples, seed) -- percentile of the drawn n-month paths."""
    x = np.asarray(pd.Series(x, dtype=float).dropna().values)
    rng = np.random.default_rng(seed)
    T, p = len(x), 1.0 / block
    out = np.empty(reps)
    for r in range(reps):
        idx = np.empty(n, dtype=int)
        i = rng.integers(T)
        for j in range(n):
            if j and rng.random() < p:
                i = rng.integers(T)
            elif j:
                i = (i + 1) % T
            idx[j] = i
        y = x[idx]
        sd = y.std(ddof=1)
        out[r] = y.mean() / sd * math.sqrt(12) if sd > 0 else 0.0
    return float(np.percentile(out, 10))


def rolling_band_b(live, holdout, n=BAND_N):
    live = pd.Series(live, dtype=float).dropna()
    if len(live) < n:
        return {"state": "waiting", "live_months": int(len(live)), "need": n}
    lo = boot_sharpe_p10(holdout, n)
    y = live.iloc[-n:]
    cur = float(y.mean() / y.std(ddof=1) * math.sqrt(12)) if y.std(ddof=1) > 0 else 0.0
    return {"state": "on" if cur < lo else "off", "live_months": int(len(live)), "value": cur, "band": lo}


def gate_r_flag(k, g):
    """Health flag of a line that failed GATE R: the shadow lines ('risk', 'risk2') against their deciding run's saved
    series, the ten lines against the frozen record."""
    if k in SHADOW:
        txt = ("This line's returns do not match the deciding run's saved series (returns check failed%s); its months "
               "are recorded as held, not verified." % (": " + g["why"] if g.get("why") else ""))
    else:
        txt = ("This line's returns no longer match the frozen record (returns check failed); its live months are "
               "recorded as held, not verified.")
    return {"id": "gate_r", "line": k, "level": "on", "text": txt}


def health(res, dm, today, ref, returns_rows, fills_rows, pos_gate_ok, gr):
    """-> dict: flags [{id, line ('all' or a line), level ('on' / 'info' / 'waiting'), text}], bands, checks."""
    import card_inputs as CIN
    P = res["run"]
    flags = []

    def add(fid, line, level, text):
        flags.append({"id": fid, "line": line, "level": level, "text": text})
    R, D, days = P["R"], P["D"], pd.DatetimeIndex(P["days"])
    today = pd.Timestamp(today).normalize()
    # (a) data
    expected = pd.Period(today, "M") - 1
    if dm is None:
        add("no_decision", "all", "on", "No complete month in the data.")
    elif dm < expected:
        add("behind", "all", "on", "Data behind: the latest complete month is %s, but %s has ended." % (dm, expected))
    lastd = days.max().normalize() if len(days) else None
    if lastd is None or (today - lastd).days > STALE_DAYS:
        add("daily_stale", "all", "on", "Daily prices end %s, more than %d days before this run." % (
            lastd.date() if lastd is not None else "never", STALE_DAYS))
    if dm is not None:
        bk = res["runs"]["book"]["pos"]
        if dm in bk.index:
            h = [k for k, v in bk.loc[dm].fillna(0).items() if v != 0]
            st = sorted(k for k in h if k in R.columns and pd.isna(R.at[dm, k]))
            if st:
                add("held_no_return", "all", "on", "Markets held without a return in %s: %s." % (dm, ", ".join(st)))
    if not pos_gate_ok:
        add("pos_gate", "all", "on", "The positions continuity check failed this run; no new decision was recorded.")
    for k, g in gr.items():
        if not g["ok"]:
            flags.append(gate_r_flag(k, g))
    Pm = res["P"]
    gb = Pm.F("IR3TIB01GBM156N").last_valid_index()
    fb = P.get("uk_fallback_from")
    if fb is not None and dm is not None and dm >= P_(fb):
        add("gb_rate", "all", "on", "UK 3-month rate: no registered replacement (D2, three attempts); registered "
                                    "fallback IN FORCE since the %s decision: fx_gbp, bd_gb_10y and st_gb_5y hold no "
                                    "position in any line (gm/CHANGES.md D2 third attempt, item 4)." % fb)
    elif gb is not None and dm is not None and dm > gb:
        add("gb_rate", "all", "on", "UK 3-month rate: the official series ended %s and is carried forward to %s. No "
                                    "registered replacement (D2, three attempts): from the %s decision fx_gbp, "
                                    "bd_gb_10y and st_gb_5y hold no position (registered fallback, gm/CHANGES.md D2 "
                                    "third attempt, item 4)." % (gb, gb + 12, fb or (gb + 13)))
    ez = Pm.F("IR3TIB01EZM156N").last_valid_index()
    de = Pm.F("IR3TIB01DEM156N").last_valid_index()
    from . import rates as RT
    ea_file = os.path.join(Pm.RD, RT.FILES["EZ"])
    ea = RT.read_monthly(ea_file) if os.path.exists(ea_file) else {}
    if RT.ADOPTED.get("EZ") and dm is not None and str(dm) in ea:
        add("ez_rate", "all", "info", "Euro 3-month rate from the OECD's euro-area series (data entry E1) from 2026-10; "
                                      "latest month %s." % max(ea))
    elif ez is not None and dm is not None and dm > ez:
        add("ez_rate", "all", "on", "Euro 3-month rate: the euro-area series ended %s; the German rate is used (latest "
                                    "month %s). fx_eur, st_de_2y and eq_eu_stoxx50 lose their return the month after the "
                                    "German series stops or lags two months; bd_de_10y carries it 12 months. The "
                                    "registered replacement check (D1) failed as written." % (ez, de))
    if dm is not None:
        lag = dict(CIN.LAG)
        stale = []
        for name in CIN.FILES:
            if not name.endswith(".csv"):
                continue
            sid = os.path.basename(name)[:-4].replace("_FR", "")
            s = res["card"]["view"]["ci"]._raw.get(name)
            last = s.index.max().to_period("M") if s is not None and len(s) else None
            need = dm - lag.get(sid, 0)
            if name in ENDED_INPUTS:
                continue
            if last is None or last < need:
                stale.append("%s (to %s)" % (name, last))
        if stale:
            add("card_inputs", "all", "on", "Card rule inputs older than their release lag allows: %s." % ", ".join(stale))
    used = [r for r in fills_rows if r["use"] and r["months"]]
    if used:
        add("gap_fill", "all", "info", "Filled from daily prices (data entry D3): %s." % "; ".join(
            "%s %s" % (r["symbol"], ",".join(r["months"])) for r in used))
    # (c) rule stop conditions (7.10 item 5) and standing notes (7.14 item 4)
    if dm is not None:
        w = Pm.F("WALCL")
        if dm in w.index and (dm - 12) in w.index and pd.notna(w[dm]) and pd.notna(w[dm - 12]):
            add("c2_walcl", "c2r1", "on" if w[dm] > w[dm - 12] else "off",
                "Review condition: the Fed's balance sheet is %s than a year earlier." % (
                    "larger" if w[dm] > w[dm - 12] else "not larger"))
        ff = Pm.F("FEDFUNDS")
        x = ff.loc[(ff.index > dm - 12) & (ff.index <= dm)].dropna()
        if len(x) == 12:
            rg = float(x.max() - x.min())
            add("c3_ffrange", "c3r2", "on" if rg < 0.5 else "off",
                "Review condition: the Fed funds rate moved %.2f points over 12 months (flag below 0.50)." % rg)
    for ln in ("c3r2", "c4r5"):
        add("falsifier", ln, "info", "Undecided: the rule's own falsifier held in testing, so it is watched, not trusted.")
    # (b) bands
    live_vals = {}
    for r in returns_rows:
        live_vals[(r[0], r[2])] = r
    bands = {}
    for ln in LINES:
        ser = {P_(m): float(r[3]) for (m, l2), r in live_vals.items() if l2 == ln and r[3] != ""}
        live = pd.Series(ser, dtype=float).sort_index()
        design = ref[ln].loc[ref["period"] == "design"]
        bands[ln] = {"A": rolling_band_a(live, design)}
        if ln == "book":
            bands[ln]["B"] = rolling_band_b(live, ref[ln].loc[ref["period"] == "holdout"])
        for key, b in bands[ln].items():
            if b["state"] == "on":
                add("band_" + key, ln, "on", "Live results below the registered band (%s)." % key)
    nlive = min((b["A"]["live_months"] for b in bands.values()), default=0)
    add("bands_wait", "all", "waiting", "Performance bands start after %d live months; %d so far." % (BAND_N, nlive))
    return {"flags": flags, "bands": bands}


def health_text(h):
    L_ = ["## Health flags", ""]
    for f in h["flags"]:
        L_.append("- [%s] %s: %s" % (f["level"], "all lines" if f["line"] == "all" else NAMES.get(f["line"], f["line"]),
                                     f["text"]))
    return L_ + [""]


# =====================================================================================================================
# item 10: holdings by line for the pages
# =====================================================================================================================
def lines_json(res, dm):
    """{line: {decision, held_in, markets: [[market, position x volatility]]}} from the engine runs; card rules: the
    markets and directions held (rule units x the held size; card 4 R1: in its window or not)."""
    import b2_batch as B2
    out = {}
    if dm is None:
        return out
    for ln in ("book", "base") + PODS:
        r = res["runs"][ln]
        pos, vol = r["pos"], r.get("vol")
        if dm not in pos.index:
            continue
        p = pos.loc[dm].fillna(0)
        v = vol.loc[dm] if vol is not None and dm in vol.index else None
        mk = []
        for k, x in p.items():
            if x == 0:
                continue
            pv = float(x * v[k]) if v is not None and k in v.index and pd.notna(v[k]) else None
            mk.append([k, round(pv, 6) if pv is not None else None, round(float(x), 6)])
        mk.sort(key=lambda a: -abs(a[1] if a[1] is not None else a[2]))
        out[ln] = {"decision": str(dm), "held_in": str(dm + 1), "markets": mk}
    for c, pos in res["card"]["pos"].items():
        if dm not in pos.index:
            continue
        p = pos.loc[dm].fillna(0)
        out[c] = {"decision": str(dm), "held_in": str(dm + 1),
                  "markets": [[k, None, round(float(x) * B2.HELD, 6)] for k, x in p.items() if x != 0]}
    h = res["card"]["held"]["card 4 R1"]
    on = bool(h.iloc[-1]) if len(h) else False
    out["c4r1"] = {"decision": str(dm), "held_in": str(dm + 1), "markets": [["eq_us_spx", None, None]] if on else [],
                   "window_on_latest_month": str(h.index[-1]) if len(h) else None, "on": on}
    return out


def write_lines(out_dir, pos_ok, prev=None, make=None):
    """Amendment A5: lines.json only from a run whose positions gate passed; otherwise the previous file (prev, or the
    one already in out_dir) is carried through unchanged. -> 'written' / 'carried' / 'none'."""
    lj = os.path.join(out_dir, "lines.json")
    if pos_ok:
        with open(lj, "w", encoding="utf-8") as f:
            json.dump(make(), f, indent=1)
        return "written"
    prev = prev or lj
    if os.path.exists(prev):
        if os.path.abspath(prev) != os.path.abspath(lj):
            with open(prev, encoding="utf-8") as f, open(lj, "w", encoding="utf-8") as g_:
                g_.write(f.read())
        return "carried"
    return "none"


# =====================================================================================================================
# main
# =====================================================================================================================
def status_text(run_utc, pos_txt, gr, rr, added, restated, fills_rows, compare_line, hl, dm, files, tool=VERSION,
                d4_lines=()):
    out = ["# Global Macro Book: strategy record", "",
           "Run %s UTC by %s (%s). Free public data only. Paper research only, not investment advice." % (
               run_utc, tool, LIVE_ENGINE), ""]
    pl = pos_txt.rstrip("\n").split("\n")
    k0 = next((i for i, x in enumerate(pl) if x.startswith("## Result")), 0)
    out += pl[k0:] + [""]
    out += ["## Returns of the ten lines (returns.csv)", "", "```"] + gate_r_text(gr) + ["```", ""]
    if dm is not None and dm >= P_(LIVE_FIRST):
        out += ["Earning months %s..%s. Rows added %d, restated %d. Ledger rows %d." % (
            LIVE_FIRST, dm, len(added), len(restated), len(rr)), ""]
        last = {}
        for r in rr:
            last[(r[0], r[2])] = r
        ms = sorted({m for m, _ in last})
        if ms:
            out += ["| Month | " + " | ".join(NAMES[k] for k in ALL) + " |", "|---" * (len(ALL) + 1) + "|"]
            for m in ms[-6:]:
                cells = []
                for k in ALL:
                    r = last.get((m, k))
                    if r is None:
                        cells.append("")
                    else:
                        cells.append(("%+.2f%%" % (100 * float(r[3])) if r[3] != "" else "n/a") +
                                     ("" if r[4] == OFFICIAL else " (held)"))
                out.append("| %s | %s |" % (m, " | ".join(cells)))
            out.append("")
            held = [r for (m, k), r in last.items() if r[4] != OFFICIAL]
            if held:
                out += ["Held, not verified (newest row of each):"] + ["- %s %s: %s" % (r[0], r[2], r[5]) for r in
                                                                       sorted(held)] + [""]
    nw_rr = {(r_[0], r_[2]): r_ for r_ in rr}
    for ln, head, note in ((RISK, "## The eleventh line '%s' (%s)" % (RISK, RISK_LABEL), [RISK_NOTE]),
                           (RISK2, "## The twelfth line '%s'" % RISK2, [RISK2_LABEL, RISK2_NOTE, TWO_TRIES])):
        rk = sorted(((m, r) for (m, k), r in nw_rr.items() if k == ln))
        if rk:
            out += [head, ""] + sum(([x, ""] for x in note), []) + [
                "- %s (%s): %s, %s%s" % (m, r[1], ("%+.2f%%" % (100 * float(r[3]))) if r[3] != "" else "n/a", r[4],
                                        (" - " + r[5]) if r[5] else "") for m, r in rk[-6:]] + [""]
    out += ["## Data entry D3 (gap fill from daily prices, months from %s)" % FILL_FROM, ""]
    used = [r for r in fills_rows if r["months"]]
    out += (["- %s %s: match %.1f%% over %d months -> %s %s" % (
        r["market"], r["symbol"], 100 * r["rate"] if r["rate"] == r["rate"] else float("nan"), r["n_both"],
        "filled" if r["use"] else "not filled (match below 95%)", ",".join(r["months"])) for r in used] or
            ["- no month to fill"]) + [""]
    if compare_line:
        out += [compare_line, ""]
    if d4_lines:
        out += list(d4_lines) + [""]
    out += health_text(hl)
    out += ["Card inputs (sha256 of the files read): " + ", ".join("%s %s" % (k, v[:12]) for k, v in files.items()), ""]
    return "\n".join(out) + "\n"


# =====================================================================================================================
# data entry D4 (with --store only)
# =====================================================================================================================
@contextlib.contextmanager
def fresh_y(M, fresh_dir, names):
    """gm.panel.Y reading the fresh downloads of the 78 files (moved out of the raw folder by the rebuild), exactly as
    gm.panel.Y reads a raw folder (research/ first): the method before D4, for the reported gate and old beside new.
    Module attribute swap, restored on exit (no gm file is edited)."""
    P = M["P"]
    oy = P.Y
    from . import store as ST

    def y(sym, _o=oy):
        n = ST.fname(sym)
        if n in names:
            p = os.path.join(fresh_dir, "research", n)
            return P._csv(p if os.path.exists(p) else os.path.join(fresh_dir, n), yahoo=True)
        return _o(sym)
    P.Y = y
    try:
        yield
    finally:
        P.Y = oy


def d4_prepare(args, days, today):
    """Item 4 / 10 / 12: read and check the store (ERROR before anything is computed if it fails), move the fresh files
    out and write the rebuilt files. -> dict."""
    from . import store as ST
    st = ST.load(args.store)
    commit, man = ST.head_of(args.store), ST.manifest_sha(args.store)
    fresh_dir = args.fresh_dir or os.path.join(args.out, "d4_fresh")
    rb = ST.rebuild(args.raw, args.store, fresh_dir, days, st)
    print("D4 price store: commit read %s | manifest sha256 %s | %d files rebuilt from the store (months up to %s from "
          "the store only)" % (commit, man, len(rb["files"]), ST.HIST_END))
    return {"store": st, "rb": rb, "commit": commit, "manifest": man, "fresh_dir": fresh_dir, "too_fresh": None}


def d4_old_method(M, raw, fresh_dir, risk, d6=None, risk2=None):
    """Item 7: the method before D4 (fresh downloads alone, D3 as registered) on the same run's other inputs."""
    from . import store as ST
    from gm import daily as DLm
    from gm import execution as EX
    with fresh_y(M, fresh_dir, set(ST.scope_names())):
        gs = _quiet(DLm.yahoo_daily, "^GSPC")
        days0 = EX.nyse_days(seal=None, gspc=gs)
        fr, fl = _quiet(fill_plan, M["P"], M["DL"], days0)
        res = run_lines(M, raw, fl, risk=risk, risk2=risk2) if d6 is None else \
            run_lines(M, raw, fl, risk=risk, d6=d6, risk2=risk2)
    return res, fr


def d4_reasons(comp, old_ret, res_old, tool):
    """Item 8: rows restated because of D4 carry the reason text 'data entry D4' -- a row whose newest recorded row was
    written before D4 and whose value under D4 differs from the value under the method before D4. A held row whose
    newest row already carries the text keeps it while nothing else moves (no restatement by the text alone)."""
    nw = newest(old_ret)
    out = []
    for m, ln, v, st, why in comp:
        prev = nw.get((m, ln))
        if prev is not None:
            d4_row = prev[7].endswith(D4_SUFFIX)
            mark = (why + "; " + D4_REASON) if why else D4_REASON
            if not d4_row and differs(prev, v, st, why):
                x = res_old["lines"].get(ln, pd.Series(dtype=float)).get(P_(m), np.nan)
                ov = None if x is None or x != x else float(x)
                moved = (ov is None) != (v is None) or (ov is not None and abs(ov - v) > RESTATE_TOL + 1e-12)
                if moved:
                    why = mark
            elif d4_row and st == HELD and prev[5] == mark and not differs(prev, v, st, mark):
                why = mark
        out.append((m, ln, v, st, why))
    return out


def d4_months(d4):
    """Item 7: 2026-10, 2026-11 and every later month in which a kind F price came from the daily close because the bar
    was missing (and the month after it, whose return also rests on that price)."""
    ms = {P_("2026-10"), P_("2026-11")}
    for c in d4["rb"]["files"].values():
        for m in c["info"].get("daily_for_missing_bar", []):
            ms |= {P_(m), P_(m) + 1}
    return sorted(ms)


def d4_line_table(res, res_old, months):
    out = ["Old beside new, per line (earning month: method before D4 = fresh downloads alone with D3 as registered / "
           "D4 = rebuilt files):"]
    for t in months:
        parts = []
        for ln in ALL + shadow_here(res["lines"]):
            a = res_old["lines"].get(ln, pd.Series(dtype=float)).get(t, np.nan)
            b = res["lines"].get(ln, pd.Series(dtype=float)).get(t, np.nan)
            parts.append("%s %s / %s" % (ln, "%+.4f%%" % (100 * a) if a == a else "n/a",
                                         "%+.4f%%" % (100 * b) if b == b else "n/a"))
        out.append("  %s: %s" % (t, "; ".join(parts)))
    return out


def d5_evaluate(M, res, dm, today, d6=None):
    """Data entry D5 items 1-6: the series (scope checked against item 1's counts: a table that changed stops the run),
    their states for every live month, and the reason per (month, line). -> dict. d6 (only with --d6): data entry D6
    item 9 (f) adds series (g), the Bank's daily OIS workbook with the store, for earning months t with t - 1 >= M."""
    from . import sources as SRC
    sl = SRC.series_list(M["P"], M["DL"])
    bad = SRC.check_scope(sl)
    if bad:
        raise RuntimeError("D5: the daily series the engine reads differ from data entry D5 item 1: %s" % "; ".join(bad))
    if d6 is not None:
        from . import d6 as D6
        if any(s.group == "boe" for s in sl):
            raise RuntimeError("D5: a series of group 'boe' is already in the list before D6 item 9 (f) adds (g)")
        sl = sl + [D6.d5_series(d6)]
    ev = SRC.evaluate(sl, res["run"]["days"], today, live_months(dm))
    lines5 = [ln for ln in ALL + shadow_here(res["lines"]) if ln not in EXTRA]
    return {"ev": ev, "map": SRC.line_reasons(res, ev, lines5), "series": sl}


def d5_report(d5, comp):
    """D5 item 9: the table and, per line and live month, the status without and with D5."""
    from . import sources as SRC
    w = {(m, ln): st for m, ln, _v, st, _w in d5["without"]}
    on = [(m, ln, w.get((m, ln), ""), st) for m, ln, _v, st, _w in comp if ln not in EXTRA]
    return SRC.report_lines(d5["ev"], on) + ["D5 reasons this run: %d (month, line) pairs" % len(d5["map"])] + [
        "  %s %s: %s" % (m, ln, r) for (m, ln), r in sorted(d5["map"].items())]


DRY_WORDS = (("## Result: PASS - new months recorded", "## Result: PASS - new months would be recorded (DRY RUN: nothing was "
                                                             "recorded)"),
             ("- months added: ", "- months that would be added: "),
             (" (first recorded in this run)", " (would be recorded for the first time)"),
             ("- months restated (new rows appended, old rows kept): ", "- months that would be restated (new rows would be "
                                                                         "appended, old rows kept): "),
             ("- ledger rows in total: ", "- ledger rows in total if recorded: "),
             (". Ledger rows ", ". Ledger rows if recorded "),
             ("Nothing was added to the ledger.", "Nothing would be added to the ledger."),
             ("no new decision was recorded", "no new decision would be recorded"),
             ("are recorded as held, not verified", "would be recorded as held, not verified"))


def dry_wording(txt):
    """D4 --dry-run: the status says what WOULD be recorded or restated, never that anything was recorded."""
    for a, b in DRY_WORDS:
        txt = txt.replace(a, b)
    import re
    return re.sub(r"Rows added (\d+), restated (\d+)\.", r"Rows that would be added \1, that would be restated \2.", txt)


def run(args):
    os.makedirs(args.out, exist_ok=True)
    if args.dry_run and not args.store:
        raise ValueError("--dry-run is for runs with --store (data entry D4)")
    if args.d5 and not args.store:
        raise ValueError("--d5 is for runs with --store (data entry D5 builds on D4)")
    if args.d6 and not (args.store and args.d5):
        raise ValueError("--d6 is for runs with --store and --d5 (data entry D6 item 9)")
    if args.d6 and not args.dry_run:                             # D6 code check M3: a provisional M never reaches a real run
        from . import d6 as D6
        if D6.SPLICE_M is None:
            raise ValueError("--d6 without --dry-run needs SPLICE_M, set only by the switch-on commit (data entry D6 item "
                             "11 (f)); before it only the dry run may take M from --d6-latest")
    if args.d6:                                                  # D6 code check S5: no decision published since switch-on
        from . import d6 as D6
        D6.live_guard(args.d6_latest, dry_run=bool(args.dry_run))
    tool = D6_VERSION if args.d6 else D5_VERSION if args.d5 else D4_VERSION if args.store else VERSION
    dry = bool(args.dry_run)
    run_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    today = pd.Timestamp(args.today) if args.today else pd.Timestamp(dt.datetime.now(dt.timezone.utc).date())
    led_in = args.ledger or os.path.join(args.out, "ledger.csv.gz")
    ret_in = args.returns or os.path.join(args.out, "returns.csv")
    old_rows = []
    if os.path.exists(led_in):
        hdr, old_rows = L.read_csv_gz(led_in)
        if hdr != L.COLUMNS:
            raise ValueError("the previous ledger's columns are not the rules_detail columns")
    old_ret = read_returns(ret_in)
    ref_hdr, ref_rows = L.read_csv_gz(args.ref_detail)
    if ref_hdr != L.COLUMNS:
        raise ValueError("the PC export's columns are not the registered rules_detail columns")
    ref = read_series(args.ref_series)
    ref_book = L.read_series_book(args.ref_series)

    M = L.setup(args.raw)
    from gm import daily as DLm
    gs = _quiet(DLm.yahoo_daily, "^GSPC")
    from gm import execution as EX
    days0 = EX.nyse_days(seal=None, gspc=gs)
    d4 = d4_prepare(args, days0, today) if args.store else None      # D4 item 4: before anything is computed
    d6 = None
    if args.d6:                                                  # D6 item 9: store, fetch, guard, M (before the engine)
        from . import d6 as D6
        d6 = D6.prepare(args.raw, args.store, days0, args.d6_latest)
        print("D6 UK 3-month rate: M %s (%s) | months read %d | stored %d | %s" % (
            d6["M"], d6["how"], len(d6["fetch"].months), len(d6["store"]),
            "UNREADABLE fetch" if d6["guard"]["unreadable"] else "fetch readable" if d6["readable"] else "nothing read"))
    fills_rows, fills = ([], {}) if args.no_fill else _quiet(fill_plan, M["P"], M["DL"], days0)
    res = run_lines(M, args.raw, fills, risk=not args.no_risk, risk2=not args.no_risk2) if d6 is None else \
        run_lines(M, args.raw, fills, risk=not args.no_risk, d6=d6, risk2=not args.no_risk2)
    res["P"] = M["P"]
    run_ = res["run"]
    R, bk = run_["R"], run_["bk"]
    dm = L.decision_month(R, run_["days"], bk["pos"], today)
    if d4 is not None:                                           # D4 item 5: never an unsettled decision month
        from . import store as ST
        dm, d4["too_fresh"] = ST.decide(L.decision_month, R, run_["days"], bk["pos"], today, today)
    print("%s | book %s | engine %s | data through %s | decision month %s | previous ledger rows %d, returns rows %d" % (
        tool, run_["cfg"]["name"], LIVE_ENGINE, pd.DatetimeIndex(run_["days"]).max().date(), dm, len(old_rows),
        len(old_ret)))
    if d4 is not None and d4["too_fresh"] is not None:
        print("D4: %s is the latest complete month but is not settled yet: month too fresh to store; decided from %s"
              % (d4["too_fresh"], dm))
    # positions (live.py, unchanged)
    last = str(max(dm, P_(L.GATE_LAST))) if dm is not None else L.GATE_LAST
    new_rows = L.rows_from_frame(run_["mf"], L.FIRST, last)
    g = L.gate(ref_rows, new_rows, bk["net"], ref_book)
    why = list(g["why"]) + ["code path: " + p for p in run_["config_problems"]]
    if dm is None:
        why.append("no complete decision month in the data")
    pos_ok = g["ok"] and not run_["config_problems"] and dm is not None
    if d4 is not None:
        print("D4 positions gate on the rebuilt files (DECIDING, thresholds as registered):")
    for x in L.gate_lines(g):
        print(x)
    changes ={"positions": False, "returns": False, "positions_gate": bool(pos_ok)}
    if dry:
        changes["dry_run"] = True
    if pos_ok:
        rows, added, restated, later = L.ledger_update(old_rows, new_rows, dm)
        if not dry:
            L.write_csv_gz(os.path.join(args.out, "ledger.csv.gz"), rows)
            hdr2, back = L.read_csv_gz(os.path.join(args.out, "ledger.csv.gz"))
            if hdr2 != L.COLUMNS or back[:len(old_rows)] != [list(r) for r in old_rows] or len(back) != len(rows):
                raise RuntimeError("append-only check failed after writing the ledger")
        latest = [r for r in new_rows if r[0] == str(dm)]
        hold = L.holdings(latest)
        held = [r[2] for r in latest if L._num(r[L.COLUMNS.index("book")]) != 0]
        stale = sorted(k for k in held if k in R.columns and pd.isna(R.at[dm, k]))
        pos_txt = L.status_text(run_utc, True, g, why, dm, added, restated, later, hold, stale, rows)
        digest = L.inputs_digest(args.raw)                       # amendment A6: live.py's two extra lines
        extra = ["Inputs: %d raw files, sha256 %s (the free downloads this month was decided from)." % digest]
        if dm < P_(today) - 1:
            extra.insert(0, "DATA BEHIND: the latest complete month in the data is %s, but %s has ended; some data "
                            "(often the 3-month T-bill rate or month-end prices) is not out yet. The next run adds it."
                         % (dm, P_(today) - 1))
        pos_txt = pos_txt.rstrip("\n") + "\n\n" + "\n".join(extra) + "\n"
        from gm import config as CF
        js = {"tool": tool, "run_utc": run_utc, "book": run_["cfg"]["name"], "config_hash": CF.cfg_hash(run_["cfg"]),
              "engine": LIVE_ENGINE, "decision_month": str(dm), "period": L.period_of(dm),
              "timing": "positions set at the close of the last NYSE day of the decision month, traded at the close of "
                        "the first NYSE day of the next month and held through it",
              "units": "book / trend / carry / value / econ = position x volatility (fraction of capital at risk a year)",
              "gate": {"ok": True, "corr": g["corr"]["corr"],
                       "fields": {f: {k: v[k] for k in ("nonzero", "maxdiff", "over", "share")}
                                  for f, v in g["pos"]["fields"].items()}},
              "added": added, "restated": restated, "stale_markets": stale, "data_behind": bool(dm < P_(today) - 1),
              "inputs": dict(zip(("files", "sha256"), digest)),
              "by_type": hold, "columns": list(L.COLUMNS), "markets": [dict(zip(L.COLUMNS, r)) for r in latest]}
        if not dry:
            with open(os.path.join(args.out, "latest.json"), "w", encoding="utf-8") as f:
                json.dump(js, f, indent=1)
        changes["positions"] = bool(added or restated)
    else:
        if old_rows and not dry:
            L.write_csv_gz(os.path.join(args.out, "ledger.csv.gz"), old_rows)
        pos_txt = L.status_text(run_utc, False, g, why, None, [], [], [], {}, [], [])
        for w in why:
            print("FAIL (positions): " + w)
    # returns
    gr = gate_r(res["lines"], ref)
    if RISK in res["lines"]:
        gr[RISK] = gate_r_risk(res["lines"])
    if RISK2 in res["lines"]:                                    # risk2 entry item 9: its own saved series
        gr[RISK2] = gate_r_risk2(res["lines"])
    for x in gate_r_text(gr):
        print(x)
    d5 = (d5_evaluate(M, res, dm, today) if d6 is None else d5_evaluate(M, res, dm, today, d6=d6)) if args.d5 else None
    if d5 is None:
        comp = compute_returns(res, dm, gr, pos_ok, old_ret, fills_rows)
    else:                                                        # D5 item 6 and item 9 (status without D5 beside)
        comp = compute_returns(res, dm, gr, pos_ok, old_ret, fills_rows, d5=d5["map"])
        d5["without"] = compute_returns(res, dm, gr, pos_ok, old_ret, fills_rows)
        d5["lines"] = d5_report(d5, comp)
        for x in d5["lines"]:
            print(x)
    d4_lines = []
    if d4 is not None:                                           # D4 items 7, 8, 5 (old beside new, reasons, append)
        from . import store as ST
        res_old, _fr_old = d4_old_method(M, args.raw, d4["fresh_dir"], not args.no_risk, risk2=not args.no_risk2) \
            if d6 is None else d4_old_method(M, args.raw, d4["fresh_dir"], not args.no_risk, d6=d6,
                                             risk2=not args.no_risk2)
        rold = res_old["run"]
        dm_old = L.decision_month(rold["R"], rold["days"], rold["bk"]["pos"], today)
        g_old = L.gate(ref_rows, L.rows_from_frame(rold["mf"], L.FIRST, L.GATE_LAST), rold["bk"]["net"], ref_book)
        gl_old = ["D4 positions gate on the fresh downloads alone (the method before D4, D3 as registered; REPORTED, "
                  "never deciding; decision month it would take %s):" % dm_old] + L.gate_lines(g_old)
        for x in gl_old:
            print(x)
        comp = d4_reasons(comp, old_ret, res_old, tool)
        table = d4_line_table(res, res_old, d4_months(d4))
        for x in table:
            print(x)
        added_tag = "%s run %s" % (today.date(), args.run_id or "local")
        if d5 is None:
            plan, opened = ST.append_plan(d4["store"], d4["rb"], fills, days0, today, added_tag)
            rep = ST.report_lines(d4["rb"], plan, opened, d4["commit"], d4["manifest"])
        else:                                                    # D5 item 8: a kind F month waits for a complete file
            d5["waiting"] = {}
            plan, opened = ST.append_plan(d4["store"], d4["rb"], fills, days0, today, added_tag, d5=True,
                                          waiting=d5["waiting"])
            from . import sources as SRC
            rep = ST.report_lines(d4["rb"], plan, opened, d4["commit"], d4["manifest"], d5_waiting=d5["waiting"],
                                  running_count=SRC.RUNNING_COUNT)      # D5 item 13
        for x in rep:
            print(x)
        d4.update(plan=plan, opened=opened, g_old=g_old)
        tf = ([("Month too fresh to store: %s is the latest complete month but not settled (two calendar days after its "
                "last trading day, with the next trading day in the data); this run decided from %s." %
                (d4["too_fresh"], dm))] if d4["too_fresh"] is not None else [])
        d4_lines = (["## Price store (data entry D4)", "", "```"] + tf +
                    ["Positions gate on the rebuilt files (deciding): %s" % ("PASS" if g["ok"] else "FAIL")] + gl_old +
                    table + rep + ["```"])
        d4_lines = [x for x in d4_lines if not (x.startswith("  ") and len(x.split()) == 2 and
                                                len(x.split()[1]) == 64)]   # the sha256 lists stay in the run log
        with open(os.path.join(args.out, "d4_report.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(tf + ["Positions gate on the rebuilt files (deciding): %s" % ("PASS" if g["ok"] else
                                                                                       "FAIL")] + L.gate_lines(g) +
                              gl_old + table + rep + (d5["lines"] if d5 is not None else [])) + "\n")
        if d5 is not None:
            d4_lines = d4_lines + ["", "```"] + d5["lines"] + ["```"]
    if d4 is not None and not pos_ok:            # D4 item 11 (b): a positions-gate FAIL records nothing
        rr, radd, rres = [list(r) for r in old_ret], [], []
        print("D4 item 11 (b): positions gate FAIL - nothing recorded, nothing appended")
        d4_lines = d4_lines[:-1] + ["Positions gate FAIL: nothing recorded, nothing appended (data entry D4 item 11 (b))."] + \
            d4_lines[-1:]
    else:
        rr, radd, rres = returns_update(old_ret, comp, run_utc, tool)
    if d4 is not None:                                           # D4 item 5: INVARIANT, then the list of values to append
        offi = sorted({r[0] for r in rr[len(old_ret):] if r[4] == OFFICIAL})
        after = ST.after_append(d4["store"], d4["plan"] if pos_ok else [])
        if d5 is None:
            bad = ST.invariant(after, ST.used_values(d4["rb"], fills), offi, days0, today)
        else:                                                    # D5 item 8: months withheld on purpose are not owed
            bad = ST.invariant(after, ST.used_values(d4["rb"], fills), offi, days0, today,
                               skip={(n, m) for n, ms in d5["waiting"].items() for m in ms})
        if bad:
            raise RuntimeError("D4 invariant failed: prices behind official rows not in the store: %s" % ", ".join(
                bad[:10]))
        print("D4 invariant: every price of a settled month behind the %d official rows of this run is in the store%s"
              % (len([r for r in rr[len(old_ret):] if r[4] == OFFICIAL]), "" if pos_ok else " (nothing appended: the "
                 "positions gate failed)"))
        if dry:
            ST.write_list(os.path.join(args.out, "d4_would_store.csv"), d4["plan"])
            print("DRY RUN: nothing written to the ledgers or the store; returns rows that would be added %d, that would "
                  "be restated %d; values that would be stored %d (d4_would_store.csv; stored only if the positions gate passes: %s)"
                  % (len(radd), len(rres), len(d4["plan"]), "PASS" if pos_ok else "FAIL"))
        elif pos_ok:
            ST.write_list(os.path.join(args.out, "d4_append.csv"), d4["plan"])
    if d6 is not None:                                           # D6 item 9 (c), (h): report, the months to store
        from . import d6 as D6
        d6_lines = D6.report_lines(d6, res["run"]["uk_gaps"], res["run"]["d6_used"], dm, dry)
        for x in d6_lines:
            print(x)
        with open(os.path.join(args.out, "d6_report.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(d6_lines) + "\n")
        if dry:
            D6.write_list(os.path.join(args.out, "d6_would_store.csv"), d6["rows"])
        elif pos_ok:                                             # as D4 item 11 (b): a positions-gate FAIL stores nothing
            D6.write_list(os.path.join(args.out, "d6_append.csv"), d6["rows"])
        d4_lines = d4_lines + ["", "```"] + d6_lines + ["```"]
    if not dry:
        write_returns(os.path.join(args.out, "returns.csv"), rr)
        if read_returns(os.path.join(args.out, "returns.csv"))[:len(old_ret)] != [list(r) for r in old_ret]:
            raise RuntimeError("append-only check failed after writing returns.csv")
    changes["returns"] = bool(radd or rres) and not dry
    if dry:
        changes["positions"] = False
    # D3: every line's latest month with and without the fill (7.14 item 6 (b); amendment A3 / check S4)
    cmp_line = ""
    if fills and dm is not None:
        res0 = run_lines(M, args.raw, None, risk=False, risk2=False) if d6 is None else \
            run_lines(M, args.raw, None, risk=False, d6=d6, risk2=False)
        parts = []
        for ln in LINES:
            a, b = res["lines"][ln].get(dm, np.nan), res0["lines"][ln].get(dm, np.nan)
            parts.append("%s %s / %s" % (ln, "%+.4f%%" % (100 * a) if a == a else "n/a",
                                         "%+.4f%%" % (100 * b) if b == b else "n/a"))
        cmp_line = "D3 old beside new, returns in %s with the fill / without it: %s." % (dm, "; ".join(parts))
        print(cmp_line)
    hl = health(res, dm, today, ref, rr, fills_rows, pos_ok, gr)
    if d4 is not None:
        from . import store as ST
        hl["flags"].append({"id": "price_store", "line": "all", "level": "info",
                            "text": "Monthly prices of the 78 Yahoo files come from our own append-only store (data "
                                    "entry D4): months up to 2026-09 are the frozen inputs; the 16 front futures take "
                                    "each new month-end price from their daily closes. Next months that start on a "
                                    "Sunday, where Yahoo's monthly futures bars are often missing: %s." %
                                    ", ".join(ST.SUNDAY_NEXT)})
        if d4["too_fresh"] is not None:
            hl["flags"].append({"id": "month_too_fresh", "line": "all", "level": "info",
                                "text": "Month too fresh to store: %s ended less than two days before this run or the "
                                        "next trading day is not in the data yet; this run decided from %s." % (
                                            d4["too_fresh"], dm)})
        if d5 is not None:                                       # D5 items 7 and 4
            from . import sources as SRC
            recorded = bool(pos_ok)                              # D4 item 11 (b): a gate FAIL records nothing
            hl["flags"] += SRC.health_flags(d5["ev"], dm, d5["map"], NAMES,
                                            held=SRC.held_pairs(d5["map"], rr, HELD) if recorded else set(),
                                            recorded=recorded,       # on a FAIL rr = the old rows (recheck R1)
                                            earlier=None if recorded else SRC.held_on_record(rr, HELD))
        if d4["opened"]:
            hl["flags"].append({"id": "price_store_open", "line": "all", "level": "on",
                                "text": "Finished months still without a stored price: %s." % "; ".join(
                                    "%s %s" % (n, ",".join(v)) for n, v in sorted(d4["opened"].items()))})
    if d6 is not None:                                           # D6 item 9 (h): gb_rate from D6
        from . import d6 as D6
        hl["flags"] = [x for x in hl["flags"] if x["id"] != "gb_rate"] + [
            D6.gb_flag(d6, res["run"]["uk_gaps"], dm, str(dm) if dm is not None else None)]
    hl.update({"tool": tool, "run_utc": run_utc, "decision_month": str(dm) if dm is not None else None,
               "engine": LIVE_ENGINE})
    with open(os.path.join(args.out, "health.json"), "w", encoding="utf-8") as f:
        json.dump(hl, f, indent=1, default=str)
    if not dry:
        write_lines(args.out, pos_ok, args.lines, lambda: {"tool": tool, "run_utc": run_utc, "positions_gate": True,
                                                           "decision": str(dm), "lines": lines_json(res, dm)})
    txt = status_text(run_utc, pos_txt, gr, rr, radd, rres, fills_rows, cmp_line, hl, dm, res["files"], tool, d4_lines)
    if dry:
        txt = dry_wording(txt)
        txt = txt.replace("# Global Macro Book: strategy record\n", "# Global Macro Book: strategy record (DRY RUN: "
                                                                    "nothing recorded, nothing stored)\n", 1)
    with open(os.path.join(args.out, "status.md"), "w", encoding="utf-8") as f:
        f.write(txt)
    with open(os.path.join(args.out, "changes.json"), "w", encoding="utf-8") as f:
        json.dump(changes, f)
    print("%s | decision month %s | positions gate %s | returns rows %s %d, %s %d | positions changed %s%s" % (
        tool, dm, "PASS" if pos_ok else "FAIL", "that would be added" if dry else "added", len(radd),
        "would be restated" if dry else "restated", len(rres), changes["positions"],
        " | DRY RUN (nothing written)" if dry else ""))
    return 0


def parse_args(argv):
    ap = argparse.ArgumentParser(prog="python -m tools.gm_live.record")
    ap.add_argument("out")
    ap.add_argument("--raw", default=os.path.join(L.REPO, "cache", "macro", "raw"))
    ap.add_argument("--ledger", default=None)
    ap.add_argument("--returns", default=None)
    ap.add_argument("--lines", default=None, help="the previous lines.json (carried through when the positions gate fails)")
    ap.add_argument("--ref-detail", default=os.path.join(L.REPO, "gm", "site_data", "rules_detail.csv.gz"))
    ap.add_argument("--ref-series", default=os.path.join(L.REPO, "gm", "site_data", "series.csv"))
    ap.add_argument("--today", default=None)
    ap.add_argument("--no-fill", action="store_true", help="data entry D3 off (tests and comparisons only)")
    ap.add_argument("--no-risk", action="store_true", help="leave out the eleventh line 'risk' (tests only)")
    ap.add_argument("--no-risk2", action="store_true", help="leave out the twelfth line 'risk2' (tests only)")
    ap.add_argument("--store", default=None, help="data entry D4: a checkout of branch gm-price-store")
    ap.add_argument("--fresh-dir", default=None, help="D4: where the fresh Y files are moved (default OUT/d4_fresh)")
    ap.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID"), help="D4: run id in the store's 'added'")
    ap.add_argument("--d5", action="store_true", help="data entry D5 (needs --store): a month is verified only when "
                                                     "every daily source it reads has passed it")
    ap.add_argument("--dry-run", action="store_true", help="D4: compute and print everything, write no ledger, no "
                                                          "returns file and no store file")
    ap.add_argument("--d6", action="store_true", help="data entry D6 (needs --store and --d5): UK 3-month rate from the "
                                                     "Bank of England's 3-month OIS rate from month M on")
    ap.add_argument("--d6-latest", default=None, help="D6: the previous latest.json of gm-live-record (M by the rule "
                                                      "while SPLICE_M is unset, i.e. before switch-on: the dry run)")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run(args)
    except Exception as e:                                       # noqa: BLE001
        traceback.print_exc()
        os.makedirs(args.out, exist_ok=True)
        for f_ in ("d4_append.csv", "d4_would_store.csv") + (("d6_append.csv", "d6_would_store.csv") if
                                                              getattr(args, "d6", False) else ()):
            if getattr(args, "store", None) and os.path.exists(os.path.join(args.out, f_)):
                os.remove(os.path.join(args.out, f_))
        with open(os.path.join(args.out, "status.md"), "w", encoding="utf-8") as f:
            f.write("# Global Macro Book: strategy record\n\n## Result: ERROR - nothing written\n\n%s: %s\n\nThe pages "
                    "keep showing the latest record on file.\n" % (type(e).__name__, str(e)[:300]))
        with open(os.path.join(args.out, "changes.json"), "w", encoding="utf-8") as f:
            json.dump({"positions": False, "returns": False, "error": True}, f)
        with open(os.path.join(args.out, "health.json"), "w", encoding="utf-8") as f:   # amendment A6
            json.dump({"tool": D6_VERSION if getattr(args, "d6", False) else D5_VERSION if getattr(args, "d5", False)
                       else D4_VERSION if getattr(args, "store", None) else VERSION,
                       "run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
                       "decision_month": None, "bands": {},
                       "flags": [{"id": "error", "line": "all", "level": "on",
                                  "text": "The last monthly run failed; figures are from the run before."}]}, f, indent=1)
        return 2


if __name__ == "__main__":
    sys.exit(main())
