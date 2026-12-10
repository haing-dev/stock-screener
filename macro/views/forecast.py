"""'What happened after leans like today's' (MONITOR_PROTOCOL.md 3.8; a described line, never a test).

For each item and horizon: among past start months s (from 1975-01) whose windows have ended (s + h <= now) and in which
E1's stance on the item was the same as now: the number of months, the median return, the middle half (25th to 75th
percentile) and the share ahead of T-bills (level A) or of US stocks (level B) over the same window; beside it the same
for all such months. Fewer than 24 months: "too few cases". Only windows with a full return for the item (and for the
yardstick) count. Run only in the logged replay / dashboard step, never in the census."""
import numpy as np
import pandas as pd

from . import registry as VR
from .score import windows

MIN_CASES = 24


def _cell(x, y):
    ok = ~np.isnan(x) & ~np.isnan(y)
    x, y = x[ok], y[ok]
    if len(x) < MIN_CASES:
        return {"months": int(len(x)), "note": "too few cases"}
    return {"months": int(len(x)), "median": float(np.median(x)), "p25": float(np.percentile(x, 25)),
            "p75": float(np.percentile(x, 75)), "share_ahead": float(np.mean(x > y))}


def table(e1_stance, returns, L, now):
    """e1_stance: DataFrame (months x level items) of E1's stance (NaN = no stance); now: Period (the stance month).
    -> {item: {h: {'same': cell, 'all': cell, 'stance_now': int}}}."""
    now = pd.Period(now, "M")
    bench = "CASH" if L == "A" else "US"
    out = {}
    for h in VR.HORIZONS:
        W = windows(returns, h)
        ok = [p for p in e1_stance.index if p >= pd.Period(VR.SCORE_START, "M") and p.ordinal + h <= now.ordinal]
        Wb = W[bench].reindex(ok).values
        for it in VR.LEVELS[L]:
            cur = e1_stance.at[now, it] if now in e1_stance.index else np.nan
            x = W[it].reindex(ok).values
            st = e1_stance[it].reindex(ok).values
            same = (st == cur) if cur == cur else np.zeros(len(ok), bool)
            out.setdefault(it, {})[h] = {"stance_now": None if cur != cur else int(cur),
                                         "same": _cell(np.where(same, x, np.nan), Wb), "all": _cell(x, Wb)}
    return out
