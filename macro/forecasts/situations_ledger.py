"""Situation ledger (2.16 as built by 4.10): every Saturday, board scores (class A, B, C; never L), the state of every
situation in both versions at the board's last complete month-end, odds (H + 5u) / (E + 5) for the main claim and the
other cells, the behaving-as-expected state of situations that are ON, and the monitor portfolio's weights. Rows are
appended once per Saturday-to-Friday week. Inputs are passed in (scores on the full grid, target return series), so the
tests can run it on invented data; the workflow builds them as the views step does (macro.views.inputs.full_grid and
the situations runner's inputs-only targets.csv)."""
import datetime as dt
import math

import numpy as np
import pandas as pd

from ..monitor.situations import engine as EN, spec as SP

REPLAY_LAST = pd.Period("2026-11", "M")          # 4.10 item 3: live switch-on = later than the replay's last month
SIT_IDS = ["S%02d" % k for k in range(1, 15)]   # S15, S16 dropped (2.14); S17 per industry (below)
BAE_DAILY = {"spx": "SPY", "hy": "HYG", "tsy_long": "TLT", "cons_disc": "XLY", "tech": "XLK", "em": "EEM",
             "oil": "DCOILWTICO", "gold": "GLD", "small": "IWM", "banks": "KBE", "energy": "XLE", "dollar": "DTWEXBGS",
             "tsy_7_10": "IEF"}


def week_of(d):
    """The Saturday on or before d (a Saturday-to-Friday week)."""
    return d - dt.timedelta(days=(d.weekday() - 5) % 7)


def board_rows(week, board_now, board_sha):
    rows = []
    for t in board_now["tiles"]:
        if t["cls"] not in ("A", "B", "C"):                # class L never written (4.10 item 2)
            continue
        rows.append({"week": week.isoformat(), "board_sha256": board_sha, "tile": t["id"], "class": t["cls"],
                     "value": t.get("value"), "score": t.get("score"), "fifth": t.get("fifth"),
                     "data_month": t.get("data_month")})
    return rows


def _odds(path, first, tg, h, last):
    """H hits among E counted episodes with complete windows (all months whose windows ended by `last`), u the as-of
    usual rate over the same span. -> (H, E, u, odds)."""
    half = (str(path.index[0]), str(last))
    eps = EN.counted(EN.episodes(path, first), h)
    eh, _info = EN.episode_hits(eps, tg, half)
    u, _n = EN.usual_rate(path, tg, half)
    E_, H = len(eh), int(sum(x[1] for x in eh))
    if u != u:
        return H, E_, None, None
    return H, E_, u, (H + 5 * u) / (E_ + 5)


def behaving(item, daily, switch_on_month, origin, tb3ms=None):
    """4.10 item 7: cumulative (relative) log move from the switch-on month-end close to the latest close on or before
    the origin, in units of sd = sd of the daily (relative) log return over the 756 NYSE days before the switch-on
    month-end x sqrt(NYSE days since). -> (state, move_in_sd) or (None, None)."""
    series, bench, exp = item
    x = daily.get(BAE_DAILY.get(series, ""))
    if x is None:
        return None, None
    end = switch_on_month.to_timestamp(how="end").normalize()
    lx = np.log(x.dropna())
    if bench:
        b = daily.get(BAE_DAILY.get(bench, ""))
        if b is None:
            return None, None
        lr = (lx.diff() - np.log(b.dropna()).diff()).dropna()
    else:
        lr = lx.diff().dropna()
    lr = lr[lr.index <= pd.Timestamp(origin)]
    before, after = lr[lr.index <= end].iloc[-756:], lr[lr.index > end]
    if len(before) < 756 or not len(after):
        return None, None
    sd = float(before.std(ddof=1)) * math.sqrt(len(after))
    mv = float(after.sum())
    z = mv / sd if sd > 0 else 0.0
    sgn = 1 if exp == "up" else -1
    st = "responding" if sgn * z >= 1 else "going the wrong way" if sgn * z <= -1 else "not yet"
    return st, round(z, 4)


def build(week, scores, targets, board_month, board_sha, ledger_rows, daily, origin, sits=None):
    """-> (situations rows, other-cell rows, portfolio rows). scores: full-grid scores (Period index); targets: return
    series frame (columns = target keys); ledger_rows: existing situations_ledger rows (for the switch-on week rule)."""
    S = sits or SP.load()
    last = pd.Period(board_month, "M")
    sc = scores[scores.index <= last]
    rows, other = [], []
    seen_on = {(r["situation"], r["version"], r["switch_on"]) for r in ledger_rows if r.get("switch_on")}
    for sid in SIT_IDS:
        sit = S[sid]
        tk, d, h = sit["main"]
        tg = EN.Target(targets[tk], h, d) if tk in targets else None
        for v in ("with", "without"):
            path, first = EN.state_path(sc, SP.version_legs(sit, v))
            st = path.get(last, np.nan)
            state = "grey" if st != st else ("on" if st == 1 else "off")
            eps = EN.counted(EN.episodes(path, first), h)
            cur = eps[-1] if eps and eps[-1]["off"] is None and state == "on" else None
            sw = cur["on"] if cur else None
            live_sw = sw is not None and sw > REPLAY_LAST
            counted_ = bool(cur and cur.get("counted"))
            H = E_ = u = odds = None
            if tg is not None:
                H, E_, u, odds = _odds(path, first, tg, h, last)
            scored = (v == sit["deciding"] and live_sw and counted_ and sw == last and
                      (sid, v, str(sw)) not in seen_on)
            beh, bz = (None, None)
            if state == "on" and sw is not None:
                beh, bz = behaving(SP.BAE_FIRST[sid], daily, sw, origin)
            rows.append({"week": week.isoformat(), "board_month": str(last), "board_sha256": board_sha,
                         "situation": sid, "version": v, "industry": "", "state": state,
                         "switch_on": str(sw) if sw is not None else "", "counted": counted_ if sw is not None else "",
                         "main_target": tk, "horizon_months": h, "H": H, "E": E_, "u": u, "odds": odds,
                         "scored": "y" if scored else "n", "behaving": beh, "behaving_move_sd": bz})
            if v == sit["deciding"]:
                for (k2, d2) in sorted(set(sit["other"]) | {(tk, d)}):
                    if k2 not in targets:
                        continue
                    for h2 in SP.HORIZONS:
                        if (k2, d2, h2) == (tk, d, h):
                            continue
                        H2, E2, u2, o2 = _odds(path, first, EN.Target(targets[k2], h2, d2), h2, last)
                        other.append({"week": week.isoformat(), "situation": sid, "target": "%s %s" % (k2, d2),
                                      "horizon_months": h2, "H": H2, "E": E2, "u": u2, "odds": o2})
    rows.append({"week": week.isoformat(), "board_month": str(last), "board_sha256": board_sha, "situation": "S17",
                 "version": "with", "industry": "", "state": "not computed", "switch_on": "", "counted": "",
                 "main_target": "industry", "horizon_months": 12, "scored": "n",
                 "behaving": "live source (2.15, SEC company facts) not built; no S17 odds scored"})
    port = [{"week": week.isoformat(), "moves_active": "no move active", "weight_us_stocks": 0.6,
             "weight_tsy_7_10": 0.4, "note": "2.17 T05b: selected set none; 60/40 baseline"}]
    return rows, other, port


def append_week(led, week, srows, orows, prows, brows):
    """Once per Saturday-to-Friday week: nothing is appended if the week is already in the situations ledger."""
    if any(r["week"] == week.isoformat() for r in led.rows("situations_ledger.csv")):
        return 0
    n = led.append("situations_ledger.csv", srows)
    led.append("situations_odds_other.csv", orows)
    led.append("monitor_portfolio_ledger.csv", prows)
    if not any(r["week"] == week.isoformat() for r in led.rows("board_ledger.csv")):
        led.append("board_ledger.csv", brows)
    return n


def legs_now(scores, month, sits=None):
    """Deciding-version leg scores at the month: {sid: (state, [leg scores])}."""
    S = sits or SP.load()
    last = pd.Period(month, "M")
    sc = scores[scores.index <= last]
    out = {}
    for sid in SIT_IDS:
        sit = S[sid]
        legs = SP.version_legs(sit, sit["deciding"])
        path, _f = EN.state_path(sc, legs)
        st = path.get(last, np.nan)
        ls = [EN.leg_score(sc, l).get(last, np.nan) for l in legs]
        out[sid] = ("grey" if st != st else "on" if st == 1 else "off", [None if x != x else float(x) for x in ls])
    return out


def close_and_near(scores, month, sits=None):
    """4.11 item 3 (3)/(6): 'close' = OFF with every leg scored and at least 55 (W15); near changes = for ON situations
    the leg nearest to 55, for close ones the legs still below 65."""
    close, near = set(), []
    S = sits or SP.load()
    for sid, (st, ls) in legs_now(scores, month, S).items():
        if st == "off" and ls and all(x is not None and x >= SP.OFF for x in ls):
            close.add(sid)
            near.append({"name": S[sid]["name"], "change": "on", "threshold": "%g" % SP.ON,
                         "detail": "legs below %g: %d of %d" % (SP.ON, sum(x < SP.ON for x in ls), len(ls))})
        elif st == "on":
            near.append({"name": S[sid]["name"], "change": "off", "threshold": "%g" % SP.OFF,
                         "detail": "lowest leg %.0f" % min(x for x in ls if x is not None)})
    return close, near
