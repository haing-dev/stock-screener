"""eq_wf (runs on WRDS Cloud): forward purchase study (V04_REGISTRATION.md addendum A21, trial T007; spec
docs/research/equity/newsys/FORWARD_PURCHASE_STUDY_SPEC_v1.md, sections 3 to 8 binding; as-built note
docs/research/equity/newsys/FORWARD_PURCHASE_STUDY_AS_BUILT.md).

Do the new conviction purchases (NEW1) of concentrated 13F stock pickers, chosen by structure only, beat similar
stocks; do those of sector specialists inside their home sector; do those of pickers whose earlier purchases did well
(record known at the time). Sets the starting weight of the purchases family by the fixed rule of spec section 8.

pull(sql, save, load, out, budget=N)   resumable; one data set per quarter-end:
                                       wf_m_YYYYMM (2009-12 .. 2024-12): per 13F filer the number of 13F rows and a
                                         server-side loose count / value of its holdings in the 3,300 largest
                                         US-incorporated common lines (a superset test of spec section 3);
                                       wf_h_YYYYMM (2009-12 .. 2024-09): the holdings (filer, CRSP line, shares) of the
                                         filers that pass the loose test at q - 1, q or q + 1, CUSIPs matched to CRSP
                                         lines on the server;
                                       it relies on the eq_ref data sets already stored (ref_msf, ref_link, ref_gics,
                                       ref_ff, ref_dv_YYYY) and pulls none of them again
report(load, save, out)                refuses while any data set is missing; prints the spec section 6 report, the
                                       section 8 reading and the limits; counts and pooled statistics only (no filer,
                                       no company, no single purchase)

Every definition the spec leaves to eq_rev (eq_rev 1.1.0, imported, never copied): the stock set and sectors
(base_panel), the similar stocks (add_groups), the window returns and the excess over the similar stocks
(add_outcomes, window_returns, class Rets), the quarter bootstrap (boot_q), the Newey-West error (nw_se), the seal cut
(_cut_ym, _cut_date), the NEW1 weight (NEW1_W) and the filing start (OUTC["12f"]).

Dates. Quarter-ends read 2009-12 .. 2024-12; purchase quarter-ends 2011-12 .. 2024-09 (2013-12 .. 2024-09 for the
record lines); returns to 2025-12 (every input cut at 2025-12-31 on load). The picker set, home sector and record at
q use only filings of q and earlier quarter-ends and outcome windows that ended by q.

1.0.0 (2026-12-24): first version.
1.0.1 (2026-12-24, after the independent check CHECK_EQ_WF, before any pull): loose count limit n_lo <= 200 (NLO_MAX,
a true margin); PLUMBING prints the grey zones of the loose test and the near-boundary exact passes, and the purchases /
exits that need the sector fill; spec amendment 1: a candidate needs 60 kept calendar months (MIN_MONTHS), "both
shown" is one finding, two limits added; pull keeps only the wf_m sets in memory; error text masks every digit run and
CUSIP-like token; a "too few" line prints no counts; report() prints only a cleaned error and fails.
1.0.2 (2026-12-24, after the checker's re-read, before any pull): spec amendment 2: the S-own line split by home
sector (event and calendar line per GICS sector, described only); PLUMBING prints the exact passes that used the
count margin (n_lo 151-200) and the filer-quarters just outside it (n_lo 201-250); roster_ids() and sector_lines()
are separate functions (tested); no other change of definition.
1.0.3 (2026-12-24, after the checker's final pass, before any report run): X1: the by-sector block hides a set of
sectors so that no too-few sector can be worked out by subtraction from the S-own line (hidden_sectors());
record_input() and candidate_lines() are separate functions (tested). Pull side unchanged.
"""
import hashlib
import math
import os
import re
import time

import numpy as np
import pandas as pd

import eq_rev as R

VERSION = "eq_wf-1.0.3"

# ------------------------------------------------------------------------------- registered constants (spec v1)
NMIN, NMAX, VMIN = 5, 150, 1e8          # section 3: stocks of the stock set in the book, book value
NEARLIER = 8                            # section 3: earlier passing quarter-ends; 5.2: quarters behind the home sector
W1 = R.NEW1_W                           # section 4: 1% of the book (NEW1 and exits)
START = R.OUTC["12f"][0]                # section 4: following starts 2 months after the quarter-end
HORIZONS = (3, 6, 12, 24, 36)           # section 4; 12 = the outcome
OUT_H = 12
SPEC_A, SPEC_B = 0.50, 0.70             # 5.2
REC_N, SHRINK, REC_LAG = 8, 20, 14      # 5.3: n >= 8, shrink weight 20, p + 14 months <= q
MIN_POS = 20                            # section 6: months with fewer positions are left out
MIN_MONTHS = 60                         # spec amendment 1: kept calendar months a candidate needs for a reading
NW_LAGS = 6
TOO_FEW_N, TOO_FEW_M = 30, 10           # section 7
T_BAR = 2.0                             # section 8
P_ALL = (201112, 202409)                # 5.1, 5.2, 5.5 and the exits of All and of specialists
P_REC = (201312, 202409)                # 5.3, 5.4 and the exits of R-top
HALF1_END, HALF2_START = 201812, 201903  # event-table halves
QM0, QM1 = R.Q0, 202412                 # quarter-ends of wf_m
QH0, QH1 = R.Q0, 202409                 # quarter-ends of wf_h
# loose server-side test (a superset of the exact test: see the as-built note)
LOOSE_RANK_HI, LOOSE_RANK_LO, LOOSE_V = 3300, 2900, 0.95e8
NLO_MAX = 200                           # loose count limit: n_lo also counts lines without a GICS sector (margin 50)
REUSE = (["ref_msf", "ref_link", "ref_gics", "ref_ff"]
         + ["ref_dv_%d" % y for y in range(R.CFG["y0"] + 1, R.CFG["y1"] + 1)])
LIMITS = ("Limits: 13F shows long US positions at quarter-ends, about 45 days late; purchases inside a quarter are "
          "dated to its end. Similar stocks are matched on sector and size only (eq_rev), not on style. Filers that "
          "stopped filing are in the data, but s34 has gaps and late amendments are not used. The roster line is a "
          "comparison, not a test. One sample, 2011-2025, which the roster study and the scans have already looked "
          "at in other ways. A stock taken over between two quarter-ends counts as an exit whose following months "
          "carry the sector's return; mergers, spin-offs and gaps in the 13F data make some false purchases and "
          "exits. Both pull every line toward zero, the exit lines most.")


def _self_sha():
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:  # noqa: BLE001
        return "unavailable"


def _clean(e):
    """error text without numbers that could identify a filer or a security: CUSIP-like tokens (6-12 letters and
    digits with at least one digit) and every digit run masked"""
    s = str(e).split("[SQL")[0].strip().splitlines()
    t = re.sub(r"\b(?=[A-Za-z0-9]*\d)[A-Za-z0-9]{6,12}\b", "#", (s[0] if s else ""))
    return "%s: %s" % (type(e).__name__, re.sub(r"\d+", "#", t)[:160])


def qdate(ym):
    return R.ym_end(ym).strftime("%Y-%m-%d")


# ------------------------------------------------------------------------------------------------------ pulls
M_SQL = """/* eqwf m %(d)s */
with h as (select mgrno, cusip, sum(shares)::float8 as sh from tfn.s34
           where fdate = rdate and rdate = '%(d)s' and shares > 0 group by mgrno, cusip),
f as (select mgrno, count(*) as nall from h group by mgrno),
p as (select permno, abs(mthprc)::float8 as px,
             row_number() over (order by abs(mthprc) * shrout desc, permno) as rk
      from crsp.msf_v2 where yyyymm = %(ym)d and %(com)s and usincflg = 'Y' and mthprc is not null
      and mthprc <> 0 and shrout is not null),
s as (select permno, px, rk from p where rk <= %(rhi)d and px >= %(pmin)s),
n as (select distinct cusip, permno, namedt, coalesce(nameenddt, date '2099-12-31') as ne
      from crsp.stocknames_v2 where cusip is not null),
k as (select distinct on (h.mgrno, h.cusip) h.mgrno, h.cusip, h.sh, n.permno
      from h join n on n.cusip = h.cusip and date '%(d)s' between n.namedt and n.ne
      order by h.mgrno, h.cusip, n.permno),
kv as (select k.mgrno, k.permno, sum(k.sh) * max(s.px) as v, max(s.rk) as rk
       from k join s on s.permno = k.permno group by k.mgrno, k.permno)
select f.mgrno, f.nall, count(kv.permno) as n_hi,
       coalesce(sum(case when kv.rk <= %(rlo)d then 1 else 0 end), 0) as n_lo,
       coalesce(sum(kv.v), 0)::float8 as v_hi
from f left join kv on kv.mgrno = f.mgrno group by f.mgrno, f.nall"""

H_SQL = """/* eqwf h %(d)s */
with h as (select mgrno, cusip, sum(shares)::float8 as sh from tfn.s34
           where fdate = rdate and rdate = '%(d)s' and shares > 0 and mgrno in (%(ids)s) group by mgrno, cusip),
n as (select distinct cusip, permno, namedt, coalesce(nameenddt, date '2099-12-31') as ne
      from crsp.stocknames_v2 where cusip is not null),
j as (select h.mgrno, h.cusip, h.sh, n.permno, bool_or(date '%(d)s' between n.namedt and n.ne) as dv
      from h join n on n.cusip = h.cusip group by h.mgrno, h.cusip, h.sh, n.permno),
fp as (select distinct on (mgrno, cusip) mgrno, cusip, permno from j where dv order by mgrno, cusip, permno)
select j.mgrno, j.permno, sum(case when fp.permno is not null then j.sh end)::float8 as sh
from j left join fp on fp.mgrno = j.mgrno and fp.cusip = j.cusip and fp.permno = j.permno
group by j.mgrno, j.permno"""


def loose_pass(m):
    """the loose server-side test on a wf_m data set: True per row"""
    n_hi = pd.to_numeric(m.n_hi, errors="coerce").fillna(0)
    n_lo = pd.to_numeric(m.n_lo, errors="coerce").fillna(0)
    v_hi = pd.to_numeric(m.v_hi, errors="coerce").fillna(0)
    return (n_hi >= NMIN) & (n_lo <= NLO_MAX) & (v_hi >= LOOSE_V)


def _needed():
    return (list(REUSE) + ["wf_m_%d" % q for q in R.quarter_ends(QM0, QM1)]
            + ["wf_h_%d" % q for q in R.quarter_ends(QH0, QH1)])


def pull(sql, save, load, out, budget=6000):
    t0 = time.time()
    cache, present = {}, set()          # only the wf_m sets are kept (they choose the filers of wf_h)

    def have(name):
        if name in present:
            return True
        try:
            df = load(name)
        except Exception:  # noqa: BLE001
            return False
        present.add(name)
        if name.startswith("wf_m_"):
            cache[name] = df
        del df
        return True

    def step(name, fn):
        if have(name):
            return True
        if time.time() - t0 > budget:
            return False
        t1 = time.time()
        try:
            df = fn()
        except Exception as e:  # noqa: BLE001
            out("%-14s FAILED: %s" % (name, _clean(e)))
            return False
        save(name, df)
        present.add(name)
        if name.startswith("wf_m_"):
            cache[name] = df
        out("%-14s rows %9d  cols %2d  %5.0f s" % (name, len(df), df.shape[1], time.time() - t1))
        return True

    out("%s pull" % VERSION)
    for q in R.quarter_ends(QM0, QM1):
        step("wf_m_%d" % q, lambda q=q: sql(M_SQL % {"d": qdate(q), "ym": q, "com": R.COM, "rhi": LOOSE_RANK_HI,
                                                      "rlo": LOOSE_RANK_LO, "pmin": repr(R.CFG["min_price_b"])}))
    for q in R.quarter_ends(QH0, QH1):
        nb = ["wf_m_%d" % x for x in (R.ym_add(q, -3), q, R.ym_add(q, 3)) if QM0 <= x <= QM1]
        if not all(have(n) for n in nb):
            continue
        ids = set()
        for n in nb:
            m = cache[n]
            ids |= set(pd.to_numeric(m.mgrno[loose_pass(m).to_numpy()], errors="coerce").dropna().astype(int))
        if ids:
            step("wf_h_%d" % q, lambda q=q, ids=ids: sql(H_SQL % {"d": qdate(q), "ids": ",".join(map(str, sorted(ids)))}))
        else:
            step("wf_h_%d" % q, lambda: pd.DataFrame({"mgrno": [], "permno": [], "sh": []}))
    left = [n for n in _needed() if not have(n)]
    reuse_left = [n for n in left if n in REUSE]
    if not left:
        out("pull: ALL PULLS COMPLETE after %.0f s" % (time.time() - t0))
    else:
        out("pull: %d data sets left for the next run%s (%.0f s)" % (
            len(left), ("; stored eq_ref data sets missing: %s" % ", ".join(reuse_left)) if reuse_left else "",
            time.time() - t0))


# ------------------------------------------------------------------------------------------------------ inputs
def load_wf(load, out):
    D, miss = {}, []
    for n in _needed():
        try:
            D[n] = load(n)
        except Exception:  # noqa: BLE001
            miss.append(n)
    if miss:
        return None, miss
    dropped = 0
    for n in REUSE:
        df = D[n]
        for col, kind in (("yyyymm", "ym"), ("date", "d"), ("datadate", "d")):
            if col in df.columns:
                df, k = (R._cut_ym if kind == "ym" else R._cut_date)(df, col)
                dropped += k
        D[n] = df
    out("seal: every input cut at 2025-12-31 on load (%d rows dated later dropped unread)" % dropped)
    B = {"msf": D["ref_msf"], "link": D["ref_link"], "gics": D["ref_gics"], "ff": D["ref_ff"],
         "dv": pd.concat([D["ref_dv_%d" % y] for y in range(R.CFG["y0"] + 1, R.CFG["y1"] + 1)], ignore_index=True)}
    mm, hh = [], []
    for q in R.quarter_ends(QM0, QM1):
        m = D["wf_m_%d" % q]
        mm.append(pd.DataFrame({"mgrno": pd.to_numeric(m.mgrno, errors="coerce"), "q": q,
                                "nall": pd.to_numeric(m.nall, errors="coerce"), "loose": loose_pass(m).to_numpy(),
                                "n_lo": pd.to_numeric(m.n_lo, errors="coerce"),
                                "v_hi": pd.to_numeric(m.v_hi, errors="coerce")}))
    for q in R.quarter_ends(QH0, QH1):
        h = D["wf_h_%d" % q]
        hh.append(pd.DataFrame({"mgrno": pd.to_numeric(h.mgrno, errors="coerce"), "q": q,
                                "permno": pd.to_numeric(h.permno, errors="coerce"),
                                "sh": pd.to_numeric(h.sh, errors="coerce")}))
    M = pd.concat(mm, ignore_index=True).dropna(subset=["mgrno"])
    M["mgrno"] = M.mgrno.astype(np.int64)
    H = pd.concat(hh, ignore_index=True).dropna(subset=["mgrno", "permno"])
    H["mgrno"], H["permno"], H["q"] = H.mgrno.astype(np.int32), H.permno.astype(np.int32), H.q.astype(np.int32)
    B["M"], B["H"] = M, H
    return B, []


def follow_start(kind):
    """months after the row's quarter-end at which following starts: purchases from the row of q (2 months), exits
    from the row of the quarter-end before q (5 months), so both follow months q+3 .. q+14"""
    return START if kind == "p" else START + 3


def outcomes(E, rets):
    """eq_rev.add_outcomes, unchanged, called with the windows of this study: purchases from the quarter-end row q
    (start 2 months later: names 'p3' .. 'p36'), exits from the row of the quarter-end before (start 5 months later,
    the same calendar months: names 'e3' .. 'e36')"""
    win = {"p%d" % h: (follow_start("p"), h) for h in HORIZONS}
    win.update({"e%d" % h: (follow_start("e"), h) for h in HORIZONS})
    keep = R.OUTC
    R.OUTC = win
    try:
        return R.add_outcomes(E, rets)
    finally:
        R.OUTC = keep


def panel(B, out):
    """stock set and matched groups at every quarter-end (eq_rev base_panel + add_groups), outcomes, class Rets"""
    u, msf, s = R.base_panel(B, out)
    rets = R.Rets(B["msf"], u, B["ff"])
    E = u[u.yyyymm.isin(R.quarter_ends(R.Q0, R.Q1)) & u.in_univ & u.gsector.notna()].copy().reset_index(drop=True)
    E["t"] = E.yyyymm
    R.add_groups(E)
    E = outcomes(E, rets)
    return E, rets


# --------------------------------------------------------------------------------------------- books and pickers
def books(H, M, E):
    """book rows (stock-set holdings with a quarter-end price), per manager-quarter tests, and the raw holding sets.
    Returns (bk: mgrno, q, permno, v, w, sector, row; mq: mgrno, q, n, v, passes; filed set; held set)"""
    ek = E[["permno", "t", "prc", "gsector"]].assign(row=np.arange(len(E))).rename(columns={"t": "q"})
    h = H[H.sh.notna() & (H.sh > 0)].merge(ek, on=["permno", "q"], how="inner")
    h = h[h.prc > 0].copy()
    h["v"] = h.sh * h.prc
    bk = h.groupby(["mgrno", "q", "permno"], as_index=False).agg(v=("v", "sum"), gsector=("gsector", "first"),
                                                                row=("row", "first"))
    tot = bk.groupby(["mgrno", "q"]).v.transform("sum")
    bk["w"] = bk.v / tot
    mq = bk.groupby(["mgrno", "q"], as_index=False).agg(n=("permno", "size"), v=("v", "sum"))
    mq["passes"] = (mq.n >= NMIN) & (mq.n <= NMAX) & (mq.v >= VMIN)
    filed = set(zip(M.mgrno[M.nall > 0].tolist(), M.q[M.nall > 0].tolist()))
    held = np.unique(hkey(H.mgrno, H.q, H.permno))
    return bk, mq, filed, held


def hkey(m, q, p):
    """one int64 per (filer, quarter-end, CRSP line): the raw holding set as a sorted array (memory: tens of millions
    of rows on WRDS)"""
    m, q, p = (np.asarray(x, dtype=np.int64) for x in (m, q, p))
    return (m * 100000 + (q // 100 - 2000) * 100 + q % 100) * 1000000 + p


def is_held(held, m, q, p):
    k = hkey(m, q, p)
    if not len(held) or not len(k):
        return np.zeros(len(k), dtype=bool)
    i = np.clip(np.searchsorted(held, k), 0, len(held) - 1)
    return held[i] == k


def picker_table(mq, filed):
    """per manager-quarter that passes at q: filed the quarter-end before, number of earlier passing quarter-ends,
    picker flag (spec section 3)"""
    p = mq[mq.passes].sort_values(["mgrno", "q"]).reset_index(drop=True)
    p["k_before"] = p.groupby("mgrno").cumcount()          # passing quarter-ends of m strictly before q
    p["filed_prev"] = [(int(m), R.ym_add(int(q), -3)) in filed for m, q in zip(p.mgrno, p.q)]
    p["picker"] = p.filed_prev & (p.k_before >= NEARLIER)
    return p


SECS = sorted(R.SECTOR_NAMES)


def home_table(p, bk):
    """5.2: home sector of m at q = the sector with the largest mean book share over the NEARLIER most recent earlier
    passing quarter-ends (q itself is not used); specialist at 50% and at 70%"""
    sh = bk.pivot_table(index=["mgrno", "q"], columns="gsector", values="w", aggfunc="sum", fill_value=0.0)
    sh = sh.reindex(columns=SECS, fill_value=0.0)
    x = p[["mgrno", "q"]].merge(sh.reset_index(), on=["mgrno", "q"], how="left").fillna(0.0)
    roll = x.groupby("mgrno")[SECS].transform(lambda c: c.rolling(NEARLIER, min_periods=NEARLIER).mean().shift(1))
    a = roll.to_numpy(float)
    ok = ~np.isnan(a).any(axis=1)
    j = np.where(ok, np.nanargmax(np.where(np.isnan(a), -1, a), axis=1), 0)
    share = np.where(ok, a[np.arange(len(a)), j], np.nan)
    out = p.copy()
    out["home"] = np.where(ok, np.array(SECS)[j], None)
    out["home_share"] = share
    out["spec"] = ok & (share >= SPEC_A)
    out["spec70"] = ok & (share >= SPEC_B)
    return out


def purchases(pk, bk, held):
    """NEW1 of every picker manager-quarter: weight >= 1% of the book at q, not held at the quarter-end before"""
    b = bk.merge(pk[pk.picker][["mgrno", "q"]], on=["mgrno", "q"], how="inner")
    b = b[b.w >= W1]
    qprev = np.array([R.ym_add(int(q), -3) for q in b.q], dtype=np.int64)
    return b[~is_held(held, b.mgrno, qprev, b.permno)].reset_index(drop=True)


def exits(pk, bk, held, E):
    """the opposite signal: a stock of weight >= 1% of the book at the quarter-end before q that m does not hold at q;
    m is a picker at q. The stock's row is that of the quarter-end before (it was in the stock set then)"""
    pkk = pk[pk.picker][["mgrno", "q"]].copy()
    pkk["q0"] = [R.ym_add(int(q), -3) for q in pkk.q]
    b = bk.rename(columns={"q": "q0"}).merge(pkk, on=["mgrno", "q0"], how="inner")
    b = b[b.w >= W1]  # exit bar
    return b[~is_held(held, b.mgrno, b.q, b.permno)].reset_index(drop=True)


def record_table(pk, ev):
    """5.3: per picker manager-quarter q, the earlier NEW1 purchases of m (made as a picker) whose 12-month window
    from the filing start ended by q (p + 14 months <= q): n, r, the class pool mean g, the shrunk s; thirds on s among
    the pickers with n >= REC_N at q. ev needs mgrno, q, x (12-month excess), cls (class of the purchase's manager-quarter)"""
    t = pk[pk.picker][["mgrno", "q", "spec"]].copy().reset_index(drop=True)
    e = ev[ev.x.notna()]
    mon = lambda ym: (int(ym) // 100) * 12 + int(ym) % 100 - 1  # noqa: E731
    known = np.array([mon(R.ym_add(int(p_), REC_LAG)) for p_ in e.q], dtype=np.int64)
    e = e.assign(known=known)
    tq = np.array([mon(q) for q in t.q], dtype=np.int64)
    n = np.zeros(len(t))
    r = np.full(len(t), np.nan)
    for m, idx in t.groupby("mgrno").indices.items():
        em = e[e.mgrno == m]
        if not len(em):
            continue
        o = np.argsort(em.known.to_numpy(), kind="stable")
        kt, xs = em.known.to_numpy()[o], em.x.to_numpy(float)[o]
        cs = np.concatenate([[0.0], np.cumsum(xs)])
        k = np.searchsorted(kt, tq[idx], side="right")
        n[idx] = k
        r[idx] = np.where(k > 0, cs[k] / np.maximum(k, 1), np.nan)
    g = np.full(len(t), np.nan)
    for c in (True, False):
        ec = e[e.cls == c]
        sel = (t.spec == c).to_numpy()
        if not len(ec) or not sel.any():
            continue
        o = np.argsort(ec.known.to_numpy(), kind="stable")
        kt, xs = ec.known.to_numpy()[o], ec.x.to_numpy(float)[o]
        cs = np.concatenate([[0.0], np.cumsum(xs)])
        k = np.searchsorted(kt, tq[sel], side="right")
        g[sel] = np.where(k > 0, cs[k] / np.maximum(k, 1), np.nan)
    t["n"], t["r"], t["g"] = n, r, g
    t["has_rec"] = (t.n >= REC_N) & t.g.notna()
    t["s"] = np.where(t.has_rec, (t.n * t.r + SHRINK * t.g) / (t.n + SHRINK), np.nan)
    t["third"] = np.nan
    rk = t[t.has_rec].groupby("q").s.rank(method="first")
    cnt = t[t.has_rec].groupby("q").s.transform("size")
    t.loc[rk.index, "third"] = np.ceil(rk / cnt * 3).clip(1, 3)
    t["rgroup"] = t.third.map({3.0: "top", 2.0: "mid", 1.0: "bottom"})
    return t


# --------------------------------------------------------------------------------------------- calendar months
class Monthly:
    """per event the 12 monthly excess returns of its following: stock minus the mean of the other stocks of its
    matched group, each month by eq_rev.window_returns (own return, else the sector fill), as eq_rev event_table
    computes 'while held' over a window"""

    def __init__(self, E, rets):
        self.E, self.rets = E, rets
        self.groups = R.Groups(E.gid.to_numpy())
        self.gid = E.gid.to_numpy()
        self.ep, self.es = E.pidx.to_numpy(float), E.sec.to_numpy(float)
        self.ti = E.ti.to_numpy(float)

    def _pair(self, row, T):
        """members of row's group with a CRSP line (ascending row numbers) and each member's excess in month T"""
        mem = self.groups.members(row)
        mem = np.sort(mem[~np.isnan(self.ep[mem])])
        vals = R.window_returns(self.rets, self.ep[mem].astype(int), int(self.es[row]), T - 1, T)
        n = len(mem)
        exc = (vals - (vals.sum() - vals) / (n - 1)) if n >= 2 else np.full(n, np.nan)
        return mem, exc

    def matrix(self, rows, start):
        """X (events x 12) of monthly excess and YM (events x 12) of the months (yyyymm); months start + 1 ..
        start + 12 after the row's quarter-end; NaN where the event has no figure or the window passes 2025-12"""
        rows = np.asarray(rows, float)
        n = len(rows)
        X = np.full((n, OUT_H), np.nan)
        YM = np.zeros((n, OUT_H), dtype=np.int64)
        ok = np.isfinite(rows)
        ri = np.where(ok, rows, 0).astype(np.int64)
        ok &= ~np.isnan(self.ep[ri]) & ~np.isnan(self.es[ri]) & ~np.isnan(self.ti[ri])
        t0 = np.where(ok, np.nan_to_num(self.ti[ri]), 0).astype(np.int64) + start
        ok &= t0 + OUT_H <= self.rets.T - 1
        Mx = np.asarray(self.rets.M, dtype=np.int64)
        ev = np.flatnonzero(ok)
        if not len(ev):
            return X, YM
        k = np.tile(np.arange(OUT_H), len(ev))
        e_ = np.repeat(ev, OUT_H)
        T = t0[e_] + 1 + k
        YM[e_, k] = Mx[T]
        df = pd.DataFrame({"g": self.gid[ri[e_]], "T": T})
        for (g, Tm), idx in df.groupby(["g", "T"]).indices.items():
            r_ = ri[e_[idx]]
            mem, exc = self._pair(int(r_[0]), int(Tm))
            if not len(mem):
                continue
            pos = np.clip(np.searchsorted(mem, r_), 0, len(mem) - 1)
            hit = mem[pos] == r_
            X[e_[idx], k[idx]] = np.where(hit, exc[pos], np.nan)
        return X, YM

    def filled(self, rows, start):
        """per event: True when at least one of its 12 months has no own return (the sector fill is used); NaN-free
        False for events without a window"""
        rows = np.asarray(rows, float)
        res = np.zeros(len(rows), dtype=bool)
        ok = np.isfinite(rows)
        ri = np.where(ok, rows, 0).astype(np.int64)
        ok &= ~np.isnan(self.ep[ri]) & ~np.isnan(self.ti[ri])
        t0 = np.where(ok, np.nan_to_num(self.ti[ri]), 0).astype(np.int64) + start
        ok &= t0 + OUT_H <= self.rets.T - 1
        ev = np.flatnonzero(ok)
        if len(ev):
            cols = t0[ev][:, None] + 1 + np.arange(OUT_H)[None, :]
            res[ev] = ~self.rets.has[self.ep[ri[ev]].astype(int)[:, None], cols].all(axis=1)
        return res

    @staticmethod
    def long(X, YM, sel):
        """long table (event, month, excess) of the selected events"""
        x, ym = X[sel], YM[sel]
        ei = np.repeat(np.arange(len(x)), OUT_H)
        v, m = x.ravel(), ym.ravel()
        keep = np.isfinite(v)
        return pd.DataFrame({"ev": ei[keep], "ym": m[keep], "x": v[keep]})


def calendar(long):
    """monthly equal-weight mean over the positions; months with fewer than MIN_POS positions left out (counted)"""
    if not len(long):
        return pd.DataFrame({"ym": [], "x": [], "npos": []}), 0
    g = long.groupby("ym").x.agg(["mean", "size"]).reset_index().rename(columns={"mean": "x", "size": "npos"})
    keep = g.npos >= MIN_POS
    return g[keep].sort_values("ym").reset_index(drop=True), int((~keep).sum())


def cal_stats(s):
    """annualised mean (x 12), Newey-West t (6 lags, eq_rev nw_se), months, mean positions"""
    x = s.x.to_numpy(float)
    n = len(x)
    if n == 0:
        return dict(ann=np.nan, t=np.nan, n=0, npos=np.nan)
    se = R.nw_se(x, NW_LAGS)
    return dict(ann=12 * float(x.mean()), t=float(x.mean() / se) if se and np.isfinite(se) and se > 0 else np.nan,
                n=n, npos=float(s.npos.mean()) if "npos" in s.columns else np.nan)


def halves(s):
    """the two halves of the months kept (first half = the earlier ceil(n / 2) months)"""
    k = (len(s) + 1) // 2
    return s.iloc[:k], s.iloc[k:]


def diff_series(a, b):
    """month by month A minus B over the months both keep"""
    m = a[["ym", "x"]].merge(b[["ym", "x"]], on="ym", suffixes=("_a", "_b"))
    return pd.DataFrame({"ym": m.ym, "x": m.x_a - m.x_b})


# ------------------------------------------------------------------------------------------- statistics, lines
def too_few(ev):
    return len(ev) < TOO_FEW_N or ev.mgrno.nunique() < TOO_FEW_M


def top_tenth_share(x):
    x = np.sort(np.asarray(x, float))[::-1]
    k = max(1, int(math.ceil(0.1 * len(x))))
    tot = x.sum()
    return float(x[:k].sum() / tot) if tot > 0 else np.nan     # undefined when the summed excess is not positive


def event_stats(ev, kind):
    """ev with columns q, mgrno, x<k><h>, pl<k>12; kind 'p' (purchases) or 'e' (exits)"""
    x = ev["x%s%d" % (kind, OUT_H)]
    ok = x.notna().to_numpy()
    xv = x.to_numpy(float)[ok]
    qv = ev.q.to_numpy()[ok]
    pl = ev["pl%s%d" % (kind, OUT_H)].to_numpy(float)[ok]
    res = dict(n=len(ev), n12=int(ok.sum()), mgr=int(ev.mgrno.nunique()), nq=int(ev.q.nunique()))
    if not ok.any():
        return res
    lo, hi = R.boot_q(xv, qv)
    qm = pd.Series(xv).groupby(qv).mean()
    res.update(mean=float(xv.mean()), med=float(np.median(xv)), beat=float((pl > 0.5).mean()), lo=lo, hi=hi,
               qmean=float(qm.mean()), top10=top_tenth_share(xv),
               hz={h: (float(np.nanmean(ev["x%s%d" % (kind, h)])) if ev["x%s%d" % (kind, h)].notna().any() else np.nan,
                       int(ev["x%s%d" % (kind, h)].notna().sum())) for h in HORIZONS})
    return res


def ev_line(label, ev, kind, out):
    if too_few(ev):
        out("%-34s too few" % label)
        return None
    r = event_stats(ev, kind)
    if "mean" not in r:
        out("%-34s %6d  no 12-month outcome" % (label, r["n"]))
        return r
    hz = "  ".join("%s(%d)" % (R.fpct(r["hz"][h][0], sign=True), r["hz"][h][1]) for h in HORIZONS)
    out("%-34s %6d %5d %4d  %6s %6s %5s  [%s, %s]  q-eq %6s  top10 %6s  | %s" % (
        label, r["n12"], r["mgr"], r["nq"], R.fpct(r["mean"], sign=True), R.fpct(r["med"], sign=True),
        R.fpct(r["beat"]), R.fpct(r["lo"], sign=True), R.fpct(r["hi"], sign=True), R.fpct(r["qmean"], sign=True),
        R.fpct(r["top10"]), hz))
    return r


def cal_line(label, s, dropped, out):
    a = cal_stats(s)
    h1, h2 = halves(s)
    b1, b2 = cal_stats(h1), cal_stats(h2)
    out("%-34s ann %7s  t %6s  months %3d (left out %3d)  positions %6s  | half 1 %7s (t %5s, %d)  half 2 %7s "
        "(t %5s, %d)" % (label, R.fpct(a["ann"], 2, sign=True), R.fnum(a["t"]), a["n"], dropped, R.fnum(a["npos"], 1),
                         R.fpct(b1["ann"], 2, sign=True), R.fnum(b1["t"]), b1["n"], R.fpct(b2["ann"], 2, sign=True),
                         R.fnum(b2["t"]), b2["n"]))
    return dict(ann=a["ann"], t=a["t"], n=a["n"], h1=b1["ann"], h2=b2["ann"])


def edge_shown(c):
    """section 8: mean above zero with t >= 2.0 over all months AND mean above zero in both halves"""
    if c is None:
        return False
    vals = [c.get(k) for k in ("ann", "t", "h1", "h2")]
    if any(v is None or not np.isfinite(v) for v in vals):
        return False
    if c.get("n", 0) < MIN_MONTHS:
        return False
    return c["ann"] > 0 and c["t"] >= T_BAR and c["h1"] > 0 and c["h2"] > 0


def reading(c_sown, c_rtop):
    """section 8: (case, weights dict, text)"""
    shown = [n for n, c in (("S-own", c_sown), ("R-top", c_rtop)) if edge_shown(c)]
    if shown:
        w = {"figures": 0.40, "judgment": 0.10, "sector drivers": 0.10, "purchases": 0.40}
        per = {n: 0.40 / len(shown) for n in shown}
        per.update({n: 0.0 for n in ("S-own", "R-top") if n not in shown})
        text = ("CASE A: an edge is shown for %s. The purchases family starts at 40%% (figures 40%%, judgment 10%%, "
                "sector drivers 10%%); %s; %s." % (
                    " and ".join(shown),
                    ("the two signals share it equally (20% each)" if len(shown) == 2 else
                     "%s takes it all (40%%)" % shown[0]),
                    ("the other signal is kept in the ledger at zero" if len(shown) == 1 else
                     "no signal at zero. This is ONE finding, not two: each record is shrunk toward its own class, "
                     "so the top third by record leans to the specialist class when specialists did well")))
        return "A", w, per, text
    w = {"figures": 0.70, "judgment": 0.10, "sector drivers": 0.10, "purchases": 0.10}
    per = {"S-own": 0.05, "R-top": 0.05}
    text = ("CASE B: an edge is shown for neither. The purchases family starts at 10% (S-own 5%, R-top 5%), figures "
            "70%, judgment 10%, sector drivers 10%.")
    return "B", w, per, text


# ---------------------------------------------------------------------------------------------------- build
def build(load, out):
    B, miss = load_wf(load, out)
    if miss:
        return None, miss
    E, rets = panel(B, out)
    bk, mq, filed, held = books(B["H"], B["M"], E)
    pk = home_table(picker_table(mq, filed), bk)
    pu = purchases(pk, bk, held)
    ex = exits(pk, bk, held, E)
    Ex = E.assign(row=np.arange(len(E)))
    pu = pu.merge(Ex[["row"] + ["xp%d" % h for h in HORIZONS] + ["plp%d" % OUT_H]], on="row", how="left")
    ex = ex.merge(Ex[["row"] + ["xe%d" % h for h in HORIZONS] + ["ple%d" % OUT_H]], on="row", how="left")
    pu =pu.merge(pk[["mgrno", "q", "home", "spec", "spec70"]], on=["mgrno", "q"], how="left")
    ex = ex.merge(pk[["mgrno", "q", "home", "spec", "spec70"]], on=["mgrno", "q"], how="left")
    rec = record_table(pk, record_input(pu))
    pu = pu.merge(rec[["mgrno", "q", "n", "s", "rgroup"]], on=["mgrno", "q"], how="left")
    ex = ex.merge(rec[["mgrno", "q", "rgroup"]], on=["mgrno", "q"], how="left")
    pu["roster"] = pu.mgrno.isin(roster_ids())
    pu, ex = pu.reset_index(drop=True), ex.reset_index(drop=True)
    return dict(B=B, E=E, rets=rets, bk=bk, mq=mq, pk=pk, pu=pu, ex=ex, rec=rec, filed=filed, held=held), []


def roster_ids():
    """filer numbers of the 16 roster investors of eq_rev (group 'roster'; the control group is not used)"""
    return {int(m) for r_ in R.INVESTORS if r_["group"] == "roster" for m in r_["mgrnos"]}


def hidden_sectors(ev):
    """X1 (spec section 7): the set H of sectors whose lines print "too few". H starts with the sectors that are too few
    and have at least one purchase; while H pooled is itself too few, the printed sector with the fewest purchases
    (ties: sector name order) joins H. So the S-own line minus the printed sectors never gives fewer than 30 purchases
    or 10 pickers (unless every sector is hidden)"""
    home = ev.home.astype(str)
    codes = sorted(R.SECTOR_NAMES)
    per = {c: ev[home == c] for c in codes}
    H = {c for c in codes if len(per[c]) > 0 and too_few(per[c])}
    while H and too_few(ev[home.isin(H)]):
        cand = [c for c in codes if c not in H and not too_few(per[c])]
        if not cand:
            break
        H.add(min(cand, key=lambda c: (len(per[c]), R.SECTOR_NAMES[c])))
    return H


def sector_lines(ev, X, YM, out):
    """spec amendment 2, described only: the S-own events split by home sector, one event line and one calendar line
    per GICS sector (too-few rule and MIN_POS as everywhere; hidden set of X1). Returns (purchase count per sector,
    hidden set)"""
    counts = {}
    H = hidden_sectors(ev)
    shown_few = 0
    for code in sorted(R.SECTOR_NAMES):
        d = ev[ev.home.astype(str) == code]
        counts[code] = len(d)
        label = "  %s %s" % (code, R.SECTOR_NAMES[code])
        if code in H or too_few(d):
            out("%-34s too few" % label)
            out("%-34s too few" % (label + " (cal.)"))
            shown_few += 1
            continue
        ev_line(label, d, "p", out)
        s, dropped = calendar(Monthly.long(X, YM, d.index.to_numpy()))
        cal_line(label + " (cal.)", s, dropped, out)
    out("sector lines shown as too few: %d of %d (section 7; sectors are hidden so that none follows by subtraction)"
        % (shown_few, len(R.SECTOR_NAMES)))
    return counts, H


def record_input(pu):
    """the record of 5.3 reads the 12-month excess from the filing start (and the class of the purchase)"""
    return pu.assign(x=pu["xp%d" % OUT_H], cls=pu.spec)


def candidate_lines(C):
    """section 8: the two candidate calendar lines, S-own at 50% and R-top"""
    return C.get("5.2 S-own (50%)"), C.get("5.3 R-top")


def groups_of(pu, ex):
    """spec section 5: (label, events, kind, start months after the row's quarter-end)"""
    inr = lambda d, rg: d[(d.q >= rg[0]) & (d.q <= rg[1])]  # noqa: E731
    pa, pr = inr(pu, P_ALL), inr(pu, P_REC)
    ea, er = inr(ex, P_ALL), inr(ex, P_REC)
    own = lambda d, col: d[d[col].fillna(False).astype(bool) & (d.gsector.astype(str) == d.home.astype(str))]  # noqa: E731
    G = [("5.1 All", pa, "p"),
         ("5.2 S-own (50%)", own(pa, "spec"), "p"),
         ("5.2 S-other", pa[pa.spec.fillna(False).astype(bool) & (pa.gsector.astype(str) != pa.home.astype(str))], "p"),
         ("5.2 G (non-specialists)", pa[~pa.spec.fillna(False).astype(bool)], "p"),
         ("5.2 S70-own (70%)", own(pa, "spec70"), "p"),
         ("5.3 R-top", pr[pr.rgroup == "top"], "p"),
         ("5.3 R-mid", pr[pr.rgroup == "mid"], "p"),
         ("5.3 R-bottom", pr[pr.rgroup == "bottom"], "p"),
         ("5.4 S-own and R-top", own(pr, "spec")[lambda d: d.rgroup == "top"], "p"),
         ("5.5 Hindsight roster", pa[pa.roster], "p"),
         ("5.6 Exits All", ea, "e"),
         ("5.6 Exits S-own", own(ea, "spec"), "e"),
         ("5.6 Exits R-top", er[er.rgroup == "top"], "e")]
    return G


def report(load, save, out):
    """the registered report; any error prints only its cleaned text and the job fails without data in the message"""
    try:
        return _report(load, save, out)
    except Exception as e:  # noqa: BLE001
        out("REPORT FAILED: %s" % _clean(e))
        raise RuntimeError("REPORT FAILED") from None


def _report(load, save, out):
    out("%s report   sha256 of this file: %s" % (VERSION, _self_sha()))
    out("spec docs/research/equity/newsys/FORWARD_PURCHASE_STUDY_SPEC_v1.md (A21, T007); eq_rev %s imported" % R.VERSION)
    res, miss = build(load, out)
    if miss:
        out("PULLS INCOMPLETE (%d data sets missing, e.g. %s): nothing computed" % (len(miss), ", ".join(miss[:5])))
        return None
    pk, pu, ex, mq, E = res["pk"], res["pu"], res["ex"], res["mq"], res["E"]
    M = res["B"]["M"]
    out("")
    out("PLUMBING (counts only)")
    lp = M[M.q <= QH1]
    out("13F filer-quarters %d; loose server test passed %d; exact book test passed %d; pickers %d (filed the "
        "quarter before and >= %d earlier passing quarter-ends)" % (
            len(lp), int(lp.loose.sum()), int(mq.passes.sum()), int(pk.picker.sum()), NEARLIER))
    lz = lp[lp.loose]
    out("loose passes inside the margins: n_lo %d-%d: %d; v_hi from $%.0fm to under $%.0fm: %d" % (
        NMAX + 1, NLO_MAX, int(((lz.n_lo > NMAX) & (lz.n_lo <= NLO_MAX)).sum()), LOOSE_V / 1e6, VMIN / 1e6,
        int(((lz.v_hi >= LOOSE_V) & (lz.v_hi < VMIN)).sum())))
    ep = mq[mq.passes]
    out("exact passes near the boundaries: more than 140 stocks %d; book under $110m %d" % (
        int((ep.n > 140).sum()), int((ep.v < 1.1e8).sum())))
    epm = ep[["mgrno", "q"]].merge(M[["mgrno", "q", "n_lo"]], on=["mgrno", "q"], how="left")
    out("exact passes that used the count margin (n_lo %d-%d): %d; filer-quarters just outside it (n_lo %d-%d): %d" % (
        NMAX + 1, NLO_MAX, int(((epm.n_lo > NMAX) & (epm.n_lo <= NLO_MAX)).sum()), NLO_MAX + 1, NLO_MAX + 50,
        int(((lp.n_lo > NLO_MAX) & (lp.n_lo <= NLO_MAX + 50)).sum())))
    pp = pk[pk.picker]
    out("picker manager-quarters by year: " + ", ".join("%d %d" % (y, n) for y, n in
                                                       pp.groupby(pp.q // 100).size().items()))
    out("specialists among picker manager-quarters: %s at 50%%, %s at 70%%" % (
        R.fpct(pp.spec.mean()), R.fpct(pp.spec70.mean())))
    rc = res["rec"]
    out("pickers with a record (n >= %d) among picker manager-quarters from %d: %s" % (
        REC_N, P_REC[0], R.fpct(rc[rc.q >= P_REC[0]].has_rec.mean())))
    out("NEW1 purchases of pickers %d (with a 12-month outcome %d); exits %d (with an outcome %d)" % (
        len(pu), int(pu["xp%d" % OUT_H].notna().sum()), len(ex), int(ex["xe%d" % OUT_H].notna().sum())))
    mon = Monthly(E, res["rets"])
    out("purchases with no own return in at least one of their 12 months (sector fill used): %d; exits: %d" % (
        int(mon.filled(pu.row.to_numpy(float), follow_start("p")).sum()),
        int(mon.filled(ex.row.to_numpy(float), follow_start("e")).sum())))
    G = groups_of(pu, ex)
    out("")
    out("EVENT TABLES (12-month excess from the filing start; points; 90% interval from 2,000 resamples of purchase "
        "quarters)")
    out("%-34s %6s %5s %4s  %6s %6s %5s  %-18s  %-11s  %-11s  | mean at 3/6/12/24/36 months (n)" % (
        "group", "n", "pick", "qtrs", "mean", "median", "beat", "interval", "quarter-eq", "best tenth"))
    for label, ev, kind in G:
        ev_line(label, ev, kind, out)
        ev_line("   to %d" % HALF1_END, ev[ev.q <= HALF1_END], kind, out)
        ev_line("   from %d" % HALF2_START, ev[ev.q >= HALF2_START], kind, out)
    out("")
    out("CALENDAR PORTFOLIOS (each month: mean over the group's positions within their 12 months of following of stock "
        "minus similar-stock return; x 12; Newey-West t, %d lags; months with fewer than %d positions left out)" % (
            NW_LAGS, MIN_POS))
    XP = mon.matrix(pu.row.to_numpy(float), follow_start("p"))
    XE = mon.matrix(ex.row.to_numpy(float), follow_start("e"))
    C, S = {}, {}
    for label, ev, kind in G:
        if too_few(ev):
            out("%-34s too few" % label)
            C[label], S[label] = None, None
            continue
        X, YM = XP if kind == "p" else XE
        s, dropped = calendar(Monthly.long(X, YM, ev.index.to_numpy()))
        S[label] = s
        C[label] = cal_line(label, s, dropped, out)
    out("")
    out("S-OWN (50%) BY HOME SECTOR (described only, decides nothing; spec amendment 2): event line, then calendar line")
    sown = [ev for label, ev, kind in G if label == "5.2 S-own (50%)"][0]
    sector_counts, hidden = sector_lines(sown, XP[0], XP[1], out)
    out("")
    out("DIFFERENCES (calendar portfolios, month by month over the months both keep)")
    for a, b in (("5.2 S-own (50%)", "5.2 G (non-specialists)"), ("5.3 R-top", "5.3 R-bottom"),
                 ("5.1 All", "5.6 Exits All"), ("5.2 S-own (50%)", "5.6 Exits S-own"), ("5.3 R-top", "5.6 Exits R-top"),
                 ("5.5 Hindsight roster", "5.3 R-top"), ("5.5 Hindsight roster", "5.1 All")):
        lab = "%s minus %s" % (a.split(" ", 1)[1], b.split(" ", 1)[1])
        if a.startswith("5.5"):
            lab = "tacit fitting: " + lab
        if S.get(a) is None or S.get(b) is None:
            out("%-60s too few" % lab)
            continue
        d = diff_series(S[a], S[b])
        st = cal_stats(d)
        h1, h2 = halves(d)
        out("%-60s ann %7s  t %6s  months %3d  | halves %7s / %7s" % (
            lab, R.fpct(st["ann"], 2, sign=True), R.fnum(st["t"]), st["n"], R.fpct(cal_stats(h1)["ann"], 2, sign=True),
            R.fpct(cal_stats(h2)["ann"], 2, sign=True)))
    out("")
    out("SECTION 8 READING (fixed 2026-12-24): an edge is shown when the calendar portfolio's mean is above zero with "
        "t >= %.1f over all months AND above zero in both halves" % T_BAR)
    cs, cr = candidate_lines(C)
    for nme, c in (("S-own", cs), ("R-top", cr)):
        out("  %s: %s" % (nme, "too few" if c is None else "ann %s, t %s, halves %s / %s -> edge %s" % (
            R.fpct(c["ann"], 2, sign=True), R.fnum(c["t"]), R.fpct(c["h1"], 2, sign=True), R.fpct(c["h2"], 2, sign=True),
            "SHOWN" if edge_shown(c) else ("not shown (only %d kept months; a reading needs %d)" % (c["n"], MIN_MONTHS)
                                           if c["n"] < MIN_MONTHS else "not shown"))))
    case, w, per, text = reading(cs, cr)
    out("  " + text)
    out("  All, the 70% line, the combination, the roster, the exits and every difference are described and decide "
        "nothing; exits are recorded in the ledger from the first live month whatever this shows.")
    out("")
    out(LIMITS)
    out("report: done")
    return dict(case=case, weights=w, per=per, sector_counts=sector_counts, n_sown=len(sown),
                hidden=hidden)
