"""holdout: the ONE-TIME holdout run of the A2-final book (gm/CHANGES.md "Holdout run (one time)", registered 2026-11-28
in 686e6b3 + addendum c19388c, BEFORE this code; TESTING_PROTOCOL 7.9, 7.13). Runs on the user's PC only (the A1 panel
exists there); tested in the cloud on synthetic panels only.

The seal stays where it is for every other caller: gm/seal.py, gm_engine (Cut, run), a1_panel, card_inputs, b2_batch
and diag_a2 are unchanged and keep cutting at 2010-12-31. This module reads past 2010 only through functions that
need an Unlock token, and an Unlock exists only when the freeze record's sha256 equals FREEZE_SHA and the one-time
marker is absent (entry item 8). The token is checked by identity of the registered sha256, so no other freeze file
can open it.

  Unlock(freeze_path, work, out)      the logged unlock (FreezeMismatch / MarkerExists); .mark(report_sha) writes the
                                      marker work/holdout_done_<freeze sha256>.txt (exclusive create)
  freeze_items(freeze) / check_freeze(freeze, found)     the items the job must find, and the mismatches
  build(M, a1, tok, cut=None)         holdout panel: free inputs without the 2010-12-31 cut (or cut at T for the
                                      truncation gate) + the A1 extension cells; signals recomputed as a1_panel.build
  run(h, cfg, tok, timing, ...)       a book or pod on the holdout panel (k = 1 / k = 0 / delay), seal=None
  CardInputsOpen(files, tok, cut)     LOCK_CARD_v1 verified, parsed without the 2010-12-31 drop (or cut at T)
  card_view(h, ci, tok) / card_nets(inp)   the four B2 Incubator card rules at their B2 held size
  card4_r1(inp)                       card 4 R1 windows for every year whose entry is inside the data (B2 logic)
  same(a, b, last)                    equality on months <= last (tolerance 1e-12, missing pattern identical)
  window_end(h, net)                  the registered window rule (entry item 3)
  criteria(x, spx)                    the six decisive criteria (entry item 4)
  quarters(x), quarter_lines(...)     the quarterly view (entry item 5)
  report(...)                         every report line, formed before the marker (entry item 8)
Nothing here prints; report() returns lines. Values of pods, card rules and markets only over >= 60 months (else count
and sign); the whole book's 2022 return and quarter returns as numbers (entry item 6).
"""
import contextlib
import hashlib
import io
import json
import math
import os

import numpy as np
import pandas as pd

VERSION = "holdout-1.0.2"   # 1.0.1 (CHANGES addendum 2): expected Sharpe from the "book" rows' inflation;
#                              1.0.2 (CHECK_HOLDOUT M1, M4, C2, C3, C6): report lines in the marker, precise criterion
#                              values, two-sided comparison, flat cells, no value on a truncation FAIL
FREEZE_SHA = "e0a9c597fe0b0140f5d14427861e30746807de033690d97f95a0d590ebc1396e"   # FREEZE_2026-11-28.json
FREEZE_NAME = "FREEZE_2026-11-28.json"
FINAL_NAME, FINAL_HASH = "gm-2.0.4-candidate-x1", "77374d7bef"
DESIGN_K1 = 1.439                        # A2 report, k = 1 net Sharpe 1975-2010 (checked by diag_a2.as_run)
START = pd.Period("2011-01", "M")
DESIGN_START, DESIGN_END = pd.Period("1975-01", "M"), pd.Period("2010-12", "M")
K1_CMP_END = pd.Period("2010-11", "M")   # 2010-12 differs by the holding cut (7.3 item 5): not compared
TOL = 1e-12
MIN_WINDOW = 120
COVER = 0.90
HOLDOUT_CUTS = ("2014-12-31", "2018-12-31", "2022-12-31")
ERAS = (("2011-15", "2011-01", "2015-12"), ("2016-20", "2016-01", "2020-12"), ("2021-E", "2021-01", None))
PODS = ("trend", "carry", "econ", "value")
CARDS = ("card 2 R1", "card 3 R2", "card 4 R1", "card 4 R5")
DELAYS = (0, 1, 3, 6, 12)
MIN_PRINT = 60
CRIT = (("C1", "net Sharpe", ">= 0.3"), ("C2", "worst fall", "> -25%"), ("C3", "correlation with the S&P", "<= 0.3"),
        ("C4", "calendar 2022", "> 0"), ("Q1", "complete quarters positive", ">= 50%"),
        ("Q2", "worst complete quarter", "> -12.5%"))
C19 = ("CONTEXT (register C19, never an excuse): cards 1-3 say guided or zero-rate policy starved macro playbooks for "
       "much of the window ('Macro has been dead for 10 or 15 years', MT069-C03-2); Tropin expects rules to decay "
       "(MT089-C06-3)")


class HoldoutLocked(RuntimeError):
    """A holdout function was called without the registered unlock."""


class FreezeMismatch(RuntimeError):
    pass


class MarkerExists(RuntimeError):
    pass


class GateFail(RuntimeError):
    pass


def file_sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def marker_path(work, sha=FREEZE_SHA):
    return os.path.join(work, "holdout_done_%s.txt" % sha)


class Unlock:
    """The one logged unlock (entry item 8). Raises FreezeMismatch when the freeze file is not the registered one and
    MarkerExists when the holdout has already been run (marker present)."""

    def __init__(self, freeze_path, work, out=print):
        if not os.path.exists(freeze_path):
            raise FreezeMismatch("freeze record not found")
        got = file_sha(freeze_path)
        if got != FREEZE_SHA:
            raise FreezeMismatch("freeze record sha256 %s is not the registered %s" % (got[:16], FREEZE_SHA[:16]))
        mp = marker_path(work)
        if os.path.exists(mp):
            raise MarkerExists("the holdout has already been run (marker %s)" % os.path.basename(mp))
        with open(freeze_path, encoding="utf-8") as f:
            self.freeze = json.load(f)
        self.freeze_sha = got
        self.work = work
        self.marker = mp
        self.marked = False
        out("HOLDOUT UNLOCK | %s | freeze sha256 %s = registered | marker %s absent | the 2010-12-31 seal is opened for "
            "this job only (gm/seal.py and every other caller unchanged)" % (VERSION, got[:16], os.path.basename(mp)))

    def mark(self, lines, job="gm_holdout_v1"):
        """Write the marker (exclusive create: a second writer fails): one header line with the report lines' sha256,
        then EVERY report line (CHECK_HOLDOUT M1: the durable copy of the result; a re-queue that truncates the runner's
        results file cannot remove it). Called after every gate and every report line, immediately before the first
        holdout statistic is printed. -> the marker path."""
        os.makedirs(self.work, exist_ok=True)
        with open(self.marker, "x", encoding="utf-8") as f:
            f.write("holdout run (one time) | job %s | %s | freeze sha256 %s | report lines sha256 %s | lines %d | "
                    "written %s\n" % (job, VERSION, self.freeze_sha, lines_sha(lines), len(lines),
                                      pd.Timestamp.utcnow().strftime("%Y-%m-%d %H:%M UTC")))
            for x in lines:
                f.write(x + "\n")
        self.marked = True
        return self.marker


def _need(tok):
    if not isinstance(tok, Unlock) or tok.freeze_sha != FREEZE_SHA:
        raise HoldoutLocked("holdout data path called without the registered unlock")


def _quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


# =====================================================================================================================
# freeze record
# =====================================================================================================================
def freeze_items(fr):
    """Flat {item: value} of everything the job must find equal (entry item 7)."""
    it = {"engine": fr["engine"]["version"], "engine_ref_sha": fr["engine"]["engine_ref_json_sha256"],
          "gm_files": fr["engine"]["gm_files_sha256"], "cfg": fr["config_hashes"],
          "free_digest": fr["data"]["free_inputs_original_digest"], "a1_panel_id": fr["data"]["a1_panel_id"],
          "bbg_lock": fr["data"]["bloomberg_lock_v2"], "card_lock": fr["data"]["card_inputs_lock_v1"],
          "trial_digest": fr["trial_log"]["digest"], "trial_rows": fr["trial_log"]["book_pod_rows"],
          "judged": fr["book_judged"]["cfg_hash"]}
    for k, v in fr["lib_sha256_existing"].items():
        it["lib:" + k] = v
    for k, v in fr["lib_sha256_lseg_code_imported_not_read"].items():
        it["lib:" + k] = v
    for k, v in fr["reports_pinned_lines_sha256"].items():
        it["report:" + k] = v
    return it


def check_freeze(fr, found):
    """-> list of (item, registered, found) for every item of found that differs (items not in found are not checked
    here; the job checks each in its own step). An item of found that the record lacks is a mismatch."""
    want = freeze_items(fr)
    bad = []
    for k, v in found.items():
        if k not in want or want[k] != v:
            bad.append((k, want.get(k), v))
    return bad


# =====================================================================================================================
# the holdout panel
# =====================================================================================================================
def _cells(a1, key, m):
    """Months the A1 build filled for (key, market) (a1['added'][(key, m)] = (first, last, n))."""
    first, last, _n = a1["added"][(key, m)]
    x = (a1["R"][m] if key == "R" else a1["S"][key][m])
    x = x.loc[(x.index >= pd.Period(first, "M")) & (x.index <= pd.Period(last, "M"))]
    return x.dropna()


def build(M, a1, tok, cut=None):
    """Entry item 2: the holdout panel. Free inputs through the same gm loaders WITHOUT the 2010-12-31 cut (cut = T:
    every loader cut at T by gm_engine.Cut, the truncation gate); the A1 block 1 cells (panel returns before each
    market's free start) copied; the signals recomputed on that panel (a1_panel.signals); the block 2 / 3 signal cells
    copied. Returns dict R, S, D, gspc, days (NYSE days = the ^GSPC dates), cut."""
    _need(tok)
    import a1_panel as A1
    import gm_engine as GE
    from gm import execution as EX
    P, G, DL = M["P"], M["G"], M["DL"]
    M["BBG"]._CACHE.clear()
    G._SDMX.clear()
    G._PIT.clear()
    Tp = pd.Period(pd.Timestamp(cut), "M") if cut is not None else None
    ctx = GE.Cut(M, cut) if cut is not None else contextlib.nullcontext()
    with ctx, contextlib.redirect_stdout(io.StringIO()):
        R, _src, _flag, _rf = P.build()
        D = DL.build()
        gspc = DL.yahoo_daily("^GSPC")
        R = R.copy()
        for (key, m) in sorted(a1["added"]):
            if key != "R":
                continue
            x = _cells(a1, key, m)
            if Tp is not None:
                x = x[x.index <= Tp]
            idx = x.index.intersection(R.index)
            if R.loc[idx, m].notna().any():
                raise GateFail("an A1 extension cell of %s has a free value in the holdout build" % m)
            R.loc[idx, m] = x.loc[idx].values
        S = A1.signals(M, R)
    S = {k: v.copy() for k, v in S.items()}
    for (key, m) in sorted(a1["added"]):
        if key == "R":
            continue
        x = _cells(a1, key, m)
        if Tp is not None:
            x = x[x.index <= Tp]
        idx = x.index.intersection(S[key].index)
        if S[key].loc[idx, m].notna().any():
            raise GateFail("an A1 extension cell of signal %s %s has a free value in the holdout build" % (key, m))
        S[key].loc[idx, m] = x.loc[idx].values
    days = EX.nyse_days(seal=None, gspc=gspc)
    return {"R": R, "S": S, "D": D, "gspc": gspc, "days": days, "cut": cut}


def run(h, cfg, tok, timing="k1", cost_mult=1.0, parts=None, delay=0):
    """A book (or a one-part pod book with parts) on the holdout panel, unsealed: k1 = gm.execution.run_k1, k0 =
    gm.book.run, delay = cfg delay_months (with k0 for the one-month delay line, with k1 for D5)."""
    _need(tok)
    from gm import book as B
    from gm import execution as EX
    c = dict(cfg, delay_months=delay) if delay else cfg
    kw = {} if parts is None else {"parts": parts}
    if timing == "k1":
        return _quiet(EX.run_k1, h["R"], c, h["D"], h["S"], h["days"], cost_mult=cost_mult, seal=None, **kw)
    return _quiet(B.run, h["R"], cost_mult=cost_mult, cfg=c, daily=h["D"], S=h["S"], seal=None, **kw)


# =====================================================================================================================
# comparisons
# =====================================================================================================================
def same(a, b, last, first=None):
    """a (holdout run) vs b (sealed run / A1 panel) on months <= last (and >= first), on the UNION of both frames'
    months and columns (a cell present in one only is a missing-pattern mismatch): -> (ok, cells, max abs diff,
    missing-pattern mismatches)."""
    if isinstance(a, pd.Series):
        a = a.to_frame("x")
    if isinstance(b, pd.Series):
        b = b.to_frame("x")

    def win(f):
        f = f.loc[f.index <= last]
        return f.loc[f.index >= first] if first is not None else f
    a, b = win(a), win(b)
    idx = a.index.union(b.index)
    cols = a.columns.union(b.columns, sort=False)
    a = a.reindex(index=idx, columns=cols)
    b = b.reindex(index=idx, columns=cols)
    x, y = a.to_numpy(dtype="float64"), b.to_numpy(dtype="float64")
    na, nb = np.isnan(x), np.isnan(y)
    d = np.where(~na & ~nb, np.abs(x - y), 0.0)
    mx = float(d.max()) if d.size else 0.0
    nm = int((na != nb).sum())
    return (mx <= TOL and nm == 0), int((~na | ~nb).sum()), mx, nm


def panel_identity(h, a1):
    """Entry item 9: the holdout panel = the A1 panel on 1975-01..2010-12 (R and every signal)."""
    rows = [("panel returns",) + same(h["R"], a1["R"], DESIGN_END)]
    for k in sorted(a1["S"]):
        rows.append(("signal %s" % k,) + same(h["S"][k], a1["S"][k], DESIGN_END))
    return rows


def book_identity(hb, sb, label):
    """Unsealed run hb vs sealed run sb: positions and k = 0 net to 2010-12, k = 1 net to 2010-11 (entry item 9).
    hb / sb: dicts with 'pos', 'net_k0' and 'net_k1'."""
    return [("%s positions (<= 2010-12)" % label,) + same(hb["pos"], sb["pos"], DESIGN_END),
            ("%s net k = 0 (<= 2010-12)" % label,) + same(hb["net_k0"], sb["net_k0"], DESIGN_END),
            ("%s net k = 1 (<= 2010-11; 2010-12 holding cut)" % label,) + same(hb["net_k1"], sb["net_k1"], K1_CMP_END)]


# =====================================================================================================================
# card inputs and the four Incubator card rules (descriptive)
# =====================================================================================================================
def _parse_open(raw, T=None):
    """card_inputs.parse_csv without the 2010-12-31 drop (T: drop observations after T, the truncation gate)."""
    import csv
    txt = raw.decode("utf-8", errors="replace").replace("\r", "")
    d, v = [], []
    for row in list(csv.reader(io.StringIO(txt)))[1:]:
        if len(row) < 2 or row[1].strip() in ("", "."):
            continue
        try:
            t = pd.Timestamp(row[0].strip())
            x = float(row[1])
        except (ValueError, TypeError):
            continue
        if T is None or t <= T:
            d.append(t)
            v.append(x)
    s = pd.Series(v, index=pd.DatetimeIndex(d), dtype=float)
    return s[~s.index.duplicated(keep="last")].sort_index()


def card_inputs_open(files, tok, cut=None):
    """LOCK_CARD_v1 checked file by file (card_inputs.Inputs), then parsed without the seal (or cut at T)."""
    _need(tok)
    import card_inputs as CIN
    ci = CIN.Inputs(files)                        # raises CardInputsError when a file differs from the lock
    T = pd.Timestamp(cut) if cut is not None else None
    ci._raw = {k: _parse_open(files[k], T) for k in CIN.FILES if k.endswith(".csv")}
    ci._cache = {}
    return ci


def _view(R, D, gspc, ci, days):
    import diag_preb as DP
    from gm import execution as EX
    lv = gspc.dropna().copy()
    lv.index = pd.DatetimeIndex(lv.index).normalize()
    lv = lv[~lv.index.duplicated(keep="last")].sort_index()
    spx_me = lv.groupby(lv.index.to_period("M")).last()
    vol = DP.card_vol(R, D)
    R1, flags = EX.k1_returns(R, D, days, seal=None)
    e = EX.spx_daily_excess(R, gspc, seal=None)
    return {"R": R, "D": D, "gspc": gspc, "ci": ci, "fxv": pd.DataFrame(index=R.index),
            "tb3": pd.Series(dtype=float), "eps": pd.Series(dtype=float), "days": days, "spx_me": spx_me, "vol": vol,
            "R1": R1, "flags": flags, "idx": R.index, "e": e}


def card_view(h, ci, tok):
    """b2_batch.card_inputs_view's inputs on the holdout panel, unsealed (the rules this run uses need neither the FX
    values, TB3MS nor the LSEG forward EPS: those are given empty)."""
    _need(tok)
    return _quiet(_view, h["R"], h["D"], h["gspc"], ci, h["days"])


def card_view_sealed(R, D, gspc, ci, days):
    """The sealed B2 view (b2_batch.card_inputs_view) with the same empty FX / TB3MS / EPS inputs."""
    import b2_batch as B2
    inp = _quiet(B2.card_inputs_view, R, D, gspc, ci, pd.DataFrame(index=R.index), pd.Series(dtype=float),
                 pd.Series(dtype=float), days)
    from gm import execution as EX
    inp["e"] = EX.spx_daily_excess(inp["R"], inp["gspc"])
    return inp


def _ext_days(days, horizon=90):
    """NYSE days + US business days (lsegdata calendar) for `horizon` calendar days after the last day: calendar
    arithmetic for windows that run past the data (diag_preb._ext_days for a last day of 2010-12-31: to 2011-03-31)."""
    import datetime as dt
    import lsegdata as LD
    d0 = pd.DatetimeIndex(days).normalize().unique().sort_values()
    last = d0[-1].date()
    ext, d = [], last + dt.timedelta(days=1)
    while d <= last + dt.timedelta(days=horizon):
        if d.weekday() < 5 and not (LD.hol_flag(d) & 1):
            ext.append(pd.Timestamp(d))
        d += dt.timedelta(days=1)
    return d0.append(pd.DatetimeIndex(ext))


def card4_r1(inp):
    """Card 4 R1 (year-end window) on the view's days, b2_batch.card4_windows / card4_daily / card4_run logic, with a
    window for every year Y >= 1974 whose nominal entry date (Oct 31 / Dec 15 of Y) is on or before the last data day.
    -> dict net (HELD x monthly net, 1974-01..the last day's month), held (months with a non-zero daily position)."""
    import b2_batch as B2
    import diag_preb as DP
    from gm import book as B
    days = pd.DatetimeIndex(inp["days"]).normalize().unique().sort_values()
    lastd = days[-1]
    E = _ext_days(days, 90)            # last day 2010-12-31: to 2011-03-31, as diag_preb._ext_days
    posd = {d: i for i, d in enumerate(E)}
    lv = inp["gspc"].dropna().copy()
    lv.index = pd.DatetimeIndex(lv.index).normalize()
    lv = lv[~lv.index.duplicated(keep="last")]
    lv = lv[lv.index <= lastd]

    def close(d):
        return float(lv.get(d, np.nan)) if d is not None else np.nan

    def prev(d):
        i = posd[d] - 1
        return E[i] if i >= 0 else None
    vers = ["%s/form %s" % (e, f) for e in ("oct", "dec") for f in ("A", "B", "C")]
    wins = []
    for ent in ("oct", "dec"):
        Y = 1974
        while True:
            nominal = pd.Timestamp("%d-10-31" % Y) if ent == "oct" else pd.Timestamp("%d-12-15" % Y)
            if nominal > lastd:
                break
            en = DP._on_before(E, nominal)
            ex = DP._on_before(E, "%d-01-15" % (Y + 1))
            bar = close(DP._on_before(E, "%d-12-31" % (Y - 1)))
            c = close(prev(en))
            dirs = {}
            for form in ("A", "B", "C"):
                if form == "A":
                    v = 1
                elif form == "B":
                    v = 1 if c > bar else 0
                else:
                    v = 1 if c > bar else (-1 if c < bar else 0)
                dirs["%s/form %s" % (ent, form)] = v
            wins.append((en, ex, dirs))
            Y += 1
    vol = inp["vol"]["eq_us_spx"]
    dd = E[E <= lastd]
    P = np.zeros(len(dd))
    for en, ex, dirs in wins:
        if en is None or ex is None:
            continue
        a, b = posd[en] + 1, posd[ex]
        if b < a:
            continue
        first = E[a]
        vm = vol.get(pd.Period(first, "M") - 1, np.nan)
        for vn in vers:
            d_ = dirs.get(vn, 0)
            if not d_ or vm != vm:
                continue
            bb = min(b, len(dd) - 1)
            if a <= bb:
                P[a:bb + 1] += d_ * 0.40 / vm
    P = pd.Series(P / len(vers), index=dd)
    e = inp["e"].reindex(P.index)
    ow, rolls = B.cost_bp("eq_us_spx")
    ow /= 1e4
    nxt = P.shift(-1).fillna(0.0)
    trade = (nxt - P).abs()
    trade.iloc[0] = trade.iloc[0] + abs(P.iloc[0])
    m = P.index.to_period("M")
    N = pd.Series(1, index=P.index).groupby(m).transform("sum")
    roll = P.abs() * ow * 2 * rolls / 12.0 / N
    net = (P * e).fillna(0.0).groupby(m).sum() - (trade * ow + roll).groupby(m).sum()
    grid = pd.period_range("1974-01", lastd.to_period("M"), freq="M")
    net = net.reindex(grid).fillna(0.0)
    held = P.ne(0).groupby(m).any().reindex(grid).fillna(False)
    return {"net": B2.HELD * net, "held": held.astype(bool)}


def card_nets(inp):
    """The four Incubator card rules' monthly net test returns (B2 held size) on the view: monthly rules by
    b2_batch.card_rules + rule_run (k = 1, the whole index), card 4 R1 by card4_r1. -> ({rule: net}, {rule: held})."""
    import b2_batch as B2
    rules = _quiet(B2.card_rules, inp)
    nets, held = {}, {}
    for n in CARDS:
        if n == "card 4 R1":
            r = card4_r1(inp)
            nets[n], held[n] = r["net"], r["held"]
        else:
            r = B2.rule_run(rules[n], inp)
            nets[n] = r["net_all"]
            held[n] = r["pos"].shift(1).fillna(0).ne(0).any(axis=1)      # earning position not zero
    return nets, held, rules


# =====================================================================================================================
# truncation gate (entry item 9)
# =====================================================================================================================
def trunc_stages(h, bk, cn):
    st = {"panel returns": (h["R"], 0), "signal E": (h["S"]["E"], 0), "signal C": (h["S"]["C"], 0),
          "signal V": (h["S"]["V"], 0), "positions (judged book)": (bk["pos"], 0), "net k = 1 (judged book)":
          (bk["net"], 1)}
    for n, x in cn.items():
        st["net %s" % n] = (x, 1)
    return st


def truncation(M, a1, files, tok, full_h, full_bk, full_cn, dates, out):
    """Per cut date T: the holdout build with every loader and the card inputs cut at T against the full build;
    stages <= T's month (returns earned in T's month: months before it). Prints PASS / FAIL and counts only."""
    _need(tok)
    from gm import config as CF
    ok_all = True
    full = trunc_stages(full_h, full_bk, full_cn)
    for T in dates:
        Tp = pd.Period(pd.Timestamp(T), "M")
        c = build(M, a1, tok, cut=T)
        bk = run(c, CF.A1_INCUMBENT, tok)
        ci = card_inputs_open(files, tok, cut=T)
        cn, _h, _r = card_nets(card_view(c, ci, tok))
        cut = trunc_stages(c, bk, cn)
        bad = []
        for name, (x, back) in full.items():
            ok, cells, mx, nm = same(x, cut[name][0], Tp - back)
            if not ok:
                bad.append("%s (%s)" % (name, "values differ" if mx > TOL else "missing pattern differs"))
        okT = not bad
        ok_all = ok_all and okT
        out("HOLDOUT TRUNC %s | stages %d | differing: %s | %s" % (T, len(full), "; ".join(bad) or "none",
                                                                  "PASS" if okT else "FAIL"))
    return ok_all


# =====================================================================================================================
# window (entry item 3)
# =====================================================================================================================
def window_end(h, net):
    """-> dict E, n, base (markets with a return in 2010-12), cover at E, early (markets whose last return is before
    E: (market, month)), gaps (months 2011-01..E without a book return), problems (STOP reasons)."""
    R = h["R"]
    have = set(pd.DatetimeIndex(h["days"]).to_period("M"))
    base = [c for c in R.columns if DESIGN_END in R.index and pd.notna(R.at[DESIGN_END, c])]
    nb = len(base)
    E = None
    for t in R.index:
        if t < START:
            continue
        if (t + 1) not in have or pd.isna(R.at[t, "eq_us_spx"]) or pd.isna(net.get(t, np.nan)):
            continue
        if R.loc[t, base].notna().sum() < COVER * nb:
            continue
        E = t if E is None or t > E else E
    out = {"E": E, "base": nb, "problems": []}
    if E is None:
        out["problems"].append("no month satisfies the window rule")
        return out
    w = net.loc[(net.index >= START) & (net.index <= E)]
    out["n"] = len(w)
    out["gaps"] = [str(p) for p in w.index[w.isna()]]
    out["cover"] = int(R.loc[E, base].notna().sum())
    out["early"] = sorted([(c, str(R[c].last_valid_index())) for c in base if R[c].last_valid_index() is not None and
                           R[c].last_valid_index() < E], key=lambda z: (z[1], z[0]))
    if out["gaps"]:
        out["problems"].append("book return missing in %d window months" % len(out["gaps"]))
    if out["n"] < MIN_WINDOW:
        out["problems"].append("window %d months < %d" % (out["n"], MIN_WINDOW))
    if E < pd.Period("2022-12", "M"):
        out["problems"].append("window ends before 2022-12 (C4 cannot be evaluated)")
    return out


def cut(x, a, b):
    a = pd.Period(a, "M")
    b = pd.Period(b, "M")
    return x.loc[(x.index >= a) & (x.index <= b)]


# =====================================================================================================================
# statistics (entry items 4-6)
# =====================================================================================================================
def sharpe(x):
    x = x.dropna()
    return float(x.mean() / x.std(ddof=1) * math.sqrt(12)) if len(x) > 12 and x.std(ddof=1) > 0 else float("nan")


def maxdd1(x):
    """Worst fall of the compounded index with the starting level 1 counted as a peak (C2)."""
    x = x.dropna()
    c = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy(dtype=float))])
    return float((c / np.maximum.accumulate(c) - 1).min())


def compound(x):
    return float(np.prod(1 + x.to_numpy(dtype=float)) - 1)


def quarters(x):
    """-> (complete: Series by quarter Period of compounded returns, partial: Series of the incomplete quarters)."""
    q = x.index.asfreq("Q")
    g = x.groupby(q)
    n = g.count()
    r = g.apply(lambda s: compound(s))
    return r[n == 3], r[n < 3]


def criteria(x, spx):
    """The six decisive criteria on a window's monthly net returns x (no gaps) and the panel S&P excess returns."""
    j = pd.concat([x.rename("x"), spx.reindex(x.index).rename("m")], axis=1).dropna()
    y22 = cut(x, "2022-01", "2022-12")
    qc, qp = quarters(x)
    v = {"C1": sharpe(x), "C2": maxdd1(x), "C3": float(j["x"].corr(j["m"])) if len(j) > 2 else float("nan"),
         "C4": compound(y22) if len(y22) == 12 else float("nan"),
         "Q1": float((qc > 0).mean()) if len(qc) else float("nan"), "Q2": float(qc.min()) if len(qc) else float("nan")}
    ok = {"C1": v["C1"] >= 0.3, "C2": v["C2"] > -0.25, "C3": v["C3"] <= 0.3, "C4": v["C4"] > 0, "Q1": v["Q1"] >= 0.5,
          "Q2": v["Q2"] > -0.125}
    ok = {k: bool(b) and v[k] == v[k] for k, b in ok.items()}
    return {"value": v, "pass": ok, "n": len(x), "corr_n": len(j), "quarters": qc, "partial": qp}


def verdict(ok):
    failed = [k for k, _l, _b in CRIT if not ok[k]]
    if not failed:
        return "HOLDOUT VERDICT PASS (6 of 6 criteria)"
    return "HOLDOUT VERDICT FAIL (%d of 6 criteria; failed: %s)" % (6 - len(failed), ", ".join(failed))


def quarter_view(qc):
    """Rolling 4 consecutive complete quarters with a positive compounded return (share, count) and the longest run
    of losing quarters (return below 0)."""
    vals = qc.to_numpy(dtype=float)
    od = np.array([p.ordinal for p in qc.index])
    cons = (od[3:] - od[:-3] == 3) if len(qc) >= 4 else np.array([], dtype=bool)
    r4 = np.array([np.prod(1 + vals[i:i + 4]) - 1 for i in range(len(qc) - 3)]) if len(qc) >= 4 else np.array([])
    r4 = r4[cons] if len(r4) else r4
    run_, best = 0, 0
    for v in vals:
        run_ = run_ + 1 if v < 0 else 0
        best = max(best, run_)
    return {"r4_share": float((r4 > 0).mean()) if len(r4) else float("nan"), "r4_n": int(len(r4)), "losing_run": best}


def expected_sharpe(design, si, book_only, holdout_sr, passed):
    """7.9 item 5 as the entry's item 4 and addendum 2 read it: inflation = the selection inflation over the family
    "book" rows (book_only); PASS -> design minus that inflation; FAIL -> the lower of that and the holdout net Sharpe;
    floored at 0 in both cases. si (all book / pod rows) is printed as context only."""
    base = design - book_only["inflation"]
    x = base if passed else min(base, holdout_sr)
    return {"design": design, "si": si, "book_only": book_only, "passed": bool(passed), "expected": max(0.0, x)}


def fmt_crit(k, v, precise=False):
    """precise (CRITERION lines and the trial-row note, CHECK_HOLDOUT M4): C1, C3 to 4 decimals, percentages to 3."""
    if v != v:
        return "n/a"
    if k in ("C1", "C3"):
        return ("%.4f" if precise else "%.2f") % v
    if k == "Q1":
        return ("%.3f%%" if precise else "%.1f%%") % (100 * v)
    return ("%+.3f%%" if precise else "%+.1f%%") % (100 * v)


def cell(v, n, fmt="%.2f"):
    """Print rule for pods, card rules and markets: the value over >= 60 months, else count and sign."""
    if v is None or v != v:
        return "n %d, n/a" % n
    if n >= MIN_PRINT:
        return (fmt % v) + " (%d)" % n
    return "n %d, sign %s" % (n, "+" if v > 0 else ("-" if v < 0 else "0"))


def sr_cell(b):
    """A block's Sharpe under the print rule; under 13 months (no Sharpe) the sign is the mean's."""
    if b["sr"] != b["sr"] and b["n"] > 12:
        return "flat (%d)" % b["n"]                       # no variation over >= 13 months (CHECK_HOLDOUT C3)
    v = b["sr"] if b["sr"] == b["sr"] else b["mean"]
    return cell(v, b["n"])


def stat_block(x):
    x = x.dropna()
    n = len(x)
    return {"n": n, "sr": sharpe(x), "mean": float(x.mean() * 12) if n else float("nan"),
            "vol": float(x.std(ddof=1) * math.sqrt(12)) if n > 1 else float("nan"), "dd": maxdd1(x) if n else
            float("nan")}


def fmt_block(b):
    n = b["n"]
    if n < MIN_PRINT:
        return "months %d | Sharpe %s" % (n, sr_cell(b))
    return "months %d | Sharpe %.2f | mean %+.2f %%/yr | vol %.2f %%/yr | worst fall %+.1f%%" % (
        n, b["sr"], 100 * b["mean"], 100 * b["vol"], 100 * b["dd"])


def eras_of(x, E):
    out = []
    for lab, a, b in ERAS:
        bb = str(E) if b is None else b
        out.append(("2021-01..%s" % E if lab == "2021-E" else lab, stat_block(cut(x, a, bb))))
    return out


# =====================================================================================================================
# every statistic of the report (entry items 4-6), computed before the marker
# =====================================================================================================================
def compute(h, tok, bk, bb, cn, held, win, trials_path, design_k1):
    """bk: judged-book runs {k1, k0, d1, x2}; bb: BASE runs {k1, k0}; cn / held: card nets and held months
    (card_nets); win: window_end's dict (no problems); trials_path: lib/gm/trials.csv; design_k1: the A2 report's
    k = 1 net Sharpe. -> the res dict report() reads."""
    _need(tok)
    import a2_batch as A2
    import postb2 as PS
    from gm import config as CF
    from gm import execution as EX
    E = win["E"]
    a, b = "2011-01", str(E)
    spx = h["R"]["eq_us_spx"]
    W = lambda x: cut(x, a, b)  # noqa: E731
    J = CF.A1_INCUMBENT
    res = {"window": win}
    res["crit"] = criteria(W(bk["k1"]["net"]), spx)
    res["base_crit"] = criteria(W(bb["k1"]["net"]), spx)
    res["variants"] = [("A2-final k = 0", criteria(W(bk["k0"]["net"]), spx)),
                       ("A2-final one-month delay (k = 0 path)", criteria(W(bk["d1"]["net"]), spx)),
                       ("A2-final costs x2 (k = 1)", criteria(W(bk["x2"]["net"]), spx)),
                       ("BASE gm-1.2.4 k = 1", res["base_crit"]),
                       ("BASE gm-1.2.4 k = 0", criteria(W(bb["k0"]["net"]), spx))]
    res["book_eras"] = eras_of(W(bk["k1"]["net"]), E)
    res["pods"] = {}
    for p in PODS:
        x = W(run(h, J, tok, parts={"alone": [(p, "*", "*")]})["net"])
        res["pods"][p] = {"all": stat_block(x), "eras": eras_of(x, E)}
    res["d5"] = []
    for d in DELAYS:
        if d == 0:
            res["d5"].append((d, res["pods"]["econ"]["all"]))
        else:
            x = W(run(h, J, tok, parts={"alone": [("econ", "*", "*")]}, delay=d)["net"])
            res["d5"].append((d, stat_block(x)))
    w4 = A2.p4(bk["k1"]["net"], spx)
    j4 = pd.concat([W(bk["k1"]["net"]), W(w4)], axis=1).dropna()
    res["p4"] = {"book": sharpe(j4.iloc[:, 0]), "hedged": sharpe(j4.iloc[:, 1]), "n": len(j4)}
    pos_w = bk["k1"]["pos"].loc[bk["k1"]["pos"].index <= E]
    fl = EX.flag_share_by_year(pos_w, bk["k1"]["k1_flags"])
    res["flags"] = {int(y): float(v) for y, v in fl.items() if 2011 <= int(y) <= E.year}
    res["cards"] = {}
    for n in CARDS:
        x = W(cn[n])
        res["cards"][n] = {"all": stat_block(x), "eras": eras_of(x, E), "held": int(W(held[n].astype(float)).sum())}
    si = A2.selection_inflation(trials_path)
    d_ = pd.read_csv(trials_path)
    bo = PS.selection_inflation_rows(list(pd.to_numeric(d_[d_["family"] == "book"]["sr_9010"],
                                                        errors="coerce").dropna().values))
    res["expected"] = expected_sharpe(design_k1, si, bo, res["crit"]["value"]["C1"], all(res["crit"]["pass"].values()))
    return res


# =====================================================================================================================
# the report (every line formed before the marker)
# =====================================================================================================================
def report(res):
    """res: dict built by the job (see tools/bbgq/jobs/gm_holdout_v1.py). -> list of lines."""
    L = []
    w = res["window"]
    E = w["E"]
    L.append("--- HOLDOUT RUN (one time; gm/CHANGES.md 'Holdout run (one time)', TESTING_PROTOCOL 7.13): the A2-final "
             "book %s (%s) at k = 1, net, 2011-01..%s; Core book v1 EMPTY (departure 7.13); nothing redesigned from "
             "this result" % (FINAL_NAME, FINAL_HASH, E))
    L.append("WINDOW | 2011-01..%s | months %d | complete quarters %d | markets with a return at %s: %d of the %d with a "
             "return in 2010-12 (rule >= %d%%) | markets whose last return is before %s: %s" % (
                 E, w["n"], len(res["crit"]["quarters"]), E, w["cover"], w["base"], int(COVER * 100), E,
                 ", ".join("%s %s" % z for z in w["early"]) or "none"))
    cr = res["crit"]
    for k, lab, bar in CRIT:
        L.append("CRITERION %s | %s | %s | bar %s | %s" % (k, lab, fmt_crit(k, cr["value"][k], precise=True), bar,
                                                          "PASS" if cr["pass"][k] else "FAIL"))
    L.append("CRITERIA NOTES | C3 over %d common months (panel eq_us_spx monthly excess return) | C2 counts the "
             "2010-12 close as a peak | Q1, Q2 over %d complete quarters (partial: %s)" % (
                 cr["corr_n"], len(cr["quarters"]), ", ".join(str(p) for p in cr["partial"].index) or "none"))
    L.append(verdict(cr["pass"]))
    ex = res["expected"]
    bo, sa = ex["book_only"], ex["si"]
    L.append("EXPECTED SHARPE (7.9 item 5, entry item 4 and addendum 2) | design net Sharpe k = 1 %.3f | selection "
             "inflation over the 'book' rows (%d rows with a 1990-2010 Sharpe, mean %.3f, sd %.3f, z %.2f) %+.2f | design "
             "minus inflation %+.2f | holdout net Sharpe %.2f | expected Sharpe %.2f (%s; floored at 0) | context, not "
             "used: all %d book / pod rows, inflation %+.2f -> design minus inflation %+.2f" % (
                 ex["design"], bo["n"], bo["mean"], bo["sd"], bo["z"], bo["inflation"], ex["design"] - bo["inflation"],
                 cr["value"]["C1"], ex["expected"],
                 "PASS: design minus inflation" if ex["passed"] else "FAIL: lower of design minus inflation and holdout",
                 sa["n"], sa["inflation"], ex["design"] - sa["inflation"]))
    L.append("CONSEQUENCE | %s" % (
        "the A2-final book may start the live paper record as the main candidate; BASE stays the paper book of record "
        "until a registered step changes that; no redesign from holdout data" if all(cr["pass"].values()) else
        "the A2-final book runs on paper labelled 'holdout failed', expected Sharpe marked down, no real-money step "
        "before the live checkpoints; no redesign from holdout data"))
    # ---- quarterly view (entry item 5)
    bq = res["crit"]["quarters"]
    base_q = res["base_crit"]["quarters"]
    L.append("--- QUARTERS (whole-book net returns, k = 1; print exception of entry item 6)")
    for p in bq.index:
        L.append("QUARTER | %s | book %+.2f%% | BASE %s" % (p, 100 * bq[p], ("%+.2f%%" % (100 * base_q[p])) if p in
                                                             base_q.index else "n/a"))
    for p in cr["partial"].index:
        bp = res["base_crit"]["partial"]
        L.append("QUARTER | %s (partial, not used by Q1 / Q2) | book %+.2f%% | BASE %s" % (
            p, 100 * cr["partial"][p], ("%+.2f%%" % (100 * bp[p])) if p in bp.index else "n/a"))
    for lab, q in (("book", bq), ("BASE", base_q)):
        v = quarter_view(q)
        L.append("QUARTERLY VIEW | %s | quarters positive %d of %d | rolling 4 quarters positive %s (%d windows) | "
                 "longest run of losing quarters %d" % (lab, int((q > 0).sum()), len(q), "%.1f%%" % (100 * v["r4_share"])
                                                        if v["r4_share"] == v["r4_share"] else "n/a", v["r4_n"],
                                                        v["losing_run"]))
    # ---- reported, not decisive (entry item 6)
    L.append("--- REPORTED, NOT DECISIVE (entry item 6)")
    for lab, c in res["variants"]:
        v = c["value"]
        L.append("BOOK | %s | %s | Sharpe %s | worst fall %s | corr S&P %s | 2022 %s | quarters positive %s | worst "
                 "quarter %s | criteria passed %d of 6" % (
                     lab, "months %d" % c["n"], fmt_crit("C1", v["C1"]), fmt_crit("C2", v["C2"]),
                     fmt_crit("C3", v["C3"]), fmt_crit("C4", v["C4"]), fmt_crit("Q1", v["Q1"]),
                     fmt_crit("Q2", v["Q2"]), sum(c["pass"].values())))
    for lab, b in res["book_eras"]:
        L.append("ERA | book k = 1 | %s | %s" % (lab, fmt_block(b)))
    for p in PODS:
        pb = res["pods"][p]
        L.append("POD | %s alone (one-part equal-risk book, k = 1) | window %s | eras %s" % (
            p, fmt_block(pb["all"]), " | ".join("%s %s" % (lab, sr_cell(b)) for lab, b in pb["eras"])))
    L.append("D5 | Economic trend alone, net, k = 1 | %s" % " | ".join(
        "delay %d: %s" % (d, sr_cell(b)) for d, b in res["d5"]))
    p4 = res["p4"]
    L.append("P4 | book %s | S&P-hedged (expanding slope from 1975-01, first 1978-01; M1: S&P alone) %s" % (
        cell(p4["book"], p4["n"]), cell(p4["hedged"], p4["n"])))
    L.append("K1 FLAGGED SHARE | share of gross position in market-months on the k = 0 fallback, by year | %s" % (
        " | ".join("%d %.1f%%" % (y, 100 * v) for y, v in res["flags"].items() if v == v) or "none"))
    for n in CARDS:
        c = res["cards"][n]
        L.append("CARD | %s | B2 held size, versions averaged, DESCRIPTIVE (stays Incubator) | %s | held months %d | "
                 "eras %s" % (n, fmt_block(c["all"]), c["held"], " | ".join(
                     "%s %s" % (lab, sr_cell(b)) for lab, b in c["eras"])))
    L.append(C19)
    L.append("RULE 5 | the holdout counts as evidence only for parts documented before 2011 (Trend, ranked currency "
             "carry, energy carry, equity value); the verdict is on the whole book; no pod verdict (no Core part)")
    return L


def lines_sha(lines):
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def trial_row(res, engine_version):
    from gm import config as CF
    c = {"version": VERSION, "freeze": FREEZE_SHA[:16], "book": FINAL_HASH, "window": ["2011-01", str(res["window"]["E"])],
         "timing": "k1"}
    v = res["crit"]["value"]
    return {"trial": "Holdout run (one time): A2-final book %s, 2011-01..%s (k = 1)" % (FINAL_NAME, res["window"]["E"]),
            "family": "holdout", "hash": CF.cfg_hash(c),
            "note": "gm/CHANGES.md 'Holdout run (one time)', TESTING_PROTOCOL 7.13; engine %s; %s; freeze %s; %s; holdout "
                    "criteria %s" % (engine_version, VERSION, FREEZE_SHA[:16], verdict(res["crit"]["pass"]),
                                     ", ".join("%s %s" % (k, fmt_crit(k, v[k], precise=True)) for k, _l, _b in CRIT)),
            "config": json.dumps(c, sort_keys=True)}
