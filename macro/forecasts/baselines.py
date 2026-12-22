"""Baselines as known at o (4.7). Past origins of an event and horizon = every NYSE day s from the later of 1990-01-02
and the first day its inputs exist, whose window had ended by o, at which the outcome (and the trend reading) can be
computed from the store as truncated at o (the Ctx passed in IS the store cut at o). Card 4's seasonal events: only s
from 1 October to 14 January (their 'asked' rule). Outcomes come from resolve.outcome: the same code as live
resolution. Both rates are clipped to [0.02, 0.98] only where a Brier score is computed (score.py), not here."""
import datetime as dt

import numpy as np

from . import cal as C
from . import resolve as RS

START = dt.date(1990, 1, 2)
MIN_U = 1260
MIN_T = 500


def past(ctx, ev):
    """-> {hl: dict(I, y, sign)} for every horizon of the event: the past origins and their outcomes and readings."""
    I = np.array([i for i, d in enumerate(ctx.days) if d >= START], dtype=np.int64)
    out = {}
    if not len(I):
        return {str(h): {"I": I, "y": np.array([]), "sign": np.array([])} for h in ev["horizons"]}
    F = RS.freeze(ctx, ev, I)
    last = ctx.ci[-1]
    for hl in [str(h) for h in ev["horizons"]]:
        e = RS.end_days(ctx, ev, hl, I, F)
        el = F["asked"][hl] & (e >= 0) & (e <= last)
        if not el.any():
            out[hl] = {"I": I[:0], "y": np.array([]), "sign": np.array([])}
            continue
        sub = {k: (v[el] if isinstance(v, np.ndarray) and len(v) == len(I) else
                   ([x for x, m in zip(v, el) if m] if isinstance(v, list) else v)) for k, v in F.items() if k != "asked"}
        sub["asked"] = {k: v[el] for k, v in F["asked"].items()}
        y = RS.outcome(ctx, ev, hl, I[el], sub)
        s = sub["trend_sign"]
        ok = ~np.isnan(y) & ~np.isnan(s)
        out[hl] = {"I": I[el][ok], "y": y[ok], "sign": s[ok]}
    return out


NO_READING = "none"
NOTE_NO_READING = "trend rate fell back: no reading at o"
NOTE_FEW = "trend rate fell back: fewer than %d past origins in today's group" % MIN_T


def rates(ctx, ev, today_sign, pst=None):
    """-> {hl: {usual_rate, usual_n, trend_rate, trend_n, trend_sign, fell_back, trend_note, no_baseline}}.
    4.7 as clarified by 4.20 item 1 (check M1, option A): if today's trend reading cannot be computed at o (a value it
    reads is missing by the value rule), today's sign is 'none', t = u, and the row is logged 'trend rate fell back: no
    reading at o'. With a reading, fewer than MIN_T past origins in today's group also give t = u."""
    pst = pst if pst is not None else past(ctx, ev)
    res = {}
    no_reading = bool(today_sign is None or np.isnan(today_sign))
    for hl, x in pst.items():
        n = len(x["y"])
        u = float(np.mean(x["y"])) if n else None
        sg = NO_READING if no_reading else int(today_sign)
        if not no_reading and n:
            m = x["sign"] == sg
            tn = int(m.sum())
            t = float(np.mean(x["y"][m])) if tn else None
        else:
            tn, t = 0, None
        fell = bool(no_reading or tn < MIN_T)
        note = NOTE_NO_READING if no_reading else (NOTE_FEW if fell else "")
        res[hl] = {"usual_rate": u, "usual_n": n, "trend_sign": sg, "trend_rate": u if fell else t,
                   "trend_n": tn, "fell_back": fell, "trend_note": note, "no_baseline": n < MIN_U}
    return res


def joint_share(comps):
    """As-of share of past origins at which every component (event id, required 0/1) happened at 52 weeks, over the
    origins common to all components (scenario box, printed only). comps: [(pst_of_event, want)]."""
    common = None
    maps = []
    for p, want in comps:
        x = p.get("52")
        if x is None:
            return None, 0
        mp = dict(zip(x["I"].tolist(), x["y"].tolist()))
        maps.append((mp, want))
        common = set(mp) if common is None else common & set(mp)
    if not common:
        return None, 0
    hits = sum(1 for i in common if all(mp[i] == w for mp, w in maps))
    return hits / len(common), len(common)
