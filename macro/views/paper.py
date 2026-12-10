"""Views paper portfolio (MONITOR_PROTOCOL.md 3.8; a described line, never a test). Level A only.

Start from the 60/40 baseline of 2.13 (US 60%, T10 40%). Tilt of item i = 10 points x m_i (E1's mean, 3.5). A holding
cannot go below zero: minus tilts are first clipped at the baseline holding (so minus tilts on DM, EM, T20, CASH, HY,
GOLD, CMD are clipped to zero, S9); then the plus tilts and the minus tilts are scaled to the same total (the smaller
of the two). An item without a return in a month cannot be held: its tilt is 0 that month (build choice, BUILD_NOTE).

Timing, first-day returns and era costs as 2.13 through the existing portfolio code: run_portfolio of
macro.monitor.situations.portfolio is called with its target-weight function swapped for the views weights (the
accounting, the one-trading-day-late formula, drift, costs and the doubled cost of gold and commodities are its own).
Printed against the baseline: return, volatility, Sharpe, worst fall and the paired Sharpe test of 2.13."""
import contextlib

import numpy as np
import pandas as pd

from . import registry as VR
from ..monitor.situations import portfolio as P

# view item -> menu key of the portfolio code (2.13 names; HY is not a 2.13 menu asset and has no first-day return)
KEY = {"US": "us_stocks", "DM": "non_us", "EM": "em", "T10": "tsy_7_10", "T20": "tsy_20", "CASH": "tbills",
       "GOLD": "gold", "CMD": "commod", "HY": "hy"}


def target_weights(m, available):
    """m: dict item -> E1 mean (NaN / missing = 0); available: set of items with a return that month.
    -> weights dict (menu keys)."""
    base = {i: VR.PAPER_BASE.get(i, 0.0) for i in VR.LEVEL_A}
    d = {}
    for i in VR.LEVEL_A:
        x = m.get(i, 0.0)
        x = 0.0 if (x is None or x != x or i not in available) else VR.PAPER_TILT * x
        if x < 0:
            x = max(x, -base[i])                       # a holding cannot go below zero
        d[i] = x
    pos = sum(v for v in d.values() if v > 0)
    neg = -sum(v for v in d.values() if v < 0)
    tot = min(pos, neg)
    w = dict(base)
    if tot > 0:
        for i, v in d.items():
            w[i] += v * (tot / pos) if v > 0 else v * (tot / neg) if v < 0 else 0.0
    return {KEY[i]: v for i, v in w.items() if abs(v) > 1e-15}


@contextlib.contextmanager
def _weights_from(table):
    """run_portfolio starts from spec.BASELINE (us_stocks 0.60, tsy_7_10 0.40) = the views baseline; only its target-weight
    function is swapped."""
    assert P.SP.BASELINE == {KEY["US"]: VR.PAPER_BASE["US"], KEY["T10"]: VR.PAPER_BASE["T10"]}
    old_tw = P.target_weights
    P.target_weights = lambda states, ids, t, s17_size=None: (dict(table.get(t, {KEY["US"]: 0.6, KEY["T10"]: 0.4})), 1)
    try:
        yield
    finally:
        P.target_weights = old_tw


def weights_table(m_frame, returns):
    """m_frame: DataFrame (months x level-A items) of E1's mean (NaN = no stance). returns: scoring series. A weight is
    set at month-end t from m(t); the item must have a return in month t + 1 to be held."""
    out = {}
    idx = m_frame.index
    for t in idx:
        nxt = t + 1
        av = {i for i in VR.LEVEL_A if nxt in returns.index and returns.at[nxt, i] == returns.at[nxt, i]}
        out[t] = target_weights({i: m_frame.at[t, i] for i in VR.LEVEL_A}, av)
    return out


def run(m_frame, returns, first_day=None, lag="k1", cost_mult=1.0, fund_start=None):
    """-> (views portfolio DataFrame, baseline DataFrame) from run_portfolio (rows = months)."""
    R = pd.DataFrame({KEY[i]: returns[i] for i in VR.LEVEL_A})
    table = weights_table(m_frame, returns)
    with _weights_from(table):
        pv = P.run_portfolio(R, {}, ["views"], first_day=first_day, cost_mult=cost_mult, lag=lag, fund_start=fund_start)
    base = {t: {KEY["US"]: 0.6, KEY["T10"]: 0.4} for t in m_frame.index}
    with _weights_from(base):
        pb = P.run_portfolio(R, {}, ["base"], first_day=first_day, cost_mult=cost_mult, lag=lag, fund_start=fund_start)
    return pv, pb


def report(pv, pb, rf, halves):
    """Return, volatility, Sharpe, worst fall and the paired Sharpe test (2.13) per half: {half: {...}}."""
    out = {}
    for name, (a, b) in halves.items():
        a, b = pd.Period(a, "M"), pd.Period(b, "M")
        cut = lambda x: x[(x.index >= a) & (x.index <= b)]
        v, bb = cut(pv), cut(pb)
        out[name] = {"views": P.port_stats(v, rf), "baseline": P.port_stats(bb, rf),
                     "paired": P.paired_sr_test(P.excess(bb, rf).dropna(), P.excess(v, rf).dropna())}
    return out
