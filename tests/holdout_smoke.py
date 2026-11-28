"""Smoke test of the one-time holdout code (tools/bbgq/lib/holdout.py, job tools/bbgq/jobs/gm_holdout_v1.py;
gm/CHANGES.md "Holdout run (one time)", 2026-11-28) on SYNTHETIC panels only: a mock gm loader set (invented returns,
1970-2016), invented card inputs, no cache, no market data, no real panel. Nothing here reads a real value after 2010.

Checks:
  unlock        the real freeze record unlocks in an empty work dir; a changed copy, a missing file or an existing
                marker refuse; every data path refuses without the token; the marker is created once (exclusive)
  still sealed  after an unlock: gm.book.run, gm.execution.run_k1, a1_panel.free_inputs, card_inputs.Inputs and
                b2_batch.card_inputs_view still end at 2010-12; no module seal constant changed
  freeze        check_freeze finds a changed item and passes the record's own items
  panel         the holdout build = the A1 panel on the design months (R, every signal); a changed A1 value fails;
                the extension cells are copied; values after 2010 exist
  books         unsealed = sealed on the design months (positions, k = 0 to 2010-12, k = 1 to 2010-11); 2010-12 k = 1
                differs by the holding cut
  cards         holdout.card4_r1 on the sealed view = b2_batch card 4 R1 exactly; unsealed card nets = sealed to
                2010-11; card 4 R1 has windows after 2010
  truncation    PASS at a design and a holdout date; a look-ahead signal FAILS
  window        the rule's four conditions, gaps, the 120-month and 2022 stops
  criteria      by hand: Sharpe, worst fall from 1, correlation, 2022, quarters (complete / partial), Q1, Q2, the
                verdict words, the expected Sharpe (both branches, floor)
  printing      report lines: six CRITERION lines, one verdict, quarter rows, pods under 60 months as count and sign,
                no number with 5 or more decimals
  job           STOP paths in a PC layout (no freeze record, a changed one, marker present, changed holdout.py); the
                registered holdout.py passes its pin; no .pyc
python3 tests/holdout_smoke.py      (also run from tests/run_tests.py)
"""
import hashlib
import json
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
sys.path[:0] = [REPO, os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "lseg"), HERE]

import a1_panel as A1  # noqa: E402
import b2_batch as B2  # noqa: E402
import card_inputs as CIN  # noqa: E402
import diag_preb as DP  # noqa: E402
import gm_engine as GE  # noqa: E402
import holdout as HO  # noqa: E402
from gm import book as B  # noqa: E402
from gm import config as CF  # noqa: E402
from gm import execution as EX  # noqa: E402
from gm import seal as SL  # noqa: E402

P = lambda s: pd.Period(s, "M")  # noqa: E731
FREEZE = os.path.join(REPO, "docs", "research", "registration", HO.FREEZE_NAME)
END = "2016-12"
MK = ["eq_us_spx", "eq_gb_ftse", "eq_jp_nikkei", "eq_de_dax", "bd_us_10y", "bd_us_5y", "bd_us_2y", "bd_de_10y",
      "st_de_2y", "fx_jpy", "fx_gbp", "fx_aud", "fx_cad", "cm_wti", "cm_gold", "cm_copper", "cm_natgas"]
DCOLS = ["eq_us_spx", "eq_gb_ftse", "bd_us_10y", "bd_us_2y", "fx_jpy", "fx_gbp", "cm_wti", "cm_gold"]


# --------------------------------------------------------------------------------------------------- mock gm loaders
def mock_M(seed=21, lookahead=False):
    """A module set shaped like gm_engine.gm_modules(): loaders return invented series to END; P.build / DL.build /
    signals read the loaders at call time, so gm_engine.Cut cuts them exactly as it cuts gm."""
    rng = np.random.default_rng(seed)
    grid = pd.period_range("1960-01", END, freq="M")
    n = len(grid)
    common = rng.normal(0, 0.02, n)
    raw = {}
    for k in MK:
        x = pd.Series(0.6 * common + rng.normal(0.003, 0.03, n), index=grid)
        x[x.index < P("1970-01")] = np.nan
        raw[k] = x
    raw["cm_wti"][raw["cm_wti"].index < P("1985-02")] = np.nan
    raw["cm_natgas"][raw["cm_natgas"].index < P("1994-02")] = np.nan
    days = pd.bdate_range("1970-01-02", "2016-12-30")
    daily = {c: pd.Series(rng.normal(0, 0.008, len(days)), index=days) for c in DCOLS}
    daily["cm_wti"][daily["cm_wti"].index < pd.Timestamp("1985-01-01")] = np.nan
    daily["cm_gold"][daily["cm_gold"].index < pd.Timestamp("2000-01-01")] = np.nan
    daily["^GSPC"] = pd.Series(np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(days)))) * 100, index=days)

    Pm = types.SimpleNamespace()
    Pm._csv = lambda name: raw[name].copy()
    for nm in ("_month_end", "msci_gross_local", "french_country_usd", "eia_curve", "_pinksheet"):
        setattr(Pm, nm, lambda *a, **k: None)
    Pm.french_rf_mkt = lambda *a, **k: (pd.Series(0.004, index=grid), pd.Series(0.006, index=grid))

    def p_build():
        R = pd.DataFrame({k: Pm._csv(k) for k in MK})
        rf, _m = Pm.french_rf_mkt()
        return R, None, None, rf
    Pm.build = p_build
    DLm = types.SimpleNamespace()
    DLm._daily_csv = lambda name: daily[name].copy()
    DLm.cb_daily = lambda *a, **k: None
    DLm.build = lambda: pd.DataFrame({c: DLm._daily_csv(c) for c in DCOLS})
    DLm.yahoo_daily = lambda sym: DLm._daily_csv(sym)
    Gm = types.SimpleNamespace(_SDMX={}, _PIT={})
    for nm in ("oecd_sdmx", "_french_mkt"):
        setattr(Gm, nm, lambda *a, **k: pd.Series(1.0, index=grid))
    for nm in ("_dallas", "_oecd_rev"):
        setattr(Gm, nm, lambda *a, **k: pd.Series([1.0], index=pd.PeriodIndex([P("1990-01")])))

    def econ(R):
        g = Gm.oecd_sdmx("x").reindex(R.index)            # a loader read inside the signal (cut by Cut)
        z = (R.rolling(12, min_periods=12).mean() / R.rolling(36, min_periods=24).std()).mul(g, axis=0)
        if lookahead:
            z = z.shift(-1)
        return np.tanh(z / 2).where(R.notna())
    Gm.econ_scores = econ
    Gm.equity_dy = lambda lag=0: pd.DataFrame({"eq_us_spx": 0.02}, index=grid)
    Gm.carry_values = lambda R: R.rolling(6, min_periods=6).mean().where(R.notna())
    Gm.value_values = lambda R: -R.rolling(60, min_periods=24).sum().where(R.notna())
    Gm.econ_versions = lambda R, shapes: {"sign": np.sign(econ(R))}
    Gm.value_v2 = lambda R: -R.rolling(36, min_periods=24).sum().where(R.notna())
    BBGm = types.SimpleNamespace(_CACHE={}, load=lambda *a, **k: {})
    return {"P": Pm, "G": Gm, "DL": DLm, "BBG": BBGm, "B": B, "CF": CF, "ST": None, "VM": None}


def a1_mock(M):
    """An A1 dict as a1_panel.build makes it: the sealed free panel + backward extension cells (block 1 cm_wti returns
    1980-01..1985-01, signals recomputed; block 2 cm_natgas carry 1990-01..1994-06)."""
    with GE.Cut(M, "2010-12-31"):
        R0 = M["P"].build()[0]
    R0 = SL.cut_inputs(SL.resolve(SL.DESIGN), R0)
    R = R0.copy()
    rng = np.random.default_rng(5)
    ext = pd.period_range("1980-01", "1985-01", freq="M")
    R.loc[ext, "cm_wti"] = rng.normal(0.002, 0.05, len(ext))
    with GE.Cut(M, "2010-12-31"):
        S = A1.signals(M, R)
    S = SL.cut_inputs(SL.resolve(SL.DESIGN), S)
    S = {k: v.copy() for k, v in S.items()}
    cx = pd.period_range("1990-01", "1994-06", freq="M")
    S["C"].loc[cx, "cm_natgas"] = rng.normal(0, 0.01, len(cx))
    added = {("R", "cm_wti"): ("1980-01", "1985-01", len(ext)), ("C", "cm_natgas"): ("1990-01", "1994-06", len(cx))}
    return {"R": R, "S": S, "added": added, "panel_id": "mock"}


def free_sealed(M):
    with GE.Cut(M, "2010-12-31"):
        D = M["DL"].build()
        gspc = M["DL"].yahoo_daily("^GSPC")
    T = SL.resolve(SL.DESIGN)
    return SL.cut_inputs(T, D), SL.cut_inputs(T, gspc)


# --------------------------------------------------------------------------------------------------- card inputs
def _csv(idx, vals):
    return ("date,value\n" + "".join("%s,%.6f\n" % (d.strftime("%Y-%m-%d"), v) for d, v in zip(idx, vals)
                                     if v == v)).encode()


def card_files(seed=7):
    """Invented FRED-like files with the lock's names, realistic through 2016 (no FRED data)."""
    rng = np.random.default_rng(seed)
    m = pd.date_range("1946-01-01", "2016-12-01", freq="MS")
    t = np.arange(len(m))

    def mk(vals, start=None):
        s = pd.Series(vals, index=m)
        if start:
            s[s.index < pd.Timestamp(start)] = np.nan
        return s
    ff = np.clip(5 + 4 * np.sin(t / 30.0), 0.1, None)
    gs2 = ff + 0.5 + np.sin(t / 17.0)
    gs10 = gs2 + 1 + np.sin(t / 25.0)
    infl = 4 + 3.5 * np.sin(t / 37.0)
    cpi = np.exp(np.cumsum(infl / 1200.0)) * 30
    pce = np.exp(np.cumsum((infl - 0.5) / 1200.0)) * 15
    m2 = np.exp(np.cumsum((6 + 4 * np.sin(t / 35.0)) / 1200.0)) * 200
    un = 6 + 2.5 * np.sin(t / 45.0)
    f = {"FEDFUNDS.csv": mk(ff, "1954-07-01"), "GS1.csv": mk(ff + 0.3, "1953-04-01"), "GS2.csv": mk(gs2, "1976-06-01"),
         "GS5.csv": mk(gs2 + 0.4 + 0.6 * np.sin(t / 23.0), "1953-04-01"), "GS10.csv": mk(gs10, "1953-04-01"),
         "BAA.csv": mk(gs10 + 2 + 0.6 * np.sin(t / 11.0)),
         "TWEXMMTH.csv": mk(100 * np.exp(np.cumsum(rng.normal(0, 0.02, len(t)))), "1973-01-01"),
         "WTISPLC.csv": mk(20 * np.exp(np.cumsum(rng.normal(0.003, 0.06, len(t))))),
         "research/CPILFESL.csv": mk(cpi, "1957-01-01"),
         "research/CPILFESL_FR.csv": mk(cpi * (1 + rng.normal(0, 0.0003, len(t))), "1996-12-01"),
         "research/UNRATE.csv": mk(un, "1948-01-01"),
         "research/UNRATE_FR.csv": mk(un + rng.normal(0, 0.1, len(t)), "1960-03-01"),
         "research/M2SL.csv": mk(m2, "1959-01-01"), "M2SL.csv": mk(m2 * (1 + rng.normal(0, 0.0005, len(t))), "1980-01-01"),
         "research/PCEPILFE.csv": mk(pce, "1959-01-01"),
         "PCEPILFE.csv": mk(pce * (1 + rng.normal(0, 0.0003, len(t))), "2000-07-01")}
    out = {k: _csv(v.index, v.values) for k, v in f.items()}
    days = pd.bdate_range("1990-01-02", "2016-12-30")
    out["VIXCLS.csv"] = _csv(days, 20 + 8 * np.sin(np.arange(len(days)) / 70.0))
    dtw = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.004, len(days)))), index=days)
    dtw = dtw[dtw.index >= pd.Timestamp("2006-01-02")]
    out["DTWEXBGS.csv"] = _csv(dtw.index, dtw.values)
    out["manifest.json"] = b"{}"
    return out


class LockPatch:
    """Test only: card_inputs.FILES = the invented files' hashes (the real lock is tested in card_inputs' own test)."""

    def __init__(self, files):
        self.files = {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}

    def __enter__(self):
        self.saved = CIN.FILES
        CIN.FILES = self.files
        return self

    def __exit__(self, *a):
        CIN.FILES = self.saved
        return False


# --------------------------------------------------------------------------------------------------- run
def run(check):
    tmp = tempfile.mkdtemp(prefix="holdout_smoke_")
    try:
        _run(check, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _run(check, tmp):
    work = os.path.join(tmp, "work")
    os.makedirs(work)
    # ---- unlock
    check("holdout: the freeze record in the repo has the registered sha256",
          HO.file_sha(FREEZE) == HO.FREEZE_SHA)
    msgs = []
    tok = HO.Unlock(FREEZE, work, msgs.append)
    check("holdout unlock: the registered freeze record unlocks, one logged line",
          len(msgs) == 1 and msgs[0].startswith("HOLDOUT UNLOCK | %s | freeze sha256 %s" % (HO.VERSION, HO.FREEZE_SHA[:16])))
    bad = os.path.join(tmp, "freeze_changed.json")
    open(bad, "wb").write(open(FREEZE, "rb").read() + b" ")
    refused = []
    for path in (bad, os.path.join(tmp, "none.json")):
        try:
            HO.Unlock(path, work, lambda x: None)
            refused.append(False)
        except HO.FreezeMismatch:
            refused.append(True)
    check("holdout unlock: a changed or missing freeze record refuses (FreezeMismatch)", all(refused), refused)
    M = mock_M()
    a1 = a1_mock(M)
    files = card_files()
    locked = []
    for fn, args in ((HO.build, (M, a1, None)), (HO.run, ({}, CF.A1_INCUMBENT, None)),
                     (HO.card_inputs_open, (files, None)), (HO.card_view, ({}, None, None)),
                     (HO.truncation, (M, a1, files, None, None, None, None, (), print))):
        try:
            fn(*args)
            locked.append(False)
        except HO.HoldoutLocked:
            locked.append(True)
    fake = types.SimpleNamespace(freeze_sha=HO.FREEZE_SHA)
    try:
        HO.build(M, a1, fake)
        locked.append(False)
    except HO.HoldoutLocked:
        locked.append(True)
    check("holdout: every data path refuses without the Unlock token (also an object that only carries the sha)",
          all(locked), locked)

    # ---- still sealed for every other caller (after an unlock exists)
    seals = (CF.SEAL_END, str(CIN.SEAL.date()), str(B2.SEAL.date()), str(DP.SEAL.date()), A1.SEAL)
    with GE.Cut(M, "2099-12-31"):
        Rf = M["P"].build()[0]
    Df = M["DL"].build()
    gf = M["DL"].yahoo_daily("^GSPC")
    with GE.Cut(M, "2099-12-31"):
        Sf = A1.signals(M, Rf)
    bkd = B.run(Rf, cfg=CF.A1_INCUMBENT, daily=Df, S=Sf)
    k1d = EX.run_k1(Rf, CF.A1_INCUMBENT, Df, Sf)
    fi = A1.free_inputs(M)
    with LockPatch(files):
        ci_sealed = CIN.Inputs(files)
    last_ci = ci_sealed.m("GS10").last_valid_index()
    view = B2.card_inputs_view(Rf, Df, gf, ci_sealed, pd.DataFrame(index=Rf.index), pd.Series(dtype=float),
                               pd.Series(dtype=float))
    check("holdout: after an unlock, gm.book.run, run_k1, a1_panel.free_inputs, card_inputs and the B2 view still end "
          "at 2010-12 (inputs reach 2016)",
          Rf.index.max() > P("2015-12") and bkd["net"].index.max() == P("2010-12") and
          k1d["net"].index.max() == P("2010-12") and fi["R"].index.max() == P("2010-12") and
          fi["D"].index.max() <= pd.Timestamp("2010-12-31") and last_ci <= P("2011-01") and
          view["R"].index.max() == P("2010-12") and view["days"].max() <= pd.Timestamp("2010-12-31"),
          (bkd["net"].index.max(), last_ci))

    # ---- freeze items
    fr = json.load(open(FREEZE, encoding="utf-8"))
    items = HO.freeze_items(fr)
    found = {k: items[k] for k in ("cfg", "a1_panel_id", "trial_digest", "lib:b2_batch.py", "report:gm_b2_v1.txt")}
    bad_found = dict(found, a1_panel_id="x" * 64, extra=1)
    mm = HO.check_freeze(fr, bad_found)
    check("holdout freeze: the record's own items pass; a changed panel id and an unknown item are mismatches",
          HO.check_freeze(fr, found) == [] and sorted(x[0] for x in mm) == ["a1_panel_id", "extra"] and
          items["judged"] == "77374d7bef" == CF.cfg_hash(CF.A1_INCUMBENT) and
          items["cfg"] == {n: CF.cfg_hash(getattr(CF, n)) for n in ("BASE", "CANDIDATE", "A1_INCUMBENT",
                                                                       "A2_CHALLENGER")} and
          items["engine"] == CF.ENGINE_VERSION, mm)
    import diag_a2 as DG
    dg, nrow, _ = DG.trial_rows_digest(os.path.join(REPO, "gm", "trials.csv"))
    check("holdout freeze: the repo trial log's book / pod rows = the frozen digest (103 rows)",
          (dg, nrow) == (items["trial_digest"], items["trial_rows"]) and nrow == 103, (dg[:16], nrow))
    libs_ok = all(HO.file_sha(os.path.join(REPO, "tools", "bbgq", "lib", k)) == v for k, v in
                  fr["lib_sha256_existing"].items()) and all(
        HO.file_sha(os.path.join(REPO, "tools", "lseg", k)) == v for k, v in
        fr["lib_sha256_lseg_code_imported_not_read"].items())
    rep_ok = all(__import__("postb2").lines_sha(os.path.join(REPO, "tools", "bbgq", "results", k)) == v
                 for k, v in fr["reports_pinned_lines_sha256"].items())
    check("holdout freeze: the frozen lib files and report line hashes = the repo files", libs_ok and rep_ok,
          (libs_ok, rep_ok))
    check("holdout freeze: engine_ref.json and gm code = the frozen hashes",
          HO.file_sha(os.path.join(REPO, "tools", "bbgq", "engine_ref.json")) == items["engine_ref_sha"] and
          GE.gm_code_hashes(os.path.join(REPO, "gm")) == items["gm_files"])

    # ---- the holdout panel
    h = HO.build(M, a1, tok)
    pid = HO.panel_identity(h, a1)
    check("holdout panel = A1 panel on 1975-01..2010-12 (R and E, C, V, E_sign, V2), values after 2010 present, "
          "extension cells copied",
          all(r[1] for r in pid) and len(pid) == 6 and h["R"].index.max() == P(END) and
          h["R"].loc[P("2014-06"), "eq_us_spx"] == h["R"].loc[P("2014-06"), "eq_us_spx"] and
          h["R"].loc[P("1982-03"), "cm_wti"] == a1["R"].loc[P("1982-03"), "cm_wti"] and
          h["S"]["C"].loc[P("1992-01"), "cm_natgas"] == a1["S"]["C"].loc[P("1992-01"), "cm_natgas"],
          [(r[0], r[1], r[3]) for r in pid if not r[1]])
    a1b = {k: (v.copy() if k == "R" else v) for k, v in a1.items()}
    a1b["R"].loc[P("1999-05"), "fx_jpy"] += 1e-9
    check("holdout panel control: an A1 value changed by 1e-9 fails the identity",
          not HO.panel_identity(h, a1b)[0][1])

    # ---- books: unsealed vs sealed
    Ds, gs = free_sealed(M)
    days_s = EX.nyse_days(gspc=gs)
    sealed = {}
    for lab, cfg in (("judged", CF.A1_INCUMBENT), ("BASE", CF.BASE)):
        k1 = EX.run_k1(a1["R"], cfg, Ds, a1["S"], days_s)
        sealed[lab] = {"pos": k1["pos"], "net_k1": k1["net"],
                       "net_k0": B.run(a1["R"], cfg=cfg, daily=Ds, S=a1["S"])["net"]}
    hb = {}
    for lab, cfg in (("judged", CF.A1_INCUMBENT), ("BASE", CF.BASE)):
        k1 = HO.run(h, cfg, tok)
        hb[lab] = {"pos": k1["pos"], "net_k1": k1["net"], "net_k0": HO.run(h, cfg, tok, "k0")["net"], "bk": k1}
    ids = HO.book_identity(hb["judged"], sealed["judged"], "judged") + HO.book_identity(hb["BASE"], sealed["BASE"],
                                                                                       "BASE")
    d12 = abs(hb["judged"]["net_k1"][P("2010-12")] - sealed["judged"]["net_k1"][P("2010-12")])
    check("holdout books: unsealed = sealed on the design months (judged book and BASE; positions, k0 to 2010-12, k1 to "
          "2010-11); the 2010-12 k = 1 return differs (holding cut); returns after 2010 exist",
          all(r[1] for r in ids) and d12 > 1e-9 and hb["judged"]["net_k1"].loc[P("2011-01"):P("2016-11")].notna().all(),
          [(r[0], r[3], r[4]) for r in ids if not r[1]] + [d12])

    # ---- cards
    with LockPatch(files):
        ci_o = HO.card_inputs_open(files, tok)
        ci_s = CIN.Inputs(files)
    inp_s = HO.card_view_sealed(a1["R"], Ds, gs, ci_s, days_s)
    rules_s = B2.card_rules(inp_s)
    card_s = {n: B2.rule_run(rules_s[n], inp_s)["net"] for n in HO.CARDS}
    c4 = HO.card4_r1(inp_s)["net"]
    ok4 = HO.same(c4.loc[c4.index >= HO.DESIGN_START], card_s["card 4 R1"], HO.DESIGN_END)
    check("holdout card 4 R1: own windows on the sealed view = b2_batch card 4 R1 net exactly (432 months)",
          ok4[0] and ok4[1] == 432 and float(card_s["card 4 R1"].abs().sum()) > 0, ok4)
    cv = HO.card_view(h, ci_o, tok)
    cn, held, _r = HO.card_nets(cv)
    cid = [(n,) + HO.same(cn[n], card_s[n], HO.K1_CMP_END, first=card_s[n].index[0]) for n in HO.CARDS]
    post = {n: float(cn[n].loc[P("2011-01"):P("2016-11")].abs().sum()) for n in HO.CARDS}
    check("holdout cards: unsealed nets = sealed B2 nets to 2010-11 for the four rules; card inputs read after 2010; "
          "card 4 R1 and the monthly rules earn after 2010",
          all(r[1] for r in cid) and ci_o.m("GS10").last_valid_index() >= P("2016-12") and post["card 4 R1"] > 0 and
          sum(v > 0 for v in post.values()) >= 3, [(r[0], r[3], r[4]) for r in cid] + [post])
    w4 = held["card 4 R1"].loc[P("2011-01"):P("2016-12")]
    check("holdout card 4 R1: held only in the Oct-Jan windows after 2010",
          w4.any() and not w4[[p for p in w4.index if p.month in (3, 4, 5, 6, 7, 8, 9)]].any())
    check("holdout: no module seal constant changed by the holdout paths",
          (CF.SEAL_END, str(CIN.SEAL.date()), str(B2.SEAL.date()), str(DP.SEAL.date()), A1.SEAL) == seals ==
          ("2010-12-31",) * 5)

    # ---- compute + report on the mock (window forced: the mock ends before 2022, so the job would stop there)
    J = CF.A1_INCUMBENT
    bkm = {"k1": hb["judged"]["bk"], "k0": HO.run(h, J, tok, "k0"), "d1": HO.run(h, J, tok, "k0", delay=1),
           "x2": HO.run(h, J, tok, cost_mult=2.0)}
    bbm = {"k1": hb["BASE"]["bk"], "k0": HO.run(h, CF.BASE, tok, "k0")}
    winf = {"E": P("2016-11"), "n": 71, "cover": 17, "base": 17, "early": [], "problems": []}
    resm = HO.compute(h, tok, bkm, bbm, cn, held, winf, os.path.join(REPO, "gm", "trials.csv"), 1.439)
    lm = HO.report(resm)
    tm = "\n".join(lm)
    pod_ok = all(resm["pods"][p]["all"]["n"] == 71 for p in HO.PODS)
    x2_lower = resm["variants"][2][1]["value"]["C1"] < resm["crit"]["value"]["C1"]
    ex_ = resm["expected"]
    want_ex = 1.439 - ex_["book_only"]["inflation"]
    want_ex = max(0.0, want_ex if ex_["passed"] else min(want_ex, resm["crit"]["value"]["C1"]))
    exp_ok = abs(ex_["expected"] - want_ex) < 1e-12 and not ex_["passed"] and ex_["expected"] == 0.0
    check("holdout compute on the mock: pods alone over 71 months, D5 at 5 delays, costs x2 below costs x1, P4 and "
          "flags present, expected Sharpe from the frozen trial log's 'book' rows (+0.26 -> design minus it; all rows +1.78 as "
          "context), report lines formed",
          pod_ok and len(resm["d5"]) == 5 and x2_lower and resm["p4"]["n"] == 71 and set(resm["flags"]) <= set(
              range(2011, 2017)) and abs(resm["expected"]["si"]["inflation"] - 1.785) < 0.01 and
          abs(resm["expected"]["book_only"]["inflation"] - 0.256) < 0.01 and resm["expected"]["book_only"]["n"] == 40 and
          exp_ok and
          "over the 'book' rows (40 rows" in tm and "context, not used: all 102 book / pod rows, inflation +1.78" in tm and
          "POD | econ alone" in tm and "D5 | Economic trend" in tm and "| 2016-20 n 11, sign" in tm and
          sum(1 for z in lm if z.startswith("CARD | ")) == 4 and not re.search(r"\d\.\d{5,}", tm),
          (pod_ok, x2_lower, resm["p4"], resm["expected"]["expected"]))
    check("holdout compute: the decisive series is the judged book's k = 1 net on 2011-01..E exactly",
          resm["crit"]["n"] == 71 and abs(resm["crit"]["value"]["C1"] - HO.sharpe(
              hb["judged"]["net_k1"].loc[P("2011-01"):P("2016-11")])) < 1e-12)

    # ---- truncation
    out = []
    with LockPatch(files):
        okt = HO.truncation(M, a1, files, tok, h, hb["judged"]["bk"], cn, ("2005-12-31", "2013-12-31"), out.append)
    check("holdout truncation: PASS at a design date and a holdout date (panel, signals, positions, net, four cards)",
          okt and len(out) == 2 and all(x.endswith("| PASS") and "stages 10" in x for x in out), out)
    Mla = mock_M(lookahead=True)
    hla = HO.build(Mla, a1, tok)
    bla = HO.run(hla, CF.A1_INCUMBENT, tok)
    cla, _h, _r = HO.card_nets(HO.card_view(hla, ci_o, tok))
    out2 = []
    with LockPatch(files):
        okc = HO.truncation(Mla, a1, files, tok, hla, bla, cla, ("2013-12-31",), out2.append)
    check("holdout truncation control: a signal that reads next month FAILS (signal E and what depends on it)",
          not okc and "signal E" in out2[0] and out2[0].endswith("FAIL"), out2)
    check("holdout truncation FAIL line prints no value (stage names and 'values differ' only; CHECK_HOLDOUT C6)",
          "values differ" in out2[0] and not re.search(r"\d\.\d+e[+-]\d|\d\.\d{3,}", out2[0]), out2)

    # ---- window
    wm = HO.window_end(h, hb["judged"]["net_k1"])
    check("holdout window on the mock (data to 2016-12-30): E = 2016-11 (needs a day in E+1), stops: before 2022-12",
          wm["E"] == P("2016-11") and any("2022-12" in p for p in wm["problems"]) and wm["n"] == 71 and
          any("120" in p for p in wm["problems"]), wm)
    g = pd.period_range("2009-01", "2024-03", freq="M")
    Rw = pd.DataFrame(0.01, index=g, columns=["eq_us_spx"] + ["m%d" % i for i in range(9)])
    dw = pd.bdate_range("2009-01-02", "2024-02-29")
    net = pd.Series(0.01, index=g)
    w1 = HO.window_end({"R": Rw, "days": dw}, net)
    Rw2 = Rw.copy()
    Rw2.loc[P("2023-12"):, ["m0", "m1"]] = np.nan                  # 8 of 10 markets: below 90%
    w2 = HO.window_end({"R": Rw2, "days": dw}, net)
    Rw3 = Rw.copy()
    Rw3.loc[P("2024-01"), "eq_us_spx"] = np.nan
    w3 = HO.window_end({"R": Rw3, "days": dw}, net)
    n4 = net.copy()
    n4[P("2015-03")] = np.nan
    w4_ = HO.window_end({"R": Rw, "days": dw}, n4)
    Rw5 = Rw.copy()
    Rw5.loc[P("2023-12"):, "m0"] = np.nan                          # 9 of 10 markets: exactly 90%, kept
    w5 = HO.window_end({"R": Rw5, "days": pd.bdate_range("2009-01-02", "2024-03-29")}, net)
    check("holdout window rule: E needs a day in E+1 (2024-01), 90% coverage (-> 2023-11), the S&P return (-> 2023-12), "
          "no book gaps (stop); early-ending markets listed",
          w1["E"] == P("2024-01") and not w1["problems"] and w1["n"] == 157 and w2["E"] == P("2023-11") and
          w3["E"] == P("2023-12") and w4_["problems"] and "missing" in w4_["problems"][0] and w2["early"] == [] and
          w5["E"] == P("2024-02") and w5["early"] == [("m0", "2023-11")] and w5["cover"] == 9,
          (w1, w2["E"], w3["E"], w4_["problems"], w5))

    # ---- criteria by hand
    gx = pd.period_range("2011-01", "2023-10", freq="M")
    rng = np.random.default_rng(3)
    x = pd.Series(rng.normal(0.006, 0.029, len(gx)), index=gx)
    spx = pd.Series(rng.normal(0.005, 0.04, len(gx)), index=gx) + 0.3 * x
    cr = HO.criteria(x, spx)
    v = x.to_numpy()
    sr = v.mean() / v.std(ddof=1) * np.sqrt(12)
    idx = np.concatenate([[1.0], np.cumprod(1 + v)])
    dd = (idx / np.maximum.accumulate(idx) - 1).min()
    y22 = np.prod(1 + x.loc[P("2022-01"):P("2022-12")].to_numpy()) - 1
    qs = [np.prod(1 + v[i:i + 3]) - 1 for i in range(0, 153, 3)]
    check("holdout criteria by hand: Sharpe, worst fall from 1, correlation, 2022, 51 complete quarters + 1 partial, "
          "Q1 share, Q2 minimum",
          abs(cr["value"]["C1"] - sr) < 1e-12 and abs(cr["value"]["C2"] - dd) < 1e-12 and
          abs(cr["value"]["C3"] - np.corrcoef(v, spx.to_numpy())[0, 1]) < 1e-12 and abs(cr["value"]["C4"] - y22) < 1e-12
          and len(cr["quarters"]) == 51 and list(cr["partial"].index) == [pd.Period("2023Q4", "Q")] and
          abs(cr["value"]["Q1"] - np.mean(np.array(qs) > 0)) < 1e-12 and abs(cr["value"]["Q2"] - min(qs)) < 1e-12,
          cr["value"])
    y = pd.Series([-0.05, 0.10], index=pd.period_range("2011-01", "2011-02", freq="M"))
    check("holdout worst fall counts the starting level as a peak (first month -5%: -5%, not 0)",
          abs(HO.maxdd1(y) + 0.05) < 1e-12)
    ok = {k: True for k, _l, _b in HO.CRIT}
    check("holdout verdict words", HO.verdict(ok) == "HOLDOUT VERDICT PASS (6 of 6 criteria)" and
          HO.verdict(dict(ok, C4=False, Q2=False)) == "HOLDOUT VERDICT FAIL (4 of 6 criteria; failed: C4, Q2)")

    def crit_of(series):
        return HO.criteria(series, pd.Series(0.0, index=series.index) + np.linspace(0, 1, len(series)))["pass"]
    base = pd.Series(0.004, index=gx)
    b1 = base.copy()
    b1[P("2022-03")] = -0.20
    b2 = base.copy()
    b2.loc[P("2015-01"):P("2015-03")] = -0.05                         # quarter -14.3%
    g48 = pd.period_range("2011-01", "2022-12", freq="M")             # 48 complete quarters
    b3 = pd.Series(np.where(np.arange(len(g48)) % 6 < 3, -0.002, 0.003), index=g48)   # half the quarters negative
    c_b1, c_b2, c_b3 = crit_of(b1), crit_of(b2), crit_of(b3)
    check("holdout criteria thresholds: a -20% month in 2022 fails C4 and Q2 (and C2 passes: -20% > -25%); a -14.3% "
          "quarter fails Q2 only; quarters alternating negative / positive: Q1 at exactly 50% passes",
          not c_b1["C4"] and not c_b1["Q2"] and c_b1["C2"] and not c_b2["Q2"] and c_b2["Q1"] and c_b2["C4"] and
          c_b3["Q1"] and HO.criteria(b3, pd.Series(np.linspace(0, 1, len(g48)), index=g48))["value"]["Q1"] == 0.5, (c_b1, c_b2, c_b3))
    qv = HO.quarter_view(pd.Series([0.01, -0.01, -0.02, -0.01, 0.03, 0.02],
                                   index=pd.period_range("2011Q1", "2012Q2", freq="Q")))
    check("holdout quarterly view: rolling 4-quarter share and the longest losing run",
          qv["losing_run"] == 3 and qv["r4_n"] == 3 and abs(qv["r4_share"] - 1 / 3) < 1e-12, qv)
    si = {"n": 102, "mean": 0.656, "sd": 0.703, "z": 2.54, "inflation": 1.78}
    bo = {"n": 40, "mean": 1.482, "sd": 0.117, "z": 2.19, "inflation": 0.26}
    e1 = HO.expected_sharpe(1.439, si, bo, 0.8, True)
    e2 = HO.expected_sharpe(1.439, si, bo, 0.5, False)
    e3 = HO.expected_sharpe(1.439, si, bo, 1.5, False)
    e4 = HO.expected_sharpe(1.439, si, dict(bo, inflation=1.6), -0.2, False)
    check("holdout expected Sharpe (addendum 2): the 'book' rows' inflation decides, not the all-rows one: PASS design "
          "minus 0.26; FAIL the lower of that and the holdout; floored at 0",
          abs(e1["expected"] - (1.439 - 0.26)) < 1e-12 and abs(e2["expected"] - 0.5) < 1e-12 and
          abs(e3["expected"] - (1.439 - 0.26)) < 1e-12 and e4["expected"] == 0.0, (e1, e2, e3, e4))

    # ---- printing
    res = {"window": {"E": P("2023-10"), "n": len(gx), "cover": 60, "base": 61, "early": [("bd_x", "2023-07")]},
           "crit": cr, "base_crit": HO.criteria(x * 0.8, spx)}
    res["variants"] = [("A2-final k = 0", HO.criteria(x * 0.9, spx)), ("BASE gm-1.2.4 k = 1", res["base_crit"])]
    res["book_eras"] = HO.eras_of(x, P("2023-10"))
    res["pods"] = {p: {"all": HO.stat_block(x), "eras": HO.eras_of(x, P("2023-10"))} for p in HO.PODS}
    short = x.loc[P("2019-01"):]
    res["pods"]["value"] = {"all": HO.stat_block(short), "eras": HO.eras_of(short, P("2023-10"))}
    res["d5"] = [(d, HO.stat_block(x)) for d in HO.DELAYS]
    res["p4"] = {"book": 0.5, "hedged": 0.4, "n": len(gx)}
    res["flags"] = {2011: 0.012, 2012: 0.0}
    res["cards"] = {n: {"all": HO.stat_block(x), "eras": HO.eras_of(x, P("2023-10")), "held": 40} for n in HO.CARDS}
    res["expected"] = e1
    lines = HO.report(res)
    txt = "\n".join(lines)
    nq = sum(1 for z in lines if z.startswith("QUARTER |"))
    check("holdout report: six CRITERION lines, one verdict line, 52 quarter rows (51 + partial) with book and BASE, "
          "a pod under 60 months as count and sign, the C19 and RULE 5 lines, no number with 5+ decimals",
          sum(1 for z in lines if z.startswith("CRITERION ")) == 6 and
          sum(1 for z in lines if z.startswith("HOLDOUT VERDICT ")) == 1 and nq == 52 and "(partial" in txt and
          "POD | value alone" in txt and "n 58, sign" in txt and "CONTEXT (register C19" in txt and
          "RULE 5 |" in txt and not re.search(r"\d\.\d{5,}", txt) and "2021-01..2023-10" in txt, (nq,))
    tr = HO.trial_row(res, CF.ENGINE_VERSION)
    check("holdout trial row: family holdout (not book / pod), freeze sha and verdict in the note",
          tr["family"] == "holdout" and HO.FREEZE_SHA[:16] in tr["note"] and "HOLDOUT VERDICT" in tr["note"])

    # ---- precise decisive values (CHECK_HOLDOUT M4), two-sided comparison (C2), flat cells (C3)
    vv = dict(cr["value"], C1=0.2996, C3=0.30004, Q2=-0.12504, Q1=0.5, C2=-0.2499, C4=0.0001)
    cr_b = dict(cr, value=vv)
    cr_b["pass"] = {"C1": False, "C2": True, "C3": False, "C4": True, "Q1": True, "Q2": False}
    lb = HO.report(dict(res, crit=cr_b))
    cl = {z.split(" | ")[0]: z for z in lb if z.startswith("CRITERION ")}
    trb = HO.trial_row(dict(res, crit=cr_b), CF.ENGINE_VERSION)
    check("holdout criterion lines print C1 / C3 to 4 decimals and percentages to 3, so a value near its bar never "
          "reads as the other side; the trial-row note too",
          "| 0.2996 | bar >= 0.3 | FAIL" in cl["CRITERION C1"] and "| 0.3000 | bar <= 0.3 | FAIL" in cl["CRITERION C3"]
          and "| -12.504% | bar > -12.5% | FAIL" in cl["CRITERION Q2"] and "| 50.000% |" in cl["CRITERION Q1"] and
          "| -24.990% |" in cl["CRITERION C2"] and "| +0.010% |" in cl["CRITERION C4"] and "C1 0.2996" in trb["note"]
          and "Q2 -12.504%" in trb["note"], list(cl.values()))
    sa = pd.DataFrame({"a": [1.0, 2.0]}, index=pd.period_range("2001-01", "2001-02", freq="M"))
    sb = sa.assign(b=[1.0, 1.0])
    sc = pd.concat([sa, pd.DataFrame({"a": [3.0]}, index=pd.period_range("2001-03", "2001-03", freq="M"))])
    check("holdout same() compares on the union: a column or a month in one frame only is a mismatch",
          HO.same(sa, sa, P("2001-12"))[0] and not HO.same(sa, sb, P("2001-12"))[0] and
          not HO.same(sa, sc, P("2001-12"))[0] and HO.same(sa, sc, P("2001-02"))[0])
    fl = HO.stat_block(pd.Series(0.0, index=pd.period_range("2011-01", "2015-12", freq="M")))
    check("holdout a flat cell over >= 13 months prints 'flat (n)', not a Sharpe", HO.sr_cell(fl) == "flat (60)",
          HO.sr_cell(fl))

    # ---- marker
    mp = tok.mark(lines)
    try:
        tok.mark("again")
        twice = False
    except FileExistsError:
        twice = True
    try:
        HO.Unlock(FREEZE, work, lambda z: None)
        after = False
    except HO.MarkerExists:
        after = True
    body = open(mp, encoding="utf-8").read().splitlines()
    check("holdout marker: written once (exclusive), names the freeze sha256 and holds every report line after its "
          "header (lines_sha of the body = the recorded sha; CHECK_HOLDOUT M1); a second unlock refuses (MarkerExists)",
          os.path.basename(mp) == "holdout_done_%s.txt" % HO.FREEZE_SHA and twice and after and
          HO.FREEZE_SHA in body[0] and body[1:] == lines and HO.lines_sha(body[1:]) in body[0] and
          ("lines %d" % len(lines)) in body[0])

    # ---- job STOP paths
    job = os.path.join(REPO, "tools", "bbgq", "jobs", "gm_holdout_v1.py")
    src = open(job, encoding="utf-8").read()
    pin = re.search(r'LIB_SHA = \{"holdout.py": "([0-9a-f]{64})"\}', src)
    check("holdout job: LIB_SHA pins the repo holdout.py",
          pin is not None and pin.group(1) == HO.file_sha(os.path.join(REPO, "tools", "bbgq", "lib", "holdout.py")))
    pc = os.path.join(tmp, "pc")
    lib = os.path.join(pc, "lib")
    shutil.copytree(os.path.join(REPO, "gm"), os.path.join(lib, "gm"), ignore=shutil.ignore_patterns("__pycache__"))
    for f in os.listdir(os.path.join(REPO, "tools", "bbgq", "lib")):
        if f.endswith(".py"):
            shutil.copy(os.path.join(REPO, "tools", "bbgq", "lib", f), lib)
    for f in ("lsegdata.py", "lseg_rules.py"):
        shutil.copy(os.path.join(REPO, "tools", "lseg", f), lib)
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), lib)
    os.makedirs(os.path.join(pc, "work"))

    def job_run(**extra):
        env = dict(os.environ, BBG_WORK=os.path.join(pc, "work"), RESULTS_DIR=os.path.join(pc, "results"), **extra)
        env.pop("PYTHONPATH", None)
        r = subprocess.run([sys.executable, job], cwd=pc, capture_output=True, text=True, env=env, timeout=600)
        return r.stdout + r.stderr
    o1 = job_run()
    shutil.copy(FREEZE, lib)
    open(os.path.join(lib, HO.FREEZE_NAME), "ab").write(b"\n")
    o2 = job_run()
    shutil.copy(FREEZE, lib)
    open(HO.marker_path(os.path.join(pc, "work")), "w").write("x")
    o3 = job_run()
    os.remove(HO.marker_path(os.path.join(pc, "work")))
    o4 = job_run()
    hp = os.path.join(lib, "holdout.py")
    open(hp, "a").write("\n# changed\n")
    o5 = job_run()
    shutil.copy(os.path.join(REPO, "tools", "bbgq", "lib", "holdout.py"), hp)
    o6 = job_run(HOLDOUT_TEST_CUTS="")
    o7 = job_run(HOLDOUT_TEST_CUTS="2005-12-31")
    check("holdout job: the test hook HOLDOUT_TEST_CUTS (set, even empty) STOPs before anything is read "
          "(CHECK_HOLDOUT M2)", all("STOP: test hook HOLDOUT_TEST_CUTS is set" in o and "PASS freeze record" not in o
                                    for o in (o6, o7)), [o6[-200:], o7[-200:]])
    check("holdout job STOPs: no freeze record; a changed one (nothing read); marker present ('a second run is not "
          "allowed'); the registered holdout.py passes its pin and the job stops at the reports; a changed holdout.py "
          "stops at its pin",
          "STOP: lib\\%s not found" % HO.FREEZE_NAME in o1 and "STOP: the freeze record is not the registered one" in o2
          and "a second run is not allowed" in o3 and "PASS lib holdout.py" in o4 and
          "STOP: the gm_a2_v1 report is not usable" in o4 and "HOLDOUT UNLOCK" not in o4 and
          "FAIL lib holdout.py" in o5 and "STOP: lib file differs" in o5,
          [o[-300:] for o in (o1, o2, o3, o4, o5)])
    pyc = [os.path.join(dp, f) for dp, _d, fs in os.walk(lib) for f in fs if f.endswith(".pyc")]
    check("holdout job: no .pyc written in lib", not pyc, pyc[:3])


if __name__ == "__main__":
    fails = []

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else " | %s" % (detail,)))
        if not cond:
            fails.append(name)
    run(check)
    print("HOLDOUT SMOKE %s" % ("OK" if not fails else "FAILED: %d" % len(fails)))
    sys.exit(1 if fails else 0)
