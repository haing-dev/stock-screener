"""repairs2: the DESCRIPTIVE data and cost re-runs of PC job gm_repairs_v2 (gm/CHANGES.md "Weakness-check repairs, part 2:
PC job gm_repairs_v2", registered 2026-12-03 BEFORE this code). Items R13 (costs by era), R18 (commodity gap fill from
the daily files), R09 (first-release US CPI), R10 (free vs LSEG front-contract returns), ALL (R13 form (a) + R18 + R09).
Runs on the user's PC only (the A1 panel and the LSEG store exist there); tested in the cloud on mock panels, a mock LSEG
store and synthetic data only (tests/gm_repairs2_smoke.py). No rule, label, verdict, config or engine change; no gm/ file
is edited (the R18 and R09 swaps are module attributes replaced inside the job process and restored on exit, as
gm_engine.Cut does); nothing here prints (the job prints).

The unlock, the gates and the holdout data paths are gm_repairs_v1's (repairs.RepairsUnlock, repairs.run_open,
holdout.build / holdout.run), imported, not copied.

  engine_costs(bk) / cost_gate(bk)          R13: the engine's cost formula on the book's positions as run; the gate that
                                            it reproduces out["cost"] and out["net"] exactly (diff 0)
  one_way(cols, form) / era_mult(index, f)  R13: the replaced one-way table and the per-month multiplier of each form
  net_with(bk, form)                        R13: net = gross - (multiplier x trading-and-roll costs + EM borrow), lag 1
  fill_plan(P, DL) / patched(M, fills, cpi) R18 (and R09): the Yahoo-monthly gap fill from D_*.csv, its match rate and
                                            decision per symbol; the loader swap used while holdout.build runs
  cpi_forms(fr, latest)                     R09: first-release US CPI year-on-year, as registered and with the
                                            card-inputs break rule (gm/CHANGES.md data entry "card inputs" item 5)
  c1_returns(...) / r10_stats(...)          R10: the LSEG c1 return rolled on LSEG's own contract identity; statistics
  window_stats / item_line                  every item line: design and holdout Sharpe beside 1.439 / 0.3734 and the six
                                            holdout criteria (values beside the registered bars; no verdict)
"""
import contextlib
import hashlib
import io
import os

import numpy as np
import pandas as pd

import holdout as HO
import repairs as RP

VERSION = "repairs2-1.0.0"
E_REG = RP.E_REG
DESIGN = RP.DESIGN
HOLD_A = "2011-01"
MIN_PRINT = RP.MIN_PRINT
REG_DESIGN = "1.439"            # registered A2-final net Sharpe 1975-01..2010-12, k = 1 (gm_a2_v1)
REG_HOLDOUT = "0.3734"          # registered holdout C1 (gm_holdout_v1)

# ---------------------------------------------------------------------------------------------------------------- R13
# Hurst, Ooi and Pedersen (2017), Appendix B: costs x 2 in 1993-2002 and x 6 before 1993 relative to 2003-2013; one-way
# costs 2003-2013 by asset class (bp of notional). Registered in the entry's item 1.
ERA_MULT = ((pd.Period("1992-12", "M"), 6.0), (pd.Period("2002-12", "M"), 2.0))
HOP_BP = {"EQ": 6.0, "FI": 1.0, "CM": 10.0, "FX": 3.0}
DM_REF = {"EQ": "eq_de_dax", "FX": "fx_eur"}    # closed here: the EM premium ratio = our EM one-way / our developed
#                                                 non-US one-way of the same class (equities 5 / 2, currencies 8 / 2)
FORMS = (("a", "our cost table (gm/book.cost_bp) x 6 to 1992-12, x 2 1993-01..2002-12, x 1 after"),
         ("b", "HOP 2003-2013 one-way table by asset class (EM premium ratio kept), same era multipliers"),
         ("c", "HOP 2003-2013 one-way table by asset class (EM premium ratio kept), x 1 in all eras"))
COST_ERAS = (("1975-92", "1975-01", "1992-12"), ("1993-2002", "1993-01", "2002-12"), ("2003-10", "2003-01", "2010-12"))

# ---------------------------------------------------------------------------------------------------------------- R18
MATCH_TOL = 0.005               # registered: daily last close within 0.5% of the monthly bar close
MATCH_MIN = 0.95                # registered: fill used only if >= 95% of the months with both match
SUBCLASS = (("energy", ("cm_wti", "cm_brent", "cm_natgas", "cm_heatoil", "cm_gasoline")),
            ("metals", ("cm_gold", "cm_silver", "cm_copper", "cm_platinum")),
            ("agriculture", ("cm_corn", "cm_wheat", "cm_soybeans", "cm_sugar", "cm_coffee", "cm_cotton")),
            ("livestock", ("cm_cattle",)),
            ("index stand-in", ("cm_aqr_ew",)))

# ---------------------------------------------------------------------------------------------------------------- R09
CPI_COMMIT = "264d0a2cc2f74d02264b30a52d5e8f0950db9cca"       # branch macro-data (= card_inputs.COMMIT)
CPI_FILES = {"CPIAUCSL_FR.csv": "8d80fc1acf80543131b3d294f802c851c8effeb710c7cb70e7d9d34e3f13a3a5",   # research/
             "CPIAUCSL.csv": "d0ecc150214bf2b9d808d87f10a28d4e4598cd3ea251ec2f89717cb3bc835dd4"}      # research/
BREAK_PP = 0.02                 # card_inputs.BREAK_PP (data entry "card inputs" item 5)

# ---------------------------------------------------------------------------------------------------------------- R10
LSEG_LOCK = "90322681b9f989cc24393ae7de4fe24bf5af2f32074ffa6400b1cbed09c4074c"          # LOCK_LSEG_v5
R10_CORR = 0.9                  # registered reading: correlation < 0.9 ...
R10_MAD = 1.0                   # ... or mean absolute difference > 1.0 point per month -> "free data doubtful"


def _quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


def file_sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# =====================================================================================================================
# R13 costs
# =====================================================================================================================
def cost_class(k):
    if k.startswith("eq_"):
        return "EQ"
    if k.startswith(("bd_", "st_")):
        return "FI"
    if k.startswith("fx_"):
        return "FX"
    if k.startswith("cm_"):
        return "CM"
    return None


def em_ratio(cls):
    """Our table's EM premium ratio for a class (EM one-way / developed non-US one-way)."""
    from gm import book as B
    em = {"EQ": B.EM_EQ, "FX": B.EM_FX}.get(cls)
    if not em:
        return 1.0
    return B.cost_bp(em[0])[0] / B.cost_bp(DM_REF[cls])[0]


def one_way(cols, form):
    """One-way cost per market (fraction of notional): 'engine' / 'a' = gm.book.cost_bp (the engine's own expression);
    'b' / 'c' = the HOP class table, EM markets x our EM premium ratio; markets outside the four classes keep ours."""
    from gm import book as B
    if form in ("engine", "a"):
        return pd.Series({k: B.cost_bp(k)[0] / 1e4 for k in cols})
    out = {}
    for k in cols:
        c = cost_class(k)
        if c is None:
            out[k] = B.cost_bp(k)[0] / 1e4
            continue
        r = em_ratio(c) if (k in B.EM_EQ or k in B.EM_FX) else 1.0
        out[k] = HOP_BP[c] * r / 1e4
    return pd.Series(out)


def era_mult(index, form):
    """Multiplier per NET month (the month the k = 1 trade executes and the cost is charged): form 'a' / 'b' x 6 to
    1992-12, x 2 1993-01..2002-12, x 1 after; form 'c' (and 'engine') x 1."""
    m = pd.Series(1.0, index=index)
    if form in ("a", "b"):
        idx = pd.PeriodIndex(index, freq="M")
        lo = np.asarray(idx <= ERA_MULT[0][0])
        mid = np.asarray((idx > ERA_MULT[0][0]) & (idx <= ERA_MULT[1][0]))
        m[lo] = ERA_MULT[0][1]
        m[mid] = ERA_MULT[1][1]
    return m


def engine_costs(bk, ow=None):
    """gm.book._finish's cost lines on the positions as run (bk['pos']): -> (tc, borrow); ow None = the engine's table.
    Same expressions in the same order as _finish (bit for bit at ow = the engine's table)."""
    from gm import book as B
    pos = bk["pos"]
    one = one_way(pos.columns, "engine") if ow is None else ow
    rolls = pd.Series({k: B.cost_bp(k)[1] for k in pos.columns})
    trade = pos.diff().abs()
    tc = (trade * one).sum(axis=1) + (pos.abs() * one * 2 * rolls / 12).sum(axis=1)
    borrow = (pos[[k for k in B.EM_EQ if k in pos]].clip(upper=0).abs() * 0.01 / 12).sum(axis=1)
    return tc, borrow


def _lag(bk):
    cfg = bk.get("cfg") or {}
    if int(cfg.get("delay_months", 0) or 0) != 0:
        raise ValueError("the cost re-run covers the A2-final book's lag 1 only")
    return 1


def cost_gate(bk):
    """The engine's own cost and net reproduced from the positions as run. -> dict cost (max abs diff, missing pattern)
    vs out['cost'], net (same) vs out['net'], n (months with a net return)."""
    lag = _lag(bk)
    tc, borrow = engine_costs(bk)
    net = bk["gross"] - 1.0 * (tc.shift(lag) + borrow.shift(lag))
    return {"cost": RP.max_abs_diff(tc + borrow, bk["cost"]), "net": RP.max_abs_diff(net, bk["net"]),
            "n": int(bk["net"].notna().sum())}


def net_with(bk, form):
    """Net of a form: gross - (m(t) x tc(t - 1) + borrow(t - 1)); our roll counts and the EM borrow (x 1) kept.
    -> (net, charge) monthly series on the book's index."""
    lag = _lag(bk)
    pos = bk["pos"]
    ow = one_way(pos.columns, "a" if form == "engine" else form)
    tc, borrow = engine_costs(bk, ow)
    m = era_mult(bk["gross"].index, form)
    charge = m * tc.shift(lag) + borrow.shift(lag)
    return bk["gross"] - charge, charge


def cost_rows(charge, net, a, b):
    """Mean annual cost (%/yr) over months a..b with a net return (count, value)."""
    x = charge.where(net.notna())
    x = x.loc[(x.index >= pd.Period(a, "M")) & (x.index <= pd.Period(b, "M"))].dropna()
    return len(x), (float(x.mean()) * 1200 if len(x) else float("nan"))


# =====================================================================================================================
# every item line: design / holdout Sharpe beside the registered figures, the six holdout criteria
# =====================================================================================================================
def window_stats(d_net, h_net, spx, E):
    from gm import stats as ST
    d = ST.cut(d_net, *DESIGN)
    x = HO.cut(h_net, HOLD_A, str(E))
    cr = HO.criteria(x, spx)
    return {"d_sr": ST.sharpe(d), "d_n": len(d), "h_sr": HO.sharpe(x), "h_n": int(x.notna().sum()),
            "h_miss": int(x.isna().sum()), "crit": cr}


def item_line(iid, label, st, base, extra=""):
    """base = window_stats of the A2-final book as run (its design Sharpe prints 1.439, its holdout 0.3734)."""
    cr = st["crit"]
    crit = "; ".join("%s %s %s (bar %s)" % (k, lab, HO.fmt_crit(k, cr["value"][k], precise=True), bar)
                     for k, lab, bar in HO.CRIT)
    met = sum(1 for k, _l, _b in HO.CRIT if cr["pass"][k])
    return ("%s | %s | design %s..%s Sharpe %s (registered %s; minus the A2-final book as run %+.3f) | holdout %s..%s "
            "Sharpe %s%s (registered %s; minus the A2-final book %+.4f) | holdout criteria: %s | bars met %d of 6 "
            "(descriptive, no verdict)%s" % (
                iid, label, DESIGN[0], DESIGN[1], RP.cell(st["d_sr"], st["d_n"], "%.3f"), REG_DESIGN,
                st["d_sr"] - base["d_sr"], HOLD_A, base.get("E", E_REG), RP.cell(st["h_sr"], st["h_n"], "%.4f"),
                (", %d months missing" % st["h_miss"]) if st["h_miss"] else "", REG_HOLDOUT,
                st["h_sr"] - base["h_sr"], crit, met, extra))


def sealed_inputs(h):
    """The variant panel cut at the seal (the sealed design run's inputs, as gm_repairs_v1 R27 does)."""
    from gm import seal as SL
    return SL.cut_inputs(SL.resolve(SL.DESIGN), h["R"], h["D"], h["S"])


def variant_books(h, cfg, tok, days):
    """-> (sealed design run k = 1 on the variant panel cut at 2010-12-31, unsealed holdout run k = 1)."""
    import diag_a2 as DG
    R, D, S = sealed_inputs(h)
    return DG.book_k1(R, D, S, days, cfg), RP.run_open(h, cfg, tok)


def pod_books(h, cfg, tok, days, pod):
    """A pod alone (one-part equal-risk book, k = 1): sealed design run and unsealed holdout run."""
    import diag_a2 as DG
    RP._need(tok)
    R, D, S = sealed_inputs(h)
    mask = [(pod, "*", "*")]
    return DG.pod_book(R, D, S, days, cfg, mask)["net"], HO.run(h, cfg, tok, parts={"alone": mask})["net"]


# =====================================================================================================================
# R18 (and R09): loader swaps while holdout.build runs
# =====================================================================================================================
def y_symbols(P):
    """[(market, symbol, kind)]: every Yahoo monthly file gm.panel reads for a commodity market (ETF, front future)."""
    out = []
    for k, (etf, fut, _stq, _wb) in getattr(P, "COMMOD", {}).items():
        if etf:
            out.append((k, etf, "ETF"))
        out.append((k, fut, "front future"))
    return out


def daily_month_last(DL, sym):
    """Last daily close of each calendar month from D_<sym>.csv (gm.daily.yahoo_daily: gm's own reader); None = no file
    or no row."""
    s = DL.yahoo_daily(sym)
    s = s.dropna() if s is not None else s
    if s is None or not len(s):
        return None
    return s.groupby(s.index.to_period("M")).last()


def _win(p, E):
    if p <= pd.Period(DESIGN[1], "M"):
        return "design"
    return "holdout" if p <= E else "later"


def fill_plan(P, DL, E=E_REG):
    """Entry item 2. Per Yahoo monthly file of a commodity market: months where the monthly bar and the daily last close
    both exist, the match rate (|daily - monthly| <= 0.5% x |monthly|), the interior missing bars (between the file's
    first and last bar; closed here: a month before the first or after the last bar is not a missing bar), those with a
    daily close, and the decision (fill only at a match rate >= 95%). -> (rows, fills {symbol: Series of fill values})."""
    rows, fills = [], {}
    for k, sym, kind in y_symbols(P):
        m = P.Y(sym)
        f, lv = m.first_valid_index(), m.last_valid_index()
        inner = [p for p in m.index[m.isna()] if f is not None and f < p < lv]
        r = {"market": k, "symbol": sym, "kind": kind, "first": f, "last": lv, "interior": inner, "n_both": 0,
             "rate": float("nan"), "fillable": [], "daily": False, "fill": False}
        d = daily_month_last(DL, sym)
        if d is not None:
            r["daily"] = True
            dd = d.reindex(m.index)
            both = m.notna() & dd.notna()
            r["n_both"] = int(both.sum())
            if r["n_both"]:
                ok = (dd[both] - m[both]).abs() <= MATCH_TOL * m[both].abs()
                r["rate"] = float(ok.mean())
            r["fillable"] = [p for p in inner if pd.notna(dd.get(p))]
            r["fill"] = bool(r["n_both"] > 0 and r["rate"] >= MATCH_MIN)
            if r["fill"] and r["fillable"]:
                fills[sym] = dd.loc[r["fillable"]].astype(float)
        r["by_win"] = {w: sum(1 for p in inner if _win(p, E) == w) for w in ("design", "holdout", "later")}
        r["fill_by_win"] = {w: sum(1 for p in r["fillable"] if _win(p, E) == w) for w in ("design", "holdout", "later")}
        rows.append(r)
    return rows, fills


@contextlib.contextmanager
def patched(M, fills=None, cpi=None):
    """Inside the block: gm.panel.Y returns the Yahoo monthly bars with the planned fills in their missing months (only
    the symbols in fills); gm.signals.cpi_yoy returns `cpi` for the United States (cc with FX_MACRO -> 'US') and the
    engine's series for every other country. Module attributes, restored on exit (no gm file is edited)."""
    P, G = M["P"], M["G"]
    saved = []
    try:
        if fills:
            oy = P.Y

            def y_filled(sym, _o=oy):
                s = _o(sym)
                f = fills.get(sym)
                if f is None:
                    return s
                s = s.copy()
                idx = f.index.intersection(s.index)
                hole = idx[s.loc[idx].isna().to_numpy()]
                s.loc[hole] = f.loc[hole].to_numpy()
                return s
            saved.append((P, "Y", oy))
            P.Y = y_filled
        if cpi is not None:
            oc = G.cpi_yoy
            fxm = getattr(G, "FX_MACRO", {})

            def cpi_swapped(cc, _o=oc):
                base = _o(cc)
                if fxm.get(cc, cc) == "US":
                    return cpi.reindex(base.index)
                return base
            saved.append((G, "cpi_yoy", oc))
            G.cpi_yoy = cpi_swapped
        yield
    finally:
        for mod, name, o in reversed(saved):
            setattr(mod, name, o)


def build_variant(M, a1, tok, fills=None, cpi=None):
    """holdout.build (the registered holdout panel builder, unchanged) with the R18 / R09 loader swaps active."""
    RP._need(tok)
    with patched(M, fills, cpi):
        return HO.build(M, a1, tok)


def panel_changes(h0, h1):
    """Cells of R that differ (value or missing pattern) between two holdout panels, by column; and the signal frames
    that differ. -> (dict column -> count, list of signal keys that differ)."""
    a, b = h0["R"].align(h1["R"], join="outer")
    x, y = a.to_numpy(dtype=float), b.to_numpy(dtype=float)
    na, nb = np.isnan(x), np.isnan(y)
    diff = (na != nb) | (~na & ~nb & (x != y))
    cols = {c: int(diff[:, i].sum()) for i, c in enumerate(a.columns) if diff[:, i].any()}
    sig = []
    for k in sorted(set(h0["S"]) | set(h1["S"])):
        if k not in h0["S"] or k not in h1["S"]:
            sig.append(k)
            continue
        if RP.max_abs_diff(h0["S"][k], h1["S"][k]) != (0.0, 0):
            sig.append(k)
    return cols, sig


def gained(R0, R1, k, E):
    """Months that have a return in R1 but not in R0 for market k, by window."""
    if k not in R1.columns:
        return {"design": 0, "holdout": 0}
    x0 = R0[k] if k in R0.columns else pd.Series(np.nan, index=R1.index)
    g = R1[k].notna() & ~x0.reindex(R1.index).notna()
    ms = R1.index[np.asarray(g)]
    return {"design": int(sum(1 for p in ms if pd.Period(DESIGN[0], "M") <= p <= pd.Period(DESIGN[1], "M"))),
            "holdout": int(sum(1 for p in ms if pd.Period(HOLD_A, "M") <= p <= E))}


def still_missing(Rh, k, f0, E):
    """gm_repairs_v1's R18 counting (interior missing months; trailing runs apart) on a holdout panel, from the market's
    first FREE value f0 (months before it, the A1 cells, left out as v1 counted on the free panel). -> (design count,
    holdout count) or None."""
    if k not in Rh.columns or f0 is None:
        return None
    x = Rh[k].copy()
    x[x.index < f0] = np.nan
    later = x.loc[x.index >= pd.Period(HOLD_A, "M")].notna().any()
    f, md, _mt = RP.missing_design(x.loc[x.index <= pd.Period(DESIGN[1], "M")], later_value=bool(later))
    if f is None:
        return None
    _lv, mh = RP.missing_window(x, f, HOLD_A, str(E))
    return len(md), len(mh)


def subclass_of(k):
    return next((n for n, ms in SUBCLASS if k in ms), "other")


# =====================================================================================================================
# R09: first-release US CPI
# =====================================================================================================================
def find_cpi(dirs):
    """The two macro-data files (CPIAUCSL_FR.csv, CPIAUCSL.csv) in the first folder holding both with the registered
    sha256. -> (folder, None) or (None, reason)."""
    seen = []
    for d in dirs:
        if not d:
            continue
        ps = {n: os.path.join(d, n) for n in CPI_FILES}
        if not all(os.path.exists(p) for p in ps.values()):
            continue
        bad = [n for n, p in ps.items() if file_sha(p) != CPI_FILES[n]]
        if not bad:
            return d, None
        seen.append("%s differs from macro-data %s" % (", ".join(bad), CPI_COMMIT[:7]))
    return None, "; ".join(seen) or "CPIAUCSL_FR.csv and CPIAUCSL.csv (macro-data %s) not found" % CPI_COMMIT[:7]


def read_level(path):
    """date,value csv -> monthly Period series of the level (rows without a number dropped)."""
    x = pd.read_csv(path, dtype=str)
    v = pd.to_numeric(x["value"].str.strip(), errors="coerce")
    d = pd.to_datetime(x["date"], errors="coerce")
    s = pd.Series(v.to_numpy(), index=d).dropna()
    s = s[s.index.notna()]
    s.index = s.index.to_period("M")
    return s[~s.index.duplicated(keep="last")].sort_index()


def cpi_forms(fr, latest):
    """-> dict:
    registered   yoy(t) = 100 x (FR(t) / FR(t - 12) - 1) (percent, the unit of gm.signals.cpi_yoy), FR only
    card_rule    the card-inputs rule (data entry "card inputs" item 5, card_inputs.Inputs.fr_change with k = 12): a
                 first-release break = a month whose first-release monthly change differs from the latest-vintage one by
                 more than 2 points; where a break lies in t-11..t or no first-release yoy exists, the latest-vintage yoy
    breaks       break months; n_break_window / n_no_fr: months the card rule takes from the latest vintage (with a
                 latest-vintage value) for each reason."""
    idx = pd.period_range(min(fr.index.min(), latest.index.min()), max(fr.index.max(), latest.index.max()), freq="M")
    f, lt = fr.reindex(idx), latest.reindex(idx)
    cf = 100.0 * (f / f.shift(12) - 1)
    cl = 100.0 * (lt / lt.shift(12) - 1)
    d = (f / f.shift(1) - 1) - (lt / lt.shift(1) - 1)
    breaks = [p for p, v in d.items() if v == v and abs(v) > BREAK_PP]
    br = pd.Series(0.0, index=idx)
    for b in breaks:
        br[b] = 1.0
    inside = br.rolling(12, min_periods=1).sum() > 0
    use_f = cf.notna() & ~inside
    card = cf.where(use_f, cl)
    return {"registered": cf, "card_rule": card, "breaks": breaks,
            "n_break_window": int((inside & cl.notna()).sum()),
            "n_no_fr": int((cf.isna() & ~inside & cl.notna()).sum())}


def cpi_compare(engine_us, form, a=DESIGN[0], b=DESIGN[1]):
    """US CPI yoy of a form vs the engine's (OECD / FRED): months with both in a..b, correlation, mean abs difference
    (points), and months where the engine has a value and the form has none."""
    j = pd.concat([engine_us.rename("e"), form.rename("f")], axis=1)
    j = j.loc[(j.index >= pd.Period(a, "M")) & (j.index <= pd.Period(b, "M"))]
    both = j.dropna()
    return {"n": len(both), "corr": float(both["e"].corr(both["f"])) if len(both) > 2 else float("nan"),
            "mad": float((both["e"] - both["f"]).abs().mean()) if len(both) else float("nan"),
            "lost": int((j["e"].notna() & j["f"].isna()).sum())}


# =====================================================================================================================
# R10: free vs LSEG front-contract returns (design months)
# =====================================================================================================================
def _ymd(v):
    """A TR.ExpiryDate value (YYYYMMDD or an Excel serial) -> date (b1_curve.ymd, lseg_ident_v4)."""
    import b1_curve as BC
    return BC.ymd(v)


def lseg_series(work, roots):
    """From the LSEG store (lsegdata.Panel = lock-checked, as-of 2010-12-31, held-back instruments hidden): per root,
    monthly c1 / c2 prices and c1 / c2 TR.ExpiryDate (Period-indexed). -> ({root: {"px": {1, 2}, "ex": {1, 2}}},
    lock id)."""
    import lsegdata as LD
    pnl = LD.Panel(work)
    a = pnl.asof(LD.SEAL_DATE)
    cat = pnl.catalog
    cat = cat[(cat["series_id"] != "") & (cat["duplicate_of"] == "") & (cat["status"] == "ok") & (cat["per"] == "M")]
    exp_rows = cat[cat["field"].str.strip().str.upper() == "TR.EXPIRYDATE"]
    code_up = exp_rows["code"].str.strip("<> ").str.upper()
    out = {}
    for root, rc in roots.items():
        rr = str(rc.get("ric_root") or root).upper()
        got = {"px": {}, "ex": {}}
        for n in (1, 2):
            for key, sid in (("px", LD.c_series_id(rc, n, "M")),
                             ("ex", next(iter(exp_rows.loc[code_up == "%sC%d" % (rr, n), "series_id"]), ""))):
                if not sid:
                    continue
                try:
                    s = a.monthly(sid, "M")
                except KeyError:
                    continue
                s = s.copy()
                s.index = s.index.to_period("M")
                got[key][n] = s
        out[root] = got
    return out, pnl.lock_id


def rule_identity(roots):
    """-> f(root, n, period): delivery 'YYYY-MM' held by continuous position n at that month's last trading day under the
    exchange rules (lseg_rules: registered listing models for NG, HO, GC, KC; the base rule calendar for the others), or
    None. Used only for a month whose LSEG TR.ExpiryDate identity is missing (e.g. platinum)."""
    import lsegdata as LD
    import lseg_rules as LR
    cal = {}

    def f(root, n, p):
        mk = LR.MARKET.get(root, "US")
        day = LD.trading_day(p.to_timestamp(how="end").date(), mk)
        if root in LR.LISTING:
            dl = LR.held_contract(root, n, day)
            return None if dl is None else "%d-%02d" % dl
        if "c" not in cal:
            cal["c"] = LR.RuleCalendar(roots, "base")
        h = cal["c"].held(root, n, pd.Timestamp(day)) if root in LR.CYCLE else None
        return None if h is None else str(h[1])[:7]
    return f


def c1_returns(px, ex, root, rule_id, a=None, b=None):
    """LSEG c1 monthly return rolled on the contract identity: r(t) = return over month t of the contract c1 holds at
    month-end t, from its price at month-end t-1 (c1 there if c1 held the same contract, else c2 if c2 held it). Identity
    per month pair: LSEG's TR.ExpiryDate on c1(t-1), c2(t-1), c1(t) where all three exist ('observed'), else the exchange
    rules (rule_id) where all three exist ('rule'), else none. -> (Series, counts {observed, rule, unidentified,
    unmatched, no price})."""
    p1, p2 = px.get(1), px.get(2)
    cnt = {"observed": 0, "rule": 0, "unidentified": 0, "unmatched": 0, "no price": 0}
    if p1 is None or not len(p1):
        return pd.Series(dtype=float, index=pd.PeriodIndex([], freq="M")), cnt
    e1 = ex.get(1, pd.Series(dtype=float))
    e2 = ex.get(2, pd.Series(dtype=float))
    idx = pd.period_range(p1.index.min(), p1.index.max(), freq="M")
    if a is not None:
        idx = idx[idx >= pd.Period(a, "M")]
    if b is not None:
        idx = idx[idx <= pd.Period(b, "M")]
    out = {}
    for t in idx:
        s = t - 1
        c1t, c1s = p1.get(t), p1.get(s)
        if c1t is None or c1t != c1t or c1s is None:
            continue
        ob = [_ymd(e1.get(s)), _ymd(e2.get(s)), _ymd(e1.get(t))]
        if all(x is not None for x in ob):
            idn, src = ob, "observed"
        else:
            rl = [rule_id(root, 1, s), rule_id(root, 2, s), rule_id(root, 1, t)]
            if all(x is not None for x in rl):
                idn, src = rl, "rule"
            else:
                cnt["unidentified"] += 1
                continue
        if idn[2] == idn[0]:
            base = c1s
        elif idn[2] == idn[1]:
            base = p2.get(s) if p2 is not None else None
        else:
            cnt["unmatched"] += 1
            continue
        if base is None or base != base or base == 0 or c1t != c1t:
            cnt["no price"] += 1
            continue
        cnt[src] += 1
        out[t] = float(c1t) / float(base) - 1
    if not out:
        return pd.Series(dtype=float, index=pd.PeriodIndex([], freq="M")), cnt
    return pd.Series(out, dtype=float), cnt


def r10_stats(free_r, lseg_r, a=DESIGN[0], b=DESIGN[1]):
    """Overlapping months in a..b: count, correlation, mean absolute difference (percentage points per month), flag."""
    j = pd.concat([free_r.rename("f"), lseg_r.rename("l")], axis=1).dropna()
    j = j.loc[(j.index >= pd.Period(a, "M")) & (j.index <= pd.Period(b, "M"))]
    n = len(j)
    c = float(j["f"].corr(j["l"])) if n > 2 else float("nan")
    mad = float((j["f"] - j["l"]).abs().mean() * 100) if n else float("nan")
    return {"n": n, "corr": c, "mad": mad, "doubtful": bool(n >= MIN_PRINT and (c < R10_CORR or mad > R10_MAD))}
