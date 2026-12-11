"""Smoke test of the risk candidate gm-3.0.0-risk (tools/gm_risk; gm/CHANGES.md entry of 2026-12-10, items 1-5, 8).

python3 tests/gm_risk_smoke.py           part (a) + the synthetic forms of (b): SYNTHETIC data only (run from
                                         tests/run_tests.py, a few seconds)
python3 tests/gm_risk_smoke.py --full    also (b) on the cached store, (c) truncation at the eight registered cut dates
                                         with the keys on, (d) the 24 reproduction cells against engine_ref.json with
                                         the wrappers installed and the keys off (about 20 minutes)

(a) F1: median with the market itself, min_group, missing stays missing, basket / spread columns and the two-market
    5-year group never floored; F2: the formula with gm.book.cost_bp, the 12-row mean with at least 6 present, strict
    >, the mask on FINAL scores only (carry after X1; R and S untouched), class count n, cs rank with fewer than 3,
    Carry's sign half, final position 0 and a costed exit; F3: the limit on the weighted sum after the per-market cap;
    wrappers removed on exit, also on error; trial rows with family 'risk' leave the frozen digest unchanged.
(b) with the wrappers installed and the keys off every output equals the unwrapped engine bit for bit; with the keys
    on, both position paths give the same family positions.
(c) point in time: with the keys on, inputs cut at each cut date leave every earlier v*, v, F1 / F2 mask, family
    position and position unchanged (end to end, and the book stage alone).
(d) gm_engine.run (BASE, CANDIDATE, sealed, k = 0) with the wrappers installed: 24 of 24 reference items PASS.
Prints only PASS / FAIL lines and counts: no return, Sharpe, volatility or loss of any book.
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (os.path.join(REPO, "tools", "bbgq", "lib"), os.path.join(REPO, "tools", "bbgq"), REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from gm import book as B  # noqa: E402
from gm import config as CF  # noqa: E402
from gm import execution as EX  # noqa: E402
from gm import signals as G  # noqa: E402
from gm import vol as VM  # noqa: E402
from tools.gm_risk import risk as RK  # noqa: E402
from tools.gm_risk import run as RUN  # noqa: E402

TOL = 1e-12


# ------------------------------------------------------------------------------------------------ helpers
def same(a, b, tol=0.0):
    """Frames / series / dicts of them equal (missing pattern and values; tol 0 = bit for bit)."""
    if isinstance(a, dict) or isinstance(b, dict):
        return isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b) and all(same(a[k], b[k], tol) for k in a)
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, (pd.Series, pd.DataFrame)):
        if type(a) is not type(b) or a.shape != b.shape or not a.index.equals(b.index):
            return False
        if isinstance(a, pd.DataFrame) and not a.columns.equals(b.columns):
            return False
        x, y = a.to_numpy(dtype="float64"), b.to_numpy(dtype="float64")
        nx, ny = np.isnan(x), np.isnan(y)
        if not np.array_equal(nx, ny):
            return False
        if tol == 0.0:
            return bool(np.array_equal(x[~nx], y[~ny]))
        return bool(np.all(np.abs(x[~nx] - y[~ny]) <= tol))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return a == b


BOOK_KEYS = ("pos", "gross", "net", "blocks", "turnover", "cost", "fam_pos", "vol", "scenario_scale", "seal",
             "k1_flags", "R_earn", "timing", "part_ret", "part_scaled", "parts")


def book_equal(a, b):
    bad = [k for k in set(a) | set(b) if k != "cfg" and not same(a.get(k), b.get(k))]
    return not bad and set(a) == set(b), bad


def synth_panel(calm_from="1990-01", pinned_fx=True):
    """Synthetic panel with real names. eq_us_spx: no daily data, calm (F2 excludes it) from calm_from; fx_brl: pinned
    (EM currency, F2 line 8%) 1985-2004 (long enough for the hybrid's own 10-year floor to fall below the line); three equity markets so a 'cs' class drops below 3 when one is excluded."""
    rng = np.random.default_rng(17)
    idx = pd.period_range("1975-01", "2016-12", freq="M")
    mk = ["eq_us_spx", "eq_jp_nikkei", "eq_gb_ftse", "bd_us_2y", "st_de_2y", "st_jp_2y", "bd_us_5y", "st_gb_5y",
          "bd_us_10y", "bd_us_30y", "bd_de_10y", "fx_eur", "fx_jpy", "fx_brl", "cm_wti", "cm_natgas", "cm_gold",
          "cm_aqr_ew", "sp_us_2s10s"]
    sd = {k: (0.012 if k.startswith(("bd_", "st_")) else 0.04) for k in mk}
    R = pd.DataFrame({k: rng.normal(0.002, sd[k], len(idx)) for k in mk}, index=idx)
    calm = idx >= pd.Period(calm_from, "M")
    R.loc[calm, "eq_us_spx"] = rng.normal(0.0, 0.0015, calm.sum())
    if pinned_fx:
        pin = (idx >= pd.Period("1985-01", "M")) & (idx <= pd.Period("2004-12", "M"))
        R.loc[pin, "fx_brl"] = rng.normal(0.0, 0.002, pin.sum())
    S = {k: pd.DataFrame(rng.normal(0, 1, (len(idx), len(mk))), index=idx, columns=mk) for k in "ECV"}
    S["E"] = np.tanh(S["E"] / 2)
    days = pd.bdate_range("1980-01-01", "2016-12-31")
    dcols = ["eq_jp_nikkei", "bd_us_10y", "fx_eur", "cm_wti"]
    D = pd.DataFrame(rng.normal(0, 0.009, (len(days), len(dcols))), index=days, columns=dcols)
    gspc = pd.Series(np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(days)))) * 100, index=days)
    return R, S, D, gspc


def cfg_for(cols, f1=False, f2=False, f3=False, **extra):
    """A1_INCUMBENT + the registered rule values, name lists cut to the synthetic columns."""
    ch = dict(extra)
    if f1:
        ch["vol_floor"] = {"ratio": 0.5, "min_group": 3,
                           "groups": {g: [k for k in n if k in cols] for g, n in RK.VOL_FLOOR["groups"].items()}}
    if f2:
        ch["cost_ceiling"] = dict(RK.COST_CEILING)
    if f3:
        ch["gross_weights"] = {k: v for k, v in RK.GROSS_WEIGHTS.items() if k in cols}
    return CF.variant(CF.A1_INCUMBENT, name="smoke", **ch)


# ------------------------------------------------------------------------------------------------ (a)
def part_a(check):
    idx = pd.period_range("2000-01", periods=20, freq="M")
    # ---- F1
    spec = {"ratio": 0.5, "min_group": 3, "groups": {"g3": ["a", "b", "c"], "g2": ["d", "e"], "g4": ["f", "g", "h", "i"]}}
    v = pd.DataFrame({"a": 1.0, "b": 10.0, "c": 12.0, "d": 0.1, "e": 9.0, "f": 1.0, "g": 8.0, "h": np.nan, "i": 10.0,
                      "basket": 0.01}, index=idx)
    v.loc[idx[5], "a"] = np.nan                          # missing stays missing
    v.loc[idx[6], "c"] = np.nan                          # only 2 present in g3 -> no floor
    vs, up = RK.floor_vol(v, spec)
    check("F1 median includes the market itself: a = 0.5 x median(1, 10, 12) = 5 (not 0.5 x median(10, 12) = 5.5)",
          vs.loc[idx[0], "a"] == 5.0 and up.loc[idx[0], "a"])
    check("F1 min_group: two of three present -> unchanged (a 1.0 at the month c is missing)",
          vs.loc[idx[6], "a"] == 1.0 and not up.loc[idx[6], "a"])
    check("F1 missing v stays missing (no position invented)", np.isnan(vs.loc[idx[5], "a"]) and not up.loc[idx[5], "a"])
    check("F1 a group of two is never floored (the 5-year group)", vs["d"].eq(0.1).all() and not up["d"].any())
    check("F1 group of 4 with one missing: median of the 3 present (1, 8, 10) = 8 -> f = 4; h stays missing",
          (vs["f"] == 4.0).all() and vs["h"].isna().all() and (vs["g"] == 8.0).all())
    check("F1 columns outside every group untouched (basket)", (vs["basket"] == 0.01).all())
    check("F1 v* >= v where present, raised only where v < floor", bool((vs.fillna(0) >= v.fillna(0)).all().all()) and
          int(up.sum().sum()) == int(((vs - v).fillna(0) > 0).sum().sum()))
    reg = RK.VOL_FLOOR
    allg = [k for n in reg["groups"].values() for k in n]
    check("F1 registered groups: cm_aqr_ew and the three sp_ columns in no group; 5-year group has 2 members; no "
          "name twice; 62 grouped names",
          not set(RK.UNGROUPED) & set(allg) and len(reg["groups"]["notes_5y"]) == 2 and len(allg) == len(set(allg))
          and len(allg) == 61, len(allg))
    # ---- F2
    vs2 = pd.DataFrame({"bd_us_10y": 0.0095, "fx_brl": 0.081, "cm_natgas": 0.20, "eq_cn": 0.009}, index=idx)
    vs2.loc[idx[:5], "bd_us_10y"] = np.nan
    vs2.loc[idx[10], "fx_brl"] = np.nan
    ex, h = RK.cost_ceiling(vs2, RK.COST_CEILING)
    c, n = B.cost_bp("bd_us_10y")
    want = 2 * c / 1e4 * (n + 1) / 0.0095
    check("F2 h = 2 x c x (n + 1) / vbar with gm.book.cost_bp (bd_us_10y: c 1 bp, n 4)",
          abs(h.loc[idx[19], "bd_us_10y"] - want) < 1e-15 and (c, n) == (1.0, 4))
    check("F2 fewer than 6 present values in rows t-11..t: no ceiling (bd_us_10y missing in the first 5 rows: no h "
          "until row 10, h from row 10)", h["bd_us_10y"].iloc[:10].isna().all() and h["bd_us_10y"].iloc[10:].notna().all()
          and not ex["bd_us_10y"].iloc[:10].any())
    check("F2 excluded where h > 0.10 (bd_us_10y vbar 0.95% < 1.0%)", ex["bd_us_10y"].iloc[10:].all())
    check("F2 emerging currency line 8% (fx_brl 8.1%: kept); 12-row mean skips the missing row",
          not ex["fx_brl"].any() and h["fx_brl"].iloc[5:].notna().all())
    check("F2 emerging stocks n = 0 (eq_cn: c 5 bp, line 1.0%; 0.9% excluded)", B.cost_bp("eq_cn") == (5.0, 0) and
          ex["eq_cn"].iloc[5:].all())
    spec_eq = dict(RK.COST_CEILING, max=float(h.loc[idx[19], "bd_us_10y"]))
    ex_eq, _ = RK.cost_ceiling(vs2, spec_eq)
    check("F2 strict >: h equal to max is not excluded", not ex_eq.loc[idx[19], "bd_us_10y"])
    vbar = vs2.rolling(12, min_periods=6).mean()
    check("F2 vbar = rolling(12, min_periods=6) mean of present values (row 15 of fx_brl: 11 values)",
          abs(vbar.loc[idx[15], "fx_brl"] - 0.081) < 1e-15 and vs2["fx_brl"].iloc[4:16].notna().sum() == 11)

    # ---- F2 inside the engine (synthetic panel)
    R, S, D, gspc = synth_panel()
    cols = list(R.columns)
    cfg0 = cfg_for(cols)
    cfg2 = cfg_for(cols, f2=True)
    T = pd.Timestamp("2010-12-31")
    S_copy = {k: v.copy() for k, v in S.items()}
    R_copy = R.copy()
    with RK.installed():
        f0, v0 = B.family_positions(R, cfg0, D, S)
        with RK.capture() as cap:
            b2 = B.run(R, cfg=cfg2, daily=D, S=S)
        f2, v2 = B.family_positions(R, cfg2, D, S)
        f2v, v2v, _comp = B.family_positions(R, cfg2, D, S, components=True)
    excl = b2["f2_excl"]
    check("F2 run outputs: vol = v (F1 off), vol_raw = v, f2_excl / f2_h present, f1_floor all False",
          same(b2["vol"], b2["vol_raw"]) and same(v2, v0) and excl is not None and b2["f2_h"] is not None and
          not b2["f1_floor"].any().any())
    check("F2 R and S are not changed (mask on final scores only)",
          same(R, R_copy) and all(same(S[k], S_copy[k]) for k in S))
    spx = excl["eq_us_spx"]
    exm = spx[spx].index
    check("F2 excludes the calm market (eq_us_spx from 1990) and never before its calm months", len(exm) > 100 and
          exm.min() >= pd.Period("1990-01", "M") and not excl["eq_jp_nikkei"].any(), len(exm))
    m3 = [t for t in exm if t <= pd.Period("2010-12", "M")]
    eqc = ["eq_jp_nikkei", "eq_gb_ftse"]
    e0, e2 = f0["econ"]["EQ"].loc[m3], f2["econ"]["EQ"].loc[m3]
    ok_n = e0[eqc].notna().all().all() and e0["eq_us_spx"].notna().all()
    check("F2 class count n: econ EQ (dir) other markets x 3/2 when one of three is excluded; excluded market missing",
          ok_n and bool(np.allclose(e2[eqc].to_numpy(), e0[eqc].to_numpy() * 1.5, rtol=1e-12, atol=0)) and
          e2["eq_us_spx"].isna().all())
    t0_, t2_ = f0["trend"]["EQ"].loc[m3], f2["trend"]["EQ"].loc[m3]
    check("F2 Trend score masked (trend EQ x 3/2, excluded missing)",
          bool(np.allclose(t2_[eqc].to_numpy(), t0_[eqc].to_numpy() * 1.5, rtol=1e-12, atol=0)) and
          t2_["eq_us_spx"].isna().all())
    val2 = f2["value"]["EQ"].loc[m3]
    check("F2 cs rank: value EQ ('cs') holds nothing when fewer than 3 markets remain; held before",
          val2.isna().all().all() and f0["value"]["EQ"].loc[m3].notna().any().any())
    pin = excl["fx_brl"]
    pm = [t for t in pin[pin].index if t <= pd.Period("2010-12", "M")]
    fxc = ["fx_eur", "fx_jpy"]
    C1 = G.x1_seasonal(S["C"], CF.A1_INCUMBENT["x1_seasonal"]).reindex(R.index)
    want_c = (np.sign(C1[fxc]) * 0.5 * 0.40 / v0[fxc] / 2).loc[pm]
    check("F2 Carry 'half': the pinned EM currency excluded -> its class of 3 keeps only the sign half (n = 2)",
          len(pm) > 0 and same(f2["carry"]["FX"].loc[pm, fxc], want_c, tol=1e-15) and
          f2["carry"]["FX"].loc[pm, "fx_brl"].isna().all(), len(pm))
    check("F2 both position paths agree with the keys on (family_positions vs components=True: every family, class)",
          all(set(f2[f][c].columns) == set(f2v[f][c].columns) and
              same(f2[f][c], f2v[f][c].reindex(columns=f2[f][c].columns), tol=1e-15) for f in f2 for c in f2[f])
          and same(v2, v2v))
    # carry after X1: mask applied to the adjusted carry, not before
    adj = G.x1_seasonal(S["C"], ("cm_natgas",))
    mk = pd.DataFrame(False, index=S["C"].index, columns=S["C"].columns)
    mk.loc[pd.Period("1990-01", "M"):pd.Period("1990-06", "M"), "cm_natgas"] = True
    with RK.installed():
        RK._FP.append({"v_raw": None, "excl": mk})
        try:
            got = G.x1_seasonal(S["C"], ("cm_natgas",))
        finally:
            RK._FP.pop()
    before = G.x1_seasonal(S["C"].where(~mk), ("cm_natgas",))
    later = pd.Period("1991-01", "M")
    check("F2 carry masked AFTER the X1 adjustment (later months unchanged; masking before X1 would change them)",
          same(got, adj.where(~mk)) and got.loc[later, "cm_natgas"] == adj.loc[later, "cm_natgas"] and
          before.loc[later, "cm_natgas"] != adj.loc[later, "cm_natgas"])
    pos = b2["pos"]
    held = b2["pos"]["eq_us_spx"]
    first = exm.min()
    check("F2 final book position 0 where excluded (after warm-up), and the exit is a costed trade",
          (pos.loc[exm, "eq_us_spx"].dropna() == 0).all() and pos.loc[exm, "eq_us_spx"].notna().sum() > 100 and
          held.loc[first - 1] != 0 and abs(pos.diff().abs().loc[first, "eq_us_spx"] - abs(held.loc[first - 1])) < 1e-15)
    # ---- F3
    cfg3 = cfg_for(cols, f3=True, gross_cap=1.0)
    with RK.installed(), RK.capture() as cap3:
        b3 = B.run(R, cfg=cfg3, daily=D, S=S)
    rec = cap3[0]
    cut, g = RK.limit_cut(rec)
    gw = pd.Series({k: cfg3["gross_weights"].get(k, 1.0) for k in R.columns})
    fac = (1.0 / g).clip(upper=1)
    want3 = rec["pos_after_cap"].mul(fac, axis=0)
    wfin = (b3["pos"].abs() * gw).sum(axis=1)
    check("F3 the limit acts on the weighted sum after the per-market cap (final = capped x min(1, cap / weighted "
          "gross)); weighted gross <= cap; face value may pass it",
          same(b3["pos"], want3, tol=1e-15) and bool((wfin <= 1.0 + 1e-12).all()) and int(cut.sum()) > 0 and
          bool((b3["pos"].abs().sum(axis=1) > 1.0 + 1e-9).any()), int(cut.sum()))
    check("F3 weights as registered: 0.2 x 5 notes up to 2 years, 0.5 x 2 five-year, 2.0 bd_us_30y, 1.0 for the other "
          "%d columns (written in full)" % (len(RK.BOOK_COLUMNS) - 8),
          sorted(k for k, w in RK.GROSS_WEIGHTS.items() if w == 0.2) == sorted(RK.NOTES_2Y) and
          sorted(k for k, w in RK.GROSS_WEIGHTS.items() if w == 0.5) == sorted(RK.NOTES_5Y) and
          [k for k, w in RK.GROSS_WEIGHTS.items() if w == 2.0] == ["bd_us_30y"] and
          sum(1 for w in RK.GROSS_WEIGHTS.values() if w == 1.0) == len(RK.BOOK_COLUMNS) - 8 == 57)
    # ---- F1 inside the engine
    cfg1 = cfg_for(cols, f1=True)
    with RK.installed():
        b1 = B.run(R, cfg=cfg1, daily=D, S=S)
        f1p, v1 = B.family_positions(R, cfg1, D, S)
    vstar, up = RK.floor_vol(b1["vol_raw"], cfg1["vol_floor"])
    check("F1 run outputs: vol = v* (the frame the engine sized with), vol_raw = v, f1_floor = raised mask; the 2-year "
          "group floors the calm note", same(b1["vol"], vstar) and same(b1["f1_floor"].astype(float), up.astype(float))
          and same(v1.loc[:pd.Period("2010-12", "M")], vstar) and int(up.sum().sum()) > 0)
    check("F1 Trend score keeps v (sign Trend: identical scores); sizing reads v* (econ EQ position x v / v*)",
          bool(np.allclose((f1p["econ"]["EQ"] * vstar[f1p["econ"]["EQ"].columns]).loc["1990-01":"2010-12"].fillna(0),
                           (f0["econ"]["EQ"] * v0[f0["econ"]["EQ"].columns]).loc["1990-01":"2010-12"].fillna(0),
                           rtol=1e-12, atol=1e-15)))
    check("F1 / F2 refused with a version grid (not half-built)", _raises(lambda: RK.check_supported(
        CF.variant(RK.RISK_CANDIDATE, grid={"trend": CF.TREND_GRID})), NotImplementedError))
    # ---- install / uninstall
    orig = (VM.estimate, B.family_positions, B.trend_signal, G.x1_seasonal, B.run, B.cap_positions)

    def boom():
        with RK.installed():
            assert B.run is not orig[4]
            raise ValueError("x")
    check("wrappers removed on exit, also on error; a second install inside the first is refused",
          _raises(boom, ValueError) and (VM.estimate, B.family_positions, B.trend_signal, G.x1_seasonal, B.run,
                                         B.cap_positions) == orig and not RK.is_installed() and
          _raises(lambda: _double_install(), RuntimeError) and not RK.is_installed())
    # ---- trial log
    tmp = tempfile.mkdtemp(prefix="gm_risk_smoke_")
    try:
        p = os.path.join(tmp, "trials.csv")
        shutil.copy(os.path.join(REPO, "gm", "trials.csv"), p)
        n_risk0 = int((pd.read_csv(p)["family"] == "risk").sum())     # the deciding run's own rows are already in it
        fake = {"incumbent": {"bk": b2, "cfg": cfg0}, "candidate": {"bk": b2, "cfg": cfg2}}
        rows = RUN.trial_rows(fake, "2026-12-10 00:00", "design")
        sink = []
        ok = RUN.append_trials(rows, p, sink.append)
        import diag_a2 as DG
        dg, nr, _ = DG.trial_rows_digest(p)
        df = pd.read_csv(p)
        check("trial log: rows with family 'risk' appended through gm.trials.log_row; the frozen book / pod digest "
              "(103 rows) is unchanged", ok and nr == 103 and (df["family"] == "risk").sum() == n_risk0 + 2 and
              df["trial"].iloc[-1] == "risk:candidate:design")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return R, S, D, gspc


def _double_install():
    with RK.installed():
        with RK.installed():
            pass


def _raises(f, exc):
    try:
        f()
    except exc:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


# ------------------------------------------------------------------------------------------------ (b) synthetic
def part_b_synth(check, R, S, D, gspc):
    cols = list(R.columns)
    days = EX.nyse_days(seal=None, gspc=gspc)
    cfgs = {"A1_INCUMBENT": CF.A1_INCUMBENT, "F3 only": cfg_for(cols, f3=True)}
    for name, cfg in cfgs.items():
        for seal in ("design", None):
            a = EX.run_k1(R, cfg, D, S, days, seal=seal)
            with RK.installed():
                b = EX.run_k1(R, cfg, D, S, days, seal=seal)
            ok, bad = book_equal(a, b)
            check("keys off, synthetic: %s k = 1 seal=%s installed = unwrapped bit for bit (every output)" % (
                name, seal), ok, bad)
    a = EX.run_k1(R, CF.A1_INCUMBENT, D, S, days, parts=CF.CORE_PARTS)
    with RK.installed():
        b = EX.run_k1(R, CF.A1_INCUMBENT, D, S, days, parts=CF.CORE_PARTS)
    ok, bad = book_equal(a, b)
    check("keys off, synthetic: Core parts book (version path) installed = unwrapped bit for bit", ok, bad)
    a = EX.tranches(R, CF.A2_CHALLENGER, D, dict(S, E_sign=np.sign(S["E"]), V2=S["V"]), days)
    with RK.installed():
        b = EX.tranches(R, CF.A2_CHALLENGER, D, dict(S, E_sign=np.sign(S["E"]), V2=S["V"]), days)
    check("keys off, synthetic: A2 grid tranches installed = unwrapped bit for bit (net, gross, positions)",
          same(a["net"], b["net"]) and same(a["gross"], b["gross"]) and
          all(same(a["tranche"][j]["pos"], b["tranche"][j]["pos"]) for j in a["tranche"]))


# ------------------------------------------------------------------------------------------------ full: real store
def build_live(M):
    P, G_, DL = M["P"], M["G"], M["DL"]
    with contextlib.redirect_stdout(io.StringIO()):
        R, _src, _flag, _rf = P.build()
        D = DL.build()
        gspc = DL.yahoo_daily("^GSPC")
        S = {"E": G_.econ_scores(R), "C": G_.carry_values(R), "V": G_.value_values(R)}
    G_._SDMX.clear()
    G_._PIT.clear()
    return R, D, S, gspc


def part_b_real(check, M):
    t0 = time.time()
    R, D, S, gspc = build_live(M)
    days = EX.nyse_days(seal=None, gspc=gspc)
    for name, cfg in (("A1_INCUMBENT", CF.A1_INCUMBENT), ("F3 alone", RK.F3_ALONE)):
        for seal in ("design", None):
            a = EX.run_k1(R, cfg, D, S, days, seal=seal)
            with RK.installed():
                b = EX.run_k1(R, cfg, D, S, days, seal=seal)
            ok, bad = book_equal(a, b)
            check("keys off, cached store: %s k = 1 seal=%s installed = unwrapped bit for bit (positions, net, gross, "
                  "cost, vol, family positions, blocks, turnover)" % (name, seal), ok, bad)
    a = EX.run_k1(R, CF.A1_INCUMBENT, D, S, days, parts=CF.CORE_PARTS)
    with RK.installed():
        b = EX.run_k1(R, CF.A1_INCUMBENT, D, S, days, parts=CF.CORE_PARTS)
    ok, bad = book_equal(a, b)
    check("keys off, cached store: A1_INCUMBENT Core parts (version path) installed = unwrapped bit for bit", ok, bad)
    # keys on: structure checks (counts only)
    cand = RK.RISK_CANDIDATE
    check("names: the candidate's lists fit the cached panel's %d columns exactly" % R.shape[1],
          RK.validate_config(cand, R.columns) == [], RK.validate_config(cand, R.columns))
    with RK.installed():
        bc = EX.run_k1(R, cand, D, S, days, seal="design")
        Rd, Dd, Sd = _cut(R, D, S)
        fp1, v1 = B.family_positions(Rd, cand, Dd, Sd)
        fp2, v2, _ = B.family_positions(Rd, cand, Dd, Sd, components=True)
    v, vs, fl, ex = bc["vol_raw"], bc["vol"], bc["f1_floor"], bc["f2_excl"]
    check("keys on, cached store (sealed): v* missing exactly where v is missing; v* >= v; floored = (v* > v)",
          same(v.notna().astype(float), vs.notna().astype(float)) and bool(((vs - v).fillna(0) >= 0).all().all()) and
          same(fl.astype(float), ((vs - v).fillna(0) > 0).astype(float)))
    check("keys on, cached store: cm_aqr_ew and the sp_ columns never floored; the 5-year group never floored",
          not fl[[c for c in RK.UNGROUPED if c in fl]].any().any() and not fl[RK.NOTES_5Y].any().any())
    held = bc["pos"].where(ex)
    check("keys on, cached store: final position 0 in every excluded market-month with a book position (%d)" %
          int(held.notna().sum().sum()), bool((held.dropna(how="all").fillna(0) == 0).all().all()))
    check("keys on, cached store: both position paths give the same family positions (every family and class; same columns, aligned by name, within 1e-12)",
          all(set(fp1[f][c].columns) == set(fp2[f][c].columns) and
              same(fp1[f][c], fp2[f][c].reindex(columns=fp1[f][c].columns), tol=1e-12) for f in fp1 for c in fp1[f])
          and same(v1, v2))
    n1 = int(fl.loc[:"2010-12"].sum().sum())
    n2 = int(ex.loc[:"2010-12"].sum().sum())
    check("keys on, cached store: counts of touched market-months 1975-2010 (F1 floored %d, F2 excluded %d)" % (n1, n2),
          n1 > 0 and n2 > 0)
    check("(b) cached store time %.0fs" % (time.time() - t0), True)
    return R, D, S, gspc


def _cut(R, D, S):
    from gm import seal as SL
    return SL.cut_inputs(SL.resolve(SL.DESIGN), R, D, S)


# ------------------------------------------------------------------------------------------------ full: truncation
def risk_stages(bk):
    st = {"v* (vol)": bk["vol"], "v (vol_raw)": bk["vol_raw"], "F1 floor mask": bk["f1_floor"].astype(float),
          "F2 exclusion mask": bk["f2_excl"].astype(float), "F2 h": bk["f2_h"], "positions": bk["pos"]}
    for f, p in bk["fam_pos"].items():
        st["family position " + f] = p
    return st


def part_c(check, M):
    import gm_engine as GE
    from gm import seal as SL
    t0 = time.time()
    cfgs = {"candidate": RK.RISK_CANDIDATE, "F2 alone": RK.F2_ALONE}

    def build(cut):
        with GE.Cut(M, cut):
            R, D, S, g = build_live(M)
        T = SL.resolve(SL.DESIGN)
        R, D, S, g = SL.cut_inputs(T, R, D, S, g)
        return R, D, S, EX.nyse_days(seal="design", gspc=g)

    def books(R, D, S, days):
        out = {}
        with RK.installed(), contextlib.redirect_stdout(io.StringIO()):
            for lab, cfg in cfgs.items():
                out[lab] = EX.run_k1(R, cfg, D, S, days, seal="design")
        return out

    full_in = build("2010-12-31")
    full = books(*full_in)
    allok = True
    for T in GE.CUT_DATES:
        t1 = time.time()
        cut = books(*build(T))
        Rf, Df, Sf, df = full_in
        Rm = GE._mask(Rf, T)
        Dm = Df.loc[Df.index <= pd.Timestamp(T)]
        Sm = {k: GE._mask(v, T) for k, v in Sf.items()}
        alone = books(Rm, Dm, Sm, df[df <= pd.Timestamp(T)])
        Tp = pd.Period(pd.Timestamp(T), "M")
        for lab in cfgs:
            a, b, c = risk_stages(full[lab]), risk_stages(cut[lab]), risk_stages(alone[lab])
            e2e = {k: GE._frame_diff(a[k], b[k], Tp) for k in a}
            own = {k: GE._frame_diff(a[k], c[k], Tp) for k in a}
            nf = sum(1 for r in e2e.values() if r["differ"])
            no = sum(1 for r in own.values() if r["differ"])
            cells = sum(r["cells"] for r in e2e.values())
            ok = nf == 0 and no == 0
            allok &= ok
            check("truncation %s, keys on, %s: %d stages (v*, v, F1 / F2 masks, family positions, positions) months <= "
                  "T: end-to-end differing stages %d, stage alone %d (%d cells compared)%s" % (
                      T, lab, len(a), nf, no, cells, "" if ok else " | " + "; ".join(
                          "%s %d" % (k, r["differ"]) for k, r in list(e2e.items()) + list(own.items()) if r["differ"])),
                  ok)
        check("truncation %s time %.0fs" % (T, time.time() - t1), True)
    check("TRUNCATION TEST (keys on, 8 cut dates) %s (%.0fs)" % ("PASS" if allok else "FAIL", time.time() - t0), allok)


# ------------------------------------------------------------------------------------------------ full: reproduction
def part_d(check, M):
    import json
    import gm_engine as GE
    ref = json.load(open(os.path.join(REPO, "tools", "bbgq", "engine_ref.json"), encoding="utf-8"))
    t0 = time.time()
    with RK.installed():
        res = GE.run(M=M)
    fp = GE.fingerprint(res, M)
    rows = GE.compare(fp, ref)
    for r in rows:
        check("reproduction (wrappers installed, keys off) | %-62s | n %4d | missing %d | max abs diff %.1e | tol %.0e"
              % (r["item"][:62], r["n"], r["missing"], r["maxdiff"], r["tol"]), r["pass"])
    npass = sum(r["pass"] for r in rows)
    check("REPRODUCTION %d of %d items PASS with the wrappers installed and the keys off (%.0fs)" % (
        npass, len(rows), time.time() - t0), npass == len(rows) == 24)


# ------------------------------------------------------------------------------------------------ main
def run(check, full=False):
    R, S, D, gspc = part_a(check)
    part_b_synth(check, R, S, D, gspc)
    if full:
        import gm_engine as GE
        M = GE.setup()
        part_d(check, M)
        part_b_real(check, M)
        part_c(check, M)


if __name__ == "__main__":
    full = "--full" in sys.argv
    res = {"pass": 0, "fail": 0}

    def check(name, cond, detail=""):
        ok = bool(cond)
        res["pass" if ok else "fail"] += 1
        print("%s | %s%s" % ("PASS" if ok else "FAIL", name, "" if ok or detail == "" else " | " + str(detail)[:300]),
              flush=True)

    t0 = time.time()
    run(check, full)
    print("GM RISK SMOKE %s | %d passed, %d failed | %s | %.0fs" % (
        "OK" if res["fail"] == 0 else "FAILED", res["pass"], res["fail"], "full" if full else "synthetic", time.time() - t0))
    sys.exit(0 if res["fail"] == 0 else 1)
