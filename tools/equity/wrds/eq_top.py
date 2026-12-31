"""eq_top (runs on WRDS Cloud): the ranking of 13F filers by four-year return (V04_REGISTRATION A23 items 9 and 10).
Seal-exempt job `top_funds` (tools/equity/seal_exempt.json; SEAL_LOG.md). Brief: purchases/BRIEF_EQ_TOP_2026-12-31.md.

Runs NO SQL. Reads only the frames that eq_rec.pull saved on WRDS (eq_rec_names, eq_rec_spy, eq_rec_q_YYYYMM for
2010-12 .. 2025-09) and reuses eq_rec's constants and helpers; eq_rec.py is imported unchanged (pinned under
imports_exempt).

Measure (A23 item 9 (i)): `mw20` of eq_rec's pull (the 20 largest CRSP-matched holdings of a quarter-end at the
manager's weights, held for the next quarter, delisting returns in), chained over the 16 weight quarters 2021-12 ..
2025-09 (returns 2022-01 .. 2025-12) and annualised.
Universe (A23 item 9 (ii)): every filer with those 16 quarters unbroken, each with >= eq_rec.MIN_POS CRSP holdings,
13F value >= eq_rec.MIN_VAL and a return (mw and mw20 present), and a 13F value >= $500m at 2025-09. No other filter.
Report: counts; the S&P 500 fund (eq_rec's SPY series) on the same window; THE FIRST 50 by the measure (ties broken by
the manager number, lower first); the place of every investor eq_rec lists by name, or why it is not in the
universe. No holding, no stock. The report names filers and is PRIVATE.

Job names (template steps only):
  eq_top_v<n>: top(load, out)
1.0.0 (2026-12-31): first version.
"""
import numpy as np
import pandas as pd

import eq_rec

VERSION = "eq_top-1.0.0"
WIN = [q for q in eq_rec.QW if "2021-12-31" <= q <= "2025-09-30"]   # weights 2021-12..2025-09 = returns 2022..2025
NQ = 16
SIZE_BAR = 5e8                       # A23 item 9 (ii): 13F value at 2025-09 >= $500m
LAST = "2025-09-30"
YEARS = [2022, 2023, 2024, 2025]
TOP_N = 50


def _load_q(load):
    q = []
    for d in eq_rec.QW:
        f = load("eq_rec_q_%s" % d[:7].replace("-", ""))
        f["q"] = d
        q.append(f)
    q = pd.concat(q, ignore_index=True)
    q["mgrno"] = q.mgrno.astype("int64")
    return q


def _names(load):
    n = load("eq_rec_names")
    n["mgrno"] = n.mgrno.astype("int64")
    return n


def _clean_name(s):
    return " ".join(str(s).replace("|", "/").split())


def top(load, out):
    if len(WIN) != NQ or WIN[0] != "2021-12-31" or WIN[-1] != LAST:
        raise RuntimeError("window is not the 16 quarters 2021-12 .. 2025-09")
    out("%s  ranking of 13F filers by four-year return of the 20 largest holdings (V04_REGISTRATION A23 items 9-10)"
        % VERSION)
    out("eq_rec module %s; window: weights %s .. %s (%d quarters) = returns 2022-01 .. 2025-12"
        % (eq_rec.VERSION, WIN[0][:7], WIN[-1][:7], len(WIN)))
    allnames = _names(load)
    names = allnames.sort_values(["rdate2", "mgrname"]).drop_duplicates("mgrno", keep="last").set_index("mgrno").mgrname
    q = _load_q(load)
    piv = {c: q.pivot(index="mgrno", columns="q", values=c).reindex(columns=eq_rec.QW)
           for c in ("mw", "mw20", "ncrsp", "nall", "vall")}
    ok = ((piv["ncrsp"][WIN] >= eq_rec.MIN_POS) & (piv["vall"][WIN] >= eq_rec.MIN_VAL)
          & piv["mw"][WIN].notna() & piv["mw20"][WIN].notna())
    nok = ok.sum(axis=1)
    full = nok.index[nok == NQ]
    val_last = piv["vall"][LAST]
    univ = [m for m in full if np.isfinite(val_last.get(m, np.nan)) and val_last[m] >= SIZE_BAR]
    out("filers in the pull (any quarter 2010-12 .. 2025-09): %d" % len(piv["mw"]))
    out("with the 16 quarters unbroken (each >= %d CRSP holdings, 13F value >= $%.0fm, mw and mw20 present): %d"
        % (eq_rec.MIN_POS, eq_rec.MIN_VAL / 1e6, len(full)))
    out("of these with a 13F value >= $%.0fm at %s = THE UNIVERSE: %d" % (SIZE_BAR / 1e6, LAST[:7], len(univ)))

    spy = eq_rec._spy_q(load)
    spy4 = eq_rec._ann(eq_rec._chain([spy[x] for x in WIN]), NQ)
    spy_y = [eq_rec._chain([spy[x] for x in WIN if eq_rec._year_of(x) == y]) for y in YEARS]
    out("SPY (S&P 500 fund, total return) | four-year ann %% %s | calendar years 2022 2023 2024 2025 %% %s"
        % (eq_rec._p(spy4), " ".join(eq_rec._p(v) for v in spy_y)))

    rows = []
    for m in univ:
        r20 = [float(piv["mw20"].at[m, x]) for x in WIN]
        rall = [float(piv["mw"].at[m, x]) for x in WIN]
        f20 = eq_rec._ann(eq_rec._chain(r20), NQ)
        fall = eq_rec._ann(eq_rec._chain(rall), NQ)
        yrs = [eq_rec._chain([piv["mw20"].at[m, x] for x in WIN if eq_rec._year_of(x) == y]) for y in YEARS]
        rows.append((m, f20, fall, yrs))
    lost = [r[0] for r in rows if not np.isfinite(r[1])]
    rows = [r for r in rows if np.isfinite(r[1])]
    if lost:
        out("left out of the ranking: %d filers whose chained mw20 is -100%% or worse (no annualised figure)" % len(lost))
    rows.sort(key=lambda r: (-r[1], r[0]))
    place = {r[0]: i + 1 for i, r in enumerate(rows)}
    out("")
    out("THE FIRST %d (ranked by the four-year figure of mw20, ties by manager number)" % TOP_N)
    out("columns: place | mgrno | filer name | 13F value %s $m | holdings %s (CRSP / all) | four-year ann %% (20 largest, "
        "mw20) | four-year ann %% (whole book, mw) | mw20 calendar years 2022 2023 2024 2025 %%" % (LAST[:7], LAST[:7]))
    for i, (m, f20, fall, yrs) in enumerate(rows[:TOP_N]):
        out("TOP | %d | %d | %s | %.0f | %d / %d | %s | %s | %s" % (
            i + 1, m, _clean_name(names.get(m, "?")), val_last[m] / 1e6, int(piv["ncrsp"].at[m, LAST]),
            int(piv["nall"].at[m, LAST]), eq_rec._p(f20), eq_rec._p(fall), " ".join(eq_rec._p(v) for v in yrs)))
    out("lines printed: %d of %d in the universe" % (min(TOP_N, len(rows)), len(rows)))

    out("")
    out("THE INVESTORS LISTED BY NAME IN eq_rec (place in the universe of %d, or why not in it)" % len(rows))
    out("columns: investor | mgrno | place or reason")
    for r in eq_rec.INV:
        ids = [int(x) for x in r.get("mgrnos", [])]
        for pat in r.get("patterns", []):
            hit = allnames[allnames.mgrname.astype(str).str.upper().str.contains(pat, regex=False)].mgrno.unique()
            ids += sorted(int(h) for h in hit if int(h) not in ids)
        if not ids:
            why = ("fund record only (no 13F filer number listed)" if r.get("record") == "fund"
                   else "no 13F filer found (patterns %s)" % r.get("patterns", []))
            out("NAMED | %s | - | %s" % (r["name"], why))
            continue
        for m in ids:
            if m in place:
                why = "place %d of %d" % (place[m], len(rows))
            elif m not in piv["mw"].index:
                why = "not in the pull"
            elif nok.get(m, 0) < NQ:
                why = "not unbroken: %d of %d quarters pass the bars" % (int(nok.get(m, 0)), NQ)
            else:
                v = val_last.get(m, np.nan)
                why = "below the size bar: 13F value %s $%.0fm" % (LAST[:7], v / 1e6) if np.isfinite(v) else \
                    "no 13F value at %s" % LAST[:7]
            out("NAMED | %s | %d | %s" % (r["name"], m, why))
    out("ALL DONE")
