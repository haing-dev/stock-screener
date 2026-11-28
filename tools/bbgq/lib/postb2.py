"""postb2: the post-B2 replication check (part R) and the second-look sizing re-test of the ten B2 card rules (part S),
as registered in gm/CHANGES.md "Post-B2: replication check (R) and sizing re-test (S)" (2026-11-28, before this code)
and TESTING_PROTOCOL 7.12. Runs where the Bloomberg store, the LSEG store and the A1 panel exist (the user's PC); tested
in the cloud on synthetic panels, invented card inputs and invented index series only.

Part R (entry items 2-6): five Bloomberg fund indexes (LOCK_v2, Benchmarks2, PX_LAST, as known on 2010-12-31) in excess
of TB3MS(t-1) / 1200, regressed (OLS, Newey-West 6 lags) on sets of our registered series: a1 the A2-final book, a2 its
four pods, b + eq_us_spx, c + the four B2 Incubator rule layers, d + all ten judged rules; a1 at k = 0 for context.
Descriptive: no test, no threshold.

Part S (entry items 7-16): on each rule's B2 positions (b2_batch-1.0.1, unchanged) an overlay per trade group and
episode: cut (flat to the episode's end) when the trigger P&L since entry is below -L x s0, add (2x) when it is above
G x s0; s0 = 0.40 / sqrt(12); cells (L, add) = (1, off), (2, off), (1, on), (2, on), G = L, averaged with the rule's
versions (E7). Tests as B2 (F0, T1 zero book, T2, T3 with the overlay re-run on every placebo, T4 n/a), verdict words
"(second look)"; the payoff-shape paired difference overlay minus fixed size.

API
  index_series(panel, ticker)                       entry 2: (monthly level Series as of 2010-12-31, status)
  index_excess(level, tb3)                          entry 3
  replication(targets, sets, out)                   entry 4-6: the R lines; returns the result dict
  groups_of(name, rule)                             entry 8a
  factors(dirv, pnl, L, add, G)                     entry 8b-8e (monthly), daily_factors(...) (card 4)
  rule_run_ov(name, rule, inp, cells, ...)          entry 8-9: overlay positions, k = 1 / daily returns, costs
  identity_off(rules, inp)                          entry 13b
  b2_report_facts(path)                             entry 13c-d
  build_cut(T, ...), truncation via b2_batch.truncation        entry 14
  report_s(rules, inp, spx, out, ...)               entry 10-12
  trial_rows(res_r, res_s)                          entry 16
"""
import hashlib
import json
import math
import os
import re

import numpy as np
import pandas as pd

import b2_batch as B2
import diag_preb as DP

VERSION = "postb2-1.0.1"   # 1.0.1 (CHECK_POSTB2): M2 stale levels dropped, C2 era n, C3, C5, C9
B2_VERSION = "b2_batch-1.0.1"
ENGINE = B2.ENGINE
REF_SHA = B2.REF_SHA
CFG_HASHES = B2.CFG_HASHES
FINAL_NAME, FINAL_HASH = B2.FINAL_NAME, B2.FINAL_HASH
LSEG_LOCK, CARD_LOCK, A1_PANEL_ID, LOCK_V2 = B2.LSEG_LOCK, B2.CARD_LOCK, B2.A1_PANEL_ID, B2.LOCK_V2
TRIAL_ROWS_SHA = "bf660c0e9c9b235d8a648c1eb14504e139822ff3d27edaf0ef8a92f99ae272fe"     # book / pod rows at 2195a0f
TRIAL_ROWS_N = 53
A2_REPORT, CORE_REPORT, B2_REPORT = "gm_a2_v1.txt", "gm_core_v1.txt", "gm_b2_v1.txt"
# entry item 17: sha256 of the B2 report's lines, line endings normalised ("\n".join(lines)); the repo copy
B2_REPORT_LINES_SHA = "aac264a0d236816f689432d97bf659f350b181c612fb9927c1b6984e4f61b5d4"
B2_SUMMARY = ("B2 SUMMARY | Strip reversion SHELVED | card 1 R1 SHELVED | card 1 R2 SHELVED | card 1 R5 SHELVED | card 2 R1 "
              "INCUBATOR | card 2 R2 SHELVED | card 3 R2 INCUBATOR | card 3 R4 SHELVED | card 4 R1 INCUBATOR | card 4 R3 "
              "SHELVED | card 4 R5 INCUBATOR")
B2_STATUS = {"card 1 R1": "Shelved", "card 1 R2": "Shelved", "card 1 R5": "Shelved", "card 2 R1": "Incubator",
             "card 2 R2": "Shelved", "card 3 R2": "Incubator", "card 3 R4": "Shelved", "card 4 R1": "Incubator",
             "card 4 R3": "Shelved", "card 4 R5": "Incubator"}
RULES = B2.RULES
INCUBATOR = tuple(n for n in RULES if B2_STATUS[n] == "Incubator")
SEAL = B2.SEAL
LAST = B2.LAST
ERAS = B2.ERAS
MIN_PRINT = 60
SEED = B2.SEED
NBOOT = B2.NBOOT
NPLACEBO = B2.NPLACEBO
NW_LAGS = 6                                  # entry item 5 (the protocol's reported Newey-West line, 7.1)

# ------------------------------------------------------------------------------------------------ part R (items 2-6)
TARGETS = (("HEDGGLMA Index", "Credit Suisse Hedge Fund Index Global Macro"),
           ("BARCSYST Index", "Barclay Systematic Traders Index"),
           ("BARCBTOP Index", "Barclay BTOP50 Index"),
           ("EHFI251 Index", "Eurekahedge CTA / managed futures"),
           ("EHFI253 Index", "Eurekahedge macro"))
FIELD = "PX_LAST"
SETS = ("a1", "a2", "b", "c", "d")
SET_NAMES = {"a1": "a1 A2-final book", "a2": "a2 four pods", "b": "b four pods + eq_us_spx",
             "c": "c b + four B2 Incubator rules", "d": "d b + ten B2-judged rules (context)",
             "a1k0": "a1 at k = 0 (context)"}
PODS = ("trend", "carry", "econ", "value")
LIMITS = (
    "R LIMITS | (a) index returns are net of fees, ours before fees (net of costs only): a 2-and-20 fee lowers a fund's "
    "excess return by roughly 3-4 %/yr, so alpha and share explained are biased against the funds' gross skill",
    "R LIMITS | (b) database indexes carry self-selection, backfill and survivorship biases; (c) the Credit Suisse index "
    "is asset-weighted, the Barclay and Eurekahedge indexes average reporting programmes (provider descriptions, not "
    "checked); (d) ticker identities are the request's, unverified ('?' in bloomberg_v5_tickers.csv)",
    "R LIMITS | (e) the book is a 61-market futures book at 10% with registered costs; funds also hold options, credit "
    "and single stocks and use leverage freely; k = 1 months start one trading day after the index's month-end",
    "R NOT AVAILABLE | manager-level monthly records (Duquesne, Quantum, Tudor, Bridgewater, Elliott, Graham, Andurand, "
    "Karsan) are not free (approximate annual figures only); Karsan's fund and Andurand's 2011+ years are in the sealed "
    "holdout in any case: no manager is fitted")

# ------------------------------------------------------------------------------------------------ part S (items 7-16)
S0 = 0.40 / math.sqrt(12.0)                  # item 8d: monthly volatility of one full unit of rule risk
ADD_X = 2.0                                  # item 8e
OFF = ("off", None, False)                   # item 13b: every factor 1 (the B2 positions)
CELLS = (("L1", 1.0, False), ("L2", 2.0, False), ("L1 add", 1.0, True), ("L2 add", 2.0, True))   # item 9, G = L
EXTRA_KNOBS = 3                              # item 12: the L grid, G = L, the 2x add multiple
MK2CUR = {m: c for c, legs in DP.R5_LEGS.items() for m in legs}


class IdentityFail(RuntimeError):
    pass


class B2Mismatch(RuntimeError):
    pass


def cell(v, n, fmt="%.2f"):
    return B2.cell(v, n, fmt)


def _lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def lines_sha(path):
    """sha256 of a text file's lines joined by '\\n' (line endings normalised: CRLF on the PC, LF in the repo)."""
    return hashlib.sha256("\n".join(_lines(path)).encode("utf-8")).hexdigest()


# =====================================================================================================================
# B2 report facts (entry item 13c-d)
# =====================================================================================================================
def b2_report_facts(path):
    """-> (facts or None, reason). facts: {rule: {"held", "episodes", "sr"}}; needs 'B2 JOB DONE', the registered
    B2 SUMMARY line, one F0 and one POD line per rule."""
    if not os.path.exists(path):
        return None, "missing (%s)" % os.path.basename(path)
    L = _lines(path)
    if not any(x.strip() == "B2 JOB DONE" for x in L):
        return None, "no 'B2 JOB DONE' line"
    s = [x for x in L if x.startswith("B2 SUMMARY |")]
    if len(s) != 1 or s[0].strip() != B2_SUMMARY:
        return None, "the B2 SUMMARY line is not the registered one"
    facts = {}
    for x in L:
        m = re.match(r"^PASS F0 on the B2 positions \| (card \d R\d) \| held months (\d+) \| episodes (\d+) \|", x)
        if m:
            facts.setdefault(m.group(1), {}).update(held=int(m.group(2)), episodes=int(m.group(3)))
        m = re.match(r"^POD \| (card \d R\d) \| .*? \| months (\d+) \| Sharpe (-?\d+\.\d+) \((\d+)\)", x)
        if m:
            facts.setdefault(m.group(1), {}).update(sr=float(m.group(3)), months=int(m.group(2)))
    miss = [n for n in RULES if not {"held", "episodes", "sr"} <= set(facts.get(n, {}))]
    if miss:
        return None, "F0 / POD lines missing for: %s" % ", ".join(miss)
    return facts, "ok"


# =====================================================================================================================
# part R
# =====================================================================================================================
def index_series(panel, ticker, asof=SEAL):
    """Entry 2: the monthly PX_LAST of `ticker` as known on 2010-12-31 (bbgdata as-of read), indexed by month; None and
    the reason when the catalog row is missing, not 'ok' or a duplicate."""
    sid = "%s|%s" % (ticker, FIELD)
    try:
        info = panel.info(sid, "M")
    except (KeyError, ValueError, IndexError):
        return None, "not in the store"
    st = str(info.get("status", ""))
    if st != "ok":
        return None, "status %s" % (st or "?")
    if str(info.get("duplicate_of", "") or "") not in ("", "nan"):
        return None, "a duplicate"
    s = panel.asof(asof).series(sid, "M").dropna()
    if not len(s):
        return None, "no value known on %s" % pd.Timestamp(asof).date()
    s.index = pd.DatetimeIndex(s.index).to_period("M")
    s = s.groupby(level=0).last().sort_index()
    return s.astype(float), "ok"


STALE_ZERO = 5                               # 1.0.1 M2: 5 zero changes = 6 equal levels (bbg_check STALE runs)


def index_excess(level, tb3, info=None):
    """Entry 3: r(t) = PX(t) / PX(t-1) - 1 on consecutive months, minus TB3MS(t-1) / 1200. 1.0.1 M2: a month inside a
    run of 6 or more equal month-end levels (5+ consecutive zero changes) has no return; info (a dict) receives the
    zero-change count, the stale runs (first..last month of each run of zero changes) and the months dropped."""
    lv = level.sort_index()
    o = np.array([p.ordinal for p in lv.index])
    consec = np.r_[False, np.diff(o) == 1]
    r = (lv / lv.shift(1) - 1).where(pd.Series(consec, index=lv.index))
    same = pd.Series(np.r_[False, np.diff(lv.to_numpy(dtype=float)) == 0] & consec, index=lv.index)
    run = same.groupby((~same).cumsum()).transform("sum")       # length of the zero-change run each month is in
    stale = same & (run >= STALE_ZERO)
    r = r.where(~stale)
    if info is not None:
        runs = []
        grp = (~same).cumsum()
        for _g, s in stale[stale].groupby(grp[stale]):
            runs.append((s.index[0], s.index[-1]))
        info.update(zero=int(same.sum()), runs=runs, dropped=int(stale.sum()))
    cash = (tb3.reindex(lv.index - 1).to_numpy(dtype=float)) / 1200.0
    x = pd.Series(r.to_numpy(dtype=float) - cash, index=lv.index)
    return x.dropna()


def stale_txt(info):
    """1.0.1 M2: the R TARGET clause (counts and dates only)."""
    if not info:
        return "stale check n/a"
    return "zero-change months %d | stale runs (>= 6 equal levels) %d%s | months dropped %d" % (
        info["zero"], len(info["runs"]), (": " + ", ".join("%s..%s" % ab for ab in info["runs"])) if info["runs"] else "",
        info["dropped"])


def ols_nw(y, X, lags=NW_LAGS):
    """OLS y = a + X b; -> dict(alpha, t_alpha (Newey-West, Bartlett `lags`), betas, r2, adj_r2, n)."""
    j = pd.concat([y.rename("_y"), X], axis=1).dropna()
    n, k = len(j), X.shape[1]
    if n <= k + 2:
        return {"alpha": float("nan"), "t": float("nan"), "betas": {c: float("nan") for c in X.columns},
                "r2": float("nan"), "adj_r2": float("nan"), "n": n}
    Y = j["_y"].to_numpy(dtype=float)
    Z = np.column_stack([np.ones(n), j[list(X.columns)].to_numpy(dtype=float)])
    beta = np.linalg.lstsq(Z, Y, rcond=None)[0]
    u = Y - Z @ beta
    Zu = Z * u[:, None]
    Sm = Zu.T @ Zu
    for L in range(1, lags + 1):
        if L >= n:
            break
        w = 1 - L / (lags + 1)
        G = Zu[L:].T @ Zu[:-L]
        Sm += w * (G + G.T)
    ZtZi = np.linalg.pinv(Z.T @ Z)
    V = ZtZi @ Sm @ ZtZi
    tss = float(((Y - Y.mean()) ** 2).sum())
    r2 = 1 - float((u ** 2).sum()) / tss if tss > 0 else float("nan")
    adj = 1 - (1 - r2) * (n - 1) / (n - k - 1) if n - k - 1 > 0 else float("nan")
    se = float(np.sqrt(V[0, 0])) if V[0, 0] > 0 else float("nan")
    return {"alpha": float(beta[0]), "t": float(beta[0] / se) if se == se and se > 0 else float("nan"),
            "betas": {c: float(b) for c, b in zip(X.columns, beta[1:])}, "r2": r2, "adj_r2": adj, "n": n}


def _share(alpha, mean):
    return 1.0 - alpha / mean if (mean == mean and mean > 0 and alpha == alpha) else float("nan")


def _fit_txt(f, mean):
    n = f["n"]
    sh = _share(f["alpha"], mean)
    return ("months %d | R2 %s | adj R2 %s | alpha %s %%/yr | NW t %s | betas %s | share explained %s" % (
        n, cell(f["r2"], n, "%.3f"), cell(f["adj_r2"], n, "%.3f"), cell(f["alpha"] * 1200, n), cell(f["t"], n),
        ", ".join("%s %s" % (c, cell(b, n, "%.3f")) for c, b in f["betas"].items()),
        cell(sh, n, "%.3f") if mean == mean and mean > 0 else "n/a (mean <= 0)"))


def replication(targets, sets, out=print, corr_with=None):
    """Entry 4-6. targets {ticker: (label, excess Series or None, reason)}; sets {name: DataFrame of regressors (month
    index)}; corr_with {label: Series}. Prints the R lines; returns {ticker: {...}}."""
    from gm import stats as ST
    res = {}
    out("--- PART R: REPLICATION CHECK (gm/CHANGES.md \"Post-B2\" items 2-6; descriptive, zero-slot, nothing adopted): "
        "fund index excess returns (as known on 2010-12-31, so to 2010-11) on our series; OLS, Newey-West %d lags; share "
        "explained = 1 - alpha / mean; values over fewer than 60 months as count and sign" % NW_LAGS)
    for t, tv in targets.items():
        label, y, why = tv[:3]
        sinfo = tv[3] if len(tv) > 3 else None
        if y is not None and len(y) == 0:                     # 1.0.1 C3
            y, why = None, "no index return"
        if y is None:
            out("R TARGET | %s | %s (requested; identity unverified) | NOT USED: %s%s" % (
                t, label, why, (" | " + stale_txt(sinfo)) if sinfo else ""))
            continue
        out("R TARGET | %s | %s (requested; identity unverified) | used | months %d | %s..%s | %s" % (
            t, label, len(y), y.index[0], y.index[-1], stale_txt(sinfo)))
        n = len(y)
        mean = float(y.mean() * 12)
        cw = []
        for lab, s in (corr_with or {}).items():
            j = pd.concat([y, s], axis=1).dropna()
            cw.append("correlation with %s %s" % (lab, cell(float(j.corr().iloc[0, 1]) if len(j) > 2 else np.nan,
                                                            len(j), "%.3f")))
        out("R INDEX | %s | months %d | mean excess %s %%/yr | Sharpe %s | %s" % (
            t, n, cell(mean * 100, n), cell(ST.sharpe(y), n), " | ".join(cw)))
        r = {"label": label, "n": n, "mean": mean, "sr": ST.sharpe(y), "fits": {}, "eras": {}}
        for sname, X in sets.items():
            Xy = X.reindex(y.index)
            f = ols_nw(y, Xy)
            r["fits"][sname] = f
            out("R FIT | %s | set %s | %s" % (t, SET_NAMES.get(sname, sname), _fit_txt(f, mean)))
            parts = []
            for e, a, b in ERAS:
                ye = y[(y.index >= pd.Period(a, "M")) & (y.index <= pd.Period(b, "M"))]
                ne = len(ye)
                if ne == 0:
                    parts.append("%s no months" % e)
                    continue
                Xe = Xy.reindex(ye.index)
                fe = ols_nw(ye, Xe)
                ne = fe["n"]                                  # 1.0.1 C2: the regression's own months
                yr = ye[Xe.notna().all(axis=1)]
                me = float(yr.mean() * 12) if len(yr) else float("nan")
                r["eras"][(sname, e)] = (fe, me)
                parts.append("%s months %d, alpha %s %%/yr, NW t %s, R2 %s, share %s" % (
                    e, ne, cell(fe["alpha"] * 1200, ne), cell(fe["t"], ne), cell(fe["r2"], ne, "%.3f"),
                    cell(_share(fe["alpha"], me), ne, "%.3f") if me == me and me > 0 else "n/a (mean <= 0)"))
            out("R ERAS | %s | set %s | %s" % (t, SET_NAMES.get(sname, sname), " | ".join(parts)))
        out("R SUMMARY | %s | share of the mean excess return explained: %s" % (t, ", ".join(
            "%s %s" % (s, cell(_share(r["fits"][s]["alpha"], mean), r["fits"][s]["n"], "%.3f") if mean > 0 else "n/a")
            for s in sets)))
        res[t] = r
    for x in LIMITS:
        out(x)
    return res


def context_k0(ticker, y, book_k0, spx_k0, out=print):
    """Entry 4, context: the a1 fit on the k = 0 book (index months and k = 0 months both run month-end to month-end)
    and the index's correlations with the k = 0 book and the k = 0 eq_us_spx return."""
    f = ols_nw(y, book_k0.reindex(y.index).to_frame("book k0"))
    out("R FIT | %s | set %s | %s" % (ticker, SET_NAMES["a1k0"], _fit_txt(f, float(y.mean() * 12))))
    parts = []
    for lab, s in (("the A2-final book (k = 0)", book_k0), ("eq_us_spx (k = 0)", spx_k0)):
        j = pd.concat([y, s.reindex(y.index)], axis=1).dropna()
        parts.append("correlation with %s %s" % (lab, cell(float(j.corr().iloc[0, 1]) if len(j) > 2 else np.nan,
                                                           len(j), "%.3f")))
    out("R INDEX K0 | %s | %s" % (ticker, " | ".join(parts)))
    return f


def explanatory_sets(book_k1, pods, spx1, rules_net, inc=INCUBATOR, book_k0=None, spx0=None):
    """Entry 4: the regressor frames on months 1975-01..2010-12 (pods / rules: 0 where they hold nothing)."""
    idx = pd.period_range("1975-01", "2010-12", freq="M")
    bk = book_k1.reindex(idx)
    P = pd.DataFrame({p: pods[p].reindex(idx).fillna(0.0) for p in PODS}, index=idx)
    s1 = spx1.reindex(idx)
    sets = {"a1": bk.to_frame("book"), "a2": P, "b": P.assign(eq_us_spx=s1)}
    sets["c"] = sets["b"].assign(**{n: rules_net[n].reindex(idx).fillna(0.0) for n in inc})
    sets["d"] = sets["b"].assign(**{n: rules_net[n].reindex(idx).fillna(0.0) for n in RULES})
    if book_k0 is not None:
        sets["a1k0"] = book_k0.reindex(idx).to_frame("book k0")
    filled = {p: int((pods[p].reindex(idx).isna()).sum()) for p in PODS}
    return sets, filled


# =====================================================================================================================
# part S: the overlay (entry items 8-9)
# =====================================================================================================================
def groups_of(name, rule):
    """Entry 8a: unit index -> trade-group key (monthly rules)."""
    keys = []
    for u in rule["units"]:
        if name == "card 1 R5":
            keys.append((u["version"], MK2CUR[u["market"]]))
        else:
            keys.append((u["version"],))
    return keys


def factors(dirv, pnl, L, add, G=None, plant=None):
    """Entry 8b-8e, one group, one cell: dirv direction per decision month; pnl[t] = the group's b(t-1) x R(t).
    -> (f, episodes, cut, added). plant 'next_return' (truncation control): the trigger reads pnl[s + 1]."""
    G = L if G is None else G
    T = len(dirv)
    f = np.zeros(T)
    eps = cut = added = 0
    i = 0
    while i < T:
        if dirv[i] == 0:
            i += 1
            continue
        j = i
        while j + 1 < T and dirv[j + 1] == dirv[i]:
            j += 1
        eps += 1
        state, C, was_cut, was_add = 1.0, 0.0, False, False
        f[i] = 1.0
        for s in range(i + 1, j + 1):
            if state > 0:
                k = s + 1 if plant == "next_return" else s
                C += pnl[k] if k < T else 0.0
                if C < -L * S0:
                    state, was_cut = 0.0, True
                elif add and state == 1.0 and C > G * S0:
                    state, was_add = ADD_X, True
            f[s] = state
        cut += int(was_cut)
        added += int(was_add)
        i = j + 1
    return f, eps, cut, added


def daily_factors(base, r, L, add, G=None, plant=None):
    """Entry 8c-8e for card 4 R1, R3: one (version, window); base = the held daily position (rule units), r = the
    ^GSPC price returns of the held days. The state after day k's close sets day k + 1. -> (f, cut, added).
    plant 'next_return' (truncation control): the state after day k reads day k + 2's return, so day k + 1's position
    depends on a return dated after it (a read of day k + 1 alone would be invisible to a cut at a day's close)."""
    G = L if G is None else G
    n = len(r)
    f = np.ones(n)
    state, C, was_cut, was_add = 1.0, 0.0, False, False
    for k in range(n):
        f[k] = state
        if state > 0:
            q = k + 2 if plant == "next_return" else k
            C += base * (r[q] if q < n else 0.0)
            if C < -L * S0:
                state, was_cut = 0.0, True
            elif add and state == 1.0 and C > G * S0:
                state, was_add = ADD_X, True
    return f, int(was_cut), int(was_add)


def _unit_frames(rule, inp, dirs=None):
    R, idx = inp["R"], inp["idx"]
    out = []
    for i, u in enumerate(rule["units"]):
        d = dirs[i] if dirs is not None else u["dir"]
        d = d.reindex(idx).fillna(0.0)
        out.append((d, B2.unit_positions(u, d, R, "full")))
    return out


def _pnl(pairs, R, idx):
    """sum over the group's (market, position) pairs of b(t-1) x R(t) (panel month-end excess return, k = 0; a missing
    R counts 0)."""
    tot = np.zeros(len(idx))
    for mk, p in pairs:
        b = p.reindex(idx).fillna(0.0).to_numpy(dtype=float)
        r = R[mk].reindex(idx).to_numpy(dtype=float) if mk in R else np.zeros(len(idx))
        tot[1:] += b[:-1] * np.nan_to_num(r[1:])
    return tot


def overlay_positions(name, rule, inp, cells=CELLS, dirs=None, plant=None):
    """Entry 8-9 for a monthly rule: -> (position frame in rule units, info). cells = (OFF,) gives b2_batch's
    rule_positions exactly (entry 13b)."""
    idx = inp["idx"]
    vs = rule["versions"]
    uf = _unit_frames(rule, inp, dirs)
    keys = groups_of(name, rule)
    gd, gp = {}, {}
    for (d, pd_), k in zip(uf, keys):
        gd.setdefault(k, d.to_numpy(dtype=float))
        gp.setdefault(k, []).extend(pd_.items())
    pnl = {k: _pnl(g, inp["R"], idx) for k, g in gp.items()}
    info = {"groups": len(gd), "episodes": sum(factors(gd[k], pnl[k], 1.0, False)[1] for k in gd), "cut": {},
            "added": {}, "F": {}, "pnl": pnl}
    tot = None
    for cname, L, add in cells:
        F = {}
        if L is not None:
            ncut = nadd = 0
            for k in gd:
                f, _e, cu, ad = factors(gd[k], pnl[k], L, add, plant=plant)
                F[k] = f
                ncut, nadd = ncut + cu, nadd + ad
            info["cut"][cname], info["added"][cname] = ncut, nadd
            info["F"][cname] = F
        acc = {}
        for (d, pd_), k in zip(uf, keys):
            for mk, p in pd_.items():
                v = p.reindex(idx).fillna(0.0)
                if L is not None:
                    v = v * F[k]
                acc[mk] = acc.get(mk, 0.0) + v
        pos_c = pd.DataFrame(acc, index=idx) if acc else pd.DataFrame(index=idx)
        pos_c = pos_c / len(vs)
        tot = pos_c if tot is None else tot.add(pos_c, fill_value=0.0)
    if len(cells) > 1:
        tot = tot / len(cells)
    return tot, info


def card4_positions(rule, inp, cells=CELLS, windows=None, plant=None):
    """Entry 8 for card 4 R1, R3: daily positions (rule units, averaged over versions and cells) on NYSE days <= 2010-12-31.
    cells = (OFF,) gives b2_batch.card4_daily's positions exactly."""
    E, vol = rule["E"], rule["vol"]
    days = E[E <= SEAL]
    if "posd" not in rule:
        rule["posd"] = {d: i for i, d in enumerate(E)}
    pos = rule["posd"]
    vs = rule["versions"]
    lv = rule["lv"]
    lv = lv[lv.index.dayofweek < 5]
    pr = (lv / lv.shift(1) - 1).reindex(days).fillna(0.0).to_numpy(dtype=float)
    Ps = [np.zeros(len(days)) for _ in cells]
    info = {"episodes": 0, "cut": {c[0]: 0 for c in cells}, "added": {c[0]: 0 for c in cells}}
    items = windows if windows is not None else [(w, w["entry"], w["exit"], w["dirs"]) for w in rule["windows"]]
    for w, en, ex, dirs in items:
        if en is None or ex is None:
            continue
        a, b = pos[en] + 1, pos[ex]
        if b < a:
            continue
        first = E[a]
        vm = vol.get(pd.Period(first, "M") - 1, np.nan) if hasattr(vol, "get") else np.nan
        for vn in vs:
            d_ = dirs.get(vn, 0)
            if not d_:
                continue
            if vm == vm:
                bb = min(b, len(days) - 1)
                if a <= bb:
                    info["episodes"] += 1
                    for ci, (cname, L, add) in enumerate(cells):
                        if L is None:
                            Ps[ci][a:bb + 1] += d_ * 0.40 / vm
                        else:
                            base = d_ * 0.40 / vm
                            f, cu, ad = daily_factors(base, pr[a:bb + 1], L, add, plant=plant)
                            Ps[ci][a:bb + 1] += base * f
                            info["cut"][cname] += cu
                            info["added"][cname] += ad
    if len(cells) == 1:
        P = Ps[0] / len(vs)
    else:
        P = sum(Pc / len(vs) for Pc in Ps) / len(cells)
    return pd.Series(P, index=days), info


def card4_from_daily(rule, inp, P, cost_mult=1.0):
    """b2_batch.card4_run's accounting on a given daily position (identical code path after the positions)."""
    from gm import book as B
    from gm import execution as EX
    if "e" not in inp:
        inp["e"] = EX.spx_daily_excess(inp["R"], inp["gspc"])
    e = inp["e"].reindex(P.index)
    ow, rolls = B.cost_bp("eq_us_spx")
    ow /= 1e4
    nxt = P.shift(-1).fillna(0.0)
    trade = (nxt - P).abs()
    trade.iloc[0] = trade.iloc[0] + abs(P.iloc[0])
    m = P.index.to_period("M")
    N = pd.Series(1, index=P.index).groupby(m).transform("sum")
    roll = P.abs() * ow * 2 * rolls / 12.0 / N
    gross_d = (P * e).fillna(0.0)
    cost_d = trade * ow + roll
    gross = gross_d.groupby(m).sum()
    cost = cost_d.groupby(m).sum()
    net = gross - cost_mult * cost
    grid = pd.period_range("1974-01", LAST, freq="M")
    net = net.reindex(grid).fillna(0.0)
    gross = gross.reindex(grid).fillna(0.0)
    held = P.ne(0).groupby(m).any().reindex(grid).fillna(False)
    mpos = P.groupby(m).mean().reindex(grid).fillna(0.0)
    H = B2.HELD
    return {"net": B2.window_of(rule, H * net), "gross": B2.window_of(rule, H * gross),
            "pos": mpos.to_frame("eq_us_spx"), "daily": P, "miss": 0, "turnover": H * trade.groupby(m).sum(),
            "held": held, "net_all": H * net}


def rule_run_ov(name, rule, inp, cells=CELLS, cost_mult=1.0, dirs=None, windows=None, plant=None):
    """A rule's net test return with the overlay (entry items 8-9; k = 1 or card 4 daily windows)."""
    if rule["kind"] == "daily":
        P, info = card4_positions(rule, inp, cells, windows, plant)
        r = card4_from_daily(rule, inp, P, cost_mult)
        r["info"] = info
        return r
    pos, info = overlay_positions(name, rule, inp, cells, dirs, plant)
    net, gross, miss, turn = B2.monthly_returns(pos, inp["R1"], cost_mult, 1)
    held = pos.ne(0).any(axis=1)
    return {"net": B2.window_of(rule, net), "gross": B2.window_of(rule, gross), "pos": pos, "miss": miss,
            "turnover": turn, "held": held, "net_all": net, "info": info}


def identity_off(rules, inp):
    """Entry 13b: with every factor 1 the overlay gives each rule's B2 net series and positions exactly.
    -> {rule: (ok, detail)}."""
    out = {}
    for name in RULES:
        ru = rules[name]
        a = B2.rule_run(ru, inp)
        b = rule_run_ov(name, ru, inp, cells=(OFF,))
        na, nb = a["net_all"], b["net_all"]
        same_idx = na.index.equals(nb.index)
        dn = float(np.max(np.abs(na.to_numpy(dtype=float) - nb.to_numpy(dtype=float)))) if same_idx else float("inf")
        if ru["kind"] == "daily":
            Pa, _ = B2.card4_daily(ru)
            pa, pb = Pa.to_numpy(dtype=float), b["daily"].to_numpy(dtype=float)
            dp = float(np.max(np.abs(pa - pb))) if len(pa) == len(pb) else float("inf")
        else:
            A, Bp = a["pos"], b["pos"]
            ok_cols = list(A.columns) == list(Bp.columns) and A.index.equals(Bp.index)
            dp = float(np.max(np.abs(A.to_numpy(dtype=float) - Bp.to_numpy(dtype=float)))) if ok_cols else float("inf")
        ok = same_idx and dn == 0.0 and dp == 0.0
        out[name] = (ok, "max abs difference net %s, positions %s" % ("0" if dn == 0 else "%.1e" % dn,
                                                                        "0" if dp == 0 else "%.1e" % dp))
    return out


# =====================================================================================================================
# truncation (entry item 14)
# =====================================================================================================================
def overlay_stages(rules, inp, plant=None):
    out = {}
    for name in RULES:
        ru = rules[name]
        r = rule_run_ov(name, ru, inp, plant=plant)
        if ru["kind"] == "daily":
            out["%s overlay daily pos" % name] = r["daily"]
        else:
            idx = inp["idx"]
            info = r["info"]
            for k, p in info["pnl"].items():
                out["%s trigger pnl %s" % (name, "/".join(str(z) for z in k))] = pd.Series(p, index=idx)
            for cname, F in info["F"].items():
                out["%s factors %s" % (name, cname)] = pd.DataFrame(
                    {"/".join(str(z) for z in k): f for k, f in F.items()}, index=idx)
            out["%s overlay pos" % name] = r["pos"]
        out["%s overlay gross T-1" % name] = r["gross"]
        out["%s overlay net T-1" % name] = r["net_all"]
    return out


def build_cut(T, R, D, gspc, ci, fxv, tb3, eps, plant=None):
    """One truncated rebuild of every B2 rule stage and every overlay stage (inputs dated after T removed)."""
    from gm import execution as EX
    if T is not None:
        R, D, gspc, fxv, tb3, eps = (B2._cut(x, T) for x in (R, D, gspc, fxv, tb3, eps))
        ci = B2.CutInputs(ci, T)
    days = EX.nyse_days(gspc=gspc)
    inp = B2.card_inputs_view(R, D, gspc, ci, fxv, tb3, eps, days)
    rules = B2.card_rules(inp)
    st = B2.rule_stages(rules, inp)
    st.update(overlay_stages(rules, inp, plant=plant))
    return st


# =====================================================================================================================
# part S report (entry items 10-12)
# =====================================================================================================================
def placebo_ov(name, rule, inp, win, n=NPLACEBO, seed=SEED):
    """Entry 10 T3: b2_batch.rule_placebo's date maps / moved windows, the overlay re-run on each."""
    from gm import stats as ST
    sr0 = ST.sharpe(win)
    srs = []
    if rule["kind"] == "daily":
        rng = np.random.default_rng(seed)
        for _ in range(n):
            ws = B2.moved_windows(rule, rng)
            x = rule_run_ov(name, rule, inp, windows=ws)["net"].reindex(win.index)
            srs.append(ST.sharpe(x))
    else:
        a = win.index[0] - 1
        T = len(win)
        Dd = pd.DataFrame({i: u["dir"].reindex(inp["idx"]).fillna(0.0) for i, u in enumerate(rule["units"])})
        for pm in ST.placebo_perms(T, n, 12, seed):
            Dm = ST.move_rows(Dd, pm, str(a))
            x = rule_run_ov(name, rule, inp, dirs={i: Dm[i] for i in Dd.columns})["net"].reindex(win.index)
            srs.append(ST.sharpe(x))
    return {"sr": sr0, **ST.placebo_p(sr0, srs)}


def paired(base, ov):
    """Entry 11: overlay minus fixed size on the B2 window: dSR (paired stationary bootstrap) and the mean difference
    with its one-sided 95% lower bound."""
    from gm import stats as ST
    j = pd.concat([base, ov], axis=1).dropna()
    t = ST.paired_sr_test(j.iloc[:, 0], j.iloc[:, 1], n=NBOOT, block=6, seed=SEED)
    d = j.iloc[:, 1] - j.iloc[:, 0]
    return {"dsr": t["dsr"], "lb": t["lb95"], "p": t["p"], "n": len(j), "dmean": float(d.mean() * 12),
            "dmean_lb": B2.alpha_lb(d) * 12 if len(d) >= 24 else float("nan")}


def _knobs(name):
    m = re.match(r"(\d+)", B2.KNOBS[name])
    return int(m.group(1)) + EXTRA_KNOBS


def _shape_and_cells(name, ru, inp, lab, base, win, res, out):
    """Entry 11-12: the payoff-shape paired difference, the fixed-size line and each cell alone (every item)."""
    from gm import stats as ST
    pp = paired(base["net"], win)
    res["paired"] = pp
    out("PAYOFF SHAPE | %s | overlay minus fixed size on the B2 window | dSR %s, lb95 %s, p %s | mean difference %s "
        "%%/yr, lb95 %s" % (lab, cell(pp["dsr"], pp["n"]), cell(pp["lb"], pp["n"]), cell(pp["p"], pp["n"], "%.4f"),
                            cell(pp["dmean"] * 100, pp["n"]), cell(pp["dmean_lb"] * 100, pp["n"])))
    out("FIXED SIZE | %s | the B2 net on the same window | Sharpe %s | mean %s %%/yr" % (
        name, cell(ST.sharpe(base["net"]), len(base["net"])), cell(float(base["net"].mean() * 1200),
                                                                  len(base["net"]))))
    pos_cells = 0
    res["cells"] = {}
    for c in CELLS:
        rc = rule_run_ov(name, ru, inp, cells=(c,))
        x = rc["net"].reindex(win.index)
        pc = paired(base["net"], x)
        pos_cells += int(pc["dsr"] == pc["dsr"] and pc["dsr"] > 0)
        res["cells"][c[0]] = {"trial": B2._trial(x, rc["turnover"]), "paired": pc}
        out("CELL | %s | %s alone (all B2 versions) | Sharpe %s | mean %s %%/yr | dSR vs fixed %s, lb95 %s" % (
            lab, c[0], cell(ST.sharpe(x), len(x)), cell(float(x.mean() * 1200), len(x)), cell(pc["dsr"], pc["n"]),
            cell(pc["lb"], pc["n"])))
    out("CELLS | %s | cells with dSR > 0: %d of %d" % (lab, pos_cells, len(CELLS)))


def report_rule_s(name, ru, inp, spx, out, n_placebo=NPLACEBO):
    """One rule's second-look item (entry items 10-12); spx is accepted for the B2 signature (no P4 line here)."""
    from gm import seal as SL
    lab = "%s + sizing overlay" % name
    res = {"name": lab, "rule": name, "b2": B2_STATUS[name]}
    base = B2.rule_run(ru, inp)
    r = rule_run_ov(name, ru, inp)
    SL.check_output({k: v for k, v in r.items() if isinstance(v, (pd.Series, pd.DataFrame))}, SL.DESIGN,
                    "postb2.report_rule_s")
    win = r["net"]
    info = r["info"]
    nv = len(ru["versions"]) * len(CELLS)
    out("OVERLAY | %s | versions %d (B2 %d x cells %d: %s) | s0 %.4f | episodes %d | cut episodes by cell %s | added "
        "episodes by cell %s | an added group holds 2 units of rule risk (20%% volatility at held size)" % (
            lab, nv, len(ru["versions"]), len(CELLS), ", ".join(c[0] for c in CELLS), S0, info["episodes"],
            ", ".join("%s %d" % (c, v) for c, v in info["cut"].items()),
            ", ".join("%s %d" % (c, v) for c, v in info["added"].items())))
    f, _months = B2.f0_b2(ru, r)
    res["F0"] = f
    out("WINDOW | %s | window %s..%s, %d months | held months %d | episodes %d | F0 %s" % (
        lab, win.index[0] if len(win) else "-", win.index[-1] if len(win) else "-", len(win), f["held"],
        f["episodes"], "met" if f["judgeable"] else "NOT MET"))
    res["window"] = len(win)
    res["versions"] = nv
    if not f["judgeable"]:
        res["status"] = "not judgeable (second look)"
        out("SECOND-LOOK VERDICT | %s | F0 not met: not judgeable (second look) | B2 verdict of %s unchanged: %s" % (
            lab, name, B2_STATUS[name].upper()))
        _shape_and_cells(name, ru, inp, lab, base, win, res, out)
        B2._eras(win, out, lab)                               # 1.0.1 C5
        res["stats"] = B2._stat_line("POD | %s | net, %s, costs x1, held size 0.10 / 0.40 x overlay" % (
            lab, "daily windows (E14)" if ru["kind"] == "daily" else "k = 1"), win, out)
        out("TUNED KNOBS | %s | %d (B2's %s + the L grid {1, 2}, G = L, the 2x add multiple); hindsight-flagged; "
            "second look after B2 results" % (lab, _knobs(name), B2.KNOBS[name]))
        res["trial"] = B2._trial(win, r["turnover"])
        return res, r
    t1 = B2.alpha_zero(win)
    res["T1"] = t1
    out("T1 | %s | alpha against the empty Core book (= mean) %s %%/yr | bootstrap p %s (raw; second look, outside any "
        "count) | %s" % (lab, cell(t1["alpha"] * 1200, t1["n"]), cell(t1["p"], t1["n"], "%.4f"),
                         "alpha > 0" if t1["alpha"] > 0 else "alpha <= 0"))
    t2 = B2.alpha_zero(rule_run_ov(name, ru, inp, cost_mult=2.0)["net"].reindex(win.index).dropna())
    res["T2"] = t2
    out("T2 | %s | alpha at twice the costs %s %%/yr | %s (decisive only for Core; never Core)" % (
        lab, cell(t2["alpha"] * 1200, t2["n"]), "> 0" if t2["alpha"] > 0 else "<= 0"))
    pl = placebo_ov(name, ru, inp, win, n=n_placebo)
    res["T3"] = {k: pl[k] for k in ("sr", "p", "pass", "n")}
    out("T3 | %s | placebo (%s, overlay re-run on each) | net Sharpe %s | placebos %d | share with Sharpe >= the item's "
        "%.3f | %s" % (lab, "windows moved within their year" if ru["kind"] == "daily" else
                       "12-month blocks of the direction arrays", cell(pl["sr"], len(win)), pl["n"], pl["p"],
                       "PASS" if pl["pass"] else "FAIL"))
    out("T4 | %s | not applicable: Core book v1 is EMPTY" % lab)
    inc = bool(t1["alpha"] > 0 and pl["pass"])
    res["status"] = "Incubator (second look)" if inc else "Shelved (second look)"
    out("SECOND-LOOK VERDICT | %s | hindsight-flagged twice (rule 5; after B2 results), never Core | F0 met, T1 alpha %s, "
        "T3 %s, T4 n/a | %s | B2 verdict of %s unchanged: %s" % (
            lab, "> 0" if t1["alpha"] > 0 else "<= 0", "PASS" if pl["pass"] else "FAIL", res["status"].upper(), name,
            B2_STATUS[name].upper()))
    B2._eras(win, out, lab)
    res["stats"] = B2._stat_line("POD | %s | net, %s, costs x1, held size 0.10 / 0.40 x overlay" % (
        lab, "daily windows (E14)" if ru["kind"] == "daily" else "k = 1"), win, out)
    _shape_and_cells(name, ru, inp, lab, base, win, res, out)
    out("TUNED KNOBS | %s | %d (B2's %s + the L grid {1, 2}, G = L, the 2x add multiple); hindsight-flagged; second "
        "look after B2 results" % (lab, _knobs(name), B2.KNOBS[name]))
    res["trial"] = B2._trial(win, r["turnover"])
    return res, r


def selection_inflation_rows(srs):
    """7.8 item 2 (a2_batch.selection_inflation's formula) on a list of 1990-2010 Sharpe ratios."""
    from gm import stats as ST
    srs = np.asarray([s for s in srs if s is not None and s == s], float)
    n = len(srs)
    if n < 2:
        return {"n": n, "mean": float("nan"), "sd": float("nan"), "z": float("nan"), "inflation": float("nan")}
    g = 0.5772156649
    z = (1 - g) * ST._norm_ppf(1 - 1 / n) + g * ST._norm_ppf(1 - 1 / (n * math.e))
    sd = float(srs.std(ddof=1))
    return {"n": n, "mean": float(srs.mean()), "sd": sd, "z": float(z), "inflation": float(z * sd)}


def report_s(rules, inp, spx, out=print, trials_path=None, n_placebo=NPLACEBO):
    """Entry items 10-12 on the prepared rules. Returns the result dict."""
    res = {"items": {}}
    out("--- PART S: SIZING RE-TEST, SECOND LOOK (gm/CHANGES.md \"Post-B2\" items 7-16; TESTING_PROTOCOL 7.12): the ten "
        "B2-judged card rules on their B2 positions with a cut / add overlay (cells L1, L2, L1 add, L2 add; s0 = 0.40 / "
        "sqrt 12; no card quote gives a level, every number a tuned knob); Core book v1 EMPTY (alpha = mean); never "
        "Core; the B2 verdicts stand")
    for name in RULES:
        out("--- %s + sizing overlay" % name)
        rr, _r = report_rule_s(name, rules[name], inp, spx, out, n_placebo)
        res["items"][name] = rr
    if trials_path:
        import a2_batch as A2
        si = A2.selection_inflation(trials_path)
        out("selection inflation (7.8 item 2; printed beside, not subtracted): shipped trial log, %d book / pod rows with a "
            "1990-2010 Sharpe, mean %.3f, sd %.3f, z %.2f -> expected best Sharpe from luck alone about %+.2f" % (
                si["n"], si["mean"], si["sd"], si["z"], si["inflation"]))
        import pandas as _pd
        d = _pd.read_csv(trials_path)
        d = d[d["family"].isin(["book", "pod"])]
        old = list(_pd.to_numeric(d["sr_9010"], errors="coerce").dropna().values)
        new = [it["trial"]["sr_9010"] for it in res["items"].values() if it.get("trial")]
        new += [c["trial"]["sr_9010"] for it in res["items"].values() for c in it.get("cells", {}).values()]
        s2 = selection_inflation_rows(old + [x for x in new if x is not None])
        res["inflation"] = (si, s2)
        out("selection inflation with this run's pod rows added: %d rows, mean %.3f, sd %.3f, z %.2f -> about %+.2f" % (
            s2["n"], s2["mean"], s2["sd"], s2["z"], s2["inflation"]))
    out("POSTB2 S SUMMARY | " + " | ".join("%s + overlay %s (B2 %s)" % (n, str(v.get("status", "?")).upper(),
                                                                          B2_STATUS[n].upper())
                                           for n, v in res["items"].items()))
    return res


def _r(v, nd):
    return None if v is None or v != v else round(float(v), nd)


def trial_rows(res_r, res_s, engine_version=ENGINE):
    """Entry item 16: 10 + 40 'pod' rows and one 'diag' row per index used."""
    from gm import config as CF
    rows = []
    base = {"version": VERSION, "b2": B2_VERSION, "lseg": LSEG_LOCK[:16], "card": CARD_LOCK[:16],
            "panel": A1_PANEL_ID[:16]}
    note0 = ("Post-B2 part S (gm/CHANGES.md 'Post-B2', TESTING_PROTOCOL 7.12), SECOND LOOK after B2 results, "
             "hindsight-flagged; engine %s; %s on %s; LOCK_LSEG_v5 %s; LOCK_CARD_v1 %s; A1 panel %s; Core book v1 EMPTY "
             "(alpha = mean)" % (engine_version, VERSION, B2_VERSION, LSEG_LOCK[:16], CARD_LOCK[:16], A1_PANEL_ID[:16]))

    def fill(row, t):
        if t:
            row.update({"sr_9010": _r(t["sr_9010"], 3), "t_9010": _r(t["t_9010"], 2),
                        "maxdd_9010": _r(t["maxdd_9010"], 3), "sr_7589": _r(t["sr_7589"], 3),
                        "turnover": _r(t["turnover"], 1)})
        return row
    for name, it in res_s["items"].items():
        c = dict(base, item=name, overlay="4 cells averaged")
        rows.append(fill({"trial": "%s + sizing overlay, second look (k = 1)" % name, "family": "pod",
                          "hash": CF.cfg_hash(c), "config": json.dumps(c, sort_keys=True),
                          "note": "%s; versions %s; window %s; verdict %s; B2 verdict %s" % (
                              note0, it.get("versions"), it.get("window"), it.get("status"), B2_STATUS[name])},
                         it.get("trial")))
    for name, it in res_s["items"].items():
        for cn, cv in it.get("cells", {}).items():
            c = dict(base, item=name, overlay=cn)
            rows.append(fill({"trial": "%s + sizing overlay cell %s alone, second look (k = 1)" % (name, cn),
                              "family": "pod", "hash": CF.cfg_hash(c), "config": json.dumps(c, sort_keys=True),
                              "note": "%s; one overlay cell with all B2 versions (counted so that the selection "
                                      "inflation sees every version)" % note0}, cv["trial"]))
    for t, r in res_r.items():
        c = {"version": VERSION, "diag": "replication %s" % t, "bbg": LOCK_V2[:16], "panel": A1_PANEL_ID[:16]}
        rows.append({"trial": "Replication check: %s on the A2-final book, pods, S&P, B2 rule layers" % t,
                     "family": "diag", "hash": CF.cfg_hash(c), "config": json.dumps(c, sort_keys=True),
                     "note": "Post-B2 part R (descriptive, zero-slot); %s; engine %s; LOCK_v2 %s; months %d" % (
                         VERSION, engine_version, LOCK_V2[:16], r["n"])})
    return rows
