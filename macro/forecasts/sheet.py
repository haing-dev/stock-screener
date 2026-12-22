"""The data sheet (4.4): one per cycle, the same for the six analysts and the scenario run. Built from the stores with
every observation dated after o removed BEFORE any computation (Data(cut=o)); monthly values only for months that
count at o (4.6 item 1). sheet.json = canonical JSON (keys sorted, UTF-8); sheet.md is made from it by a fixed
template; fingerprint = sha256 of sheet.json."""
import datetime as dt
import hashlib
import json
import math

import numpy as np

from . import cal as C
from . import resolve as RS
from .data import MONTHLY_LAG, counting_months, month_end, mstr

SHEET_VERSION = "sheet-1.1.0"                 # 1.1.0: 'today: no reading' (4.20 item 1); void events and refused series left out
CFTC_LINE = "not held in any store (shown as not held; the positioning part is logged text)"   # 4.20 item 7
TILE_LAG = {"CPI": 15, "UNRATE": 7}          # tiles reading these monthly series follow 4.6 item 1 on the sheet


def r6(x):
    """Numbers as written by the script: 6 significant digits; None for missing."""
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    if math.isnan(x) or math.isinf(x):
        return None
    if x == 0:
        return 0.0
    return float(round(x, max(0, 5 - int(math.floor(math.log10(abs(x)))))))


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def fingerprint(sheet):
    return hashlib.sha256(canonical(sheet).encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ board block
def tile_lag(ind):
    src = ind.get("src", "")
    if "CPI" in src:
        return TILE_LAG["CPI"]
    if "UNRATE" in src:
        return TILE_LAG["UNRATE"]
    return None


def board_block(res, o, indicators, groups):
    """Tiles of class A or B scored at o (class C and L left out), each with its latest reading whose data month counts
    at o (tiles reading CPI / UNRATE follow 4.6 item 1; others the board's own rule), and the 12 group scores taken
    from the tiles as shown. res = macro.monitor.board.compute(raw, cut=o) (or the same shapes)."""
    V, D, S = res["values"], res["dates"], res["scores"]
    n = len(V.index)
    tiles = []
    for i in indicators:
        if i["cls"] not in ("A", "B"):
            continue
        k = i["id"]
        if k not in V.columns:
            continue
        lag = tile_lag(i)
        got = None
        for j in range(n - 1, max(-1, n - 15), -1):
            v, s, dm = V[k].iloc[j], S[k].iloc[j], D[k].iloc[j]
            if any(x is None or (isinstance(x, float) and math.isnan(x)) for x in (v, s, dm)):
                continue
            if lag is not None and month_end(int(_ord(dm))) + dt.timedelta(days=lag) > o:
                continue
            got = (j, v, s, dm)
            break
        if got is None:
            continue
        j, v, s, dm = got
        sc = int(round(float(s)))
        dmo = int(_ord(dm))
        tiles.append({"id": k, "name": i["name"], "what": i["what"], "value": r6(v), "unit": i.get("unit", ""),
                      "score": sc, "fifth": min(5, 1 + sc // 20), "data_month": mstr(dmo),
                      "age": int(_ord(V.index[-1]) - dmo), "group": i["group"], "cls": i["cls"]})
    gs = {}
    for g in groups:
        sc = [t["score"] for t in tiles if t["group"] == g and t["id"] != "calendar"]
        gs[g] = int(round(sum(sc) / len(sc))) if len(sc) >= 2 else None
    return {"tiles": tiles, "group_scores": gs}


def _ord(x):
    """Period or float ordinal (pandas Period ordinal = months since 1970-01) -> our month ordinal (year*12+m-1)."""
    if hasattr(x, "year") and hasattr(x, "month"):
        return x.year * 12 + x.month - 1
    return int(x) + 1970 * 12


# ------------------------------------------------------------------ series block
def _is_rate(kind):
    k = kind.lower()
    return "yield" in k or "rate" in k


def _val_before(rows, d):
    """Latest observation dated on or before d (no age limit on the sheet): (date, value) or None."""
    best = None
    for x in rows:
        if x[0] <= d:
            best = x
        else:
            break
    return best


def series_block(ctx, events):
    o = ctx.days[-1]
    out = {}
    for name, s in sorted(events["series"].items()):
        row = {"kind": s["kind"], "frequency": s["frequency"]}
        if s["frequency"] == "monthly":
            mv = ctx.mo(name)
            lag = MONTHLY_LAG.get(name, 0)
            pts = {"now": o}
            for k in (20, 63, 252):
                pts[str(k)] = ctx.cal.plus(o, -k) if ctx.n > k else None
            got = {}
            for key, d in pts.items():
                if d is None:
                    continue
                m = int(counting_months(mv, [C.to_int(d)], lag)[0])
                if m >= 0 and m in mv:
                    got[key] = (mstr(m), mv[m])
            if "now" not in got:
                out[name] = dict(row, status="no month counts at o")
                continue
            row.update({"last": r6(got["now"][1]), "last_month": got["now"][0]})
            for k in ("20", "63", "252"):
                if k in got:
                    row["value_%s" % k] = r6(got[k][1])
                    row["month_%s" % k] = got[k][0]
                    row["change_%s" % k] = r6(got["now"][1] - got[k][1]) if _is_rate(s["kind"]) else \
                        r6(100 * (got["now"][1] / got[k][1] - 1)) if got[k][1] else None
            out[name] = row
            continue
        rows = ctx.data.rows(name)
        last = _val_before(rows, o)
        if last is None:
            out[name] = dict(row, status="no observation on or before o")
            continue
        row.update({"last": r6(last[1]), "last_date": last[0].isoformat(),
                    "change_unit": "points" if _is_rate(s["kind"]) else "percent"})
        for k in (20, 63, 252):
            if ctx.n <= k:
                continue
            p = _val_before(rows, ctx.cal.plus(o, -k))
            if p is None:
                continue
            row["value_%d" % k] = r6(p[1])
            row["change_%d" % k] = r6(last[1] - p[1]) if _is_rate(s["kind"]) else r6(100 * (last[1] / p[1] - 1))
        if ctx.n > 252:
            w = ctx.al(name)[ctx.n - 253:ctx.n]
            if not np.isnan(w).all():
                row["high_252"], row["low_252"] = r6(np.nanmax(w)), r6(np.nanmin(w))
        if ("price" in s["kind"] or "total-return" in s["kind"]) and ctx.n > 64:
            w = ctx.al(name)[ctx.n - 64:ctx.n]
            if not np.isnan(w).any():
                row["realised_vol_63_annual_pct"] = r6(100 * np.std(np.diff(np.log(w)), ddof=1) * math.sqrt(252))
        out[name] = row
    return out


# ------------------------------------------------------------------ event block
def _due(o, hl, F):
    """Due date shown on the sheet: weekdays counted, holidays ignored ('about')."""
    if hl in ("4", "13", "52"):
        return C.weekday_plus(o, {"4": 20, "13": 63, "52": 252}[hl]).isoformat()
    key = {"to X": "X", "X to X+5": "X5", "to J": "J", "J to XM+1": "XM1"}.get(hl)
    if key:
        return C.to_date(int(F[key][0])).isoformat()
    if hl == "month M+3":
        return C.to_date(int(F["end"][0])).isoformat()
    return None


def event_extras(ctx, ev, F):
    """Event-specific quantities named in sheet_shows (beyond the series block)."""
    eid, n, o = ev["id"], ctx.n - 1, ctx.days[-1]
    I = np.array([n])
    x = {}
    if eid == "C1_POLICY_LOWER":
        fm = ctx.mo("FEDFUNDS")
        m = int(counting_months(fm, [C.to_int(o)], 0)[0])
        x["FEDFUNDS_last_monthly_average"] = {"month": mstr(m), "value": r6(fm.get(m))} if m >= 0 else None
        x["FEDTARGET_now"] = r6(ctx.at("FEDTARGET", I)[0])
    if eid == "C1_NETLIQ_UP":
        N = RS._netliq(ctx, np.array([n, n - 63, n - 252]))
        x.update({"N_now": r6(N[0]), "N_change_63": r6(N[0] - N[1]), "N_change_252": r6(N[0] - N[2])})
    if eid == "C1_LEADERS_DOWN":
        x["count_at_o_reported_not_scored"] = r6(RS._leaders_count(ctx, I)[0])
        for nm in RS.LEADERS:
            w = ctx.at(nm, np.arange(n - 251, n + 1))
            x["%s_pct_below_252_high" % nm] = None if np.isnan(w).all() or np.isnan(w[-1]) else \
                r6(100 * (1 - w[-1] / np.nanmax(w)))
    if eid in ("C1_CORE_CPI_UP", "C2_CORE_CPI_GE3"):
        mv = ctx.mo("CPILFENS")
        m0 = int(F["m0"][0])
        x["q_m0"] = {"month": mstr(m0), "value": r6(RS._q(mv, m0))}
        x["m_h"] = {hl: mstr(int(F["mh_" + hl][0])) for hl in F["asked"]}
    if eid == "C5_JOBLESS_GAP":
        mv = ctx.mo("UNRATE_FR")
        m0 = int(F["m0"][0])
        x["g_m0"] = {"month": mstr(m0), "value": r6(RS._g(mv, m0))}
        x["m_h"] = {hl: mstr(int(F["mh_" + hl][0])) for hl in F["asked"]}
        x["sahm_tile"] = "see the board block (tile sahm)"
    if eid == "C2_STOCK_BOND_CORR_W":
        x.update({"weekly_corr_13w": r6(RS._weekly_corr(ctx, n - 63, n)), "weekly_corr_52w": r6(RS._weekly_corr(ctx, n - 252, n))})
    if eid == "C3_STOCK_BOND_CORR_D":
        for k in (20, 63, 252):
            x["daily_corr_%d" % k] = r6(RS._corr(RS._daily_returns(ctx, "SPY", n - k, n), RS._daily_returns(ctx, "IEF", n - k, n)))
    if eid == "C2_SPX_DOWN4":
        g = ctx.at("GSPC", np.array([n, n - 252]))
        x["GSPC_12m_change_pct"] = r6(100 * (g[0] / g[1] - 1))
        gm = ctx.mo("GS10")
        m = int(counting_months(gm, [C.to_int(o)], 0)[0])
        x["ten_x_12m_change_GS10_pct"] = r6(10 * (gm[m] - gm[m - 12])) if m >= 0 and m - 12 in gm else None
    if eid == "C2_US_ALL_FALL":
        for nm in ("DGS10", "DTWEXBGS", "GSPC"):
            a = ctx.at(nm, np.array([n, n - 63]))
            x["%s_change_63" % nm] = r6(a[0] - a[1]) if nm == "DGS10" else r6(100 * (a[0] / a[1] - 1))
    if eid == "C3_VIX_ABOVE25":
        w = ctx.al("VIXCLS")[max(0, n - 252):n + 1]
        x.update({"VIX_now": r6(ctx.at("VIXCLS", I)[0]), "VIX_252_high": r6(np.nanmax(w)), "VIX_252_low": r6(np.nanmin(w))})
    if eid == "C3_MOVE_EXTENDS":
        k = int(F["mk"][0])
        x["chosen"] = None if k < 0 else {"market": RS.MOVE_MARKETS[k], "r": r6(F["r"][0]), "s": r6(F["s"][0]), "z": r6(F["z"][0])}
    if eid in ("C4_FALL3_IN_4W", "C4_FALL10_IN_13W"):
        for k in ((20, 63) if eid == "C4_FALL3_IN_4W" else (63, 252)):
            x["largest_fall_pct_last_%d" % k] = r6(100 * RS._max_fall(ctx.at("GSPC", np.arange(n - k, n + 1))))
    if eid == "C4_WIDER_4W":
        r = np.diff(np.log(ctx.at("GSPC", np.arange(n - 252, n + 1))))
        x.update({"sd_last_20_daily_log": r6(np.std(r[-20:], ddof=1)), "sd_last_252_daily_log": r6(np.std(r, ddof=1)),
                  "card_baseline_printed_beside": 0.5})
    if eid in ("C4_UP_TO_EXPIRY", "C4_DOWN_AFTER_EXPIRY"):
        X = C.to_date(int(F["X"][0]))
        x.update({"X": X.isoformat(), "X_plus_5": C.to_date(int(F["X5"][0])).isoformat(),
                  "weekdays_to_X": sum(1 for k in range(1, (X - o).days + 1) if (o + dt.timedelta(days=k)).weekday() < 5),
                  "X_quarterly": X.month in (3, 6, 9, 12)})
    if eid in ("C4_SEASON_TO_JAN15", "C4_SEASON_FALL5"):
        x.update({"J": C.to_date(int(F["J"][0])).isoformat(), "XM_plus_1": C.to_date(int(F["XM1"][0])).isoformat()})
    if eid == "C4_ROTATION_REVERSES" and F["top"][0] is not None:
        tr = lambda k: r6(100 * RS._tr(ctx, RS.ROTATION[k], np.array([n - 126]), I)[0])   # noqa: E731
        x["top5_6m_tr_pct"] = {RS.ROTATION[k]: tr(k) for k in F["top"][0]}
        x["bottom5_6m_tr_pct"] = {RS.ROTATION[k]: tr(k) for k in F["bottom"][0]}
    if eid == "C4_STOCKS_BONDS_FALL":
        for nm in ("SPY", "TLT"):
            for k in (63, 252):
                x["%s_tr_%d_pct" % (nm, k)] = r6(100 * RS._tr(ctx, nm, np.array([n - k]), I)[0])
    if eid == "C4_CURVE_M3_STEEPER":
        g10, g2 = ctx.mo("GS10"), ctx.mo("GS2")
        m = int(counting_months(g10, [C.to_int(o)], 0)[0])
        x["GS10_minus_GS2_last_published"] = {"month": mstr(m), "value": r6(g10[m] - g2[m])} if m in g10 and m in g2 else None
        x["M"] = mstr(int(F["M"][0]))
    if eid in RS.TREND_GOES_ON:
        a = ctx.at(RS.TREND_GOES_ON[eid], np.array([n, n - 63]))
        x["change_63_pct"] = r6(100 * (a[0] / a[1] - 1))
        if eid == "C5_WTI_TREND_GOES_ON":
            x["CFTC_net_speculative_length"] = CFTC_LINE
    return x


def build(ctx, events, events_sha, rates_by_event, frozen, board, header):
    """-> sheet dict. rates_by_event: {eid: {hl: rates}}; frozen: {eid: F at o}; board: board_block() or None."""
    o = ctx.days[-1]
    evb = []
    cal_block = {}
    for ev in events["events"]:
        F = frozen[ev["id"]]
        asked = [hl for hl in F["asked"] if bool(F["asked"][hl][0])]
        if not asked:
            continue
        hs = []
        for hl in asked:
            r = rates_by_event[ev["id"]][hl]
            hs.append({"h": hl, "due_about": _due(o, hl, F), "usual_rate": r6(r["usual_rate"]), "usual_n": r["usual_n"],
                       "trend_rate": r6(r["trend_rate"]), "trend_n": r["trend_n"],
                       "today": "up" if r["trend_sign"] == 1 else "down" if r["trend_sign"] == -1 else "no reading",
                       "trend_rate_fell_back": r["fell_back"], "trend_note": r.get("trend_note", ""),
                       "no_baseline": r["no_baseline"]})
        evb.append({"id": ev["id"], "sentence": ev["sentence"], "shows": ev["sheet_shows"],
                    "quantities": event_extras(ctx, ev, F), "horizons": hs})
        if ev["id"] == "C4_UP_TO_EXPIRY":
            X = C.to_date(int(F["X"][0]))
            cal_block.update({"X": X.isoformat(), "X_quarterly": X.month in (3, 6, 9, 12)})
        if ev["id"] == "C4_SEASON_TO_JAN15":
            cal_block.update({"J": C.to_date(int(F["J"][0])).isoformat(),
                              "XM_plus_1": C.to_date(int(F["XM1"][0])).isoformat()})
        if ev["id"] == "C1_CORE_CPI_UP":
            cal_block["CPI_months"] = {"m_0": mstr(int(F["m0"][0])), **{"m_h_" + hl: mstr(int(F["mh_" + hl][0]))
                                                                        for hl in F["asked"]}}
        if ev["id"] == "C5_JOBLESS_GAP":
            cal_block["jobs_months"] = {"m_0": mstr(int(F["m0"][0])), **{"m_h_" + hl: mstr(int(F["mh_" + hl][0]))
                                                                         for hl in F["asked"]}}
    h = dict(header)
    h.update({"origin": o.isoformat(), "sheet_version": SHEET_VERSION, "events_sha256": events_sha})
    return {"header": h, "board": board, "series": series_block(ctx, events), "events": evb, "calendar": cal_block}


def to_md(sheet):
    """Fixed template: the same JSON always gives the same text."""
    L = []
    h = sheet["header"]
    L.append("DATA SHEET (cycle %s, origin %s, close of trading in New York)" % (h.get("cycle"), h["origin"]))
    L.append("sheet %s; events sha256 %s; stores %s; board %s" % (h["sheet_version"], h["events_sha256"],
                                                                   canonical(h.get("stores", {})), h.get("board_version")))
    L.append("")
    L.append("1. BOARD (tiles of class A or B, reading as known at the origin; score 0-100, fifth 1-5)")
    b = sheet.get("board") or {"tiles": [], "group_scores": {}}
    for t in b["tiles"]:
        L.append("- %s | %s | %s | value %s %s | score %s (fifth %s) | data month %s, age %s | group %s" % (
            t["id"], t["name"], t["what"], t["value"], t["unit"], t["score"], t["fifth"], t["data_month"], t["age"],
            t["group"]))
    L.append("Group scores: " + "; ".join("%s %s" % (k, v) for k, v in sorted(b["group_scores"].items())))
    L.append("")
    L.append("2. SERIES (last value on or before the origin; values and changes 20, 63, 252 NYSE days before)")
    for k, s in sorted(sheet["series"].items()):
        L.append("- %s: %s" % (k, "; ".join("%s=%s" % (a, s[a]) for a in sorted(s))))
    L.append("")
    L.append("3. EVENTS (quantities; per horizon: due date about, usual rate, rate after a move like today's)")
    for e in sheet["events"]:
        L.append("- %s: %s" % (e["id"], e["sentence"]))
        L.append("  shows: %s" % canonical(e["quantities"]))
        for hz in e["horizons"]:
            L.append("  h=%s due about %s | usual rate %s (n %s) | trend rate %s (n %s, today %s)%s%s" % (
                hz["h"], hz["due_about"], hz["usual_rate"], hz["usual_n"], hz["trend_rate"], hz["trend_n"],
                hz["today"], (" | " + (hz.get("trend_note") or "trend rate fell back to usual"))
                if hz["trend_rate_fell_back"] else "",
                " | no baseline" if hz["no_baseline"] else ""))
    L.append("")
    L.append("4. CALENDAR: " + canonical(sheet["calendar"]))
    return "\n".join(L) + "\n"
