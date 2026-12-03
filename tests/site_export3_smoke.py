"""Smoke test of the site export v3 job (tools/bbgq/lib/site_export3.py, job tools/bbgq/jobs/gm_site_export_v3.py, parser
tools/bbgq/site_rules_from_report.py; gm/CHANGES.md "Site v3: one block per rule, per-market decisions and the metrics
behind them" item 3) on MOCK panels only: the mock loader set of tests/holdout_smoke.py (invented returns to 2016-12),
with invented economic theme readings fed through the REAL gm.signals econ combine (gm.signals.themes is swapped for the
mock while the mock's econ_scores runs). Nothing here reads a real market value; the parser runs on a mock report only.

Checks:
  unlock      Export3Unlock needs the registered freeze record and the marker; never writes one; run_open and
              econ_readings_open refuse without the token
  gates       on the sealed and the holdout mock run: per-market sums = site_export2's class x rule frame; trend, econ,
              carry and value scores re-formed from the exported inputs = the engine's; each FAILS on a planted error
              (a market moved to another class, trend readings shifted one month, an econ theme sign flipped, a carry
              measure altered, a value measure altered)
  vendor      the A1 mock's ('R', cm_wti) cells: r1 / r3 / r12 print as directions only inside their windows, flag set;
              ('C', cm_natgas) on an X1 market: carry masked from its first cell to the end; a planted ('R', equity)
              cell masks the risk reading of every market reading that country; a planted number in a masked field
              FAILS gate 7
  by hand     three market-months computed without the lib (positions x vol, the three readings, the trend score, the
              carry measure and score, the value rank, the econ score from the mock themes)
  lines       MK lines round trip; header = parser header; field count; no '-0.0000'
  job tail    the job's export sections on the mock objects: every gate PASS, MKT and MK lines, MK SHA, DONE; a wrong
              v2 POS SHA -> FAIL + STOP, no MK line
  parser      mock report -> two files (deterministic gzip); refusals (STOP line, no gates line, changed line, field
              count, month out of range, last month, unknown market, a number in a field not flagged)
  job         STOP paths in a PC layout; LIB_SHA pins the repo files; no .pyc
python3 tests/site_export3_smoke.py      (also run from tests/run_tests.py)
"""
import contextlib
import copy
import csv
import gzip
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

import numpy as np
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [REPO, os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "lseg"),
                os.path.join(REPO, "tools", "bbgq"), HERE]

import a1_panel as A1  # noqa: E402
import diag_a2 as DG  # noqa: E402
import gm_engine as GE  # noqa: E402
import holdout as HO  # noqa: E402
import holdout_smoke as HS  # noqa: E402
import repairs as RP  # noqa: E402
import site_export as SE  # noqa: E402
import site_export2 as X2  # noqa: E402
import site_export3 as X3  # noqa: E402
import site_rules_from_report as SR  # noqa: E402
from gm import book as B  # noqa: E402
from gm import config as CF  # noqa: E402
from gm import execution as EX  # noqa: E402
from gm import seal as SL  # noqa: E402
from gm import signals as GS  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
RESULTS = os.path.join(REPO, "tools", "bbgq", "results")
REPORT = os.path.join(RESULTS, "gm_holdout_v1.txt")
E_MOCK = P("2016-10")


# --------------------------------------------------------------------------------------------------- mock themes
def mock_M():
    """holdout_smoke's mock module set + a mock gm.signals.themes (loader-cut, deterministic per country) used by the REAL
    gm.signals econ combine for the mock's econ_scores / econ_versions."""
    M = HS.mock_M()
    Gm = M["G"]

    def themes(cc, R):
        g = Gm.oecd_sdmx("x").reindex(R.index)                 # a loader read (cut by gm_engine.Cut)
        n = np.arange(len(R.index), dtype=float)
        h = sum(map(ord, cc)) % 7 + 3
        base = pd.Series(n, index=R.index)
        out = {"growth": pd.Series(np.nan, index=R.index),
               "inflation": (2.5 * np.sin(base / h) * g).where(base > 30),
               "trade": (2.0 * np.cos(base / (h + 2)) * g).where(base > 60),
               "monetary": (1.5 * np.sin(base / (h + 5) + 1) * g).where(base > 45)}
        eq = [k for k, c in GS.EQ_CC.items() if c == cc and k in R]
        if eq:
            x = R[eq[0]]
            out["risk"] = (x.rolling(12, min_periods=12).sum() / (x.rolling(120, min_periods=36).std() *
                                                                  np.sqrt(12))).clip(-3, 3)
        else:
            out["risk"] = pd.Series(np.nan, index=R.index)
        return out
    Gm.themes = themes

    def with_themes(fn):
        def run(*a, **k):
            old = GS.themes
            GS.themes = themes
            try:
                return fn(*a, **k)
            finally:
                GS.themes = old
        return run
    Gm.econ_scores = with_themes(GS.econ_scores)
    Gm.econ_versions = with_themes(GS.econ_versions)
    return M


def run(check):
    tmp = tempfile.mkdtemp(prefix="site_export3_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _unlock(check, tmp, blk):
    work = os.path.join(tmp, "work")
    os.makedirs(work)
    log = []
    try:
        X3.Export3Unlock(HS.FREEZE, work, log.append)
        r0 = False
    except SE.MarkerMissing:
        r0 = True
    HS_write_marker(work, blk)
    msgs = []
    tok = X3.Export3Unlock(HS.FREEZE, work, msgs.append)
    try:
        tok.mark(["x"])
        wm = False
    except X3.Export3Locked:
        wm = True
    lk = []
    for t_ in (None, SE.SiteUnlock(HS.FREEZE, work, lambda z: None),
               X2.Export2Unlock(HS.FREEZE, work, lambda z: None)):
        for fn in (lambda t: X3.run_open({}, CF.A1_INCUMBENT, t), lambda t: X3.econ_readings_open({}, {}, t)):
            try:
                fn(t_)
                lk.append(False)
            except X3.Export3Locked:
                lk.append(True)
    check("site export v3 unlock: refuses without a marker; one SITE EXPORT V3 UNLOCK line; never writes a marker; "
          "run_open and econ_readings_open refuse without the token (None, a SiteUnlock, an Export2Unlock); the token "
          "is a holdout.Unlock", r0 and not log and len(msgs) == 1 and
          msgs[0].startswith("SITE EXPORT V3 UNLOCK | %s" % X3.VERSION) and wm and all(lk) and
          isinstance(tok, HO.Unlock), (r0, msgs, wm, lk))
    return tok


def HS_write_marker(work, body):
    os.makedirs(work, exist_ok=True)
    with open(HO.marker_path(work), "w", encoding="utf-8") as f:
        f.write("holdout run (one time) | job gm_holdout_v1 | %s | freeze sha256 %s | report lines sha256 %s | lines %d "
                "| written test\n" % (HO.VERSION, HO.FREEZE_SHA, HO.lines_sha(body), len(body)))
        for x in body:
            f.write(x + "\n")


def _gates(check, lab, mf, v2f, a, b):
    g2 = X3.gate_sums(mf, v2f, a, b)
    mc = {k: X2.class_of(k) for k in mf["has"].columns}
    mc["fx_jpy"] = "eq"
    g2b = X3.gate_sums(mf, v2f, a, b, market_class=mc)
    g3 = X3.gate_trend(mf, a, b)
    g3b = X3.gate_trend(mf, a, b, r={h: x.shift(1) for h, x in mf["r"].items()})
    g4 = X3.gate_econ(mf, a, b)
    sg = copy.deepcopy(GS.SIGNS)
    sg["FX"]["trade"] *= -1
    g4b = X3.gate_econ(mf, a, b, signs=sg)
    g5 = X3.gate_carry_value(mf, a, b)
    C = mf["C"].copy()
    k_ = "bd_us_10y"
    t_ = mf["score"]["carry"][k_].dropna().index[len(mf["score"]["carry"][k_].dropna()) // 2]
    C.loc[t_, k_] = -C.loc[t_, k_] * 3
    g5b = X3.gate_carry_value(mf, a, b, C=C)
    V = mf["V"].copy()
    kv = [k for k in mf["cols"]["value"] if mf["score"]["value"][k].notna().any()][0]
    tv = mf["score"]["value"][kv].dropna().index[-5]
    V.loc[tv, kv] = V.loc[tv].max() + 1.0 if mf["score"]["value"].at[tv, kv] < 0 else V.loc[tv].min() - 1.0
    g5c = X3.gate_carry_value(mf, a, b, V=V)
    check("%s mock run gates PASS: per-market sums = v2 frame (months %d, %.1e), trend (cells %d, %.1e / %.1e), econ "
          "(cells %d, %.1e / %.1e), carry and value (%s)" % (lab, g2[1], g2[2], g3[1], g3[2], g3[3], g4[1], g4[2], g4[3],
                                                            g5[1]),
          g2[0] and g3[0] and g4[0] and g5[0] and g2[1] > 100 and g3[1] > 1000 and g4[1] > 1000, (g2, g3, g4, g5))
    check("%s mock run gates FAIL on planted errors: fx_jpy counted as a stock index (sums %.1e), trend readings shifted "
          "one month (%.1e), the FX trade sign flipped (%.1e), one carry measure altered, one value measure altered "
          "(carry %s, value %s)" % (lab, g2b[2], g3b[2], g4b[2], g5b[1]["carry"][1], g5c[1]["value"][1]),
          not g2b[0] and not g3b[0] and not g4b[0] and not g5b[0] and not g5c[0] and g5b[1]["value"][1] <= 1e-9 and
          g5c[1]["carry"][1] <= 1e-9, (g2b, g3b, g4b, g5b, g5c))
    sa = X3.sign_agreement(mf, a, b)
    check("%s sign agreement: printed per rule; the score is what the engine turns into a position, so the share is 1 "
          "for every rule; carry against its measure's sign is reported too" % lab,
          all(sa[r][0] > 0 and sa[r][1] == 1.0 for r in X3.RULES) and "carry vs sign of the measure" in sa, sa)


def _by_hand(check, mf, bk, R, S, th_mock, rows):
    """Three printed market-months computed without the lib."""
    cfg = CF.A1_INCUMBENT
    pos, vol = bk["pos"], bk["vol"]
    pick = []
    for i_, k_ in enumerate(("bd_us_10y", "fx_gbp", "eq_us_spx")):
        cand = [x for x in rows if x[2] == k_ and x[3]["s_carry" if k_ != "eq_us_spx" else "s_value"] ==
                x[3]["s_carry" if k_ != "eq_us_spx" else "s_value"] and x[3]["s_econ"] == x[3]["s_econ"] and
                x[3]["s_trend"] == x[3]["s_trend"]]
        if cand:
            pick.append(cand[(i_ + 1) * len(cand) // 4])
    bad = []
    for t, _per, k, vals, _m in pick:
        if abs(vals["book"] - pos.at[t, k] * vol.at[t, k]) > 1e-15:
            bad.append((t, k, "book"))
        if abs(vals["trend"] - bk["fam_pos"]["trend"].at[t, k] * vol.at[t, k]) > 1e-15:
            bad.append((t, k, "trend pos"))
        x = R[k]
        i = R.index.get_loc(t)
        f0 = x.first_valid_index()
        sg = []
        for h in (1, 3, 12):
            if R.index[i - h] < f0:
                want = np.nan
            else:
                want = float(np.prod([1 + (0.0 if x.iloc[j] != x.iloc[j] else x.iloc[j]) for j in range(i - h + 1,
                                                                                                         i + 1)])) - 1
            got = vals["r%d" % h]
            if not (abs(got - want) <= 1e-12 or (want != want and got != got)):
                bad.append((t, k, "r%d" % h))
            sg.append(np.sign(want))
        if abs(vals["s_trend"] - sum(sg) / 3) > 1e-12:
            bad.append((t, k, "s_trend"))
        # econ: the country map by hand (bd_us_10y US / FI; fx_gbp GB - US / FX; eq_us_spx US / EQ)
        cc, typ = {"bd_us_10y": ("US", "FI"), "fx_gbp": ("GB", "FX"), "eq_us_spx": ("US", "EQ")}[k]
        tl, tu = th_mock(cc, R), th_mock("US", R)
        z = {n: (tl[n].at[t] - tu[n].at[t]) if typ == "FX" else tl[n].at[t] for n in ("inflation", "trade",
                                                                                       "monetary", "risk")}
        sgn = {"FI": {"inflation": -1, "trade": -1, "monetary": -1, "risk": -1},
               "FX": {"inflation": 1, "trade": -1, "monetary": 1, "risk": 1},
               "EQ": {"inflation": -1, "trade": 1, "monetary": -1, "risk": 1}}[typ]
        terms = [np.tanh(z[n] / 2) * sgn[n] for n in z if z[n] == z[n]]
        if abs(vals["s_econ"] - sum(terms) / len(terms)) > 1e-12 or abs(vals["infl"] - z["inflation"]) > 1e-12:
            bad.append((t, k, "econ"))
        if k != "eq_us_spx":                               # carry: rank in class by hand + sign
            pre = ("bd_", "st_") if k.startswith("bd_") else ("fx_",)
            C = S["C"]
            cols = [c for c in C.columns if c.startswith(pre) and c in R.columns]
            row = {c: C.at[t, c] for c in cols if C.at[t, c] == C.at[t, c]}
            rk = {c: 1 + sum(1 for d in row if row[d] < row[c]) + 0.5 * (sum(1 for d in row if row[d] == row[c]) - 1)
                  for c in row}
            mean = sum(rk.values()) / len(rk)
            dev = {c: rk[c] - mean for c in rk}
            tot = sum(abs(v) for v in dev.values())
            want = 0.5 * (dev[k] / tot * len(row) if len(row) >= 3 else 0.0) + 0.5 * np.sign(row[k])
            if abs(vals["carry_m"] - row[k]) > 1e-15 or abs(vals["s_carry"] - want) > 1e-12:
                bad.append((t, k, "carry"))
        else:                                              # value: rank k/n by hand
            V = S["V"]
            cols = [c for c in V.columns if c.startswith("eq_") and c in R.columns and V.at[t, c] == V.at[t, c]]
            rk = 1 + sum(1 for c in cols if V.at[t, c] < V.at[t, k])
            if vals["value_rank"] != (rk, len(cols)) and X3._rank(vals["value_rank"]) != "%d/%d" % (rk, len(cols)):
                bad.append((t, k, "value rank"))
    check("by hand, three market-months (%s): book and trend position x vol, r1 r3 r12 as compounded returns, the trend "
          "score, the econ score and inflation reading from the mock themes and the AQR sign table, the carry measure "
          "and its 0.5 rank + 0.5 sign score, the value rank k/n" % ", ".join("%s %s" % (x[2], x[0]) for x in pick),
          len(pick) == 3 and not bad, (bad, len(pick)))


def _vendor(check, mf_s, rows_s, a1, J):
    wl = [x for x in rows_s if x[2] == "cm_wti" and P("1980-01") <= x[0] <= P("1985-01") + 11]
    inside = all({"r12"} <= x[4] or x[3]["r12"] != x[3]["r12"] for x in wl) and \
        any("r1" in x[4] for x in wl if x[0] <= P("1985-01"))
    after = [x for x in rows_s if x[2] == "cm_wti" and x[0] > P("1985-01") + 11]
    r3_ok = all(("r3" in x[4]) == (x[0] <= P("1985-01") + 2) for x in wl if x[3]["r3"] == x[3]["r3"])
    lines = X3.mk_lines(wl)
    parsed = X3.parse_lines(lines)
    dirs = all(sv[f] in X3.DIRECTIONS for (_t, _p, _k, _v, m), (_a, _b, _c, sv) in zip(wl, parsed) for f in m)
    flg = all(("vendor_return" in sv["flags"]) == bool({"r1", "r3", "r12"} & m)
              for (_t, _p, _k, _v, m), (_a, _b, _c, sv) in zip(wl, parsed))
    ng = [x for x in rows_s if x[2] == "cm_natgas" and x[0] >= P("1990-01") and x[3]["carry_m"] == x[3]["carry_m"]]
    check("vendor rule: cm_wti ('R' cells 1980-01..1985-01) prints r1 / r3 / r12 as directions only inside their windows "
          "(r_h from the first cell to the last + h - 1), flag vendor_return set, numbers again after; cm_natgas ('C' "
          "cells from 1990-01, an X1 market) carry masked to the end with flag vendor_carry; positions and scores "
          "printed (lines %d / %d)" % (len(wl), len(ng)),
          len(wl) > 5 and inside and r3_ok and dirs and flg and after and not any(x[4] for x in after) and ng and
          all("carry_m" in x[4] for x in ng) and all(x[3]["book"] == x[3]["book"] for x in wl) and
          all("vendor_carry" in X3.mk_line(*x) for x in ng[:5]), (len(wl), inside, r3_ok, dirs, flg, len(ng)))
    added = {**a1["added"], ("R", "eq_us_spx"): ("1995-01", "1995-03", 3)}
    mk = X3.masks(added, mf_s["has"].index, list(mf_s["has"].columns), J)
    em = X3.econ_map(mf_s["has"].columns)
    us = sorted(k for k, v in em.items() if "US" in v[2])
    nus = sorted(k for k, v in em.items() if "US" not in v[2])
    w = (mf_s["has"].index >= P("1995-01")) & (mf_s["has"].index <= P("1995-03") + 119)
    check("vendor rule, planted ('R', eq_us_spx) 1995-01..03: the risk reading of every market whose econ reads US "
          "(%d: stock index, bonds, every currency minus US, commodities) is masked 1995-01..2005-02, no other market's; "
          "the r readings of eq_us_spx masked in their windows" % len(us),
          all(mk["risk"][k][w].all() and not mk["risk"][k][~w].any() for k in us) and
          not any(mk["risk"][k].any() for k in nus) and mk["r12"]["eq_us_spx"][P("1995-01"):P("1996-02")].all() and
          not mk["r12"]["eq_us_spx"][P("1996-03"):].any(), (us, nus))
    pl = X3.parse_lines(lines)
    i = next(j for j, x in enumerate(wl) if x[4])
    f = sorted(wl[i][4])[0]
    p = lines[i].split(" | ")
    p[4 + list(X3.FIELDS).index(f)] = "0.0123"
    leak = list(lines)
    leak[i] = " | ".join(p)
    check("gate 7: a number planted in a masked field is counted as a leak (and fails export = source)",
          X3.masked_leaks(wl, pl) == 0 and X3.masked_leaks(wl, X3.parse_lines(leak)) == 1 and
          not X3.export_equal(wl, X3.parse_lines(leak))[0])


def _run(check, tmp):
    blk = SE.report_block(REPORT)
    tok = _unlock(check, tmp, blk)
    M = mock_M()
    a1 = HS.a1_mock(M)
    Ds, gs = HS.free_sealed(M)
    Rs, Ds, Ss, gs = SL.cut_inputs(SL.resolve(SL.DESIGN), a1["R"], Ds, a1["S"], gs)
    days = EX.nyse_days(gspc=gs)
    J = CF.A1_INCUMBENT
    bk_s = DG.book_k1(Rs, Ds, Ss, days, J)
    dc_s = RP.decompose(Rs, J, Ds, Ss, bk_s)
    with GE.Cut(M, A1.SEAL), contextlib.redirect_stdout(io.StringIO()):
        th_s = X3.econ_readings(M["G"].themes, Rs)
    th_s = SL.cut_inputs(SL.resolve(SL.DESIGN), th_s)
    mf_s = X3.market_frame(B, None, bk_s, Rs, J, Ds, Ss, a1["added"], th_s)
    check("config path: A1_INCUMBENT has no problem; a grid, cluster weights, a graded trend or spot are refused",
          X3.config_problems(J) == [] and X3.config_problems(CF.A2_CHALLENGER) and
          X3.config_problems(dict(J, within_class="cluster")) and
          X3.config_problems(CF.variant(J, trend={"kind": "cont"})) and
          X3.config_problems(CF.variant(J, trend={"spot": True})))
    fd = X2.month_frame(bk_s, dc_s)
    _gates(check, "sealed", mf_s, fd[0], X3.START, X3.DESIGN_END)
    h = HO.build(M, a1, tok)
    bk_h = X3.run_open(h, J, tok)
    dc_h = RP.decompose(h["R"], J, h["D"], h["S"], bk_h)
    th_h = X3.econ_readings_open(M, h, tok)
    mf_h = X3.market_frame(B, None, bk_h, h["R"], J, h["D"], h["S"], a1["added"], th_h)
    fh = X2.month_frame(bk_h, dc_h)
    _gates(check, "holdout", mf_h, fh[0], X3.START, E_MOCK)
    rows_s = X3.long_rows(mf_s, X3.START, X3.DESIGN_END, lambda p: "design")
    _by_hand(check, mf_s, bk_s, Rs, Ss, M["G"].themes, rows_s)
    _vendor(check, mf_s, rows_s, a1, J)

    # ---- lines
    per = lambda p: X2.period_of(p, E_MOCK)  # noqa: E731
    rows = X3.splice(X3.long_rows(mf_s, X3.START, X3.DESIGN_END, per), X3.long_rows(mf_h, X3.DESIGN_END + 1, E_MOCK, per))
    ml = X3.mk_lines(rows)
    pr = X3.parse_lines(ml)
    eq = X3.export_equal(rows, pr)
    allowed = re.compile(r"^(MK|\d{4}-\d{2}|design|holdout|live|(eq|bd|st|fx|cm)_[a-z0-9_]+|-?\d+\.\d{4}|-?\d+\.\d{6}|"
                         r"\+1|-1|0|\d+(\.5)?/\d+\*?|(vendor_[a-z]+)(\+vendor_[a-z]+)*|)$")
    check("MK lines: 4 + %d fields; numbers 4 / 6 decimals, directions, ranks k/n, flags; no '-0.0000'; parsed back = "
          "source (%d cells); design rows from the sealed run, holdout rows from the holdout run; markets with a "
          "position only" % (len(X3.FIELDS), eq[1]),
          all(len(x.split(" | ")) == 4 + len(X3.FIELDS) for x in ml) and
          all(allowed.match(v) for x in ml for v in x.split(" | ")) and
          not any(v in ("-0.0000", "-0.000000") for x in ml for v in x.split(" | ")) and eq[0] and
          {x[1] for x in rows} == {"design", "holdout"} and rows[-1][0] == E_MOCK and
          all(x[3]["book"] != 0 or any(x[3][r] not in (0.0,) and x[3][r] == x[3][r] for r in X3.RULES) for x in rows),
          eq)
    pf = X3.printed_form(pr)
    i = next(j for j, x in enumerate(ml) if x.split(" | ")[4 + list(X3.FIELDS).index("s_value")] not in ("", "0.0000")
             and not x.split(" | ")[4 + list(X3.FIELDS).index("value_rank")].endswith("*"))
    p = ml[i].split(" | ")
    q = 4 + list(X3.FIELDS).index("value_rank")
    k_, n_ = p[q].split("/")
    p[q] = "%d/%s" % (int(n_) + 1 - int(float(k_)), n_) if int(n_) + 1 != 2 * int(float(k_)) else "1/%s" % n_
    bad = list(ml)
    bad[i] = " | ".join(p)
    pf2 = X3.printed_form(X3.parse_lines(bad))
    check("scores re-formed from the PRINTED fields alone (readings' signs, ranks k/n, the carry measure's sign, theme "
          "readings) = the printed scores (%s); a flipped value rank FAILS" % pf,
          X3.printed_ok(pf) and not X3.printed_ok(pf2) and pf2["value"][1] == 1, (pf, pf2))
    # ---- addendum gates (CHANGES "Site v3" addendum items 1-3)
    gl = X3.gate_lines(pr, fd[0], fh[0], X3.START, E_MOCK)
    late = [(t + 1, per_, k, sv) for t, per_, k, sv in pr if t < E_MOCK]
    gl2 = X3.gate_lines(late, fd[0], fh[0], X3.START, E_MOCK)
    one = list(pr)
    j = next(n for n, x in enumerate(one) if x[3]["trend"] not in ("", "0.0000"))
    one[j] = (one[j][0], one[j][1], one[j][2], dict(one[j][3], trend="%.4f" % (float(one[j][3]["trend"]) + 0.01)))
    gl3 = X3.gate_lines(one, fd[0], fh[0], X3.START, E_MOCK)
    g5v = X3.gate_carry_value(dict(mf_s, value_m=mf_s["value_m"].shift(1)), X3.START, X3.DESIGN_END)
    g5k = X3.gate_carry_value(dict(mf_s, carry_m=mf_s["carry_m"].shift(1)), X3.START, X3.DESIGN_END)
    rk_ok = all(
        bool(((mf_s["value_m"][bc].rank(axis=1) - mf_s["rank"]["value"][0][bc]).abs().fillna(0) < 1e-12).all().all())
        for _c, bc in mf_s["blocks"]["value"].items())
    plant = [(t, per_, k, v, set(m) | ({"risk"} if k == "eq_us_spx" and t == P("1995-01") else set()))
             for t, per_, k, v, m in rows]
    check("addendum gates: LINES = V2 FRAME PASS on the printed lines (months %d, cells %d, %.1e) and FAIL with every "
          "line labelled a month late (%d failures) or one trend field moved by 0.01; gate 5 reads the PRINTED measures "
          "(value_m / carry_m printed a month late FAIL); value ranks = ranks of the printed value_m; NO MASKED RISK "
          "READING counts 0 here and 1 with one planted risk mask" % (gl[1], gl[2], gl[3], gl2[4]),
          gl[0] and not gl2[0] and not gl3[0] and not g5v[0] and not g5k[0] and rk_ok and
          X3.risk_masked(rows) == 0 and X3.risk_masked(plant) == 1, (gl, gl2[4], gl3[4], g5v, g5k, rk_ok))
    check("headers: lib MK HEADER / MKT HEADER / FIELDS = the parser's; the timing statement says SET / READ at "
          "month-end t, held during t+1; no contribution or other return field",
          X3.HEADER == SR.HEADER and X3.MKT_HEADER == SR.MKT_HEADER and X3.FIELDS == SR.FIELDS and
          "month-end t" in X3.HEADER and "held during month t+1" in X3.HEADER and
          not any(f.startswith(("c_", "p_", "ret")) for f in X3.FIELDS))

    # ---- the job's export sections on the mock objects
    job = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_site_export_v3.py")
    src = open(job, encoding="utf-8").read()
    head = src[:src.index("# ---- 1. freeze record")]
    k5 = src.index("# ---- 5. the export and its gates")
    frm, tops = X2.splice(fd, fh, E_MOCK)
    proxy2 = types.SimpleNamespace(**{n: getattr(X2, n) for n in dir(X2) if not n.startswith("__")})
    proxy2.N_MONTHS, proxy2.N_DESIGN, proxy2.N_HOLDOUT = len(frm), 432, 70
    v2sha = X2.lines_sha(X2.pos_lines(frm, tops, E_MOCK))

    def tail(v2_sha=v2sha, **over):
        proxy3 = types.SimpleNamespace(**{n: getattr(X3, n) for n in dir(X3) if not n.startswith("__")})
        proxy3.V2_POS_SHA = v2_sha
        ns = {"__name__": "jobtail", "X2": proxy2, "X3": proxy3, "bk_s": bk_s, "dc_s": dc_s, "bk_h": bk_h,
              "dc_h": dc_h, "E": E_MOCK, "ref_book": frm["net"].round(8), "pd": pd, "RP": RP, "J": J, "Rs": Rs,
              "Ds": Ds, "Ss": Ss, "h": h, "a1": a1, "M": M, "GE": GE, "A1": A1, "SL": SL, "tok": tok}
        ns.update(over)
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(head, job, "exec"), ns)
        ns["T0"] = 0.0
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                exec(compile(src[k5:], job, "exec"), ns)
            except SystemExit:
                pass
        return buf.getvalue().splitlines()
    out = tail()
    jl = [x for x in out if x.startswith("MK | ")]
    shl = [x for x in out if x.startswith("MK SHA | ")]
    gl = [x for x in out if x.startswith(("PASS ", "FAIL "))]
    check("job export sections on the mock: the v2 gates, V2 FRAME = V2 RUN, SCORE SOURCE, PER-MARKET SUMS, TREND, ECON, "
          "CARRY / VALUE (both runs), EXPORT = SOURCE (MK), SCORES FROM THE PRINTED FIELDS, MASKED FIELDS all PASS; SIGN AGREEMENT and MASKED lines; "
          "MKT HEADER + MKT lines; MK HEADER; MK lines = the lib's; MK SHA; wall time; SITE EXPORT V3 JOB DONE",
          not any(x.startswith("FAIL") for x in gl) and not any(x.startswith("STOP") for x in out) and
          sum(x.startswith("PASS PER-MARKET SUMS") for x in out) == 2 and
          sum(x.startswith("PASS TREND SCORE") for x in out) == 2 and
          sum(x.startswith("PASS ECON SCORE") for x in out) == 2 and
          sum(x.startswith("PASS CARRY / VALUE") for x in out) == 2 and
          sum(x.startswith("PASS SCORE SOURCE") for x in out) == 2 and
          any(x.startswith("PASS V2 FRAME = V2 RUN") for x in out) and
          any(x.startswith("PASS EXPORT = SOURCE (MK)") for x in out) and
          any(x.startswith("PASS MASKED FIELDS") for x in out) and
          any(x.startswith("PASS SCORES FROM THE PRINTED FIELDS") for x in out) and
          any(x.startswith("MASKED | cm_wti | months") for x in out) and
          sum(x.startswith("SIGN AGREEMENT") for x in out) == 10 and X3.MKT_HEADER in out and X3.HEADER in out and
          any(x.startswith("MKT | ") for x in out) and jl == ml and shl == ["MK SHA | %s" % X3.lines_sha(ml)] and
          any(x.startswith("PASS SITE EXPORT V3 GATES") for x in out) and "SITE EXPORT V3 JOB DONE" in out and
          any(x.startswith("wall time") for x in out), [x for x in out if x.startswith(("FAIL", "STOP"))][:3])
    out2 = tail(v2_sha="0" * 64)
    check("job: a v2 frame with another POS SHA -> FAIL V2 FRAME, STOP, no MK / MKT line, no MK SHA, no DONE",
          any(x.startswith("FAIL V2 FRAME = V2 RUN") for x in out2) and
          any(x.startswith("STOP: the site export v3 gates fail") for x in out2) and
          not any(x.startswith(("MK | ", "MKT | ", "MK SHA", "MK HEADER")) for x in out2) and
          "SITE EXPORT V3 JOB DONE" not in out2, out2[-3:])
    sg = copy.deepcopy(GS.SIGNS)
    sg["EQ"]["risk"] *= -1
    proxy_gate = types.SimpleNamespace(**{n: getattr(X3, n) for n in dir(X3) if not n.startswith("__")})
    proxy_gate.gate_econ = lambda mf, a, b: X3.gate_econ(mf, a, b, signs=sg)
    out3 = tail(**{"X3": proxy_gate})
    check("job: an econ gate failure (stock-index risk sign flipped) -> FAIL ECON SCORE, STOP, no MK line",
          any(x.startswith("FAIL ECON SCORE") for x in out3) and any(x.startswith("STOP") for x in out3) and
          not any(x.startswith(("MK | ", "MK SHA")) for x in out3), out3[-3:])

    # ---- the parser on a mock report
    SR.FIRST, SR.LAST = "1975-01", str(E_MOCK)
    rep = os.path.join(tmp, "gm_site_export_v3.txt")
    od = os.path.join(tmp, "site_data")

    def write(lines):
        open(rep, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    write(["=== gm_site_export_v3 ==="] + out + ["=== END === 1s"])
    with contextlib.redirect_stdout(io.StringIO()):
        r0 = SR.main(["x", rep, od])
    gz = os.path.join(od, "rules_detail.csv.gz")
    b1 = open(gz, "rb").read()
    rows_csv = list(csv.reader(io.StringIO(gzip.decompress(b1).decode("utf-8"))))
    mk_csv = list(csv.reader(open(os.path.join(od, "rules_markets.csv"), encoding="utf-8")))
    with contextlib.redirect_stdout(io.StringIO()):
        SR.main(["x", rep, od])
    b2 = open(gz, "rb").read()
    m = dict(zip(rows_csv[0], rows_csv[100]))
    check("parser: mock report -> rules_detail.csv.gz (columns month, period, market + the 21 fields; one row per MK "
          "line; values = the MK line strings; gzip identical on a rerun) and rules_markets.csv (market, type, country, "
          "4 signs)",
          r0 == 0 and tuple(rows_csv[0]) == SR.COLUMNS and len(rows_csv) == 1 + len(ml) and
          [m[f] for f in SR.FIELDS] == ml[99].split(" | ")[4:] and b1 == b2 and
          tuple(mk_csv[0]) == SR.MKT_COLUMNS and len(mk_csv) - 1 == len({x[2] for x in rows}) and
          len(SR.COLUMNS) == 24, (rows_csv[0][:5], len(rows_csv), len(ml)))
    refusals = []

    def resha(L):
        j = [i for i, x in enumerate(L) if x.startswith("MK SHA | ")][0]
        L[j] = "MK SHA | %s" % X3.lines_sha([x for x in L if x.startswith("MK | ")])
    for mod in ("stop", "gates", "done", "sha", "fields", "early", "late", "last", "market", "number", "default"):
        L = ["=== gm_site_export_v3 ==="] + list(out)
        i = L.index(ml[200])
        if mod == "stop":
            L.append("STOP: x")
        elif mod == "gates":
            L = [x for x in L if not x.startswith("PASS SITE EXPORT V3 GATES")]
        elif mod == "done":
            L.remove("SITE EXPORT V3 JOB DONE")
        elif mod == "sha":
            L[i] = L[i].replace(" | design | ", " | design | x", 1)
        elif mod == "fields":
            L[i] = L[i] + " | "
            resha(L)
        elif mod == "early":
            L[L.index(ml[0])] = ml[0].replace(str(ml[0].split(" | ")[1]), "1974-12", 1)
            resha(L)
        elif mod == "late":
            L[L.index(ml[-1])] = ml[-1].replace(str(E_MOCK), "2016-11", 1).replace(" | holdout | ", " | holdout | ")
            resha(L)
        elif mod == "last":
            for x in [x for x in ml if x.split(" | ")[1] == str(E_MOCK)]:
                L.remove(x)
            resha(L)
        elif mod == "market":
            L = [x for x in L if not x.startswith("MKT | %s |" % ml[200].split(" | ")[3])]
        elif mod == "number":
            p = ml[200].split(" | ")
            p[4 + list(X3.FIELDS).index("r12")] = "+1"
            p[4 + list(X3.FIELDS).index("flags")] = ""
            L[i] = " | ".join(p)
            resha(L)
        elif mod == "default":
            SR.FIRST, SR.LAST = "1975-01", "2026-09"
        write(L)
        shutil.rmtree(od, ignore_errors=True)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = SR.main(["x", rep, od])
        refusals.append(rc == 1 and buf.getvalue().startswith("REFUSED") and not os.path.exists(gz))
        SR.FIRST, SR.LAST = "1975-01", str(E_MOCK)
    SR.FIRST, SR.LAST = "1975-01", "2026-09"
    check("parser refuses (nothing written): a STOP line; no gates line; no DONE line; a changed MK line (MK SHA); a "
          "wrong field count; a month before 1975-01; a month after LAST; a last month other than LAST; a market not in "
          "the MKT table; a direction in a field not flagged; with the registered defaults (to 2026-09) the mock window",
          all(refusals) and (SR.FIRST, SR.LAST) == ("1975-01", "2026-09"), refusals)

    # ---- the job in a PC layout: STOP paths and pins
    pins = dict(re.findall(r'"([a-z_0-9]+\.py)": "([0-9a-f]{64})"', src))
    lib0 = os.path.join(REPO, "tools", "bbgq", "lib")
    check("site export v3 job: LIB_SHA pins the repo holdout.py, site_export.py, repairs.py, site_export2.py and "
          "site_export3.py", sorted(pins) == ["holdout.py", "repairs.py", "site_export.py", "site_export2.py",
                                              "site_export3.py"] and
          all(pins[n] == HO.file_sha(os.path.join(lib0, n)) for n in pins), pins)
    pc = os.path.join(tmp, "pc")
    lib = os.path.join(pc, "lib")
    shutil.copytree(os.path.join(REPO, "gm"), os.path.join(lib, "gm"), ignore=shutil.ignore_patterns("__pycache__",
                                                                                                    "site_data"))
    for fn in os.listdir(lib0):
        if fn.endswith(".py"):
            shutil.copy(os.path.join(lib0, fn), lib)
    for fn in ("lsegdata.py", "lseg_rules.py"):
        shutil.copy(os.path.join(REPO, "tools", "lseg", fn), lib)
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), lib)
    pw = os.path.join(pc, "work")
    os.makedirs(pw)
    os.makedirs(os.path.join(pc, "results"))

    def job_run():
        env = dict(os.environ, BBG_WORK=pw, RESULTS_DIR=os.path.join(pc, "results"))
        env.pop("PYTHONPATH", None)
        r = subprocess.run([sys.executable, job], cwd=pc, capture_output=True, text=True, env=env, timeout=600)
        return r.stdout + r.stderr
    o1 = job_run()
    shutil.copy(HS.FREEZE, lib)
    HS_write_marker(pw, blk)
    xp = os.path.join(lib, "site_export3.py")
    keep = open(xp, "rb").read()
    open(xp, "ab").write(b"\n# changed\n")
    o2 = job_run()
    open(xp, "wb").write(keep)
    o3 = job_run()
    shutil.copy(REPORT, os.path.join(pc, "results", "gm_holdout_v1.txt"))
    o4 = job_run()
    outs = (o1, o2, o3, o4)
    check("site export v3 job STOPs: no freeze record; a changed site_export3.py (its pin); no holdout report; with it, "
          "the pins, the report and the book reference pass and it stops at the A2 report (nothing read); no unlock, no "
          "MK line anywhere",
          "STOP: lib\\%s not found" % HO.FREEZE_NAME in o1 and "FAIL lib site_export3.py" in o2 and
          "STOP: lib file differs" in o2 and "does not hold the registered holdout report lines" in o3 and
          "PASS lib site_export3.py" in o4 and "PASS book reference" in o4 and
          "STOP: the gm_a2_v1 report is not usable" in o4 and
          not any(("SITE EXPORT V3 UNLOCK" in o) or re.search(r"^MK ", o, re.M) for o in outs),
          [o[-300:] for o in outs])
    pyc = [os.path.join(dp, fn) for dp, _d, fs in os.walk(lib) for fn in fs if fn.endswith(".pyc")]
    check("site export v3 job: no .pyc written in lib; the marker in the PC work dir is unchanged by the job",
          not pyc and SE.read_marker(HO.marker_path(pw))[1] == blk, pyc[:3])


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("SITE EXPORT3 SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
