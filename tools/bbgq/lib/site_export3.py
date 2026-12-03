"""site_export3: the DESCRIPTIVE per-market export of the A2-final book for the site v3 (gm/CHANGES.md "Site v3: one block
per rule, per-market decisions and the metrics behind them", item 3, registered 2026-12-03 BEFORE this code). Runs on the
user's PC only (job tools/bbgq/jobs/gm_site_export_v3.py); tested in the cloud on mock panels (tests/site_export3_smoke.py)
and, for the design months, on the sealed free-data run (tools/bbgq/site_rules_interim.py). No rule, label, verdict,
config or engine change; nothing here prints.

Export3Unlock is a subclass of site_export.SiteUnlock (so of holdout.Unlock), like site_export2.Export2Unlock: the
registered freeze record AND the one-time marker with the registered report lines; it never writes a marker.

Per month t and market k, from ONE engine run (gm.execution.run_k1 output bk on inputs R, D, S, config cfg):
  positions   book = pos(t) x vol(t); trend / carry / value / econ = fam_pos[rule](t) x vol(t) (the quantities that
              site_export2 sums by class; vol = the engine's annualised estimate it sizes with)
  scores      the number gm.book.family_positions (default path, the one gm.book.run uses for this config) turns into a
              block position: p = score x 0.40 / vol / n, n = markets of the class block with a position. The score is
              read BACK from the engine's own block positions: score = p x vol x n / 0.40 (engine_scores). So:
                trend  mean over the horizons (1, 3, 12) of sign(lvl / lvl.shift(h) - 1)   (gm.book.trend_signal, 'sign')
                econ   S['E'] = mean over the four themes of sign(theme, type) x tanh(z / 2), at least two themes
                carry  0.5 x cs_rank(C).fillna(0) + 0.5 x sign(C), where C is present: the AVERAGE of the two carry forms
                       (cross-sectional rank and direction) that the engine mixes in one block ('half')
                value  cs_rank(V) within the class (rank, demeaned, scaled to sum |w| = 1, times the count; >= 3 markets)
              Empty where the market is not in the rule's block or the engine has no score.
  inputs      as read at month-end t:
                trend  r1, r3, r12 = lvl(t) / lvl(t - h) - 1, lvl = (1 + R.fillna(0)).cumprod() from the first return
                       (trend_signal's own level; config trend 'spot' must be off)
                carry  carry_m = x1_seasonal(S['C'] without equities, cfg['x1_seasonal'])  (the frame the score uses)
                       and carry_rank = 'k/n' (as value_rank)
                value  value_m = S['V'] (bonds, currencies, stock indexes) and value_rank = 'k/n': ascending rank in the
                       class block (1 = lowest measure = dearest; n = markets with a measure; ties averaged)
                econ   infl, trade, monetary, risk = the theme readings (z, clipped at 3, lagged as gm.signals.themes)
                       combined as the engine combines them: the market's country (stock index, bond); local minus US
                       (currency); the mean over US, DE, JP, CN (commodity)
  vendor rule (binding): readings derived from an A1 extension cell are printed as their direction only (+1 / -1 / 0)
              and the line carries a flag: r_h where a cell ('R', k) lies in months t - h + 1 .. t; carry_m where a
              cell ('C', k) is month t (for an X1 market of cfg: from its first cell to the end, because the seasonal
              step averages all earlier same-month values); value_m where a cell ('V', k) is month t; the risk reading
              where a cell ('R', e) of the country's first stock index e (gm.signals.themes' choice) lies in t - 119 .. t
              (the 120-month volatility window). Positions and scores are always printed.
A market-month is printed only when the book or a rule holds a non-zero position in it.

  Export3Unlock / run_open / econ_readings_open        the logged unlock and its token-guarded data paths
  market_frame(B, G, themes_fn, bk, R, cfg, D, S, added, theme)   all per-market quantities of one run (unrounded)
  gate_sums / gate_trend / gate_econ / gate_carry_value / sign_agreement / masked_counts   the job's gates
  long_rows / splice / mk_lines / parse_lines / export_equal / lines_sha / market_table / mkt_lines
"""
import hashlib

import numpy as np
import pandas as pd

import holdout as HO
import site_export as SE
import site_export2 as X2

VERSION = "site_export3-1.1.0"   # 1.1.0 (CHANGES "Site v3" addendum): gate 5 and the ranks from the printed
#                                   measures; gates LINES = V2 FRAME and NO MASKED RISK READING
START, DESIGN_END, E_REG = X2.START, X2.DESIGN_END, X2.E_REG
V2_POS_SHA = "9aa69eb449b633a89a725de6e4a6d3cac0078ddfbbde0330b8b37f2e35a93c33"   # gm_site_export_v2 RAN 2026-12-03
RULES = ("trend", "carry", "value", "econ")
HZ = (1, 3, 12)
THEMES = (("infl", "inflation"), ("trade", "trade"), ("monetary", "monetary"), ("risk", "risk"))
FIELDS = ("book", "trend", "carry", "value", "econ", "s_trend", "s_carry", "s_value", "s_econ", "r1", "r3", "r12",
          "carry_m", "carry_rank", "value_m", "value_rank", "infl", "trade", "monetary", "risk", "flags")
NUM4 = ("book", "trend", "carry", "value", "econ", "s_trend", "s_carry", "s_value", "s_econ", "r1", "r3", "r12",
        "infl", "trade", "monetary", "risk")
NUM6 = ("carry_m", "value_m")
RANKS = ("carry_rank", "value_rank")
MASKABLE = ("r1", "r3", "r12", "carry_m", "value_m", "risk")
FLAG_OF = {"r1": "vendor_return", "r3": "vendor_return", "r12": "vendor_return", "carry_m": "vendor_carry",
           "value_m": "vendor_value", "risk": "vendor_risk"}
DIRECTIONS = ("+1", "-1", "0", "")
TIMING = ("timing: positions, scores and inputs on line t = SET / READ at the close of month-end t (decision month t), "
          "traded at the close of the first NYSE day of month t+1 and held during month t+1 (as the v2 POS lines); "
          "positions = position x the engine's volatility estimate (fraction, 4 decimals): book, then each rule's part "
          "of it; s_* = each rule's score as the engine turns it into a position (4 decimals; carry = mean of its rank "
          "and sign forms); r1 r3 r12 = the market's own return over the past 1 / 3 / 12 months (4 decimals); carry_m, "
          "value_m = the carry and value measures (fraction, 6 decimals); carry_rank, value_rank = k/n ascending in "
          "the class among all its markets with a measure (n = highest carry / cheapest; * = a tie in the class); infl trade monetary risk = the economic theme readings the econ score combines (4 decimals); a "
          "reading derived from vendor data prints its direction only (+1 / -1 / 0) and is named in flags")
HEADER = "MK HEADER | %s | month | period | market | %s" % (TIMING, " | ".join(FIELDS))
MKT_HEADER = "MKT HEADER | market | type (eq / bd / fx / cm) | country (econ themes read) | econ signs (inflation, " \
             "trade, monetary, risk)"
SUM_TOL = 1e-10
TREND_TOL = 1e-12
ECON_TOL = 1e-9
CV_TOL = 1e-9


class Export3Locked(RuntimeError):
    """A site-export-v3 data path was called without Export3Unlock, or a marker write was attempted."""


class Export3Unlock(SE.SiteUnlock):
    """The site export v3's unlock: site_export.SiteUnlock's checks (registered freeze record, marker present with the
    registered report lines), its own log line; never writes a marker."""

    def __init__(self, freeze_path, work, out=print):
        super().__init__(freeze_path, work, out=lambda _s: None)     # raises FreezeMismatch / MarkerMissing / Mismatch
        out("SITE EXPORT V3 UNLOCK | %s | freeze sha256 %s = registered | marker %s present (holdout spent) | report "
            "lines sha256 %s = registered (%d lines) | the 2010-12-31 seal is opened for this descriptive per-market "
            "export only (gm/seal.py, holdout.py, site_export.py, site_export2.py, repairs.py and every other caller "
            "unchanged)" % (VERSION, self.freeze_sha[:16], self.marker.replace("\\", "/").split("/")[-1],
                            SE.REPORT_LINES_SHA[:16], len(self.body)))

    def mark(self, *a, **k):
        raise Export3Locked("the site export v3 never writes a marker")


def _need(tok):
    if not isinstance(tok, Export3Unlock) or tok.freeze_sha != HO.FREEZE_SHA:
        raise Export3Locked("site export v3 data path called without Export3Unlock")


def run_open(h, cfg, tok):
    """holdout.run (k = 1, net, costs x1) with the site export v3 token."""
    _need(tok)
    return HO.run(h, cfg, tok)


def econ_readings_open(M, h, tok):
    """The theme readings on the holdout panel (unsealed loaders, gm caches cleared first, gm's prints discarded)."""
    import contextlib
    import io
    _need(tok)
    G = M["G"]
    G._SDMX.clear()
    G._PIT.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        out = econ_readings(G.themes, h["R"])
    return out


# =====================================================================================================================
# configuration and market map
# =====================================================================================================================
def config_problems(cfg):
    """The code path this export reads: sign trend on 1/3/12 months without spot, score_avg econ, equal weights in the
    class, no grid / delay / scenario limit (the A2-final book). -> list of problems (empty = PASS)."""
    bad = []
    t = cfg.get("trend", {})
    if t.get("kind", "sign") != "sign" or tuple(t.get("horizons", (1, 3, 12))) != HZ or t.get("spot"):
        bad.append("trend is not the sign form on 1/3/12 months without spot")
    if cfg.get("econ_structure", "score_avg") != "score_avg":
        bad.append("econ is not the averaged score")
    if cfg.get("within_class", "equal") != "equal":
        bad.append("weights inside a class are not equal")
    if cfg.get("grid") or cfg.get("delay_months") or cfg.get("scenario_limit"):
        bad.append("grid, delay or scenario limit present")
    if cfg.get("family_w", {}).get("xsmom", 0) > 0:
        bad.append("cross-sectional momentum holds weight")
    return bad


def econ_map(columns):
    """gm.signals.econ_versions' dispatch: market -> (type EQ / FI / FX / CM, country label, countries whose themes are
    read). Markets outside the dispatch are left out."""
    from gm import signals as GS
    out = {}
    for k in columns:
        if k.startswith("eq_") and k in GS.EQ_CC:
            out[k] = ("EQ", GS.EQ_CC[k], (GS.EQ_CC[k],))
        elif k in GS.BD:
            out[k] = ("FI", GS.BD[k][0], (GS.BD[k][0],))
        elif k in GS.FX_CC:
            cc = GS.FX_MACRO.get(GS.FX_CC[k][1], GS.FX_CC[k][1])
            out[k] = ("FX", "%s-US" % cc, (cc, "US"))
        elif k.startswith("cm_"):
            out[k] = ("CM", "+".join(GS.GLOBAL), tuple(GS.GLOBAL))
    return out


def econ_readings(themes_fn, R):
    """{theme: DataFrame (R.index x markets)} of the theme readings as gm.signals.econ_versions combines them before
    f(z): stock index / bond = its country's theme; currency = local minus US; commodity = mean over US, DE, JP, CN.
    themes_fn = the data-context module's themes (gm.signals.themes, called inside the run's own loader cut)."""
    cache = {}

    def th(cc):
        if cc not in cache:
            cache[cc] = themes_fn(cc, R)
        return cache[cc]
    out = {t: {} for _f, t in THEMES}
    for k, (typ, _lab, ccs) in econ_map(R.columns).items():
        if typ in ("EQ", "FI"):
            ths = th(ccs[0])
        elif typ == "FX":
            loc, us = th(ccs[0]), th("US")
            ths = {n: loc[n] - us[n] for n in loc}
        else:
            ths = {n: pd.concat([th(c)[n] for c in ccs], axis=1).mean(axis=1) for n in th("US")}
        for _f, t in THEMES:
            out[t][k] = ths[t]
    return {t: pd.DataFrame(v).reindex(index=R.index) for t, v in out.items()}


def type_of(k):
    c = X2.class_of(k)
    return c if c in ("eq", "bd", "fx", "cm") else None


def market_table(columns, has_econ):
    """-> rows (market, type, country, signs) for the given markets; signs 'inflation=-1;trade=+1;...' only for markets
    with an econ score in the book, country = the econ map's label ('' without)."""
    from gm import signals as GS
    em = econ_map(columns)
    rows = []
    for k in columns:
        typ, lab, _c = em.get(k, (None, "", ()))
        sg = ""
        if typ and k in has_econ:
            sg = ";".join("%s=%+d" % (t, GS.SIGNS[typ][t]) for _f, t in THEMES)
        rows.append((k, type_of(k) or "", lab if k in has_econ else "", sg))
    return rows


def mkt_lines(rows):
    return ["MKT | %s | %s | %s | %s" % r for r in rows]


# =====================================================================================================================
# per-run quantities
# =====================================================================================================================
def engine_scores(B, R, cfg, D, S):
    """-> (scores {rule: DataFrame}, blocks {rule: {class: [cols]}}, vol, raw family positions): each score read back
    from gm.book.family_positions' own block positions p = score x 0.40 / vol / n (n = markets of the block with a
    position): score = p x vol x n / 0.40."""
    fam, vol = B.family_positions(R, cfg, D, S)
    sc, blocks = {}, {}
    for f, pos in fam.items():
        rule = "econ" if f.startswith("econ") else f
        fr = []
        blocks.setdefault(rule, {})
        for c, p in pos.items():
            n = p.notna().sum(axis=1)
            fr.append(p.mul(vol[p.columns]).mul(n, axis=0) / 0.40)
            blocks[rule][c] = list(p.columns)
        sc[rule] = pd.concat(fr, axis=1).reindex(columns=[k for k in R.columns if any(k in x.columns for x in fr)])
    return sc, blocks, vol, fam


def trend_readings(R):
    """{h: lvl / lvl.shift(h) - 1} with gm.book.trend_signal's level (spot off): lvl = (1 + R.fillna(0)).cumprod()
    from the first return on."""
    lvl = (1 + R.fillna(0)).cumprod().where(R.notna().cummax())
    return {h: lvl / lvl.shift(h) - 1 for h in HZ}


def carry_measure(S, cfg):
    from gm import signals as GS
    C = S["C"][[c for c in S["C"].columns if not c.startswith("eq_")]]
    return GS.x1_seasonal(C, cfg.get("x1_seasonal"))


def value_measure(S):
    return S["V"][[c for c in S["V"].columns if c.startswith(("fx_", "bd_", "eq_"))]]


def _window(idx, a, b, before, after_end=False):
    """bool Series on idx: months t with some cell in a..b inside t - before .. t (after_end: from a to the end)."""
    a, b = pd.Period(str(a), "M"), pd.Period(str(b), "M")
    if after_end:
        return pd.Series(idx >= a, index=idx)
    return pd.Series((idx >= a) & (idx <= b + before), index=idx)


def masks(added, idx, columns, cfg):
    """{field: bool DataFrame (idx x columns)}: the vendor rule (see the module docstring). added = a1['added']
    {(key, market): (first, last, n)} ({} on free data)."""
    from gm import signals as GS
    out = {f: pd.DataFrame(False, index=idx, columns=columns) for f in MASKABLE}
    x1 = set(cfg.get("x1_seasonal") or ())
    em = econ_map(columns)
    eq_of = {}
    for cc in {c for v in em.values() for c in v[2]}:
        e = [k for k, c in GS.EQ_CC.items() if c == cc and k in columns]
        eq_of[cc] = e[0] if e else None
    for (key, m), (a, b, _n) in added.items():
        if key == "R":
            if m in columns:
                for h in HZ:
                    out["r%d" % h][m] |= _window(idx, a, b, h - 1)
            w = _window(idx, a, b, 119)
            for k, (_t, _l, ccs) in em.items():
                if any(eq_of.get(cc) == m for cc in ccs):
                    out["risk"][k] |= w
        elif key == "C" and m in columns:
            out["carry_m"][m] |= _window(idx, a, b, 0, after_end=m in x1)
        elif key == "V" and m in columns:
            out["value_m"][m] |= _window(idx, a, b, 0)
    return out


def market_frame(B, themes_fn, bk, R, cfg, D, S, added, theme=None):
    """All per-market quantities of one run (unrounded wide frames on R.index). bk: gm.execution.run_k1 output on (R, D,
    S, cfg). theme: precomputed econ_readings (or None: computed here with themes_fn, which must then run in the run's
    own data context). Returns dict: pos (book pos x vol), part {rule: fam_pos x vol}, score {rule}, cols {rule: block
    markets}, blocks, r {h}, carry_m, value_m, rank {carry / value: (k, n)}, theme {field}, mask {field}, has (bool), ts (the
    engine's trend_signal), E_in (S['E']), vol_fp (family_positions' vol), fam (raw block positions)."""
    from gm import signals as GS
    idx, cols = bk["pos"].index, list(bk["pos"].columns)
    vol = bk["vol"].reindex(index=idx, columns=cols)
    sc, blocks, vol_fp, fam = engine_scores(B, R, cfg, D, S)
    cset = {r: [k for k in cols if any(k in v for v in blocks.get(r, {}).values())] for r in RULES}
    part = {}
    for r in RULES:
        fp = bk["fam_pos"].get(r)
        x = (fp.reindex(index=idx, columns=cols) * vol) if fp is not None else pd.DataFrame(np.nan, index=idx,
                                                                                               columns=cols)
        part[r] = x
    score = {r: sc.get(r, pd.DataFrame(index=idx)).reindex(index=idx, columns=cols) for r in RULES}
    rd = trend_readings(R)
    r = {h: rd[h].reindex(index=idx, columns=cols).where(pd.DataFrame(
        {k: k in cset["trend"] for k in cols}, index=idx)) for h in HZ}
    C = carry_measure(S, cfg).reindex(index=idx)
    V = value_measure(S).reindex(index=idx)
    carry_m = C.reindex(columns=cols).where(pd.DataFrame({k: k in cset["carry"] for k in cols},
                                                                         index=idx))
    value_m = V.reindex(columns=cols).where(pd.DataFrame({k: k in cset["value"] for k in cols}, index=idx))
    rank = {}
    for rule, X in (("carry", carry_m), ("value", value_m)):        # the PRINTED measures (addendum item 1)
        vk = pd.DataFrame(np.nan, index=idx, columns=cols)
        vn = pd.DataFrame(np.nan, index=idx, columns=cols)
        vt = pd.DataFrame(0.0, index=idx, columns=cols)
        for c, bc in blocks.get(rule, {}).items():
            x = X.reindex(columns=bc)
            vk[bc] = x.rank(axis=1)
            cnt = x.notna().sum(axis=1)
            vn[bc] = pd.DataFrame(np.repeat(cnt.values[:, None], len(bc), 1), index=idx, columns=bc).where(x.notna())
            tie = (x.nunique(axis=1) < cnt).astype(float)          # some measures of the class equal that month
            vt[bc] = pd.DataFrame(np.repeat(tie.values[:, None], len(bc), 1), index=idx, columns=bc)
        rank[rule] = (vk, vn, vt)
    if theme is None:
        theme = econ_readings(themes_fn, R)
    em_ok = pd.DataFrame({k: k in cset["econ"] for k in cols}, index=idx)
    th = {f: theme[t].reindex(index=idx, columns=cols).where(em_ok) for f, t in THEMES}
    has = (pos_nz(bk["pos"].reindex(index=idx, columns=cols)))
    for rr in RULES:
        has = has | pos_nz(part[rr])
    ts = B.trend_signal(R, cfg, vol_fp, S).reindex(index=idx, columns=cols)
    return {"pos": bk["pos"].reindex(index=idx, columns=cols) * vol, "part": part, "score": score, "cols": cset,
            "blocks": blocks, "r": r, "carry_m": carry_m, "C": C, "value_m": value_m, "V": V, "rank": rank,
            "theme": th, "mask": masks(added, idx, cols, cfg), "has": has, "ts": ts,
            "E_in": S["E"].reindex(index=idx, columns=cols), "vol_fp": vol_fp, "vol": vol, "fam": fam,
            "types": {k: GS_type(k) for k in cols}}


def GS_type(k):
    em = econ_map([k])
    return em[k][0] if k in em else None


def pos_nz(x):
    return x.notna() & x.ne(0)


# =====================================================================================================================
# gates
# =====================================================================================================================
def _rows(mf, first, last):
    idx = mf["has"].index
    return (idx >= pd.Period(str(first), "M")) & (idx <= pd.Period(str(last), "M"))


def class_sums(mf, first, last, market_class=None):
    """{column of the v2 frame: Series}: per month, sums over the PRINTED market-months (has) of part x vol by class and
    rule ({class}_{rule}) and of book pos x vol by class ({class}_net). market_class: optional {market: class} (tests)."""
    sel = _rows(mf, first, last)
    has = mf["has"].loc[sel]
    cls = market_class or {k: X2.class_of(k) for k in has.columns}
    out = {}
    for c, _pre in X2.CLASSES:
        cc = [k for k in has.columns if cls.get(k) == c]
        for r in RULES:
            pr = mf["part"][r].where(mf["score"][r].notna())
            out["%s_%s" % (c, r)] = pr.loc[sel, cc].where(has[cc]).sum(axis=1)
        out["%s_net" % c] = mf["pos"].loc[sel, cc].where(has[cc]).sum(axis=1)
    return pd.DataFrame(out)


def gate_sums(mf, v2frame, first, last, market_class=None):
    """Gate 2: class sums of the printed per-market positions = site_export2's frame (1e-10), months first..last.
    -> (ok, months, max abs diff, pattern mismatches: a month with printed lines where the v2 frame is empty)."""
    s = class_sums(mf, first, last, market_class)
    v = v2frame.reindex(s.index)[list(s.columns)]
    any_line = mf["has"].loc[_rows(mf, first, last)].any(axis=1)
    pat = int((any_line & v.isna().all(axis=1)).sum())
    d = (s - v.fillna(0.0)).abs()
    mx = float(np.nanmax(d.to_numpy())) if d.size else 0.0
    return (mx <= SUM_TOL and pat == 0 and len(s) > 0), len(s), mx, pat


def _mx(a, b, sel):
    """a = re-formed, b = the engine's score: -> (max abs diff where both exist, cells where the engine has a score and
    the re-formed value is missing, cells compared). Where the engine has no score (e.g. no volatility estimate yet)
    the re-formed value is not compared."""
    x, y = a.loc[sel].to_numpy(dtype=float), b.loc[sel].to_numpy(dtype=float)
    na, nb = np.isnan(x), np.isnan(y)
    d = np.where(~na & ~nb, np.abs(x - y), 0.0)
    return (float(d.max()) if d.size else 0.0), int((na & ~nb).sum()), int((~na & ~nb).sum())


def gate_trend(mf, first, last, r=None):
    """Gate 3: mean over the three readings of their sign = the engine's trend score (read back from its block
    positions) on the trend block's markets, unmasked numbers; also gm.book.trend_signal = that score. r: optional
    readings to test (planted errors). -> (ok, cells, max diff readings vs score, max diff trend_signal vs score,
    missing-pattern mismatches)."""
    r = r or mf["r"]
    sel = _rows(mf, first, last)
    cols = mf["cols"]["trend"]
    re_ = sum(np.sign(r[h][cols]) for h in HZ) / len(HZ)
    sc = mf["score"]["trend"][cols]
    a = _mx(re_, sc, sel)
    b = _mx(mf["ts"][cols], sc, sel)
    return (a[0] <= TREND_TOL and b[0] <= TREND_TOL and a[1] == 0 and a[2] > 0), a[2], a[0], b[0], a[1]


def econ_rebuild(theme, types, cols, signs=None):
    """The econ score from the theme readings: mean over themes of SIGNS[type][theme] x tanh(z / 2) (ECON_SHAPES['tanh']),
    where at least two themes are present (gm.signals.econ_versions' combine)."""
    from gm import signals as GS
    signs = signs or GS.SIGNS
    f = GS.ECON_SHAPES["tanh"]
    out = {}
    for k in cols:
        parts = [f(theme[fld][k]) * signs[types[k]][t] for fld, t in THEMES]
        p = pd.concat(parts, axis=1)
        out[k] = p.mean(axis=1, skipna=True).where(p.notna().sum(axis=1) >= 2)
    return pd.DataFrame(out, index=theme["infl"].index)


def gate_econ(mf, first, last, signs=None, theme=None):
    """Gate 4: the econ score rebuilt from the readings and the sign table = the engine's (read back) and = S['E']
    clipped (1e-9). -> (ok, cells, max diff rebuilt vs engine, max diff S['E'] vs engine, mismatches)."""
    sel = _rows(mf, first, last)
    cols = mf["cols"]["econ"]
    eb = econ_rebuild(theme or mf["theme"], mf["types"], cols, signs)
    sc = mf["score"]["econ"][cols]
    a = _mx(eb, sc, sel)
    b = _mx(mf["E_in"][cols].clip(-1, 1), sc, sel)
    return (a[0] <= ECON_TOL and b[0] <= ECON_TOL and a[1] == 0 and a[2] > 0), a[2], a[0], b[0], a[1]


def carry_rebuild(C, blocks):
    """The carry score from the measure, gm.book.family_positions' 'half' line: 0.5 x cs_rank + 0.5 x sign, per block."""
    from gm import signals as GS
    out = []
    for _c, bc in blocks.items():
        out.append((GS.cs_rank(C, bc).fillna(0) * 0.5 + np.sign(C[bc]) * 0.5).where(C[bc].notna()))
    return pd.concat(out, axis=1)


def value_rebuild(V, blocks):
    from gm import signals as GS
    return pd.concat([GS.cs_rank(V, bc) for _c, bc in blocks.items()], axis=1)


def gate_carry_value(mf, first, last, C=None, V=None):
    """Gate 5: the carry and value scores re-formed from the exported measures with the engine's rule (carry 'half',
    value cs_rank, per class block) = the engine's (read back), 1e-9. C, V: measures to test (planted errors; default
    the PRINTED frames carry_m / value_m, addendum item 1). -> (ok, {rule: (cells, max diff, mismatches)})."""
    sel = _rows(mf, first, last)
    C = mf["carry_m"] if C is None else C
    V = mf["value_m"] if V is None else V
    res = {}
    for rule, fn, X in (("carry", carry_rebuild, C), ("value", value_rebuild, V)):
        bl = mf["blocks"].get(rule, {})
        cols = mf["cols"][rule]
        rb = fn(X, bl).reindex(index=mf["has"].index, columns=cols)
        a = _mx(rb, mf["score"][rule][cols], sel)
        res[rule] = (a[2], a[0], a[1])
    ok = all(v[0] > 0 and v[1] <= CV_TOL and v[2] == 0 for v in res.values())
    return ok, res


def sign_agreement(mf, first, last):
    """Not a gate: per rule, among printed market-months where its position and its score are both non-zero, the share
    with the same sign; plus carry against the sign of the carry measure. -> {label: (n, share)}."""
    sel = _rows(mf, first, last)
    has = mf["has"].loc[sel]
    out = {}
    for r in RULES:
        p, s = mf["part"][r].loc[sel], mf["score"][r].loc[sel]
        both = has & pos_nz(p) & pos_nz(s)
        n = int(both.sum().sum())
        out[r] = (n, float((np.sign(p) == np.sign(s))[both].sum().sum()) / n if n else float("nan"))
    p, m = mf["part"]["carry"].loc[sel], mf["carry_m"].loc[sel]
    both = has & pos_nz(p) & pos_nz(m)
    n = int(both.sum().sum())
    out["carry vs sign of the measure"] = (n, float((np.sign(p) == np.sign(m))[both].sum().sum()) / n if n else
                                           float("nan"))
    return out


# =====================================================================================================================
# long rows, lines
# =====================================================================================================================
def _dir(v):
    if v is None or v != v:
        return ""
    return "+1" if v > 0 else ("-1" if v < 0 else "0")


def long_rows(mf, first, last, period_fn):
    """-> list of (month, period, market, values dict (unrounded floats / rank tuple), masked set) for the printed
    market-months of months first..last, months ascending, markets in column order."""
    sel = _rows(mf, first, last)
    idx = mf["has"].index[sel]
    cols = list(mf["has"].columns)
    H = mf["has"].loc[sel].to_numpy()
    get = {"book": mf["pos"]}
    for r in RULES:
        get[r] = mf["part"][r].where(mf["score"][r].notna())
        get["s_" + r] = mf["score"][r]
    for h in HZ:
        get["r%d" % h] = mf["r"][h]
    get["carry_m"], get["value_m"] = mf["carry_m"], mf["value_m"]
    for f, _t in THEMES:
        get[f] = mf["theme"][f]
    arr = {f: x.loc[sel, cols].to_numpy(dtype=float) for f, x in get.items()}
    rk = {f: tuple(x.loc[sel, cols].to_numpy(dtype=float) for x in mf["rank"][rule])
          for f, rule in (("carry_rank", "carry"), ("value_rank", "value"))}
    mk = {f: mf["mask"][f].loc[sel, cols].to_numpy() for f in MASKABLE}
    out = []
    for i, t in enumerate(idx):
        per = period_fn(t)
        for j, k in enumerate(cols):
            if not H[i, j]:
                continue
            vals = {f: arr[f][i, j] for f in arr}
            for f in RANKS:
                vals[f] = (rk[f][0][i, j], rk[f][1][i, j], rk[f][2][i, j])
            masked = {f for f in MASKABLE if mk[f][i, j] and vals[f] == vals[f]}
            out.append((t, per, k, vals, masked))
    return out


def splice(rows_s, rows_h):
    """Design rows (<= 2010-12) from the sealed run, 2011-01.. from the holdout run."""
    return [x for x in rows_s if x[0] <= DESIGN_END] + [x for x in rows_h if x[0] > DESIGN_END]


def _f(v, nd):
    return X2._f(v, nd)


def _rank(kn):
    """(k, n, tie) -> 'k/n', with '*' when two measures of the class are equal that month (cs_rank then divides by
    another sum, so the score cannot be read from k and n alone)."""
    k, n = kn[0], kn[1]
    if k != k or n != n:
        return ""
    return "%s/%d%s" % (("%.1f" % k).rstrip("0").rstrip("."), int(n), "*" if len(kn) > 2 and kn[2] > 0 else "")


def flags_of(masked):
    return "+".join(sorted({FLAG_OF[f] for f in masked}))


def mk_line(t, per, k, vals, masked):
    out = []
    for f in FIELDS:
        if f == "flags":
            out.append(flags_of(masked))
        elif f in RANKS:
            out.append(_rank(vals[f]))
        elif f in masked:
            out.append(_dir(vals[f]))
        else:
            out.append(_f(vals[f], 6 if f in NUM6 else 4))
    return "MK | %s | %s | %s | %s" % (t, per, k, " | ".join(out))


def mk_lines(rows):
    return [mk_line(*x) for x in rows]


def lines_sha(lines):
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def parse_lines(lines):
    """'MK | ...' lines -> list of (month, period, market, {field: string})."""
    out = []
    for x in lines:
        if not x.startswith("MK | "):
            continue
        p = x.split(" | ")
        if len(p) != 4 + len(FIELDS):
            raise ValueError("MK line with %d fields" % len(p))
        out.append((pd.Period(p[1], "M"), p[2], p[3], dict(zip(FIELDS, p[4:]))))
    return out


def export_equal(rows, parsed):
    """Parsed lines vs the source rows: same keys in the same order; 4-decimal fields within 5e-5, 6-decimal within 5e-7,
    same missing pattern; masked fields = the direction of the source value; value_rank and flags equal.
    -> (ok, cells, max abs diff 4-dec, 6-dec, mismatches)."""
    if [(a[0], a[1], a[2]) for a in rows] != [(b[0], b[1], b[2]) for b in parsed]:
        return False, 0, float("inf"), float("inf"), -1
    m4 = m6 = 0.0
    nm = cells = 0
    for (t, per, k, vals, masked), (_t, _p, _k, sv) in zip(rows, parsed):
        for f in NUM4 + NUM6:
            s, v = sv[f], vals[f]
            if f in masked:
                nm += s != _dir(v)
                continue
            if (v != v) != (s == ""):
                nm += 1
                continue
            if s == "":
                continue
            cells += 1
            d = abs(float(s) - v)
            if f in NUM6:
                m6 = max(m6, d)
                nm += d > 5e-7 + 1e-12
            else:
                m4 = max(m4, d)
                nm += d > 5e-5 + 1e-12
        nm += sum(sv[f] != _rank(vals[f]) for f in RANKS)
        nm += sv["flags"] != flags_of(masked)
    return nm == 0, cells, m4, m6, nm


def _num(s):
    return float(s) if s not in ("", "+1", "-1", "0") else (np.nan if s == "" else float(s))


def _sn(n):
    """sum over i = 1..n of |i - (n + 1) / 2| (cs_rank's divisor when the n measures have no tie)."""
    return sum(abs(i - (n + 1) / 2.0) for i in range(1, n + 1))


def _cs_from_rank(kn):
    k, n = kn.split("/")
    k, n = float(k), int(n)
    return (k - (n + 1) / 2.0) / _sn(n) * n if n >= 3 else np.nan


PRINTED_TOL = {"trend": 5e-5 + 1e-9, "carry": 5e-5 + 1e-9, "value": 5e-5 + 1e-9, "econ": 2e-4}


def printed_form(parsed):
    """The scores re-formed from the PRINTED fields of the MK lines alone (what the site shows): trend = mean of the
    signs of r1 r3 r12 (a direction token gives its sign); carry = 0.5 x rank part from carry_rank k/n (0 below three
    markets) + 0.5 x sign of carry_m; value = the rank part from value_rank; econ = mean of SIGNS x tanh(z / 2) over the
    printed theme readings (at least two). Rows that the printed numbers cannot decide are excluded and counted: a
    reading or a carry measure printed as zero, a tie in the class that month (rank marked '*'), a masked risk
    reading. -> {rule: (rows
    compared, rows differing beyond PRINTED_TOL, rows excluded)}."""
    from gm import signals as GS
    em = None
    out = {r: [0, 0, 0] for r in RULES}
    for t, _per, k, sv in parsed:
        if sv["s_trend"] != "":
            rs = [sv["r%d" % h] for h in HZ]
            if any(x in ("0.0000", "") for x in rs):
                out["trend"][2] += 1
            else:
                w = sum(np.sign(_num(x)) for x in rs) / len(HZ)
                out["trend"][0] += 1
                out["trend"][1] += int(abs(w - float(sv["s_trend"])) > PRINTED_TOL["trend"])
        for rule in ("carry", "value"):
            if sv["s_" + rule] == "":
                continue
            kn = sv[rule + "_rank"]
            if kn == "" or "." in kn.split("/")[0] or kn.endswith("*") or (rule == "carry" and sv["carry_m"] in ("0.000000", "0")):
                out[rule][2] += 1
                continue
            cs = _cs_from_rank(kn)
            w = (0.5 * (0.0 if cs != cs else cs) + 0.5 * np.sign(_num(sv["carry_m"]))) if rule == "carry" else cs
            out[rule][0] += 1
            out[rule][1] += not (abs(w - float(sv["s_" + rule])) <= PRINTED_TOL[rule])
        if sv["s_econ"] != "":
            if "vendor_risk" in sv["flags"]:
                out["econ"][2] += 1
                continue
            em = em if em is not None else {}
            if k not in em:
                em.update(econ_map([k]))
            typ = em[k][0]
            terms = [np.tanh(_num(sv[f]) / 2) * GS.SIGNS[typ][th] for f, th in THEMES if sv[f] != ""]
            out["econ"][0] += 1
            out["econ"][1] += not (len(terms) >= 2 and abs(sum(terms) / len(terms) - float(sv["s_econ"])) <=
                                   PRINTED_TOL["econ"])
    return {r: tuple(v) for r, v in out.items()}


def printed_ok(pf):
    return all(v[0] > 0 and v[1] == 0 for v in pf.values())


def masked_counts(rows):
    """{market: months with at least one masked reading} over the printed rows."""
    out = {}
    for t, _per, k, _vals, masked in rows:
        if masked:
            out[k] = out.get(k, 0) + 1
    return out


LINES_TOL = 5e-5


def gate_lines(parsed, v2s, v2h, first, last, market_class=None):
    """Gate LINES = V2 FRAME (MK) (addendum item 2): from the parsed MK lines alone, per month and type of market, the
    sum of the printed book field = the v2 frame's {class}_net and of each printed rule field = {class}_{rule}, within
    LINES_TOL x lines summed + 1e-9, every month first..last (a month with no line sums to 0); design months from v2s,
    later months from v2h. A line outside first..last or of a market outside the four types fails.
    -> (ok, months, cells, max abs diff, failures)."""
    first, last = pd.Period(str(first), "M"), pd.Period(str(last), "M")
    v2 = pd.concat([v2s.loc[(v2s.index >= first) & (v2s.index <= DESIGN_END)],
                    v2h.loc[(v2h.index > DESIGN_END) & (v2h.index <= last)]])
    cols = ["%s_%s" % (c, x) for c, _pre in X2.CLASSES for x in ("net",) + RULES]
    acc, cnt, bad = {}, {}, 0
    for t, _per, k, sv in parsed:
        c = (market_class or {}).get(k) or X2.class_of(k)
        if t < first or t > last or c not in dict(X2.CLASSES):
            bad += 1
            continue
        for f in ("book",) + RULES:
            if sv[f] == "":
                continue
            key = (t, "%s_%s" % (c, "net" if f == "book" else f))
            acc[key] = acc.get(key, 0.0) + float(sv[f])
            cnt[key] = cnt.get(key, 0) + 1
    worst, cells = 0.0, 0
    for t in pd.period_range(first, last, freq="M"):
        for col in cols:
            want = v2[col].get(t, np.nan) if col in v2.columns else np.nan
            want = 0.0 if want != want else float(want)
            d = abs(acc.get((t, col), 0.0) - want)
            worst = max(worst, d)
            bad += d > LINES_TOL * cnt.get((t, col), 0) + 1e-9
            cells += 1
    return bad == 0 and cells > 0, (last - first).n + 1, cells, worst, bad


def risk_masked(rows):
    """Gate NO MASKED RISK READING (addendum item 3): printed lines whose risk reading is masked. -> count."""
    return sum(1 for _t, _per, _k, _vals, masked in rows if "risk" in masked)


def masked_leaks(rows, parsed):
    """Gate 7: printed tokens in masked fields that are not a direction (+1 / -1 / 0 / empty). -> count."""
    bad = 0
    for (t, per, k, vals, masked), (_t, _p, _k, sv) in zip(rows, parsed):
        for f in masked:
            bad += sv[f] not in DIRECTIONS
    return bad
