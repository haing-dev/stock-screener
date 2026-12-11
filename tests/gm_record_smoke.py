"""Smoke test of the strategy record (tools/gm_live/record.py gm_live-2.0.0 and week.py; gm/CHANGES.md "Strategy record:
live returns of the ten lines, weekly estimate, health flags, two data entries, simple pages", registered 2026-12-06).
Invented series and mock loaders only; no engine run, no market data.

Checks:
  gate R     corr rule (>= 24 non-zero months): identical PASS, noisy FAIL, a missing month FAILS; tolerance rule (sparse):
             0.0005 passes, 0.0006 fails
  ledger     returns.csv: first run appends 'live' rows; a re-run appends nothing; a move of 0.00005 is not a restatement,
             0.0001 is; a status change is; old rows never change; months after the run are kept
  checks     a line held without a return, a failed gate, a failed positions gate, a holding cut -> 'held, not verified'
             with the reason; all clear -> 'official'; spx / cash official when present
  D3         gap fill: never before 2026-12; a trailing missing month after the last bar is filled only when the month is
             complete in the trading days and the daily file reaches its last trading day; low match rate -> not filled;
             truncation (cutting the days at a date leaves every earlier fill unchanged); reproduction (the patched
             loader returns the unpatched series on every month before 2026-12 and restores itself)
  bands      waiting below 36 live months; band A on / off on invented series; the 7.14 bootstrap is seeded (same value
             twice)
  week       the estimate's arithmetic and risk coverage on invented positions and prices; the previous-Friday window
  risk       the eleventh line 'risk' (risk candidate ADDENDUM): saved reference read only with its sha256; GATE R on
             it; 'before the rules were written' before 2027-01; the ten lines' rows unchanged with the line added
  drafts     the three draft workflows parse, are not in .github/workflows, and the live gm_live.yml is unchanged
python3 tests/gm_record_smoke.py      (also run from tests/run_tests.py)
"""
import hashlib
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools", "bbgq"), os.path.join(ROOT, "tools", "bbgq", "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tools.gm_live import record as RC  # noqa: E402
from tools.gm_live import week as WK  # noqa: E402

GM_LIVE_YML_SHA = "6cb7380bc4207c57"      # .github/workflows/gm_live.yml as switched on 2026-12-03 (gm/CHANGES.md)


def _gate(check):
    idx = pd.period_range("2011-01", "2026-09", freq="M")
    rng = np.random.default_rng(1)
    ref = pd.Series(rng.normal(0, 0.02, len(idx)), index=idx)
    check("gate R: identical line passes on the correlation rule", RC.gate_r_line(ref, ref)["ok"] and
          RC.gate_r_line(ref, ref)["rule"] == "corr")
    noisy = ref + rng.normal(0, 0.01, len(idx))
    check("gate R: a noisy line fails (corr < 0.99)", not RC.gate_r_line(noisy, ref)["ok"])
    miss = ref.copy()
    miss.iloc[5] = np.nan
    check("gate R: a missing month fails", not RC.gate_r_line(miss, ref)["ok"] and RC.gate_r_line(miss, ref)["missing"] == 1)
    sp = pd.Series(0.0, index=idx)
    sp.iloc[:10] = 0.01
    a = sp.copy()
    a.iloc[3] += 0.0005
    b = sp.copy()
    b.iloc[3] += 0.0006
    check("gate R: sparse line uses the 0.0005 tolerance (0.0005 passes, 0.0006 fails)",
          RC.gate_r_line(a, sp)["rule"] == "tolerance" and RC.gate_r_line(a, sp)["ok"] and not RC.gate_r_line(b, sp)["ok"])


def _ledger(check):
    comp = [("2026-10", "book", 0.01, RC.OFFICIAL, ""), ("2026-10", "cash", 0.003, RC.OFFICIAL, "")]
    rows, add, res = RC.returns_update([], comp, "t1")
    check("returns ledger: first run appends 'live' rows", len(rows) == 2 and all(r[1] == "live" for r in rows) and
          len(add) == 2 and not res and rows[0][3] == "0.01000000")
    rows2, add2, res2 = RC.returns_update(rows, comp, "t2")
    check("returns ledger: a re-run appends nothing", rows2 == rows and not add2 and not res2)
    rows3, _a, res3 = RC.returns_update(rows, [("2026-10", "book", 0.01005, RC.OFFICIAL, "")], "t3")
    check("returns ledger: a move of 0.00005 is not a restatement", rows3 == rows and not res3)
    rows4, _a, res4 = RC.returns_update(rows, [("2026-10", "book", 0.0102, RC.OFFICIAL, "")], "t4")
    check("returns ledger: a move of 0.0002 is appended as 'live-restated', old rows unchanged",
          len(rows4) == 3 and rows4[:2] == rows and rows4[2][1] == "live-restated" and res4 == [("2026-10", "book")])
    rows5, _a, res5 = RC.returns_update(rows4, [("2026-10", "book", 0.0102, RC.HELD, "x")], "t5")
    check("returns ledger: a status change is a restatement; the newest row counts next time",
          len(rows5) == 4 and RC.newest(rows5)[("2026-10", "book")][4] == RC.HELD and res5)
    tmp = tempfile.mkdtemp()
    p = os.path.join(tmp, "returns.csv")
    RC.write_returns(p, rows5)
    check("returns ledger: csv round trip with the registered columns", RC.read_returns(p) == rows5)
    check("live months: from 2026-10 to the decision month", [str(x) for x in RC.live_months(pd.Period("2026-12", "M"))]
          == ["2026-10", "2026-11", "2026-12"] and RC.live_months(pd.Period("2026-09", "M")) == [])


def _fake_res(stale=False):
    idx = pd.period_range("2026-06", "2026-11", freq="M")
    pos = pd.DataFrame({"eq_us_spx": 1.0, "cm_cattle": 0.5}, index=idx)
    RE = pd.DataFrame({"eq_us_spx": 0.01, "cm_cattle": 0.02}, index=idx)
    if stale:
        RE.loc[pd.Period("2026-11", "M"), "cm_cattle"] = np.nan
    days = pd.bdate_range("2026-06-01", "2026-12-04")
    run = {k: {"pos": pos, "R_earn": RE, "net": pd.Series(0.01, index=idx)} for k in ("book", "base") + RC.PODS}
    lines = {k: pd.Series(0.01, index=idx) for k in RC.LINES}
    lines.update(spx=pd.Series(0.02, index=idx), cash=pd.Series(np.nan, index=idx))
    return {"lines": lines, "runs": run, "run": {"days": days, "R": RE},
            "card": {"pos": {}, "held": {"card 4 R1": pd.Series(False, index=idx)}, "view": {"R1": RE}}}


def _checks(check):
    t = pd.Period("2026-11", "M")
    v, st, why = RC.month_checks("book", t, _fake_res(), True, True)
    check("month checks: all clear -> official", st == RC.OFFICIAL and why == "" and abs(v - 0.01) < 1e-12)
    v, st, why = RC.month_checks("book", t, _fake_res(stale=True), True, True)
    check("month checks: held without a return -> held, with the market named", st == RC.HELD and "cm_cattle" in why)
    v, st, why = RC.month_checks("book", t, _fake_res(), False, True, "corr 0.9")
    check("month checks: GATE R failed -> held", st == RC.HELD and "GATE R" in why)
    v, st, why = RC.month_checks("book", t, _fake_res(), True, False)
    check("month checks: positions gate failed -> held", st == RC.HELD and "GATE CONTINUITY" in why)
    r = _fake_res()
    r["run"]["days"] = pd.bdate_range("2026-06-01", "2026-11-30")
    v, st, why = RC.month_checks("book", t, r, True, True)
    check("month checks: holding cut at month-end -> held", st == RC.HELD and "holding cut" in why)
    check("month checks: spx official with a value, cash held without one",
          RC.month_checks("spx", t, _fake_res(), True, True)[1] == RC.OFFICIAL and
          RC.month_checks("cash", t, _fake_res(), True, True)[1] == RC.HELD)


class _P:
    COMMOD = {"cm_cattle": (None, "LE=F", "lc.f", None), "cm_coffee": (None, "KC=F", "kc.f", None)}

    def __init__(self, Y):
        self._y = Y

    def Y(self, sym):
        return self._y[sym].copy()


class _DL:
    def __init__(self, d):
        self._d = d

    def yahoo_daily(self, sym):
        return self._d.get(sym)


def _d3(check):
    grid = pd.period_range("2025-01", "2027-01", freq="M")
    days = pd.bdate_range("2025-01-01", "2027-01-08")
    lvl = pd.Series(np.linspace(100, 130, len(days)), index=days)
    me = lvl.groupby(days.to_period("M")).last().reindex(grid)
    y1 = me.copy()
    y1.loc[pd.Period("2026-11", "M")] = np.nan            # before 2026-12: never filled
    y1.loc[pd.Period("2026-12", "M"):] = np.nan           # trailing months after the last bar
    y2 = me * 1.03                                        # 3% off: match rate 0
    y2.loc[pd.Period("2026-12", "M"):] = np.nan
    P = _P({"LE=F": y1, "KC=F": y2})
    DL = _DL({"LE=F": lvl, "KC=F": lvl})
    rows, fills = RC.fill_plan(P, DL, days)
    f = fills.get("LE=F")
    check("D3: a trailing missing month from 2026-12 is filled with the daily last close; 2026-11 never",
          f is not None and list(map(str, f.index)) == ["2026-12"] and abs(f.iloc[0] - me[pd.Period("2026-12", "M")]) < 1e-9,
          str(f))
    check("D3: 2027-01 is not filled (the month is not complete in the trading days)",
          f is not None and pd.Period("2027-01", "M") not in f.index)
    check("D3: a symbol with a match rate below 95% is not filled", "KC=F" not in fills and
          [r for r in rows if r["symbol"] == "KC=F"][0]["use"] is False)
    days_c = days[days <= pd.Timestamp("2026-12-15")]
    _r2, fills2 = RC.fill_plan(P, DL, days_c)
    check("D3 truncation: with the days cut mid-December no month is filled; with them cut at 2027-01-08 the earlier "
          "fill is unchanged", "LE=F" not in fills2 and
          RC.fill_plan(P, DL, days[days <= pd.Timestamp("2027-01-08")])[1]["LE=F"].equals(f))

    class _M(dict):
        pass
    import types
    Pmod = types.SimpleNamespace(Y=P.Y)
    M = _M(P=Pmod, G=types.SimpleNamespace())
    before = Pmod.Y("LE=F")
    with RC.filled(M, fills):
        inside = Pmod.Y("LE=F")
    after = Pmod.Y("LE=F")
    early = inside.index < pd.Period("2026-12", "M")
    check("D3 reproduction: inside the patch every month before 2026-12 equals the unpatched series; the loader is "
          "restored after", inside[early].equals(before[early]) and pd.notna(inside[pd.Period("2026-12", "M")]) and
          after.equals(before))


def _bands(check):
    live = pd.Series(0.01, index=pd.period_range("2026-10", periods=10, freq="M"))
    check("bands: waiting below 36 live months", RC.rolling_band_a(live, pd.Series([0.01] * 100))["state"] == "waiting")
    d = pd.Series(np.r_[np.full(60, 0.01), np.full(60, 0.02)])
    low = pd.Series(np.full(36, -0.01), index=pd.period_range("2026-10", periods=36, freq="M"))
    high = pd.Series(np.full(36, 0.03), index=pd.period_range("2026-10", periods=36, freq="M"))
    check("bands: A on when the live 36-month mean is below the design 10th percentile, off above",
          RC.rolling_band_a(low, d)["state"] == "on" and RC.rolling_band_a(high, d)["state"] == "off")
    x = np.random.default_rng(3).normal(0.003, 0.03, 189)
    a, b = RC.boot_sharpe_p10(x, reps=300), RC.boot_sharpe_p10(x, reps=300)
    check("bands: the 7.14 bootstrap is seeded (same value twice)", a == b)


def _week(check):
    days = pd.DatetimeIndex(pd.bdate_range("2026-12-01", "2026-12-11"))
    pr = pd.DataFrame({"a": 0.01, "b": -0.02}, index=days)
    pr.loc[days[-1], "b"] = np.nan
    pos = pd.Series({"a": 2.0, "b": 1.0, "c": 0.0})
    vol = pd.Series({"a": 0.1, "b": 0.3})
    est, cov, n, miss = WK.estimate(pos, vol, pr, days[0], days[-1], 0.5)
    ea = (1.01 ** 8 - 1) * 2.0
    eb = ((0.98) ** 7 - 1) * 1.0
    check("week: estimate = held size x sum position x compounded price return; risk covered by the latest day",
          abs(est - 0.5 * (ea + eb)) < 1e-12 and abs(cov - 0.2 / 0.5) < 1e-12 and n == 2 and miss == ["b"])
    W = WK.windows(days, pd.Timestamp("2026-12-12"))
    check("week: the previous Friday of Friday 2026-12-11 is 2026-12-04", str(W["prev_friday"].date()) == "2026-12-04"
          and str(W["latest"].date()) == "2026-12-11")


def _drafts(check):
    import yaml
    ok = True
    for p in ("tools/gm_live/gm_live.yml.draft", "tools/gm_live/gm_week.yml.draft", "gm_site/gm_site.yml.draft"):
        try:
            yaml.safe_load(open(os.path.join(ROOT, p), encoding="utf-8"))
        except Exception:  # noqa: BLE001
            ok = False
    wf = os.listdir(os.path.join(ROOT, ".github", "workflows"))
    sha = hashlib.sha256(open(os.path.join(ROOT, ".github", "workflows", "gm_live.yml"), "rb").read()).hexdigest()
    live_txt = open(os.path.join(ROOT, ".github", "workflows", "gm_live.yml"), encoding="utf-8").read()
    draft_txt = open(os.path.join(ROOT, "tools", "gm_live", "gm_live.yml.draft"), encoding="utf-8").read()
    switched = live_txt == draft_txt                              # check S13: after the switch-on commit
    check("drafts: three draft workflows parse; gm_live.yml is either the 2026-12-03 file or, after the switch-on, the "
          "draft itself",
          ok and (sha.startswith(GM_LIVE_YML_SHA) or switched), sha[:16])


def _amend(check):
    """Amendment A (2026-12-06): A1, A2, A3, A5, A9 (D2 check function)."""
    t = pd.Period("2026-11", "M")
    res = _fake_res()
    gr = {k: {"ok": True} for k in RC.ALL}
    first = RC.compute_returns(res, t, gr, True)
    old, _a, _r = RC.returns_update([], first, "t1")
    bad = {k: {"ok": False, "corr": 0.5, "missing": 0, "maxdiff": 0.1} for k in RC.ALL}
    again = RC.compute_returns(res, t, bad, False, old)
    rows, add, rest = RC.returns_update(old, again, "t2")
    check("A1: a later run with failed run-level checks keeps unchanged official months (no restatement)",
          not rest and rows == old and all(c[3] == RC.OFFICIAL for c in again if c[1] == "book"))
    res2 = _fake_res()
    res2["lines"]["book"] = res2["lines"]["book"] + 0.001
    moved = RC.compute_returns(res2, t, bad, False, old)
    check("A1: a moved month gets the run-level checks (held)", [c for c in moved if c[1] == "book" and c[0] == "2026-11"]
          [0][3] == RC.HELD)
    h = [["2026-11", "live", "book", "0.01000000", RC.HELD, "holding cut", "t", "x"]]
    _rows, _a2, r2 = RC.returns_update(h, [("2026-11", "book", 0.01, RC.HELD, "holding cut; positions gate failed")], "t3")
    _rows, _a3, r3 = RC.returns_update(h, [("2026-11", "book", 0.01, RC.HELD, "holding cut")], "t3")
    check("A2: a changed reason on a held row is a restatement; the same reason is not", r2 and not r3)
    fr = [{"market": "cm_cattle", "symbol": "LE=F", "use": True, "months": ["2026-12"]}]
    check("A3: filled market-months are named for the month and the month after",
          RC.filled_by_month(fr) == {"2026-12": ["cm_cattle (LE=F)"]})
    grid = pd.period_range("2025-01", "2027-01", freq="M")
    days = pd.bdate_range("2025-01-01", "2027-01-08")
    lvl = pd.Series(np.linspace(100, 130, len(days)), index=days)
    me = lvl.groupby(days.to_period("M")).last().reindex(grid)
    y = me.copy()
    y.loc[pd.Period("2026-12", "M"):] = np.nan
    lv2 = lvl[(lvl.index < pd.Timestamp("2026-12-24")) | (lvl.index > pd.Timestamp("2026-12-31"))]
    _r, f2 = RC.fill_plan(_P({"LE=F": y, "KC=F": y}), _DL({"LE=F": lv2}), days)
    check("A3: no fill when the month's last daily close is more than two trading days before its last trading day",
          "LE=F" not in f2)
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, "lines.json"), "w").write('{"old": 1}')
    st1 = RC.write_lines(tmp, False)
    kept = open(os.path.join(tmp, "lines.json")).read()
    st2 = RC.write_lines(tmp, True, make=lambda: {"positions_gate": True, "decision": "2026-11"})
    check("A5: lines.json carried through on a failed positions gate, written on a pass with the gate and decision",
          st1 == "carried" and kept == '{"old": 1}' and st2 == "written" and
          '"decision": "2026-11"' in open(os.path.join(tmp, "lines.json")).read())
    from tools.gm_live import rates as RT
    boe = RT.parse_boe("DATE,IUDBEDR\n02 Jan 1990,10.00\n03 Jan 1990,10.40\n28 Feb 1990,10.20\n30 Oct 2026,3.50\n",
                       "IUDBEDR")
    oecd_txt = ("STRUCTURE,STRUCTURE_ID,ACTION,REF_AREA,FREQ,MEASURE,UNIT_MEASURE,ACTIVITY,ADJUSTMENT,TRANSFORMATION,"
                "TIME_HORIZ,METHODOLOGY,TIME_PERIOD,OBS_VALUE\n" +
                "".join("D,X,I,GBR,M,IR3TIB,PA,_Z,_Z,_Z,_Z,N,%s,%s\n" % (m, v) for m, v in
                        (("1990-01", "10.10"), ("1990-02", "10.60"), ("2026-10", "3.80"))) +
                "D,X,I,GBR,M,IR3TIB,PA,_Z,_Z,_Z,_Z,X,1990-01,9.0\n")
    om, listed = RT.parse_oecd(oecd_txt)
    ref = {"1990-01": 10.10, "1990-02": 10.60, "2026-01": 3.71}
    r = RT.check(boe, ref, "2026-12")
    r_bad = RT.check(boe, {"1990-01": 11.0, "1990-02": 11.0}, "2026-12")
    r_old = RT.check({"1990-01": 10.0}, ref, "2026-12")
    check("D2 / E1 check: BoE daily -> monthly mean, OECD SDMX csv (the longest series of several), mean absolute "
          "difference on months up to 2010-12 only, 0.25 bar, unavailable without an observation after 2026-01",
          abs(boe["1990-01"] - 10.2) < 1e-9 and om == {"1990-01": 10.1, "1990-02": 10.6, "2026-10": 3.8} and
          len(listed) == 2 and abs(r["mean_abs_diff"] - 0.25) < 1e-9 and r["pass"] and not r_bad["pass"] and
          not r_old["pass"] and "not available" in r_old["verdict"] and RT.check(om, ref, "2026-12")["pass"])
    import types
    grid = pd.period_range("2025-06", "2026-12", freq="M")
    Pm = types.SimpleNamespace(rate3m=lambda cc: pd.Series(3.71, index=grid))
    tmp2 = tempfile.mkdtemp()
    os.makedirs(os.path.join(tmp2, "research"))
    RT.write_monthly(os.path.join(tmp2, "research", RT.FILES["GB"]), {"2026-09": 4.0, "2026-10": 4.1, "2026-11": 4.2})
    with RT.spliced({"P": Pm}, tmp2, {"GB": True, "EZ": True}):
        g, e = Pm.rate3m("GB"), Pm.rate3m("EZ")
    after = Pm.rate3m("GB")
    with RT.spliced({"P": Pm}, tmp2, {"GB": False}):
        off = Pm.rate3m("GB")
    check("D2 / E1 splice: from 2026-10 only (2026-09 keeps the engine's value); a country without a file unchanged; "
          "not adopted -> unchanged; restored after",
          g[pd.Period("2026-09", "M")] == 3.71 and g[pd.Period("2026-10", "M")] == 4.1 and
          g[pd.Period("2026-12", "M")] == 3.71 and (e == 3.71).all() and (off == 3.71).all() and (after == 3.71).all())
    W = WK.windows(pd.bdate_range("2026-12-01", "2026-12-15"), pd.Timestamp("2026-12-16"))
    check("A4: last complete week = trading days after Friday 2026-12-04 through Friday 2026-12-11 on a Tuesday run",
          str(W["week_after"].date()) == "2026-12-04" and str(W["week_last"].date()) == "2026-12-11")


def _risk(check):
    """Risk candidate ADDENDUM (the eleventh line 'risk', items a-e): GATE R against the saved series with its sha256,
    the before-the-rules period, the line added without touching the ten lines' rows, no band for it."""
    ref, why = RC.read_risk_ref()
    check("risk: the saved reference series is read only with the registered sha256 (189 months 2011-01..2026-09)",
          ref is not None and why == "" and len(ref) == 189 and str(ref.index[0]) == "2011-01" and
          str(ref.index[-1]) == "2026-09")
    bad_ref, why_bad = RC.read_risk_ref(want="0" * 64)
    check("risk: a reference file with another sha256 is refused (GATE R then fails with the reason)",
          bad_ref is None and "differs" in why_bad and not RC.gate_r_risk({"risk": ref}, want="0" * 64)["ok"])
    g_ok = RC.gate_r_risk({"risk": ref})
    noisy = ref + np.random.default_rng(1).normal(0, 0.02, len(ref))
    check("risk: GATE R passes on the saved series itself and fails on a noisy one (corr rule, 0.99)",
          g_ok["ok"] and g_ok["rule"] == "corr" and not RC.gate_r_risk({"risk": noisy})["ok"] and
          not RC.gate_r_risk({})["ok"])
    check("risk: rows before 2027-01 are 'before the rules were written', from 2027-01 'live'; other lines always live",
          RC.period_of("2026-12", "risk") == RC.RISK_BEFORE and RC.period_of("2027-01", "risk") == "live" and
          RC.period_of("2026-10", "book") == "live")
    t = pd.Period("2026-11", "M")
    res = _fake_res()
    gr = {k: {"ok": True} for k in RC.ALL}
    ten = RC.compute_returns(res, t, gr, True)
    res_r = _fake_res()
    res_r["lines"]["risk"] = pd.Series(0.012, index=res_r["lines"]["book"].index)
    res_r["runs"]["risk"] = res_r["runs"]["book"]
    gr_r = dict(gr, risk={"ok": False, "rule": "reference", "why": "reference file missing"})
    eleven = RC.compute_returns(res_r, t, gr_r, True)
    check("risk: with the line added the ten lines' computed rows are identical, and the risk rows are held with the "
          "GATE R reason", [c for c in eleven if c[1] != "risk"] == ten and
          all(c[3] == RC.HELD and "GATE R" in c[4] for c in eleven if c[1] == "risk") and
          len([c for c in eleven if c[1] == "risk"]) == 2)
    rows, add, _r = RC.returns_update([], eleven, "t1")
    check("risk: the ledger rows of the line carry the period 'before the rules were written' for 2026-10..2026-11",
          all(r[1] == RC.RISK_BEFORE for r in rows if r[2] == "risk") and
          all(r[1] == "live" for r in rows if r[2] != "risk"))
    check("risk: the line has no performance band and no weekly estimate (not in LINES; week.py does not name it)",
          "risk" not in RC.LINES and '"risk"' not in open(os.path.join(ROOT, "tools", "gm_live", "week.py")).read())
    from tools.gm_risk import risk as RK
    from gm import config as CF
    check("risk: RISK_CANDIDATE's config hash is the registered ed349d7609", CF.cfg_hash(RK.RISK_CANDIDATE) ==
          RC.RISK_CFG_HASH)


def run(check):
    _risk(check)
    _gate(check)
    _ledger(check)
    _checks(check)
    _d3(check)
    _bands(check)
    _week(check)
    _drafts(check)
    _amend(check)


if __name__ == "__main__":
    fails = []

    def _check(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail else ""))
        if not cond:
            fails.append(name)
    run(_check)
    print("GM RECORD SMOKE OK" if not fails else "GM RECORD SMOKE FAILED: %d" % len(fails))
    sys.exit(1 if fails else 0)
