"""Tests T1-T15 of data entry D5 (gm/CHANGES.md, first entry; referee review REFEREE_D5_DAILY_SOURCES.md section 5): a
month counts as verified only when every daily source it reads has passed it (tools/gm_live/sources.py, record.py --d5,
store.py item 8). Frozen inputs plus invented later months, as in tests/gm_store_smoke.py T11/T12; no network.
"Engine lines" = book, base, trend, carry, econ, value, risk, risk2 (risk2: gm/CHANGES.md risk2 entry item 9).

T1  early Fed (all 17 DEX files end 2026-11-23, newest live month 2026-11): engine lines held with the registered
    reason; card lines, S&P 500, cash as without D5; flag early_source "waiting"; every value identical to D5 off
T2  Fed complete to 2026-11-30, nothing on 2026-12-01: the same holds as T1
T3  everything complete: no row held for D5; outputs identical to D5 off apart from the tool string and the D5 section
T4  monthly companions not in the series list and cutting them changes nothing; Japan's two files counted as one
T5  stale copy of DEXUSEU (macro-data case): lines holding euro markets held, positions clause, flag "on"
T6  local holidays: Germany without 31 December but with 4 January complete; without January held; Canada without 30
    September; the Fed without 31 December 2021 complete once January data exist
T7  dead list: EIA files ending 2024-04-05 ignored; one with a later date -> "dead source revived", flag dead_source
T8  inventory: every file an engine run reads is a D5 series or monthly; planted extra Fed currency / daily rows in a
    monthly file -> the check fails
T9  map: cutting each group after 2026-08-24 (with and without the MSCI file) changes only markets of the map, and
    exactly the referee's sets
T10 D5 on / off when nothing is early: identical outputs apart from the D5 section (same runs as T3)
T11 amendments A1 / A2: held on the 4th, complete on the 10th -> one restated row, official; same early state twice ->
    no row; an unchanged official row stays official; a changed early set -> restated once
T12 D4: --dry-run wording unchanged; a kind F daily file one NYSE day short is used, not appended, named open, and
    appended by the next run; D5 rows' tool string ends "-d4"
T13 positions clause: DEXJPUS ending before f(t) holds every engine line, Value included
T14 holding cut first: f(t+1) not in the ^GSPC dates -> the holding-cut reason only
T15 calendar: f(2027-01) = 2027-01-04 when 1 January is closed
Added after the code check (CHECK_D5_CODE.md):
C-M1  every report written with --d5 prints the running count in force, 14 (referee M9; 12 at D5); without --d5 still 11
C-S1a the early_source flag of the T1 run lists exactly the lines that run records as held
C-S1b under A1 (official rows, unchanged values) the flag says that no result is held, and names the early series
C-S1c positions gate FAIL with --d5, no earlier held rows: the flag says the run recorded nothing, lists no row
C-R1a positions gate FAIL with --d5 while earlier runs' D5-held rows stand: those rows are listed, read from the record
C-R2  record.run's held= wiring: a --d5 run whose input ledger holds the A1 situation says that no result is held
C-S2  a missing and a header-only series file count as EARLY and STALE (kills the checker's mutation M09)
C-S3  item 8 as registered: the store can hold t+1 while t waits; t is appended later, nothing stored changes
C-S4  the invariant's item 8 skip covers waiting months only (kills the checker's mutation M13)
T1-T3, T5, T7, T10, T11, T13, T14 need the frozen inputs and the card input files of commit 264d0a2 (git); T8 and T9 the
frozen inputs; otherwise SKIP. About 45 minutes (nine record runs, one engine run, eight panel builds).

python3 tests/gm_sources_smoke.py      (also run from tests/run_tests.py)
"""
import contextlib
import copy
import io
import json
import os
import re
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib"),
          os.path.join(ROOT, "tests")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import gm_store_smoke as GS  # noqa: E402
from tools.gm_live import sources as SRC  # noqa: E402
from tools.gm_live import store as ST  # noqa: E402

CACHE = GS.CACHE
P_ = GS.P_
ENGINE = SRC.ENGINE_LINES
NOV, OCT = "2026-11", "2026-10"


# =====================================================================================================================
# the world: frozen inputs + card files + invented months to `end` (the run "on the 4th" sees data to 2026-12-03)
# =====================================================================================================================
def _date_of(tok):
    tok = tok.strip().strip('"')
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%b-%Y", "%d %b %Y"):
        try:
            return pd.Timestamp(pd.to_datetime(tok, format=fmt))
        except (ValueError, TypeError):
            pass
    if re.fullmatch(r"\d{4}-\d{2}", tok):
        return pd.Timestamp(tok + "-01")
    return None


def cut_after(path, when):
    """Drops every data line of a csv dated after `when` (first field parsed as a date; other lines kept)."""
    when = pd.Timestamp(when)
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    keep = [ln for ln in lines if not ((d := _date_of(ln.split(",")[0])) is not None and d > when)]
    open(path, "w", encoding="utf-8").write("\n".join(keep) + "\n")


def raw_files(raw, name):
    return [p for p in (os.path.join(raw, "research", name), os.path.join(raw, name)) if os.path.exists(p)]


HOLIDAYS = pd.to_datetime(["2026-11-26", "2026-12-25", "2027-01-01"])     # NYSE closed (invented days skip them)


def d5_world(dst, card, end="2026-12-03"):
    """As gm_store_smoke.real_world, with invented days from 2026-10-01 to `end` (NYSE holidays skipped): month bars for
    every month from 2026-10 to the month before `end` (none for November in 15 of the 16 futures: November 2026 starts
    on a Sunday; heating oil and gasoline, which have no daily file, keep theirs), the live rows dated the first of
    `end`'s month and `end`; every daily file, Australia's included, carried to `end` (so every daily series is
    complete); monthly files to the month before `end`."""
    GS._copy(CACHE, dst)
    for k, b in card.items():
        p = os.path.join(dst, *k.split("/"))
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(b)
    rs = os.path.join(dst, "research")
    end = pd.Timestamp(end)
    cur = end.to_period("M")
    months = [str(m) for m in pd.period_range("2026-10", cur - 1, freq="M")]
    days = pd.bdate_range("2026-10-01", end)
    days = days[~days.isin(HOLIDAYS)]
    rng = np.random.default_rng(7)

    def walk(last, n):
        return last * np.cumprod(1 + rng.normal(0.0002, 0.008, n))

    def write(p, rows):
        open(p, "w").write("date,value\n" + "".join("%s,%s\n" % r for r in rows))
    dl = {}
    for f in sorted(os.listdir(rs)):
        if f.startswith("D_") and f.endswith(".csv"):
            x = pd.read_csv(os.path.join(rs, f))
            x = x[pd.to_datetime(x["date"]) < pd.Timestamp("2026-10-30")]
            new = days[days >= "2026-10-30"]
            rows = list(zip(x["date"], x["value"])) + [(d.strftime("%Y-%m-%d"), round(v, 6)) for d, v in
                                                       zip(new, walk(float(x["value"].iloc[-1]), len(new)))]
            write(os.path.join(rs, f), rows)
            dl[f] = pd.Series([float(v) for _d, v in rows], index=pd.to_datetime([d for d, _v in rows]))
    kf = ST.kind_f_names()
    for n, where in ST.scope():
        p = os.path.join(rs, n) if where == "research" else os.path.join(dst, n)
        x = pd.read_csv(p)
        x = x[pd.to_datetime(x["date"]) < pd.Timestamp("2026-10-01")]
        rows = [(d, float(v)) for d, v in zip(x["date"], x["value"])]
        dn = "D_" + n[2:]
        if dn in dl:
            s = dl[dn]
            bars = {m: float(s[s.index.to_period("M") == pd.Period(m)].iloc[-1]) for m in months}
            live = float(s.iloc[-1])
        else:
            v = walk(rows[-1][1], len(months) + 1)
            bars, live = {m: round(v[i], 6) for i, m in enumerate(months)}, round(v[-1], 6)
        for m in months:
            if not (n in kf and n not in ("Y_CT_F.csv", "Y_HO_F.csv", "Y_RB_F.csv") and m == "2026-11"):
                rows.append((m + "-01", bars[m]))
        rows += [(str(cur) + "-01", live), (end.strftime("%Y-%m-%d"), live)]
        write(p, [(d, round(v, 6)) for d, v in rows])
    for dp, _d, fs in os.walk(dst):
        for f in fs:
            if not f.endswith(".csv") or f.startswith(("Y_", "D_")):
                continue
            p = os.path.join(dp, f)
            try:
                x = pd.read_csv(p)
            except Exception:                                   # noqa: BLE001
                continue
            if list(x.columns)[:2] != ["date", "value"] or not len(x):
                continue
            d = pd.to_datetime(x["date"], errors="coerce")
            if d.isna().any() or not (pd.Timestamp("2026-08-31") <= d.max() < pd.Timestamp("2026-11-01")):
                continue
            last = x["value"].iloc[-1]
            if (d.dt.day == 1).all():
                rows = [(str(m) + "-01", last) for m in pd.period_range(d.max().to_period("M") + 1, cur - 1, freq="M")]
            else:
                rows = [(t.strftime("%Y-%m-%d"), last) for t in days if t > d.max()]
            txt = open(p).read()
            open(p, "a").write(("" if txt.endswith("\n") else "\n") + "".join("%s,%s\n" % r for r in rows))
    for f, fmt, mon in (("cb_ca_yields.csv", "%Y-%m-%d", False), ("cb_de_10y.csv", "%Y-%m-%d", False),
                        ("cb_de_2y.csv", "%Y-%m-%d", False), ("cb_de_10y_m.csv", None, True),
                        ("cb_de_2y_m.csv", None, True), ("cb_gb_yields.csv", "%d %b %Y", False),
                        ("cb_jp_jgb_all.csv", "%Y/%m/%d", False), ("cb_au_f2.csv", "%d-%b-%Y", False)):
        p = os.path.join(rs, f)
        lines = [ln for ln in open(p, encoding="utf-8", errors="replace").read().splitlines() if ln.strip()]
        head, rest = lines[-1].split(",", 1)
        q = '"' if head.startswith('"') else ""
        d0 = head.strip('"')
        if mon:
            add = [str(m) for m in pd.period_range(pd.Period(d0, "M") + 1, cur - 1, freq="M")]
        else:
            t0 = pd.to_datetime(d0, format=fmt)
            add = [("%d/%d/%d" % (t.year, t.month, t.day)) if fmt == "%Y/%m/%d" else t.strftime(fmt)
                   for t in days if t > t0]
        if f == "cb_au_f2.csv":
            open(p, "w", encoding="utf-8").write("\n".join(lines + ["%s,%s" % (a, rest) for a in add]) + "\n")
        else:
            open(p, "a", encoding="utf-8").write("".join("%s%s%s,%s\n" % (q, a, q, rest) for a in add))
    return dst


def _cut_dex(raw, when):
    from gm import panel as P
    for _cur, (sid, _u) in P.DEX.items():
        for p in raw_files(raw, sid + ".csv"):
            cut_after(p, when)


def _run(tmp, tag, raw, store, d5, today="2026-12-04"):
    out = os.path.join(tmp, "out_" + tag)
    argv = [out, "--raw", raw, "--store", store, "--today", today, "--run-id", "t"] + (["--d5"] if d5 else [])
    rc, txt, cap = GS._record(argv, patch="no_old")
    return {"rc": rc, "txt": txt, "cap": cap, "out": out, "res": cap.get("main")}


def _rows(out):
    import csv
    return list(csv.reader(open(os.path.join(out, "returns.csv"), encoding="utf-8")))[1:]


def _js(p, drop=("run_utc", "tool")):
    j = json.load(open(p))
    for k in drop:
        j.pop(k, None)
    return j


def _status(rows, m, ln):
    r = [x for x in rows if x[0] == m and x[2] == ln]
    return r[-1] if r else None


def _gr_ok():
    from tools.gm_live import record as RC
    return {k: {"ok": True} for k in RC.ALL + RC.SHADOW}


def _fake_series(sl, cuts):
    """A copy of the series list with some series' observations cut after a date (no file is changed)."""
    out = []
    for s in sl:
        s2 = copy.copy(s)
        if s.name in cuts:
            when = pd.Timestamp(cuts[s.name])
            s2.read = (lambda r=s.read, w=when: (lambda o: o[o <= w])(r()))
        out.append(s2)
    return out


# =====================================================================================================================
# T1, T2, T3 / T10, T12 (c): record runs
# =====================================================================================================================
def runs(check, tmp, card):
    from tools.gm_live import record as RC
    st = os.path.join(tmp, "store")
    ST.seed(CACHE, st, "2026-12-12 seed")
    base = d5_world(os.path.join(tmp, "world_c"), card)
    rawc_off, rawc_on = GS._copy(base, os.path.join(tmp, "c_off")), GS._copy(base, os.path.join(tmp, "c_on"))
    rawe = GS._copy(base, os.path.join(tmp, "e"))
    _cut_dex(rawe, "2026-11-23")
    rawe_on = GS._copy(rawe, os.path.join(tmp, "e_on"))
    raw2 = GS._copy(base, os.path.join(tmp, "t2"))
    _cut_dex(raw2, "2026-11-30")
    R = {"c_off": _run(tmp, "c_off", rawc_off, st, False), "c_on": _run(tmp, "c_on", rawc_on, st, True),
         "e_off": _run(tmp, "e_off", rawe, st, False), "e_on": _run(tmp, "e_on", rawe_on, st, True),
         "t2_on": _run(tmp, "t2_on", raw2, st, True)}
    for k, v in R.items():
        if v["rc"] != 0:
            print("    run %s ended %s: %s" % (k, v["rc"], [ln for ln in v["txt"].splitlines() if "ERROR" in ln][:2]))
    ok_all = all(v["rc"] == 0 for v in R.values())
    # ---- T1
    eon, eoff = R["e_on"], R["e_off"]
    ron, roff = _rows(eon["out"]), _rows(eoff["out"])
    res = eon["res"]
    from gm import panel as P
    dexm = {sid: set(SRC._fx_markets(P, cur)) for cur, (sid, _u) in P.DEX.items()}
    t1 = ok_all
    lines_held = []
    for ln in ENGINE:
        a, b = _status(ron, NOV, ln), _status(roff, NOV, ln)
        held = SRC.held_markets(ln, NOV, res)
        names = sorted(s for s, mk in dexm.items() if mk & held)
        d5txt = "daily source not complete for 2026-11 (needs data dated 2026-12-01 or later): " + ", ".join(names)
        want = (b[5] + "; " + d5txt) if b[5] else d5txt
        ok = a[4] == RC.HELD and a[5] == want and a[3] == b[3]
        if names:
            lines_held.append(ln)
        if not ok:
            print("    T1 %s: on %s | off %s | want %s" % (ln, a[4:6], b[4:6], want[:200]))
        t1 = t1 and ok and bool(names)
    for ln in ("c2r1", "c3r2", "c4r1", "c4r5", "spx", "cash"):
        a, b = _status(ron, NOV, ln), _status(roff, NOV, ln)
        t1 = t1 and a[3:6] == b[3:6] and a[4] == RC.OFFICIAL
    oct_same = all(_status(ron, OCT, ln)[3:6] == _status(roff, OCT, ln)[3:6] for ln in RC.ALL + RC.SHADOW)
    vals_same = [r[3] for r in ron] == [r[3] for r in roff] and [r[:3] for r in ron] == [r[:3] for r in roff]
    led_same = open(os.path.join(eon["out"], "ledger.csv.gz"), "rb").read() == \
        open(os.path.join(eoff["out"], "ledger.csv.gz"), "rb").read()
    lj_same = _js(os.path.join(eon["out"], "lines.json")) == _js(os.path.join(eoff["out"], "lines.json"))
    lt_same = _js(os.path.join(eon["out"], "latest.json")) == _js(os.path.join(eoff["out"], "latest.json"))
    fl = [f for f in json.load(open(os.path.join(eon["out"], "health.json")))["flags"] if f["id"] == "early_source"]
    print("    T1: engine lines held for 2026-11 %s; card lines / S&P / cash official and as without D5; 2026-10 "
          "unchanged %s; values %s, ledger %s, lines.json %s, latest.json %s identical; flag %s" % (
              lines_held, oct_same, vals_same, led_same, lj_same, lt_same, [(f["level"], f["text"][:150]) for f in fl]))
    check("T1 early Fed (17 DEX files end 2026-11-23): every engine line held for 2026-11 with the registered reason "
          "naming the Fed series of the markets it held; card lines, S&P 500, cash official as without D5; flag "
          "early_source 'waiting'; every value, position and lines.json number identical to D5 off",
          t1 and oct_same and vals_same and led_same and lj_same and lt_same and len(fl) == 1 and
          fl[0]["level"] == "waiting")
    # ---- T2
    r2 = _rows(R["t2_on"]["out"])
    t2 = all(_status(r2, NOV, ln)[4] == _status(ron, NOV, ln)[4] and
             _status(r2, NOV, ln)[5].split("daily source")[-1] == _status(ron, NOV, ln)[5].split("daily source")[-1]
             for ln in RC.ALL + RC.SHADOW)
    print("    T2: statuses and D5 text for 2026-11 equal to T1's: %s" % t2)
    check("T2 Fed complete to 2026-11-30, nothing on 2026-12-01 (the proposal's cutoff would pass it): the same lines "
          "held with the same D5 text as T1", ok_all and t2)
    # ---- T3 / T10
    con, coff = R["c_on"], R["c_off"]
    rc_on, rc_off = _rows(con["out"]), _rows(coff["out"])
    same_rows = [r[:6] for r in rc_on] == [r[:6] for r in rc_off]
    tools = {r[7] for r in rc_on}
    led = open(os.path.join(con["out"], "ledger.csv.gz"), "rb").read() == \
        open(os.path.join(coff["out"], "ledger.csv.gz"), "rb").read()
    lj = _js(os.path.join(con["out"], "lines.json")) == _js(os.path.join(coff["out"], "lines.json"))
    lt = _js(os.path.join(con["out"], "latest.json")) == _js(os.path.join(coff["out"], "latest.json"))
    hj = _js(os.path.join(con["out"], "health.json")) == _js(os.path.join(coff["out"], "health.json"))

    def strip(txt):
        txt = re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", "T", txt).replace(RC.D5_VERSION, "TOOL").replace(RC.D4_VERSION,
                                                                                                         "TOOL")
        txt = re.sub(r"\nkind F months used in this run but not stored [^\n]*", "", txt)    # D5 item 8 line
        txt = re.sub(r"(running count of rule changes made after a result: )\d+", r"\1N", txt)   # D5 item 13 (C-M1)
        return re.sub(r"\n\n```\n## Daily sources .*?```", "", txt, flags=re.S)
    st_same = strip(open(os.path.join(con["out"], "status.md")).read()) == \
        strip(open(os.path.join(coff["out"], "status.md")).read())
    d5held = [r for r in rc_on if "daily source" in r[5] or "dead source" in r[5]]
    print("    T3/T10: rows (month, period, line, value, status, reason) identical %s; tool %s; ledger %s, lines %s, "
          "latest %s, health %s, status.md without the D5 section %s identical; rows held for D5 %d" % (
              same_rows, sorted(tools), led, lj, lt, hj, st_same, len(d5held)))
    check("T3 every series complete: no row held for D5; returns, ledger, lines.json, latest.json, health.json and "
          "status.md identical to D5 off (run time, tool string and running count masked, D5 section removed)",
          ok_all and same_rows and led and lj and lt and hj and st_same and not d5held)
    check("T10 D5 on / off when nothing is early (frozen inputs + invented complete months): identical (same runs as T3)",
          ok_all and same_rows and led and lj and hj)
    check("T12 (c) rows written with --d5 carry tool %s, which ends in '-d4' (D4 item 8 reads the suffix)" %
          RC.D5_VERSION, RC.D5_VERSION.endswith("-d4") and {r[7] for r in ron} == {RC.D5_VERSION})
    # ---- C-M1 running count (entry item 13; TESTING_PROTOCOL 7.14 item 6 (d))
    cnt = {}
    for k in ("c_off", "c_on", "e_on"):
        for f in ("status.md", "d4_report.txt"):
            txt = open(os.path.join(R[k]["out"], f), encoding="utf-8").read()
            cnt[(k, f)] = re.findall(r"running count of rule changes made after a result: (\d+)", txt)
    print("    C-M1: running count printed %s" % {"%s/%s" % k: v for k, v in cnt.items()})
    check("C-M1 running count: every report written with --d5 (status.md, d4_report.txt) prints 'running count of rule "
          "changes made after a result: 14' (the count in force, referee M9); without --d5 it still prints 11 (D5 not in "
          "force on that path)",
          ok_all and all(v == [str(SRC.RUNNING_COUNT)] for k, v in cnt.items() if k[0] != "c_off") and SRC.RUNNING_COUNT == 14 and
          all(v == ["11"] for k, v in cnt.items() if k[0] == "c_off"))
    # ---- C-S1a the early_source flag lists the rows the run records as held (T1 run: the 8 engine lines; 'risk2' added
    # by the risk2 entry item 9)
    held_txt = ("Until then these results are recorded as held, not verified (November 2026: Macro book, BASE book, "
                "Trend, Carry, Economic trend, Value, risk, risk2).")
    ok_s1 = ok_all and len(fl) == 1 and held_txt in fl[0]["text"] and "published for the end of November 2026 used " \
        "these data and are restated when the data are complete" in fl[0]["text"] and \
        "17 series (AUD, BRL, CAD, CHF, CNY, EUR, GBP, HKD, INR, JPY, KRW, MXN, NOK, NZD, SEK, TWD, ZAR) up to " \
        "2026-11-23" in fl[0]["text"]
    check("C-S1a early_source flag (T1 run): names the 17 Fed series with their last date and lists exactly the lines "
          "this run records as held (November 2026: the 8 engine lines, in the ledger's order)", ok_s1)
    # ---- C-R2 the held= that record.run passes (recheck R2): the T1 world again with --d5, its input ledger = the run
    # without D5 on the same inputs (the November rows official with this run's values) -> A1 keeps them official
    out_r2 = os.path.join(tmp, "out_r2")
    os.makedirs(out_r2)
    for f in ("ledger.csv.gz", "returns.csv", "lines.json"):
        shutil.copy(os.path.join(R["e_off"]["out"], f), os.path.join(out_r2, f))
    n_before = len(_rows(out_r2))
    raw_r2 = GS._copy(base, os.path.join(tmp, "e_r2"))          # the T1 inputs as built (the runs rewrite their raw)
    _cut_dex(raw_r2, "2026-11-23")
    rc_r2, txt_r2, _c = GS._record([out_r2, "--raw", raw_r2, "--store", st, "--today",
                                    "2026-12-04", "--run-id", "t", "--d5"], patch="no_old")
    fl_r2 = [f for f in json.load(open(os.path.join(out_r2, "health.json")))["flags"] if f["id"] == "early_source"] \
        if rc_r2 == 0 else []
    new_r2 = _rows(out_r2)[n_before:] if rc_r2 == 0 else None
    ok_r2 = rc_r2 == 0 and new_r2 == [] and len(fl_r2) == 1 and \
        "No result is held for this: the results concerned were already on record as official and their values have " \
        "not changed, so they stay official." in fl_r2[0]["text"] and \
        not re.search(r"(October|November|December) 2026: ", fl_r2[0]["text"]) and \
        "recorded as held" not in fl_r2[0]["text"]
    print("    C-R2: exit %s | rows written %s | flag %r" % (rc_r2, None if new_r2 is None else len(new_r2),
                                                           fl_r2[0]["text"][-330:] if fl_r2 else None))
    check("C-R2 record.run's held= wiring: --d5 run of the T1 world whose input ledger already holds the November rows "
          "official with this run's values -> no row written, the early_source flag in health.json says no result is "
          "held (already official, values unchanged) and lists no line", ok_r2)
    return R, base


# =====================================================================================================================
# cheap tests on the positions of a record run (T5, T7, T11, T13, T14)
# =====================================================================================================================
def _ev(base, cuts, days, today="2026-12-04", months=(OCT, NOV)):
    from tools.gm_live import live as L
    with contextlib.redirect_stdout(io.StringIO()):
        L.setup(base)
    sl = _fake_series(SRC.series_list(), cuts)
    return SRC.evaluate(sl, days, today, [P_(m) for m in months])


def cheap(check, tmp, R, base):
    from tools.gm_live import record as RC
    res = R["c_on"]["res"]
    days = res["run"]["days"]
    dm = P_(NOV)
    lines = [ln for ln in RC.ALL + RC.shadow_here(res["lines"]) if ln not in RC.EXTRA]   # as d5_evaluate (risk2: item 9)
    gr = _gr_ok()
    comp0 = RC.compute_returns(res, dm, gr, True)
    base_status = {(m, ln): st for m, ln, _v, st, _w in comp0}
    # ---- T5
    out5 = {}
    for lab, when in (("2026-09-15 (two months before)", "2026-09-15"), ("2026-10-15", "2026-10-15")):
        ev = _ev(base, {"DEXUSEU": when}, days)
        m = SRC.line_reasons(res, ev, lines)
        eur = set(next(r["series"].markets for r in ev["rows"] if r["series"].name == "DEXUSEU"))
        ok_map = "fx_eur" in eur and "eq_eu_stoxx50" in eur
        ok = ok_map
        for t in (OCT, NOV):
            pos_clause = not ev["rows"][[r["series"].name for r in ev["rows"]].index("DEXUSEU")]["states"][t]["has_f0"]
            for ln in lines:
                h = bool(SRC.held_markets(ln, t, res) & eur)
                want = h or (pos_clause and ln in ENGINE)
                got = (t, ln) in m
                ok = ok and got == want
                if got and pos_clause and ln in ENGINE:
                    ok = ok and "; the decision of %s was made before DEXUSEU reached" % (P_(t) - 1) in m[(t, ln)]
        fl = SRC.health_flags(ev, dm, m, RC.NAMES)
        out5[lab] = (ok, sorted({k[0] for k in m}), [f["level"] for f in fl if f["id"] == "early_source"],
                     sum(1 for k in m if k[0] == OCT), sum(1 for k in m if k[0] == NOV), sorted(eur))
    print("    T5: %s" % out5)
    check("T5 stale DEXUSEU copy: lines holding euro markets held from the month of its last date, every engine line "
          "for months whose t-1 it did not complete (positions clause), flag early_source 'on'",
          all(v[0] and v[2] == ["on"] for v in out5.values()) and out5["2026-09-15 (two months before)"][1] == [OCT, NOV])
    # ---- T13
    jpy = {"fx_jpy", "eq_jp_nikkei"}
    v_held = SRC.held_markets("value", NOV, res)
    ev = _ev(base, {"DEXJPUS": "2026-10-28"}, days)
    m = SRC.line_reasons(res, ev, lines)
    comp = RC.compute_returns(res, dm, gr, True, d5=m)
    st13 = {ln: s for mm, ln, _v, s, _w in comp if mm == NOV}
    clause = "; the decision of 2026-10 was made before DEXJPUS reached 2026-11-02"
    ok13a = all(st13[ln] == RC.HELD and clause in m[(NOV, ln)] for ln in ENGINE) and \
        all(not ((NOV, ln) in m) or ln in ENGINE or SRC.held_markets(ln, NOV, res) & jpy for ln in lines)
    # the clause alone: a copy of the positions in which no line holds a yen market (invented; the engine's own Value
    # holds a yen market in this world, so the clause is shown on a line it is the only reason for)
    res2 = dict(res)
    res2["runs"] = {k: (dict(v, pos=v["pos"].assign(**{c: 0.0 for c in jpy if c in v["pos"].columns}))
                        if isinstance(v, dict) and v.get("pos") is not None else v) for k, v in res["runs"].items()}
    m2 = SRC.line_reasons(res2, ev, lines)
    held2 = {ln: SRC.held_markets(ln, NOV, res2) & jpy for ln in ENGINE}
    comp2 = RC.compute_returns(res2, dm, gr, True, d5=m2)
    st2 = {ln: s for mm, ln, _v, s, _w in comp2 if mm == NOV}
    want2 = "daily source not complete for 2026-11 (needs data dated 2026-12-01 or later): DEXJPUS" + clause
    ok13b = not any(held2.values()) and all(st2[ln] == RC.HELD and m2[(NOV, ln)] == want2 for ln in ENGINE) and \
        not any((NOV, ln) in m2 for ln in lines if ln not in ENGINE and not (SRC.held_markets(ln, NOV, res2) & jpy))
    print("    T13: yen markets Value holds into 2026-11: %s; engine lines held for 2026-11: %s; with no line holding a "
          "yen market (positions copy): engine lines held %s, Value's reason %r" % (
              sorted(v_held & jpy), [ln for ln in ENGINE if st13[ln] == RC.HELD],
              [ln for ln in ENGINE if st2[ln] == RC.HELD], m2.get((NOV, "value"))))
    check("T13 positions clause: DEXJPUS ending 2026-10-28 (before f(2026-11) = 2026-11-02) holds every engine line for "
          "2026-11, Value included, also when no line holds a yen market (then the clause is the only reason)",
          ok13a and ok13b)
    # ---- T14
    res14 = dict(res)
    res14["run"] = dict(res["run"], days=pd.DatetimeIndex(days)[pd.DatetimeIndex(days) <= "2026-11-30"])
    ev14 = _ev(base, {s: "2026-11-23" for s in ("DEXUSEU", "DEXJPUS")}, res14["run"]["days"])
    m14 = SRC.line_reasons(res14, ev14, lines)
    comp14 = RC.compute_returns(res14, dm, gr, True, d5=m14)
    r14 = {ln: w for mm, ln, _v, _s, w in comp14 if mm == NOV and ln in lines}
    cut = "holding cut at the month-end: the next month's first trading day is not in the data"
    ok14 = not any(k[0] == NOV for k in m14) and all(w.endswith(cut) and "daily source" not in w for w in r14.values())
    print("    T14: D5 reasons for 2026-11 with the days ending 2026-11-30: %d; reasons %s" % (
        sum(1 for k in m14 if k[0] == NOV), sorted(set(r14.values()))[:2]))
    check("T14 holding cut first: f(2026-12) not in the ^GSPC dates -> the holding-cut reason only, no D5 text", ok14)
    # ---- T11
    ev_e = _ev(base, {s.name: "2026-11-23" for s in SRC.series_list() if s.group == "fed"}, days)
    me = SRC.line_reasons(res, ev_e, lines)
    c1 = RC.compute_returns(res, dm, gr, True, [], [], d5=me)
    rows1, _a, _r = RC.returns_update([], c1, "t1", RC.D5_VERSION)
    c2 = RC.compute_returns(res, dm, gr, True, rows1, [], d5={})
    rows2, _a2, res2 = RC.returns_update(rows1, c2, "t2", RC.D5_VERSION)
    new2 = rows2[len(rows1):]
    held1 = sorted({k for k in me if k[0] == NOV})
    ok_a = sorted((r[0], r[2]) for r in new2) == held1 and all(
        r[1].endswith("-restated") and r[4] == RC.OFFICIAL and r[5] == "" for r in new2) and all(
        base_status[k] == RC.OFFICIAL for k in held1)
    c1b = RC.compute_returns(res, dm, gr, True, rows1, [], d5=me)
    rows1b, _a, _r = RC.returns_update(rows1, c1b, "t1b", RC.D5_VERSION)
    ok_b = rows1b == rows1
    rows0, _a, _r = RC.returns_update([], comp0, "t0", RC.D5_VERSION)
    c3 = RC.compute_returns(res, dm, gr, True, rows0, [], d5=me)
    rows3, _a, _r = RC.returns_update(rows0, c3, "t3", RC.D5_VERSION)
    ok_c = rows3 == rows0
    ev_x = _ev(base, {s.name: "2026-11-23" for s in SRC.series_list() if s.group == "fed" and s.name != "DEXUSEU"},
               days)
    mx = SRC.line_reasons(res, ev_x, lines)
    c4 = RC.compute_returns(res, dm, gr, True, rows1, [], d5=mx)
    rows4, _a, res4 = RC.returns_update(rows1, c4, "t4", RC.D5_VERSION)
    changed = sorted(k for k in held1 if me.get(k) != mx.get(k))
    c4b = RC.compute_returns(res, dm, gr, True, rows4, [], d5=mx)
    rows4b, _a, _r = RC.returns_update(rows4, c4b, "t4b", RC.D5_VERSION)
    ok_d = sorted(res4) == changed and len(changed) > 0 and rows4b == rows4 and all(
        RC.newest(rows4)[k][5].endswith(mx[k]) for k in changed if k in mx)
    print("    T11: held on the 4th %d rows -> on the 10th %d restated rows, official, reason empty: %s; same early state "
          "again adds %d rows; unchanged official rows stay official: %s; early set changed (DEXUSEU complete) -> %d "
          "rows restated once, a repeat adds %d" % (len(held1), len(new2), ok_a, len(rows1b) - len(rows1), ok_c,
                                                    len(res4), len(rows4b) - len(rows4)))
    check("T11 A1 / A2: held on the 4th, complete on the 10th -> one '-restated' row per held line, official, reason "
          "empty; the same early state twice -> no row; an official row whose value has not moved stays official when "
          "a later run finds a series early; a held row whose early set changes is restated once with the new reason",
          ok_a and ok_b and ok_c and ok_d)
    # ---- T7
    ev7 = _ev(base, {}, days)
    dead = [r for r in ev7["rows"] if r["series"].group == "eia"]
    ok_dead = len(dead) == 16 and all(r["states"][NOV]["state"] == "dead" for r in dead) and not any(
        "dead" in w for w in SRC.line_reasons(res, ev7, lines).values())
    raw7 = os.path.join(base, "research", "eia_cl2.xls")
    keep = open(raw7, "rb").read()
    try:
        x = pd.read_excel(raw7, sheet_name="Data 1", header=2)
        import openpyxl
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Data 1"
        ws.append(["Back to Contents", "Data 1: NYMEX Futures Prices"])
        ws.append(["Sourcekey", "RCLC2"])
        ws.append(["Date", "Cushing, OK Crude Oil Future Contract 2 (Dollars per Barrel)"])
        for d, v in zip(pd.to_datetime(x.iloc[:, 0], errors="coerce"), x.iloc[:, 1]):
            if pd.notna(d):
                ws.append([d.to_pydatetime(), float(v) if pd.notna(v) else None])
        ws.append([pd.Timestamp("2024-04-08").to_pydatetime(), 86.5])
        wb.save(raw7)
        ev7b = _ev(base, {}, days)
        m7 = SRC.line_reasons(res, ev7b, lines)
        holders = [ln for ln in lines if "cm_wti" in SRC.held_markets(ln, NOV, res)]
        fl7 = SRC.health_flags(ev7b, dm, m7, RC.NAMES)
        ok_rev = bool(holders) and all("dead source revived: eia_cl2.xls" in m7.get((NOV, ln), "") for ln in holders) \
            and not any("dead source" in w for (t, ln), w in m7.items() if "cm_wti" not in SRC.held_markets(ln, t, res)) \
            and [f["level"] for f in fl7 if f["id"] == "dead_source"] == ["on"]
    finally:
        open(raw7, "wb").write(keep)
    print("    T7: 16 EIA files dead and ignored: %s; eia_cl2 with a date after 2024-04-05 -> held lines holding cm_wti "
          "in 2026-11 %s, flag dead_source 'on': %s" % (ok_dead, holders, ok_rev))
    check("T7 dead list: EIA files ending 2024-04-05 ignored; one with a later date -> 'dead source revived: "
          "eia_cl2.xls' for the lines holding cm_wti, flag dead_source 'on'", ok_dead and ok_rev)
    # ---- C-S1b A1: earlier rows official with the same values, the run then finds the 17 Fed files early
    fed = {s.name: "2026-11-23" for s in SRC.series_list() if s.group == "fed"}
    eve = _ev(base, fed, days)
    mfe = SRC.line_reasons(res, eve, lines)
    rows_a, _x, _y = RC.returns_update([], comp0, "t0", RC.D5_VERSION)
    c_a = RC.compute_returns(res, dm, gr, True, rows_a, [], d5=mfe)
    rows_b, add_b, res_b = RC.returns_update(rows_a, c_a, "t1", RC.D5_VERSION)
    held_b = SRC.held_pairs(mfe, rows_b, RC.HELD)
    fl_b = [f for f in SRC.health_flags(eve, dm, mfe, RC.NAMES, held=held_b) if f["id"] == "early_source"]
    rows_h, _x, _y = RC.returns_update([], RC.compute_returns(res, dm, gr, True, [], [], d5=mfe), "t2", RC.D5_VERSION)
    held_h = SRC.held_pairs(mfe, rows_h, RC.HELD)
    ok_b = sum(1 for k in mfe if k[0] == NOV) == len(ENGINE) == 8 and not add_b and not res_b and held_b == set() and \
        len(fl_b) == 1 and fl_b[0]["level"] == "waiting" and "recorded as held" not in fl_b[0]["text"] and \
        "No result is held for this: the results concerned were already on record as official and their values have " \
        "not changed, so they stay official." in fl_b[0]["text"] and "up to 2026-11-23" in fl_b[0]["text"] and \
        "restated when the data are complete" in fl_b[0]["text"] and held_h == {k for k in mfe if k[0] == NOV}
    print("    C-S1b: D5 map pairs for 2026-11 %d; rows added %d, restated %d; pairs held after the run %d (without earlier "
          "rows %d); flag %r" % (sum(1 for k in mfe if k[0] == NOV), len(add_b), len(res_b), len(held_b), len(held_h),
                                 fl_b[0]["text"][-330:] if fl_b else None))
    check("C-S1b early_source flag under A1 (the checker's inproc.py world): 8 D5 map pairs (the 8 engine lines; 7 before "
          "'risk2'), 0 rows held (official rows "
          "with unchanged values stay official) -> the flag names the early Fed series with their last date and says "
          "in plain words that no result is held; level 'waiting'; with no earlier rows the same pairs are held", ok_b)
    # ---- C-S2 a missing file (DEXUSEU.csv) and a header-only file (D_GC_F.csv) count as EARLY, and STALE
    raw_s2 = GS._copy(base, os.path.join(tmp, "s2"))
    for p in raw_files(raw_s2, "DEXUSEU.csv"):
        os.remove(p)
    open(os.path.join(raw_s2, "research", "D_GC_F.csv"), "w").write("date,value\n")
    ev2 = _ev(raw_s2, {}, days)
    st2 = {r["series"].name: r for r in ev2["rows"] if r["series"].name in ("DEXUSEU", "D_GC_F")}
    m2 = SRC.line_reasons(res, ev2, lines)
    comp2 = RC.compute_returns(res, dm, gr, True, d5=m2)
    mk2 = set(st2["DEXUSEU"]["series"].markets) | set(st2["D_GC_F"]["series"].markets)
    ok2 = all(r["last"] is None and all(v["state"] == "early" and v["stale"] and not v["has_f0"]
                                        for v in r["states"].values()) for r in st2.values())
    bad2 = []
    for mm, ln, _v, stt, why in comp2:
        if ln in RC.EXTRA:
            if stt != RC.OFFICIAL:
                bad2.append((mm, ln, stt))
            continue
        want = ln in ENGINE or bool(SRC.held_markets(ln, mm, res) & mk2)
        if (stt == RC.HELD) != want or (want and not ("DEXUSEU" in why or "D_GC_F" in why)):
            bad2.append((mm, ln, stt))
    holders2 = sorted({ln for mm, ln, _v, stt, _w in comp2 if ln not in ENGINE and ln not in RC.EXTRA and stt == RC.HELD})
    fl2 = [f for f in SRC.health_flags(ev2, dm, m2, RC.NAMES) if f["id"] == "early_source"]
    print("    C-S2: DEXUSEU (no file) and D_GC_F (header only): states %s; card lines held for them %s; rows not as "
          "expected %s; flag %s" % ({k: [v["state"] for v in r["states"].values()] for k, r in st2.items()}, holders2,
                                    bad2, [f["level"] for f in fl2]))
    check("C-S2 a missing series file (DEXUSEU.csv) and a header-only one (D_GC_F.csv) are EARLY and STALE in every live "
          "month: the lines that held their markets are held (every engine line too: no data on or after f(t)), S&P "
          "500 and cash official, flag early_source level 'on'",
          ok2 and not bad2 and [f["level"] for f in fl2] == ["on"])
    # ---- T4 (b): Japan's two files are one series
    raw4 = GS._copy(base, os.path.join(tmp, "t4"))
    jp = os.path.join(raw4, "research", "cb_jp_jgb_all.csv")
    cut_after(jp, "2026-11-30")
    hdr = next(ln for ln in open(jp, encoding="utf-8", errors="replace").read().splitlines()
               if ln.split(",")[0].strip().lower() == "date")
    last = [ln for ln in open(jp, encoding="utf-8", errors="replace").read().splitlines() if ln.strip()][-1]
    open(os.path.join(raw4, "research", "cb_jp_jgb_recent.csv"), "w").write(
        hdr + "\n" + "\n".join("2026/12/%d,%s" % (d, last.split(",", 1)[1]) for d in (1, 2, 3)) + "\n")
    ev4 = _ev(raw4, {}, days)
    jpr = {r["series"].name: r for r in ev4["rows"] if r["series"].name.startswith("cb_daily JP")}
    ok4b = all(r["states"][NOV]["state"] == "complete" for r in jpr.values()) and \
        all(str(r["last"].date()) == "2026-12-03" for r in jpr.values())
    return ok4b, {k: str(v["last"].date()) for k, v in jpr.items()}


# =====================================================================================================================
# pure and frozen-input tests (T4 (a), T6, T8, T9, T12 (a, b), T15)
# =====================================================================================================================
def _main_drop(argv, drop=()):
    """record.main in-process (stdout and stderr captured) with the method before D4 replaced by the D4 run itself (as
    gm_store_smoke._record 'no_old') and the (file, month) rows in `drop` removed from the store's append plan.
    -> (rc, stdout, rows the plan held before the drop)."""
    from tools.gm_live import record as RC
    from tools.gm_live import store as STm
    cap = {}
    o_rl, o_old, o_ap = RC.run_lines, RC.d4_old_method, STm.append_plan

    def rl(*a, **k):
        r = o_rl(*a, **k)
        cap["last"] = r
        return r

    def ap(*a, **k):
        rows, op = o_ap(*a, **k)
        cap.setdefault("plan", []).extend(rows)
        return [r for r in rows if (r[0], r[1]) not in set(drop)], op
    RC.run_lines = rl
    RC.d4_old_method = lambda *a, **k: (cap["last"], [])
    STm.append_plan = ap
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = RC.main(argv)
    finally:
        RC.run_lines, RC.d4_old_method, STm.append_plan = o_rl, o_old, o_ap
    return rc, buf.getvalue(), cap.get("plan", [])


FAIL_TXT = "This run recorded nothing (the positions check failed) and published no new positions."


def extra_runs(check, tmp, card, base):
    """C-S1c and C-R1a (positions gate FAIL with --d5) and C-S4 (the invariant's item 8 skip set): three more record
    runs."""
    # ---- C-S1c gate FAIL: nothing recorded, so the flag must not say that results are recorded as held
    st = os.path.join(tmp, "store_x")
    ST.seed(CACHE, st, "2026-12-12 seed")
    rawf = GS.real_world(os.path.join(tmp, "raw_fail_d5"), card, fail=True)
    outf = os.path.join(tmp, "out_fail_d5")
    rc, txt, _p = _main_drop([outf, "--raw", rawf, "--store", GS._copy(st, os.path.join(tmp, "st_f")), "--today",
                              "2026-12-11", "--no-risk", "--run-id", "t", "--d5"])
    status = open(os.path.join(outf, "status.md"), encoding="utf-8").read() if os.path.exists(
        os.path.join(outf, "status.md")) else ""
    flf = [f for f in json.load(open(os.path.join(outf, "health.json")))["flags"] if f["id"] == "early_source"] \
        if os.path.exists(os.path.join(outf, "health.json")) else []
    ok_f = rc == 0 and "## Result: FAIL - nothing written" in status and len(flf) == 1 and \
        FAIL_TXT in flf[0]["text"] and "recorded as held" not in flf[0]["text"] and \
        "stay as they are" not in flf[0]["text"] and "no result is held" not in flf[0]["text"].lower() and \
        "running count of rule changes made after a result: 14" in status and \
        (not os.path.exists(os.path.join(outf, "returns.csv")) or _rows(outf) == []) and \
        not os.path.exists(os.path.join(outf, "d4_append.csv"))
    print("    C-S1c: exit %s | %s | flag %s" % (rc, [ln for ln in status.splitlines() if ln.startswith("## Result")][:1],
                                                [(f["level"], f["text"][-260:]) for f in flf]))
    check("C-S1c positions gate FAIL with --d5, no earlier held rows: nothing recorded (no returns row, nothing to "
          "store); the early_source flag says this run recorded nothing and published no new positions, lists no row "
          "and never says 'recorded as held' or 'no result is held'; count 14", ok_f)
    # ---- C-R1a gate FAIL with rows held by EARLIER runs on the record (recheck R1): their reasons are not the text this
    # run would write (other series), so they must be read from the record itself
    from tools.gm_live import record as RC
    outa = os.path.join(tmp, "out_fail_d5_held")
    os.makedirs(outa)
    t0, tl = "2026-12-07 03:46", "gm_live-2.5.1-d4"
    d5o = "daily source not complete for %s (needs data dated %s or later): %s"
    planted = [
        ["2026-10", "live", "trend", "0.01000000", RC.OFFICIAL, "", t0, tl],
        ["2026-10", "live", "econ", "0.01000000", RC.HELD, d5o % ("2026-10", "2026-11-02", "DGS2"), t0, tl],
        ["2026-11", "live", "book", "0.00100000", RC.HELD, d5o % ("2026-11", "2026-12-01", "DGS10, DGS2"), t0, tl],
        ["2026-11", "live", "value", "0.00200000", RC.HELD, "held without a return in 2026-11: cm_cattle; " +
         d5o % ("2026-11", "2026-12-01", "DGS5"), t0, tl],
        ["2026-11", "live", "carry", "0.00300000", RC.HELD, "held without a return in 2026-11: cm_cattle", t0, tl],
        ["2026-11", "live", "trend", "0.00400000", RC.HELD, d5o % ("2026-10", "2026-11-02", "DGS2"), t0, tl],
        ["2026-10", "live-restated", "econ", "0.01100000", RC.OFFICIAL, "", "2026-12-10 22:17", tl]]
    RC.write_returns(os.path.join(outa, "returns.csv"), planted)
    ret_before = open(os.path.join(outa, "returns.csv"), "rb").read()
    st_a = GS._copy(st, os.path.join(tmp, "st_fa"))
    st_sha = GS.tree_sha(st_a)
    rca, txta, _p = _main_drop([outa, "--raw", GS._copy(rawf, os.path.join(tmp, "raw_fail_d5_held")), "--store", st_a,
                                "--today", "2026-12-11", "--no-risk", "--run-id", "t", "--d5"])
    status_a = open(os.path.join(outa, "status.md"), encoding="utf-8").read() if os.path.exists(
        os.path.join(outa, "status.md")) else ""
    fla = [f for f in json.load(open(os.path.join(outa, "health.json")))["flags"] if f["id"] == "early_source"] \
        if os.path.exists(os.path.join(outa, "health.json")) else []
    want_a = FAIL_TXT + " Results recorded earlier as held, not verified, because of late daily data stay as they are " \
        "(November 2026: Macro book, Value)."
    ok_a = rca == 0 and "## Result: FAIL - nothing written" in status_a and \
        "D4 item 11 (b): positions gate FAIL - nothing recorded, nothing appended" in txta and \
        open(os.path.join(outa, "returns.csv"), "rb").read() == ret_before and \
        not os.path.exists(os.path.join(outa, "ledger.csv.gz")) and \
        not os.path.exists(os.path.join(outa, "d4_append.csv")) and GS.tree_sha(st_a) == st_sha and len(fla) == 1 and \
        want_a in fla[0]["text"] and "no result is held" not in fla[0]["text"].lower() and \
        "recorded as held, not verified (" not in fla[0]["text"]
    print("    C-R1a: exit %s | returns.csv unchanged %s | store unchanged %s | flag %r" % (
        rca, open(os.path.join(outa, "returns.csv"), "rb").read() == ret_before, GS.tree_sha(st_a) == st_sha,
        fla[0]["text"][fla[0]["text"].find("This run"):][:330] if fla else None))
    check("C-R1a positions gate FAIL with --d5 while earlier runs' D5-held rows stand (reasons naming other series): "
          "nothing written (returns.csv byte-identical, no ledger, store unchanged, D4 item 11 (b) line); the flag says "
          "the run recorded nothing and published no new positions and lists exactly the pairs whose newest row is held "
          "with an early-source reason for its own month (November 2026: Macro book, Value); never 'no result is held'",
          ok_a)
    # ---- C-S4 a settled kind F month whose daily file is complete (so not waiting) dropped from the plan: the
    # invariant must fire (the item 8 skip covers waiting months only), the run ends ERROR and records nothing
    out4 = os.path.join(tmp, "out_s4")
    drop = (("Y_GC_F.csv", "2026-11"),)
    rc4, txt4, plan4 = _main_drop([out4, "--raw", GS._copy(base, os.path.join(tmp, "raw_s4")), "--store",
                                   GS._copy(st, os.path.join(tmp, "st_s4")), "--today", "2026-12-04", "--run-id", "t",
                                   "--d5"], drop)
    status4 = open(os.path.join(out4, "status.md"), encoding="utf-8").read() if os.path.exists(
        os.path.join(out4, "status.md")) else ""
    ch4 = json.load(open(os.path.join(out4, "changes.json"))) if os.path.exists(os.path.join(out4, "changes.json")) else {}
    in_plan = [r for r in plan4 if (r[0], r[1]) in drop]
    ok4 = rc4 == 2 and in_plan and in_plan[0][3] == ST.DAILY and "## Result: ERROR - nothing written" in status4 and \
        "D4 invariant failed" in status4 and "Y_GC_F.csv 2026-11" in status4 and ch4.get("error") is True and \
        not ch4.get("returns") and not os.path.exists(os.path.join(out4, "returns.csv")) and \
        not os.path.exists(os.path.join(out4, "d4_append.csv"))
    print("    C-S4: Y_GC_F.csv 2026-11 in the plan before the drop %s; exit %s; status %s" % (
        [r[:4] for r in in_plan], rc4, [ln for ln in status4.splitlines() if "invariant" in ln or "Result" in ln][:2]))
    check("C-S4 item 8 skip set: with --store --d5, a settled kind F month with a complete daily file (Y_GC_F.csv "
          "2026-11, daily close, not waiting) removed from the append plan -> the invariant fires, the run ends ERROR, "
          "no returns row, nothing to store", ok4)


def t_hole(check, tmp):
    """C-S3: item 8 as registered lets the store hold t+1 while t waits (the checker's hole.py world)."""
    from tools.gm_live import record as RC
    w = GS.World(tmp, end="2027-01-06")
    st = GS._seeded(tmp, w)
    prev0 = os.path.join(tmp, "prev0")
    shutil.copytree(st, prev0)
    today = pd.Timestamp("2027-01-06")
    days = w.days
    le = "Y_LE_F.csv"
    raw = w.fresh(os.path.join(tmp, "raw"))
    w.write_d(raw, le, cut="2026-11-30")                        # ends before f(2026-12) = 2026-12-01
    rb = ST.rebuild(raw, st, raw + "_fresh", days)
    waiting = {}
    plan, _o = ST.append_plan(ST.load(st), rb, {}, days, today, "t", d5=True, waiting=waiting)
    src = {str(m): v[1] for m, v in rb["files"][le]["new"].items()}
    skip = {(n, m) for n, ms in waiting.items() for m in ms}
    inv1 = ST.invariant(ST.after_append(ST.load(st), plan), ST.used_values(rb, {}), ["2026-11", "2026-12"], days, today,
                        skip=skip)
    before = ST.load(st)
    ST.apply_append(st, plan)
    v1 = ST.verify(st, prev0)
    held1 = sorted(m for m in ST.load(st)[le] if m >= "2026-10")
    # D5 on the same daily file: a line that held cattle into 2026-11 and 2026-12 is held in both months
    dl = os.path.join(raw, "research", ST.daily_name(le))
    obs = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(dl)["date"]))
    ser = SRC.Series("D_LE_F", "yahoo", [ST.daily_name(le)], ["cm_cattle"], "LE=F", lambda: obs)
    ev = SRC.evaluate([ser], days, today, [P_("2026-11"), P_("2026-12")])
    idx = pd.period_range("2026-09", "2026-12", freq="M")
    pos_hold = pd.DataFrame({"cm_cattle": [1.0] * 4, "fx_eur": [0.5] * 4}, index=idx)
    pos_none = pd.DataFrame({"cm_cattle": [0.0] * 4, "fx_eur": [0.5] * 4}, index=idx)
    fake = {"runs": {"trend": {"pos": pos_hold}, "carry": {"pos": pos_none}},
            "card": {"pos": {"c3r2": pos_none}, "held": {"card 4 R1": pd.Series(False, index=idx)}}}
    m = SRC.line_reasons(fake, ev, ["trend", "c3r2"])
    held_ok = sorted(m) == [("2026-11", "trend"), ("2026-12", "trend")]
    # the next run with the complete daily file appends 2026-11 from the daily close and changes no stored value
    prev1 = os.path.join(tmp, "prev1")
    shutil.copytree(st, prev1)
    raw2 = w.fresh(os.path.join(tmp, "raw2"))
    rb2 = ST.rebuild(raw2, st, raw2 + "_fresh", days)
    w2 = {}
    plan2, _o2 = ST.append_plan(ST.load(st), rb2, {}, days, today, "t2", d5=True, waiting=w2)
    inv2 = ST.invariant(ST.after_append(ST.load(st), plan2), ST.used_values(rb2, {}), ["2026-11", "2026-12"], days,
                        today, skip=set())
    mid = ST.load(st)
    ST.apply_append(st, plan2)
    v2 = ST.verify(st, prev1)
    after = ST.load(st)
    unchanged = all(after[n][mm] == r for n, rows in mid.items() for mm, r in rows.items())
    le_new = [r for r in plan2 if r[0] == le]
    ok = src.get("2026-11") == ST.DAILY and src.get("2026-12") == ST.BAR and waiting == {le: ["2026-11"]} and \
        [r[1] for r in plan if r[0] == le] == ["2026-10", "2026-12"] and held1[-2:] == ["2026-10", "2026-12"] and \
        "2026-11" not in held1 and inv1 == [] and v1["added_rows"] == len(plan) and held_ok and \
        [(r[1], r[3]) for r in le_new] == [("2026-11", ST.DAILY)] and not w2 and inv2 == [] and \
        v2["added_rows"] == len(plan2) and unchanged and before[le].keys() <= after[le].keys()
    print("    C-S3: LE=F sources in the run %s; waiting %s; stored after run 1 %s; D5 holds %s; run 2 appends %s, other "
          "stored values unchanged %s; invariants %s / %s" % (src, waiting, held1, sorted(m), [(r[1], r[3]) for r in le_new],
                                                             unchanged, inv1, inv2))
    check("C-S3 item 8 as registered (no amendment): a kind F daily file ending before f(t+1) -> t (daily close) waits "
          "while t+1 (monthly bar, settled) is stored, so the store holds t+1 without t; a line that held the market is "
          "held for both months; the next run with the complete file appends t from the daily close and changes no "
          "stored value; append-only check and invariant pass at each step", ok)


def t4a(check, tmp, ok4b, jp_last):
    from tools.gm_live import live as L
    raw = GS._copy(CACHE, os.path.join(tmp, "t4a"))
    with contextlib.redirect_stdout(io.StringIO()):
        L.setup(raw)
    sl = SRC.series_list()
    files = SRC.series_files(sl)
    comp = ("cb_de_10y_m.csv", "cb_de_2y_m.csv", "cb_ca_yields_legacy.csv")
    from gm import daily as DL
    from gm import execution as EX
    days = EX.nyse_days(seal=None, gspc=DL.yahoo_daily("^GSPC"))
    a = SRC.evaluate([s for s in sl if s.group == "cb"], days, "2026-11-05", [P_("2026-09")])
    for f in comp:
        for p in raw_files(raw, f):
            cut_after(p, "2026-06-30")
    b = SRC.evaluate([s for s in sl if s.group == "cb"], days, "2026-11-05", [P_("2026-09")])
    same = [(r["last"], r["states"]) for r in a["rows"]] == [(r["last"], r["states"]) for r in b["rows"]]
    print("    T4: monthly companions in the series list: %s; cutting them changes the central-bank series: %s; Japan "
          "with the history file ending 2026-11-30 and the current-month file holding December: %s" % (
              [f for f in comp if f in files], not same, jp_last))
    check("T4 fallbacks: the monthly companions are not D5 series and cutting them before t holds nothing; Japan's "
          "history file ending on the last NYSE day of t with the current-month file holding f(t+1): complete",
          not [f for f in comp if f in files] and same and ok4b)


T6_FILES = ("research/D__GSPC.csv", "research/DEXUSEU.csv")   # the real files T6's second half reads


def t6(check):
    days = pd.bdate_range("2026-09-01", "2027-01-08")
    days = days[~days.isin(pd.to_datetime(["2026-12-25", "2027-01-01"]))]
    de = pd.DatetimeIndex([d for d in days if d <= pd.Timestamp("2027-01-04") and d != pd.Timestamp("2026-12-31")])
    de_nojan = de[de < pd.Timestamp("2027-01-01")]
    ca = pd.DatetimeIndex([d for d in days if d != pd.Timestamp("2026-09-30") and d <= pd.Timestamp("2026-10-01")])
    a = SRC.state_for(de, "2026-12", days)[0]
    b = SRC.state_for(de_nojan, "2026-12", days)[0]
    c = SRC.state_for(ca, "2026-09", days)[0]
    import frozen_store as FS                                    # risk2 live build, part E: the Fed / ^GSPC half of T6
    gone = FS.files_present(T6_FILES, CACHE)                     # reads two daily files of the frozen input store
    if gone:
        print("    T6: Germany without 31 Dec, with 4 Jan: %s; without January: %s; Canada without 30 Sep, with 1 Oct: "
              "%s (invented dates)" % (a, b, c))
        check("T6 local holidays, invented dates: complete once the source has passed the next month's first NYSE day "
              "(Germany 31 Dec / 4 Jan, Canada 30 Sep); held without any later date",
              a == "complete" and b == "early" and c == "complete")
        FS.not_run("T6 local holidays on the real files: the Fed's closed 31 Dec 2021 (DEXUSEU against the ^GSPC days)",
                   "not in cache/macro/raw: %s" % ", ".join(gone))
        return
    from tools.gm_live import live as L
    with contextlib.redirect_stdout(io.StringIO()):
        L.setup(CACHE)
    from gm import daily as DL
    from gm import execution as EX
    real = EX.nyse_days(seal=None, gspc=DL.yahoo_daily("^GSPC"))
    eu = SRC._idx(DL.fred_daily("DEXUSEU"))
    has31 = pd.Timestamp("2021-12-31") in eu
    d = SRC.state_for(eu, "2021-12", real)[0]
    d_cut = SRC.state_for(eu[eu <= pd.Timestamp("2021-12-31")], "2021-12", real)[0]
    print("    T6: Germany without 31 Dec, with 4 Jan: %s; without January: %s; Canada without 30 Sep, with 1 Oct: %s; "
          "Fed (DEXUSEU holds 2021-12-31: %s): December 2021 %s, %s with nothing after 2021-12-31" % (a, b, c, has31, d,
                                                                                                    d_cut))
    check("T6 local holidays: complete once the source has passed the next month's first NYSE day (Germany 31 Dec / "
          "4 Jan, Canada 30 Sep, the Fed's closed 31 Dec 2021); held without any later date",
          a == "complete" and b == "early" and c == "complete" and not has31 and d == "complete" and d_cut == "early")


def t15(check):
    days = pd.bdate_range("2026-12-28", "2027-01-08")
    days = days[days != pd.Timestamp("2027-01-01")]
    f = SRC.first_day(days, "2027-01")
    a = SRC.state_for(pd.DatetimeIndex(["2026-12-31"]), "2026-12", days)
    b = SRC.state_for(pd.DatetimeIndex(["2026-12-31", "2027-01-04"]), "2026-12", days)
    print("    T15: f(2027-01) from the ^GSPC dates with 1 January closed = %s; a series to 2026-12-31: %s; to 2027-01-04: "
          "%s" % (f.date(), a[0], b[0]))
    check("T15 calendar: f(t+1) read from the ^GSPC dates (1 January 2027 closed -> 2027-01-04)",
          str(f.date()) == "2027-01-04" and a[0] == "early" and b[0] == "complete" and str(a[1].date()) == "2027-01-04")


def t12ab(check, tmp):
    from tools.gm_live import record as RC
    want = (("## Result: PASS - new months recorded", "## Result: PASS - new months would be recorded (DRY RUN: nothing "
             "was recorded)"), ("- months added: ", "- months that would be added: "),
            (" (first recorded in this run)", " (would be recorded for the first time)"),
            ("- months restated (new rows appended, old rows kept): ", "- months that would be restated (new rows would be "
             "appended, old rows kept): "), ("- ledger rows in total: ", "- ledger rows in total if recorded: "),
            (". Ledger rows ", ". Ledger rows if recorded "), ("Nothing was added to the ledger.",
                                                               "Nothing would be added to the ledger."),
            ("no new decision was recorded", "no new decision would be recorded"),
            ("are recorded as held, not verified", "would be recorded as held, not verified"))
    check("T12 (a) --dry-run wording unchanged (DRY_WORDS as in gm_live-2.4.1-d4)", RC.DRY_WORDS == want)
    w = GS.World(tmp, end="2026-12-03")
    st = GS._seeded(tmp, w)
    raw = w.fresh(os.path.join(tmp, "raw"))
    le = "Y_LE_F.csv"
    w.write_d(raw, le, cut="2026-11-27")                      # one NYSE day before the month's last (Mon 30 Nov)
    days = w.days
    fr = raw + "_fresh"
    rb = ST.rebuild(raw, st, fr, days)
    today = pd.Timestamp("2026-12-03")
    p4, _o = ST.append_plan(ST.load(st), rb, {}, days, today, "t")
    waiting = {}
    p5, o5 = ST.append_plan(ST.load(st), rb, {}, days, today, "t", d5=True, waiting=waiting)
    rep = "\n".join(ST.report_lines(rb, p5, o5, "x", "y", d5_waiting=waiting))
    used = rb["files"][le]["new"].get(P_(NOV))
    in4 = [r for r in p4 if r[0] == le and r[1] == NOV]
    in5 = [r for r in p5 if r[0] == le and r[1] == NOV]
    inv = ST.invariant(ST.after_append(ST.load(st), p5), ST.used_values(rb, {}), [NOV], days, today,
                       skip={(n, m) for n, ms in waiting.items() for m in ms})
    ST.apply_append(st, p5)
    raw2 = w.fresh(os.path.join(tmp, "raw2"))
    rb2 = ST.rebuild(raw2, st, raw2 + "_fresh", days)
    w2 = {}
    p6, _o6 = ST.append_plan(ST.load(st), rb2, {}, days, today, "t", d5=True, waiting=w2)
    later = [r for r in p6 if r[0] == le and r[1] == NOV]
    print("    T12: LE=F November used in the run from the daily close of 2026-11-27 (%s); appended without D5 %s, with "
          "D5 %s, named open %s; invariant with the open month skipped %s; next run with the complete file appends %s" % (
              used[1] if used else None, bool(in4), bool(in5), waiting, inv, later))
    check("T12 (b) D4 with D5 item 8: a kind F daily file one NYSE day short is used in the run, NOT appended, named "
          "open; the next run with the complete file appends it",
          used is not None and used[1] == ST.DAILY and in4 and not in5 and waiting == {le: [NOV]} and
          "Y_LE_F.csv 2026-11" in rep and inv == [] and len(later) == 1 and later[0][3] == ST.DAILY and not w2)


# =====================================================================================================================
# T8 inventory, T9 map (frozen inputs)
# =====================================================================================================================
_TOK = re.compile(r"(?<![\d.])(\d{4})-(\d{2})(?:-(\d{2}))?(?![\d])|(?<![\d.])(\d{4})M(\d{2})(?![\d])|"
                  r"(?<![\d.])(\d{4})/(\d{1,2})/(\d{1,2})(?![\d])|(?<![\d.])(\d{1,2})[- ]([A-Z][a-z]{2})[- ](\d{4})(?![\d])")


def _tok_date(txt):
    m = _TOK.search(txt)
    if not m:
        return None
    g = m.groups()
    try:
        if g[0]:
            return pd.Timestamp(int(g[0]), int(g[1]), int(g[2] or 1))
        if g[3]:
            return pd.Timestamp(int(g[3]), int(g[4]), 1)
        if g[5]:
            return pd.Timestamp(int(g[5]), int(g[6]), int(g[7]))
        return pd.to_datetime("%s %s %s" % (g[8], g[9], g[10]), format="%d %b %Y")
    except (ValueError, TypeError):
        return None


def _per_month_max(path):
    """Largest number of DISTINCT dates in one calendar month (the first date-like text of each row: csv line,
    spreadsheet row, line of a text file in a zip; 6- or 8-digit dates as the first field of zipped French files);
    0 when no row holds a recognisable date."""
    dates = []
    try:
        if path.endswith((".xls", ".xlsx")):
            for _n, df in pd.read_excel(path, header=None, sheet_name=None).items():
                for row in df.itertuples(index=False):
                    for v in row:
                        d = pd.Timestamp(v) if isinstance(v, (pd.Timestamp,)) or (hasattr(v, "year") and
                                                                                   hasattr(v, "month")) else \
                            (_tok_date(v) if isinstance(v, str) else None)
                        if d is not None:
                            dates.append(d)
                            break
        elif path.endswith(".zip"):
            import zipfile
            with zipfile.ZipFile(path) as z:
                for n in z.namelist():
                    for ln in z.read(n).decode("latin-1").splitlines():
                        tok = (re.split(r"[,\s]+", ln.strip()) or [""])[0]
                        if re.fullmatch(r"\d{8}", tok):
                            dates.append(pd.Timestamp(tok))
                        elif re.fullmatch(r"\d{6}", tok) and 1 <= int(tok[4:]) <= 12:
                            dates.append(pd.Timestamp(int(tok[:4]), int(tok[4:]), 1))
        else:
            for ln in open(path, encoding="utf-8", errors="replace").read().splitlines():
                d = _tok_date(ln)
                if d is not None:
                    dates.append(d)
    except Exception:                                           # noqa: BLE001
        return 0
    dates = [d for d in dates if d is not None and not pd.isna(d)]
    if not dates:
        return 0
    s = pd.Series(pd.DatetimeIndex(dates).normalize().unique())
    return int(s.groupby(s.dt.to_period("M")).size().max())


def inventory_check(read, sl):
    """-> list of problems: a file read that is neither a D5 series file nor monthly (<= 3 distinct dates in every
    calendar month, at least one date read); plus the scope check of item 1."""
    files = SRC.series_files(sl)
    bad = ["scope: " + x for x in SRC.check_scope(sl)]
    for p in sorted(read):
        if not os.path.exists(p) or os.path.basename(p) in files:
            continue
        n = _per_month_max(p)
        if n == 0:
            bad.append("%s: no date read" % os.path.basename(p))
        elif n > 3:
            bad.append("%s: %d dated observations in one month, not a D5 series" % (os.path.basename(p), n))
    return bad


def t8(check, tmp):
    from tools.gm_live import live as L
    from tools.gm_live import record as RC
    from gm import panel as P
    from gm import daily as DL
    import zipfile
    raw = GS._copy(CACHE, os.path.join(tmp, "t8"))
    read = set()
    saved = [(P, "_csv", P._csv), (P, "_lines", P._lines), (DL, "_daily_csv", DL._daily_csv), (pd, "read_csv", pd.read_csv),
             (pd, "read_excel", pd.read_excel), (zipfile, "ZipFile", zipfile.ZipFile)]

    def wrap(fn, how):
        def w(*a, **k):
            if a and isinstance(a[0], str):
                p = a[0] if how == "path" else os.path.join(P.RD, a[0])
                read.add(os.path.abspath(p))
            return fn(*a, **k)
        return w
    try:
        P._csv = wrap(saved[0][2], "path")
        P._lines = wrap(saved[1][2], "name")
        DL._daily_csv = wrap(saved[2][2], "path")
        pd.read_csv = wrap(saved[3][2], "path")
        pd.read_excel = wrap(saved[4][2], "path")
        zipfile.ZipFile = wrap(saved[5][2], "path")
        with contextlib.redirect_stdout(io.StringIO()):
            M = L.setup(raw)
            RC.engine_lines(M, raw, None, risk=True)
    finally:
        for mod, name, fn in saved:
            setattr(mod, name, fn)
    sl = SRC.series_list()
    present = sorted(p for p in read if os.path.exists(p))
    bad = inventory_check(present, sl)
    if os.environ.get("D5_T8_LIST"):
        for p in present:
            print("      read %s %s" % (os.path.relpath(p, raw), "D5" if os.path.basename(p) in SRC.series_files(sl) else
                                        _per_month_max(p)))
    daily = sorted(os.path.basename(p) for p in present if os.path.basename(p) in SRC.series_files(sl))
    P.DEX["XYZ"] = ("DEXXYUS", False)
    try:
        open(os.path.join(raw, "research", "DEXXYUS.csv"), "w").write("date,value\n2026-10-01,1.0\n2026-10-02,1.1\n")
        bad_plant = inventory_check(present, SRC.series_list())
    finally:
        del P.DEX["XYZ"]
    mfile = os.path.join(raw, "research", "TB3MS.csv") if os.path.exists(os.path.join(raw, "research", "TB3MS.csv")) \
        else os.path.join(raw, "TB3MS.csv")
    open(mfile, "a").write("".join("2026-08-%02d,3.9\n" % d for d in range(3, 13)))
    bad_m = inventory_check(present, SRC.series_list())
    print("    T8: files read %d (present %d): D5 series files %d, monthly %d; problems %s; planted Fed currency -> %s; "
          "planted 10 rows in one month of TB3MS.csv -> %s" % (len(read), len(present), len(daily),
                                                                len(present) - len(daily), bad, bad_plant, bad_m))
    check("T8 inventory: every file an engine run reads (risk on) is a D5 series file or monthly (<= 3 dated "
          "observations in every month); a planted extra Fed currency and a monthly file with 10 rows in one month make "
          "the check fail", not bad and any("fed: 18" in x for x in bad_plant) and any("TB3MS" in x for x in bad_m))


def _cut_any(path, when):
    """Cuts a daily file after `when` (csv by its first field; Australia's history .xls is left: it ends in 2013)."""
    if path.endswith(".csv"):
        cut_after(path, when)


T9_NAME = "T9 map: the markets whose return R or next-day return R1 change in 2026-08 lie in the map"


def t9(check, tmp):
    import frozen_store as FS                                    # risk2 live build: precondition of T9 (referee M1)
    if not FS.gate(check, T9_NAME, FS.status(CACHE)):            # its "msci" world needs the licensed MSCI file and
        return                                                   # the frozen files: ABSENT -> NOT RUN, WRONG -> FAIL
    from tools.gm_live import live as L
    from gm import execution as EX
    t = P_("2026-08")

    def build(raw):
        with contextlib.redirect_stdout(io.StringIO()):
            M = L.setup(raw)
            R, _s, _f, _rf = M["P"].build()
            D = M["DL"].build()
            days = EX.nyse_days(seal=None, gspc=M["DL"].yahoo_daily("^GSPC"))
            R1, _fl = EX.k1_returns(R, D, days, seal=None)
        return R, R1

    def changed(a, b):
        out = set()
        for X, Y in ((a[0], b[0]), (a[1], b[1])):
            for k in set(X.columns) | set(Y.columns):
                x = X[k].get(t, np.nan) if k in X else np.nan
                y = Y[k].get(t, np.nan) if k in Y else np.nan
                if not ((x != x and y != y) or x == y):
                    out.add(k)
        return out
    with contextlib.redirect_stdout(io.StringIO()):
        L.setup(CACHE)
    sl = SRC.series_list()
    grp = {g: [s for s in sl if s.group == g] for g in ("fed", "treasury", "real", "cb")}
    mp = {g: set(m for s in v for m in s.markets) for g, v in grp.items()}
    base_dir = GS._copy(CACHE, os.path.join(tmp, "t9_base"))
    nom = GS._copy(CACHE, os.path.join(tmp, "t9_nomsci"))
    for p in raw_files(nom, "msci_manual_gross_local.csv"):
        os.remove(p)
    B = {"msci": build(base_dir), "nomsci": build(nom)}
    scen = (("fed", "msci", [f for s in grp["fed"] for f in s.files]), ("fed", "nomsci", [f for s in grp["fed"]
                                                                                       for f in s.files]),
            ("treasury", "msci", [f for s in grp["treasury"] for f in s.files]),
            ("cb", "msci", sorted({f for s in grp["cb"] for f in s.files})),
            ("real", "msci", [f for s in grp["real"] for f in s.files]),
            ("companions", "msci", ["cb_de_10y_m.csv", "cb_de_2y_m.csv", "cb_ca_yields_legacy.csv"]))
    expect = {("fed", "msci"): {"fx_eur", "fx_jpy", "fx_gbp", "fx_chf", "fx_aud", "fx_nzd", "fx_cad", "fx_sek", "fx_nok",
                                "fx_mxn", "fx_brl", "fx_krw", "fx_zar", "eq_eu_stoxx50"},
              ("fed", "nomsci"): mp["fed"], ("treasury", "msci"): {"bd_us_2y", "bd_us_5y", "bd_us_10y", "bd_us_30y",
                                                                   "sp_us_2s10s"},
              ("cb", "msci"): mp["cb"], ("real", "msci"): {"sp_us_breakeven10"}, ("companions", "msci"): set()}
    ok, notes = True, []
    for g, world, files in scen:
        src = base_dir if world == "msci" else nom
        d = GS._copy(src, os.path.join(tmp, "t9_%s_%s" % (g, world)))
        for f in files:
            for p in raw_files(d, f):
                _cut_any(p, "2026-08-24")
        ch = changed(B[world], build(d))
        sub = g == "companions" or ch <= mp[g]
        eq = ch == expect[(g, world)]
        ok = ok and sub and eq
        notes.append("%s/%s %d%s%s" % (g, world, len(ch), "" if sub else " NOT IN MAP %s" % sorted(ch - mp.get(g, set())),
                                      "" if eq else " expected %s got %s" % (sorted(expect[(g, world)]), sorted(ch))))
    print("    T9 (2026-08, cut after 08-24): " + "; ".join(notes) + " | map sizes fed %d, cb %d" % (len(mp["fed"]),
                                                                                                    len(mp["cb"])))
    check("T9 map: the markets whose return R or next-day return R1 change in 2026-08 lie in the map; Fed without MSCI "
          "exactly the 28 of the map, Fed with MSCI the 13 currencies + Euro Stoxx, Treasury bd_us_* + sp_us_2s10s, "
          "central banks the 11 of the map, DFII10 + T10YIE sp_us_breakeven10; the monthly companions nothing",
          ok and len(mp["fed"]) == 28 and len(mp["cb"]) == 11)


def run(check):
    tmp = tempfile.mkdtemp(prefix="gm_sources_")
    try:
        t6(check)
        t15(check)
        t12ab(check, os.path.join(tmp, "t12"))
        t_hole(check, os.path.join(tmp, "hole"))
        if not GS._have_cache():
            for k in ("T1", "T2", "T3", "T4", "T5", "T7", "T8", "T10", "T11", "T12 (c)", "T13", "T14"):
                check("%s SKIP (no frozen inputs)" % k, True)
            import frozen_store as FS                            # referee M2: T9 is named NOT RUN, not a SKIP
            if FS.gate(check, T9_NAME, FS.status(CACHE)):
                check(T9_NAME + " [store CORRECT but the D4 store files are absent]", False)
            return
        t8(check, tmp)
        t9(check, tmp)
        card = GS._card_files()
        if card is None:
            for k in ("T1", "T2", "T3", "T4", "T5", "T7", "T10", "T11", "T12 (c)", "T13", "T14"):
                check("%s SKIP (card input files of commit 264d0a2 not in git)" % k, True)
            return
        R, base = runs(check, tmp, card)
        if not all(v["rc"] == 0 for v in R.values()):
            return
        ok4b, jp = cheap(check, tmp, R, base)
        t4a(check, tmp, ok4b, jp)
        extra_runs(check, tmp, card, base)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    fails = []

    def _check(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)
    run(_check)
    import frozen_store as FS
    print(FS.final_line(fails).replace("ALL TESTS PASSED", "GM SOURCES SMOKE OK", 1) if not fails else
          "GM SOURCES SMOKE FAILED: %d" % len(fails) + FS.summary_suffix())
    sys.exit(1 if fails else 0)
