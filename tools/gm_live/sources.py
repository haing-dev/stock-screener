"""Data entry D5: a month counts as verified only when every daily source it reads has passed it (gm/CHANGES.md, first
entry "data: D5, ...", registered 2026-12-12 in 004a471 as corrected by the referee, REFEREE_D5_DAILY_SOURCES.md,
BEFORE this code). Paper research only. gm/ is not edited: this module reads the engine's own tables and readers.

  series_list()            item 1: the daily series the engine reads, listed by code from gm/panel.py and gm/daily.py
                           (17 Fed H.10, DGS2/5/10/30, DFII10 and T10YIE, ten central-bank series as gm.daily.cb_daily
                           reads them, 16 EIA files, 30 Yahoo daily files, stooq files when they exist), each with its
                           markets (item 5: a fixed superset from the tables)
  check_scope(sl)          the counts registered in item 1; a table that grows or shrinks stops the run
  evaluate(sl, days, today, months)   items 2-4: per series and live month COMPLETE / EARLY (STALE) / dead / revived
  line_reasons(res, ev)    item 6: the reason text per (month, line) for the lines D5 holds
  health_flags(ev, ...)    item 7 (early_source) and item 4 (dead_source)
  report_lines(ev, ...)    item 9: the D5 table and old beside new
Used by tools/gm_live/record.py only with --d5 (which requires --store).
"""
import os
import re

import pandas as pd

VERSION = "gm_sources-1.0.4"   # 1.0.4: running count 14, the count in force (referee REFEREE_RISK2_LIVE.md Q4, M9); 1.0.3: item 6 list of engine lines + "risk2" (risk2 entry item 9; not counted); 1.0.2: gate-FAIL wording lists rows held earlier (recheck R1); 1.0.1: check S1
REASON_OPEN = "daily source not complete for "           # item 6 (c): fixed opening of the reason, then the month
RUNNING_COUNT = 14                                       # item 13: printed by every report written with --d5;
#   the count in force, not the one at D5's registration (12): +1 risk2 entry (13), +1 D6 registration (14);
#   referee REFEREE_RISK2_LIVE.md M9: moves to 15 with the D6 switch-on
STALE_DAYS = 14                                          # item 3
DEAD_LAST = pd.Timestamp("2024-04-05")                   # item 4: the 16 EIA files' registered last observation
REG_COUNTS = {"fed": 17, "treasury": 4, "real": 2, "cb": 10, "eia": 16, "yahoo": 30}   # item 1 (a)-(e)
ENGINE_LINES = ("book", "base", "trend", "carry", "econ", "value", "risk", "risk2")   # item 6 (b); risk2: risk2 entry item 9
CARD_LINES = ("c2r1", "c3r2", "c4r1", "c4r5")
CARD_POS = {"c2r1": "card 2 R1", "c3r2": "card 3 R2", "c4r1": "card 4 R1", "c4r5": "card 4 R5"}
GROUP_TEXT = {"fed": "the Fed's daily exchange rates", "treasury": "the Fed's daily US Treasury yields",
              "real": "the Fed's daily US real yield and breakeven inflation", "cb": "central banks' daily bond yields",
              "eia": "the US energy agency's daily futures prices", "yahoo": "Yahoo's daily index and futures prices",
              "stooq": "stooq's daily prices",
              "boe": "the Bank of England's daily OIS (SONIA swap) rates (data entry D6)"}   # D6 item 9 (f): only with --d6
GROUP_ORDER = ("fed", "treasury", "real", "cb", "yahoo", "eia", "stooq", "boe")
COUNTRY = {"DE": "Germany", "JP": "Japan", "GB": "UK", "CA": "Canada", "AU": "Australia", "US": "US"}
# item 1 (c): the files gm.daily.cb_daily reads for each country (Japan's and Australia's two files together)
CB_FILES = {"DE": lambda n: ("cb_de_%dy.csv" % n,), "JP": lambda n: ("cb_jp_jgb_all.csv", "cb_jp_jgb_recent.csv"),
            "GB": lambda n: ("cb_gb_yields.csv",), "CA": lambda n: ("cb_ca_yields.csv",),
            "AU": lambda n: ("cb_au_f2_hist.xls", "cb_au_f2.csv")}
DGS = {2: "DGS2", 5: "DGS5", 10: "DGS10", 30: "DGS30"}   # gm.daily.build's US bond series


def _san(sym):
    return re.sub(r"[^A-Za-z0-9]", "_", sym)


class Series:
    def __init__(self, name, group, files, markets, label, read, dead=None):
        self.name, self.group, self.files, self.label, self.read, self.dead = name, group, tuple(files), label, read, dead
        self.markets = tuple(sorted(set(markets)))

    def __repr__(self):
        return "Series(%s)" % self.name


# =====================================================================================================================
# item 1 and item 5: the series and their markets
# =====================================================================================================================
def _fx_markets(P, cur):
    """Fed currency c -> the currency market of c (gm.panel.FXM) and every stock market quoted in c (gm.panel.EQUITY)."""
    out = [k for k, v in P.FXM.items() if v[0] == cur]
    out += [k for k, v in P.EQUITY.items() if v[2] == cur]
    return out


def _bond_markets(P, cc, n):
    """The BONDS market (cc, 10) for n = 10 and the SHORT market (cc, n); for the US the BONDS market of maturity n."""
    out = [k for k, v in P.BONDS.items() if v[0] == cc and v[2] == n and n == 10]
    out += [k for k, v in P.SHORT.items() if tuple(v) == (cc, n)]
    return out


def _eia_reader(DL, P, fname):
    def read():
        p = os.path.join(P.RD, fname)
        if not os.path.exists(p):
            return pd.DatetimeIndex([])
        x = pd.read_excel(p, sheet_name="Data 1", header=2)          # as gm/daily.py build and gm/panel.py eia_curve
        x.columns = ["date", "value"]
        v = pd.Series(pd.to_numeric(x["value"], errors="coerce").values, index=pd.to_datetime(x["date"], errors="coerce"))
        v = v[v.index.notna()].dropna()
        return pd.DatetimeIndex(v.index).normalize().unique().sort_values()
    return read


def _stooq_reader(P, fname):
    def read():
        p = os.path.join(P.RD, fname)
        if not os.path.exists(p):
            return pd.DatetimeIndex([])
        x = pd.read_csv(p).rename(columns={"Date": "date", "Close": "value"})
        if "value" not in x or "date" not in x:
            return pd.DatetimeIndex([])
        x = x[pd.to_numeric(x["value"], errors="coerce").notna()]
        d = pd.to_datetime(x["date"], errors="coerce").dropna()
        return pd.DatetimeIndex(d).normalize().unique().sort_values()
    return read


def _idx(s):
    if s is None or not len(s):
        return pd.DatetimeIndex([])
    s = s.dropna()
    return pd.DatetimeIndex(s.index).normalize().unique().sort_values()


def stooq_names(P):
    """{stooq symbol: markets} of every stooq file gm/panel.py asks for (STQ_Y, STQ_FX, EQUITY index fallbacks, COMMOD)."""
    out = {}
    for (cc, n), sym in P.STQ_Y.items():
        out.setdefault(sym, []).extend([k for k, v in P.BONDS.items() if v[0] == cc and v[2] == n] +
                                       [k for k, v in P.SHORT.items() if tuple(v) == (cc, n)])
    for cur, (sym, _u) in P.STQ_FX.items():
        out.setdefault(sym, []).extend(_fx_markets(P, cur))
    for k, (_etf, idx, _cur, _cc, _d) in P.EQUITY.items():
        for c in idx or []:
            sym = c.split("|")[0]
            if (sym.startswith("^") and sym.lower() == sym) or sym.endswith(".f"):
                out.setdefault(sym, []).append(k)
    for k, (_etf, _fut, stq, _wb) in P.COMMOD.items():
        if stq:
            out.setdefault(stq, []).append(k)
    return out


def series_list(P=None, DL=None):
    """Item 1: every daily series the engine reads, from gm/panel.py's and gm/daily.py's own tables (P.RD decides where
    the files are read; call after tools.gm_live.live.setup)."""
    if P is None:
        from gm import panel as P
    if DL is None:
        from gm import daily as DL
    out = []
    for cur, (sid, _usd) in P.DEX.items():
        out.append(Series(sid, "fed", [sid + ".csv"], _fx_markets(P, cur), cur,
                          (lambda s=sid: _idx(DL.fred_daily(s)))))
    us = {v[2]: k for k, v in P.BONDS.items() if v[0] == "US"}
    for n in sorted(us):
        sid = DGS[n]
        mk = [us[n]] + (["sp_us_2s10s"] if n in (2, 10) else []) + (["sp_us_breakeven10"] if n == 10 else [])
        out.append(Series(sid, "treasury", [sid + ".csv"], mk, "%d-year" % n, (lambda s=sid: _idx(DL.fred_daily(s)))))
    for sid, lab in (("DFII10", "10-year real yield"), ("T10YIE", "10-year breakeven inflation")):
        out.append(Series(sid, "real", [sid + ".csv"], ["sp_us_breakeven10"], lab,
                          (lambda s=sid: _idx(DL.fred_daily(s)))))
    units = sorted({(v[0], 10) for v in P.BONDS.values() if v[0] != "US"} | {tuple(v) for v in P.SHORT.values()})
    for cc, n in units:
        mk = _bond_markets(P, cc, n) + (["sp_de_2s10s"] if cc == "DE" else [])
        out.append(Series("cb_daily %s %d" % (cc, n), "cb", CB_FILES[cc](n), mk, "%s %d-year" % (COUNTRY.get(cc, cc), n),
                          (lambda c=cc, m=n: _idx(DL.cb_daily(c, m)))))
    for k, root in sorted(P.EIA_ROOT.items()):
        for c in range(1, 5):
            f = "eia_%s%d.xls" % (root, c)
            out.append(Series(f[:-4], "eia", [f], [k], f, _eia_reader(DL, P, f), dead=DEAD_LAST))
    ysym = {}
    for tab in (DL.EQ_DAILY, DL.CM_DAILY):
        for k, sym in tab.items():
            ysym.setdefault(sym, []).append(k)
    for sym in sorted(ysym):
        out.append(Series("D_" + _san(sym), "yahoo", ["D_" + _san(sym) + ".csv"], ysym[sym], sym,
                          (lambda s=sym: _idx(DL.yahoo_daily(s)))))
    for sym, mk in sorted(stooq_names(P).items()):                         # (f): only when the file exists
        f = "S_" + _san(sym) + ".csv"
        if os.path.exists(os.path.join(P.RD, f)):
            out.append(Series("S_" + _san(sym), "stooq", [f], mk, sym, _stooq_reader(P, f)))
    return out


def check_scope(sl):
    """The counts of item 1 (a)-(e). -> list of differences (empty = as registered)."""
    got = {}
    for s in sl:
        got[s.group] = got.get(s.group, 0) + 1
    return ["%s: %d series, registered %d" % (g, got.get(g, 0), n) for g, n in REG_COUNTS.items() if got.get(g, 0) != n]


def series_files(sl):
    return {f for s in sl for f in s.files}


# =====================================================================================================================
# items 2-4: completeness per series and live month
# =====================================================================================================================
def first_day(days, m):
    """f(m): the first NYSE day (^GSPC date) of month m, or None."""
    days = pd.DatetimeIndex(days).normalize()
    inside = days[days.to_period("M") == pd.Period(m, "M")]
    return inside.min() if len(inside) else None


def state_for(obs, t, days, dead=None):
    """Item 3 / 4 for one series and earning month t. -> (state, f(t+1), has an observation on or after f(t)).
    state: 'complete', 'early', 'cut' (f(t+1) not in the ^GSPC dates: the holding-cut rule applies alone), 'dead'
    (ignored), 'revived'."""
    t = pd.Period(t, "M")
    last = obs.max() if len(obs) else None
    if dead is not None:
        if last is None or last <= dead:
            return "dead", None, True
        return "revived", None, True
    f1 = first_day(days, t + 1)
    if f1 is None:
        return "cut", None, True
    f0 = first_day(days, t)
    has_f0 = last is not None and f0 is not None and last >= f0
    return ("complete" if last is not None and last >= f1 else "early"), f1, has_f0


def evaluate(sl, days, today, months):
    """-> dict: rows [{series, state per month, ...}], months, today. Reads every series once."""
    today = pd.Timestamp(today).normalize()
    rows = []
    for s in sl:
        obs = s.read()
        last = obs.max() if len(obs) else None
        st = {}
        for t in months:
            first_t = getattr(s, "first_t", None)            # D6 item 9 (f): series (g) only for t - 1 >= M
            if first_t is not None and pd.Period(t, "M") < first_t:
                st[str(t)] = {"state": "out of scope", "f1": None, "has_f0": True, "stale": False}
                continue
            state, f1, has_f0 = state_for(obs, t, days, s.dead)
            stale = state == "early" and (last is None or (today - last).days > STALE_DAYS)
            st[str(t)] = {"state": state, "f1": f1, "has_f0": has_f0, "stale": stale}
        rows.append({"series": s, "last": last, "states": st})
    return {"rows": rows, "months": [str(t) for t in months], "today": today, "days": pd.DatetimeIndex(days)}


def early(ev, t):
    return [r for r in ev["rows"] if r["states"][str(t)]["state"] == "early"]


def revived(ev):
    return [r for r in ev["rows"] if any(v["state"] == "revived" for v in r["states"].values())]


# =====================================================================================================================
# item 6: the lines D5 holds
# =====================================================================================================================
def held_markets(name, t, res):
    """Markets line `name` held into month t (position decided at t-1 not zero): held_without_return's test, card
    positions included."""
    t = pd.Period(t, "M")
    if name == "c4r1":
        h = res["card"]["held"]["card 4 R1"]
        on = bool(h.get(t, False)) if hasattr(h, "get") else False
        return {"eq_us_spx"} if on else set()
    if name in CARD_LINES:
        pos = res["card"]["pos"].get(name)
    else:
        run = res["runs"].get(name)
        pos = run["pos"] if run is not None else None
    if pos is None or (t - 1) not in pos.index:
        return set()
    p = pos.loc[t - 1].fillna(0)
    return {k for k in p.index if p[k] != 0}


def line_reasons(res, ev, lines):
    """{(month 'YYYY-MM', line): D5 reason text} for every line D5 holds (item 6 (a)-(c), item 4)."""
    out = {}
    for t in ev["months"]:
        tp = pd.Period(t, "M")
        f1 = first_day(ev["days"], tp + 1)
        if f1 is None:                                   # (e): the holding-cut reason applies alone
            continue
        f0 = first_day(ev["days"], tp)
        ear = early(ev, t)
        pos_clause = sorted(r["series"].name for r in ear if not r["states"][t]["has_f0"])
        rev = revived(ev)
        for ln in lines:
            held = held_markets(ln, tp, res)
            a = {r["series"].name for r in ear if set(r["series"].markets) & held}
            b = pos_clause if ln in ENGINE_LINES else []
            parts = []
            names = sorted(a | set(b))
            if names:
                txt = REASON_OPEN + "%s (needs data dated %s or later): %s" % (t, f1.date(),
                                                                                             ", ".join(names))
                if b:
                    txt += "; the decision of %s was made before %s reached %s" % (tp - 1, ", ".join(b), f0.date())
                parts.append(txt)
            for r in rev:
                if set(r["series"].markets) & held:
                    parts.append("dead source revived: %s" % ", ".join(r["series"].files))
            if parts:
                out[(t, ln)] = "; ".join(parts)
    return out


# =====================================================================================================================
# item 7 and item 4: health flags (plain words, grouped by source)
# =====================================================================================================================
def _group_text(rows):
    """'the Fed's daily exchange rates: 17 series (BRL, CAD, ...) to 2026-11-23' per source, in a fixed order."""
    by = {}
    for r in rows:
        by.setdefault(r["series"].group, []).append(r)
    out = []
    for g in GROUP_ORDER:
        if g not in by:
            continue
        rs = sorted(by[g], key=lambda r: (r["series"].label, r["series"].name))
        d = {r["series"].name: (r["last"].date().isoformat() if r["last"] is not None else "no data") for r in rs}
        if len(set(d.values())) == 1:
            out.append("%s: %d series (%s) up to %s" % (GROUP_TEXT[g], len(rs), ", ".join(r["series"].label for r in rs),
                                                       next(iter(d.values()))))
        else:
            out.append("%s: %d series (%s)" % (GROUP_TEXT[g], len(rs), ", ".join(
                "%s up to %s" % (r["series"].label, d[r["series"].name]) for r in rs)))
    return out


def held_pairs(d5map, rows, held_status):
    """(month, line) pairs that the record holds because of D5 after this run: the newest row of the pair (rows = the
    returns rows as this run leaves them, old rows plus the appended ones) is 'held, not verified' and its reason
    carries the pair's D5 text. Under amendment A1 an unchanged official row stays official and is not counted."""
    nw = {}
    for r in rows:
        nw[(r[0], r[2])] = r
    return {k for k, txt in d5map.items() if k in nw and nw[k][4] == held_status and txt in nw[k][5]}


def held_on_record(rows, held_status):
    """(month, line) pairs whose NEWEST row in `rows` (the record as a run leaves it) is 'held, not verified' with a D5
    early-source reason: the reason contains item 6 (c)'s opening for the row's own month (REASON_OPEN + month). Read
    from the record itself, not from this run's text, which can differ from what an earlier run wrote."""
    nw = {}
    for r in rows:
        nw[(r[0], r[2])] = r
    return {k for k, r in nw.items() if r[4] == held_status and (REASON_OPEN + r[0]) in r[5]}


def _listing(pairs, names):
    """'Month YYYY: line names; ...' in month order, lines in the ledger's order (record.NAMES)."""
    hl = {}
    order = list(names)
    for (m, ln) in sorted(pairs, key=lambda k: (k[0], order.index(k[1]) if k[1] in order else len(order), k[1])):
        hl.setdefault(m, []).append(names.get(ln, ln))
    return "; ".join("%s: %s" % (pd.Period(m, "M").strftime("%B %Y"), ", ".join(v)) for m, v in sorted(hl.items()))


def health_flags(ev, dm, d5map, names, held=None, recorded=True, earlier=None):
    """-> list of flags {id, line, level, text}: early_source for the decision month (item 7), dead_source (item 4).
    held: the (month, line) pairs this run's record shows as held because of D5 (held_pairs); None = every pair of
    d5map. recorded: False when the run recorded nothing (positions gate FAIL); then `earlier` = the pairs the record
    still holds from earlier runs because of late daily data (held_on_record), listed as standing."""
    out = []
    if dm is not None and str(dm) in ev["months"]:
        t = str(dm)
        ear = early(ev, t)
        if ear:
            f1 = ear[0]["states"][t]["f1"]
            stale = any(r["states"][t]["stale"] for r in ear)
            hl = _listing(set(d5map) if held is None else set(held), names)
            month = pd.Period(t, "M").strftime("%B %Y")
            txt = ("Waiting for daily data: %s. They must reach %s, the first trading day after %s, before %s counts as "
                   "checked. " % ("; ".join(_group_text(ear)), f1.date(), month, month))
            if not recorded:                                     # recheck R1: never "no result is held" here
                txt += "This run recorded nothing (the positions check failed) and published no new positions."
                el = _listing(set(earlier or ()), names)
                if el:
                    txt += (" Results recorded earlier as held, not verified, because of late daily data stay as they "
                            "are (%s)." % el)
            else:
                if hl:
                    txt += "Until then these results are recorded as held, not verified (%s). " % hl
                elif d5map:
                    txt += ("No result is held for this: the results concerned were already on record as official and "
                            "their values have not changed, so they stay official. ")
                else:
                    txt += "No result is held for this: no line held the markets concerned. "
                txt += ("The positions just published for the end of %s used these data and are restated when the data "
                        "are complete." % month)
            if stale:
                txt += " Some of these data are more than %d days old, which is longer than the usual publication " \
                       "delay: the source may have stopped or the download failed." % STALE_DAYS
            out.append({"id": "early_source", "line": "all", "level": "on" if stale else "waiting", "text": txt})
    rev = revived(ev)
    if rev:
        out.append({"id": "dead_source", "line": "all", "level": "on",
                    "text": "A data source registered as ended shows new data: %s (last date %s). The markets it feeds "
                            "(%s) are held, not verified, in the lines that hold them; using it again needs its own "
                            "registered entry." % (", ".join(f for r in rev for f in r["series"].files),
                                                   ", ".join(sorted({r["last"].date().isoformat() for r in rev})),
                                                   ", ".join(sorted({m for r in rev for m in r["series"].markets})))})
    return out


# =====================================================================================================================
# item 9: the report
# =====================================================================================================================
def report_lines(ev, old_new=None):
    """The D5 table (series, files, last observation, f(t+1) and state per live month, markets) and, per line and live
    month, the status without and with D5 (old_new: [(month, line, status without, status with)])."""
    L = ["## Daily sources (data entry D5, %s)" % VERSION,
         "a month counts as checked when each daily series it reads holds a date on or after the first NYSE day of the "
         "next month; STALE = early and the last date is more than %d days before the run (%s); dead = registered as "
         "ended (last date %s), ignored" % (STALE_DAYS, ev["today"].date(), DEAD_LAST.date())]
    fs = []
    for t in ev["months"]:
        f1 = first_day(ev["days"], pd.Period(t, "M") + 1)
        fs.append("%s needs %s" % (t, f1.date() if f1 is not None else "a next trading day not yet in the data (holding "
                                                                       "cut)"))
    L.append("live months: " + "; ".join(fs))
    L.append("series | file(s) | last date | " + " | ".join(ev["months"]) + " | markets")
    for r in ev["rows"]:
        s = r["series"]
        cells = []
        for t in ev["months"]:
            v = r["states"][t]
            cells.append(("STALE" if v["stale"] else v["state"].upper()) + ("" if v["has_f0"] else " (before f(t))"))
        L.append("%s | %s | %s | %s | %s" % (s.name, " + ".join(s.files), r["last"].date() if r["last"] is not None
                                             else "none", " | ".join(cells), ", ".join(s.markets)))
    if old_new is not None:
        L.append("status per line and live month, without D5 / with D5 (D5 changes statuses, never a value):")
        L += ["  %s %-5s %s / %s" % (m, ln, a, b) for m, ln, a, b in old_new] or ["  none"]
    return L
