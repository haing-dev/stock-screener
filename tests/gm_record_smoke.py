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
    run = {"book": {"pos": pos, "R_earn": RE, "net": pd.Series(0.01, index=idx)}}
    lines = {"book": pd.Series(0.01, index=idx), "spx": pd.Series(0.02, index=idx), "cash": pd.Series(np.nan, index=idx)}
    return {"lines": lines, "runs": run, "run": {"days": days, "R": RE}, "card": {"pos": {}, "held": {}}}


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
    check("drafts: three draft workflows parse; no gm_week.yml switched on; the live gm_live.yml is unchanged",
          ok and "gm_week.yml" not in wf and sha.startswith(GM_LIVE_YML_SHA), sha[:16])


def run(check):
    _gate(check)
    _ledger(check)
    _checks(check)
    _d3(check)
    _bands(check)
    _week(check)
    _drafts(check)


if __name__ == "__main__":
    fails = []

    def _check(name, cond, detail=""):
        print(("  ok   " if cond else "  FAIL ") + name + (f"  ({detail})" if detail else ""))
        if not cond:
            fails.append(name)
    run(_check)
    print("GM RECORD SMOKE OK" if not fails else "GM RECORD SMOKE FAILED: %d" % len(fails))
    sys.exit(1 if fails else 0)
