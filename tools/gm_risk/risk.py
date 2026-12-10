"""gm-3.0.0-risk: three sizing and limit rules (gm/CHANGES.md, entry "risk candidate gm-3.0.0-risk", registered
2026-12-10 and corrected the same day by the referee, docs/research/weakness_check/checks/REFEREE_RISK_CANDIDATE.md).

gm/ is NOT edited (item 1). The rules enter the unchanged engine in-process, only while `installed()` is active:

  F1 vol_floor     gm.vol.estimate is wrapped: it returns v* = max(v, ratio x group median) where the config holds
                   "vol_floor" (item 2). v = the engine's own frame (hybrid: after its 0.75 x 10-year floor and its
                   m36 fill). v* replaces v wherever the engine sizes with the frame estimate() returns: the family
                   positions of both position paths (family_positions, family_positions_v), the per-market cap in
                   _finish and the alternative-commodity risk share (inactive). F2 reads v*. The Trend score keeps v
                   (gm.book.trend_signal is called with v; with the 'sign' Trend of every config here v is not read).
  F2 cost_ceiling  each family's FINAL score is masked after it is built (item 3): the Trend score (wrapped
                   gm.book.trend_signal), the carry AFTER the X1 seasonal adjustment (wrapped gm.signals.x1_seasonal,
                   called by the engine on the final carry frame), the econ score / theme scores and the value score
                   (they arrive built in the signals dict S: family_positions receives a copy of S with these frames
                   masked; R, the raw carry S["C"] and every raw input are never touched). The engine then treats the
                   market as it treats any missing score (class rank, class count n, final position 0).
  F3 gross_weights the existing config key (gm-2.1.0, E11), written in full; no wrapper.

Recording only (no rule): gm.book.run is wrapped to attach, for a config holding vol_floor or cost_ceiling, the
outputs 'vol_raw' (v), 'f1_floor' (market-months raised by F1), 'f2_excl' (market-months excluded by F2) and 'f2_h'
(h_i(t)); 'vol' stays the frame the engine sized with (= v*). gm.book.cap_positions is wrapped to record the
positions after the per-market cap (its result is returned unchanged) for the deciding job's measure (ii), into
`capture()` only. With the wrappers installed and neither vol_floor nor cost_ceiling in the config, every gm call goes
to the original function with the same arguments and its result is returned as it is: every result equals the
unwrapped engine's bit for bit (tests/gm_risk_smoke.py).
"""
import contextlib
import copy
import os
import pickle

import numpy as np
import pandas as pd

VERSION = "gm-3.0.0-risk, code 1.0.0"
NAME = "gm-3.0.0-risk"
CODE_VERSION = "1.0.0"

# ------------------------------------------------------------------------------------------------ names (item 2, 4)
EQ = ["eq_us_spx", "eq_us_ndx", "eq_us_r2k", "eq_eu_stoxx50", "eq_de_dax", "eq_gb_ftse", "eq_fr_cac", "eq_jp_nikkei",
      "eq_ca_tsx", "eq_au_asx", "eq_hk_hsi", "eq_cn", "eq_kr_kospi", "eq_tw", "eq_in", "eq_br_ibov", "eq_mx_ipc",
      "eq_za"]
FX = ["fx_eur", "fx_jpy", "fx_gbp", "fx_chf", "fx_aud", "fx_nzd", "fx_cad", "fx_sek", "fx_nok", "fx_mxn", "fx_brl",
      "fx_krw", "fx_zar"]
CM = ["cm_wti", "cm_brent", "cm_natgas", "cm_heatoil", "cm_gasoline", "cm_gold", "cm_silver", "cm_copper",
      "cm_platinum", "cm_corn", "cm_wheat", "cm_soybeans", "cm_sugar", "cm_coffee", "cm_cotton", "cm_cattle"]
NOTES_2Y = ["bd_us_2y", "st_de_2y", "st_ca_2y", "st_au_2y", "st_jp_2y"]
NOTES_5Y = ["bd_us_5y", "st_gb_5y"]
BONDS_10Y = ["bd_us_10y", "bd_us_30y", "bd_de_10y", "bd_gb_10y", "bd_jp_10y", "bd_ca_10y", "bd_au_10y"]
UNGROUPED = ["cm_aqr_ew", "sp_us_2s10s", "sp_us_breakeven10", "sp_de_2s10s"]     # never floored (item 2)
FI_ORDER = ["bd_us_2y", "bd_us_5y", "bd_us_10y", "bd_us_30y", "bd_de_10y", "bd_gb_10y", "bd_jp_10y", "bd_ca_10y",
            "bd_au_10y", "st_de_2y", "st_gb_5y", "st_ca_2y", "st_au_2y", "st_jp_2y"]
BOOK_COLUMNS = EQ + FI_ORDER + FX + CM + UNGROUPED          # the 65 columns of the panel (store of 2026-12-10)

VOL_FLOOR = {"ratio": 0.5, "min_group": 3,
             "groups": {"equities": EQ, "currencies": FX, "commodities": CM, "notes_2y": NOTES_2Y,
                        "notes_5y": NOTES_5Y, "bonds_10y": BONDS_10Y}}
COST_CEILING = {"max": 0.10, "avg_months": 12, "min_months": 6}
GROSS_WEIGHTS = {k: 1.0 for k in BOOK_COLUMNS}
GROSS_WEIGHTS.update({k: 0.2 for k in NOTES_2Y})
GROSS_WEIGHTS.update({k: 0.5 for k in NOTES_5Y})
GROSS_WEIGHTS["bd_us_30y"] = 2.0


def _configs():
    from gm import config as CF
    inc = CF.A1_INCUMBENT
    cand = CF.variant(inc, name=NAME, vol_floor=copy.deepcopy(VOL_FLOOR), cost_ceiling=copy.deepcopy(COST_CEILING),
                      gross_weights=copy.deepcopy(GROSS_WEIGHTS))
    f1 = CF.variant(inc, name=NAME + "-F1-alone", vol_floor=copy.deepcopy(VOL_FLOOR))
    f2 = CF.variant(inc, name=NAME + "-F2-alone", cost_ceiling=copy.deepcopy(COST_CEILING))
    f3 = CF.variant(inc, name=NAME + "-F3-alone", gross_weights=copy.deepcopy(GROSS_WEIGHTS))
    return cand, f1, f2, f3


RISK_CANDIDATE, F1_ALONE, F2_ALONE, F3_ALONE = _configs()
BOOKS = (("incumbent", None), ("candidate", RISK_CANDIDATE), ("F1 alone", F1_ALONE), ("F2 alone", F2_ALONE),
         ("F3 alone", F3_ALONE))          # None = gm.config.A1_INCUMBENT (resolved at run time)


def keys_on(cfg):
    """True when the config holds F1 or F2 (the wrappers act); F3 is a plain engine key."""
    return bool(cfg) and bool(cfg.get("vol_floor") or cfg.get("cost_ceiling"))


def validate_config(cfg, columns):
    """-> list of problems (empty = the config's name lists fit these panel columns exactly as item 2 / 4 write)."""
    out = []
    cols = list(columns)
    vf = cfg.get("vol_floor")
    if vf:
        seen = {}
        for g, names in vf["groups"].items():
            for k in names:
                if k in seen:
                    out.append("%s in two groups (%s, %s)" % (k, seen[k], g))
                seen[k] = g
                if k not in cols:
                    out.append("group %s names %s, not a panel column" % (g, k))
        for k in cols:
            want = not (k in UNGROUPED or k.startswith("sp_"))
            if want and k not in seen:
                out.append("%s is in no F1 group" % k)
            if not want and k in seen:
                out.append("%s must be in no F1 group" % k)
    gw = cfg.get("gross_weights")
    if gw is not None and cfg.get("name", "").startswith(NAME) and set(gw) != set(cols):
        out.append("gross_weights not written in full for these columns (missing %s, extra %s)" % (
            sorted(set(cols) - set(gw))[:5], sorted(set(gw) - set(cols))[:5]))
    return out


def check_supported(cfg):
    """Code 1.0.0 builds F1 / F2 for configs without a version grid (the candidate and the three single-rule configs).
    A grid's Trend versions size with their own estimate() calls and read the volatility in the graded score, and the
    xsmom score is built inline from R: both are refused instead of being half-covered."""
    from gm import book as B
    if not keys_on(cfg):
        return
    if cfg.get("grid"):
        raise NotImplementedError("gm_risk %s: F1 / F2 with a version grid are not built" % CODE_VERSION)
    if cfg.get("cost_ceiling") and B._fw(cfg, "xsmom") > 0:
        raise NotImplementedError("gm_risk %s: F2 with an xsmom weight > 0 is not built (score built from R inline)"
                                  % CODE_VERSION)


# ------------------------------------------------------------------------------------------------ F1 and F2
def floor_vol(v, spec):
    """F1 (item 2): v*_i(t) = max(v_i(t), ratio x m_g(t)), m_g(t) = median of v_j(t) over the members j of i's group
    (i included) whose v_j(t) is present, applied when at least min_group are present; else v. v* missing wherever v is
    missing. Columns outside every group are returned as they are. -> (v*, raised mask: v* > v)."""
    out = v.copy()
    raised = pd.DataFrame(False, index=v.index, columns=v.columns)
    ratio, ming = float(spec["ratio"]), int(spec["min_group"])
    for _g, names in spec["groups"].items():
        cols = [c for c in names if c in v.columns]
        if not cols:
            continue
        X = v[cols]
        present = X.notna()
        cnt = present.sum(axis=1)
        fl = (ratio * X.median(axis=1, skipna=True)).where(cnt >= ming)
        F = pd.DataFrame(np.repeat(fl.to_numpy(dtype="float64")[:, None], len(cols), 1), index=X.index, columns=cols)
        up = present & F.notna() & (F > X)
        out[cols] = X.where(~up, F)
        raised[cols] = up
    return out, raised


def cost_ceiling(vstar, spec):
    """F2 (item 3): h_i(t) = 2 x c_i x (n_i + 1) / vbar_i(t), c_i = gm.book.cost_bp(i)[0] / 1e4, n_i =
    gm.book.cost_bp(i)[1], vbar_i(t) = mean of the present v*_i in rows t-11..t (avg_months rows) of the monthly grid,
    at least min_months present (else no ceiling). Excluded where h > max (strictly). -> (excluded mask, h)."""
    from gm import book as B
    c = np.array([B.cost_bp(k)[0] / 1e4 for k in vstar.columns])
    n = np.array([B.cost_bp(k)[1] for k in vstar.columns], dtype="float64")
    vbar = vstar.rolling(int(spec["avg_months"]), min_periods=int(spec["min_months"])).mean()
    with np.errstate(divide="ignore", invalid="ignore"):
        h = pd.DataFrame((2.0 * c * (n + 1.0))[None, :] / vbar.to_numpy(dtype="float64"), index=vstar.index,
                         columns=vstar.columns)
    excl = (h > float(spec["max"])).fillna(False).astype(bool)
    return excl, h


def _apply(X, excl):
    """X with the excluded market-months set missing (mask aligned on X's labels; labels the mask lacks: kept)."""
    m = excl.reindex(index=X.index, columns=X.columns, fill_value=False).astype(bool)
    return X.where(~m)


# ------------------------------------------------------------------------------------------------ wrappers
_ORIG = {}
_STACK = []          # one record per gm.book.run call in progress
_FP = []             # active family_positions calls with keys on: {"v_raw", "excl"}
_CAPTURE = [None]    # list collecting the records of finished gm.book.run calls (capture())


def _w_estimate(R, cfg, daily=None, sample_days=None):
    v = _ORIG["estimate"](R, cfg, daily, sample_days)
    spec = cfg.get("vol_floor") if cfg else None
    if not spec:
        return v
    return floor_vol(v, spec)[0]


def _w_trend_signal(R, cfg, vol, S=None):
    if not _FP:
        return _ORIG["trend_signal"](R, cfg, vol, S)
    st = _FP[-1]
    X = _ORIG["trend_signal"](R, cfg, st["v_raw"], S)          # the score keeps v (item 2)
    return X if st["excl"] is None else _apply(X, st["excl"])


def _w_x1_seasonal(C, markets):
    out = _ORIG["x1_seasonal"](C, markets)
    if not _FP or _FP[-1]["excl"] is None:
        return out
    return _apply(out, _FP[-1]["excl"])                         # carry masked AFTER the X1 adjustment (item 3)


def _mask_scores(S, excl, cfg, R):
    """Copy of the signals dict with the built econ / value scores (and theme scores) masked; S["C"] untouched (the
    carry is masked after X1 by _w_x1_seasonal)."""
    from gm import signals as G
    S2 = dict(S)
    for k in ("E", "V"):
        if S2.get(k) is not None:
            S2[k] = _apply(S2[k], excl)
    if cfg.get("econ_structure", "score_avg") == "themes":
        ET = S.get("ET") or G.econ_theme_scores(R)
        S2["ET"] = {t: _apply(x, excl) for t, x in ET.items()}
    return S2


def _same(a, b):
    if a.shape != b.shape or list(a.columns) != list(b.columns) or not a.index.equals(b.index):
        return False
    x, y = a.to_numpy(dtype="float64"), b.to_numpy(dtype="float64")
    return bool(np.array_equal(np.isnan(x), np.isnan(y)) and np.array_equal(np.nan_to_num(x), np.nan_to_num(y)))


def _w_family_positions(R, cfg=None, daily=None, S=None, vol_days=None, components=False, score_perm=None):
    from gm import config as CF
    from gm import panel as P
    c = cfg or CF.BASE
    if not keys_on(c):
        return _ORIG["family_positions"](R, cfg, daily, S, vol_days, components, score_perm)
    check_supported(c)
    if S is None:
        S = pickle.load(open(os.path.join(P.OUT, "signals.pkl"), "rb"))
    v = _ORIG["estimate"](R, c, daily) if vol_days is None else _ORIG["estimate"](R, c, daily, sample_days=vol_days)
    if c.get("vol_floor"):
        vstar, raised = floor_vol(v, c["vol_floor"])
    else:
        vstar, raised = v, pd.DataFrame(False, index=v.index, columns=v.columns)
    if c.get("cost_ceiling"):
        excl, h = cost_ceiling(vstar, c["cost_ceiling"])
        S_use = _mask_scores(S, excl, c, R)
    else:
        excl, h, S_use = None, None, S
    _FP.append({"v_raw": v, "excl": excl})
    try:
        res = _ORIG["family_positions"](R, c, daily, S_use, vol_days, components, score_perm)
    finally:
        _FP.pop()
    if not _same(res[1], vstar):
        raise RuntimeError("gm_risk: the volatility the engine sized with is not v* (wrapper fault)")
    if _STACK:
        _STACK[-1].update(vol_raw=v, f1_floor=raised,
                          f2_excl=excl if excl is not None else pd.DataFrame(False, index=v.index, columns=v.columns),
                          f2_h=h)
    return res


def _w_cap_positions(pos, cap, groups=None):
    out = _ORIG["cap_positions"](pos, cap, groups)
    if _STACK and _CAPTURE[0] is not None:
        _STACK[-1]["pos_after_cap"] = out                          # recorded only; returned unchanged
    return out


def _w_run(R, cost_mult=1.0, cfg=None, daily=None, S=None, seal="design", R_earn=None, vol_days=None, parts=None,
           score_perm=None, pos_fix=None):
    from gm import config as CF
    from gm import seal as SL
    rec = {}
    _STACK.append(rec)
    try:
        out = _ORIG["run"](R, cost_mult, cfg, daily, S, seal, R_earn, vol_days, parts, score_perm, pos_fix)
    finally:
        _STACK.pop()
    c = cfg or CF.BASE
    if _CAPTURE[0] is not None:
        _CAPTURE[0].append(dict(rec, name=c.get("name"), gross_weights=c.get("gross_weights", {}),
                                gross_cap=c.get("gross_cap", 5.0)))
    if keys_on(c):
        for k in ("vol_raw", "f1_floor", "f2_excl", "f2_h"):
            out[k] = rec.get(k)
        T = SL.resolve(seal)
        if T is not None:
            SL.check_output({k: out[k] for k in ("vol_raw", "f1_floor", "f2_excl", "f2_h") if out[k] is not None},
                            T, "gm_risk run")
    return out


@contextlib.contextmanager
def installed():
    """Install the wrappers in-process; removed on exit, also on error."""
    import gm.book
    import gm.signals
    import gm.vol
    if _ORIG:
        raise RuntimeError("gm_risk wrappers are already installed")
    targets = ((gm.vol, "estimate", _w_estimate), (gm.book, "family_positions", _w_family_positions),
               (gm.book, "trend_signal", _w_trend_signal), (gm.signals, "x1_seasonal", _w_x1_seasonal),
               (gm.book, "run", _w_run), (gm.book, "cap_positions", _w_cap_positions))
    done = []
    try:
        for mod, name, w in targets:
            _ORIG[name] = getattr(mod, name)
            setattr(mod, name, w)
            done.append((mod, name))
        yield
    finally:
        for mod, name in reversed(done):
            setattr(mod, name, _ORIG[name])
        _ORIG.clear()
        del _STACK[:]
        del _FP[:]


def is_installed():
    return bool(_ORIG)


@contextlib.contextmanager
def capture():
    """Collect one record per finished gm.book.run call: name, gross_weights, gross_cap, pos_after_cap (the positions
    after the per-market cap, before the gross limit) and, with keys on, vol_raw / f1_floor / f2_excl / f2_h."""
    prev = _CAPTURE[0]
    _CAPTURE[0] = []
    try:
        yield _CAPTURE[0]
    finally:
        _CAPTURE[0] = prev


def limit_cut(rec):
    """Decision months whose positions were cut by the gross limit: the config's own weighted gross after the
    per-market cap > gross_cap (item 6 (ii)). -> (bool Series, weighted gross Series)."""
    p = rec["pos_after_cap"]
    gw = pd.Series({k: rec["gross_weights"].get(k, 1.0) for k in p.columns})
    g = (p.abs() * gw).sum(axis=1)
    return g > float(rec["gross_cap"]), g
