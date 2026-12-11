"""The views dashboard's data (MONITOR_PROTOCOL.md part 3, 3.11 step 5; 3.7, 3.8, 3.10).

Adds to the stances JSON of runner --step site everything the pages show, so that no number on a page is typed:
- the replay's results, copied from docs/research/monitor/views_2026-12/replay.json (the ONE logged replay, T08). No
  score, interval, p-value, label, forecast cell or paper-portfolio figure is recomputed here; the replay is never
  re-run.
- the plain-words sentence of every sub-rule branch (what a view "sees" when that branch is on), the menu's item names;
- the readings behind the dials at the stance month (board readings as stored; no new reading);
- dark sources (a sub-rule or level read before but not at the stance month: 3.10, CHECK_VIEWS_CODE S6);
- the 3.10 consequence sentences that apply, written from the replay's labels and flags;
- the stances of B1, B2 (6- and 12-month) and E2 at every month (3.5, registered definitions; stances only: nothing is
  scored) for the live record (3.9) and the page;
- for the time machine: per start month and item, the item's later 6- and 12-month total return and the level's median
  (plain description from the pinned series by the definitions of 3.6; nothing is scored or tested);
- the views paper portfolio's holdings at the stance month (3.8 weights from E1's mean; holdings only, no return).
"""
import hashlib
import json
import math
import os

import numpy as np
import pandas as pd

from . import VERSION, forecast as FC, registry as VR, stance as ST

ITEM_NAMES = {"US": "US stocks", "DM": "Stocks in other rich countries", "EM": "Emerging-market stocks",
              "T10": "7-10 year Treasuries", "T20": "20+ year Treasuries", "CASH": "T-bills (cash)",
              "HY": "High-yield bonds", "GOLD": "Gold", "CMD": "Commodities",
              "TECH": "Technology", "FIN": "Financials", "ENE": "Energy", "HLTH": "Health care",
              "DISC": "Consumer discretionary", "STAP": "Consumer staples", "IND": "Industrials", "MAT": "Materials",
              "UTIL": "Utilities", "RE": "Real estate", "COMM": "Communication services", "SMALL": "Small companies"}
ITEM_SHORT = {"US": "US", "DM": "Intl", "EM": "EM", "T10": "7-10y", "T20": "20y+", "CASH": "Cash", "HY": "High yld",
              "GOLD": "Gold", "CMD": "Cmdty", "TECH": "Tech", "FIN": "Fin", "ENE": "Energy", "HLTH": "Health",
              "DISC": "Discr", "STAP": "Staples", "IND": "Indus", "MAT": "Mater", "UTIL": "Utils", "RE": "Real est",
              "COMM": "Comm", "SMALL": "Small"}
LEVEL_NAMES = {"A": "Asset classes", "B": "Inside US stocks"}
LEVEL_LOWER = {"A": "asset classes", "B": "inside US stocks"}
MEMBER_NAMES = {"E1": "All views, equal weight (the headline lean)", "E2": "Views weighted by their record so far",
                "B1": "Standing ranking (reads nothing of the present)", "B2": "Regression machine on the board's groups"}
KIND_WORDS = {"view": "view", "E1": "combination", "E2": "combination", "B1": "baseline", "B2": "baseline"}

# What a view "sees" when a branch of a sub-rule is on (plain words of the 3.4 rule cells; definitions, not results).
PLAIN = {
    "V01.growth": {"improving": "Growth is improving against six months ago.",
                   "deteriorating": "Growth is getting worse against six months ago."},
    "V01.inflation": {"rising": "Inflation is speeding up.", "falling": "Inflation is slowing down."},
    "V02.phase": {"reflation": "Growth is getting worse and inflation is slowing: the clock's reflation phase.",
                  "recovery": "Growth is improving and inflation is slowing: the clock's recovery phase.",
                  "overheat": "Growth is improving and inflation is speeding up: the clock's overheat phase.",
                  "stagflation": "Growth is getting worse and inflation is speeding up: the clock's stagflation phase."},
    "V03.phase": {"early": "Growth is weak but improving: early in the cycle.",
                  "mid": "Growth is strong and improving: the middle of the cycle.",
                  "late": "Growth is strong but getting worse: late in the cycle.",
                  "recession": "Growth is weak and getting worse: recession phase."},
    "V04.R1": {"on": "Squeeze: oil and the dollar are up on the year while the Fed has raised rates (now or within the "
                     "past year)."},
    "V04.R2": {"on": "The Fed has been tightening into warning signs: an inverted curve, widening credit spreads or "
                     "slowing money (now or within the past year)."},
    "V04.R3": {"on": "The Fed has been cutting while credit is calm and stocks are above their 10-month average (now or "
                     "within the past year)."},
    "V04.R4": {"on": "Core inflation is above 5% and the Fed funds rate is below it."},
    "V05a.baa": {"high": "Corporate bond spreads are wide: in the top third of their history.",
                 "low": "Corporate bond spreads are tight: in the bottom third of their history."},
    "V05b.baa_speed": {"high": "Corporate bond spreads are widening fast.",
                       "low": "Corporate bond spreads are narrowing fast."},
    "V06.curve": {"inverted": "The yield curve is inverted, or was within the past year.",
                  "steep": "The yield curve is among the steepest third of its history."},
    "V07.cape": {"high": "Stocks are expensive against ten years of earnings: in the top fifth of their history.",
                 "low": "Stocks are cheap against ten years of earnings: in the bottom fifth of their history."},
    "V08b.rank": {"ranked": "Sectors are ranked on their last six months: the three strongest are favoured and the "
                            "three weakest avoided."},
    "V09.oil": {"tight": "Oil is up on the year and the nearest contract costs more than the next: supply is tight.",
                "loose": "Oil is down on the year and the nearest contract costs less than the next: supply is ample."},
    "V09.copper": {"low": "Copper is strong: its yearly change is in the top third of its history.",
                   "high": "Copper is weak: its yearly change is in the bottom third of its history."},
    "V10.dollar": {"high": "The dollar has risen a lot over the year: the top third of its history.",
                   "low": "The dollar has fallen over the year: the bottom third of its history."},
    "V11.money": {"easy": "Money is growing fast and the Fed funds rate is close to its two-year low.",
                  "tight": "Money is growing slowly and the Fed funds rate is well above its two-year low."},
    "V12.aaii": {"high": "Individual investors are unusually hopeful: the top third of the survey's history.",
                 "low": "Individual investors are unusually gloomy: the bottom third of the survey's history."},
    "V13.ey_gap": {"high": "Stocks look dear against bonds: earnings yield low against the 10-year yield.",
                   "low": "Stocks look cheap against bonds: earnings yield high against the 10-year yield."},
    "V13.realyield": {"high": "Real 10-year yields are high: the top third of their history.",
                      "low": "Real 10-year yields are low: the bottom third of their history."},
    "V13.baa": {"high": "Corporate bond spreads are wide: the top third of their history.",
                "low": "Corporate bond spreads are tight: the bottom third of their history."},
    "V14.R1": {"on": "Real 10-year yields are below zero: bond holders are not paid to hold."},
    "V14.R2": {"on": "The 10-year yield has jumped in a year while stocks have not yet fallen much (now or within the "
                     "past year)."},
}

# The readings behind the dials (board indicator ids; plain words of each reading's direction).
READ_IDS = ("curve", "cpi_speed", "core_cpi", "fed_gate", "baa", "baa_speed", "cape", "ey_gap", "dollar_12m",
            "oil_12m", "oil_curve", "aaii", "realyield", "m2", "copper_12m", "trend", "y10_12m")
READ_GROUPS = ("growth", "inflation", "rates", "credit", "valuation", "fuel", "global", "flows")


def _clean(x):
    """JSON-safe: NaN / inf -> None, numpy scalars -> Python."""
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return None if (math.isnan(v) or math.isinf(v)) else v
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def plain_words():
    """{sub-rule id: {branch: sentence}} for every sub-rule of every view (V08a and V15 written from their items)."""
    out = {}
    for v in VR.VIEWS:
        for s in v["subrules"]:
            sid = s["id"]
            if sid in PLAIN:
                out[sid] = dict(PLAIN[sid])
            elif s["kind"] == "v08a_item":
                it = sid.split(".", 1)[1]
                out[sid] = {"above": "%s: above its average of the last 10 month-ends." % ITEM_NAMES[it],
                            "below": "%s: below its average of the last 10 month-ends." % ITEM_NAMES[it]}
            elif s["kind"] == "situation":
                out[sid] = {"on": "Situation on: %s." % situation_names().get(sid.split(".", 1)[1], sid)}
            missing = set(s["branches"]) - set(out.get(sid, {}))
            if missing:
                raise ValueError("no plain words for %s branches %s" % (sid, sorted(missing)))
    return out


SUB_NAMES = {"V07.cape": "the valuation rule", "V09.oil": "the oil-curve rule", "V09.copper": "the copper rule",
             "V13.ey_gap": "the earnings-yield gap rule", "V13.realyield": "the real-yield rule",
             "V13.baa": "the credit-spread rule"}


def subrule_name(sid):
    if sid in SUB_NAMES:
        return SUB_NAMES[sid]
    v, rest = sid.split(".", 1)
    if v == "V15":
        return "situation %s, %s" % (rest, situation_names().get(rest, rest))
    return "rule %s" % rest


def situation_names():
    from ..monitor.situations import spec as SP
    return {k: v["name"] for k, v in SP.load().items()}


# ================================================================== replay -> scoreboard
SCORE_KEYS = ("kind", "score_all", "score_first", "score_second", "score_live", "ci90", "label", "label_words",
              "placebo_p", "p_ahead", "p_behind", "eligible", "clean_months_12", "clean_score", "clean_ci90",
              "clean_p_holm", "clean_label", "clean_faber_score", "edge6_all", "edge12_all")


def scoreboard(replay):
    """{level: [row]}: every member's replay figures exactly as replay.json holds them (rounded only for size)."""
    out = {}
    for L, lv in replay["levels"].items():
        rows = []
        for mid, r in lv["members"].items():
            row = {k: r.get(k) for k in SCORE_KEYS if k in r}
            row["id"] = mid
            row["name"] = VR.BY_ID[mid]["name"] if mid in VR.BY_ID else MEMBER_NAMES.get(mid, mid)
            row["source"] = VR.BY_ID[mid]["source"] if mid in VR.BY_ID else None
            row["date"] = VR.BY_ID[mid]["date"] if mid in VR.BY_ID else None
            row["what"] = KIND_WORDS.get(r["kind"], r["kind"])
            row["describe"] = {s: {h: r.get("describe_" + s, {}).get(h) for h in ("6", "12")}
                               for s in ("all", "first", "second", "live")}
            row["eligibility"] = r.get("eligibility")
            rows.append(row)
        out[L] = rows
    return _clean(out)


def headline(replay):
    """The one sentence above the scoreboard, written from the labels (3.7, 3.10). -> (sentence, facts)."""
    ahead, behind, held, tried = [], [], [], {}
    for L, lv in replay["levels"].items():
        tried[L] = sum(1 for r in lv["members"].values() if r["kind"] == "view")
        for mid, r in lv["members"].items():
            if r.get("label") == "ahead of chance (replay)":
                ahead.append((mid, L))
            if r.get("label") == "behind chance (replay)":
                behind.append((mid, L))
            if r.get("clean_label") == "held up after it was published":
                held.append((mid, L))
    facts = {"ahead": ahead, "behind": behind, "held_up": held, "views_tried": tried}
    if not ahead and not held:
        s = ("No view has been shown to be right more often than chance once the number of views tried is allowed "
             "for.")
    else:
        s = ("%d of the views read 'ahead of chance' on the replay, written in 2026 with the history known; none of "
             "them is a promise." % len(ahead + held))
    return s, facts


def flags_text(replay, census_dark, has_paper):
    """The 3.10 consequence rows that apply, in plain words (from the replay's labels and flags)."""
    out = ["Names used below: E1 = the combined lean (all views, equal weight); E2 = views weighted by their record so "
           "far; B1 = the standing ranking (reads nothing of the present); B2 = the regression machine on the board's "
           "groups."]
    labels = {(m, L): r.get("label") for L, lv in replay["levels"].items() for m, r in lv["members"].items()
              if r["kind"] == "view"}
    if labels and all(x in ("undecided", "too few calls") for x in labels.values()):
        out.append("Every view reads undecided (or too few calls): history cannot tell whether any of them is right "
                   "more often than a standing stance. The page still shows every view's present stance and the "
                   "combined lean.")
    few = sorted("%s (%s)" % (m, LEVEL_LOWER[L]) for (m, L), x in labels.items() if x == "too few calls")
    if few:
        out.append("Too few calls to be labelled: %s. Shown with its record; it stays in the combined lean." %
                   ", ".join(few))
    for L, lv in replay["levels"].items():
        e1 = lv["members"].get("E1", {})
        if e1.get("label") == "behind chance (replay)":
            out.append("The combined lean (%s) is behind chance on the replay, written in 2026 with the history known; "
                       "it stays the headline until the first live review." % LEVEL_LOWER[L])
        f = lv.get("flags", {})
        for k in ("e2_text", "b2_text", "b1_text"):
            if f.get(k):
                out.append("%s: %s." % (LEVEL_NAMES[L], f[k]))
        for mid, r in lv["members"].items():
            if r.get("placebo_note"):
                out.append("%s (%s): ahead of chance with a placebo p of %s: the item choice may not matter." % (
                    mid, LEVEL_LOWER[L], r.get("placebo_p")))
    clean = sorted("%s (%s): %s" % (m, LEVEL_LOWER[L], r["clean_label"]) for L, lv in replay["levels"].items()
                   for m, r in lv["members"].items() if r.get("clean_label") in ("did not hold up",
                                                                              "undecided after publication"))
    if clean:
        out.append("After publication: %s. Shown beside the replay label; the combined lean keeps equal weights." %
                   "; ".join(clean))
    few_c = {}
    for L, lv in replay["levels"].items():
        for m, r in lv["members"].items():
            if r.get("clean_label") == "too few clean months":
                few_c.setdefault(m, []).append(LEVEL_LOWER[L])
    if few_c:
        out.append("Too few clean months to judge after publication: %s. Shown with their records; they stay in the "
                   "combined lean." % ", ".join("%s (%s)" % (m, " and ".join(ls)) for m, ls in sorted(few_c.items())))
    if has_paper:
        out.append("The views paper portfolio is a paper line beside the monitor portfolio; the monitor portfolio stays "
                   "the 60/40 baseline.")
    for d in census_dark:
        if d.get("level"):
            out.append("%s: no stance: source stopped since %s; left out of the combined lean while dark." % (
                d["view"], d["since"]))
    subs = [d for d in census_dark if d.get("subrule") and not any(x.get("level") and x["view"] == d["view"]
                                                                    for x in census_dark)]
    if subs:
        out.append("Part of a view dark (its other rules still read): %s." % "; ".join(
            "%s %s: source stopped since %s" % (d["view"], subrule_name(d["subrule"]), d["since"]) for d in subs))
    return out


# ================================================================== state at the stance month
def dark_sources(months, res):
    """Sub-rules and levels read at some month but not at the last month (CENSUS section 9 logic)."""
    out = []
    for v in VR.VIEW_IDS:
        for sid, path in res[v]["subrules"].items():
            rd = np.asarray([x is not None for x in path])
            if rd.any() and not rd[-1]:
                k = len(rd) - 1 - rd[::-1].argmax()
                out.append({"view": v, "subrule": sid, "last_read": str(months[k]), "since": str(months[k + 1])})
        for L, x in res[v]["levels"].items():
            if x["has"].any() and not x["has"][-1]:
                k = len(x["has"]) - 1 - x["has"][::-1].argmax()
                out.append({"view": v, "level": L, "last_read": str(months[k]), "since": str(months[k + 1])})
    return out


def _third(s):
    return None if s is None else ("bottom third" if s <= 33 else "top third" if s >= 67 else "middle third")


def readings_now(b, k=None):
    """The readings behind the dials at month index k of b.months (default the last): board scores S, values val,
    group scores G, FF; every number as the board stores it. -> dict."""
    R = b.R
    months = b.months
    k = len(months) - 1 if k is None else k
    t = months[k]
    pos = R.pos[t]
    ind = {}
    for x in READ_IDS:
        s, v = R.S_(x, pos), R.val(x, pos)
        last = None
        if s is None:
            col = R.S[x].values[:pos + 1]
            ok = np.where(~np.isnan(col))[0]
            last = str(R.months[ok[-1]]) if len(ok) else None
        ind[x] = {"score": s, "value": v, "third": _third(s), "last_scored": last}
    grp = {g: R.G_(g, pos) for g in READ_GROUPS}
    ff, ff12, ff3 = R.ff(pos), R.ff(pos - 12), R.ff(pos - 3)
    out = _clean({"month": str(t), "dials": {kk: b.dials[kk][k] for kk in ("growth_level", "growth_dir", "infl_dir")},
                  "indicators": ind, "groups": grp,
                  "fed": {"ff": ff, "ff_12m_ago": ff12, "ff_3m_ago": ff3,
                          "change_12m": None if ff is None or ff12 is None else round(ff - ff12, 4)}})
    out["lines"] = reading_lines(out)
    return out


MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December")


def mlong(m):
    return "%s %s" % (MONTHS[int(m[5:7]) - 1], m[:4]) if m else ""


def _sg(x, d=2, unit=""):
    return ("+" if x > 0 else "\u2212" if x < 0 else "") + ("%.*f" % (d, abs(x))) + unit


def reading_lines(rd):
    """The dials in plain words, every number taken from `rd` (readings_now). -> [{key, title, text, group}]."""
    I, G, F, D = rd["indicators"], rd["groups"], rd["fed"], rd["dials"]
    v = lambda x: I[x]["value"]
    sc = lambda x: I[x]["score"]
    out = []

    def add(key, title, text, group):
        out.append({"key": key, "title": title, "text": text, "group": group})

    gl = {"strong": "strong", "weak": "weak"}.get(D["growth_level"], "unread")
    gd = {"improving": "improving", "deteriorating": "getting worse"}.get(D["growth_dir"], "unread")
    add("growth", "Growth", "Growth is %s and %s. The economy group ranks %s of 100 against its own past (higher means "
        "weaker)." % (gl, gd, "%d" % G["growth"] if G["growth"] is not None else "unread"), "growth")
    idw = {"rising": "speeding up", "falling": "slowing"}.get(D["infl_dir"], "unread")
    t = "Inflation is %s." % idw
    if v("cpi_speed") is not None:
        t += " Yearly consumer-price inflation is %s points against six months earlier." % _sg(v("cpi_speed"))
    if v("core_cpi") is not None:
        t += " Core prices are up %s%% on a year earlier." % ("%.1f" % v("core_cpi"))
    add("inflation", "Inflation", t, "inflation")
    if F["ff"] is not None:
        ch = F["change_12m"]
        cw = "unchanged from a year earlier" if ch == 0 else ("%s points from a year earlier" % _sg(ch))
        t = "The Fed funds rate is %.2f%%, %s" % (F["ff"], cw)
        if v("fed_gate") is not None:
            t += ", and %.2f points above its lowest level of the past two years" % v("fed_gate")
        add("fed", "The Fed", t + ".", "rates")
    if v("baa") is not None:
        wd = {"bottom third": "tight", "top third": "wide", "middle third": "in the middle of their range"}[I["baa"]["third"]]
        t = "Corporate bond spreads are %.2f points over Treasuries: %s (rank %d of 100 in their own past)." % (
            v("baa"), wd, sc("baa"))
        if v("baa_speed") is not None:
            t += " Over six months they moved %s points." % _sg(v("baa_speed"))
        add("credit", "Credit spreads", t, "credit")
    if v("curve") is not None:
        add("curve", "The yield curve", "The 10-year yield is %.2f points %s the 3-month bill rate: the curve is %s." % (
            abs(v("curve")), "above" if v("curve") >= 0 else "below", "upward sloping" if v("curve") >= 0 else
            "inverted"), "growth")
    t = ""
    if sc("cape") is None and I["cape"]["last_scored"]:
        t = "Price against ten years of earnings has not been read since %s: its source stopped." % mlong(I["cape"]["last_scored"])
    elif sc("cape") is not None:
        t = "Price against ten years of earnings ranks %d of 100 in its own past." % sc("cape")
    if G["valuation"] is not None:
        t += " The valuation group ranks %d of 100 (higher means dearer)." % G["valuation"]
    add("valuation", "Valuation", t.strip(), "valuation")
    if v("dollar_12m") is not None:
        add("dollar", "The dollar", "The dollar is %s on the year, in the %s of its history." % (
            _sg(v("dollar_12m"), 1, "%"), I["dollar_12m"]["third"]), "global")
    if v("oil_12m") is not None:
        t = "Oil is %s on the year, in the %s of its history." % (_sg(v("oil_12m"), 1, "%"), I["oil_12m"]["third"])
        if sc("oil_curve") is None and I["oil_curve"]["last_scored"]:
            t += " The oil futures curve has not been read since %s." % mlong(I["oil_curve"]["last_scored"])
        add("oil", "Oil", t, "fuel")
    t = ""
    if G["flows"] is not None:
        t = "The positioning and flows group ranks %d of 100 (higher means more crowded)." % G["flows"]
    if v("aaii") is not None:
        t += " Individual investors' mood (bulls minus bears) is %s points, in the %s of the survey's history." % (
            _sg(v("aaii"), 1), I["aaii"]["third"])
    add("crowding", "Crowding", t.strip(), "flows")
    return out



# ================================================================== baselines and E2 (stances only)
def extra_stances(b, log=print):
    """B1 and B2 (6- and 12-month) and E2 stances on b.months, per level, by the registered definitions (3.5,
    3.12 items 8-10), exactly as runner.step_replay forms them. Stances only: no score is computed. -> {level:
    {member: DataFrame (months x items, NaN = no stance)}}."""
    from . import score as SC                      # the stance functions only (b1_stance, b2_stance, asof_scores)
    rets = b.series.returns
    out = {}
    for L in ("A", "B"):
        mem = {}
        U = {h: SC.outcome(rets, L, h)[0].reindex(b.months).values for h in VR.HORIZONS}
        views = [v for v in VR.VIEW_IDS if L in b.res[v]["levels"]]
        w = {v: SC.asof_scores(U[6], U[12], ST.stance_frame(b.res[v]["levels"][L], b.months, L).values, b.months)
             for v in views}
        has = {v: b.res[v]["levels"][L]["has"] for v in views}
        stc = {v: b.res[v]["levels"][L]["stance"] for v in views}
        e2s, _ = SC.combine_weighted(stc, has, w, b.e1[L]["stance"])
        mem["E2"] = pd.DataFrame(np.where(b.e1[L]["has"][:, None], e2s, np.nan).astype(float), index=b.months,
                                 columns=VR.LEVELS[L])
        for h in VR.HORIZONS:
            mem["B1_%dm" % h] = SC.b1_stance(rets, L, h, b.months)
            mem["B2_%dm" % h] = SC.b2_stance(rets, b.R.G, L, h, b.months)
        out[L] = mem
    return out


def _stance_rows(df):
    return [None if np.isnan(r).all() else [int(x) if x == x else None for x in r] for r in df.values]


# ================================================================== time machine: what the items did next
def forward(b):
    """{level: {'6': {'R': {item: [...]}, 'M': [...]}, '12': ...}} on b.months: the item's total return from month-end t
    to t + h (full window, 3.12 item 7) and the level median M (at least 5 / 6 items). Description only."""
    from .score import outcome
    rets = b.series.returns
    out = {}
    for L in ("A", "B"):
        out[L] = {}
        for h in VR.HORIZONS:
            _, R, M = outcome(rets, L, h)
            R, M = R.reindex(b.months), M.reindex(b.months)
            rd = lambda a: [None if x != x else round(float(x), 4) for x in a]
            out[L][str(h)] = {"R": {it: rd(R[it].values) for it in VR.LEVELS[L]}, "M": rd(M.values)}
    return out


# ================================================================== paper portfolio holdings now
def paper_now(b, k=None):
    """3.8 weights set at the stance month from E1's mean (paper.target_weights; items with a return in the stance
    month count as available, since the next month's return is not known yet). Holdings only."""
    from . import paper as PA
    k = len(b.months) - 1 if k is None else k
    t = b.months[k]
    m = {it: b.e1["A"]["m"][k][j] for j, it in enumerate(VR.LEVEL_A)}
    rets = b.series.returns
    av = {i for i in VR.LEVEL_A if t in rets.index and rets.at[t, i] == rets.at[t, i]}
    w = PA.target_weights(m, av)
    inv = {v: k2 for k2, v in PA.KEY.items()}
    return _clean({"month": str(t), "views": {inv[k2]: round(v, 6) for k2, v in w.items()},
                   "baseline": dict(VR.PAPER_BASE), "available": sorted(av)})


def tilt_stats(b):
    """How far the paper portfolio's weights move from the baseline (3.8; weights only, no return): per month the
    one-way tilt (sum of the plus deviations from 60/40, in weight points); mean over all months (and over months with a
    tilt), and the largest."""
    from . import paper as PA
    m = pd.DataFrame(b.e1["A"]["m"], index=b.months, columns=VR.LEVEL_A)
    tab = PA.weights_table(m, b.series.returns)
    base = {PA.KEY[k]: v for k, v in VR.PAPER_BASE.items()}
    one = []
    for t, w in tab.items():
        keys = sorted(set(w) | set(base))            # a fixed order: the sum does not depend on the hash seed
        one.append(100.0 * sum(max(0.0, w.get(k, 0.0) - base.get(k, 0.0)) for k in keys))
    one = np.asarray(one)
    on = one > 1e-9
    return {"months": int(len(one)), "months_on": int(on.sum()), "mean_points": float(one.mean()),
            "mean_points_on": float(one[on].mean()) if on.any() else 0.0, "max_points": float(one.max())}


PART2_PORTFOLIO = os.path.join("docs", "research", "monitor", "results_2026-12", "portfolio.md")


def part2_baseline(repo):
    """The monitor portfolio's 60/40 baseline in 1975-2010 (part 2, T06) as printed in its result file."""
    import ast
    p = os.path.join(repo, PART2_PORTFOLIO)
    for ln in open(p):
        if ln.startswith("design k = 1 (decisive) costs x1: baseline "):
            d = ast.literal_eval(ln.split("baseline ", 1)[1].split(" | monitor", 1)[0])
            return {"source": PART2_PORTFOLIO, "sha256": sha256(p), "sharpe": d["sharpe"], "months": d["months"],
                    "period": ["1975-01", "2010-12"]}
    raise SystemExit("part 2 baseline line not found in %s" % p)


# ================================================================== assemble
def enrich(js, b, replay_path, log=print):
    """Add the dashboard parts to the stances JSON `js` (runner.step_site) in place."""
    replay = json.load(open(replay_path))
    if replay.get("version") != VERSION:
        raise SystemExit("replay.json version %s is not %s" % (replay.get("version"), VERSION))
    sb = scoreboard(replay)
    by = {(r["id"], L): r for L, rows in sb.items() for r in rows}
    for v in js["views"]:
        v["score"] = {L: {k: by[(v["id"], L)].get(k) for k in ("score_all", "score_first", "score_second", "ci90")}
                      for L in v["levels"] if (v["id"], L) in by}
        v["label"] = {L: by[(v["id"], L)].get("label") for L in v["levels"] if (v["id"], L) in by}
        v["clean_label"] = {L: by[(v["id"], L)].get("clean_label") for L in v["levels"] if (v["id"], L) in by}
    dark = dark_sources(b.months, b.res)
    hl, facts = headline(replay)
    ext = extra_stances(b, log=log)
    js.update({
        "mode": "stances+scores",
        "note": "Stances as the board knew them at each month-end (MONITOR_PROTOCOL.md part 3). Scores, labels, the "
                "forecast table and the paper portfolio's record are copied from the one logged replay (T08, "
                "replay.json); nothing here re-scores a view.",
        "replay": {"path": os.path.relpath(replay_path, os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))), "sha256": sha256(replay_path), "head": (replay.get("preflight") or {}).get(
            "head"), "axis": {L: lv["axis"] for L, lv in replay["levels"].items()}, "notes": replay.get("notes")},
        "scoreboard": sb, "headline": {"text": hl, "facts": _clean(facts)},
        "flags": flags_text(replay, dark, bool(replay.get("paper"))),
        "level_flags": {L: lv.get("flags") for L, lv in replay["levels"].items()},
        "family_sizes": {L: {k: lv[k] for k in lv if k.startswith("family_size")} for L, lv in replay["levels"].items()},
        "forecast": {"month": str(b.months[-1]), "replay_month": None,
                     "levels": _clean({L: lv["forecast_now"] for L, lv in replay["levels"].items()}),
                     "min_cases": FC.MIN_CASES},
        "paper": {"record": _clean(replay.get("paper")), "now": paper_now(b), "tilts": tilt_stats(b),
                  "part2_baseline": part2_baseline(os.path.dirname(os.path.dirname(os.path.dirname(
                      os.path.abspath(__file__))))),
                  "halves": {"first": ["1975-02", VR.FIRST_HALF_END], "second": [VR.SECOND_START, None]}},
        "dark": dark, "sub_names": {d["subrule"]: subrule_name(d["subrule"]) for d in dark if d.get("subrule")},
        "plain": plain_words(), "item_names": ITEM_NAMES, "item_short": ITEM_SHORT, "level_names": LEVEL_NAMES,
        "member_names": MEMBER_NAMES, "readings": readings_now(b),
        "extra": {L: {m: _stance_rows(df) for m, df in mem.items()} for L, mem in ext.items()},
        "fwd": forward(b), "situation_names": situation_names(),
        "e_cut": VR.E_CUT})
    # the forecast table of the replay is E1's at the replay's last stance month; it must be the stance month here
    fc_now = {L: {it: x["6"]["stance_now"] for it, x in lv.items()} for L, lv in js["forecast"]["levels"].items()}
    k = len(b.months) - 1
    for L in ("A", "B"):
        e1 = {it: int(b.e1[L]["stance"][k][j]) for j, it in enumerate(VR.LEVELS[L])}
        if fc_now[L] != e1:
            raise SystemExit("the replay's forecast table is for another E1 stance than the stance month's (%s): "
                             "rebuild from the live step" % L)
    js["forecast"]["replay_month"] = str(b.months[-1])
    return js
