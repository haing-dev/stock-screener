"""ut_core: the WRDS core of the unusual-trades test (trial T011), part 1: outcomes and the metrics A1 and A2.

Every rule is a sentence of docs/research/unusual_trades/UT_REGISTRATION_v1.md (quoted in the docstring of the function
that codes it); technical choices follow UT_BUILD_NOTES_v1.md sections 2 to 4. Stages, one WRDS job each:

    import ut_core
    ut_core.<stage>(load, out, sql=sql, DATA=DATA)        stage in panel, cutoffs, flags_a, test_a

panel    stored sets ut_dsf_*, ut_del, ut_link, ut_rdq, ut_mkt (if it exists) and the packed SEC file ut_in_forms ->
         DATA/ut_work/main.npz (universe, returns, ratios, events that may be known by p, matching quantities) and
         DATA/ut_work/outcomes.npz (jumps, takeover days, forward returns: opened by test_a only).
cutoffs  section 6 on the design years -> DATA/ut_work/cutoffs.json.
flags_a  A1, A2 by section 5 and the order of rule 4.3, controls of section 7, COUNTS FIRST. Never opens outcomes.
test_a   section 7 on the test years (and the design years marked "not a test"), H = 1, 5, 20, the backward reading.

Nothing printed names a company, a stock number, a single stock-day or a date-level row: counts, shares, means,
t-values, percentile cut-offs and date ranges only.

HOW A NEW METRIC IS PLUGGED IN: add a Metric(...) to METRICS (families B, C, D: a `define` that returns candidate cells
and sides, e.g. from a table of (permno, public date, side) through candidates_from_table; `control_ok` = the
conditions of its definition other than the quantity; `pool` = the metric's extra control condition of section 7;
`under_4_4`; `state` for B3; `cut_keys` for section 6), and a stage pair flags_x / test_x that call run_flags and
run_test with the metric ids. The engine functions (rule_4_3_order, rule_4_4_not_a_reaction, controls_7,
outcome_3, monthly_test_7, newey_west_t, paper_return_7, backward_8) are not touched.
"""
import hashlib
import importlib
import json
import math
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd

VERSION = "ut_core-1.0.0"

# Every tuning number of the module, with the registration's words. R(key) returns the value.
REGISTERED = {
    "design": ((20100101, 20171231), "2: DESIGN years 2010-01-01 to 2017-12-31"),
    "test": ((20180101, 20251231), "2: TEST years 2018-01-01 to 2025-12-31 (CRSP ends 2025-12)"),
    "halves": (((20180101, 20211231), (20220101, 20251231)), "7: either half of them (2018-2021, 2022-2025)"),
    "min_close": (2.0, "2: close of $2 or more"),
    "min_mv": (100e6, "2: market value of $100m or more"),
    "min_dvol": (1e6, "2: median daily dollar volume of $1m or more over the 60 trading days to p-1"),
    "dvol_days": (60, "2: over the 60 trading days to p-1"),
    "hist_days": (250, "2: at least 250 trading days of history"),
    "jump": (0.10, "3: UP-JUMP ... +10% or more; DOWN-JUMP: -10% or less"),
    "jump_prev_close": (2.0, "3: close of the day before $2 or more"),
    "tko_months": (18, "3: a merger form dated within the 18 months before its last trading day"),
    "tko_back": (120, "3: between 120 trading days before the first form"),
    "tko_fwd": (10, "3: and 10 trading days after it"),
    "tko_min": (0.10, "3: when that return is +10% or more"),
    "tko_alt": (6, "3: among the six trading days that end on the first form"),
    "jump_only_after": (20241231, "3: A flag dated after 2024-12-31 is judged on the jump part of its outcome only"),
    "H": (20, "3: The window has H = 20 trading days for every labelled test"),
    "H_beside": ((1, 5), "3: H = 1 and 5 are printed beside it"),
    "buy": (1, "4.2: The paper position is bought at the close of p+1"),
    "sell": (21, "4.2: and sold at the close of p+21"),
    "one_flag": (20, "4.3 (iv): stops further flags of the same metric on that stock for 20 trading days"),
    "react_days": (5, "4.4: in the five trading days to and including p"),
    "merger_days": (250, "4.4: in the 250 trading days to and including p"),
    "ratio_days": (60, "4.5: the stock's own median of the 60 trading days before it"),
    "ratio_min": (40, "4.5: of which at least 40 must hold a value"),
    "a1_quiet": (0.02, "5 A1: absolute market-adjusted return is under 2%"),
    "a1_8k": ((-1, 0), "5 A1: no Form 8-K ... that became public on p-1 or p"),
    "a2_days": (5, "5 A2: market-adjusted return over the five days p-4 to p"),
    "a2_8k": ((-5, 0), "5 A2: no Form 8-K of the company that became public on p-5 to p"),
    "cut_pct": (99.0, "6: the 99th percentile of that quantity over all universe stock-days of the DESIGN years"),
    "a2_pct": (95.0, "6: for A2 each of its two quantities at its own 95th percentile, both required"),
    "ctrl_n": (3, "7: the three closest by the sum of two rank differences"),
    "ctrl_noflag": (20, "7: without a flag of that metric on p or in the 20 trading days before"),
    "sd_days": (60, "7: standard deviation of the daily market-adjusted return over the 60 trading days to p-1"),
    "r20_days": (20, "7: the market-adjusted return over the 20 trading days to p-1"),
    "usable_flags": (10, "7: A USABLE MONTH has ten or more flags (each with a control)"),
    "usable_days": (5, "7: on five or more different days"),
    "nw_lags": (1, "7: Newey-West, one lag"),
    "cost_big": (0.003, "7: a round-trip cost of 0.30% (market value of $2bn or more at p-1)"),
    "cost_small": (0.006, "7: or 0.60% (below)"),
    "cost_mv": (2e9, "7: market value of $2bn or more at p-1"),
    "del_cause": (-0.30, "7: a missing one counts -30% for a delisting for cause (CRSP's old codes 400 to 599)"),
    "too_few_flags": (300, "7: TOO FEW: fewer than 300 flags with a control"),
    "too_few_months": (24, "7: or fewer than 24 usable months"),
    "too_few_half": (12, "7: or fewer than 12 usable months in either half of them"),
    "back_win": ((-11, -2), "8: in the ten trading days a-11 to a-2"),
    "back_tko": ((20180101, 20241231), "8: all takeover announcement days of 2018 to 2024"),
    "rule_24_6": (20261231, "2: no return ending after 2026-12-31 is computed in this test"),
    # value names of CRSP's new format: TO BE CONFIRMED on WRDS (the panel prints every value with its count)
    "merger_actions": (("MER",), "3: CRSP's delisting action 'merger', the old codes 200 to 299 (CIZ name assumed)"),
    "cause_actions": (("LIQ", "DEL"), "7: a delisting for cause (CRSP's old codes 400 to 599) (CIZ names assumed)"),
}


def R(key):
    return REGISTERED[key][0]


DSF_BLOCKS = ["ut_dsf_%d" % y for y in range(2008, 2026, 2)]      # 2008-06-01 .. 2009-12-31, then two years each
MFORMS = ["425", "SC TO-T", "SC TO-C", "SC 14D9", "SC14D9C", "PREM14A", "DEFM14A", "PREM14C", "DEFM14C", "SC 13E3"]
WORK = "ut_work"
_OPENED = []                     # names of work files opened in this process (flags_a asserts "outcomes" is absent)

# Fama-French twelve industries from the SIC code (Kenneth French's definition; 12 = Other)
_FF12 = [
    (1, [(100, 999), (2000, 2399), (2700, 2749), (2770, 2799), (3100, 3199), (3940, 3989)]),
    (2, [(2500, 2519), (2590, 2599), (3630, 3659), (3710, 3711), (3714, 3714), (3716, 3716), (3750, 3751),
         (3792, 3792), (3900, 3939), (3990, 3999)]),
    (3, [(2520, 2589), (2600, 2699), (2750, 2769), (3000, 3099), (3200, 3569), (3580, 3629), (3700, 3709),
         (3712, 3713), (3715, 3715), (3717, 3749), (3752, 3791), (3793, 3799), (3830, 3839), (3860, 3899)]),
    (4, [(1200, 1399), (2900, 2999)]),
    (5, [(2800, 2829), (2840, 2899)]),
    (6, [(3570, 3579), (3660, 3692), (3694, 3699), (3810, 3829), (7370, 7379)]),
    (7, [(4800, 4899)]),
    (8, [(4900, 4949)]),
    (9, [(5000, 5999), (7200, 7299), (7600, 7699)]),
    (10, [(2830, 2839), (3693, 3693), (3840, 3859), (8000, 8099)]),
    (11, [(6000, 6999)]),
]


def ff12(sic):
    """7: the same one of the twelve Fama-French industries (CRSP's industry code as dated at p-1). A missing code
    falls in 12 (Other), as everything outside the eleven named groups."""
    sic = np.asarray(sic, dtype=np.float64)
    o = np.full(sic.shape, 12, dtype=np.int8)
    s = np.where(np.isfinite(sic), sic, -1).astype(np.int64)
    for k, rng in _FF12:
        for lo, hi in rng:
            o[(s >= lo) & (s <= hi)] = k
    return o


# ------------------------------------------------------------------------------------------------ plumbing
def _wdir(DATA):
    p = os.path.join(DATA, WORK)
    os.makedirs(p, exist_ok=True)
    return p


def _sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def _module_sha():
    return _sha_file(os.path.abspath(__file__))


def _save_npz(DATA, name, arrs):
    p = os.path.join(_wdir(DATA), name + ".npz")
    np.savez(p, **arrs)
    return p


def _load_npz(DATA, name):
    _OPENED.append(name)
    with np.load(os.path.join(DATA, WORK, name + ".npz"), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def _marker_write(DATA, stage, files, extra=None):
    m = {"version": VERSION, "module_sha256": _module_sha(), "stage": stage,
         "files": {os.path.basename(f): _sha_file(f) for f in files}}
    if extra:
        m.update(extra)
    with open(os.path.join(_wdir(DATA), stage + ".marker.json"), "w") as f:
        json.dump(m, f, indent=1)


def _marker_check(DATA, stage):
    """Every stage starts by checking that the stage before it finished (build note 3) and refuses otherwise."""
    p = os.path.join(DATA, WORK, stage + ".marker.json")
    if not os.path.exists(p):
        raise RuntimeError("REFUSED: stage %s has not finished (no marker)" % stage)
    m = json.load(open(p))
    if m.get("version") != VERSION:
        raise RuntimeError("REFUSED: marker of %s is from %s, this code is %s" % (stage, m.get("version"), VERSION))
    for f, h in m["files"].items():
        q = os.path.join(DATA, WORK, f)
        if not os.path.exists(q) or _sha_file(q) != h:
            raise RuntimeError("REFUSED: work file %s of stage %s is missing or changed" % (f, stage))
    return m


def _header(out, stage, inputs):
    out("%s | stage %s | module sha256 %s" % (VERSION, stage, _module_sha()))
    for k, v in inputs:
        out("  input %s: %s" % (k, v))


def _nstr(x):
    return "%d" % int(x)


def _ymd(a):
    return "%d" % int(a)


# ------------------------------------------------------------------------------------ window helpers (stock-aware)
def wsum(a, lo, hi, s0, s1):
    """sum of a[i+lo .. i+hi] over cells of the same stock (s0 / s1 = first / last cell of the cell's stock). The
    running sums restart at every stock, so that a value of one stock, or a later value of the same stock, cannot
    change a window sum of another cell even by rounding (hindsight guard)."""
    a = np.nan_to_num(np.asarray(a, dtype=np.float64))
    N = len(a)
    C = np.empty(N, dtype=np.float64)
    starts = np.flatnonzero(s0 == np.arange(N))
    ends = np.r_[starts[1:], N]
    for x, y in zip(starts.tolist(), ends.tolist()):
        np.cumsum(a[x:y], out=C[x:y])
    i = np.arange(N, dtype=np.int32 if N < 2 ** 31 - 1000 else np.int64)
    lo_i = np.maximum(i + lo, s0)
    hi_i = np.minimum(i + hi, s1)
    del i
    empty = lo_i > hi_i
    hi_c = np.clip(hi_i, 0, N - 1)
    lo_c = np.clip(lo_i - 1, 0, N - 1)
    r = C[hi_c] - np.where(lo_i > s0, C[lo_c], 0.0)
    r[empty] = 0.0
    return r


def roll_median_prev(x, w, minv):
    """median of x[i-w .. i-1] (finite values only; NaN when fewer than minv hold a value), one stock."""
    n = len(x)
    if n == 0:
        return np.zeros(0, dtype=np.float32)
    xp = np.concatenate([np.full(w, np.nan, dtype=np.float32), x.astype(np.float32)])
    win = np.lib.stride_tricks.sliding_window_view(xp, w)[:n]
    s = np.sort(win, axis=1)                       # NaN sort last
    k = np.isfinite(win).sum(axis=1)
    lo = np.clip((k - 1) // 2, 0, w - 1)
    hi = np.clip(k // 2, 0, w - 1)
    r = np.arange(n)
    med = 0.5 * (s[r, lo].astype(np.float64) + s[r, hi].astype(np.float64))
    med[k < max(minv, 1)] = np.nan
    return med.astype(np.float32)


def rule_4_5_ratio(x, w, minv):
    """4.5: A "ratio" = the value of the day over the stock's own median of the 60 trading days before it, of which
    at least 40 must hold a value. (One stock's cells; a median of zero gives no ratio.)"""
    m = roll_median_prev(x, w, minv)
    with np.errstate(invalid="ignore", divide="ignore"):
        rr = x / m
    rr[~(m > 0)] = np.nan
    return rr.astype(np.float32)


def _rank_avg(x):
    o = np.argsort(x, kind="mergesort")
    xs = x[o]
    _, inv, cnt = np.unique(xs, return_inverse=True, return_counts=True)
    cum = np.cumsum(cnt)
    avg = cum - (cnt - 1) / 2.0
    r = np.empty(len(x), dtype=np.float64)
    r[o] = avg[inv]
    return r


# ============================================================================================== PANEL
def _to_ymd(s):
    d = pd.to_datetime(s, errors="coerce")
    return np.where(d.notna(), d.dt.year * 10000 + d.dt.month * 100 + d.dt.day, 0).astype(np.int64)


def _load_dsf(load, out):
    cols = ["permno", "d", "sic", "prc", "ret", "vol", "shr", "cfs", "dl"]
    parts, info = [], []
    for nm in DSF_BLOCKS:
        df = load(nm, usecols=cols)
        info.append((nm, len(df)))
        parts.append({
            "permno": pd.to_numeric(df.permno, errors="coerce").fillna(-1).to_numpy(np.int64).astype(np.int32),
            "d": pd.to_numeric(df.d, errors="coerce").fillna(0).to_numpy(np.int64).astype(np.int32),
            "sic": pd.to_numeric(df.sic, errors="coerce").to_numpy(np.float32),
            "prc": pd.to_numeric(df.prc, errors="coerce").abs().to_numpy(np.float32),
            "ret": pd.to_numeric(df.ret, errors="coerce").to_numpy(np.float32),
            "vol": pd.to_numeric(df.vol, errors="coerce").to_numpy(np.float32),
            "shr": pd.to_numeric(df.shr, errors="coerce").to_numpy(np.float32),
            "cfs": pd.to_numeric(df.cfs, errors="coerce").to_numpy(np.float32),
            "dl": pd.to_numeric(df.dl, errors="coerce").fillna(0).to_numpy(np.int8),
        })
        del df
    D = {k: np.concatenate([p[k] for p in parts]) for k in cols}
    return D, info


def _packed(name):
    m = importlib.reload(sys.modules[name]) if name in sys.modules else importlib.import_module(name)
    d = m.load()
    return m, d


def share_factor_direction(stk, shr, cfs, have):
    """4.5 / 2: 'restated to the share units of day p with CRSP's factors'. The direction of CRSP's cumulative share
    factor is read from the data (as eq_rev N9): on days where the factor changes, a split raises the shares
    outstanding; if the factor falls at the same time, volume x factor is the restated volume (+1), else volume /
    factor (-1). Returns (direction, number of factor changes seen)."""
    same = np.zeros(len(stk), dtype=bool)
    same[1:] = (stk[1:] == stk[:-1]) & have[1:] & have[:-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        dc = np.zeros(len(stk))
        ds = np.zeros(len(stk))
        dc[1:] = np.log(cfs[1:] / cfs[:-1])
        ds[1:] = np.log(shr[1:] / shr[:-1])
    m = same & np.isfinite(dc) & np.isfinite(ds) & (np.abs(dc) > 1e-6) & (np.abs(ds) > 1e-6)
    n = int(m.sum())
    if n == 0:
        return 1, 0
    s = np.sign(dc[m] * ds[m])
    return (1 if np.median(s) < 0 else -1), n


def takeover_day_3(mar, f, lo_cell, hi_cell):
    """3: ANNOUNCEMENT DAY a = the trading day with the largest market-adjusted return between 120 trading days
    before the first form and 10 trading days after it, when that return is +10% or more; else the day with the
    largest market-adjusted return among the six trading days that end on the first form.
    mar: the stock's cells; f: the first form's cell; lo_cell / hi_cell: the stock's first / last cell.
    Returns (a, branch) with branch 1 or 2, or (-1, 0) when no day of the window has a return."""
    a0, a1 = max(f - R("tko_back"), lo_cell), min(f + R("tko_fwd"), hi_cell)
    w = mar[a0:a1 + 1]
    if np.isfinite(w).any():
        k = int(np.nanargmax(np.where(np.isfinite(w), w, -np.inf)))
        if w[k] >= R("tko_min"):
            return a0 + k, 1
    b0, b1 = max(f - (R("tko_alt") - 1), lo_cell), min(f, hi_cell)
    w = mar[b0:b1 + 1]
    if b1 < b0 or not np.isfinite(w).any():
        return -1, 0
    k = int(np.nanargmax(np.where(np.isfinite(w), w, -np.inf)))
    return b0 + k, 2


def rule_4_1_public_date(cal, filing_day):
    """4.1: A Form 4, a Schedule 13D or another SEC form: the trading day after its filing date (the files give no
    time of day). Returns the calendar index of the first trading day strictly after the filing date (len(cal) when
    none)."""
    return np.searchsorted(cal, np.asarray(filing_day, dtype=np.int64), side="right")


def _map_by_link(link, key, keyvals, days):
    """ties rows (key value, date) to CRSP stocks through the CRSP-Compustat link valid on that date. Returns
    (row index, permno) pairs."""
    df = pd.DataFrame({"row": np.arange(len(keyvals)), key: keyvals, "day": days})
    m = df.merge(link[[key, "permno", "l0", "l1"]], on=key, how="inner")
    m = m[(m.l0 <= m.day) & (m.day <= m.l1)].drop_duplicates(["row", "permno"])
    return m.row.to_numpy(np.int64), m.permno.to_numpy(np.int64)


def forward_paper_3(ret, s0, s1, delisted, dret, open_end):
    """4.2 / 7: the position is bought at the close of p+1 and sold at the close of p+21. Returns include CRSP's
    delisting return; after the last trading day the value stands still.
    ret: daily total returns per cell (NaN = none that day, counted as 0); s0/s1: first / last cell of the cell's
    stock (s1 = the last trading day); delisted / dret / open_end per cell of the stock: whether a delisting record
    exists, the delisting return to apply (missing already replaced), whether the stock's cells run to the end of the
    data (then a position that would pass the end is missing). NaN when the stock has no close at p+1."""
    N = len(ret)
    lg = np.log(np.maximum(1.0 + np.nan_to_num(ret.astype(np.float64)), 1e-12))
    C = np.cumsum(lg)
    del lg
    i = np.arange(N, dtype=np.int32 if N < 2 ** 31 - 1000 else np.int64)
    b = i + R("buy")
    s = i + R("sell")
    ok = b <= s1
    bb = np.minimum(b, s1)
    ss = np.minimum(s, s1)
    g = np.exp(C[ss] - C[bb])
    past = s > s1
    g = np.where(past & delisted, g * (1.0 + dret), g)
    f = g - 1.0
    f[~ok] = np.nan
    f[past & open_end] = np.nan
    return f.astype(np.float32)


def panel(load, out, sql=None, DATA=None):
    t0 = time.time()
    D, info = _load_dsf(load, out)
    dl_rows = int((D["dl"] == 1).sum())
    fm, F = _packed("ut_in_forms")
    link = load("ut_link")
    rdq = load("ut_rdq")
    dele = load("ut_del")
    try:
        mkt = load("ut_mkt")
    except Exception:  # noqa: BLE001
        mkt = None
    _header(out, "panel", [(n, "%d rows" % r) for n, r in info]
            + [("ut_link", "%d rows" % len(link)), ("ut_rdq", "%d rows" % len(rdq)), ("ut_del", "%d rows" % len(dele)),
               ("ut_mkt", ("%d rows" % len(mkt)) if mkt is not None else "absent"),
               ("ut_in_forms", "VERSION %s SHA256 %s ROWS %s" % (getattr(fm, "VERSION", "?"), getattr(fm, "SHA256", "?"),
                                                              getattr(fm, "ROWS", "?")))])
    assert int(D["d"].max()) <= R("rule_24_6"), "rule 24.6: a date after 2026-12-31"

    # ---- rows: ordinary trading rows (dl = 0) and delisting rows (dl = 1) apart
    keep = (D["dl"] == 0) & (D["permno"] > 0) & (D["d"] > 0)
    for k in D:
        D[k] = D[k][keep]
    o = np.lexsort((D["d"], D["permno"]))
    for k in D:
        D[k] = D[k][o]
    dup = np.zeros(len(o), dtype=bool)
    dup[1:] = (D["permno"][1:] == D["permno"][:-1]) & (D["d"][1:] == D["d"][:-1])
    for k in D:
        D[k] = D[k][~dup]
    cal = np.unique(D["d"])
    T = len(cal)
    ci = np.searchsorted(cal, D["d"]).astype(np.int64)
    perms, first = np.unique(D["permno"], return_index=True)
    last = np.r_[first[1:], len(D["permno"])] - 1
    c0, c1 = ci[first], ci[last]
    nspan = c1 - c0 + 1
    st0 = np.r_[0, np.cumsum(nspan)[:-1]].astype(np.int64)
    N = int(nspan.sum())
    K = len(perms)
    rowstk = np.repeat(np.arange(K), last - first + 1)
    cell = st0[rowstk] + ci - c0[rowstk]
    assert N < 2 ** 31 - 1000
    stk = np.repeat(np.arange(K, dtype=np.int32), nspan)
    s0 = np.repeat(st0.astype(np.int32), nspan)
    s1 = (s0 + np.repeat(nspan.astype(np.int32), nspan) - 1).astype(np.int32)
    cix = (np.arange(N, dtype=np.int64) - s0 + np.repeat(c0, nspan)).astype(np.int32)   # calendar index of the cell
    out("rows kept %d (duplicates dropped %d; delisting rows %d set apart); stocks %d; trading days %d (%s .. %s); "
        "cells %d" % (len(ci), int(dup.sum()), dl_rows, K, T, _ymd(cal[0]), _ymd(cal[-1]), N))

    def dense(v, dtype=np.float32, fill=np.nan):
        a = np.full(N, fill, dtype=dtype)
        a[cell] = v
        return a

    have = dense(np.ones(len(cell), dtype=bool), bool, False)
    prc = dense(D.pop("prc"))
    prc[~(prc > 0)] = np.nan
    ret = dense(D.pop("ret"))
    vol = dense(D.pop("vol"))
    shr = dense(D.pop("shr"))
    cfs = dense(D.pop("cfs"))
    sic = dense(D.pop("sic"))
    del D, cell, rowstk, ci
    mv = (prc.astype(np.float64) * shr * 1000.0).astype(np.float32)

    # ---- market return (build note 3)
    mk = None
    src = "fallback: value-weighted return of all ordinary common shares in the stored sets"
    if mkt is not None and len(mkt):
        c0_ = mkt.iloc[:, 0]
        md = c0_.to_numpy(np.int64) if pd.api.types.is_integer_dtype(c0_) else _to_ymd(c0_.astype(str))
        mr = pd.to_numeric(mkt.iloc[:, 1], errors="coerce").to_numpy(np.float64)
        mm = dict(zip(md.tolist(), mr.tolist()))
        cand = np.array([mm.get(int(d), np.nan) for d in cal])
        upto = cal <= 20251231
        if np.isfinite(cand[upto]).all() and cal[upto][-1] == cal[-1]:
            mk = cand
            src = "CRSP value-weighted index with dividends (ut_mkt): covers all %d trading days" % T
        else:
            src += " (ut_mkt misses %d of %d trading days)" % (int((~np.isfinite(cand[upto])).sum()), int(upto.sum()))
    if mk is None:
        w = np.full(N, np.nan)
        w[1:] = mv[:-1]
        w[s0 == np.arange(N)] = np.nan
        okw = np.isfinite(w) & np.isfinite(ret) & (w > 0)
        num = np.bincount(cix[okw], weights=w[okw] * ret[okw], minlength=T)
        den = np.bincount(cix[okw], weights=w[okw], minlength=T)
        with np.errstate(invalid="ignore", divide="ignore"):
            mk = np.where(den > 0, num / den, np.nan)
    out("market return: %s; days without one %d" % (src, int((~np.isfinite(mk)).sum())))
    mkc = mk[cix].astype(np.float32)
    mar = ret - mkc

    # ---- restated volume (rule 4.5 / section 2)
    sdir, nfac = share_factor_direction(stk, shr, cfs, have)
    with np.errstate(invalid="ignore", divide="ignore"):
        av = vol * np.power(cfs, sdir)
    av[~(np.isfinite(av) & (vol >= 0))] = np.nan
    av = av.astype(np.float32)
    out("share factor direction %+d (from %d factor changes); days with volume %d" % (sdir, nfac, int(np.isfinite(av).sum())))
    dv = prc * vol                                      # dollar volume as it stood on the day
    del vol, cfs

    # ---- per stock rolling medians
    ratio = np.full(N, np.nan, dtype=np.float32)
    mdv = np.full(N, np.nan, dtype=np.float32)
    t1 = time.time()
    W, MINV = R("ratio_days"), R("ratio_min")
    for k in range(K):
        a, b = st0[k], st0[k] + nspan[k]
        ratio[a:b] = rule_4_5_ratio(av[a:b], W, MINV)
        mdv[a:b] = roll_median_prev(dv[a:b], R("dvol_days"), 1)
    del av, dv
    out("rolling medians: %.0f s" % (time.time() - t1))

    # ---- universe (section 2), judged on p-1
    universe = universe_2(have, prc, mv, mdv, s0)
    # ---- earnings days
    lk = link.copy()
    lk["gvkey"] = pd.to_numeric(lk.gvkey, errors="coerce")
    lk["permno"] = pd.to_numeric(lk.permno, errors="coerce")
    lk["cik"] = pd.to_numeric(lk.get("cik"), errors="coerce")
    lk["l0"] = _to_ymd(lk.linkdt)
    l1 = _to_ymd(lk.linkenddt)
    lk["l1"] = np.where(l1 > 0, l1, 20991231)
    lk = lk[lk.permno.notna() & lk.gvkey.notna()]
    pidx = {int(p): i for i, p in enumerate(perms)}

    def to_cells(permno, cidx):
        kk = np.array([pidx.get(int(p), -1) for p in permno], dtype=np.int64)
        okk = kk >= 0
        kk, cidx = kk[okk], np.asarray(cidx, dtype=np.int64)[okk]
        inside = (cidx >= c0[kk]) & (cidx <= c1[kk])
        return st0[kk[inside]] + cidx[inside] - c0[kk[inside]], int((~inside).sum())

    earn = np.zeros(N, dtype=np.int8)
    rq = rdq.copy()
    rq["gvkey"] = pd.to_numeric(rq.gvkey, errors="coerce")
    rq["r"] = _to_ymd(rq.rdq)
    nq = len(rq)
    rows, pm = _map_by_link(lk, "gvkey", rq.gvkey.to_numpy(), np.where(rq.r > 0, rq.r, _to_ymd(rq.datadate)))
    nolink_q = nq - len(np.unique(rows))
    rr_ = rq.r.to_numpy()[rows]
    has = rr_ > 0
    n_noday = int((~has).sum())
    e_cells, n_out_e = earnings_days_3(cal, rr_[has], pm[has], to_cells)
    earn[e_cells] = 1
    out("earnings: quarters %d; tied to a stock %d; without a report date (no earnings day) %d; earnings stock-days "
        "%d" % (nq, len(rows), n_noday, int(earn.sum())))

    # ---- SEC forms (ut_in_forms): public days (rule 4.1), tied through the link valid on the form's date
    fk, fday, fcik = F["kind"].astype(np.int64), F["day"].astype(np.int64), F["cik"].astype(np.int64)
    rows, pm = _map_by_link(lk[lk.cik.notna()], "cik", fcik, fday)
    pub = rule_4_1_public_date(cal, fday[rows])
    inc = pub < T
    f8k = np.zeros(N, dtype=np.int8)
    mform = np.zeros(N, dtype=np.int8)
    sc13d = np.zeros(N, dtype=np.int8)
    cnt = {}
    for kind, arr, nm in ((2, f8k, "Form 8-K"), (1, mform, "merger forms"), (3, sc13d, "first Schedule 13D")):
        m = (fk[rows] == kind) & inc
        cc, nout = to_cells(pm[m], pub[m])
        arr[cc] = 1
        cnt[nm] = (int((fk == kind).sum()), int(m.sum()), int(arr.sum()))
    for nm, (a_, b_, c_) in cnt.items():
        out("%s: index lines %d; tied to a stock %d; stock-days public %d" % (nm, a_, b_, c_))

    # ---- jumps (section 3) and rule 4.4 inputs
    prevc = np.full(N, np.nan)
    prevc[1:] = prc[:-1]
    prevc[s0 == np.arange(N)] = np.nan
    J = R("jump")
    okj = np.isfinite(mar) & (prevc >= R("jump_prev_close"))
    upj = (okj & (mar >= J)).astype(np.int8)
    dnj = (okj & (mar <= -J)).astype(np.int8)
    rd = R("react_days")
    react = wsum(upj + dnj + earn, -(rd - 1), 0, s0, s1) > 0
    mrg250 = wsum(mform, -(R("merger_days") - 1), 0, s0, s1) > 0
    out("up-jumps %d, down-jumps %d (all years in the stored sets)" % (int(upj.sum()), int(dnj.sum())))

    # ---- delistings and the takeover set (section 3)
    de = dele.copy()
    de["permno"] = pd.to_numeric(de.permno, errors="coerce")
    de["dd"] = _to_ymd(de.delistingdt)
    de = de.sort_values(["permno", "dd"]).drop_duplicates("permno", keep="last")
    act = de.delactiontype.astype(str).str.strip()
    vc = act.value_counts()
    out("delisting actions in ut_del (value: count): " + ", ".join("%s: %d" % (k, v) for k, v in vc.items()))
    dmap = dict(zip(de.permno.astype(np.int64), zip(act, pd.to_numeric(de.delret, errors="coerce"))))
    delisted_k = np.zeros(K, dtype=bool)
    dret_k = np.zeros(K)
    merger_k = np.zeros(K, dtype=bool)
    open_k = c1 == T - 1
    n_missing = [0, 0]
    for k, p in enumerate(perms):
        if open_k[k] or int(p) not in dmap:
            continue
        a_, r_ = dmap[int(p)]
        delisted_k[k] = True
        merger_k[k] = a_ in R("merger_actions")
        if np.isfinite(r_):
            dret_k[k] = r_
        else:
            cause = a_ in R("cause_actions")
            dret_k[k] = R("del_cause") if cause else 0.0
            n_missing[0 if cause else 1] += 1
    n_noclose = int(((~open_k) & (~delisted_k)).sum())
    out("stocks leaving before the end: %d with a delisting record (merger action %d), %d without one (value "
        "stands still); delisting returns missing: %d for cause (-30%%), %d other (0)"
        % (int(delisted_k.sum()), int(merger_k.sum()), n_noclose, n_missing[0], n_missing[1]))

    tko = np.zeros(N, dtype=np.int8)
    tko_info = takeover_set_3(perms, merger_k, c1, cal, st0, c0, fk, fday, rows, pm, mar, tko)
    out("takeover set: merger delistings %d; with a merger form in the 18 months %d; announcement day by branch 1 "
        "(largest return of +10%% or more) %d, by branch 2 (six days ending on the first form) %d; no day %d"
        % tuple(tko_info))

    # ---- matching quantities (section 7), all from days to p-1 (earnings in the window: the scheduled day)
    mvp = np.full(N, np.nan, dtype=np.float64)
    mvp[1:] = mv[:-1]
    mvp[s0 == np.arange(N)] = np.nan
    mvp = mvp.astype(np.float32)
    del shr, mv, mdv
    sicp = np.full(N, np.nan, dtype=np.float32)
    sicp[1:] = sic[:-1]
    sicp[s0 == np.arange(N)] = np.nan
    fifth = fifth_7(cix, T, universe, mvp)
    ind = ff12(sicp)
    sd60, r20 = _match_returns(mar, ret, mkc, s0, s1)
    lgm = np.log1p(np.nan_to_num(mkc))
    lgs = np.log(np.maximum(1.0 + np.nan_to_num(ret), 1e-12))
    r5 = (np.exp(wsum(lgs, -(R("a2_days") - 1), 0, s0, s1))
          - np.exp(wsum(lgm, -(R("a2_days") - 1), 0, s0, s1))).astype(np.float32)
    del lgs, lgm
    r5[~np.isfinite(mar)] = np.nan
    nr = wsum(np.isfinite(ratio).astype(np.float64), -4, 0, s0, s1)
    rmean5 = (wsum(ratio, -4, 0, s0, s1) / 5.0).astype(np.float32)
    rmean5[nr < 5] = np.nan
    ein = {}
    for H in (1, 5, R("H")):
        ein[H] = wsum(earn, 1, H, s0, s1) > 0

    # ---- forward paper returns (outcome side)
    fwd = forward_paper_3(ret, s0, s1, np.repeat(delisted_k, nspan), np.repeat(dret_k, nspan), np.repeat(open_k, nspan))
    out("universe stock-days %d (%s .. %s); in design years %d, in test years %d"
        % (int(universe.sum()), _ymd(cal[cix[universe]].min()) if universe.any() else "-",
           _ymd(cal[cix[universe]].max()) if universe.any() else "-",
           int((universe & _in(cal[cix], R("design"))).sum()), int((universe & _in(cal[cix], R("test"))).sum())))
    out("universe stock-days with a forward paper return %d" % int((universe & np.isfinite(fwd)).sum()))

    main = {"cal": cal.astype(np.int32), "perms": perms.astype(np.int64), "st0": st0, "nspan": nspan.astype(np.int64),
            "c0": c0.astype(np.int64), "stk": stk, "cix": cix, "univ": universe, "mar": mar.astype(np.float32),
            "ratio": ratio, "r5": r5.astype(np.float32), "rmean5": rmean5.astype(np.float32), "f8k": f8k,
            "react": react, "mrg250": mrg250, "fifth": fifth, "ff12": ind, "sd60": sd60.astype(np.float32),
            "r20": r20.astype(np.float32), "ein1": ein[1], "ein5": ein[5], "ein20": ein[R("H")],
            "mvp": mvp.astype(np.float32), "sc13d": sc13d, "earn": earn, "mform": mform}
    outc = {"upj": upj, "dnj": dnj, "tko": tko, "fwd": fwd}
    p1 = _save_npz(DATA, "main", main)
    p2 = _save_npz(DATA, "outcomes", outc)
    _marker_write(DATA, "panel", [p1, p2], {"market": src, "share_dir": sdir})
    out("work files: main.npz %.0f MB, outcomes.npz %.0f MB; panel %.0f s"
        % (os.path.getsize(p1) / 1e6, os.path.getsize(p2) / 1e6, time.time() - t0))


def _in(days, rng):
    return (days >= rng[0]) & (days <= rng[1])


def universe_2(have, prc, mv, mdv, s0):
    """2: Universe on day p, judged on day p-1: ordinary common shares of a US company on NYSE, NYSE American or
    Nasdaq in CRSP daily (the old share codes 10 and 11); close of $2 or more; market value of $100m or more; median
    daily dollar volume of $1m or more over the 60 trading days to p-1; at least 250 trading days of history.
    The $2, $100m and $1m tests use the price, volume and market value as they stood on the day, not adjusted.
    (The share filter is in the SQL of ut_pull_v1; mdv[p] is already the median over p-60 .. p-1.)"""
    N = len(have)
    first = s0 == np.arange(N)
    hist = np.cumsum(have.astype(np.int64)) - np.concatenate([[0], np.cumsum(have.astype(np.int64))])[s0]
    u = np.zeros(N, dtype=bool)
    with np.errstate(invalid="ignore"):
        u[1:] = (have[:-1] & (prc[:-1] >= R("min_close")) & (mv[:-1] >= R("min_mv"))
                 & (hist[:-1] >= R("hist_days")))
    u &= mdv >= R("min_dvol")
    u[first] = False
    return u


def earnings_days_3(cal, rdq, permno, to_cells):
    """3: An EARNINGS DAY is the report date of quarterly earnings in Compustat (rdq) and the next trading day; a
    quarter without a report date has no earnings day. (rdq on a day without trading: only the next trading day.)"""
    j = np.searchsorted(cal, rdq, side="left")
    on = (j < len(cal)) & (cal[np.minimum(j, len(cal) - 1)] == rdq)
    nxt = np.searchsorted(cal, rdq, side="right")
    cidx = np.concatenate([j[on], nxt[nxt < len(cal)]])
    pm = np.concatenate([permno[on], permno[nxt < len(cal)]])
    return to_cells(pm, cidx)


def takeover_set_3(perms, merger_k, c1, cal, st0, c0, fk, fday, rows, pm, mar, tko):
    """3: TAKEOVER BID: a company that leaves CRSP by a merger (CRSP's delisting action "merger") and has a merger
    form dated within the 18 months before its last trading day; THE FIRST FORM is the earliest such form inside
    those 18 months. (The first form's day = the first trading day on or after its filing date.)"""
    isf = fk[rows] == 1
    df = pd.DataFrame({"permno": pm[isf], "day": fday[rows][isf]})
    first_by = {}
    if len(df):
        for p, g in df.groupby("permno"):
            first_by[int(p)] = np.sort(g.day.to_numpy())
    n_m, n_f, b1, b2, nod = int(merger_k.sum()), 0, 0, 0, 0
    for k in np.where(merger_k)[0]:
        p = int(perms[k])
        L = int(cal[c1[k]])
        lo = int((pd.Timestamp(str(L)) - pd.DateOffset(months=R("tko_months"))).strftime("%Y%m%d"))
        ds = first_by.get(p)
        if ds is None:
            continue
        inw = ds[(ds >= lo) & (ds <= L)]
        if not len(inw):
            continue
        n_f += 1
        fci = int(np.searchsorted(cal, inw[0], side="left"))
        if fci < c0[k]:
            nod += 1
            continue
        a_lo, a_hi = int(st0[k]), int(st0[k] + c1[k] - c0[k])
        f = int(st0[k] + min(fci, c1[k]) - c0[k])
        a, br = takeover_day_3(mar, f, a_lo, a_hi)
        if br == 0:
            nod += 1
            continue
        tko[a] = 1
        b1 += br == 1
        b2 += br == 2
    return [n_m, n_f, b1, b2, nod]


def fifth_7(cix, T, universe, mvp):
    """7: in the same fifth of market value among universe stocks on p-1. Breakpoints from the p-1 market values of
    the stocks in the universe on p; any cell with a p-1 market value gets its fifth (1..5; 0 = none)."""
    N = len(cix)
    fifth = np.zeros(N, dtype=np.int8)
    okv = np.isfinite(mvp)
    order = np.argsort(cix, kind="stable")
    bounds = np.searchsorted(cix[order], np.arange(T + 1))
    for d in range(T):
        cc = order[bounds[d]:bounds[d + 1]]
        if not len(cc):
            continue
        u = cc[universe[cc] & okv[cc]]
        if not len(u):
            continue
        srt = np.sort(mvp[u])
        c2 = cc[okv[cc]]
        pos = np.searchsorted(srt, mvp[c2], side="left")
        fifth[c2] = np.minimum(5, pos * 5 // len(srt) + 1)
    return fifth


def _match_returns(mar, ret, mkc, s0, s1):
    """7: the standard deviation of the daily market-adjusted return over the 60 trading days to p-1, and the
    market-adjusted return over the 20 trading days to p-1 (compound stock return minus compound market return)."""
    W = R("sd_days")
    x = np.where(np.isfinite(mar), mar, 0.0)
    n = wsum(np.isfinite(mar).astype(np.float64), -W, -1, s0, s1)
    S1 = wsum(x, -W, -1, s0, s1)
    S2 = wsum(x * x, -W, -1, s0, s1)
    with np.errstate(invalid="ignore", divide="ignore"):
        var = (S2 - S1 * S1 / n) / (n - 1)
    del S1, S2
    sd = np.sqrt(np.maximum(var, 0.0)).astype(np.float32)
    del var
    sd[n < 2] = np.nan
    del n
    W2 = R("r20_days")
    lgs = np.log(np.maximum(1.0 + np.nan_to_num(ret), 1e-12))
    lgm = np.log1p(np.nan_to_num(mkc))
    r20 = (np.exp(wsum(lgs, -W2, -1, s0, s1)) - np.exp(wsum(lgm, -W2, -1, s0, s1))).astype(np.float32)
    del lgs, lgm
    nn = wsum(np.isfinite(ret).astype(np.float64), -W2, -1, s0, s1)
    r20[nn < 1] = np.nan
    return sd, r20


# ============================================================================================== METRICS
class Metric:
    """a metric record for the engine: id, side ('up' / 'down' / 'none'), outcome ('UP' / 'DOWN' / 'BIG'), whether
    rule 4.4 applies, whether it describes a state (B3), the cut-off keys of section 6, define(M, cuts) -> (cells,
    sides) meeting step (i) of rule 4.3, control_ok(M) -> the conditions of the definition other than the quantity,
    pool(M) -> the metric's extra control condition of section 7 (None: none)."""

    def __init__(self, mid, side, outcome, under_4_4, define, control_ok, pool=None, state=False, cut_keys=()):
        self.id, self.side, self.outcome, self.under_4_4 = mid, side, outcome, under_4_4
        self.define, self.control_ok, self.pool, self.state, self.cut_keys = define, control_ok, pool, state, cut_keys


def _s01(M):
    st0 = M["st0"].astype(np.int32)
    nspan = M["nspan"].astype(np.int32)
    s0 = np.repeat(st0, nspan)
    return s0, (s0 + np.repeat(nspan, nspan) - 1).astype(np.int32)


def _no8k(M, lo, hi):
    s0, s1 = M["_s0"], M["_s1"]
    return ~(wsum(M["f8k"], lo, hi, s0, s1) > 0)


def _a1_ok(M):
    """5 A1: on a day whose absolute market-adjusted return is under 2% and with no Form 8-K (8-K or 8-K/A, any item)
    of the company that became public on p-1 or p"""
    with np.errstate(invalid="ignore"):
        return (np.abs(M["mar"]) < R("a1_quiet")) & _no8k(M, *R("a1_8k"))


def _a1_define(M, cuts):
    """5 A1: share-volume ratio at or above its cut-off, on a quiet day without a Form 8-K (see _a1_ok)"""
    with np.errstate(invalid="ignore"):
        c = np.where((M["ratio"] >= cuts["A1.ratio"]) & _a1_ok(M))[0]
    return c, np.zeros(len(c), dtype=np.int8)


def _a2_ok(M):
    """5 A2: no Form 8-K of the company that became public on p-5 to p"""
    return _no8k(M, *R("a2_8k"))


def _a2_define(M, cuts):
    """5 A2: market-adjusted return over the five days p-4 to p at or above its cut-off, with the mean of the five
    days' volume ratios at or above its cut-off, and no Form 8-K public on p-5 to p"""
    with np.errstate(invalid="ignore"):
        c = np.where((M["r5"] >= cuts["A2.r5"]) & (M["rmean5"] >= cuts["A2.rmean5"]) & _a2_ok(M))[0]
    return c, np.ones(len(c), dtype=np.int8)


METRICS = {
    "A1": Metric("A1", "none", "BIG", True, _a1_define, _a1_ok, cut_keys=(("A1.ratio", "ratio", "cut_pct"),)),
    "A2": Metric("A2", "up", "UP", True, _a2_define, _a2_ok,
                 cut_keys=(("A2.r5", "r5", "a2_pct"), ("A2.rmean5", "rmean5", "a2_pct"))),
}


def candidates_from_table(M, permno, pday, side):
    """for families B, C, D: a table of candidate flags (permno, public date p as yyyymmdd trading day, side +1/-1)
    -> (cells, sides); rows whose stock or day is not in the panel are dropped."""
    cal, perms = M["cal"], M["perms"]
    k = np.searchsorted(perms, permno)
    k = np.minimum(k, len(perms) - 1)
    ok = perms[k] == permno
    j = np.searchsorted(cal, pday)
    ok &= (j < len(cal)) & (cal[np.minimum(j, len(cal) - 1)] == pday)
    k, j, side = k[ok], j[ok], np.asarray(side)[ok]
    ok2 = (j >= M["c0"][k]) & (j <= M["c0"][k] + M["nspan"][k] - 1)
    return (M["st0"][k] + j - M["c0"][k])[ok2], side[ok2]


# ============================================================================================== ENGINE
def rule_4_4_not_a_reaction(M):
    """4.4: A flag of families A, C, D or E is dropped when the stock had an up-jump, a down-jump or an earnings day
    in the five trading days to and including p, or when a merger form of the company became public (rule 1) in the
    250 trading days to and including p (whether or not the company later left CRSP). Returns True = dropped."""
    return M["react"] | M["mrg250"]


def rule_4_3_iv_one_flag(cells, stk, days):
    """4.3 (iv): ONE FLAG A STOCK: a flag that passed (i) to (iii) stops further flags of the same metric on that
    stock for 20 trading days. (Cells of one stock are consecutive trading days: a cell gap is a day gap. Only a flag
    kept blocks the next ones.)"""
    keep = np.zeros(len(cells), dtype=bool)
    last_s, last_c = -1, -10 ** 12
    for j, c in enumerate(cells):
        s = stk[c]
        if s != last_s or c - last_c > days:
            keep[j] = True
            last_s, last_c = s, c
    return keep


def rule_4_3_order(metric, M, cand, side):
    """4.3: ORDER. (i) the quantity of the metric meets its definition on p; (ii) the stock is in the universe on p;
    (iii) rule 4 below; (iv) ONE FLAG A STOCK ... A metric that describes a state (B3) flags on the first day the
    state holds and not again until the state has ended and begun anew; the 20 days do not apply to it.
    Returns (cells, sides, drop counts)."""
    o = np.argsort(cand, kind="stable")
    cand, side = np.asarray(cand)[o], np.asarray(side)[o]
    cnt = {"(i) definition": len(cand)}
    u = M["univ"][cand]
    cand, side = cand[u], side[u]
    cnt["(ii) not in universe"] = int((~u).sum())
    if metric.under_4_4:
        r = rule_4_4_not_a_reaction(M)[cand]
        cand, side = cand[~r], side[~r]
        cnt["(iii) rule 4.4"] = int(r.sum())
    else:
        cnt["(iii) rule 4.4"] = 0
    if not metric.state:
        k = rule_4_3_iv_one_flag(cand, M["stk"], R("one_flag"))
        cnt["(iv) one flag a stock"] = int((~k).sum())
        cand, side = cand[k], side[k]
    else:
        cnt["(iv) one flag a stock"] = 0
    cnt["flags"] = len(cand)
    return cand, side, cnt


def _byday(M):
    if "_order" not in M:
        cix = M["cix"]
        M["_order"] = np.argsort(cix, kind="stable")
        M["_bounds"] = np.searchsorted(cix[M["_order"]], np.arange(len(M["cal"]) + 1))
    return M["_order"], M["_bounds"]


def controls_7(metric, M, fcells, flag_ind=None, bar_flags=True):
    """7: CONTROLS of a flag dated p: universe stocks on p without a flag of that metric on p or in the 20 trading
    days before; passing rule 4.4 on p where the metric is under it; in the same fifth of market value among universe
    stocks on p-1 and the same one of the twelve Fama-French industries (CRSP's industry code as dated at p-1); with
    the same answer to "is an earnings day inside the outcome window". A control meets every condition of the flag's
    definition except the quantity at its cut-off ... Of those, the three closest by the sum of two rank differences
    (percentile ranks among the candidates of that flag together with the flagged stock, each quantity ranked on its
    own): the standard deviation of the daily market-adjusted return over the 60 trading days to p-1, and the
    market-adjusted return over the 20 trading days to p-1 (ties: the lower CRSP number). A stock may serve as a
    control of several flags. Fewer than three: those there are. None: the flag is left out and counted.
    Returns an int64 array (n flags, 3) of control cells, -1 where none. bar_flags=False: the backward reading."""
    s0, s1 = M["_s0"], M["_s1"]
    ok = M["univ"].copy()
    if bar_flags:
        ok &= ~(wsum(flag_ind, -R("ctrl_noflag"), 0, s0, s1) > 0)
    if metric.under_4_4:
        ok &= ~rule_4_4_not_a_reaction(M)
    ok &= metric.control_ok(M)
    if metric.pool is not None:
        ok &= metric.pool(M)
    sd, r20, fifth, ind, ein = M["sd60"], M["r20"], M["fifth"], M["ff12"], M["ein20"]
    ok &= np.isfinite(sd) & np.isfinite(r20) & (fifth > 0)
    perm_of = M["perms"][M["stk"]] if "_permcell" not in M else M["_permcell"]
    M["_permcell"] = perm_of
    order, bounds = _byday(M)
    n = R("ctrl_n")
    res = np.full((len(fcells), n), -1, dtype=np.int64)
    fcells = np.asarray(fcells, dtype=np.int64)
    fd = M["cix"][fcells]
    for d in np.unique(fd):
        cc = order[bounds[d]:bounds[d + 1]]
        pool = cc[ok[cc]]
        if not len(pool):
            continue
        pf, pi, pe, ps, pr, pp = fifth[pool], ind[pool], ein[pool], sd[pool], r20[pool], perm_of[pool]
        for j in np.where(fd == d)[0]:
            f = fcells[j]
            if not (np.isfinite(sd[f]) and np.isfinite(r20[f]) and fifth[f] > 0):
                continue
            m = (pf == fifth[f]) & (pi == ind[f]) & (pe == ein[f]) & (pool != f) & (M["stk"][pool] != M["stk"][f])
            if not m.any():
                continue
            c = pool[m]
            x1 = np.concatenate([ps[m], [sd[f]]]).astype(np.float64)
            x2 = np.concatenate([pr[m], [r20[f]]]).astype(np.float64)
            tot = len(x1)
            q1, q2 = _rank_avg(x1) / tot, _rank_avg(x2) / tot
            dist = np.abs(q1[:-1] - q1[-1]) + np.abs(q2[:-1] - q2[-1])
            pick = np.lexsort((pp[m], dist))[:n]
            res[j, :len(pick)] = c[pick]
    got = res >= 0
    # hindsight guard (build note 4): a control is a stock-day of its flag's own day p, never a later one
    assert (M["cix"][res[got]] == np.repeat(fd[:, None], n, axis=1)[got]).all()
    return res


def outcome_3(O, M, cells, kind, H):
    """3: Composite outcomes in the outcome window of a flag: UP = a takeover announcement day or an up-jump; DOWN = a
    down-jump; BIG = any of the three. A flag dated after 2024-12-31 is judged on the jump part of its outcome only,
    and so are its controls. 4.2: The outcome window of a flag is the trading days p+1 to p+H.
    cells: flag or control cells (a control is dated on its flag's day). Returns 0/1 (int8)."""
    s0, s1 = M["_s0"], M["_s1"]
    key = ("_oc", H)
    if key not in M:
        M[key] = {k: (wsum(O[k], 1, H, s0, s1) > 0).astype(np.int8) for k in ("upj", "dnj", "tko")}
    W = M[key]
    cells = np.asarray(cells, dtype=np.int64)
    day = M["cal"][M["cix"][cells]]
    tk = np.where(day <= R("jump_only_after"), W["tko"][cells], 0.0)
    if kind == "UP":
        v = W["upj"][cells] + tk
    elif kind == "DOWN":
        v = W["dnj"][cells]
    else:
        v = W["upj"][cells] + W["dnj"][cells] + tk
    return (v > 0).astype(np.int8)


def newey_west_t(x, lags=None):
    """7: the mean over its standard error (Newey-West, one lag). Returns (mean, se, t)."""
    lags = R("nw_lags") if lags is None else lags
    x = np.asarray(x, dtype=np.float64)
    T = len(x)
    if T < 2:
        return (float(x.mean()) if T else float("nan")), float("nan"), float("nan")
    m = x.mean()
    e = x - m
    v = e @ e / T
    for L in range(1, lags + 1):
        v += 2.0 * (1.0 - L / (lags + 1.0)) * (e[L:] @ e[:-L]) / T
    se = math.sqrt(v / T) if v > 0 else float("nan")
    return float(m), se, (float(m / se) if se and se == se and se > 0 else float("nan"))


def p_one_sided(t):
    """7: one-sided p from the normal distribution"""
    return float(0.5 * math.erfc(t / math.sqrt(2.0))) if t == t else float("nan")


def monthly_test_7(day, f_out, c_out):
    """7: THE TEST. A USABLE MONTH has ten or more flags (each with a control) on five or more different days. For
    each usable month, d = the flags' share minus their controls' share. The statistic is the mean of d over its
    standard error (Newey-West, one lag); one-sided p from the normal distribution.
    day: yyyymmdd of each flag with a control; f_out: 0/1; c_out: mean over its controls. Returns a dict."""
    day = np.asarray(day, dtype=np.int64)
    if not len(day):
        return {"months": 0, "usable": np.zeros(0, dtype=np.int64), "d": np.zeros(0), "mean": float("nan"),
                "t": float("nan"), "p": float("nan")}
    mon = day // 100
    df = pd.DataFrame({"m": mon, "day": day, "f": f_out, "c": c_out})
    g = df.groupby("m").agg(n=("f", "size"), nd=("day", "nunique"), f=("f", "mean"), c=("c", "mean"))
    u = g[(g.n >= R("usable_flags")) & (g.nd >= R("usable_days"))].sort_index()
    d = (u.f - u.c).to_numpy()
    mean, se, t = newey_west_t(d)
    return {"months": len(g), "usable": u.index.to_numpy(np.int64), "d": d, "mean": mean, "t": t, "p": p_one_sided(t)}


def cost_7(mvp):
    """7: minus a round-trip cost of 0.30% (market value of $2bn or more at p-1) or 0.60% (below)"""
    return np.where(mvp >= R("cost_mv"), R("cost_big"), R("cost_small"))


def side_7(metric, M, cells, sides):
    """7: for a down-side metric the position is short; for a metric without a side it takes the side of the stock's
    market-adjusted return over p-4 to p, long when that is zero or more. Returns +1 / -1 per flag."""
    if metric.side == "up":
        return np.ones(len(cells))
    if metric.side == "down":
        return -np.ones(len(cells))
    if metric.side == "none":
        r = M["r5"][cells]
        return np.where(np.isfinite(r) & (r < 0), -1.0, 1.0)
    return np.where(np.asarray(sides) < 0, -1.0, 1.0)


def paper_return_7(O, M, metric, fcells, sides, ctrl):
    """7: PAPER RETURN. The flag's return from the close of p+1 to the close of p+21 ..., minus the mean return of
    its controls taken on the flag's side, minus a round-trip cost ... Returns per flag (NaN when the flag or all its
    controls have no return)."""
    sg = side_7(metric, M, fcells, sides)
    fw = O["fwd"]
    rf = sg * fw[fcells]
    cm = np.where(ctrl >= 0, fw[np.maximum(ctrl, 0)], np.nan)
    with np.errstate(invalid="ignore"):
        cmean = np.nanmean(np.where(np.isfinite(cm), cm, np.nan), axis=1) if cm.size else np.zeros(0)
    return rf - sg * cmean - cost_7(M["mvp"][fcells].astype(np.float64))


def backward_8(metric, M, O, flag_ind):
    """8: BACKWARD. Of all up-jumps and down-jumps of the test years and all takeover announcement days of 2018 to
    2024: the share with a flag of each metric in the ten trading days a-11 to a-2, beside the share of the event
    stock's controls with a flag in the same ten days. These controls are drawn as in section 7 for the day a-2,
    except that having a flag does not bar them. Returns {event kind: (events, share flagged, events with controls,
    share flagged among them, controls' share)}."""
    s0, s1 = M["_s0"], M["_s1"]
    lo, hi = R("back_win")
    win = wsum(flag_ind, lo - hi, 0, s0, s1) > 0          # a flag in the ten days ending on the cell (cell = a-2)
    day = M["cal"][M["cix"]]
    res = {}
    for kind, arr, rng in (("up-jumps", O["upj"], R("test")), ("down-jumps", O["dnj"], R("test")),
                           ("takeover days", O["tko"], R("back_tko"))):
        ev = np.where((arr > 0) & _in(day, rng))[0]
        e2 = ev + hi
        ok = e2 >= s0[ev]
        e2 = e2[ok]
        nev = len(ev)
        fl = win[e2]
        ctrl = controls_7(metric, M, e2, bar_flags=False)
        has = (ctrl >= 0).any(axis=1)
        cw = np.where(ctrl >= 0, win[np.maximum(ctrl, 0)], np.nan)
        with np.errstate(invalid="ignore"):
            cs = np.nanmean(cw[has], axis=1) if has.any() else np.zeros(0)
        res[kind] = (nev, float(fl.mean()) if len(fl) else float("nan"), int(has.sum()),
                     float(fl[has].mean()) if has.any() else float("nan"), float(cs.mean()) if len(cs) else float("nan"))
    return res


# ============================================================================================== STAGES
def _load_main(DATA):
    M = _load_npz(DATA, "main")
    M["_s0"], M["_s1"] = _s01(M)
    return M


def section_6_cutoffs(M, metrics):
    """6: Every cut-off ... is the 99th percentile of that quantity over all universe stock-days of the DESIGN years,
    whatever else the definition asks of the day (...; for A2 each of its two quantities at its own 95th percentile,
    both required). Returns {key: (value, n stock-days)}."""
    day = M["cal"][M["cix"]]
    des = M["univ"] & _in(day, R("design"))
    cuts = {}
    for mid in metrics:
        for key, q, pk in METRICS[mid].cut_keys:
            v = M[q][des].astype(np.float64)
            v = v[np.isfinite(v)]
            cuts[key] = (float(np.percentile(v, R(pk))) if len(v) else float("nan"), int(len(v)))
    return cuts


def cutoffs(load, out, sql=None, DATA=None):
    _marker_check(DATA, "panel")
    _header(out, "cutoffs", [("marker panel", "ok")])
    M = _load_main(DATA)
    cuts = section_6_cutoffs(M, ["A1", "A2"])
    for k, (v, n) in cuts.items():
        out("cut-off %s = %.6g (percentile of %d universe stock-days of the design years)" % (k, v, n))
    p = os.path.join(_wdir(DATA), "cutoffs.json")
    with open(p, "w") as f:
        json.dump({k: v for k, (v, n) in cuts.items()}, f, indent=1)
    _marker_write(DATA, "cutoffs", [p])


def run_flags(M, mid, cuts):
    """flags of one metric by section 5 and the order of rule 4.3, then its controls by section 7."""
    met = METRICS[mid]
    cand, side = met.define(M, cuts)
    fl, sd, cnt = rule_4_3_order(met, M, cand, side)
    assert M["univ"][fl].all() and (not met.under_4_4 or not rule_4_4_not_a_reaction(M)[fl].any())
    ind = np.zeros(len(M["univ"]), dtype=np.int8)
    ind[fl] = 1
    ctrl = controls_7(met, M, fl, flag_ind=ind)
    return fl, sd, ctrl, cnt


def _years(M, cells):
    return (M["cal"][M["cix"][cells]] // 10000).astype(np.int64)


def flags_a(load, out, sql=None, DATA=None):
    _marker_check(DATA, "panel")
    _marker_check(DATA, "cutoffs")
    _header(out, "flags_a", [("markers panel, cutoffs", "ok")])
    warnings.filterwarnings("ignore", message="Mean of empty slice")
    start = len(_OPENED)
    M = _load_main(DATA)
    cuts = json.load(open(os.path.join(DATA, WORK, "cutoffs.json")))
    files = []
    for mid in ("A1", "A2"):
        fl, sd, ctrl, cnt = run_flags(M, mid, cuts)
        has = (ctrl >= 0).any(axis=1)
        out("%s: %s" % (mid, "; ".join("%s %d" % (k, v) for k, v in cnt.items())))
        out("%s: flags without a control (left out) %d; flags with a control %d; controls per flag: %s" % (
            mid, int((~has).sum()), int(has.sum()),
            ", ".join("%d: %d" % (k, int(((ctrl >= 0).sum(axis=1) == k).sum())) for k in range(R("ctrl_n") + 1))))
        y = _years(M, fl)
        out("%s COUNTS FIRST, flags with a control by year: %s" % (
            mid, ", ".join("%d: %d" % (yy, int((has & (y == yy)).sum())) for yy in np.unique(y))))
        out("%s flags without a control by year: %s" % (
            mid, ", ".join("%d: %d" % (yy, int((~has & (y == yy)).sum())) for yy in np.unique(y))))
        files.append(_save_npz(DATA, "flags_" + mid, {"cells": fl, "side": sd, "ctrl": ctrl}))
    assert "outcomes" not in _OPENED[start:], "flags_a opened the outcome arrays"
    _marker_write(DATA, "flags_a", files, {"cutoffs": cuts})


def _period_stats(O, M, met, fl, sd, ctrl, rng, H):
    has = (ctrl >= 0).any(axis=1)
    day = M["cal"][M["cix"][fl]]
    sel = has & _in(day, rng)
    f, c, s = fl[sel], ctrl[sel], sd[sel]
    fo = outcome_3(O, M, f, met.outcome, H).astype(np.float64)
    co = np.full(c.shape, np.nan)
    for j in range(c.shape[1]):
        m = c[:, j] >= 0
        co[m, j] = outcome_3(O, M, c[m, j], met.outcome, H)
    with np.errstate(invalid="ignore"):
        cm = np.nanmean(co, axis=1) if len(co) else np.zeros(0)
    res = {"n": int(sel.sum()), "fshare": float(fo.mean()) if len(fo) else float("nan"),
           "cshare": float(cm.mean()) if len(cm) else float("nan")}
    res["lift"] = res["fshare"] / res["cshare"] if res["cshare"] and res["cshare"] > 0 else float("nan")
    mt = monthly_test_7(day[sel], fo, cm)
    res.update({"months": mt["months"], "usable": len(mt["usable"]), "stat": mt["t"], "p": mt["p"],
                "dmean": mt["mean"]})
    halves = []
    for h in R("halves"):
        hm = _in(day[sel], h)
        fs, cs = (fo[hm].mean() if hm.any() else float("nan")), (cm[hm].mean() if hm.any() else float("nan"))
        um = int(np.isin(mt["usable"], np.unique(day[sel][hm] // 100)).sum())
        halves.append((int(hm.sum()), (fs / cs) if cs and cs > 0 else float("nan"), um))
    res["halves"] = halves
    pr = paper_return_7(O, M, met, f, s, c)
    okp = np.isfinite(pr)
    usable = set(mt["usable"].tolist())
    dfp = pd.DataFrame({"m": day[sel][okp] // 100, "r": pr[okp]})
    mm = dfp[dfp.m.isin(usable)].groupby("m").r.mean().sort_index().to_numpy()
    pm, _, pt = newey_west_t(mm)
    res.update({"paper_n": int(okp.sum()), "paper_missing": int((~okp).sum()), "paper_mean": pm, "paper_t": pt,
                "paper_months": len(mm)})
    return res


def _fmt(x, f="%.4f"):
    return "-" if x is None or (isinstance(x, float) and not x == x) else f % x


def _print_stats(out, mid, label, H, r):
    out("%s %s H=%d: flags with a control %d; share followed %s, controls %s, LIFT %s; halves (flags, lift, usable "
        "months): %s; months %d, usable %d; mean d %s, statistic %s, one-sided p %s; paper return: flags %d (no return "
        "%d), months %d, mean %s, t %s"
        % (mid, label, H, r["n"], _fmt(r["fshare"]), _fmt(r["cshare"]), _fmt(r["lift"], "%.3f"),
           "; ".join("%d, %s, %d" % (a, _fmt(b, "%.3f"), c) for a, b, c in r["halves"]), r["months"], r["usable"],
           _fmt(r["dmean"]), _fmt(r["stat"], "%.3f"), _fmt(r["p"], "%.4g"), r["paper_n"], r["paper_missing"],
           r["paper_months"], _fmt(r["paper_mean"], "%.5f"), _fmt(r["paper_t"], "%.3f")))


def run_test(O, M, mid, fl, sd, ctrl, out):
    warnings.filterwarnings("ignore", message="Mean of empty slice")
    met = METRICS[mid]
    res = {}
    for label, rng in (("TEST", R("test")), ("DESIGN (not a test)", R("design"))):
        for H in (R("H"),) + tuple(R("H_beside")):
            r = _period_stats(O, M, met, fl, sd, ctrl, rng, H)
            _print_stats(out, mid, label, H, r)
            res[(label, H)] = r
    t = res[("TEST", R("H"))]
    out("%s too-few inputs (test years, H=20): flags with a control %d (registered minimum %d), usable months %d "
        "(%d), per half %s (%d each)" % (mid, t["n"], R("too_few_flags"), t["usable"], R("too_few_months"),
                                        "/".join(str(h[2]) for h in t["halves"]), R("too_few_half")))
    has = (ctrl >= 0).any(axis=1)
    y = _years(M, fl)
    out("%s flags with a control by year: %s" % (mid, ", ".join("%d: %d" % (yy, int((has & (y == yy)).sum()))
                                                                for yy in np.unique(y))))
    ind = np.zeros(len(M["univ"]), dtype=np.int8)
    ind[fl] = 1
    bw = backward_8(met, M, O, ind)
    for k, (n, s, nc, s2, cs) in bw.items():
        out("%s BACKWARD %s: events %d, share with a flag in a-11..a-2 %s; events with controls %d: share %s, "
            "controls' share %s" % (mid, k, n, _fmt(s), nc, _fmt(s2), _fmt(cs)))
    return res, bw


def test_a(load, out, sql=None, DATA=None):
    _marker_check(DATA, "panel")
    _marker_check(DATA, "cutoffs")
    _marker_check(DATA, "flags_a")
    _header(out, "test_a", [("markers panel, cutoffs, flags_a", "ok")])
    M = _load_main(DATA)
    O = _load_npz(DATA, "outcomes")
    allres = {}
    for mid in ("A1", "A2"):
        Fz = _load_npz(DATA, "flags_" + mid)
        allres[mid] = run_test(O, M, mid, Fz["cells"], Fz["side"], Fz["ctrl"], out)
    out("no label is given here (labels need all ten p-values); Holm's method is not applied in this stage")
    return allres
