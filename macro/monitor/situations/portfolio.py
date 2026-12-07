"""Moves, the monitor portfolio and the move test (MONITOR_PROTOCOL.md part 2, 2.12, 2.13).

Inputs: monthly total returns of the menu assets (DataFrame, PeriodIndex, columns = asset keys of spec.py), optional
first-trading-day returns (same shape; NaN = no daily value -> month-end execution for that leg), T-bill returns
(column 'tbills'), state paths of the situations (1 ON / 0 OFF / NaN grey), fund first months for the investable
marking. The monitor code imports nothing from gm/ (plan section 2); the paired test re-implements the algorithm of
gm/stats.py paired_sr_test with the registered block length."""
import numpy as np
import pandas as pd

from . import spec as SP


def era_cost(p):
    """Cost per 100% of the portfolio traded one way (2.13), stock and bond funds."""
    y = p.year
    return 0.0030 if y <= 1989 else 0.0015 if y <= 2002 else 0.0005


def _fallback(lg):
    fb = lg["fallback"]
    if fb is None:
        return None
    if fb != "auto":
        return fb
    first = lg["sources"][0]
    if first in SP.STOCK_FUNDS:
        return "us_stocks"
    if first in SP.TSY_FUNDS:
        return "tsy_7_10"
    return None


def apply_move(w, move, size, log=None):
    """Apply one move of the given size to the weight dict w (in place). Returns the amount actually moved."""
    moved = 0.0
    for lg in move["legs"]:
        need = size * lg["share"]
        take = {}
        for src in lg["sources"]:
            if need <= 1e-12:
                break
            t = min(w.get(src, 0.0), need)
            if t > 0:
                take[src] = take.get(src, 0.0) + t
                w[src] = w.get(src, 0.0) - t
                need -= t
        fb = _fallback(lg)
        if need > 1e-12 and fb is not None:
            t = min(w.get(fb, 0.0), need)
            if t > 0:
                take[fb] = take.get(fb, 0.0) + t
                w[fb] = w.get(fb, 0.0) - t
                need -= t
        got = sum(take.values())
        if move.get("cap_stock") is not None and any(d in SP.STOCK_FUNDS for d in lg["dest"]):
            stock = sum(v for k, v in w.items() if k in SP.STOCK_FUNDS)
            room = max(0.0, move["cap_stock"] - stock)
            if got > room:                                   # put back what cannot go into stocks
                back = got - room
                for src in reversed(list(take)):
                    b = min(back, take[src])
                    w[src] += b
                    take[src] -= b
                    back -= b
                got = room
        for d, sh in lg["dest"].items():
            w[d] = w.get(d, 0.0) + got * sh
        if log is not None and got < size * lg["share"] - 1e-9:
            log.append(size * lg["share"] - got)
        moved += got
    return moved


def target_weights(states, ids, t, s17_size=None):
    """Combined weights at month-end t: baseline, then the ON moves of `ids` in id order, each 20% x min(1, 3/n)."""
    w = dict(SP.BASELINE)
    on = [i for i in sorted(ids) if states[i].get(t, np.nan) == 1.0]
    n = len(on)
    if n == 0:
        return w, 0
    size = SP.MOVE_SIZE * min(1.0, (SP.MOVES_CAP / SP.MOVE_SIZE) / n)
    log = []
    for i in on:
        mv = SP.MOVES[i]
        sz = size
        if mv.get("special") == "s17":
            sz = min(size, float(s17_size.get(t, 0.0)) if s17_size is not None else 0.0)
        apply_move(w, mv, sz, log)
    return w, n


def run_portfolio(R, states, ids, first_day=None, cost_mult=1.0, s17_size=None, lag="k1", fund_start=None):
    """Monthly net returns of baseline + moves of `ids`. lag: 'k1' (decisive, one trading day late), 'k0' (month-end
    execution), 'm1' (one month later). Returns DataFrame: ret, turnover, cost, n_on, investable, k0_legs."""
    idx = R.index
    rows = []
    w_old = dict(SP.BASELINE)
    w_drift = dict(SP.BASELINE)
    prev_target = dict(SP.BASELINE)
    for j in range(1, len(idx)):
        t_sig = idx[j - 1] if lag in ("k1", "k0") else (idx[j - 2] if j >= 2 else None)
        if t_sig is None:
            w_new, n_on = dict(SP.BASELINE), 0
        else:
            w_new, n_on = target_weights(states, ids, t_sig, s17_size)
        keys = set(w_new) | set(w_drift)
        turn = {k: abs(w_new.get(k, 0.0) - w_drift.get(k, 0.0)) for k in keys}
        cost = sum(0.5 * turn[k] * era_cost(idx[j]) * (2.0 if k in SP.DOUBLE_COST else 1.0) for k in keys) * cost_mult
        r = R.iloc[j]
        ret = 0.0
        missing = False
        for k, v in w_new.items():
            if abs(v) < 1e-12:
                continue
            x = r.get(k, np.nan)
            if x != x:
                missing = True
                x = 0.0
            ret += v * x
        k0 = 0
        if lag == "k1":
            # one trading day late (2.13): until the close of the first trading day the portfolio still holds the
            # weights drifted to the close of month t (2.22 S12); the changed part earns the old holding's first-day
            # return instead of the new one's. A leg without a daily value -> month-end execution for it; the
            # tally counts legs whose TARGET weight changed and lack a first-day value.
            fd = first_day.iloc[j] if first_day is not None else None
            for k in keys:
                dw = w_drift.get(k, 0.0) - w_new.get(k, 0.0)
                f = fd.get(k, np.nan) if (fd is not None and k in fd.index) else np.nan
                changed = abs(prev_target.get(k, 0.0) - w_new.get(k, 0.0)) > 1e-12
                if f != f:
                    k0 += int(changed)
                    continue
                if abs(dw) > 1e-15:
                    ret += dw * f
        ret -= cost
        inv = True
        if fund_start is not None:
            for k, v in w_new.items():
                if abs(v) > 1e-12 and k in fund_start and fund_start[k] is not None and idx[j] < pd.Period(fund_start[k], "M"):
                    inv = False
        rows.append({"period": idx[j], "ret": np.nan if missing else ret, "turnover": 0.5 * sum(turn.values()),
                     "cost": cost, "n_on": n_on, "investable": inv, "k0_legs": k0})
        gross = 1.0 + sum(w_new.get(k, 0.0) * (r.get(k, 0.0) if r.get(k, np.nan) == r.get(k, np.nan) else 0.0)
                          for k in w_new)
        w_drift = {k: (v * (1.0 + (r.get(k, 0.0) if r.get(k, np.nan) == r.get(k, np.nan) else 0.0)) / gross)
                   for k, v in w_new.items()} if gross > 0 else dict(w_new)
        prev_target = w_new
    return pd.DataFrame(rows).set_index("period")


# ------------------------------------------------------------------ the move test (2.12)
def sharpe(x):
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * np.sqrt(12)) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def _stationary_idx(T, n, block, seed):
    rng = np.random.default_rng(seed)
    idx = np.empty((n, T), dtype=np.int64)
    idx[:, 0] = rng.integers(T, size=n)
    jump = rng.random((n, T)) < 1.0 / block
    fresh = rng.integers(T, size=(n, T))
    for t in range(1, T):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % T)
    return idx


def _sr_rows(X):
    return X.mean(axis=1) / X.std(axis=1, ddof=1) * np.sqrt(12)


def paired_sr_test(rb, rc, n=10000, block=12, seed=SP.SEED):
    """dSR = Sharpe(challenger) - Sharpe(baseline) on common months; one-sided p for H0 dSR <= 0 (centred paired
    stationary bootstrap, whole months); 90% interval of dSR (percentile of the centred draws around dSR)."""
    j = pd.concat([rb, rc], axis=1).dropna()
    if len(j) < 24:
        return {"dsr": float("nan"), "p": 1.0, "ci90": (float("nan"), float("nan")), "n": len(j)}
    b, c = j.iloc[:, 0].values, j.iloc[:, 1].values
    d = sharpe(c) - sharpe(b)
    if np.max(np.abs(b - c)) < 1e-12:
        return {"dsr": 0.0, "p": 1.0, "ci90": (0.0, 0.0), "n": len(j), "identical": True}
    idx = _stationary_idx(len(j), n, block, seed)
    ds = _sr_rows(c[idx]) - _sr_rows(b[idx])
    p = float((np.sum(ds - d >= d) + 1) / (n + 1))
    lo, hi = float(d - np.percentile(ds - d, 95)), float(d - np.percentile(ds - d, 5))
    return {"dsr": float(d), "p": p, "ci90": (lo, hi), "n": len(j)}


def excess(port, rf):
    return port["ret"] - rf.reindex(port.index)


def move_test(R, states, sid, rf, half, first_day=None, s17_size=None, context=None):
    """Baseline vs baseline + the move of `sid` alone (or, for S12, all `context` risk moves with and without S12)."""
    a, b = pd.Period(half[0], "M"), pd.Period(half[1], "M")
    base_ids = list(context or [])
    with_ids = base_ids + [sid]
    pb = run_portfolio(R, states, base_ids, first_day, s17_size=s17_size)
    pc = run_portfolio(R, states, with_ids, first_day, s17_size=s17_size)
    eb, ec = excess(pb, rf), excess(pc, rf)
    sel = lambda s: s[(s.index >= a) & (s.index <= b)]
    return paired_sr_test(sel(eb), sel(ec))


NOT_APPLICABLE = "not applicable (no move selected)"


def oos_reading(lo, hi, identical=False):
    """Reading of a dSR interval on 2011-2026 (2.12 item 6). identical=True (the portfolio IS the baseline: zero
    selected, or no move ever on) -> 'not applicable' (2.17 G8), never 'shown not to work'."""
    if identical:
        return NOT_APPLICABLE
    if lo != lo:
        return "no interval"
    if lo > 0:
        return "shown"
    if hi < 0.05:
        return "shown not to work"
    return "undecided"


def oos_from_test(test, selected):
    """2.12 item 6 reading of a paired test result dict; zero selected -> not applicable (G8)."""
    if not selected or test.get("identical"):
        return NOT_APPLICABLE
    return oos_reading(test["ci90"][0], test["ci90"][1])


def port_stats(port, rf):
    """Printed figures of 2.13 for one portfolio series (DataFrame of run_portfolio) on its months."""
    r = port["ret"].dropna()
    if not len(r):
        return {}
    ex = r - rf.reindex(r.index)
    lv = (1 + r).cumprod()
    return {"months": int(len(r)), "annual_return": float(lv.iloc[-1] ** (12.0 / len(r)) - 1),
            "volatility": float(r.std(ddof=1) * np.sqrt(12)), "sharpe": sharpe(ex.dropna()),
            "worst_fall": float((lv / lv.cummax().clip(lower=1.0) - 1).min()), "worst_month": float(r.min()),
            "share_move_on": float((port["n_on"].reindex(r.index) > 0).mean()),
            "investable_share": float(port["investable"].reindex(r.index).mean()),
            "k0_legs_months": int((port["k0_legs"].reindex(r.index) > 0).sum())}


def select(design_labels, move_p, counted_design):
    """2.12 item 4: qualifies = >= 5 counted design episodes, label not 'shown not to work', Holm p < 0.05 within the
    family of situations with >= 5 counted design episodes. -> (selected ids, Holm-adjusted p)."""
    from .engine import holm
    fam = {k: p for k, p in move_p.items() if counted_design.get(k, 0) >= SP.MIN_EPISODES}
    adj = holm(fam)
    sel = sorted(k for k, p in adj.items() if p < 0.05 and design_labels.get(k) != "shown not to work")
    return sel, adj
