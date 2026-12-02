"""repairs: the DESCRIPTIVE weakness-check repairs of PC job gm_repairs_v1 (gm/CHANGES.md "Weakness-check repairs, PC job
gm_repairs_v1", registered 2026-12-02 BEFORE this code; TESTING_PROTOCOL 7.14 item 8). Items R05, R17, R18, R21, R27,
R33. Runs on the user's PC only (the A1 panel exists there); tested in the cloud on mock panels and synthetic data only
(tests/gm_repairs_smoke.py). No rule, label, verdict, config or engine change; nothing here prints (the job prints).

The holdout is SPENT. RepairsUnlock (the site_export.SiteUnlock pattern) is a subclass of holdout.Unlock that exists only
when the freeze record is the registered one AND the one-time marker EXISTS with the registered report lines; it never
writes or removes a marker. gm/seal.py, holdout.py, site_export.py and every other caller are unchanged.

  RepairsUnlock(freeze_path, work, out)      the logged unlock (FreezeMismatch / MarkerMissing / MarkerMismatch)
  core_books(R, D, S, days, cfg)             R05: registered 3-part with / without books + the Value-out forms
  s3_detail(with_net, without_net)           R05: gm.stats.tail_test + margins, breaches and the deciding months
  s3_line(part, tl)                          the gm_core_v1 'S3 | ...' line (reproduction gate)
  s4_line / s4_reported_line                 the gm_core_v1 'S4 | ...' / 'S4 REPORTED | ...' lines (reproduction gate)
  s4_abs(eng, rb)                            R33: absolute differences, common months, correlation
  garch_t / s3_synth(tested, others, ...)    R05: synthetic false-fail rate of S3 (synthetic data only)
  missing_ranges(x, a, b) / commodity_sources(P, k) / raw_stamps(path, kind)   R18 (metadata only)
  R27_GROUPS / drop_markets(h, cols)         R27: the registered groups; the panel without those markets
  criterion_lines(net, spx, E)               the six holdout CRITERION lines (reproduction gate)
  challenger_lines(net)                      the A2 'BOOK | challenger | k1 | costs x1' lines (reproduction gate)
  decompose(R, cfg, D, S, bk)                R17: family contributions inside the book, caps and costs terms, book scaler
"""
import contextlib
import io
import os
import re

import numpy as np
import pandas as pd

import holdout as HO
import site_export as SE

VERSION = "repairs-1.0.1"   # 1.0.1: CHECK_REPAIRS_V1 items 1-2 (R18 trailing runs apart)
E_REG = pd.Period("2026-09", "M")
DESIGN = ("1975-01", "2010-12")
MIN_PRINT = 60
SYNTH_SEED = 20261202
SYNTH_T = 432
SYNTH_REPS = 2000
GEN = dict(df=5, a=0.05, b=0.90, ar=0.10)          # tools/power/power_3_3.py GEN (book generator, calibrated there)
VOL = 0.10
MV = VOL / np.sqrt(12)
ERAS_ALL = (("1975-89", "1975-01", "1989-12"), ("1990-2010", "1990-01", "2010-12"), ("2011-15", "2011-01", "2015-12"),
            ("2016-20", "2016-01", "2020-12"), ("2021-E", "2021-01", None))
FAMS = ("trend", "carry", "econ", "value")
# R27 (registered in the gm/CHANGES.md entry item 8, before any number): inputs that end or switch inside the window
R27_GROUPS = (
    ("JP", "Japan CPI ends 2021-06", ("eq_jp_nikkei", "bd_jp_10y", "st_jp_2y", "fx_jpy")),
    ("MX", "Mexico CPI ends 2024-07", ("eq_mx_ipc", "fx_mxn")),
    ("ZA", "South Africa CPI ends 2025-01", ("eq_za", "fx_zar")),
    ("C25", "CPI ends 2025-12 (Sweden, Norway, Switzerland, France)", ("fx_sek", "fx_nok", "fx_chf", "eq_fr_cac")),
    ("SW", "source switch inside the window (CPER, WEAT)", ("cm_copper", "cm_wheat")),
    ("RT", "OECD GB / euro-area 3-month rate ends 2026-01, carried", ("eq_eu_stoxx50", "eq_gb_ftse", "bd_gb_10y",
                                                                     "st_gb_5y", "st_de_2y", "fx_eur", "fx_gbp")),
)


class RepairsLocked(RuntimeError):
    """A repairs data path was called without RepairsUnlock, or a marker write was attempted."""


def _quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


class RepairsUnlock(HO.Unlock):
    """The repairs job's unlock (entry item 1): the registered freeze record AND the holdout's marker with the registered
    report lines; never writes a marker. holdout.Unlock itself still refuses once the marker exists."""

    def __init__(self, freeze_path, work, out=print):            # noqa: super().__init__ is NOT called (it refuses)
        import json
        if not os.path.exists(freeze_path):
            raise HO.FreezeMismatch("freeze record not found")
        got = HO.file_sha(freeze_path)
        if got != HO.FREEZE_SHA:
            raise HO.FreezeMismatch("freeze record sha256 %s is not the registered %s" % (got[:16], HO.FREEZE_SHA[:16]))
        mp = HO.marker_path(work)
        if not os.path.exists(mp):
            raise SE.MarkerMissing("the holdout has not been run (no marker %s)" % os.path.basename(mp))
        head, body = SE.read_marker(mp)
        if ("report lines sha256 %s" % SE.REPORT_LINES_SHA) not in head or HO.lines_sha(body) != SE.REPORT_LINES_SHA \
                or len(body) != SE.REPORT_LINES_N:
            raise SE.MarkerMismatch("the marker does not hold the registered holdout report lines")
        with open(freeze_path, encoding="utf-8") as f:
            self.freeze = json.load(f)
        self.freeze_sha = got
        self.work = work
        self.marker = mp
        self.marked = True
        self.body = body
        out("REPAIRS UNLOCK | %s | freeze sha256 %s = registered | marker %s present (holdout spent) | report lines "
            "sha256 %s = registered (%d lines) | the 2010-12-31 seal is opened for this descriptive job only (gm/seal.py,"
            " holdout.py, site_export.py and every other caller unchanged)" % (
                VERSION, got[:16], os.path.basename(mp), SE.REPORT_LINES_SHA[:16], len(body)))

    def mark(self, *a, **k):
        raise RepairsLocked("the repairs job never writes a marker")


def _need(tok):
    if not isinstance(tok, RepairsUnlock) or tok.freeze_sha != HO.FREEZE_SHA:
        raise RepairsLocked("repairs data path called without RepairsUnlock")


# =====================================================================================================================
# small helpers
# =====================================================================================================================
def mcut(x, a, b):
    """Months a..b (b None = all later), missing dropped; no seal (callers pass design or unlocked series)."""
    x = x.dropna()
    a = pd.Period(a, "M")
    x = x.loc[x.index >= a]
    if b is not None:
        x = x.loc[x.index <= pd.Period(b, "M")]
    return x


def sharpe(x):
    return HO.sharpe(x)


def cell(v, n, fmt="%.2f"):
    """Print rule: the value over >= 60 months, else the count and the sign only."""
    if v is None or v != v:
        return "n %d, n/a" % n
    if n >= MIN_PRINT:
        return (fmt % v) + " (%d)" % n
    return "n %d, sign %s" % (n, "+" if v > 0 else ("-" if v < 0 else "0"))


def sr_cell(x, a, b, fmt="%.2f"):
    y = mcut(x, a, b)
    return cell(sharpe(y), len(y), fmt)


def first_diff(a, b):
    return SE.first_diff(a, b)


# =====================================================================================================================
# reproduction gates
# =====================================================================================================================
def criterion_lines(net, spx, E):
    """The six holdout CRITERION lines (holdout.report's format) of a book's k = 1 net over 2011-01..E."""
    cr = HO.criteria(HO.cut(net, "2011-01", str(E)), spx)
    return ["CRITERION %s | %s | %s | bar %s | %s" % (k, lab, HO.fmt_crit(k, cr["value"][k], precise=True), bar,
                                                       "PASS" if cr["pass"][k] else "FAIL") for k, lab, bar in HO.CRIT]


def challenger_lines(net):
    """The A2 report's 'BOOK | challenger | k1 | costs x1 | <era> | ...' lines (a2_batch.bstats, three eras)."""
    import a2_batch as A2
    out = []
    for era, a, b in A2.ERAS:
        s = A2.bstats(net, a, b)
        out.append("BOOK | challenger | k1 | costs x1 | %s | %d | %.3f | %.2f | %.2f | %.1f | %.2f | %.2f" % (
            era, s["n"], s["sr"], s["mean"] * 100, s["vol"] * 100, s["maxdd"] * 100, s["skew"], s["lo"]) if s else
            "BOOK | challenger | k1 | costs x1 | %s | n/a" % era)
    return out


def report_lines(path, prefix):
    with open(path, encoding="utf-8", errors="replace") as f:
        return [x.rstrip("\n") for x in f.read().splitlines() if x.startswith(prefix)]


# =====================================================================================================================
# R05: S3 tail test of Core v1
# =====================================================================================================================
def core_books(R, D, S, days, cfg):
    """Design-month books as core_v1.report runs them (inputs already cut at the seal). -> dict:
    with3 (trend + carry + value), without3 {part: the other two}, with2 (trend + carry), without2 {trend: carry alone,
    carry: trend alone}. Each value is the book's net k = 1."""
    import core_v1 as CV
    M = CV.masks()
    cand = {p: M[p] for p in CV.CORE}
    out = {"with3": CV.run_parts(R, D, S, days, cfg, cand)["net"]}
    out["without3"] = {p: CV.run_parts(R, D, S, days, cfg, {q: M[q] for q in CV.CORE if q != p})["net"]
                       for p in CV.CORE}
    two = {p: M[p] for p in ("trend", "carry")}
    out["with2"] = CV.run_parts(R, D, S, days, cfg, two)["net"]
    out["without2"] = {"trend": CV.run_parts(R, D, S, days, cfg, {"carry": M["carry"]})["net"],
                       "carry": CV.run_parts(R, D, S, days, cfg, {"trend": M["trend"]})["net"]}
    return out


def _dd_dates(x):
    """gm.stats.maxdd convention (index from the first month, no start at 1): -> (peak month, trough month)."""
    c = (1 + x.dropna()).cumprod()
    if not len(c):
        return None, None
    dd = c / c.cummax() - 1
    t = dd.idxmin()
    p = c.loc[:t].idxmax()
    return p, t


def s3_detail(with_net, without_net):
    """core_v1.s3 (gm.stats.tail_test of the book without the part against the book with it, common months
    1975-01..2010-12) + margins in points, which margin breaches (2 / 1 points), and the deciding months."""
    import core_v1 as CV
    from gm import stats as ST
    w, wo = CV._cut(with_net), CV._cut(without_net)
    tl = ST.tail_test(wo, w)
    j = pd.concat([wo.rename("wo"), w.rename("w")], axis=1).dropna()
    tl["m_dd"] = (tl["dd_cha"] - tl["dd_inc"]) * 100
    tl["m_wm"] = (tl["wm_cha"] - tl["wm_inc"]) * 100
    tl["breach_dd"] = bool(tl["dd_cha"] < tl["dd_inc"] - 0.02)
    tl["breach_wm"] = bool(tl["wm_cha"] < tl["wm_inc"] - 0.01)
    tl["wm_month_with"] = j["w"].idxmin() if len(j) else None
    tl["wm_month_without"] = j["wo"].idxmin() if len(j) else None
    tl["dd_with"] = _dd_dates(j["w"])
    tl["dd_without"] = _dd_dates(j["wo"])
    tl["first"], tl["last"] = (j.index[0], j.index[-1]) if len(j) else (None, None)
    return tl


def s3_line(part, tl):
    """gm_core_v1's S3 line (core_v1.report format)."""
    import core_v1 as CV
    return ("S3 | %s | Core book with vs without the part (both as run), n %d | %s | max drawdown without %.1f%%, with "
            "%.1f%% | %s" % (part, tl["n"], CV.margins(tl), tl["dd_inc"] * 100, tl["dd_cha"] * 100,
                             "PASS" if tl["pass"] else "FAIL"))


def s3_breach_words(tl):
    b = [n for n, f in (("max fall", tl["breach_dd"]), ("worst month", tl["breach_wm"])) if f]
    return " and ".join(b) if b else "neither"


# =====================================================================================================================
# R33: S4 rebuild on an absolute footing
# =====================================================================================================================
def s4_line(part, s4, key, rbv):
    import core_v1 as CV
    c = CV.cell
    return ("S4 | %s (rebuild key %s, %s) | engine Sharpe %s, mean %s %%/yr | rebuild Sharpe %s, mean %s %%/yr | "
            "relative difference Sharpe %.3f, mean %.3f (limit %.2f) | common months %d, correlation %s | %s" % (
                part, key, rbv, c(s4["eng_sr"], s4["n_eng"]), c(s4["eng_mean"] * 100, s4["n_eng"]),
                c(s4["rb_sr"], s4["n_rb"]), c(s4["rb_mean"] * 100, s4["n_rb"]), s4["rel_sr"], s4["rel_mean"],
                CV.S4_TOL, s4["n_common"], c(s4["corr"], s4["n_common"]), "PASS" if s4["pass"] else "FAIL"))


def s4_reported_line(key, s4):
    import core_v1 as CV
    c = CV.cell
    return ("S4 REPORTED | %s | engine Sharpe %s, mean %s %%/yr | rebuild Sharpe %s, mean %s %%/yr | relative "
            "difference Sharpe %.3f, mean %.3f | common months %d, correlation %s (not decisive)" % (
                key, c(s4["eng_sr"], s4["n_eng"]), c(s4["eng_mean"] * 100, s4["n_eng"]),
                c(s4["rb_sr"], s4["n_rb"]), c(s4["rb_mean"] * 100, s4["n_rb"]), s4["rel_sr"], s4["rel_mean"],
                s4["n_common"], c(s4["corr"], s4["n_common"])))


def s4_abs(eng, rb):
    """Absolute footing: Sharpe and mean of each over its own months in 1975-01..2010-12 (as core_v1.s4_row), their
    differences (rebuild minus engine), common months, correlation and both Sharpes on the common months."""
    import core_v1 as CV
    s = CV.s4_row(eng, rb)
    e, r = CV._cut(eng), CV._cut(rb.astype(float))
    j = pd.concat([e, r], axis=1).dropna()
    s["d_sr"] = s["rb_sr"] - s["eng_sr"]
    s["d_mean"] = (s["rb_mean"] - s["eng_mean"]) * 100
    s["c_eng_sr"] = sharpe(j.iloc[:, 0]) if len(j) else float("nan")
    s["c_rb_sr"] = sharpe(j.iloc[:, 1]) if len(j) else float("nan")
    return s


# =====================================================================================================================
# R05: synthetic false-fail rate of S3 (synthetic data only)
# =====================================================================================================================
def garch_t(rng, shape, T, df=GEN["df"], a=GEN["a"], b=GEN["b"], ar=0.0, burn=100):
    """Copied unchanged from tools/power/power_3_3.py garch_t (equality checked in tests/gm_repairs_smoke.py):
    GARCH(1,1) with Student-t(df) innovations, unconditional variance 1; optional AR(1) filter keeping var 1."""
    if df is None:
        z = rng.standard_normal(shape + (T + burn,))
    else:
        z = rng.standard_t(df, size=shape + (T + burn,)) / np.sqrt(df / (df - 2.0))
    if a == 0 and b == 0:
        out = z[..., burn:]
    else:
        w = 1.0 - a - b
        h = np.ones(shape)
        e_prev = np.zeros(shape)
        out = np.empty(shape + (T + burn,))
        for t in range(T + burn):
            h = w + a * e_prev ** 2 + b * h
            e = np.sqrt(h) * z[..., t]
            out[..., t] = e
            e_prev = e
        out = out[..., burn:]
    if ar:
        y = np.empty_like(out)
        y[..., 0] = out[..., 0]
        k = np.sqrt(1 - ar * ar)
        for t in range(1, T):
            y[..., t] = ar * y[..., t - 1] + k * out[..., t]
        out = y
    return out


def maxdd_rows(r):
    """gm.stats.maxdd per row: compounded index from the first month (no start at 1), worst fall from its running peak."""
    c = np.cumprod(1 + r, axis=-1)
    return (c / np.maximum.accumulate(c, axis=-1) - 1).min(-1)


def _tovol(x):
    return x * (MV / x.std(axis=-1, ddof=1, keepdims=True))


def synth_books(tested, others, T=SYNTH_T, reps=SYNTH_REPS, seed=SYNTH_SEED, cell_id=0):
    """Synthetic books of one cell: parts = true Sharpe x 10%/12 + 10%/sqrt(12) x GARCH-t AR(0.1) noise (independent);
    with = equal-weight sum of all parts, without = of the others (tested part = the first); each book scaled to 10% by
    its full-sample volatility (power_3_3 convention). -> (with, without), arrays reps x T."""
    rng = np.random.default_rng([seed, cell_id])
    srs = np.array([tested] + list(others), dtype=float)
    z = garch_t(rng, (reps, len(srs)), T, ar=GEN["ar"])
    parts = srs[None, :, None] * VOL / 12 + MV * z
    return _tovol(parts.mean(axis=1)), _tovol(parts[:, 1:, :].mean(axis=1))


def s3_synth(tested, others, T=SYNTH_T, reps=SYNTH_REPS, seed=SYNTH_SEED, cell_id=0):
    """Share of replications in which S3 fails for the tested part (with's max fall worse by > 2 points or worst month
    worse by > 1 point than without's). -> (fail share, max-fall breach share, worst-month breach share)."""
    w, wo = synth_books(tested, others, T, reps, seed, cell_id)
    bdd = maxdd_rows(w) < maxdd_rows(wo) - 0.02
    bwm = w.min(-1) < wo.min(-1) - 0.01
    return float((bdd | bwm).mean()), float(bdd.mean()), float(bwm.mean())


SYNTH_CELLS = (
    ("trend-like", 1.19, (0.75, 0.01)), ("carry-like", 0.75, (1.19, 0.01)),
    ("generic", 0.4, (0.8, 0.8)), ("generic", 0.8, (0.8, 0.8)), ("generic", 1.2, (0.8, 0.8)),
)


def synth_rows(reps=SYNTH_REPS, T=SYNTH_T):
    """Every registered cell in its 3-part form and its 2-part form (the last 'other' removed). -> list of dicts."""
    out = []
    for i, (lab, t, o) in enumerate(SYNTH_CELLS):
        f3 = s3_synth(t, o, T=T, reps=reps, cell_id=2 * i)
        f2 = s3_synth(t, o[:1], T=T, reps=reps, cell_id=2 * i + 1)
        out.append({"label": lab, "tested": t, "others3": o, "others2": o[:1], "f3": f3, "f2": f2})
    return out


# =====================================================================================================================
# R18: missing commodity months (metadata only)
# =====================================================================================================================
def ranges(months):
    """Sorted Periods -> list of (first, last, count) of consecutive runs."""
    out = []
    for p in sorted(months):
        if out and p == out[-1][1] + 1:
            out[-1] = (out[-1][0], p, out[-1][2] + 1)
        else:
            out.append((p, p, 1))
    return out


def fmt_ranges(rs):
    return ", ".join(("%s" % a) if a == b else ("%s..%s" % (a, b)) for a, b, _n in rs) or "none"


def missing_design(x, end=DESIGN[1], later_value=False):
    """-> (first value, interior missing months, trailing missing months) between the first value and `end`.
    Interior = up to the last value at or before `end`, or up to `end` itself when the market has a value after `end`
    (later_value; then a missing `end` month is interior). Trailing = the run after the last value up to `end` (a market
    that ends by rule, e.g. cm_aqr_ew at 2000-12), printed separately (CHECK_REPAIRS_V1 item 2)."""
    f = x.first_valid_index()
    if f is None:
        return None, [], []
    e = pd.Period(end, "M")
    w = x.loc[(x.index >= f) & (x.index <= e)]
    lv = e if later_value else w.last_valid_index()
    inner = [p for p in w.index[w.isna()] if p <= lv]
    trail = [p for p in w.index[w.isna()] if p > lv]
    return f, inner, trail


def missing_window(x, first, a, b):
    """Missing months in a..b after the market's first value (first) and up to its last value inside a..b."""
    a, b = pd.Period(a, "M"), pd.Period(b, "M")
    w = x.loc[(x.index >= max(a, first)) & (x.index <= b)]
    lv = w.last_valid_index()
    if lv is None:
        return None, []
    w = w.loc[w.index <= lv]
    return lv, [p for p in w.index[w.isna()]]


def _fname(sym):
    return re.sub(r"[^A-Za-z0-9]", "_", sym)


def commodity_sources(P, k):
    """The raw files gm.panel reads for commodity k (free path): [(label, path or None, kind)], kind 'yahoo' (monthly
    bars, day >= 20 -> next month), 'stooq' (rows by date), 'eia' (daily xls). None = no raw bar file (AQR index)."""
    if k not in getattr(P, "COMMOD", {}):
        return [("no raw bar file read here (%s)" % k, None, None)]
    etf, fut, stq, _wb = P.COMMOD[k]
    out = []
    root = getattr(P, "EIA_ROOT", {}).get(k)
    if root:
        for c in (1, 2):
            out.append(("eia_%s%d.xls" % (root, c), os.path.join(P.RD, "eia_%s%d.xls" % (root, c)), "eia"))
    for sym in ([etf] if etf else []) + [fut]:
        n = "Y_" + _fname(sym) + ".csv"
        p = os.path.join(P.RD, n)
        out.append((n, p if os.path.exists(p) else os.path.join(P.RAW, n), "yahoo"))
    n = "S_" + _fname(stq) + ".csv"
    out.append((n, os.path.join(P.RD, n), "stooq"))
    return out


def raw_dates(path, kind):
    """The raw rows' dates (DatetimeIndex) of a source file; rows with a non-numeric value are dropped as gm.panel does.
    Values are read only to drop such rows and are never returned."""
    if kind == "eia":
        x = pd.read_excel(path, sheet_name="Data 1", header=2).iloc[:, :2]
        x.columns = ["date", "value"]
        v = pd.to_numeric(pd.Series(x["value"]).astype(str).str.replace(",", ".").str.strip(), errors="coerce")
        d = pd.to_datetime(x["date"], errors="coerce")
        d = d[v.notna() & d.notna()]
        return pd.DatetimeIndex(d).sort_values()
    s = pd.read_csv(path)
    if kind == "stooq":
        s = s.rename(columns={"Date": "date", "Close": "value"})
    if "value" not in s or "date" not in s:
        return pd.DatetimeIndex([])
    s = s[pd.to_numeric(s["value"], errors="coerce").notna()]
    return pd.DatetimeIndex(pd.to_datetime(s["date"], errors="coerce").dropna()).sort_values()


def month_of(d, kind):
    p = d.to_period("M")
    if kind == "yahoo" and d.day >= 20:
        p = p + 1
    return p


def stamps(path, kind, months):
    """-> text of the raw stamps per month (months: list of Periods): 'yyyy-mm: d1 d2' (dates as yyyy-mm-dd), 'none';
    daily files: 'yyyy-mm: last yyyy-mm-dd (n rows)'."""
    if path is None:
        return "no raw bar file"
    if not os.path.exists(path):
        return "file absent"
    try:
        d = raw_dates(path, kind)
    except Exception as e:  # noqa: BLE001
        return "unreadable (%s)" % type(e).__name__
    by = {}
    for x in d:
        by.setdefault(month_of(x, kind), []).append(x)
    out = []
    for m in months:
        xs = by.get(m, [])
        if not xs:
            out.append("%s: none" % m)
        elif kind == "eia":
            out.append("%s: last %s (%d rows)" % (m, max(xs).strftime("%Y-%m-%d"), len(xs)))
        else:
            out.append("%s: %s" % (m, " ".join(x.strftime("%Y-%m-%d") for x in sorted(xs))))
    return "; ".join(out)


def around(a, b, cap=3):
    """Price months a-1..b of a gap a..b (first `cap` and last `cap` when longer than 2 x cap)."""
    ms = list(pd.period_range(a - 1, b, freq="M"))
    if len(ms) > 2 * cap:
        return ms[:cap] + ms[-cap:], True
    return ms, False


# =====================================================================================================================
# R21 / R27: books on the holdout panel
# =====================================================================================================================
def drop_markets(h, cols):
    """A copy of the holdout panel dict (or a sealed dict with R, D, S) without the columns cols in R and the daily
    panel D; signals unchanged (family_positions only holds markets that are columns of R)."""
    cols = [c for c in cols if c in h["R"].columns]
    g = dict(h)
    g["R"] = h["R"].drop(columns=cols)
    g["D"] = h["D"].drop(columns=[c for c in cols if c in h["D"].columns])
    return g, cols


def run_open(h, cfg, tok):
    """holdout.run (k = 1, net, costs x1) with the repairs token."""
    _need(tok)
    return HO.run(h, cfg, tok)


def r27_variants(cols_present):
    """[(label, markets)]: ALL NAMED, ALL NAMED + COMMODITIES, then each group (only markets present in the panel)."""
    have = set(cols_present)
    named = []
    for _g, _l, ms in R27_GROUPS:
        named += [m for m in ms if m in have and m not in named]
    cm = sorted(c for c in cols_present if c.startswith("cm_"))
    out = [("ALL NAMED", named), ("ALL NAMED + COMMODITIES", named + [c for c in cm if c not in named])]
    for g, lab, ms in R27_GROUPS:
        out.append(("%s: %s" % (g, lab), [m for m in ms if m in have]))
    return out


# =====================================================================================================================
# R17: within-book decomposition
# =====================================================================================================================
def _fam_of(key):
    return "econ" if key.startswith("econ") else key


def book_scaler(R, cfg, D, S):
    """gm.book.run's non-parts path up to the book scaler, replicated (no grid, no placebo, no vol_days): -> (total,
    by_fam, s, vol, active). Checked by the caller against the engine's positions (positions_from)."""
    from gm import book as B
    fam, vol = B.family_positions(R, cfg, D, S)
    total = pd.DataFrame(0.0, index=R.index, columns=R.columns)
    by_fam = {f: pd.DataFrame(0.0, index=R.index, columns=R.columns) for f in fam}
    blocks = {}
    bw = cfg.get("block_vol_months", 36)
    for f, pos in fam.items():
        for c, p in pos.items():
            r = (p.shift(1) * R[p.columns]).sum(axis=1, min_count=1)
            k = (1.0 / (r.rolling(bw, min_periods=24).std() * np.sqrt(12))).shift(1).clip(upper=50)
            blocks[(f, c)] = r * k
            scaled = p.mul(k, axis=0) * B._fw(cfg, f)
            total[scaled.columns] = total[scaled.columns].add(scaled.fillna(0), fill_value=0)
            by_fam[f][scaled.columns] = by_fam[f][scaled.columns].add(scaled.fillna(0), fill_value=0)
    active = pd.concat(blocks, axis=1).notna().any(axis=1)
    raw = (total.shift(1) * R.fillna(0)).sum(axis=1).where(active)
    s = (cfg.get("book_vol", B.VOL_TARGET) / (raw.rolling(36, min_periods=24).std() * np.sqrt(12))).shift(1)
    return total, by_fam, s, vol, active


def positions_from(total, s, vol, cfg):
    """gm.book._finish's positions from total x s: per-market cap, gross cap (no pos_fix, no scenario limit)."""
    from gm import book as B
    pos = total.mul(s, axis=0)
    cap = (cfg.get("market_risk_cap", B.MARKET_RISK_CAP) * cfg.get("book_vol", B.VOL_TARGET) * 3) / vol
    pos = B.cap_positions(pos, cap, cfg.get("cap_groups"))
    gw = pd.Series({k: cfg.get("gross_weights", {}).get(k, 1.0) for k in pos.columns})
    g = (pos.abs() * gw).sum(axis=1)
    return pos.mul((cfg.get("gross_cap", B.GROSS_CAP) / g).clip(upper=1), axis=0)


def max_abs_diff(a, b):
    a, b = a.align(b, join="outer")
    x, y = a.to_numpy(dtype=float), b.to_numpy(dtype=float)
    na, nb = np.isnan(x), np.isnan(y)
    d = np.where(~na & ~nb, np.abs(x - y), 0.0)
    return float(d.max()) if d.size else 0.0, int((na != nb).sum())


def decompose(R, cfg, D, S, bk):
    """R17. bk: the engine's run_k1 output on the same inputs (R, D, S) for cfg (no parts, no grid, no delay). -> dict:
    contrib {trend, carry, econ, value: monthly series}, caps, costs, net, gross, s (book scaler by decision month),
    checks: pos_diff (positions re-formed from total x s vs the engine's), fam_diff (by_fam x s x shrink vs the engine's
    fam_pos), ident (max |sum of contributions + caps - costs - net|)."""
    if cfg.get("grid") or cfg.get("scenario_limit") or cfg.get("delay_months") or cfg.get("econ_structure") not in (
            None, "score_avg"):
        raise ValueError("decompose covers the A2-final book's code path only")
    total, by_fam, s, vol, _active = book_scaler(R, cfg, D, S)
    pos = positions_from(total, s, vol, cfg)
    pdiff = max_abs_diff(pos, bk["pos"])
    shrink = (bk["pos"].abs().sum(axis=1) / total.mul(s, axis=0).abs().sum(axis=1)).fillna(1)
    fdiff = (0.0, 0)
    for f, v in by_fam.items():
        m = max_abs_diff(v.mul(s * shrink, axis=0), bk["fam_pos"][f])
        fdiff = (max(fdiff[0], m[0]), fdiff[1] + m[1])
    RE = bk["R_earn"].reindex(index=R.index, columns=R.columns)
    gross, net = bk["gross"], bk["net"]
    contrib = {f: pd.Series(0.0, index=R.index) for f in FAMS}
    for key, fp in bk["fam_pos"].items():
        f = _fam_of(key)
        c = (fp.shift(1) * RE).sum(axis=1)
        contrib.setdefault(f, pd.Series(0.0, index=R.index))
        contrib[f] = contrib[f] + c
    contrib = {f: c.where(gross.notna()) for f, c in contrib.items()}
    ssum = sum(contrib.values())
    caps = gross - ssum
    costs = gross - net
    ident = (ssum + caps - costs - net).abs()
    return {"contrib": contrib, "caps": caps, "costs": costs, "net": net, "gross": gross, "s": s,
            "pos_diff": pdiff, "fam_diff": fdiff, "ident": float(ident.max()) if ident.notna().any() else 0.0}


def decomp_rows(dc, a, b):
    """Statistics of a decomposition over months a..b (b None = all): -> dict n, book sr, rows [(term, mean %/yr,
    Sharpe contribution, own Sharpe)], corr (DataFrame of the four contributions), sum_sc."""
    net = mcut(dc["net"], a, b)
    idx = net.index
    sd = float(net.std(ddof=1)) * np.sqrt(12)
    rows = []
    terms = [(f, dc["contrib"][f]) for f in FAMS if f in dc["contrib"]] + [("caps", dc["caps"]),
                                                                          ("costs", -dc["costs"])]
    tot = 0.0
    for lab, x in terms:
        y = x.reindex(idx).fillna(0.0)
        m = float(y.mean()) * 12
        sc = m / sd if sd > 0 else float("nan")
        tot += sc
        rows.append((lab, m * 100, sc, sharpe(y) if lab not in ("caps", "costs") else float("nan")))
    C = pd.DataFrame({f: dc["contrib"][f].reindex(idx) for f in FAMS if f in dc["contrib"]})
    return {"n": len(idx), "sr": sharpe(net), "rows": rows, "corr": C.corr(), "sum_sc": tot}


def scaler_rows(s, net, eras, E):
    """Book scaler by era (decision months in the era) and corr(s(t), net(t+1)) over net months in a window."""
    out = []
    for lab, a, b in eras:
        bb = str(E) if b is None else b
        x = mcut(s, a, bb)
        out.append(("2021-01..%s" % E if lab == "2021-E" else lab, len(x), float(x.mean()) if len(x) else float("nan"),
                    float(x.median()) if len(x) else float("nan")))
    return out


def scaler_corr(s, net, a, b):
    j = pd.concat([s.shift(1).rename("s"), net.rename("r")], axis=1).dropna()
    j = j.loc[(j.index >= pd.Period(a, "M")) & (j.index <= pd.Period(b, "M"))]
    return (float(j["s"].corr(j["r"])) if len(j) > 2 else float("nan")), len(j)
