"""MONITOR_PROTOCOL part 4 (monitor-3.0.0; code forecasts-1.1.1) smoke test on INVENTED data and a FAKE model command only.
Prints FORECASTS SMOKE OK when every check passes.

    python3 tests/forecasts_smoke.py
"""
import copy
import csv
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import forecasts_fixtures as FX  # noqa: E402
from macro.forecasts import ai as AI, baselines as BL, cal as C, cycle as CY, data as D, events as E  # noqa: E402
from macro.forecasts import ledger as LG, read as RD, resolve as RS, scenario as SN, score as SC, sheet as SH  # noqa: E402

FAIL = []
N_OK = [0]
STUB = os.path.join(ROOT, "tests", "forecasts_stub_claude.py")


def check(name, cond, detail=""):
    if cond:
        N_OK[0] += 1
        print("  ok   " + name)
    else:
        FAIL.append(name)
        print("  FAIL " + name + ("  (%s)" % (detail,) if detail else ""))


EVENTS, SHA = E.load()
EV = {e["id"]: e for e in EVENTS["events"]}
SMAP = D.series_map(EVENTS)


# ================================================================== in-memory data for hand-worked cases
class FakeData:
    """Data with series given as {name: [(date, value)]} (cut applied like Data)."""

    def __init__(self, series, cut=None):
        self.s, self.cut = series, cut

    def rows(self, name):
        r = sorted(self.s.get(name, []))
        return [x for x in r if self.cut is None or x[0] <= self.cut]

    def freq(self, name):
        return SMAP[name][2]

    def daily(self, name):
        r = self.rows(name)
        return (np.array([C.to_int(d) for d, _ in r], dtype=np.int64), np.array([v for _, v in r], dtype=float))

    def monthly(self, name):
        return {D.mord(d): v for d, v in self.rows(name)}

    def last_date(self, name):
        r = self.rows(name)
        return r[-1][0] if r else None

    def gspc_days(self):
        return [d for d, _ in self.rows("GSPC")]


def bdays(start, n):
    out, d = [], start
    while len(out) < n:
        if C.is_nyse_projected(d):
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def ctx_of(series, cut=None):
    return RS.Ctx(FakeData(series, cut))


def one(ctx, eid, hl, i):
    ev = EV[eid]
    F = RS.freeze(ctx, ev, np.array([i]))
    return RS.outcome(ctx, ev, hl, np.array([i]), F)[0], F


def t_events_hash():
    print("events file and cards")
    check("events sha256 is the registered one", SHA == E.EVENTS_SHA256)
    tmp = tempfile.mkdtemp()
    p = os.path.join(tmp, "events_v1.json")
    b = open(E.EVENTS_PATH, "rb").read()
    open(p, "wb").write(b.replace(b"C1_POLICY_LOWER", b"C1_POLICY_LOWEX", 1))
    try:
        E.load(p)
        check("a changed events file stops ('EVENTS DIFFER')", False)
    except E.EventsDiffer as e:
        check("a changed events file stops ('EVENTS DIFFER')", "EVENTS DIFFER" in str(e))
    check("42 scored events, 27 logged only", len(EVENTS["events"]) == 42 and len(EVENTS["logged_only"]) == 27)
    for k in range(1, 6):
        t, h = E.card_text(k)
        c = E.card_cut(t)
        check("card %d: hash ok, cut starts at '## 2. ' and stops before '## 5. '" % k,
              c.startswith("## 2. ") and "## 5. " not in c and "## 4. " in c and "Independent check" not in c)
    check("logged-only questions per card 5/4/4/4/10",
          [len(E.logged_only_for(EVENTS, k)) for k in range(1, 6)] == [5, 4, 4, 4, 10])
    shutil.rmtree(tmp)


def t_clock():
    print("clock (4.3)")
    check("cycle grid: 2027-01-09 + 28 days", C.grid_saturday_for(dt.datetime(2027, 2, 6, 13, 23, tzinfo=dt.timezone.utc))
          == dt.date(2027, 2, 6))
    check("window holds the following Tuesday 23:59 UTC",
          C.grid_saturday_for(dt.datetime(2027, 1, 12, 23, 59, tzinfo=dt.timezone.utc)) == dt.date(2027, 1, 9))
    check("window closed on Wednesday", C.grid_saturday_for(dt.datetime(2027, 1, 13, 0, 1, tzinfo=dt.timezone.utc)) is None)
    check("cycle numbers count skipped ones", C.cycle_number(dt.date(2027, 3, 6), dt.date(2027, 1, 9)) == 3)
    days = bdays(dt.date(2027, 1, 4), 20)
    o, w = C.origin(days, dt.datetime(2027, 1, 16, 13, 23, tzinfo=dt.timezone.utc))
    check("origin = last ^GSPC date before the run's New York date", o == dt.date(2027, 1, 15) and not w)
    o2, w2 = C.origin([d for d in days if d <= dt.date(2027, 1, 11)],
                      dt.datetime(2027, 1, 16, 13, 23, tzinfo=dt.timezone.utc))
    check("origin waits when the last bar is more than 4 days old", w2)
    cal = C.Calendar(days)
    dl = C.late_deadline(cal, dt.date(2027, 1, 15))          # Monday 18 January 2027 = MLK day
    check("late deadline skips a Monday holiday (09:30 New York on Tuesday 2027-01-19)",
          dl == dt.datetime(2027, 1, 19, 14, 30, tzinfo=dt.timezone.utc), dl)
    cal2 = C.Calendar(bdays(dt.date(2025, 1, 2), 60))
    check("X: third Friday that is Good Friday moves to the NYSE day before (2025-04-17)",
          C.expiry_after(cal2, dt.date(2025, 3, 25)) == dt.date(2025, 4, 17))
    check("J and XM+1", C.jan15_after(cal2, dt.date(2025, 10, 3)) == dt.date(2026, 1, 15) and
          C.march_expiry_after(cal2, dt.date(2026, 1, 15)) == dt.date(2026, 3, 20))
    check("projected NYSE holidays 2027 (10)", len(C.nyse_holidays(2027)) == 10)


# ================================================================== event comparisons by hand
def t_events():
    print("event comparisons on hand-made series (4.6, events_v1.json)")
    ds = bdays(dt.date(2020, 1, 2), 400)
    flat = lambda v: [(d, v) for d in ds]   # noqa: E731
    base = {"GSPC": [(d, 100 + k * 0.1) for k, d in enumerate(ds)]}
    i = 300
    # level, up by +0.25 exactly
    s = dict(base, DGS10=[(d, 4.0 if k <= i else 4.25) for k, d in enumerate(ds)])
    c = ctx_of(s)
    check("C1_Y10_UP: 4.25 > 4.00 -> 1", one(c, "C1_Y10_UP", "4", i)[0] == 1.0)
    check("C2_Y10_UP25: a rise of exactly 0.25 counts (>= 0.25)", one(c, "C2_Y10_UP25", "4", i)[0] == 1.0)
    s2 = dict(base, DGS10=[(d, 4.0 if k <= i else 4.24) for k, d in enumerate(ds)])
    check("C2_Y10_UP25: 0.24 -> 0", one(ctx_of(s2), "C2_Y10_UP25", "4", i)[0] == 0.0)
    # value rule: a gap longer than 5 days -> missing -> not computable
    s3 = dict(base, DGS10=[(d, 4.0) for k, d in enumerate(ds) if not (i + 14 <= k <= i + 21)])
    check("value older than 5 days is missing (outcome NaN)", np.isnan(one(ctx_of(s3), "C1_Y10_UP", "4", i)[0]))
    # TR comparison
    s4 = dict(base, SPY=[(d, 100 * (1.001 ** k)) for k, d in enumerate(ds)], SHY=flat(50.0))
    check("C1_SPY_GT_SHY: rising SPY beats flat SHY", one(ctx_of(s4), "C1_SPY_GT_SHY", "13", i)[0] == 1.0)
    # net liquidity, weekly series with 8-day age
    wed = [d for d in (ds[0] + dt.timedelta(days=k) for k in range(600)) if d.weekday() == 2]
    s5 = dict(base, WALCL=[(d, 1000.0 + k) for k, d in enumerate(wed)], WTREGEN=[(d, 100.0) for d in wed],
              RRPONTSYD=flat(0.5))
    check("C1_NETLIQ_UP: N = WALCL - WTREGEN - 1000 x RRP rises", one(ctx_of(s5), "C1_NETLIQ_UP", "4", i)[0] == 1.0)
    # leaders: two of three 20% or more below their 252-day high at o+h
    lead = {}
    for nm, drop in (("ITB", 0.25), ("IYT", 0.20), ("XRT", 0.05)):
        lead[nm] = [(d, 100.0 if k <= i else 100.0 * (1 - drop)) for k, d in enumerate(ds)]
    c6 = ctx_of(dict(base, **lead))
    check("C1_LEADERS_DOWN: ITB -25%, IYT exactly -20%, XRT -5% -> count 2 -> 1",
          one(c6, "C1_LEADERS_DOWN", "4", i)[0] == 1.0)
    # CPI: q(m_h) > q(m_0), m_d by the lag of 15 days; not asked when m_h = m_0
    months = [dt.date(2019 + (k // 12), k % 12 + 1, 1) for k in range(30)]
    cpi = [(m, 100 * 1.002 ** k * (1.01 if m >= dt.date(2021, 2, 1) else 1)) for k, m in enumerate(months)]
    s7 = dict(base, CPILFENS=cpi)
    c7 = ctx_of(s7)
    io = next(k for k, d in enumerate(ds) if d >= dt.date(2021, 2, 10))       # Jan 2021 counts only from Feb 15
    v, F = one(c7, "C1_CORE_CPI_UP", "4", io)
    check("CPI m_0 by the 15-day lag (origin 2021-02-10 -> m_0 = 2020-12)", D.mstr(int(F["m0"][0])) == "2020-12")
    check("CPI m_h at 4 weeks = 2021-01, asked", D.mstr(int(F["mh_4"][0])) == "2021-01" and bool(F["asked"]["4"][0]))
    II = np.arange(60, len(ds) - 30)
    FF = RS.freeze(c7, EV["C1_CORE_CPI_UP"], II)
    match = all(bool(FF["asked"][hl][k]) == (FF["mh_" + hl][k] != FF["m0"][k]) for hl in ("4", "13") for k in range(len(II)))
    check("CPI asked at a horizon exactly when m_h differs from m_0 (4.6 item 5), and not asked somewhere (%d origins)"
          % int((~FF["asked"]["4"]).sum()), match and (~FF["asked"]["4"]).sum() > 0)
    mv = c7.mo("CPILFENS")
    q = lambda m: 100 * (mv[m] / mv[m - 12] - 1)   # noqa: E731
    check("C1_CORE_CPI_UP outcome = q(m_h) > q(m_0) by hand", v == float(q(int(F["mh_4"][0])) > q(int(F["m0"][0]))))
    # weekly correlation: IEF = SPY (perfectly correlated) -> 1
    spy = [(d, 100 * np.exp(0.01 * np.sin(k))) for k, d in enumerate(ds)]
    c8 = ctx_of(dict(base, SPY=spy, IEF=spy))
    check("C2_STOCK_BOND_CORR_W: identical series -> correlation 1 > 0", one(c8, "C2_STOCK_BOND_CORR_W", "13", i)[0] == 1.0)
    neg = [(d, 100 * np.exp(-0.01 * np.sin(k))) for k, d in enumerate(ds)]
    check("C3_STOCK_BOND_CORR_D: mirrored series -> 0", one(ctx_of(dict(base, SPY=spy, IEF=neg)), "C3_STOCK_BOND_CORR_D",
                                                         "4", i)[0] == 0.0)
    # VIX max over (o, o+h]
    vix = [(d, 20.0 if k != i + 5 else 26.0) for k, d in enumerate(ds)]
    check("C3_VIX_ABOVE25: one day at 26 inside the window -> 1", one(ctx_of(dict(base, VIXCLS=vix)), "C3_VIX_ABOVE25",
                                                                    "4", i)[0] == 1.0)
    vix2 = [(d, 20.0 if k != i else 30.0) for k, d in enumerate(ds)]
    check("C3_VIX_ABOVE25: the origin day itself is outside (o, o+h] -> 0",
          one(ctx_of(dict(base, VIXCLS=vix2)), "C3_VIX_ABOVE25", "4", i)[0] == 0.0)
    # falls
    g = [(d, 100.0) for d in ds]
    g[i + 5] = (ds[i + 5], 103.0)
    g[i + 9] = (ds[i + 9], 99.8)
    check("C4_FALL3_IN_4W: 103 -> 99.8 is a 3.1% fall -> 1", one(ctx_of({"GSPC": g}), "C4_FALL3_IN_4W", "4", i)[0] == 1.0)
    check("C2_SPX_DOWN4: flat -> 0", one(ctx_of({"GSPC": g}), "C2_SPX_DOWN4", "4", i)[0] == 0.0)
    # expiry windows
    gx = [(d, 100.0 + (1 if d >= dt.date(2021, 7, 16) else 0)) for d in ds]
    cx = ctx_of({"GSPC": gx})
    ix = next(k for k, d in enumerate(ds) if d == dt.date(2021, 7, 1))
    v, F = one(cx, "C4_UP_TO_EXPIRY", "to X", ix)
    check("X = 2021-07-16 (third Friday) and GSPC(X) > GSPC(o) -> 1",
          C.to_date(int(F["X"][0])) == dt.date(2021, 7, 16) and v == 1.0)
    v2, F2 = one(cx, "C4_DOWN_AFTER_EXPIRY", "X to X+5", ix)
    check("X+5 = 2021-07-23; flat after X -> 0", C.to_date(int(F2["X5"][0])) == dt.date(2021, 7, 23) and v2 == 0.0)
    # seasonal: not asked in July, asked in November
    _v, Fs = one(cx, "C4_SEASON_TO_JAN15", "to J", ix)
    check("seasonal events not asked in July", not bool(Fs["asked"]["to J"][0]))
    # stocks and bonds both fall
    dn = [(d, 100 - 0.01 * k) for k, d in enumerate(ds)]
    check("C4_STOCKS_BONDS_FALL: both falling -> 1", one(ctx_of(dict(base, SPY=dn, TLT=dn)), "C4_STOCKS_BONDS_FALL", "13",
                                                       i)[0] == 1.0)
    # curve month M+3 (monthly averages)
    gm = [(m, 4.0 + (0.5 if m >= dt.date(2020, 11, 1) else 0)) for m in months]
    g2 = [(m, 3.0) for m in months]
    im = next(k for k, d in enumerate(ds) if d >= dt.date(2020, 8, 10))
    check("C4_CURVE_M3_STEEPER: (GS10-GS2) of 2020-11 > 2020-08 -> 1",
          one(ctx_of(dict(base, GS10=gm, GS2=g2)), "C4_CURVE_M3_STEEPER", "month M+3", im)[0] == 1.0)
    # trend goes on, a zero change = no
    w = [(d, 50.0 + (k if k <= i else i)) for k, d in enumerate(ds)]
    check("C5_WTI_TREND_GOES_ON: flat after o (zero change) -> 0",
          one(ctx_of(dict(base, DCOILWTICO=w)), "C5_WTI_TREND_GOES_ON", "4", i)[0] == 0.0)
    # jobless gap
    un = [(m, 4.0 if m < dt.date(2020, 9, 1) else 4.6) for m in months]
    ij = next(k for k, d in enumerate(ds) if d >= dt.date(2020, 9, 30))
    v, F = one(ctx_of(dict(base, UNRATE_FR=un)), "C5_JOBLESS_GAP", "13", ij)
    check("C5_JOBLESS_GAP: 4.6 against a 12-month low of 4.0 -> 1 (m_h by the 7-day lag)", v == 1.0)
    # Fed target: two files joined at 2008-12-16
    tmp = tempfile.mkdtemp()
    fc = os.path.join(tmp, "f")
    os.makedirs(fc)
    FX._w(os.path.join(fc, "DFEDTAR.csv"), [(dt.date(2008, 12, k), 1.0) for k in range(1, 32)])
    FX._w(os.path.join(fc, "DFEDTARU.csv"), [(dt.date(2008, 12, k), 0.25) for k in range(16, 32)])
    rr = D.Data(tmp, fc, SMAP).rows("FEDTARGET")
    check("FEDTARGET = DFEDTAR before 2008-12-16, DFEDTARU from it",
          rr[14] == (dt.date(2008, 12, 15), 1.0) and rr[15] == (dt.date(2008, 12, 16), 0.25) and len(rr) == 31)
    shutil.rmtree(tmp)


def t_frozen():
    print("frozen choices (4.6 item 3: M3)")
    tmp = tempfile.mkdtemp()
    mon, fc = FX.make(tmp, start=dt.date(2000, 1, 3), end=dt.date(2010, 12, 31))
    o = dt.date(2010, 6, 15)
    ctx_o = RS.Ctx(D.Data(mon, fc, SMAP, cut=o))
    for eid in ("C3_MOVE_EXTENDS", "C4_ROTATION_REVERSES"):
        F = RS.freeze(ctx_o, EV[eid], np.array([ctx_o.n - 1]))
        js = CY.frozen_json(F)
        F2 = CY.frozen_from_json(json.loads(json.dumps(js)))
        # resolution on the full store with the frozen values vs re-choosing on the full store
        full = RS.Ctx(D.Data(mon, fc, SMAP))
        i = full.pos_of(o)
        y1 = RS.outcome(full, EV[eid], "4", np.array([i]), F2)[0]
        y2 = RS.outcome(full, EV[eid], "4", np.array([i]), F)[0]
        check("%s: frozen values survive JSON and give the same outcome" % eid, y1 == y2 and not np.isnan(y1))
    # planting a late value: a market's value at o published only after the run (absent from the sheet's store)
    F = RS.freeze(ctx_o, EV["C3_MOVE_EXTENDS"], np.array([ctx_o.n - 1]))
    k = int(F["mk"][0])
    p = os.path.join(fc, "D_GLD.csv")
    rows = D.read_csv(p)
    D_ = [(d, v * (1.5 if d >= dt.date(2010, 6, 1) else 1)) for d, v in rows]
    FX._w(p, D_)
    full = RS.Ctx(D.Data(mon, fc, SMAP))
    Fre = RS.freeze(RS.Ctx(D.Data(mon, fc, SMAP, cut=o)), EV["C3_MOVE_EXTENDS"], np.array([ctx_o.n - 1]))
    check("a value changed later can move a re-made choice (%s -> %s), the frozen one is kept in the ledger" % (
        RS.MOVE_MARKETS[k], RS.MOVE_MARKETS[int(Fre["mk"][0])]), int(CY.frozen_json(F)["mk"]) == k)
    shutil.rmtree(tmp)


def t_truncation():
    print("truncation (4.16 step 4a)")
    tmp = tempfile.mkdtemp()
    mon, fc = FX.make(tmp, start=dt.date(1988, 1, 4), end=dt.date(2012, 12, 31))
    cuts = [dt.date(y, m, d) for y, m, d in ((1996, 3, 15), (1999, 9, 10), (2002, 1, 18), (2004, 11, 12),
                                              (2006, 7, 14), (2008, 9, 12), (2010, 2, 12), (2011, 12, 9))]
    days = D.Data(mon, fc, SMAP).gspc_days()
    ok_all = True
    for cut in cuts:
        o = max(d for d in days if d <= cut)
        a = CY.prepare(mon, fc, o, {"cycle": "t"})
        # the store physically cut at o
        tmp2 = tempfile.mkdtemp()
        for src, dst in ((mon, "m"), (fc, "f")):
            os.makedirs(os.path.join(tmp2, dst))
            for fn in os.listdir(src):
                rows = [r for r in D.read_csv(os.path.join(src, fn)) if r[0] <= o]
                FX._w(os.path.join(tmp2, dst, fn), rows)
        b = CY.prepare(os.path.join(tmp2, "m"), os.path.join(tmp2, "f"), o, {"cycle": "t"})
        same = a["fp"] == b["fp"] and json.dumps(a["rates"], sort_keys=True) == json.dumps(b["rates"], sort_keys=True)
        same &= all(json.dumps(CY.frozen_json(a["frozen"][k]), sort_keys=True) ==
                    json.dumps(CY.frozen_json(b["frozen"][k]), sort_keys=True) for k in a["frozen"])
        ok_all &= same
        shutil.rmtree(tmp2)
    check("sheet, both rates and every frozen value equal at 8 cut dates (full store cut vs store cut there)", ok_all)
    # plant a wild future value: nothing on the sheet changes
    o = max(d for d in days if d <= dt.date(2008, 9, 12))
    a = CY.prepare(mon, fc, o, {"cycle": "t"})
    for fn in ("D__GSPC.csv", "DGS10.csv"):
        p = os.path.join(mon, fn)
        rows = D.read_csv(p)
        FX._w(p, [(d, v * (10 if d > o else 1)) for d, v in rows])
    b = CY.prepare(mon, fc, o, {"cycle": "t"})
    check("planting future values changes nothing on the sheet, in a baseline or a frozen choice",
          a["fp"] == b["fp"] and json.dumps(a["rates"], sort_keys=True) == json.dumps(b["rates"], sort_keys=True))
    # a month in the store whose lag has not passed is absent from the sheet (M2)
    p = os.path.join(mon, "CPILFENS.csv")
    rows = D.read_csv(p)
    o2 = max(d for d in days if d <= dt.date(2008, 10, 10))      # September 2008 counts only from 2008-10-15
    rows = [r for r in rows if r[0] <= dt.date(2008, 9, 1)]      # September 2008 already 'released' in the store
    FX._w(p, rows)
    c = CY.prepare(mon, fc, o2, {"cycle": "t"})
    s = c["sheet"]
    check("CPI month 2008-09 is in the store but absent from the sheet before 2008-10-15",
          s["series"]["CPILFENS"]["last_month"] == "2008-08" and s["calendar"]["CPI_months"]["m_0"] == "2008-08" and
          all(e["quantities"]["q_m0"]["month"] == "2008-08" for e in s["events"] if "q_m0" in e["quantities"]) and
          "2008-09" not in SH.canonical(s["series"]["CPILFENS"]), (s["series"]["CPILFENS"], s["calendar"]))
    shutil.rmtree(tmp)


def t_board_block():
    print("board block (4.4 item 2) and the public board ledger (4.10 item 2)")
    from macro.forecasts import situations_ledger as SL
    grid = pd.period_range("2008-01", "2008-10", freq="M")
    ind = [{"id": "a1", "group": "credit", "cls": "A", "name": "a", "what": "w", "unit": "", "src": "FRED BAA"},
           {"id": "a2", "group": "credit", "cls": "A", "name": "b", "what": "w", "unit": "", "src": "FRED X"},
           {"id": "cpi", "group": "inflation", "cls": "A", "name": "c", "what": "w", "unit": "%", "src": "FRED CPIAUCNS"},
           {"id": "lic", "group": "priced", "cls": "L", "name": "l", "what": "w", "unit": "", "src": "LSEG"},
           {"id": "est", "group": "growth", "cls": "C", "name": "e", "what": "w", "unit": "", "src": "est"}]
    V = pd.DataFrame({k["id"]: np.arange(10.0) for k in ind}, index=grid)
    Sx = pd.DataFrame({k["id"]: np.full(10, 70.0) for k in ind}, index=grid)
    Dm = pd.DataFrame({k["id"]: [p.ordinal for p in grid] for k in ind}, index=grid, dtype=float)
    Dm["cpi"] = [p.ordinal - 1 for p in grid]                 # CPI reading of month m-1 shown at m
    b = SH.board_block({"values": V, "dates": Dm, "scores": Sx}, dt.date(2008, 10, 10), ind,
                       ["credit", "inflation", "priced", "growth"])
    ids = [t["id"] for t in b["tiles"]]
    check("class L and class C tiles are left out of the sheet", "lic" not in ids and "est" not in ids)
    cp = next(t for t in b["tiles"] if t["id"] == "cpi")
    check("a CPI tile whose data month does not yet count is shown with its last counted reading (2008-08)",
          cp["data_month"] == "2008-08", cp)
    bn = {"tiles": [{"id": "lic", "cls": "L", "fifth": 3}, {"id": "a1", "cls": "A", "value": 1, "score": 5, "fifth": 1,
                                                            "data_month": "2026-11"},
                    {"id": "est", "cls": "C", "value": 2, "score": None, "fifth": None, "data_month": "2026-11"}]}
    rows = SL.board_rows(dt.date(2026, 12, 19), bn, "x")
    check("board_ledger.csv rows never hold a class L tile", [r["tile"] for r in rows] == ["a1", "est"])


# ================================================================== AI runs (stub)
def stub_env(mode, d):
    os.environ["FORECAST_CLAUDE_BIN"] = STUB
    os.environ["FORECAST_STUB_MODE"] = mode
    os.environ["FORECAST_STUB_DIR"] = d
    os.environ.pop("FORECAST_RUN_COUNTER", None)


def t_ai():
    print("runs, validity, parser, clipping, replacement, discard (4.5)")
    d = tempfile.mkdtemp()
    pack = "=== QUESTIONS ===\nC1_Y10_UP | s | 4 weeks | x (about) | usual rate 0.5 | r 0.5 (today: up)\n" \
           "C1_GOLD_UP | s | 4 weeks | x (about) | usual rate 0.5 | r 0.5 (today: up)\n"
    items = [("C1_Y10_UP", "4"), ("C1_GOLD_UP", "4")]
    for mode, exc in (("tools", AI.ToolsPresent), ("mcp", AI.ToolsPresent), ("othermodel", AI.ModelChanged)):
        stub_env(mode, d)
        try:
            AI.run_analyst(pack, items, AI.Guard(26))
            check("a %s record stops the AI step" % mode, False)
        except exc:
            check("a %s record stops the AI step" % mode, True)
    for mode in ("badjson", "partial", "error", "tooluse", "twoturns"):
        stub_env(mode, d)
        runs = AI.run_analyst(pack, items, AI.Guard(26), rerun_budget=[6])
        check("mode %s: every run invalid and re-run once (6 runs)" % mode, len(runs) == 6 and not any(r["valid"] for r in runs),
              [r["reason"] for r in runs][:2])
    stub_env("ok", d)
    runs = AI.run_analyst(pack, items, AI.Guard(26), rerun_budget=[6])
    check("valid runs: 3 of 3, model id read from modelUsage", sum(r["valid"] for r in runs) == 3 and
          runs[0]["model"] == "claude-opus-5-5")
    check("the CLI command holds the registered flags", AI.command("claude")[1:] == [
        "-p", "Answer the task given on standard input.", "--model", "claude-opus-5-5", "--effort", "high",
        "--output-format", "stream-json", "--verbose", "--tools", "", "--strict-mcp-config", "--disable-slash-commands",
        "--system-prompt", AI.P.SYSTEM_PROMPT])
    # parser and replacement on prepared replies
    rep = {"answers": [{"id": "C1_Y10_UP", "h": "4 weeks", "p": 0.999}, {"id": "C1_GOLD_UP", "h": "4 weeks", "p": "x"},
                       {"id": "C9_NOT_ASKED", "h": "4 weeks", "p": 0.5}]}
    ans, _f, _w = AI.answers_of(rep, items)
    check("parser: non-number -> None, unasked id ignored", ans == {("C1_Y10_UP", "4"): 0.999, ("C1_GOLD_UP", "4"): None})
    check("a ```json fence is tolerated, other text is not", AI.parse_json_reply('```json\n{"a": 1}\n```') == {"a": 1}
          and AI.parse_json_reply('Here: {"a": 1}') is None)
    rates = {"C1_Y10_UP": {"4": {"usual_rate": 0.01, "usual_n": 2000, "trend_sign": 1, "trend_rate": 0.01, "trend_n": 900,
                                 "no_baseline": False}},
             "C1_GOLD_UP": {"4": {"usual_rate": 0.6, "usual_n": 2000, "trend_sign": 1, "trend_rate": 0.6, "trend_n": 900,
                                  "no_baseline": False}}}
    mk = lambda k, a: {"k": k, "rerun": False, "valid": True, "answers": a}   # noqa: E731
    runs = [mk(1, {("C1_Y10_UP", "4"): 0.999, ("C1_GOLD_UP", "4"): None}),
            mk(2, {("C1_Y10_UP", "4"): 0.5, ("C1_GOLD_UP", "4"): 0.0}),
            {"k": 3, "rerun": False, "valid": False, "answers": {}}]
    rows, nrep = CY.logged_rows("card1", runs, items, rates, "1", dt.date(2027, 1, 8), False, "f", SHA, "p", "c", "m")
    r0, r1 = rows
    check("clipping to [0.02, 0.98] and the mean over the 2 valid runs", abs(r0["p"] - (0.98 + 0.5) / 2) < 1e-12
          and r0["p_run3"] is None and r0["n_valid_runs"] == 2)
    check("a missing answer inside a valid run is the usual rate (clipped)", abs(r1["p"] - (0.6 + 0.02) / 2) < 1e-12 and
          r1["n_replaced"] == 1)
    rows2, _ = CY.logged_rows("card1", runs[:1] + runs[2:], items, rates, "1", dt.date(2027, 1, 8), False, "f", SHA, "p",
                              "c", "m")
    check("fewer than 2 valid runs: the analyst is missing (W10)", all(r["status"] == "missing" and r["p"] is None
                                                                     for r in rows2))
    g = AI.Guard(2)
    g.take()
    g.take()
    try:
        g.take()
        check("cost guard refuses the run beyond the cap", False)
    except AI.CapReached:
        check("cost guard refuses the run beyond the cap", True)
    check("dates after o in 'answers' are counted", CY.dates_after("by 2027-03-01 and 15 January 2027; 2026-12-01",
                                                                    dt.date(2027, 1, 8)) == 2)
    shutil.rmtree(d)


# ================================================================== a dry cycle end to end on invented stores
def t_cycle_end_to_end():
    print("cycle on invented stores with the stub CLI (no network, no model)")
    d = tempfile.mkdtemp()
    mon, fc = FX.make(d)
    stub_env("ok", d)
    led_dir = os.path.join(d, "led")
    os.makedirs(led_dir)
    led = LG.Ledger(led_dir)
    o = dt.date(2026, 10, 30)
    tiles = [{"id": "vix", "name": "VIX", "what": "w", "value": 15.0, "unit": "", "score": 30, "fifth": 2,
              "data_month": "2026-12", "age": 0, "group": "priced", "cls": "A"}]
    prep = CY.prepare(mon, fc, o, {"cycle": "1"}, board_fn=lambda o_: {"tiles": tiles, "group_scores": {"priced": None}})
    an = CY.run_analysts(prep, AI.Guard(26), log=lambda *a: None)
    logged = []
    for a, x in an.items():
        logged += CY.logged_rows(a, x["runs"], x["items"], prep["rates"], "1", o, False, prep["fp"], prep["sha"],
                                 x["prompt_sha"], x["card_sha"], "claude-opus-5-5")[0]
    scen = CY.run_scenario(prep, logged, AI.Guard(26))
    check("scenario run passes its script checks", scen[0] is not None and len(scen[0]) == 2, scen[1])
    info = CY.write_cycle(led, prep, an, scen, "1", dt.date(2026, 10, 31), {"id": "t", "attempt": 1, "start": ""}, False,
                          "claude-opus-5-5", "stub", False)
    check("cycle rows: six analysts, 3 runs each, no discards", info["calls"] == 19 and info["rows"] > 150)
    pk = os.path.join(led_dir, "forecast_packs", "1")
    check("pack holds sheet, frozen values, prompts, raw subsets", all(os.path.exists(os.path.join(pk, x)) for x in
                                                                     ("sheet.json", "sheet.md", "frozen.json",
                                                                      "prompts/control.txt", "raw/card1_run1.json")))
    ctl = open(os.path.join(pk, "prompts", "control.txt")).read()
    c1 = open(os.path.join(pk, "prompts", "card1.txt")).read()
    check("the control's pack has no playbook and no free questions", "=== PLAYBOOK ===" not in ctl and
          "FREE QUESTIONS" not in ctl and "=== PLAYBOOK ===" in c1 and "=== FREE QUESTIONS ===" in c1)
    check("no secret or token text in any pack file", not any("OAUTH" in open(os.path.join(dp, f), errors="ignore").read()
                                                              for dp, _d, fs in os.walk(pk) for f in fs))
    raw = json.load(open(os.path.join(pk, "raw", "card1_run1.json")))
    check("raw subset = the fixed keys only", set(raw) == set(AI.RAW_KEYS) | {"init_tools", "init_mcp_servers",
                                                                             "init_model", "claude_code_version",
                                                                             "seconds", "rc", "valid", "reason"})
    fz = json.load(open(os.path.join(pk, "frozen.json")))
    blob = "".join(open(os.path.join(dp, f), errors="ignore").read() for dp, _d, fs in os.walk(led_dir) for f in fs)
    check("4.20 item 5: the void ids and CC_F appear in no ledger, prompt, sheet or frozen.json",
          "C5_COCOA" not in blob and "CC_F" not in blob and len(fz) == 40)
    check("frozen.json records the trend reading's 'no_reading' field for every event", all("no_reading" in v
                                                                                           for v in fz.values()))
    # P23: restate a market's history before o so that a re-made C3 choice would differ; resolution keeps the frozen one
    kf = int(fz["C3_MOVE_EXTENDS"]["mk"])
    frozen_m = RS.MOVE_MARKETS[kf]
    other = next(m for m in ("SPY", "TLT", "IEF", "GLD", "EFA") if m != frozen_m)
    pth = os.path.join(fc, "D_%s.csv" % other)
    rows_ = D.read_csv(pth)
    o_i = [d_ for d_, _v in rows_].index(o)
    FX._w(pth, [(d_, v * (np.exp(3.0 * (k - (o_i - 126)) / 126) if o_i - 126 <= k <= o_i else
                         (np.exp(3.0) if k > o_i else 1.0))) for k, (d_, v) in enumerate(rows_)])
    remade = RS.freeze(RS.Ctx(D.Data(mon, fc, SMAP, cut=o)), EV["C3_MOVE_EXTENDS"],
                       np.array([RS.Ctx(D.Data(mon, fc, SMAP, cut=o)).n - 1]))
    # resolve twice later: second time appends nothing (idempotent), outcomes never recomputed
    now = dt.datetime(2027, 1, 30, tzinfo=dt.timezone.utc)
    n1 = CY.resolve_due(led, mon, fc, "r1", now)
    n2 = CY.resolve_due(led, mon, fc, "r2", now)
    check("resolve: outcomes appended once; a second run appends nothing (%d then %d)" % (n1, n2), n1 > 0 and n2 == 0)
    c3 = [r for r in led.rows("forecast_outcomes.csv") if r["event_id"] == "C3_MOVE_EXTENDS" and r["horizon"] == "4"]
    check("P23: a restated history moves a re-made choice (%s -> %s) but resolution reads the frozen market" % (
        frozen_m, RS.MOVE_MARKETS[int(remade["mk"][0])]), RS.MOVE_MARKETS[int(remade["mk"][0])] == other and c3 and
        list(json.loads(c3[0]["values_used"])) == [frozen_m])
    # hand check of one resolved outcome against the full store
    oc = [r for r in led.rows("forecast_outcomes.csv") if r["event_id"] == "C1_Y10_UP" and r["horizon"] == "4"][0]
    vals = json.loads(oc["values_used"])["DGS10"]
    a, b = vals[o.isoformat()], vals[oc["end_day"]]
    check("resolved outcome = the comparison on the stored values", int(oc["outcome"]) == int(b > a))
    # ledger append-only: change one row -> LEDGER CHANGED
    p = os.path.join(led_dir, "forecasts_ledger.csv")
    txt = open(p).read()
    open(p, "w").write(txt.replace(",logged,", ",logged ,", 1))
    try:
        LG.Ledger(led_dir).check()
        check("a changed ledger row stops every step ('LEDGER CHANGED')", False)
    except LG.LedgerChanged:
        check("a changed ledger row stops every step ('LEDGER CHANGED')", True)
    open(p, "w").write(txt)
    try:
        led.write_once("forecast_packs/1/sheet.json", "x")
        check("pack files are written once", False)
    except LG.LedgerChanged:
        check("pack files are written once", True)
    # the run command: an already logged cycle is not run again; dry mode needs no switch-on
    from macro.forecasts import run as RUN
    cfg = {"switch_on_saturday": "2027-01-09"}
    cal_days = D.Data(mon, fc, SMAP).gspc_days()
    r = RUN.decide(led, cal_days, dt.datetime(2027, 1, 9, 13, 23, tzinfo=dt.timezone.utc), cfg, False)
    check("clock: a cycle already logged is not run again", r[3] is not None and "already logged" in r[3], r)
    os.makedirs(os.path.join(d, "led2"))
    led2 = LG.Ledger(os.path.join(d, "led2"))
    r = RUN.decide(led2, cal_days, dt.datetime(2027, 1, 9, 13, 23, tzinfo=dt.timezone.utc), cfg, False)
    check("clock: cycle 1 waits when the last ^GSPC bar is more than 4 days old", r[3] is not None and "waiting" in r[3], r)
    r = RUN.decide(led2, cal_days, dt.datetime(2027, 2, 10, 13, 23, tzinfo=dt.timezone.utc), cfg, False)
    sk = led2.rows("forecasts_cycles.csv")
    check("clock: a grid Saturday whose window closed unlogged is written 'skipped' once, never back-filled",
          [x["cycle"] for x in sk] == ["1", "2"] and all(x["status"] == "skipped" for x in sk) and r[3] is not None)
    RUN.decide(led2, cal_days, dt.datetime(2027, 2, 11, 13, 23, tzinfo=dt.timezone.utc), cfg, False)
    check("clock: skipped rows are not written twice", len(led2.rows("forecasts_cycles.csv")) == 2)
    r = RUN.decide(led2, cal_days, dt.datetime(2027, 1, 9, 13, 23, tzinfo=dt.timezone.utc), {"switch_on_saturday": None},
                   False)
    check("not switched on: no live cycle", "not switched on" in r[3])
    shutil.rmtree(d)


# ================================================================== scores, labels, Holm, looks (4.8)
def t_scores():
    print("deciding test, labels, Holm, looks (4.8) on invented answers")
    sys.path.insert(0, os.path.join(ROOT, "tools", "forecast_power"))
    try:
        import power_part4 as PP
        rng = np.random.default_rng(3)
        SB = rng.uniform(0.2, 0.3, 30)
        SA = SB - rng.normal(0.01, 0.02, 30)
        ref = PP.nw_test(SA * 4, SB * 4, np.full(30, 4.0))
        mine = SC.nw_test(SB - SA, SB)
        check("Newey-West test equals tools/forecast_power (cross-check only)",
              all(abs(float(ref[k]) - float(mine[k2])) < 1e-9 for k, k2 in (("p", "p"), ("p_nw", "p_small"),
                                                                             ("skill", "skill"), ("lo", "lo"))))
    except ImportError:
        check("cross-check skipped (scipy missing)", True)
    for df in (5, 25, 51):
        check("t quantile df %d" % df, abs(SC.t_cdf(SC.t_ppf(0.95, df), df) - 0.95) < 1e-9)
    check("Holm adjusted p", SC.holm([0.01, 0.04]) == [0.02, 0.04] and SC.holm([0.03, 0.001]) == [0.03, 0.002])

    def world(skill_c, skill_p, n_cycles, seed, late_bad=False):
        rng = np.random.default_rng(seed)
        led_rows, out_rows, cyc = [], [], []
        evs = [e for e in EVENTS["events"]]
        for c in range(1, n_cycles + 1):
            cyc.append({"cycle": str(c), "status": "logged", "late": "no"})
            for e in evs:
                for hl in [str(h) for h in e["horizons"]]:
                    u = 0.5
                    y = int(rng.random() < 0.5)
                    noise = rng.normal(0, 0.25)
                    pc = float(np.clip(0.5 + (y - 0.5) * skill_c * 4 + noise * 0.3, 0.02, 0.98))
                    out_rows.append({"cycle": str(c), "event_id": e["id"], "horizon": hl, "status": "resolved",
                                     "outcome": str(y)})
                    for a in e["answered_by"]:
                        p = pc if a == "control" else float(np.clip(pc + (y - pc) * skill_p, 0.02, 0.98))
                        if late_bad and a == "control":
                            p = float(y)
                        led_rows.append({"cycle": str(c), "analyst": a, "event_id": e["id"], "horizon": hl, "p": str(p),
                                         "usual_rate": str(u), "trend_rate": str(u), "status": "logged",
                                         "late": "yes" if late_bad else "no", "origin": "2027-01-08",
                                         "p_run1": str(p), "p_run2": str(p), "p_run3": "", "n_replaced": "0",
                                         "trend_sign": "1"})
        return led_rows, out_rows, cyc

    L, O, Cy = world(0.0, 0.0, 26, 1)
    rep = SC.report(L, O, Cy, EVENTS, 26)
    lab = rep["labels"]
    check("no skill: comparisons 1 and 3 not 'shown' at 26 cycles (%s, %s)" % (lab["1"], lab["3"]),
          lab["1"] != "shown" and lab["3"] != "shown")
    check("single playbooks carry no label at 26 cycles", all(lab[k] == "no label before 52 cycles" for k in SC.SINGLE))
    L, O, Cy = world(0.25, 0.3, 26, 2)
    lab = SC.report(L, O, Cy, EVENTS, 26)["labels"]
    check("planted skill is found: comparisons 1 and 3 'shown' (%s, %s)" % (lab["1"], lab["3"]),
          lab["1"] == "shown" and lab["3"] == "shown")
    L, O, Cy = world(0.25, 0.3, 26, 2, late_bad=True)
    rep = SC.report(L, O, Cy, EVENTS, 26)
    check("late rows never decide (all late: no pair enters)", all(v == 0 for v in rep["answers_used"].values()))
    L, O, Cy = world(0.0, -0.3, 52, 4)
    lab = SC.report(L, O, Cy, EVENTS, 52)["labels"]
    check("at 52 cycles a harmful playbook reads 'shown not to work' (single-playbook rule at 0.05/5)",
          all(lab[k] == "shown not to work" for k in SC.SINGLE), lab)
    L, O, Cy = world(0.0, 0.0, 12, 5)
    lab = SC.report(L, O, Cy, EVENTS, 26)["labels"] if False else SC.labels(
        SC.run_comparisons(SC.answers(L, O), EVENTS, SC.on_time_cycles(Cy)), 26)
    check("fewer than 13 cycles: 'too little data'", lab["1"] == "too little data" and lab["3"] == "too little data")
    # precedence: both shown and shown not to work -> 'shown, but below the useful size (0.02)'
    fake = {"1": {"usual": {"N": 30, "p": 0.0001, "p_small": 0.0001, "lo": 0.001},
                  "trend": {"N": 30, "p": 0.0001, "p_small": 0.0001, "lo": 0.001}},
            "3": {"N": 30, "p": 0.5, "p_small": 0.5, "lo": -0.1}}
    fake.update({k: {"N": 30, "p": 0.5, "p_small": 0.5, "lo": -0.1} for k in SC.SINGLE})
    lab = SC.labels(fake, 39)
    check("precedence: shown AND shown not to work -> 'shown, but below the useful size (0.02)'",
          lab["1"] == "shown, but below the useful size (0.02)" and lab["3"] == "undecided")
    fake["1"]["trend"]["lo"] = -0.01
    check("comparison 1 'shown' needs both baselines' lower ends above 0", SC.labels(fake, 39)["1"] == "shown not to work")
    check("look due only when every 4-week answer of its cycles has resolved",
          SC.due_look([str(c) for c in range(1, 27)], [{"cycle": "1", "event_id": "C1_Y10_UP", "horizon": "4"}], [],
                      set()) is None and
          SC.due_look([str(c) for c in range(1, 14)], [], [], set()) == 13)


# ================================================================== scenario and read
def t_scenario_read():
    print("scenario checks (4.9) and the monthly read's script check (4.11)")
    sheet = {"board": {"tiles": [{"id": "vix", "group": "priced"}, {"id": "baa", "group": "credit"}]}}
    good = {"scenarios": [{"name": "A", "story": "x", "components": [{"id": "C1_Y10_UP", "outcome": "yes"},
                                                                     {"id": "C1_GOLD_UP", "outcome": "no"}],
                           "p": 1.2 - 0.9, "priced": [{"id": "vix", "sentence": "s"}], "wrong_if": "w", "assets": ["x"]},
                          {"name": "B", "story": "x", "components": [{"id": "C1_Y10_UP", "outcome": "no"},
                                                                     {"id": "C1_GOLD_UP", "outcome": "no"}],
                           "p": 0.001, "priced": [{"id": "vix", "sentence": "s"}], "wrong_if": "w", "assets": ["x"]}]}
    sc, why = SN.check(good, sheet, {"C1_Y10_UP", "C1_GOLD_UP"})
    check("valid scenarios pass; p clipped to 0.02", sc is not None and sc[1]["p"] == 0.02, why)
    bad = copy.deepcopy(good)
    bad["scenarios"][1]["components"] = bad["scenarios"][0]["components"]
    check("two scenarios with the same components fail", SN.check(bad, sheet, {"C1_Y10_UP", "C1_GOLD_UP"})[0] is None)
    bad = copy.deepcopy(good)
    bad["scenarios"][0]["priced"] = [{"id": "baa", "sentence": "s"}]
    check("a priced id outside the priced group fails", SN.check(bad, sheet, {"C1_Y10_UP", "C1_GOLD_UP"})[0] is None)
    check("scenario resolution: a component not scorable -> not scorable",
          SN.resolve([("A", "yes"), ("B", "no")], {"A": ("resolved", "1"), "B": ("not scorable", None)})[0] == "not scorable")
    f = {"views": {"month": "2026-11", "lean": [{"dir": "up", "item": "US"}], "split": ["GOLD"]},
         "situations": [{"id": "S01", "name": "Credit squeeze", "kind": "risk", "state": "on", "quotes": ["q one"],
                         "record": "on 7 times", "behaving": "not yet"}],
         "scoreboard": [{"what": "forecasts", "line": "shown not to work", "behind": True}]}
    pk = RD.build_pack(f)
    txt = RD.script_text(pk)
    check("the script's own text passes the script check (no word limits)", RD.check_text(txt, pk, writer=False) == [])
    bad = txt.replace("{{views_month}}", "2026-11")
    check("a number that is not a token is refused", any("digit" in x for x in RD.check_text(bad, pk, writer=False)))
    check("an unknown token is refused", any("not in the pack" in x for x in
                                             RD.check_text(txt.replace("{{views_month}}", "{{made_up}}"), pk, writer=False)))
    check("a banned word is refused", any("banned" in x for x in RD.check_text(txt.replace("lean up", "lean bullish"), pk,
                                                                               writer=False)))
    check("a quotation mark outside a quote token is refused", any("quotation" in x for x in RD.check_text(
        txt.replace("Taken together", '"Taken" together'), pk, writer=False)))
    check("a missing 'behind' row in block 8 is refused", any("behind" in x for x in RD.check_text(
        txt.replace("{{score_1}}.", ""), pk, writer=False)))
    check("block 8 must end with the standing sentence", any("standing" in x for x in RD.check_text(
        txt.replace("too short to tell.", "short."), pk, writer=False)))
    check("headings out of order are refused", RD.check_text(txt.replace("## 2.", "## 3.", 1), pk) != [])
    check("word limits apply to the writer (30-150)", any("words" in x for x in RD.check_text(txt, pk)))
    d = tempfile.mkdtemp()
    stub_env("ok", d)
    res = RD.run(pk)
    check("writer + script check + AI check pass on the stub: text from the writer", res["source"] == "writer",
          res["source"])
    stub_env("checkfail", d)
    res = RD.run(pk)
    check("AI check fails -> the script's sentences and 'written by script this month'",
          res["source"].startswith("script") and RD.SCRIPT_NOTE in res["text_shown"])
    shutil.rmtree(d)


# ================================================================== situation ledger on invented scores
def t_situations():
    print("situation ledger (4.10) on invented scores")
    from macro.forecasts import situations_ledger as SL
    from macro.monitor.situations import spec as SP
    S = SP.load()
    ids = sorted({i for s in S.values() for l in s["legs"] for i, _m in l})
    grid = pd.period_range("1960-01", "2026-12", freq="M")
    rng = np.random.default_rng(9)
    sc = pd.DataFrame({i: np.clip(50 + np.cumsum(rng.normal(0, 6, len(grid))) % 60 + 20, 0, 100) for i in ids},
                      index=grid)
    tg = pd.DataFrame({k: rng.normal(0.005, 0.04, len(grid)) for k in set(SP.TARGETS.values())}, index=grid)
    rows, other, port = SL.build(dt.date(2026, 12, 19), sc, tg, "2026-11", "sha", [], {}, dt.date(2026, 12, 18))
    check("two versions for S01-S14 plus one S17 row", len(rows) == 29 and rows[-1]["situation"] == "S17" and
          rows[-1]["state"] == "not computed")
    r = [x for x in rows if x.get("odds") is not None]
    check("odds = (H + 5u) / (E + 5)", r and all(abs(x["odds"] - (x["H"] + 5 * x["u"]) / (x["E"] + 5)) < 1e-12 for x in r))
    check("no S17 odds scored", rows[-1]["scored"] == "n")
    check("monitor portfolio = 60/40, no move", port[0]["weight_us_stocks"] == 0.6 and port[0]["moves_active"] ==
          "no move active")
    d = tempfile.mkdtemp()
    led = LG.Ledger(d)
    n1 = SL.append_week(led, dt.date(2026, 12, 19), rows, other, port, [])
    n2 = SL.append_week(led, dt.date(2026, 12, 19), rows, other, port, [])
    check("weekly rows appended once per Saturday-to-Friday week", n1 == 29 and n2 == 0)
    check("week_of: Friday belongs to the previous Saturday", SL.week_of(dt.date(2026, 12, 25)) == dt.date(2026, 12, 19))
    shutil.rmtree(d)


# ================================================================== soft fail and parts 1-3 untouched
def t_soft_fail():
    print("soft fail and parts 1-3 untouched (4.13)")
    import re
    bad = []
    pat = re.compile(r"^\s*(from\s+(macro\.forecasts|\.\.forecasts|\.forecasts)\b|import\s+macro\.forecasts)", re.M)
    for base in ("macro/monitor", "macro/views", "gm", "gm_site", "tools/gm_live"):
        for dp, _d, fs in os.walk(os.path.join(ROOT, base)):
            for f in fs:
                if f.endswith(".py") and pat.search(open(os.path.join(dp, f), errors="ignore").read()):
                    bad.append(f)
    check("nothing in parts 1-3, gm/, gm_site/ or tools/gm_live imports macro.forecasts", not bad, bad)
    import yaml
    live_txt = open(os.path.join(ROOT, ".github", "workflows", "monitor_week.yml")).read()
    draft_txt = open(os.path.join(ROOT, "macro", "forecasts", "workflows", "monitor_week.yml.part4")).read()
    live, draft = yaml.safe_load(live_txt), yaml.safe_load(draft_txt)
    first = draft["jobs"]["monitor"]["steps"][0]         # forecasts-1.1.0 (check S1): the 'Run start' step
    check("the draft's monitor job starts with the run-start step (check S1)", first.get("id") == "runstart" and
          "run_start=" in first["run"] and draft["jobs"]["monitor"]["outputs"].get("run_start"))

    def reduce(job):                                     # a monitor job without part 4's additions
        j = copy.deepcopy(job)
        j.pop("outputs", None)
        if j["steps"] and j["steps"][0].get("id") == "runstart":
            j["steps"].pop(0)
        for s in j["steps"]:
            if s.get("id") == "rawstore":
                s.pop("id")
                s["run"] = s["run"].replace('          echo "raw_pushed=true" >> "$GITHUB_OUTPUT"\n', "").replace(
                    'echo "raw_pushed=true" >> "$GITHUB_OUTPUT"\n', "")
        return j
    # second recheck 2026-12-27, M1: after switch-on the live file IS the draft (byte for byte); before it, the live
    # monitor job carries none of part 4's additions
    switched = "forecasts" in live["jobs"]
    check("the draft's monitor job = the live job plus the raw_pushed and run_start outputs only (after switch-on: "
          "the live file = the draft, byte for byte)",
          reduce(draft["jobs"]["monitor"]) == reduce(live["jobs"]["monitor"]) and
          (live_txt == draft_txt if switched else "outputs" not in live["jobs"]["monitor"]))
    fj = draft["jobs"]["forecasts"]
    check("forecasts job: needs monitor, always() and raw_pushed, continue-on-error, 240 min",
          fj["needs"] == "monitor" and "raw_pushed == 'true'" in fj["if"] and "always()" in fj["if"] and
          fj["continue-on-error"] is True and fj["timeout-minutes"] == 240)
    steps = [s for s in fj["steps"] if "run" in s and s.get("name", "").startswith("(")]
    check("every numbered forecasts step is continue-on-error or always()", all(
        s.get("continue-on-error") is True or s.get("if") == "always()" or "env.DRY" in str(s.get("if")) for s in steps))
    sec = [(s.get("name") or "", sorted((s.get("env") or {}))) for s in fj["steps"]]
    ai_step = lambda n: ("Cycle" in n or "Monthly read" in n or "web page" in n)   # noqa: E731
    check("secrets per step: the OAuth token only in AI steps, the FRED key only in the fetch step, GH_TOKEN only in "
          "push steps (check M3)", all(
              set(k) <= ({"CLAUDE_CODE_OAUTH_TOKEN"} if ai_step(n) else {"FRED_API_KEY"} if n.startswith("(2) ") else
                         {"GH_TOKEN"}) for n, k in sec) and
          all("GH_TOKEN" not in k for n, k in sec if ai_step(n)) and "SEC_USER_AGENT" not in json.dumps(fj))
    dry = yaml.safe_load(open(os.path.join(ROOT, ".github", "workflows", "forecast_dry.yml")))
    txt = open(os.path.join(ROOT, ".github", "workflows", "forecast_dry.yml")).read()
    trig = dry.get("on", dry.get(True))
    check("the dry workflow starts only by hand and pushes only forecast-dry / forecast-dry-status",
          list(trig) == ["workflow_dispatch"] and "HEAD:monitor-record" not in txt and "monitor-data:" not in txt
          and "forecast-data:forecast-data" not in txt and "gm_site" not in txt and "HEAD:main" not in txt)
    check("commit messages to main from the job carry [skip actions]", "[skip actions]" in json.dumps(draft["jobs"]["forecasts"]))


# ================================================================== forecasts-1.1.0: corrections of the code check
NS = lambda **k: __import__("argparse").Namespace(**k)   # noqa: E731


def t_void_cocoa():
    print("4.20 item 5: cocoa void from the start, CC_F refused")
    from macro.forecasts import fetch as FE, run as RUN
    v = json.load(open(os.path.join(ROOT, "macro", "forecasts", "void.json")))
    check("void.json: both cocoa ids with status 'void from the start'; CC_F refused",
          set(v["void"]) == {"C5_COCOA_UP", "C5_COCOA_TREND_GOES_ON"} and
          all(e["status"] == "void from the start" for e in v["entries"]) and v["refused_series"] == ["CC_F"])
    eff = E.effective(EVENTS)
    check("events_v1.json unchanged (sha256), 40 scored events after the void, card 5 four",
          SHA == E.EVENTS_SHA256 and len(EVENTS["events"]) == 42 and len(eff["events"]) == 40 and
          sum(e["id"].startswith("C5_") for e in eff["events"]) == 4 and "CC_F" not in eff["series"])
    check("no comparison rule for the void ids, CC_F not in the series map",
          not any("COCOA" in k for k in list(RS.HORIZON_EVENTS_LEVEL) + list(RS.TREND252) + list(RS.TREND_GOES_ON))
          and "CC_F" not in SMAP)
    tmp = tempfile.mkdtemp()
    mon, fc = FX.make(tmp, start=dt.date(2003, 1, 2), end=dt.date(2011, 6, 30))
    for nm, call in (("rows('CC_F')", lambda dd: dd.rows("CC_F")),
                     ("the file D_CC_F.csv", lambda dd: dd._file("forecast", "D_CC_F.csv"))):
        try:
            call(D.Data(mon, fc, SMAP))
            check("the code refuses %s by name" % nm, False)
        except D.RefusedSeries:
            check("the code refuses %s by name" % nm, True)
    o = max(d for d in D.Data(mon, fc, SMAP).gspc_days() if d <= dt.date(2011, 6, 24))
    os.remove(os.path.join(fc, "D_CC_F.csv"))
    a = CY.prepare(mon, fc, o, {"cycle": "t"})
    with open(os.path.join(fc, "D_CC_F.csv"), "w") as f:           # planted: garbage a reader would choke on
        f.write("date,value\n2011-06-01,not a number\n2099-01-01,1e300\n")
    import builtins
    opened, real_open = [], builtins.open

    def spy(path, *x, **k):
        opened.append(str(path))
        return real_open(path, *x, **k)
    builtins.open = spy
    try:
        b = CY.prepare(mon, fc, o, {"cycle": "t"})
    finally:
        builtins.open = real_open
    check("a planted D_CC_F.csv changes nothing (sheet, rates, frozen values)", a["fp"] == b["fp"] and json.dumps(
        a["rates"], sort_keys=True) == json.dumps(b["rates"], sort_keys=True))
    check("the planted D_CC_F.csv is never opened (%d files opened)" % len(opened),
          opened and not any("CC_F" in x for x in opened))
    blob = SH.canonical(b["sheet"]) + b["sheet_md"] + json.dumps(sorted(b["rates"])) + json.dumps(sorted(b["frozen"]))
    check("the void ids and CC_F are in no sheet, rate or frozen value (at past origins neither)",
          "COCOA" not in blob and "CC_F" not in blob and len(b["rates"]) == 40)
    packs = "".join(__import__("macro.forecasts.prompts", fromlist=["x"]).build(an, b["events"], b["sheet"],
                                                                               b["sheet_md"])[0] for an in E.ANALYSTS)
    check("no prompt holds the void ids or CC_F", "C5_COCOA" not in packs and "CC_F" not in packs)
    asked = []
    FE.run(os.path.join(tmp, "fetched"), log=lambda *x: None, sleep=0,
           fred=lambda sid: asked.append(sid) or [("2020-01-%02d" % k, "1.0") for k in range(1, 21)],
           yahoo=lambda sym: asked.append(sym) or [("2020-01-%02d" % k, 1.0) for k in range(1, 21)])
    check("fetch never asks for CC=F and stores no cocoa file", "CC=F" not in asked and not any(
        "CC" in x for x in os.listdir(os.path.join(tmp, "fetched"))) and len(asked) > 30)
    out = os.path.join(tmp, "fd")
    os.makedirs(out)
    for fn, first in (("D_ITB.csv", dt.date(2006, 5, 15)), ("D_IYT.csv", dt.date(2004, 1, 2)),
                      ("D_XRT.csv", dt.date(2006, 6, 19)), ("D_SMH.csv", dt.date(2000, 7, 3))):
        FX._w(os.path.join(out, fn), [(first + dt.timedelta(days=k), 1.0) for k in range(20)])
    lines = FE.first_dates_report(out, EVENTS, log=lambda *x: None)
    row = lambda k: next(l for l in lines if l.startswith(k + " "))   # noqa: E731
    check("4.20 item 6: a first date inside the registered month is as registered (ITB, IYT, XRT); a later month "
          "is not (SMH)", all("LATER" not in row(k) for k in ("ITB", "IYT", "XRT")) and "LATER" in row("SMH"))
    check("first-dates report lists CC_F as void, never opened", any(l.startswith("CC_F:") and "void" in l for l in lines))
    check("the site data names the void events and carries the 4.17 limits incl. the 4.20 additions",
          "limits" in open(RUN.__file__).read() and any("cocoa" in x.lower() for x in SC.LIMITS) and
          any("127 NYSE days" in x for x in SC.LIMITS) and any("first-vintage" in x for x in SC.LIMITS) and
          any("CFTC" in x for x in SC.LIMITS) and SH.CFTC_LINE.startswith("not held in any store"))
    shutil.rmtree(tmp)


def t_m1_no_reading():
    print("4.20 item 1 (check M1): no reading at o; C3 qualification; S5 leaders look-back")
    from macro.forecasts import prompts as PR
    tmp = tempfile.mkdtemp()
    mon, fc = FX.make(tmp, start=dt.date(2003, 1, 2), end=dt.date(2011, 6, 30))
    days_ = D.Data(mon, fc, SMAP).gspc_days()
    o = max(d for d in days_ if d <= dt.date(2011, 6, 24))
    for st, fn in (("forecast", "DEXUSEU.csv"), ("forecast", "DEXJPUS.csv"), ("monitor", "DTWEXBGS.csv")):
        p = os.path.join(mon if st == "monitor" else fc, fn)
        FX._w(p, [r for r in D.read_csv(p) if r[0] <= o - dt.timedelta(days=7)])   # H.10: a week late
    prep = CY.prepare(mon, fc, o, {"cycle": "t"})
    ids = ("C1_USD_DOWN", "C2_EUR_UP", "C2_YEN_UP")
    rt = [prep["rates"][e][h] for e in ids for h in prep["rates"][e]]
    check("no reading at o: sign 'none', t = u, note 'trend rate fell back: no reading at o' (3 H.10 events)",
          rt and all(r["trend_sign"] == "none" and r["trend_rate"] == r["usual_rate"] and r["fell_back"] and
                     r["trend_note"] == BL.NOTE_NO_READING for r in rt))
    ev = {e["id"]: e for e in prep["sheet"]["events"]}
    check("the sheet says 'today: no reading' for them", all(h["today"] == "no reading" for e in ids if e in ev
                                                            for h in ev[e]["horizons"]) and "today no reading" in
          prep["sheet_md"])
    packs = {a: PR.build(a, prep["events"], prep["sheet"], prep["sheet_md"])[0] for a in E.ANALYSTS}
    check("the question line says '(today: no reading)'", any("C1_USD_DOWN |" in x and "(today: no reading)" in x
                                                             for x in packs.values()))
    check("frozen.json records why (the series and its last date)", "DTWEXBGS (last observation" in
          prep["no_reading"].get("C1_USD_DOWN", "") and "DEXJPUS" in prep["no_reading"].get("C2_YEN_UP", ""))
    rows, _ = CY.logged_rows("control", [], [("C1_USD_DOWN", "4")], prep["rates"], "t", o, False, "f", SHA, "p", "", "m")
    check("the ledger row is logged with trend_sign 'none' and the note", rows[0]["trend_sign"] == "none" and
          rows[0]["trend_note"] == BL.NOTE_NO_READING)
    ctx = prep["ctx"]
    i0 = ctx.n - 1
    cur = ("DEXUSEU", "DEXJPUS", "DTWEXBGS")
    check("C3: an H.10 rate has no value by the value rule on all 127 days to o, so it cannot qualify live",
          all(np.isnan(ctx.at(nm, np.arange(i0 - 126, i0 + 1))).any() for nm in cur) and
          RS.MOVE_MARKETS[int(prep["frozen"]["C3_MOVE_EXTENDS"]["mk"][0])] not in cur)
    check("C3: at a past origin the store holds them (the 4.17 limit)", any(
        not np.isnan(ctx.at(nm, np.arange(i0 - 426, i0 - 299))).any() for nm in cur))
    # S5: leaders need a full 252-day look-back (ITB starts at day 1500 of the invented store)
    full = RS.Ctx(D.Data(mon, fc, SMAP))
    first = full.pos_of(D.read_csv(os.path.join(fc, "D_ITB.csv"))[0][0])
    c = RS._leaders_count(full, np.array([first + 100, first + 251]))
    check("S5: C1_LEADERS_DOWN counts only with a full 252-day look-back (NaN 100 days after the fund starts)",
          np.isnan(c[0]) and not np.isnan(c[1]))
    shutil.rmtree(tmp)


def t_rates_and_labels_planted():
    print("check S9: planted defects P05, P06, P07, P11, P12 (tests the build lacked)")
    # P07: the 500 minimum of today's trend group
    y = np.ones(1300)
    for n_same, fell in ((499, True), (500, False)):
        sg = np.array([1.0] * n_same + [-1.0] * (1300 - n_same))
        r = BL.rates(None, {"horizons": [4]}, 1.0, {"4": {"y": y * np.where(sg > 0, 1, 0), "sign": sg}})["4"]
        check("trend group of %d: fell back %s (minimum %d)" % (n_same, fell, BL.MIN_T),
              r["fell_back"] is fell and (r["trend_rate"] == r["usual_rate"]) is fell and r["trend_n"] == n_same and
              (r["trend_note"] == BL.NOTE_FEW) is fell)
    r = BL.rates(None, {"horizons": [4]}, float("nan"), {"4": {"y": y, "sign": np.ones(1300)}})["4"]
    check("no reading: sign 'none' even with a large group", r["trend_sign"] == "none" and r["trend_n"] == 0 and
          r["trend_note"] == BL.NOTE_NO_READING)
    # P06: C2_YEN_UP's trend reading is sign(DEXJPUS(o-252) - DEXJPUS(o)): fewer yen per dollar = yen up
    ds = bdays(dt.date(2010, 1, 4), 600)
    i = 560
    for slope, want in ((-0.05, 1.0), (0.05, -1.0)):
        s = {"GSPC": [(d, 100.0) for d in ds], "DEXJPUS": [(d, 110 + slope * k) for k, d in enumerate(ds)]}
        tr = RS.trend_at(ctx_of(s), EV["C2_YEN_UP"], np.array([i]), {})[0]
        check("C2_YEN_UP: dollar-yen %s over 12 months -> trend %+d" % ("falling" if slope < 0 else "rising", want),
              tr == want)
    # P05: C4_ROTATION_REVERSES: the 5 best of the last 126 days must do worse than the 5 worst over the window
    s = {"GSPC": [(d, 100.0) for d in ds]}
    for k, nm in enumerate(RS.ROTATION):
        before = 1 + 0.002 * (10 - k)                              # funds early in the list rose most
        after = 1 - 0.003 * (10 - k)                               # ... and fall after o (a reversal)
        s[nm] = [(d, 100 * (before ** min(j, i)) * (after ** max(0, j - i))) for j, d in enumerate(ds)]
    c = ctx_of(s)
    y1, F = one(c, "C4_ROTATION_REVERSES", "4", i)
    check("rotation: top 5 = the first five funds, bottom 5 = the last five", F["top"][0] == [0, 1, 2, 3, 4] and
          F["bottom"][0] == [19, 18, 17, 16, 15])
    check("rotation reverses -> 1", y1 == 1.0)
    for k, nm in enumerate(RS.ROTATION):
        before = 1 + 0.002 * (10 - k)
        s[nm] = [(d, 100 * before ** j) for j, d in enumerate(ds)]
    check("rotation goes on -> 0", one(ctx_of(s), "C4_ROTATION_REVERSES", "4", i)[0] == 0.0)
    # P11, P12: Holm over comparisons 1 and 3; comparison 1 'shown' needs BOTH baselines
    base = {"N": 30, "p": 0.012, "p_small": 0.9, "lo": 0.001}
    fake = {"1": {"usual": dict(base), "trend": dict(base)}, "3": dict(base)}
    fake.update({k: {"N": 30, "p": 0.5, "p_small": 0.5, "lo": -0.1} for k in SC.SINGLE})
    lab = SC.labels(fake, 39)
    check("Holm: p 0.012 on both families is below 0.05/3 alone but not after Holm -> undecided",
          lab["1"] == "undecided" and lab["3"] == "undecided" and abs(lab["_holm"]["shown"]["1"] - 0.024) < 1e-12)
    fake["1"]["usual"]["p"], fake["1"]["trend"]["p"], fake["3"]["p"] = 0.0001, 0.5, 0.5
    check("comparison 1 'shown' needs both baselines' p (usual 0.0001, trend 0.5 -> not shown)",
          SC.labels(fake, 39)["1"] == "undecided")
    fake["1"]["trend"]["p"] = 0.0001
    check("... and is shown when both are small", SC.labels(fake, 39)["1"] == "shown")


def t_ai_more():
    print("check S3 (absent init keys), S9 / P17 (the CLI's environment)")
    d = tempfile.mkdtemp()
    stub_env("nokeys", d)
    runs = AI.run_analyst("=== QUESTIONS ===\nC1_Y10_UP | s | 4 weeks | x | u | r\n", [("C1_Y10_UP", "4")],
                          AI.Guard(26), rerun_budget=[6])
    check("S3: an init record without the tools / mcp_servers keys is NOT valid", runs and not any(r["valid"] for r in runs)
          and "empty tools" in runs[0]["reason"])
    stub_env("envdump", d)
    planted = {"GH_TOKEN": "x", "FRED_API_KEY": "y", "SEC_USER_AGENT": "z", "GITHUB_TOKEN": "w", "SOME_SECRET": "v"}
    old = {k: os.environ.get(k) for k in planted}
    os.environ.update(planted)
    os.environ["CLAUDE_CODE_OAUTH_TOKEN"] = "test-token-not-real"
    try:
        AI.run_once("hello", AI.Guard(1))
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        os.environ.pop("CLAUDE_CODE_OAUTH_TOKEN", None)
    env = json.load(open(os.path.join(d, "env.json")))
    check("P17: the CLI gets PATH, HOME and the OAuth token only (plus the test stub's two names)",
          set(env) <= {"PATH", "HOME", "CLAUDE_CODE_OAUTH_TOKEN", "FORECAST_STUB_MODE", "FORECAST_STUB_DIR", "PWD",
                       "SHLVL", "_", "LC_CTYPE"} and "CLAUDE_CODE_OAUTH_TOKEN" in env and
          not set(planted) & set(env), env)
    shutil.rmtree(d)


def _git(d, *a):
    return subprocess.run(["git", "-C", d] + list(a), capture_output=True, text=True)


def t_push_and_history():
    print("check M3 (push step, late at push completion, failed push dropped), S2 (atomic), S8 (history)")
    from macro.forecasts import gitops as G, run as RUN
    d = tempfile.mkdtemp()
    bare = os.path.join(d, "remote.git")
    subprocess.run(["git", "init", "-q", "--bare", "-b", "monitor-record", bare], check=True)
    seed = os.path.join(d, "seed")
    subprocess.run(["git", "init", "-q", "-b", "monitor-record", seed], check=True)
    open(os.path.join(seed, "views_ledger.csv"), "w").write("month,member\n")
    G.commit_local(seed, "seed")
    _git(seed, "push", "-q", bare, "HEAD:monitor-record")
    led_dir = os.path.join(d, "led")
    subprocess.run(["git", "clone", "-q", "-b", "monitor-record", bare, led_dir], check=True)
    led = LG.Ledger(led_dir)
    marker = os.path.join(d, "marker.json")
    real_url = G.push_url
    G.push_url = lambda env=None: bare
    log = lambda *x: None   # noqa: E731
    try:
        def cycle_commit(c, deadline):
            led.append("forecasts_cycles.csv", [{"cycle": c, "saturday": "2027-01-09", "status": "logged",
                                                 "origin": "2027-01-08", "late": False}])
            a = NS(commit=True, dry=False, marker=marker)
            return RUN._commit(a, led, {"kind": "cycle", "cycle": c, "saturday": "2027-01-09", "late_at_write": False,
                                        "deadline_utc": deadline}, "forecast cycle %s (origin 2027-01-08)" % c, log)
        if os.path.exists(marker):
            os.remove(marker)
        cycle_commit("1", "2999-01-01T14:30:00Z")
        check("M3: the cycle step only commits (marker 'committed'); marker-ok refuses the weekly push",
              json.load(open(marker))["status"] == "committed" and RUN.step_marker_ok(NS(marker=marker), log) == 1)
        rc = RUN.step_push(NS(marker=marker, branch="monitor-record"), led, log)
        rem = _git(bare, "show", "monitor-record:forecasts_cycles.csv").stdout
        check("M3: the push step pushes the cycle commit; on time -> no 'late' row", rc == 0 and
              json.load(open(marker))["status"] == "pushed" and "2027-01-09,late," not in rem and "\n1,2027-01-09,logged" in rem)
        os.remove(marker)
        cycle_commit("2", "2000-01-01T14:30:00Z")
        RUN.step_push(NS(marker=marker, branch="monitor-record"), led, log)
        rem = _git(bare, "show", "monitor-record:forecasts_cycles.csv").stdout
        check("M3: a push that completes after the deadline adds and pushes the 'late' row",
              "\n2,2027-01-09,late,push completed after the deadline" in rem and
              json.load(open(marker))["late_row"] == "pushed")
        os.remove(marker)
        cycle_commit("3", "2999-01-01T14:30:00Z")
        G.push_url = lambda env=None: os.path.join(d, "no_such_remote.git")
        rc = RUN.step_push(NS(marker=marker, branch="monitor-record"), led, log)
        mk = json.load(open(marker))
        check("M3: a cycle commit whose push failed twice is dropped (not pushed later by the weekly step)",
              rc == 2 and mk["status"] == "push failed, commit dropped" and
              G.head_subject(led_dir) != "forecast cycle 3 (origin 2027-01-08)" and
              not any(r["cycle"] == "3" for r in LG.Ledger(led_dir).rows("forecasts_cycles.csv")) and
              RUN.step_marker_ok(NS(marker=marker), log) == 0)
        led = LG.Ledger(led_dir)
        check("the ledger is consistent after the drop", led.check() and led.check_history() == 2)
        # S8: a CSV edited together with the manifest passes the manifest check but not the history check
        p = os.path.join(led_dir, "forecasts_cycles.csv")
        txt = open(p).read()
        open(p, "w").write(txt.replace("2027-01-08", "2027-01-07", 1))
        led._record("forecasts_cycles.csv")
        try:
            led.check()
            led.check_history()
            check("S8: a CSV changed together with the manifest stops every step", False)
        except LG.LedgerChanged as e:
            check("S8: a CSV changed together with the manifest stops every step", "since HEAD" in str(e))
        open(p, "w").write(txt)
        led._record("forecasts_cycles.csv")
        G.commit_local(led_dir, "pack")
        led.write_once("forecast_packs/9/sheet.json", "{}")
        G.commit_local(led_dir, "pack 9")
        open(os.path.join(led_dir, "forecast_packs/9/sheet.json"), "w").write("{ }")
        led._record("forecast_packs/9/sheet.json")
        try:
            led.check_history()
            check("S8: a write-once file changed together with the manifest stops every step", False)
        except LG.LedgerChanged:
            check("S8: a write-once file changed together with the manifest stops every step", True)
    finally:
        G.push_url = real_url
    # S2: a cycle is written whole or not at all
    l2 = os.path.join(d, "l2")
    os.makedirs(l2)
    led2 = LG.Ledger(l2)
    led2.append("forecasts_cycles.csv", [{"cycle": "1", "status": "skipped"}])
    before = {f: open(os.path.join(l2, f), "rb").read() for f in os.listdir(l2) if os.path.isfile(os.path.join(l2, f))}
    try:
        with led2.transaction():
            led2.write_once("forecast_packs/2/sheet.json", "{}")
            led2.append("forecasts_ledger.csv", [{"cycle": "2"}])
            led2.append("forecasts_cycles.csv", [{"cycle": "2", "status": "logged"}])
            raise RuntimeError("crash inside write_cycle")
    except RuntimeError:
        pass
    after = {f: open(os.path.join(l2, f), "rb").read() for f in os.listdir(l2) if os.path.isfile(os.path.join(l2, f))}
    check("S2: a crash inside the cycle write leaves no part of the cycle", before == after and
          not os.path.exists(os.path.join(l2, "forecast_packs", "2", "sheet.json")) and LG.Ledger(l2).check())
    # S2: the reason of the last failed attempt is kept in the 'skipped' row
    l3 = os.path.join(d, "l3")
    os.makedirs(l3)
    led3 = LG.Ledger(l3)
    led3.write_once("forecast_packs/1/attempts/r1_1.json", json.dumps({"reason": "no analyst has 2 valid runs",
                                                                        "utc": "2027-01-09T14:00:00Z"}))
    led3.write_once("forecast_packs/1/attempts/r2_1.json", json.dumps({"reason": "cost guard",
                                                                        "utc": "2027-01-12T14:00:00Z"}))
    RUN.decide(led3, [dt.date(2027, 1, 8)], dt.datetime(2027, 1, 16, 13, 23, tzinfo=dt.timezone.utc),
               {"switch_on_saturday": "2027-01-09"}, False)
    sk = led3.rows("forecasts_cycles.csv")
    check("S2: a window with only failed attempts is written 'skipped' with the last attempt's reason",
          sk and sk[0]["reason"] == "AI step failed: cost guard", sk)
    # S1: the clock reads the run's start, not the step's time
    a = NS(start="2027-01-12T23:40:00Z", now="2027-01-13T01:30:00Z")
    check("S1: the clock reads the workflow run's start (--start)", RUN.start_utc(a) ==
          dt.datetime(2027, 1, 12, 23, 40, tzinfo=dt.timezone.utc) and
          C.grid_saturday_for(RUN.start_utc(a)) == dt.date(2027, 1, 9) and C.grid_saturday_for(RUN.now_utc(a)) is None)
    # S11: model_changes.csv writer
    n1 = LG.record_model_change(led3, "2027-03-01", 4, "claude-opus-5-5", "claude-opus-6", "retired", "forecasts-1.2.0")
    n2 = LG.record_model_change(led3, "2027-03-01", 4, "claude-opus-5-5", "claude-opus-6", "retired", "forecasts-1.2.0")
    try:
        LG.record_model_change(led3, "2027-03-01", 4, "a", "a", "", "v")
        refused = False
    except ValueError:
        refused = True
    check("S11: model_changes.csv has a writer (once per change; an empty change refused)", n1 == 1 and n2 == 0 and
          refused and led3.rows("model_changes.csv")[0]["new_id"] == "claude-opus-6")
    shutil.rmtree(d)


def t_workflow_security():
    print("check M3 in both workflow files; S9 / P19 dry push targets")
    import re
    import yaml
    files = {"draft": os.path.join(ROOT, "macro", "forecasts", "workflows", "monitor_week.yml.part4"),
             "dry": os.path.join(ROOT, ".github", "workflows", "forecast_dry.yml")}
    for nm, p in files.items():
        y = yaml.safe_load(open(p))
        job = y["jobs"]["forecasts" if nm == "draft" else "forecasts_dry"]
        steps = job["steps"]
        co = [s for s in steps if str(s.get("uses", "")).startswith("actions/checkout")]
        check("%s: the checkout keeps no credentials (persist-credentials: false)" % nm,
              co and all((s.get("with") or {}).get("persist-credentials") is False for s in co))
        envw = [l for s in steps for l in str(s.get("run", "")).split("\n") if "GITHUB_ENV" in l]
        check("%s: no token is ever written to $GITHUB_ENV" % nm, envw and not any(
            re.search(r"TOKEN|x-access-token|URL", l) for l in envw), envw)
        bad = []
        for s in steps:
            run_, env = str(s.get("run", "")), s.get("env") or {}
            pushes = "git push" in run_ or "run push" in run_ or "gh workflow" in run_
            if pushes and set(env) != {"GH_TOKEN"}:
                bad.append(("push step without its own GH_TOKEN only", s.get("name")))
            if "x-access-token" in run_ and "GH_TOKEN" not in env:
                bad.append(("URL without GH_TOKEN", s.get("name")))
            if "CLAUDE_CODE_OAUTH_TOKEN" in env and ("GH_TOKEN" in env or pushes):
                bad.append(("AI step with push rights", s.get("name")))
            if "GH_TOKEN" in env and not pushes:
                bad.append(("GH_TOKEN in a step that does not push", s.get("name")))
        check("%s: every push step holds GH_TOKEN only and builds its own URL; no AI step can push" % nm, not bad, bad)
        if nm == "draft":
            names = [s.get("name", "") for s in steps]
            ci = next(k for k, n in enumerate(names) if n.startswith("(4) + (5)"))
            check("draft: the cycle step commits locally (--commit --marker) and the next step pushes it",
                  "--commit --marker" in steps[ci]["run"] and "--push" not in steps[ci]["run"] and
                  names[ci + 1].startswith("(5b)") and "run push" in steps[ci + 1]["run"])
            wk = next(s for s in steps if s.get("name", "").startswith("Push the weekly rows"))
            check("draft: the weekly push is gated by marker-ok", "marker-ok" in wk["run"])
            check("draft: the run start comes from the monitor job (S1)", job["env"].get("RUN_START") ==
                  "${{ needs.monitor.outputs.run_start }}" and '--start "$RUN_START"' in steps[ci]["run"])
    # P19: every push target of the dry workflow, in any form (refs/heads/..., a:b, $B:$B)
    txt = open(files["dry"]).read()
    targets = []
    for blk in re.split(r"\n\s+- (?:name|uses):", txt):
        bvars = dict(re.findall(r"\b([A-Z])=([A-Za-z0-9_-]+)", blk))
        for m in re.finditer(r"git push[^\n]*", blk):
            ref = m.group(0).split()[-1].strip('"')
            ref = re.sub(r"\$\{?([A-Z])\}?", lambda x: bvars.get(x.group(1), x.group(0)), ref)
            dst = ref.split(":")[-1].replace("refs/heads/", "")
            targets.append(dst)
    check("P19: the dry workflow pushes only to forecast-dry and forecast-dry-status (%s)" % sorted(set(targets)),
          len(targets) == 2 and set(targets) <= {"forecast-dry", "forecast-dry-status"})
    planted = txt.replace("HEAD:forecast-dry", "HEAD:refs/heads/monitor-record")
    pt = [m.group(0).split()[-1].split(":")[-1].replace("refs/heads/", "") for m in re.finditer(r"git push[^\n]*", planted)]
    check("P19: the target check catches a planted refs/heads/monitor-record push", "monitor-record" in pt)
    check("dry: Python steps run with --dry and never with --commit or the push step",
          "--commit" not in txt and "run push" not in txt and "--dry" in txt)


def t_read_pack():
    print("check S6 (read pack) and S7 (banned word forms)")
    from macro.forecasts import run as RUN
    from macro.views import registry as VR
    d = tempfile.mkdtemp()
    led = LG.Ledger(d)
    vids = VR.VIEW_IDS[:4]
    rows = [{"month": "2026-11", "member": v, "level": "A", "item": "US", "stance": st} for v, st in
            zip(vids, (1, 1, 0, 0))]
    rows += [{"month": "2026-11", "member": v, "level": "A", "item": "GOLD", "stance": 0} for v in vids]
    rows += [{"month": "2026-11", "member": "E1", "level": "A", "item": "US", "stance": 1},
             {"month": "2026-11", "member": "E1", "level": "A", "item": "GOLD", "stance": 0}]
    with open(os.path.join(d, "views_ledger.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["month", "member", "level", "item", "stance"])
        w.writeheader()
        w.writerows(rows)
    near = RUN.views_near(rows, "2026-11")
    check("S6: views nearest to changing E1's lean, by hand (US: 1 view; GOLD: 2 views)",
          near[0] == {"item": "US", "now": "up", "k": 1, "n": 4} and near[1]["item"] == "GOLD" and near[1]["k"] == 2,
          near)
    line = RUN.views_score_line(rows, dt.datetime(2027, 6, 10, tzinfo=dt.timezone.utc))
    check("S6: the views' scoreboard line comes from data", line.startswith("1 live months logged") and
          "1 with a 6-month window ended, 0 with a 12-month" in line, line)
    led.append("situations_ledger.csv", [{"week": "2027-01-02", "situation": "S01", "version": v, "state": "on"}
                                         for v in ("with", "without")] +
               [{"week": "2027-01-02", "situation": "S12", "version": v, "state": "on"} for v in ("with", "without")])
    led.write_once("reads/2026-12.json", json.dumps({"states": {"S01|with": "off", "S01|without": "off",
                                                                "S12|with": "on", "S12|without": "on"},
                                                     "states_week": "2026-12-05"}))
    led.append("forecasts_cycles.csv", [{"cycle": "1", "status": "logged", "origin": "2027-01-08"}])
    led.append("forecasts_ledger.csv", [{"cycle": "1", "analyst": a, "event_id": "C1_Y10_UP", "horizon": "4",
                                         "p": 0.4, "status": "logged"} for a in E.ANALYSTS])
    hist = {"situations": {"S12": {"main": {"with|design": {"episodes": 4, "hits": 3, "eligible_months": 100,
                                                            "usual": 0.6}}}}}
    check("S6: the record line says 'rose' for a situation whose claim is a rise", "the target rose in 3" in
          RUN.record_line(hist, "S12", "rise") and "fell" in RUN.record_line(hist, "S12", "fall"))
    f = RUN.collect(led, close=(), near=[{"name": "Credit squeeze", "change": "off", "threshold": "55",
                                          "detail": "lowest leg 58"}], now=dt.datetime(2027, 2, 6, tzinfo=dt.timezone.utc))
    check("S6: what changed is read against the last read, not the last week",
          any("S01 (with version) went from off to on since the read of 2026-12-05" == x for x in f["changed"]) and
          not any("S12" in x for x in f["changed"]), f["changed"])
    check("S6: the newest cycle's logged means of the six analysts are in the pack",
          f["forecast_means"]["n"] == 6 and set(f["forecast_means"]["means"]) == set(E.ANALYSTS))
    check("S6: views near a change and the views' line are in the facts", f["views_near"] and
          f["scoreboard"][-1]["line"].startswith("1 live months logged"))
    pk = RD.build_pack(f)
    txt = RD.script_text(pk)
    check("S6: the script's fallback has no bare digit (thresholds and counts are tokens)",
          RD.check_text(txt, pk, writer=False) == [], RD.check_text(txt, pk, writer=False))
    check("S6: the analysts' means are tokens", "fc_control_C1_Y10_UP_4" in pk.tokens and "{{fc_n}}" in txt)
    bad = lambda w: any("banned" in x for x in RD.check_text(txt.replace("Taken together", w + " together"), pk,   # noqa
                                                              writer=False))
    check("S7: inflected banned words are refused (buying, sold, won't, certainly, headwinds)",
          all(bad(w) for w in ("Buying", "sold", "won't", "certainly", "headwinds", "skewed")))
    check("S7: words that only contain a banned word pass (willow, solder, Mustang)",
          not any(bad(w) for w in ("willow", "solder", "Mustang")))
    shutil.rmtree(d)


def t_scenario_skip():
    print("check S4: tools or another model in the scenario run skip the cycle")
    from macro.forecasts import run as RUN
    d = tempfile.mkdtemp()
    mon, fc = FX.make(d, start=dt.date(2004, 1, 2), end=dt.date(2026, 12, 18))
    led_dir = os.path.join(d, "led")
    os.makedirs(led_dir)
    stub_env("scentools", d)
    rc = RUN.main(["cycle", "--monitor", mon, "--forecast", fc, "--raw", d, "--ledger", led_dir, "--dry", "--no-board",
                   "--start", "2026-12-19T13:30:00Z", "--now", "2026-12-19T15:00:00Z"])
    led = LG.Ledger(led_dir)
    cy = led.rows("forecasts_cycles.csv")
    check("S4: tools present in the scenario run -> the cycle is 'skipped', no answer row is logged",
          rc == 0 and len(cy) == 1 and cy[0]["status"] == "skipped" and cy[0]["reason"] == "tools present (scenario run)"
          and not led.rows("forecasts_ledger.csv"), cy)
    shutil.rmtree(d)


# ================================================================== forecasts-1.1.1: recheck R5-R8 (08c0347)
def _board12():
    """An invented board in the shape of sheet.board_block: 12 groups (one without a score) and tiles of every class
    (C and L must never reach the pack)."""
    from macro.monitor import registry as MR
    gs = {g: (None if k == 3 else 40 + k) for k, g in enumerate(MR.GROUP_IDS)}
    tiles = [{"id": "curve", "name": "Yield curve", "what": "10y minus 3m", "value": -0.42, "unit": "pt", "score": 81,
              "fifth": 5, "data_month": "2026-12", "age": 0, "group": "growth", "cls": "A"},
             {"id": "skew", "name": "Skew index", "what": "Cboe SKEW", "value": 141.2, "unit": "", "score": 63,
              "fifth": 4, "data_month": "2026-12", "age": 0, "group": "priced", "cls": "B"},
             {"id": "est", "name": "Estimate", "what": "w", "value": 7.0, "unit": "", "score": 50, "fifth": 3,
              "data_month": "2026-12", "age": 0, "group": "growth", "cls": "C"},
             {"id": "lic", "name": "Licensed", "what": "w", "value": 9.0, "unit": "", "score": 10, "fifth": 1,
              "data_month": "2026-12", "age": 0, "group": "priced", "cls": "L"}]
    return {"tiles": tiles, "group_scores": gs, "asof": "2027-01-09"}


def t_recheck_r5():
    print("recheck R5: the read pack carries the board as the sheet shows it (4.20 item 9, 4.11 item 2)")
    import argparse
    from macro.forecasts import run as RUN
    from macro.monitor import registry as MR
    b = _board12()
    f = {"views": {"month": "2026-12", "lean": [{"dir": "up", "item": "US"}], "split": []},
         "scoreboard": [{"what": "forecasts", "line": "no look read yet", "behind": False}], "board": b}
    pk = RD.build_pack(f)
    bt = {k for k in pk.tokens if k.startswith("board_")}
    want = {"board_asof"} | {"board_group_%s" % g for g in MR.GROUP_IDS} | {
        "board_tile_%s%s" % (i, suf) for i in ("curve", "skew") for suf in ("", "_value", "_score", "_fifth", "_month")}
    check("R5: the pack carries the 12 group scores and the class A-B tiles as tokens, and no other board figure",
          bt == want and set(pk.board) == want and sorted(RD.pack_json(pk)["board_tokens"]) == sorted(want),
          sorted(bt ^ want))
    check("R5: token values are the sheet's figures (group score, 'n/a', tile score, value with unit, data month)",
          pk.tokens["board_group_%s" % MR.GROUP_IDS[0]] == "40" and pk.tokens["board_group_%s" % MR.GROUP_IDS[3]] == "n/a"
          and pk.tokens["board_tile_curve_score"] == "81" and pk.tokens["board_tile_curve_value"] == "-0.42 pt" and
          pk.tokens["board_tile_skew_month"] == "2026-12" and "score 81 (fifth 5)" in pk.tokens["board_tile_curve"])
    check("R5: no class C or L tile and no figure of one enters the pack",
          not any("est" in k.split("_") or "lic" in k.split("_") for k in pk.tokens) and
          "7.0" not in json.dumps(pk.tokens) and "9.0" not in json.dumps(pk.tokens))
    txt = RD.script_text(pk)
    check("R5: the script-written fallback passes the script check with the board tokens in the pack",
          RD.check_text(txt, pk, writer=False) == [], RD.check_text(txt, pk, writer=False))
    b1 = pk.blocks[1]
    use = txt.replace(b1, b1 + " The growth group reads {{board_group_growth}} and the curve tile scores "
                                "{{board_tile_curve_score}} on the board of {{board_asof}}.", 1)
    check("R5: a text that writes board figures as tokens passes the number check", RD.check_text(use, pk, writer=False)
          == [], RD.check_text(use, pk, writer=False))
    check("R5: a board figure written as a bare number is refused (digit outside a token)", any(
        "digit" in x for x in RD.check_text(use.replace("{{board_tile_curve_score}}", "81"), pk, writer=False)))
    check("R5: a board figure that is not in the pack (class C tile, other board figure) is refused", all(any(
        "not in the pack" in x for x in RD.check_text(use.replace("{{board_tile_curve_score}}", "{{%s}}" % n), pk,
                                                      writer=False)) for n in ("board_tile_est_score", "board_g_growth")))
    check("R5: the filled text shows the board's figures", "reads 40 and the curve tile scores 81 on the board of "
          "2027-01-09" in RD.fill(use, pk))
    pk0 = RD.build_pack({"scoreboard": []})
    check("R5: without a board the pack says so by one token (board_note) and the fallback still passes",
          [k for k in pk0.tokens if k.startswith("board_")] == ["board_note"] and
          RD.check_text(RD.script_text(pk0), pk0, writer=False) == [])
    d = tempfile.mkdtemp()
    stub_env("checkfail", d)
    res = RD.run(pk)
    check("R5: the fallback read is checked and recorded with the board tokens in the pack",
          res["source"].startswith("script") and res["record"].get("fallback_check") == [], res["record"].get(
              "fallback_check"))
    # the run's own step: board computed by the sheet's function, carried into reads/<month>.json
    saved = (RUN.board_fn_real,)
    import macro.views.inputs as VI
    from macro.forecasts import situations_ledger as SLm
    saved_vi, saved_cn = VI.full_grid, SLm.close_and_near
    seen = []
    try:
        RUN.board_fn_real = lambda raw: (lambda o: (seen.append((raw, o)), {k: v for k, v in b.items() if k != "asof"})[1])
        VI.full_grid = lambda raw, cut=None: {"S": None}
        SLm.close_and_near = lambda S, month, sits=None: (set(), [])
        nb = RUN.read_board(argparse.Namespace(raw="RAWDIR", no_board=False), dt.datetime(2027, 1, 9, 14, 0), log=lambda *x: None)
        check("R5: read_board uses the sheet's board function at the run's date", seen == [("RAWDIR", dt.date(2027, 1, 9))]
              and nb["asof"] == "2027-01-09" and nb["group_scores"] == b["group_scores"])
        led_dir = os.path.join(d, "led")
        os.makedirs(led_dir)
        stub_env("ok", d)
        rc = RUN.main(["read", "--ledger", led_dir, "--raw", "RAWDIR", "--now", "2027-01-09T15:00:00Z"])
        j = json.load(open(os.path.join(led_dir, "reads", "2027-01.json")))
        check("R5: the stored read's pack holds the board tokens (step read, end to end on the stub)",
              rc == 0 and set(j["pack"]["board_tokens"]) == want and j["pack"]["tokens"]["board_tile_skew_score"] == "63"
              and j["record"]["fallback_check"] == [], (rc, sorted(j["pack"].get("board_tokens", []))[:3]))
        RUN.board_fn_real = lambda raw: (lambda o: (_ for _ in ()).throw(ValueError("broken level series")))
        nb = RUN.read_board(argparse.Namespace(raw="RAWDIR", no_board=False), dt.datetime(2027, 1, 9), log=lambda *x: None)
        check("R5: a board that cannot be computed gives no board (the read goes on with board_note)", nb is None)
    finally:
        RUN.board_fn_real = saved[0]
        VI.full_grid, SLm.close_and_near = saved_vi, saved_cn
    shutil.rmtree(d)


def t_recheck_r6():
    print("recheck R6: the writer prompt and the script check refuse the same word forms")
    import re
    pk = RD.build_pack({"views": {"month": "2026-12", "lean": [{"dir": "up", "item": "US"}], "split": []},
                        "scoreboard": [{"what": "forecasts", "line": "no look read yet", "behind": False}],
                        "board": _board12()})
    seen_p = []

    def cap(prompt, guard):
        seen_p.append(prompt)
        raise AI.CapReached("test")
    RD.run(pk, run_fn=cap)
    m = re.search(r"Do not use these\s+words[^:]*:\s*(.*?)\.\s+Block 8", seen_p[0], re.S) if seen_p else None
    listed = [x.strip() for x in m.group(1).replace("\n", " ").split(",")] if m else []
    refused = [x for w in RD.BANNED for x in RD.BANNED_FORMS.get(w, [w])]
    check("R6: the writer prompt lists every form the script check refuses (bought, uncertain, bull, risk on ...)",
          set(refused) <= set(listed) and all(x in listed for x in ("bought", "uncertain", "bull", "risk on", "won't")),
          sorted(set(refused) - set(listed))[:6])
    base = RD.script_text(pk)
    check("R6: and every form the prompt lists is refused by the script check", listed and all(any(
        "banned" in x for x in RD.check_text(base.replace("Taken together", w + " together"), pk, writer=False))
        for w in listed), [w for w in listed if not any("banned" in x for x in RD.check_text(
            base.replace("Taken together", w + " together"), pk, writer=False))][:5])


def t_recheck_r7_r8():
    print("recheck R7 (limit line) and R8 (header of the workflow to be copied)")
    r1 = "Front-futures series (copper) jump on roll days; WTI spot is not a traded contract."
    code = "".join(open(os.path.join(dp, x), errors="ignore").read() for dp, _d, fs in
                   os.walk(os.path.join(ROOT, "macro", "forecasts")) for x in fs)
    check("R7: score.LIMITS carries the R1 line; the old words (copper, cocoa) are nowhere in macro/forecasts",
          r1 in SC.LIMITS and not any("copper, cocoa" in x for x in SC.LIMITS) and "copper, cocoa" not in code)
    # R8: the draft workflow's header does not call itself a draft (it becomes the live file by a plain copy)
    lines = open(os.path.join(ROOT, "macro", "forecasts", "workflows", "monitor_week.yml.part4")).read().split("\n")
    head = []
    for ln in lines:
        if not ln.startswith("#"):
            break
        head.append(ln)
    check("R8: the header comment holds no 'DRAFT' and no 'NOT switched on' (true after the copy)",
          head and not any("DRAFT" in x or "not switched on" in x.lower() for x in head) and
          any("monitor_week.yml.part4" in x for x in head))


def main():
    t_events_hash()
    t_clock()
    t_events()
    t_frozen()
    t_board_block()
    t_ai()
    t_scores()
    t_scenario_read()
    t_situations()
    t_soft_fail()
    t_void_cocoa()
    t_m1_no_reading()
    t_rates_and_labels_planted()
    t_ai_more()
    t_push_and_history()
    t_workflow_security()
    t_read_pack()
    t_scenario_skip()
    t_recheck_r5()
    t_recheck_r6()
    t_recheck_r7_r8()
    t_cycle_end_to_end()
    t_truncation()
    print("\n%d checks passed, %d failed" % (N_OK[0], len(FAIL)))
    if FAIL:
        print("FAILED: " + ", ".join(FAIL))
        sys.exit(1)
    print("FORECASTS SMOKE OK")


if __name__ == "__main__":
    main()
