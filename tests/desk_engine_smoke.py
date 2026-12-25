"""Smoke test of the desk engine and its ledger (engine-1.0.0; SYSTEM_REGISTRATION_v1.md sections 2-7, 16, 17.1,
17.2, 17.4, 17.5, 18.2, 18.3, 19-21, 22.13-22.16, 24). Invented companies, accounts, returns, purchases and seat
outputs only: no file of a real company is read, no network.

Each check is named by the paragraph it carries out. Part 1 checks the pure modules (combine, figures, drivers, book,
ledger, the registry); part 2 runs scans, months, a scan not made, a restatement and a password change end to end on
a temporary ledger; part 3 runs planted-fault copies of every module (each must make this test fail).

python3 tests/desk_engine_smoke.py   ->  DESK ENGINE SMOKE OK
"""
import base64
import copy
import gzip
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
if os.environ.get("DESK_ENGINE_PKG"):                 # a planted-fault copy of desks/ (part 3)
    sys.path.insert(0, os.environ["DESK_ENGINE_PKG"])

from desks import book as B  # noqa: E402
from desks import combine as C  # noqa: E402
from desks import drivers as DR  # noqa: E402
from desks import engine_cli as E  # noqa: E402
E.FIRST_MIN["hardtech"] = 15          # the invented desk has 30 companies (24.21 (a) asks 82 at the first scan)
from desks import figures as FG  # noqa: E402
from desks import ledger as LG  # noqa: E402

NCHECK, FAILED = [0], []
T0 = time.time()
TMP = tempfile.mkdtemp(prefix="desk_engine_")
SALT = os.path.join(TMP, "salt.json")
with open(SALT, "w") as _f:
    json.dump({"salt": base64.b64encode(b"invented-salt-16").decode()}, _f)
PW = "invented-password"
REG_PIN_N = 118
REG_PIN = "9511f277cb1255e9a585a515220150f309ec8afd4c2ca4f9a258cd933dbbd635"   # python3 tests/desk_engine_smoke.py --pin


def ok(cond, what):
    NCHECK[0] += 1
    if not cond:
        FAILED.append(what)
        print("  FAIL " + what)


def close(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


def attempt(fn, *a, **k):
    """(True, result) or (False, exception class): an exception of the engine is a failed check, never a crash"""
    try:
        return True, fn(*a, **k)
    except Exception as ex:  # noqa: BLE001
        return False, "%s: %s" % (type(ex).__name__, ex)


def jd(o):
    return json.dumps(o, sort_keys=True, default=str)


# ================================================================================================= 1. units
def t_combine():
    d = ["1", "2", "3", "4", "5"]
    x = C.rank_x({"1": 5.0, "2": 3.0, "3": 3.0, "4": None, "5": 1.0}, d)
    ok(close(x["1"], 1.0) and close(x["5"], -1.0) and close(x["2"], 0.0) and close(x["3"], 0.0) and x["4"] == 0.0,
       "6 / 20.7 level: ranked among those with a value, equal values at the mean rank, missing is 0")
    ok(all(v == 0 for v in C.rank_x({"1": 2.0}, d).values()), "20.5 fewer than two values: every x is 0")
    ok(all(v == 0 for v in C.rank_x({"1": 2.0, "2": 2.0}, d).values()), "20.5 all values equal: every x is 0")
    xc = C.count_x({"1": 3, "2": 1}, d)
    ok(close(xc["1"], 1.0) and close(xc["2"], 0.5) and close(xc["3"], -0.5) and close(xc["5"], -0.5),
       "16.4 count: zero is a value, ranked over every desk company, ties at the mean rank")
    ok(all(v == 0 for v in C.count_x({}, d).values()), "16.4 all counts zero: no spread (empty at a scan)")
    ok(C.count_x({"1": 4}, ["1"]) == {"1": 0.0}, "16.4 a desk of one company has no spread")
    yn = C.event_x({"1": 1, "2": 1}, d)
    cnt = C.count_x({"1": 1, "2": 1}, d)
    ok(C.standardise({c: cnt[c] for c in d})[0] == C.standardise(yn)[0] or
       all(close(C.standardise(cnt)[0][c], C.standardise(yn)[0][c]) for c in d),
       "16.4 with at most one picker the count gives the yes/no score")
    ok(yn["1"] == 1.0 and yn["3"] == 0.0, "6 event: x is the value")
    desk = [str(i) for i in range(169)]
    v = {c: (1 if i < 96 else 0) for i, c in enumerate(desk)}
    z, sp = C.standardise(C.count_x(v, desk))
    ok(sp and round(z["0"], 2) == 0.87 and round(z["168"], 2) == -1.15, "16.5 the yes/no form stands at +0.87 / -1.15")
    one = [str(i) for i in range(175)]
    z1, _ = C.standardise(C.count_x({"0": 1}, one))
    ok(close(z1["0"], 3.0), "6 the cut at +3 (1 company in 175)")
    zz, sp2 = C.standardise({"a": 1.0, "b": 1.0})
    ok(not sp2 and zz == {"a": 0.0, "b": 0.0}, "6 a family with no spread adds nothing")
    w, passed = C.weights_in_force(C.START, {"P": False, "F": True, "J": False, "S": True})
    ok(w == {"P": 0, "F": 90, "J": 0, "S": 10} and ("P", "F", 40) in passed and ("J", "F", 10) in passed,
       "5 a family none of whose weighted signals can be computed passes its weight to figures")
    ok(C.START == {"P": 40, "F": 40, "J": 10, "S": 10}, "19 starting weights: purchases 40, figures 40, J 10, S 10")
    reg = [{"id": "A", "family": "F", "kind": "level", "status": "weighted"},
           {"id": "B", "family": "P", "kind": "count", "status": "weighted"},
           {"id": "Q", "family": "S", "kind": "level", "status": "weighted"},
           {"id": "Q2", "family": "S", "kind": "level", "status": "weighted"},
           {"id": "R", "family": "P", "kind": "count", "status": "recorded"}]
    mc = {"1": 50, "2": 40, "3": 40, "4": 10, "5": 5}
    vals = {"A": {"1": 1, "2": 2, "3": 3, "4": 4, "5": 5}, "B": {}, "Q": {"1": 1, "2": 1, "3": 1, "4": 1, "5": 9},
            "Q2": {"1": 2, "2": 1, "3": 3, "4": 4, "5": 5}, "R": {"1": 1}}
    r = C.combine(d, mc, reg, vals, {"Q2": "x"})
    ok(r["weights"]["P"] == 40 and r["weights"]["S"] == 10 and not r["spread"]["P"], "5 a signal empty at a scan passes nothing on")
    ok(r["within"]["S"]["computed"] == 1 and r["within"]["S"]["not computed"] == ["Q2"],
       "5 inside a family a signal that cannot be computed passes to the family's others")
    ok(close(r["family"]["S"]["5"], r["x"]["Q"]["5"]), "6 family score = mean of x over the computable weighted signals")
    ok(r["x"]["R"] is not None and r["x"]["Q2"] is None, "24.11 recorded signals have x; not computed have none")
    exp = {c: r["weights"]["F"] / 100.0 * r["z"]["F"][c] + 0.1 * r["z"]["S"][c] for c in d}
    ok(all(close(r["combined"][c], exp[c]) for c in d), "6 combined = sum of weight x standardised family score")
    o = C.order(["3", "2", "1", "4"], {"1": 1.0, "2": 1.0, "3": 1.0, "4": 0.0}, {"1": 5, "2": 9, "3": 5, "4": 1})
    ok(o == ["2", "1", "3", "4"], "6 ties: the larger company first, then the lower SEC number")
    ok(not attempt(C.combine, d, mc, reg, vals, {"A": "x"})[0], "24.6 without the figures family there is no scan")
    rr = C.combine(d, mc, [dict(reg[0], direction=-1)], {"A": vals["A"]}, {})
    ok(close(rr["x"]["A"]["5"], -1.0), "21.3 low is good: the sign of x is turned")
    ok(close(C.rank_corr({"1": 3, "2": 2}, mc, d), C.rank_corr({"1": 3, "2": 2}, mc, d)) and
       C.rank_corr({}, mc, d) is None, "24.13 OPEN-M rank correlation; 'none' without spread")


def t_figures():
    FG.check_engine()
    ok(sorted(FG.FORMS) == sorted(__import__("screens.ver", fromlist=["MEAS"]).MEAS),
       "20.8 each of the engine's 18 forms sits in exactly one entry")
    d = ["1", "2", "3", "4"]
    forms = {f: {} for f in FG.FORMS}
    forms["ey"] = {"1": 0.1, "2": 0.2, "3": None, "4": 0.4}
    forms["ep"] = {"1": 0.1, "2": 0.1, "3": None, "4": None}
    forms["s01"] = {"1": 0, "2": 1, "3": 2, "4": 3}
    forms["roc"] = {"1": 0.3, "2": 0.2, "3": 0.1, "4": 0.0}
    forms["fcfm"] = {"1": 0.3, "2": 0.2, "3": 0.1, "4": None}
    forms["opm"] = {"1": 0.3, "2": 0.2, "3": 0.1, "4": None}
    forms["p03"] = {"1": -0.5, "2": -0.1, "3": -0.1, "4": 0.0}
    v, xs = FG.composites(forms, d)
    ok(v["F1"]["3"] is None and v["F1"]["4"] is None and v["F1"]["1"] is not None,
       "20.6 F1 needs 2 of 4 forms, else no value")
    ok(close(xs["F2"]["s01"]["1"], 1.0), "20.3 low is good: the sign of x is turned (s01)")
    ok(v["F2"]["4"] is None and v["F2"]["1"] is not None, "20.6 F2 needs 4 of 7 forms")
    ok(close(xs["F3"]["p03"]["2"], xs["F3"]["p03"]["3"]), "20.5 equal values get the mean rank")
    ok(close(v["F1"]["1"], (xs["F1"]["ey"]["1"] + xs["F1"]["ep"]["1"]) / 2), "20.6 mean of x over the forms it has")
    m, n = FG.measures([{"cik": "1", "mc": 5e9, "dd": -0.2}], "2026-12-31", lambda c: None)
    ok(m["size"]["1"] == 5e9 and m["p03"]["1"] == -0.2 and m["ey"]["1"] is None and n == 0,
       "20.1 forms of screens/ver.py: market value and price of the scan, accounts as filed")


def ent(s, e, v, filed, form="10-Q", fy=2025, fp="Q1"):
    d = {"end": e, "val": v, "filed": filed, "form": form, "fy": fy, "fp": fp, "accn": "acc-%s-%s" % (e, filed)}
    if s:
        d["start"] = s
    return d


QE = [("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]


def raw_facts(k, years=(2023, 2024, 2025, 2026), rpo=False, inv=True, gross=True, capex=True, accounts=False,
              extra=None):
    """invented company-facts file; k varies the numbers"""
    def filed(y, e):
        dd = date(y, int(e[:2]), int(e[3:])) + timedelta(days=40)
        return dd.isoformat()
    rev, invl, dr, gp, cx, ar = [], [], [], [], [], []
    for y in years:
        rev.append(ent("%d-01-01" % y, "%d-12-31" % y, 4000.0 + 100 * k + y, "%d-02-20" % (y + 1), "10-K", y, "FY"))
        for i, (s, e) in enumerate(QE):
            q = 1000.0 + 25 * k + 10 * (y - 2023) + i
            f = filed(y, e)
            rev.append(ent("%d-%s" % (y, s), "%d-%s" % (y, e), q, f, "10-Q", y, "Q%d" % (i + 1)))
            invl.append(ent(None, "%d-%s" % (y, e), 300.0 + 7 * k + 3 * (y - 2023) * (k % 3) + i, f))
            dr.append(ent(None, "%d-%s" % (y, e), 100.0 + 5 * k + (y - 2023) * (k % 4) + i, f))
            gp.append(ent("%d-%s" % (y, s), "%d-%s" % (y, e), 400.0 + 9 * k + (y - 2023) * (k % 5), f))
            cx.append(ent("%d-%s" % (y, s), "%d-%s" % (y, e), 50.0 + k + (y - 2023) * (k % 2), f))
            ar.append(ent(None, "%d-%s" % (y, e), 200.0 + 3 * k + (y - 2023) * (k % 6), f))
    g = {"Revenues": {"units": {"USD": rev}}, "AccountsReceivableNetCurrent": {"units": {"USD": ar}}}
    if inv:
        g["InventoryNet"] = {"units": {"USD": invl}}
    g["RevenueRemainingPerformanceObligation" if rpo else "DeferredRevenueCurrent"] = {"units": {"USD": dr}}
    if gross:
        g["GrossProfit"] = {"units": {"USD": gp}}
    if capex:
        g["PaymentsToAcquirePropertyPlantAndEquipment"] = {"units": {"USD": cx}}
    if accounts:                     # annual accounts for the figures family (20.1)
        for tag, base in (("OperatingIncomeLoss", 600.0), ("NetIncomeLoss", 450.0),
                          ("NetCashProvidedByUsedInOperatingActivities", 700.0)):
            g[tag] = {"units": {"USD": [ent("%d-01-01" % y, "%d-12-31" % y, base + 13 * k + 7 * (y - 2023) * (k % 4),
                                            "%d-02-20" % (y + 1), "10-K", y, "FY") for y in years]}}
        g["DepreciationDepletionAndAmortization"] = {"units": {"USD": [ent("%d-01-01" % y, "%d-12-31" % y, 90.0 + k,
                                                                           "%d-02-20" % (y + 1), "10-K", y, "FY") for y in years]}}
        g["PaymentsToAcquirePropertyPlantAndEquipment"]["units"]["USD"] += [
            ent("%d-01-01" % y, "%d-12-31" % y, 210.0 + 4 * k, "%d-02-20" % (y + 1), "10-K", y, "FY") for y in years]
        for tag, base in (("StockholdersEquity", 9000.0), ("Assets", 14000.0), ("CashAndCashEquivalentsAtCarryingValue", 800.0),
                          ("LongTermDebt", 1500.0), ("AssetsCurrent", 3000.0), ("LiabilitiesCurrent", 1800.0),
                          ("PropertyPlantAndEquipmentNet", 2500.0)):
            g[tag] = {"units": {"USD": [ent(None, "%d-%s" % (y, e), base + 37 * k * (1 + (tag < "M")) + 11 * i,
                                            ("%d-02-20" % (y + 1)) if e == "12-31" else filed(y, e), "10-Q", y, "Q")
                                        for y in years for i, (_s, e) in enumerate(QE)]}}
    for tag, e_ in (extra or []):
        g.setdefault(tag, {"units": {"USD": []}})["units"]["USD"].append(e_)
    return {"cik": k, "entityName": "Invented %d" % k, "facts": {"us-gaap": g}}


def t_drivers():
    raw = raw_facts(1)
    scan = "2026-12-31"
    ok(DR.sales_line(raw, scan) == ("us-gaap", "Revenues"), "21.1 / 22.3 the sales line of the latest fiscal year")
    F = DR.flat(raw, scan)
    D = DR.durations(F, "us-gaap", "Revenues")
    Q = DR.quarter_ends(D)
    q, y = DR.dates(Q, scan)
    ok(q == "2026-09-30" and y == "2025-09-30", "21.2 q newest quarter within 200 days (filed before the scan day); y a year before")
    r = DR.company(raw, scan)
    sq, sy = Q[q], Q[y]
    inv = lambda yy, i: 300.0 + 7 + 3 * (yy - 2023) * 1 + i                      # noqa: E731
    ok(close(r["S1"], (inv(2026, 2) / sq) / (inv(2025, 2) / sy)), "21.3 S1 = (stocks / sales at q) / (at y)")
    dr = lambda yy, i: 100.0 + 5 + (yy - 2023) * 1 + i                           # noqa: E731
    ok(close(r["S2"], (dr(2026, 2) / sq) / (dr(2025, 2) / sy)) and r["S2_form"] == 5,
       "21.4 S2 form 5: current part on file, non-current missing counts as zero")
    r2 = DR.company(raw_facts(1, rpo=True), scan)
    ok(r2["S2_form"] == 1, "21.4 the first form above zero at q and y is used (orders still to deliver first)")
    gpv = lambda yy: 400.0 + 9 + (yy - 2023) * 1                                 # noqa: E731
    ok(close(r["S3"], gpv(2026) / sq - gpv(2025) / sy), "21.5 S3 gross margin at q minus at y")
    ok(r["S4"] is not None and r["S5"] is not None, "21.5 S4, S5 computed")
    ok(DR.company(raw_facts(1, inv=False), scan)["S1"] is None, "21.3 no stocks line: no value")
    # filed on the scan day is not before it (strict); the entry filed last counts; dollars only
    raw3 = copy.deepcopy(raw)
    raw3["facts"]["us-gaap"]["InventoryNet"]["units"]["USD"].append(ent(None, "2026-09-30", 9e9, scan))
    ok(close(DR.company(raw3, scan)["S1"], r["S1"]), "21.1 only entries filed before the scan day count (strict)")
    raw4 = copy.deepcopy(raw)
    raw4["facts"]["us-gaap"]["InventoryNet"]["units"]["USD"].append(ent(None, "2026-09-30", 2 * inv(2026, 2), "2026-12-01"))
    ok(close(DR.company(raw4, scan)["S1"], 2 * r["S1"]), "21.1 the same line and date filed twice: the entry filed last")
    raw5 = copy.deepcopy(raw)
    raw5["facts"]["us-gaap"]["InventoryNet"]["units"]["EUR"] = [ent(None, "2026-09-30", 1.0, "2026-12-01")]
    ok(close(DR.company(raw5, scan)["S1"], r["S1"]), "21.1 only values in US dollars")
    ok(DR.company(raw, "2027-12-31")["S1"] is None, "21.2 no quarter within 200 days: no value")
    t_sales_reading(raw, scan, r)
    vals = {"S1": {str(i): 1.0 for i in range(10)}, "S2": {str(i): (1.0 if i < 2 else None) for i in range(10)},
            "S3": {}, "S4": {}, "S5": {}}
    cn = DR.cannot(vals, 10, 9)
    ok("S1" not in cn and "S2" in cn, "21.7 fewer than a quarter with a value: cannot be computed")
    ok("S1" in DR.cannot(vals, 10, 8), "21.7 files read for fewer than 90% of the desk: cannot be computed")


def t_sales_reading(raw, scan, r):
    """21.1 (merge): the drivers read quarter sales by the pack's own reader (desks/secfacts.py sales_table), on the
    same cut; the sales line is the latest fiscal year's only (22.3; round 2: no 2% fallback); one reader of lines"""
    from qs.extract import CompanyData, facts_subset
    from qs.pit import facts_as_of
    from desks import secfacts as SF

    def pack_q(rw):
        sub = facts_as_of(facts_subset(rw, quarterly_since=SF.QUARTERLY_SINCE), scan)
        return {q[0]: q[1] for q in SF.quarters(sub, CompanyData(sub))}

    rd = DR.sales_reading(raw, scan)
    ok(rd is not None and rd[2] == pack_q(raw) and rd[0] == ("us-gaap", "Revenues"),
       "21.1 (merge) the drivers' quarter sales = the pack's quarterly table")
    # a second sales tag whose 2025 total agrees within 2% and whose table reaches a newer quarter-end: NOT read
    alt = copy.deepcopy(raw)
    g = alt["facts"]["us-gaap"]
    g["Revenues"]["units"]["USD"] = [e for e in g["Revenues"]["units"]["USD"] if e["end"] != "2026-09-30"]
    rows = [ent("2025-01-01", "2025-12-31", (4000.0 + 100 + 2025) * 1.01, "2026-02-20", "10-K", 2025, "FY")]
    for yy in (2025, 2026):
        for i, (s_, e_) in enumerate(QE[:3] if yy == 2026 else QE):
            v = (1000.0 + 25 + 10 * (yy - 2023) + i) * (1.5 if (yy, i) == (2026, 2) else 1.0)
            rows.append(ent("%d-%s" % (yy, s_), "%d-%s" % (yy, e_), v, "%d-%s" % (yy, "11-09" if i == 2 else "08-09"),
                            "10-Q", yy, "Q%d" % (i + 1)))
    g["RevenueFromContractWithCustomerExcludingAssessedTax"] = {"units": {"USD": rows}}
    rd2 = DR.sales_reading(alt, scan)
    ok(rd2 is not None and rd2[0] == ("us-gaap", "Revenues") and rd2[2] == pack_q(alt) and "2026-09-30" not in rd2[2],
       "22.3 (round 2) only the latest fiscal year's line: another tag that agrees within 2% is not read")
    r2 = DR.company(alt, scan)
    ok(r2["S1"] is not None and not close(r2["S1"], r["S1"]), "21.2 q follows the line read (the quarter before)")
    # a quarter filed on the scan day is not read for sales either (strict)
    late = copy.deepcopy(raw)
    late["facts"]["us-gaap"]["Revenues"]["units"]["USD"].append(ent("2026-10-01", "2026-12-31", 9e9, scan, "10-Q", 2026, "Q4"))
    ok(DR.sales_reading(late, scan)[2] == rd[2], "21.1 (merge) a quarter of sales filed on the scan day is not read")
    # a sales figure on a form the pack's cut does not keep (8-K) changes nothing: the drivers read the pack's line
    k8 = copy.deepcopy(raw)
    k8["facts"]["us-gaap"]["Revenues"]["units"]["USD"].append(ent("2026-07-01", "2026-09-30", 5e5, "2026-12-01", "8-K", 2026, "Q3"))
    ok(close(DR.company(k8, scan)["S4"], r["S4"]) and DR.sales_reading(k8, scan)[2] == rd[2],
       "21.1 the drivers' four quarters of sales come from the pack's line (an 8-K figure is not in it)")
    # the one reader (round 2, the lead's answer 2)
    L = SF.line_from([{"start": "2026-07-01", "end": "2026-09-30", "val": 10.0, "filed": "2026-11-01"},
                      {"start": "2026-07-01", "end": "2026-09-30", "val": 12.0, "filed": "2026-11-20"},
                      {"start": "2026-07-03", "end": "2026-10-02", "val": 99.0, "filed": "2026-12-01"}])
    ok(SF.qval(L, date(2026, 9, 30)) == 12.0, "21.1 the same line and date filed twice: the entry filed last; "
                                                    "of two dated within 6 days, the nearest")
    L2 = SF.line_from([{"start": "2026-07-01", "end": "2026-09-28", "val": 1.0, "filed": "2026-11-01"},
                       {"start": "2026-07-01", "end": "2026-10-02", "val": 2.0, "filed": "2026-11-02"}])
    ok(SF.qval(L2, date(2026, 9, 30)) == 2.0, "21.2 (lead's choice) two entries equally near: the one filed last")
    I = SF.line_from([{"end": "2026-09-27", "val": 5.0, "filed": "2026-11-01"},
                      {"end": "2026-10-03", "val": 7.0, "filed": "2026-11-05"},
                      {"end": "2026-09-29", "val": 3.0, "filed": "2026-10-01"}], instant=True)
    ok(SF.at(I, date(2026, 9, 30)) == 3.0, "21.2 a balance-sheet value at q: the nearest date")
    I2 = SF.line_from([{"end": "2026-09-27", "val": 5.0, "filed": "2026-11-01"},
                       {"end": "2026-10-03", "val": 7.0, "filed": "2026-11-05"}], instant=True)
    ok(SF.at(I2, date(2026, 9, 30)) == 7.0, "21.2 (lead's choice) equally near: filed last (was: the earlier date)")
    ok(DR.at is not SF.at and DR.at(I2, date(2026, 9, 30)) == 7.0 and DR.qval(L, date(2026, 9, 30)) == 12.0,
       "round 2: the drivers' readers are the one reader")


def t_feed_reader():
    """24.21 (d), 24.20 (merge): the real Inputs.feed / feed_events on files in the feed's own layout (desks/run.py
    writes them so; tests/desk_feed_smoke.py e2e_engine_reads runs it on a real run of the feed)"""
    from desks import run as FR
    from desks import sec13f as S13
    out = os.path.join(TMP, "feed_out")
    os.makedirs(out, exist_ok=True)
    t = "2027-01-31"
    sig = {"scan": t, "version": "feed-1.3.1", "P2": "x", "signals": {DESK[0]: {"P1": [1, 2, 2]}}}
    ev = [["m1", "2026-09-30", DESK[0], 0.02, "new1", "2027-01-30"]]
    S13.write_gz(os.path.join(out, "signals_%s.json.gz" % t), sig)
    S13.write_gz(os.path.join(out, "events.json.gz"), ev)
    S13.write_gz(os.path.join(out, "status.json.gz"), {"complete": True, "info": {"scan": t}})
    man = {"scan": t, "version": "feed-1.3.1", "feed_sha256": "f" * 64, "made": "2027-02-01",
           "files": {n: E.sha_file(os.path.join(out, n)) for n in ("signals_%s.json.gz" % t, "events.json.gz")}}
    with open(os.path.join(out, "manifest_%s.json" % t), "w") as f:
        json.dump(man, f)
    keep = FR.OUT
    FR.OUT = out
    try:
        rd = E.Inputs.__new__(E.Inputs)
        got, files = rd.feed(t)
        ok(got == sig["signals"] and files.get("feed.py") == "f" * 64, "24.21 (d) (merge) a complete output is read")
        ok(rd.feed_events(t) == ev, "24.20 (merge) the events of the output's run are read")
        S13.write_gz(os.path.join(out, "status.json.gz"), {"complete": False, "info": {"scan": t}})
        ok(rd.feed(t)[0] is None, "24.21 (d) (merge) the feed's last run for the day incomplete: not complete")
        S13.write_gz(os.path.join(out, "status.json.gz"), {"complete": False, "info": {"scan": "2027-02-28"}})
        ok(rd.feed(t)[0] == sig["signals"], "24.21 (d) (merge) an incomplete run for another day changes nothing")
        S13.write_gz(os.path.join(out, "events.json.gz"), ev + ev)
        ok(rd.feed_events(t) is None, "24.20 (merge) events.json.gz of another run: refused for the count")
        with open(os.path.join(out, "manifest_%s.json" % t), "w") as f:
            json.dump(dict(man, scan="2027-02-28"), f)
        ok(rd.feed(t)[0] is None, "24.21 (d) (merge) a manifest of another day: not the day's output")
    finally:
        FR.OUT = keep


def t_round3(regf):
    """round 3, the re-read of the merge (S2, S3, S6, S7, S8)"""
    from desks import secfacts as SF
    # S3: the 6-day windows of 21.2 and the 10-day tolerance of the year before
    I = SF.line_from([{"end": "2026-10-06", "val": 1.0, "filed": "2026-11-01"}], instant=True)
    I7 = SF.line_from([{"end": "2026-10-07", "val": 1.0, "filed": "2026-11-01"}], instant=True)
    ok(SF.at(I, date(2026, 9, 30)) == 1.0 and SF.at(I7, date(2026, 9, 30)) is None, "21.2 at q: 6 days in, 7 days out")
    Q6 = SF.line_from([{"start": "2026-07-06", "end": "2026-10-06", "val": 4.0, "filed": "2026-11-01"}])
    Q7 = SF.line_from([{"start": "2026-07-07", "end": "2026-10-07", "val": 4.0, "filed": "2026-11-01"}])
    ok(SF.qval(Q6, date(2026, 9, 30)) == 4.0 and SF.qval(Q7, date(2026, 9, 30)) is None,
       "21.2 a quarter ending within 6 days (three-month figure): 6 in, 7 out")
    C6 = SF.line_from([{"start": "2026-01-01", "end": "2026-10-06", "val": 9.0, "filed": "2026-11-01"},
                       {"start": "2026-01-01", "end": "2026-06-30", "val": 5.0, "filed": "2026-08-01"}])
    C7 = SF.line_from([{"start": "2026-01-01", "end": "2026-10-07", "val": 9.0, "filed": "2026-11-01"},
                       {"start": "2026-01-01", "end": "2026-06-30", "val": 5.0, "filed": "2026-08-01"}])
    ok(SF.qval(C6, date(2026, 9, 30)) == 4.0 and SF.qval(C7, date(2026, 9, 30)) is None,
       "21.2 a quarter by difference of cumulative figures: 6 in, 7 out")
    Y = SF.line_from([{"start": "2025-07-01", "end": "2025-09-20", "val": 1.0, "filed": "2025-11-01"}])
    Y12 = SF.line_from([{"start": "2025-07-01", "end": "2025-09-18", "val": 1.0, "filed": "2025-11-01"}])
    ok(SF.year_before(Y, date(2026, 9, 30)) == date(2025, 9, 20) and SF.year_before(Y12, date(2026, 9, 30)) is None,
       "22.3 the same quarter a year earlier: 10 days off in, 12 days off out")
    # S2: an unimportable judgment module stops a sealing run; a dry run goes on and says so
    import desks as _pkg
    km, ka = sys.modules.get("desks.judge"), getattr(_pkg, "judge", None)
    sys.modules["desks.judge"] = None
    if hasattr(_pkg, "judge"):
        delattr(_pkg, "judge")
    try:
        real = E.Inputs.__new__(E.Inputs)
        ok(not attempt(real.judge, "hardtech", S1, True)[0], "24.21 (round 3) a sealing run without the judgment module refuses")
        ok(real.judge("hardtech", S1, close=False) is None and "cannot be imported" in getattr(real, "judge_note", ""),
           "round 3: a dry run without the judgment module goes on and says so")
    finally:
        del sys.modules["desks.judge"]
        if km is not None:
            sys.modules["desks.judge"], _pkg.judge = km, ka
    # S6: registry-check covers every desks file of a sealing run or a round
    reg = E.load_registry()
    need = {"desks/%s.py" % n for n in ("combine", "book", "ledger", "secfacts", "packs", "judge", "judge_score",
                                       "members", "days", "ids", "sec13f", "run", "feed", "figures", "drivers",
                                       "engine_cli")}
    ok(need <= set(reg.get("code_files") or {}), "round 3 (S6) the registry lists every desks file that makes a number")
    r2 = copy.deepcopy(reg)
    r2["code_files"]["desks/book.py"] = "0" * 64
    ok(E.registry_mismatch(r2) == ["file desks/book.py"], "round 3 (S6) registry-check names a changed file")
    # S7: no sealing run with the test hook
    keep = os.environ.get("SCREENER_FIXTURES")
    os.environ["SCREENER_FIXTURES"] = "/nowhere"
    quiet = io.StringIO()
    old, sys.stdout = sys.stdout, quiet
    try:
        rs = [E.main(["x", c] + a) for c, a in (("seal", ["scan", "--scan", S1, "--ledger", os.path.join(TMP, "fx_l")]),
                                                ("returns", ["--scan", S2, "--ledger", os.path.join(TMP, "fx_l")]),
                                                ("restate", ["--ledger", os.path.join(TMP, "fx_l")]))]
    finally:
        sys.stdout = old
        if keep is None:
            os.environ.pop("SCREENER_FIXTURES", None)
        else:
            os.environ["SCREENER_FIXTURES"] = keep
    ok(rs == [1, 1, 1] and quiet.getvalue().count("SCREENER_FIXTURES") == 3,
       "round 3 (S7) seal, returns and restate refuse when SCREENER_FIXTURES is set")
    # S8: a dry run without the password uses the minimum a sealing run would use (half the last scan made)
    good = Fake(os.path.join(TMP, "r3_g"))
    Lp = LG.Ledger(os.path.join(TMP, "r3_l"), "hardtech", PW, salt=SALT)
    ok(attempt(E.scan_cmd, "hardtech", S1, good, Lp, regf, now="2026-10-02T10:00:00Z", first=True)[0], "r3: S1 sealed")
    kf = E.FIRST_MIN["hardtech"]
    E.FIRST_MIN["hardtech"] = 82
    try:
        Lnp = LG.Ledger(os.path.join(TMP, "r3_l"), "hardtech", "", salt=SALT)
        d = attempt(E.scan_cmd, "hardtech", S2, good, Lnp, regf, dry=True, now="2026-11-02T10:00:00Z")
        ok(d[0] and d[1][1]["checks"]["a"]["at least"] == 15,
           "24.21 (a) (round 3, S8) a dry run reads the last scan's count without the password (%s)" % (
               d[1][1]["checks"]["a"]["at least"] if d[0] else d[1]))
    finally:
        E.FIRST_MIN["hardtech"] = kf
    # workflow (S1, S4, S7, S8)
    wf = open(os.path.join(ROOT, ".github", "workflows", "desk_scan.yml")).read()
    p2 = wf.split("- name: Part 2 and restatements")[1].split("- name:")[0]
    ok("|| echo" not in p2 and 'if [ "$FIRST" = "yes" ]' in p2 and "mode=part2" in wf and "part2" in wf.split("mode:")[1][:300]
       and "if:" not in p2.split("run:")[0], "round 3 (S1) part 2 fails the run except at the first scan; mode part2 runs it alone")
    lc = wf.split("Ledger check and snapshot")[1].split("- name:")[0]
    ok(lc.count("--empty-ok") == 1 and lc.index('if [ "$FIRST" = "yes" ]') < lc.index("--empty-ok") < lc.index("else"),
       "round 3 (S4) --empty-ok only when first=yes")
    job_env = wf.split("jobs:")[1].split("steps:")[0]
    ok("REPO_URL" not in job_env and "secrets." not in job_env and wf.count("REPO_URL: https://x-access-token") >= 5,
       "round 3 (S7) the token and the secrets only in the steps that use them")
    ok("rebase --abort" in wf and "ONE SEALING RUN AT A TIME" in wf, "round 3 (S8) no push after a half rebase; one run at a time")
    dry = open(os.path.join(ROOT, ".github", "workflows", "desk_scan_dry.yml")).read()
    ok("DESK_LEDGER_DIR" in dry, "round 3 (S8) the dry run reads the ledger for the minimum")


def own_deal(groups, score, k):
    """the test's own copy of 18.2 / 24.15"""
    num = lambda c: int(hashlib.sha256(("desk-random-book|hardtech|%d|%d" % (k, int(c))).encode()).hexdigest()[:16], 16)  # noqa: E731
    out = {}
    for g in set(groups.values()):
        cs = [c for c in groups if groups[c] == g]
        for c, v in zip(sorted(cs, key=lambda c: (-num(c), int(c))), sorted((score[c] for c in cs), reverse=True)):
            out[c] = v
    return out


def t_book():
    d30 = [str(900000 + i) for i in range(30)]
    mc = {c: 1000 - i for i, c in enumerate(d30)}
    g = B.size_groups(d30, mc)
    ok(len(set(g.values())) == 4 and sum(1 for v in g.values() if v == 4) == 6,
       "17.1 groups of 8 from the top (not thirds); 4-7 left are a group")
    d26 = d30[:26]
    g26 = B.size_groups(d26, mc)
    ok(len(set(g26.values())) == 3 and sum(1 for v in g26.values() if v == 3) == 10, "17.1 1-3 left join the last group")
    ok(set(B.size_groups(d30[:5], mc).values()) == {1}, "17.1 fewer than 8: one group")
    mt = {"5": 10, "3": 10, "9": 10, "1": 1, "2": 1, "4": 1, "6": 1, "7": 1, "8": 1}
    o = B.size_order(list(mt), mt)
    ok(o[:3] == ["3", "5", "9"], "17.1 equal market values: the lower SEC number first")
    for n in (1, 3, 9, 41, 175):
        dd = [str(910000 + i) for i in range(n)]
        hi, lo = B.halves(dd, {c: 10 ** 6 - i for i, c in enumerate(dd)})
        ok(len(hi) == (n + 1) // 2 and len(lo) == n // 2 and hi == dd[:len(hi)],
           "22.15 desk of %d: the half of larger companies takes the odd company" % n)
    ok(B.book_n(175) == 40 and B.book_n(160) == 40 and B.book_n(100) == 25 and B.book_n(30) == 8,
       "7 N = 40, a quarter of the desk (rounded) under 160")
    order = [str(i) for i in range(1, 21)]
    kf = B.keep_fill(["8", "9", "3", "15"], order, 4)
    ok(kf == ["3", "8", "1", "2"], "7 keep while rank <= 2N; the freed places go to the best not held")
    ok(B.keep_fill(None, order, 3) == ["1", "2", "3"], "7 first scan: the N best")
    w = B.weigh([str(i) for i in range(25)], {str(i): (1.0 if i else 20.0) for i in range(25)},
                {str(i): 1.0 for i in range(25)})
    ok(close(sum(w.values()), 1.0) and close(max(w.values()), 0.05) and all(v <= 0.05 + 1e-12 for v in w.values()),
       "7 5% cap, the excess shared out pro rata, no cash")
    w2 = B.weigh(["a", "b"], {"a": -1.0, "b": 0.05}, {"a": 1.0, "b": 2.0})
    ok(close(w2["a"], 2 / 3.0), "7 weight in proportion to max(score, 0.05) / volatility")
    # volatility (24.4)
    months = [{"a": 0.01 * i, "b": 0.02 * (i % 2), "c": 0.05 * (i % 3)} for i in range(12)]
    months[0].pop("b")
    for m in months[:7]:
        m.pop("c")
    v, cnt = B.volatility(["a", "b", "c"], months)
    mu = sum(0.01 * i for i in range(12)) / 12
    sa = (sum((0.01 * i - mu) ** 2 for i in range(12)) / 11) ** 0.5
    ok(close(v["a"][0], sa) and v["a"][1] == 12 and v["a"][2] == "own", "24.4 own volatility, divisor n - 1")
    ok(v["c"][2] == "median" and cnt == {"12": 1, "6-11": 1, "under 6": 1}, "24.4 fewer than 6 months: the desk's median")
    v3, _ = B.volatility(["a", "b", "z"], [{"a": 0.1 * (-1) ** i, "b": 0.001 * (i % 2), "z": 0.3 * (-1) ** i}
                                         for i in range(12)])
    ok(v3["b"][2] == "floor" and close(v3["b"][0], v3["a"][0] / 2), "24.4 floor at half the desk's median")
    # the random books' numbers (24.15)
    ok(B.rnum("hardtech", 7, 320193) == 7427633441889732132, "24.15 the worked example")
    ok(B.rnum("hardtech", 7, "0320193") == B.rnum("hardtech", 7, 320193), "24.15 no leading zeros")
    own = int(hashlib.sha256(b"desk-random-book|hardtech|3|900005").hexdigest()[:16], 16)
    ok(B.rnum("hardtech", 3, "900005") == own, "24.15 the number depends on the desk, k and the company only")
    gp = {c: 1 for c in d30[:8]}
    gp.update({c: 2 for c in d30[8:16]})
    sc = {c: float(i) for i, c in enumerate(d30[:16])}
    dl = B.deal(gp, sc, "hardtech", 5)
    for grp in (1, 2):
        cs = [c for c in gp if gp[c] == grp]
        who = sorted(cs, key=lambda c: -int(hashlib.sha256(("desk-random-book|hardtech|5|%s" % c).encode()).hexdigest()[:16], 16))
        ok([dl[c] for c in who] == sorted((sc[c] for c in cs), reverse=True),
           "18.2 inside group %d the highest score goes to the highest number" % grp)
    ok(B.deal(gp, sc, "hardtech", 5) == dl, "18.2 nothing is drawn again: the same deal every time")
    d16 = d30[:16]
    m16 = {c: mc[c] for c in d16}
    vol16 = {c: 0.1 for c in d16}
    first = B.random_books("hardtech", d16, gp, sc, m16, vol16, 4, None)
    later = B.random_books("hardtech", d16, gp, sc, m16, vol16, 4, [list(w) for w in first])
    for k in (1, 2, 500, 1000):
        od = own_deal(gp, sc, k)
        ok(first[k - 1] == B.written(B.rule(None, od, m16, vol16, 4, d16)) and
           later[k - 1] == B.written(B.rule(list(first[k - 1]), od, m16, vol16, 4, d16)),
           "18.2 book %d: the same numbers at the first and at a later scan (no second draw, no fresh deal)" % k)
    bt = B.books_text([{"1002": 0.025, "1001": 0.03125}, {"7": 1.0}])
    ok(bt == "1|1001:0.0312500000,1002:0.0250000000\n2|7:1.0000000000\n", "24.16 the text of the random books")
    ok(B.parse_text(bt) == [{"1001": 0.03125, "1002": 0.025}, {"7": 1.0}], "24.16 the text is read back as written")
    ok(B.written({"a": 1 / 3.0})["a"] == 0.3333333333, "24.16 weights with exactly 10 digits are the weights used")
    # months (24.2, 24.3)
    gr = {"a": 1, "b": 1, "c": 1, "d": 2}
    per = [{"a": [0.10, "ok"], "b": [-0.30, "haircut"], "c": [0.02, "ok"], "d": [0.05, "last close"]},
           {"a": [0.01, "ok"], "c": [0.03, "ok"], "d": [0.04, "ok"]}]
    m = B.month(["a", "b", "c", "d"], gr, per)
    ok(m["b"]["p"][0][2] and close(m["b"]["p"][0][3], 0.06), "24.3 the stand-in of -30% is not sealed as a return: filled")
    ok(close(m["b"]["p"][1][3], 0.02) and m["b"]["p"][1][0] is None, "24.3 none on file: the group's mean of the others (not zero)")
    ok(not m["d"]["p"][0][2], "24.3 a return at the last price is a return of its own")
    m2 = B.month(["a", "d"], {"a": 1, "d": 2}, [{"a": [0.1, "ok"]}])
    ok(close(m2["d"]["R"], 0.1), "24.3 no other company of the group: the mean over the desk")
    ok(close(m["a"]["R"], 1.10 * 1.01 - 1), "24.2 the month is the product of its periods")
    ok(B.own_month(per, "b") is None and close(B.own_month(per, "a"), 1.1 * 1.01 - 1),
       "24.4 a filled period makes no monthly return")
    R = {"a": 0.1, "b": 0.0, "c": 0.5, "d": -0.1}
    ret, line, ex = B.matched({"a": 0.5, "d": 0.5}, R, gr)
    ok(close(ret, 0.0) and close(line, 0.5 * 0.2 + 0.5 * -0.1) and close(ex, 0.0 - line),
       "17.2 size-matched line: group share x the group's equal-weight mean")
    ok(B.plain({"3": 1.0, "4": 1.0, "5": 0.5}, {"3": 5, "4": 9, "5": 1}, 1) == {"4": 1.0},
       "17.4 plain book: the N highest at equal weight, ties to the larger company")
    ok(B.traded(None, {"a": 0.5, "b": 0.5}) == 1.0 and close(B.traded({"a": 1.0}, {"a": 0.5, "b": 0.5}), 1.0),
       "17.4 / 24.17 traded value: whole value at a first set, else the sum of absolute changes")


def t_ledger():
    root = os.path.join(TMP, "lg_unit")
    L = LG.Ledger(root, "hardtech", PW, salt=SALT)
    m1 = L.write_part("2026-09-30/part1", {"x": {"900001": 1.5}}, {}, {"kind": "scan"}, {}, "r", "c", "2026-09-30")
    ok(m1["seq"] == 1 and m1["prev"] is None, "24.13 the first manifest starts the chain")
    ok(not attempt(L.write_part, "2026-09-30/part1", {"x": {"900001": 9.9}}, {}, {}, {}, "r", "c", "2026-09-30")[0]
       and L.read("2026-09-30", "part1", "x") == {"900001": 1.5}, "24.10 a part is written once")
    m2 = L.write_part("2026-10-31/part1", {"x": {"900001": 2.5}}, {}, {"kind": "scan"}, {}, "r", "c", "2026-10-31")
    ok(m2["prev"] == LG.sha_file(os.path.join(root, "hardtech/2026-09-30/part1/manifest.json")),
       "24.13 each manifest holds the sha256 of the one before it")
    ok(L.read("2026-10-31", "part1", "x") == {"900001": 2.5}, "24.10 sealed and read back with the password")
    raw = open(os.path.join(root, "hardtech/2026-10-31/part1/x.seal"), "rb").read()
    ok(b"900001" not in raw, "24.10 a sealed file does not hold the company number in clear")
    ok(LG.ledger_check(root, "hardtech") == ([], 2), "24.13 the chain checks without the password")
    snap = LG.snapshot(root)
    p = os.path.join(root, "hardtech/2026-09-30/part1/x.seal")
    b = open(p, "rb").read()
    open(p, "wb").write(b[:-1] + bytes([b[-1] ^ 1]))
    probs, _n = LG.ledger_check(root, "hardtech")
    ok(any("changed after sealing" in x for x in probs), "24.10 a ledger file changed after sealing is found")
    ok(LG.verify_append(snap, root) == ["hardtech/2026-09-30/part1/x.seal"], "24.10 a push is refused when a path changed")
    open(p, "wb").write(b)
    snap2 = LG.snapshot(root)
    os.remove(p)
    ok(LG.verify_append(snap2, root) == ["hardtech/2026-09-30/part1/x.seal"], "24.10 a ledger file removed is found")
    open(p, "wb").write(b)
    newest = os.path.join(root, "hardtech/2026-10-31/part1")
    keep = {n: open(os.path.join(newest, n), "rb").read() for n in os.listdir(newest)}
    shutil.rmtree(os.path.join(root, "hardtech/2026-10-31"))
    gone = LG.verify_append(snap2, root)
    ok(sorted(gone) == sorted("hardtech/2026-10-31/part1/" + n for n in keep), "24.10 the newest part removed whole is found")
    os.makedirs(newest)
    for n, bb in keep.items():
        open(os.path.join(newest, n), "wb").write(bb)
    ok(LG.in_time("2026-12-31", "2027-01-28T10:00:00Z") and not LG.in_time("2026-12-31", "2027-01-29T10:00:00Z"),
       "24.7 time limit: before the next month-end scan day")
    ok(not LG.late("2026-12-31", "2027-01-10T23:00:00Z") and LG.late("2026-12-31", "2027-01-11T00:00:00Z"),
       "24.7 sealed more than 10 days after the scan day: 'sealed late'")


def t_registry():
    reg = E.load_registry()
    es = reg["entries"]
    ids = [e["id"] for e in es]
    ok(len(ids) == len(set(ids)), "4 every id once")
    canon = hashlib.sha256(jd(es[:REG_PIN_N]).encode()).hexdigest()
    ok(len(es) >= REG_PIN_N and canon == REG_PIN, "4 the registry is append-only: no entry edited or deleted")
    w = sorted(e["id"] for e in es if e["status"] == "weighted")
    ok(w == sorted(["P1n", "F1", "F2", "F3", "S1", "S2", "J1", "J2", "J3", "J4", "J5", "J6", "J7"]),
       "19 / 20.8 / 21.6 / 22.14 the weighted signals")
    by = {e["id"]: e for e in es}
    ok(by["P1n"]["kind"] == "count" and by["P1n"]["opposite"] == "X1n" and by["P2n"]["status"] == "recorded",
       "16.2 P1n count, opposite X1n; P2n at weight zero")
    ok(all(by[e["opposite"]]["opposite"] == e["id"] for e in es), "4 every entry has its opposite beside it")
    ok(by["S1"]["direction"] == -1 and by["S2"]["direction"] == 1 and by["S4"]["direction"] == -1,
       "21.3-21.5 directions of the sector drivers")
    ok(all(set(e) >= {"id", "family", "desks", "kind", "definition", "code", "added", "opposite", "status"} for e in es),
       "4 entry fields")
    ok("screens/ver.py" in by["F1"].get("uses", {}), "20.9 the registry carries the sha256 of screens/ver.py")


# ================================================================================================= 2. end to end
DESK = [str(900101 + i) for i in range(30)]
OTHER = {"900201": "2834", "900202": "3674", "900203": "3674"}


def gzw(path, obj):
    """gzip with a fixed time in its header, so that the same content has the same sha256 whenever it is written"""
    with open(path, "wb") as f:
        f.write(gzip.compress(json.dumps(obj).encode(), mtime=0))


def h01(*a):
    return int(hashlib.sha256("|".join(map(str, a)).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


class Fake:
    """invented Triage cache, feed, company facts and seat outputs. late: a number that changes only the returns of
    periods that end after `after`"""

    def __init__(self, base, late=0, after="9999", changes=None, accounts=True, extra=None):
        self.base, self.late, self.after = base, late, after
        self.accounts, self.extra = accounts, extra or {}
        self.feed_days, self.closes, self.events = [], [], []
        self.changes = changes or {}
        self.judge_res = None
        self.no_facts = set()
        self.no_accounts = set()
        os.makedirs(base, exist_ok=True)
        g, y, m = [], 2025, 1
        while (y, m) <= (2027, 3):
            last = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).isoformat()
            for d in ("%04d-%02d-15" % (y, m), last):
                g.append({"ym": d, "d": d, "e": (date.fromisoformat(d) + timedelta(days=1)).isoformat()})
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
        self._grid = g
        self.write()

    def grid(self):
        return self._grid

    def companies(self, scan):
        out = {}
        for i, c in enumerate(DESK):
            mc = 1e9 * (40 - i) if i not in (11,) else 1e9 * (40 - 10)          # 900111 ties 900112's size
            out[c] = {"tk": "TK%02d" % i, "nm": "Invented Co %d" % i, "sic": "3674", "sym": "TK%02d" % i,
                      "px": 20.0, "mc": mc, "adv": 5e6, "dd": -round(h01("dd", scan, c) * 0.6, 4)}
        for c, sic in OTHER.items():
            out[c] = {"tk": "OT", "nm": "Other", "sic": sic, "px": 3.0 if c == "900202" else 20.0,
                      "mc": None if c == "900203" else 5e9, "adv": 5e6, "dd": -0.1}
        return out

    def write(self):
        for g in self._grid:
            pd = os.path.join(self.base, "panel")
            os.makedirs(pd, exist_ok=True)
            gzw(os.path.join(pd, g["ym"] + ".json.gz"), {"ym": g["ym"], "d": g["d"], "e": g["e"], "companies": self.companies(g["ym"])})
        rd = os.path.join(self.base, "returns")
        os.makedirs(rd, exist_ok=True)
        idx = {}
        for i, g in enumerate(self._grid[:-1]):
            end = self._grid[i + 1]["e"]
            r = {}
            for c in DESK + list(OTHER):
                v = round(h01("ret", g["ym"], c) * 0.2 - 0.1, 6)
                if end > self.after:
                    v = round(v + self.late, 6)
                r[c] = [v, "ok"]
            for (ym, c), val in self.changes.items():
                if ym == g["ym"]:
                    if val is None:
                        r.pop(c, None)
                    else:
                        r[c] = val
            gzw(os.path.join(rd, g["ym"] + ".json.gz"), r)
            idx[g["ym"]] = {"SPY": 0.01, "IWM": 0.005}
        gzw(os.path.join(rd, "index.json.gz"), idx)

    def panel_path(self, scan):
        return os.path.join(self.base, "panel", scan + ".json.gz")

    def panel(self, scan):
        p = self.panel_path(scan)
        if not os.path.exists(p):
            return None
        with gzip.open(p, "rt") as f:
            return json.load(f)

    def ret_path(self, ym):
        return os.path.join(self.base, "returns", ym + ".json.gz")

    def index_path(self):
        return os.path.join(self.base, "returns", "index.json.gz")

    def facts(self, cik):
        if not self.accounts or str(cik) in self.no_accounts:
            return None
        from qs.extract import facts_subset
        raw = raw_facts(int(cik) - 900100, accounts=True, extra=self.extra.get(str(cik)))
        return facts_subset(raw, today=date(2027, 6, 30), quarterly_since="1990-01-01")

    def company_facts(self, cik):
        if cik in self.no_facts:
            return None
        return raw_facts(int(cik) - 900100, rpo=(int(cik) % 3 == 0))

    def feed(self, scan):
        self.feed_days.append(scan)
        sig = {}
        for i, c in enumerate(DESK):
            n = int(h01("feed", scan, c) * 4) if i % 3 else 0
            if n:
                sig[c] = {"P1": [1, n, n], "P0": [1, n + 1, n + 1]}
            if i % 5 == 0:
                sig.setdefault(c, {})["X1"] = [1, 1, 1]
        return sig, {"signals_invented.json.gz": "0" * 64}

    def feed_events(self, fscan):
        return list(self.events)

    def judge(self, desk, scan, close=True):
        self.closes.append(close)
        return self.judge_res

    def match(self, scan, companies):
        return {"v_zla": {c: h01("m", c) for c in DESK[:20]}}


def frozen_registry(reg):
    """22.21 (merge): the registry with the judge's three texts frozen as they are now; the engine's CHANGES.md is an
    invented copy that holds the three sha256 (desks.judge.frozen is the one test of 'frozen')"""
    from desks import judge as JM
    h = JM.text_hashes()
    chg = os.path.join(TMP, "CHANGES_invented.md")
    with open(chg, "w") as f:
        f.write("frozen (invented): " + " ".join(h.values()) + "\n")
    E.CHANGES = chg
    return dict(reg, frozen_texts=h)


def judge_res(scan, nfull=30):
    seats = {s: {} for s in ("judge", "second_judge", "shadow_figures", "shadow_name")}
    for i, c in enumerate(DESK):
        full = i < nfull
        o = {"scores": {k: 1 + int(h01(k, c) * 5) % 5 for k in E.SCORES}, "p_accel": 0.3 + 0.4 * h01("a", c),
             "p_margin": 0.3 + 0.4 * h01("m", c), "p_beat": 0.3 + 0.4 * h01("b", c), "pack": "full" if full else "name",
             "outside": "none" if i else "noticed something"}
        if full:
            seats["judge"][c] = o
            seats["shadow_figures"][c] = dict(o, pack="figures", p_beat=0.5)
        seats["shadow_name"][c] = dict(o, pack="name", p_beat=0.2 + 0.6 * h01("nb", c))
    seats["judge"][DESK[0]]["void"] = ["dominance"]
    held = sorted(set().union(*[set(v) for v in seats.values()]))
    return {"closed": scan + "T23:00:00Z", "seats": seats, "full_packs": DESK[:nfull], "round_companies": held,
            "hashes": {"pack_builder": "a" * 64, "tool_version": "invented 1.0", "store_commit": "b" * 40}}


S1, S2, S3, S4, S5 = "2026-09-30", "2026-10-31", "2026-11-30", "2026-12-31", "2027-01-31"


def big(filed):
    """invented annual accounts of a later year, ten times larger, filed on the given day, for 20 desk companies"""
    out = {}
    for c in DESK[:20]:
        out[c] = [(t, ent(st, "2026-06-30", v, filed, "10-K", 2026, "FY")) for t, st, v in (
            ("OperatingIncomeLoss", "2025-07-01", 9e5), ("Revenues", "2025-07-01", 2e6), ("NetIncomeLoss", "2025-07-01", 8e5),
            ("NetCashProvidedByUsedInOperatingActivities", "2025-07-01", 8e5), ("StockholdersEquity", None, 5e6))]
    return out


def t_accounts():
    """20.1 / 24.5: accounts filed ON the scan day (or after it, before the entry day) change nothing in part 1"""
    reg = copy.deepcopy(E.load_registry())
    for e in reg["entries"]:
        e["defined"] = "2020-01-01"
    base = attempt(E.build_part1, "hardtech", S1, Fake(os.path.join(TMP, "acc_a"), accounts=True), reg)
    ok(base[0], "20.1 part 1 builds with invented accounts (%s)" % ("" if base[0] else base[1]))
    if not base[0]:
        return
    ok(base[1][1]["accounts_read"] == 30 and base[1][1]["counts"]["with a value"]["F2"] > 0,
       "20.1 the accounts are read: F1 and F2 have values")
    on = attempt(E.build_part1, "hardtech", S1, Fake(os.path.join(TMP, "acc_b"), accounts=True, extra=big(S1)), reg)
    ok(on[0] and jd(on[1][0]) == jd(base[1][0]), "20.1 accounts filed ON the scan day change no sealed content of part 1")
    ent_day = (date.fromisoformat(S1) + timedelta(days=1)).isoformat()
    aft = attempt(E.build_part1, "hardtech", S1, Fake(os.path.join(TMP, "acc_c"), accounts=True, extra=big(ent_day)), reg)
    ok(aft[0] and jd(aft[1][0]) == jd(base[1][0]), "24.5 accounts filed on the entry day change nothing in part 1")
    bef = attempt(E.build_part1, "hardtech", S1, Fake(os.path.join(TMP, "acc_d"), accounts=True, extra=big("2026-09-29")), reg)
    ok(bef[0] and jd(bef[1][0]) != jd(base[1][0]), "20.1 control: accounts filed the day before the scan day do change part 1")


def t_cli_and_workflow():
    """S2: the commands the pushing workflow uses, and the workflow's order (read as text)"""
    root = os.path.join(TMP, "lg_cli")
    L = LG.Ledger(root, "hardtech", PW, salt=SALT)
    L.write_part(S1 + "/part1", {"x": {"1": 1}}, {}, {"kind": "scan"}, {}, "r", "c", S1)
    sn = os.path.join(TMP, "snap.json")
    quiet = io.StringIO()
    old, sys.stdout = sys.stdout, quiet
    try:
        r1 = E.main(["x", "snapshot", "--ledger", root, "--out", sn])
        r2 = E.main(["x", "verify", "--ledger", root, "--snapshot", sn])
        os.remove(os.path.join(root, "hardtech", S1, "part1", "x.seal"))
        r3 = E.main(["x", "verify", "--ledger", root, "--snapshot", sn])
        r4 = E.main(["x", "ledger-check", "--ledger", root, "--no-grid"])
        r5 = E.main(["x", "ledger-check", "--ledger", os.path.join(TMP, "no_such_ledger")])
        os.makedirs(os.path.join(TMP, "empty_ledger"), exist_ok=True)
        r6 = E.main(["x", "ledger-check", "--ledger", os.path.join(TMP, "empty_ledger")])
        r7 = E.main(["x", "ledger-check", "--ledger", os.path.join(TMP, "empty_ledger"), "--empty-ok"])
        root8 = os.path.join(TMP, "lg_cli8")
        LG.Ledger(root8, "hardtech", PW, salt=SALT).write_part(S1 + "/part1", {"x": {"1": 1}}, {}, {"kind": "scan"}, {},
                                                                "r", "c", S1)
        r8 = E.main(["x", "ledger-check", "--ledger", root8])                # no panel grid on this machine
        r9 = E.main(["x", "ledger-check", "--ledger", root8, "--no-grid"])
    finally:
        sys.stdout = old
    ok((r1, r2, r3, r4) == (0, 0, 1, 1), "S2 snapshot / verify / ledger-check refuse a removed file (%s)" % [r1, r2, r3, r4])
    ok((r5, r6, r7, r8, r9) == (1, 1, 0, 1, 0), "SHOULD 6 (round 2) ledger-check: a missing folder or desk fails "
       "(--empty-ok for a first scan); no grid fails unless --no-grid (%s)" % [r5, r6, r7, r8, r9])
    wf = open(os.path.join(ROOT, ".github", "workflows", "desk_scan.yml")).read()
    ok("push -f" not in wf and "--force" not in wf and "schedule:" not in wf, "S2 the sealing workflow never forces a push; no schedule")
    i_v, i_p1 = wf.index("verify --ledger ledger --snapshot \"$RUNNER_TEMP/snap1.json\""), wf.index("HEAD:desk-record")
    i_r = wf.index("engine_cli returns --scan")
    ok(wf.index("engine_cli ledger-check --ledger ledger") < wf.index("args=(seal scan") < i_v < i_p1 < i_r
       and i_v < wf.index("engine_cli in-time --scan") < i_p1, "S2 check, seal, verify, time limit, push part 1, then part 2")
    dry = open(os.path.join(ROOT, ".github", "workflows", "desk_scan_dry.yml")).read()
    ok("scan --dry" in dry and "DESK_PASSWORD" not in dry and "--ledger" not in dry, "brief: the dry workflow writes no ledger")
    ns = wf.split("The 'no scan' record (mode no-scan")[1].split("- name:")[0]
    ok("engine_cli seal no-scan --scan" in ns and "verify --ledger ledger --snapshot" in ns and "HEAD:desk-record" in ns
       and "mode == 'no-scan'" in ns and "mode:" in wf, "SHOULD 5 (round 2) a workflow mode writes and pushes the 'no scan' record")
    p1 = wf.split("Push the judge's store (the round's close")[1].split("- name:")[0]
    ok(p1.index("HEAD:desk-judge-store") < p1.index("HEAD:desk-record") and "pull -q --rebase" in p1,
       "SHOULD 8 / judge S6 (round 2) the store is pushed first, rebased onto origin, never forced")
    fl = wf.split("A failed try leaves its one clear line")[1].split("- name:")[0]
    ok("git diff --cached --quiet" in fl and fl.index("HEAD:desk-judge-store") < fl.index("HEAD:desk-record"),
       "SHOULD 8 / S11 (round 2) a failed try pushes the store's close and commits no empty try")
    ok("--empty-ok" in wf.split("Ledger check and snapshot")[1].split("- name:")[0],
       "SHOULD 6 (round 2) the first scan's ledger check alone may see an empty ledger")
    jd = open(os.path.join(ROOT, ".github", "workflows", "desk_judge_dry.yml")).read()
    ok("pull -q --rebase" in jd and "push -f" not in jd.split("desk-judge-store (never force-pushed)")[-1].split("Counts-only")[0],
       "judge S6 (round 2) the judgment workflow rebases its store push onto origin")
    i_rc = wf.index("engine_cli registry-check")
    ok(i_rc < wf.index("args=(seal scan"), "round 2: desk_scan.yml runs registry-check BEFORE the sealing command")
    ok("engine_cli registry-check" in dry and "|| echo" in dry.split("engine_cli registry-check")[1][:120]
       and "DESK_JUDGE_STORE" in dry and "secrets.SCREENER_PASSWORD" in dry,
       "round 2: the dry workflow runs registry-check without stopping and reads the judge's store")
    reg0 = E.load_registry()
    ok(E.registry_mismatch(reg0) == [], "round 2: registry-check passes on the registered code")
    reg1 = copy.deepcopy(reg0)
    reg1["entries"][0]["code"]["sha256"] = "0" * 64
    ok(E.registry_mismatch(reg1) == [reg1["entries"][0]["id"]], "round 2: registry-check names an entry whose code differs")
    rc_ = subprocess.run([sys.executable, "-m", "desks.engine_cli", "registry-check"], cwd=ROOT, capture_output=True, text=True)
    ok(rc_.returncode == (1 if E.registry_mismatch(reg0) else 0) and "registry entries whose code differs" in rc_.stdout,
       "round 2: registry-check through the command line (exit 1 on a difference)")


def t_end_to_end():
    reg = copy.deepcopy(E.load_registry())
    for e in reg["entries"]:             # the invented scans lie before the registration's real dates
        e["defined"] = "2020-01-01"
    regf = frozen_registry(reg)
    fk = Fake(os.path.join(TMP, "tri_a"))
    root = os.path.join(TMP, "ledger")
    L = LG.Ledger(root, "hardtech", PW, salt=SALT)

    # the desk (section 2)
    rows = E.desk_rows(fk.companies(S1))
    ok([r["cik"] for r in rows] == sorted(DESK, key=lambda c: (-fk.companies(S1)[c]["mc"], c)),
       "2 desk: SIC in rule ZLA, price $5+, $2m+ a day, market value known")
    ok(E.month_end_scans(fk.grid())[:2] == ["2025-01-31", "2025-02-28"], "24.1 desk scans: month-end scan days only")

    # look-ahead (24.5): part 1 does not change when only returns that ended after the scan day change
    fk2 = Fake(os.path.join(TMP, "tri_b"), late=0.37, after=S1)
    got1 = attempt(E.build_part1, "hardtech", S1, fk, regf)
    got2 = attempt(E.build_part1, "hardtech", S1, fk2, regf)
    ok(got1[0] and got2[0], "24.5 part 1 builds (%s)" % (got1[1] if not got1[0] else got2[1] if not got2[0] else ""))
    if got1[0] and got2[0]:
        ok(jd(got1[1][0]) == jd(got2[1][0]), "24.5 a return that ended after the scan day changes no sealed content of part 1")
        ok(jd(got1[1][1]) == jd(got2[1][1]), "24.5 ... and no manifest line (hashes of the files read included)")
        rr = E.Returns(fk, limit=S1)
        ends = [rr.end(n[:-8]) for n in got1[1][1]["return_files"]]
        ok(ends and max(ends) <= S1, "24.5 every return file read ended on or before the scan day")
        ok(len(got1[1][1]["return_files"]) == 24, "24.4 the twelve months before the scan (two periods each)")
    rr = E.Returns(fk, limit=S1)
    ok(not attempt(rr.get, S1)[0], "24.5 the period that starts at the scan day cannot be read by part 1")

    # 22.21: texts not frozen -> no J; frozen -> J by 22.15
    fk.judge_res = judge_res(S1)
    a = attempt(E.build_part1, "hardtech", S1, fk, reg)
    ok(a[0] and all(a[1][1]["cannot_be_computed"].get(s) == "the texts are not frozen (22.21)" for s in ("J1", "J7")),
       "22.21 until the texts are frozen no J signal can be computed")
    ok(a[0] and a[1][1]["weights_in_force"] == {"P": 40, "F": 50, "J": 0, "S": 10}, "5 J's 10 points pass to figures")
    # a missing judge module
    import desks as _pkg
    _keep_mod, _keep_attr = sys.modules.get("desks.judge"), getattr(_pkg, "judge", None)
    sys.modules["desks.judge"] = None
    if hasattr(_pkg, "judge"):
        delattr(_pkg, "judge")
    real = E.Inputs.__new__(E.Inputs)
    ok(real.judge("hardtech", S1, close=False) is None, "brief: a missing desks.judge module = no judgment outputs")
    del sys.modules["desks.judge"]
    if _keep_mod is not None:
        sys.modules["desks.judge"], _pkg.judge = _keep_mod, _keep_attr
    # the store's one setting (merge): a dry run without the store reads nothing; a sealing run refuses
    _env = {k: os.environ.pop(k, None) for k in ("DESK_JUDGE_STORE", "DESK_PASSWORD")}
    ok(real.judge("hardtech", S1, close=False) is None, "merge: a dry run without DESK_JUDGE_STORE reads no outputs")
    ok(not attempt(real.judge, "hardtech", S1, True)[0],
       "merge: a sealing run without DESK_JUDGE_STORE refuses (an input that exists would go unread, 24.21)")
    for k, v in _env.items():
        if v is not None:
            os.environ[k] = v

    # first scan, written (24.7, 24.11, 24.13)
    ok(not attempt(E.scan_cmd, "hardtech", S1, fk, L, regf, now="2026-10-02T10:00:00Z")[0],
       "S2 an empty ledger is never read as a first scan without --first")
    ok(not attempt(E.scan_cmd, "hardtech", S1, fk, L, regf, now="2026-09-29T10:00:00Z", first=True)[0],
       "S3 a scan day after today is refused")
    ok(not attempt(E.scan_cmd, "hardtech", S1, fk, L, regf, now="2026-10-02T10:00:00Z", first=True,
                   tries=["typed by hand"])[0], "S12 an earlier try in a form that is not fixed is refused")
    fk.closes[:] = []
    w = attempt(E.scan_cmd, "hardtech", S1, fk, L, regf, run="r1", now="2026-10-02T10:00:00Z", first=True,
                tries=["123:1:run failed"])
    ok(w[0], "24.7 the first scan is sealed (%s)" % ("" if w[0] else w[1]))
    if not w[0]:
        return
    man = L.manifest(S1)
    ok(fk.closes == [True], "22.11 the sealing run closes the round (close=True), once")
    ok(man["earlier_tries"] == ["123:1:run failed"], "24.7 earlier tries in the manifest (fixed form)")
    ok(man["scan_day"] == S1 and man["feed_day"] == E.feed_day(S1) and fk.feed_days[-1] == E.feed_day(S1),
       "S9 the manifest prints the scan day and the day the feed's output is read for")
    ok(man["accounts_read"] == 30, "S8 the count of companies with accounts read is a line of the manifest")
    ok(man["kind"] == "scan" and man["seq"] == 1 and not man["sealed_late"], "24.13 manifest of part 1")
    comp = L.read(S1, "part1", "companies")
    lists = L.read(S1, "part1", "lists")
    rtext = L.read(S1, "part1", "random_books")
    ok(sorted(comp) == sorted(DESK) and all(set(v) >= {"mc", "group", "vol", "signals", "family", "combined"}
                                            for v in comp.values()), "24.11 part 1 seals every desk company")
    ok(man["random_books_sha256"] == hashlib.sha256(rtext.encode("ascii")).hexdigest(),
       "24.16 the manifest carries the sha256 of the random books' text")
    ok(len(rtext.split("\n")) == B.K + 1, "18.2 1,000 random books")
    mtxt = json.dumps(man)
    ok(not any(c in mtxt for c in DESK) and "TK0" not in mtxt and "Invented" not in mtxt,
       "24.13 the clear manifest holds no company number, ticker or name")
    ok(set(os.listdir(L.part_dir(S1, "part1"))) == {"manifest.json", "companies.seal", "lists.seal",
                                                    "random_books.seal", "seats.seal", "feed.seal"},
       "24.10 part 1: sealed files and the clear manifest only")
    ok(man["p1n_market_value_rank_corr"] != "none", "24.13 OPEN-M: the rank correlation of P1n with market value")
    ok(len(lists["book"]) == 8 and close(sum(lists["book"].values()), 1.0), "7 the book holds N names, no cash")
    ok(all(v <= 0.05 + 1e-12 for v in lists["book"].values()) or len(lists["book"]) * 0.05 < 1,
       "7 the cap (it cannot hold with fewer than 20 names and no cash)")
    ok(close(lists["traded"]["book"], 1.0), "24.17 a first set of weights trades its whole value once")
    groups = {c: comp[c]["group"] for c in DESK}
    ok(groups[DESK[11]] == groups[DESK[10]] and B.size_order(DESK, {c: comp[c]["mc"] for c in DESK})[10] == DESK[10],
       "17.1 the ledger keeps every company's group (equal market values: lower SEC number first)")
    comb = {c: comp[c]["combined"] for c in DESK}
    mc = {c: comp[c]["mc"] for c in DESK}
    vv = {c: comp[c]["vol"][0] for c in DESK}
    ok(lists["book"] == B.rule(None, comb, mc, vv, 8, DESK), "7 the book follows the rule on the combined score")
    zf = {c: comp[c]["family"]["F"][1] for c in DESK}
    ok(lists["figures_book"] == B.rule(None, zf, mc, vv, 8, DESK), "18.3 the figures book: the rule on the figures score alone")
    zj = {c: comp[c]["family"]["J"][1] for c in DESK}
    ok(lists["plain"]["J"] == B.plain(zj, mc, 8), "17.4 the judgment family's plain book")
    ok(rtext == B.books_text(B.random_books("hardtech", DESK, groups, comb, mc, vv, 8, None)),
       "18.2 the random books follow the rule on the dealt scores from the first scan")
    ok(lists["shadow_plain"]["fig"] is not None and lists["shadow_plain"]["name"] is not None,
       "17.5 the shadow judges' plain books")
    sig = comp[DESK[1]]["signals"]
    ok(sig["J7"][0] is not None and comp[DESK[0]]["signals"]["J1"][0] is None and comp[DESK[0]]["signals"]["J2"][0],
       "22.14 a void score gives no value; J7 is the name-only shadow's p_beat")
    ok(sig["P1n"][0] == fk.feed(S1)[0].get(DESK[1], {}).get("P1", [0, 0, 0])[2], "16.2 P1n = distinct pickers")
    ok(sig["N1"][0] == sig["P1n"][0] - sig["X1n"][0], "16.2 N1 = P1n - X1n")
    ok(close(sig["F1.opp"][1], -sig["F1"][1]) and close(sig["S1.opp"][1], -sig["S1"][1]),
       "4 the opposite: the same signal with its sign turned")
    ok(man["cannot_be_computed"].get("P2n", "").startswith("P2 cannot"), "4a P2n cannot be computed")
    ok(man["cannot_be_computed"].get("M_kan") == "screen not run" and "M_v_zla" not in man["cannot_be_computed"],
       "20.8 the live screens' match scores are recorded")
    ok(man["outside_not_none"] == 1 and man["pack_builder_sha256"] == "a" * 64, "22.23 manifest lines of section 22")

    # second scan from the first one's lists; part 2 order (24.7)
    fk.judge_res = judge_res(S2, nfull=20)
    ok(not attempt(E.returns_cmd, "hardtech", S2, fk, L, now="2026-11-03T00:00:00Z")[0],
       "24.7 part 2 is not written before part 1 of the same folder")
    w2 = attempt(E.scan_cmd, "hardtech", S2, fk, L, regf, run="r2", now="2026-11-12T00:00:00Z")
    ok(w2[0], "24.7 the second scan is sealed (%s)" % ("" if w2[0] else w2[1]))
    if not w2[0]:
        return
    ok(L.manifest(S2)["sealed_late"], "24.7 sealed more than 10 days after: 'sealed late'")
    c2 = L.read(S2, "part1", "companies")
    l2 = L.read(S2, "part1", "lists")
    t2 = L.read(S2, "part1", "random_books")
    mc2, cb2, vv2 = ({c: c2[c][k] for c in DESK} for k in ("mc", "combined", "mc"))
    vv2 = {c: c2[c]["vol"][0] for c in DESK}
    g2 = {c: c2[c]["group"] for c in DESK}
    ok(l2["book"] == B.rule(list(lists["book"]), cb2, mc2, vv2, 8, DESK), "7 the keep-and-fill rule from the last scan")
    prev = [list(w_) for w_ in B.parse_text(rtext)]
    ok(t2 == B.books_text(B.random_books("hardtech", DESK, g2, cb2, mc2, vv2, 8, prev)),
       "24.16 the random books' holdings are read from the sealed text of the scan before")
    # a doctored text: every book holds the 8 smallest companies; part 1 must follow it, not a fresh start
    doc = B.books_text([{c: 0.125 for c in DESK[-8:]} for _k in range(B.K)])
    pr = {"lists": lists, "random": doc, "n_companies": 30}
    got = attempt(E.build_part1, "hardtech", S2, fk, regf, prev=pr, dry=True)
    want = B.books_text(B.random_books("hardtech", DESK, g2, cb2, mc2, vv2, 8, [list(DESK[-8:])] * B.K))
    fresh = B.books_text(B.random_books("hardtech", DESK, g2, cb2, mc2, vv2, 8, None))
    ok(got[0] and want != fresh and got[1][0]["random_books"] == want,
       "24.16 the random books' holdings come from the sealed text (a doctored text is followed)")
    ok(close(l2["traded"]["book"], B.traded(lists["book"], l2["book"])), "24.17 traded value from the scan before")
    jc = L.manifest(S2)["j_cover"]
    ok("J1" in L.manifest(S2)["cannot_be_computed"] and "J7" not in L.manifest(S2)["cannot_be_computed"],
       "22.15 a half with fewer than half of its companies with a value: J1 cannot be computed")
    ok(jc["J7"]["base"] == 30 and jc["J1"]["base"] == 20, "22.15 80% of the full packs (J1-J6) or of the desk (J7)")
    ok(c2[DESK[25]]["signals"]["NS1"][0] is None and c2[DESK[25]]["signals"]["J7"][0] is not None,
       "22.16 the name-only shadow's scores count only with a full pack; its p_beat for every company")

    # month that ended at S2 (part 2)
    p2 = attempt(E.returns_cmd, "hardtech", S2, fk, L, run="r3", now="2026-11-13T00:00:00Z")
    ok(p2[0], "24.12 part 2 is written (%s)" % ("" if p2[0] else p2[1]))
    if not p2[0]:
        return
    mo = L.read(S2, "part2", "month")
    R = {c: mo["companies"][c]["R"] for c in DESK}
    exp = sum(wt * R[c] for c, wt in lists["book"].items())
    ok(close(mo["lists"]["book"]["ret"], exp), "24.12 the book's return from the weights set at the month's first scan")
    ok(close(mo["lists"]["book"]["cost"], 0.001 * lists["traded"]["book"]), "24.17 cost = 0.001 x traded, charged to the month")
    pw_ = B.parse_text(rtext)
    ok(all(mo["random"][k] == sum(v * R[c] for c, v in pw_[k].items()) for k in (0, 499, 999)),
       "24.16 a random book's return is computed from the weights as written")
    yms = [p[0] for p in L.manifest(S2, "part2")["periods"]]
    ok(yms == ["2026-09-30", "2026-10-15"], "24.2 a month is made of the periods from its first scan to before its second")
    ok(close(mo["index"]["SPY"], 1.01 ** 2 - 1) and close(mo["desk_ew"], sum(R.values()) / 30),
       "24.12 the desk at equal weight and the index funds")
    ok(not attempt(E.returns_cmd, "hardtech", S1, fk, L)[0], "24.10 the folder of the desk's first scan has no part 2")

    # a scan not made (24.9): S3 is never sealed; its record says so; the month from S3 keeps S2's lists, no trade
    ok(not attempt(E.no_scan_cmd, "hardtech", S3, L, fk, now="2026-12-20T00:00:00Z")[0], "24.9 no record before the limit")
    ok(not attempt(E.no_scan_cmd, "hardtech", "2026-12-30", L, fk, now="2027-02-20T00:00:00Z")[0] and
       not os.path.exists(L.dpath("2026-12-30")), "S12 no 'no scan' record for a day that is not a month-end scan day")
    ok(not attempt(E.no_scan_cmd, "hardtech", "2026-08-31", L, fk, now="2026-12-31T12:00:00Z")[0],
       "S12 no 'no scan' record before the desk's first scan")
    ok(not attempt(E.scan_cmd, "hardtech", S4, fk, L, regf, now="2027-01-05T00:00:00Z")[0],
       "S3 a scan is refused while an earlier month-end scan day has no folder (24.9)")
    ok(not attempt(E.scan_cmd, "hardtech", S3, fk, L, regf, now="2026-12-31T12:00:00Z")[0],
       "24.7 after the time limit the scan is not made")
    ok(not attempt(E.no_scan_cmd, "hardtech", S3, L, fk, now="2026-12-30T23:59:59Z")[0],
       "24.19 no 'no scan' record on the eve of the limit day")
    ns = attempt(E.no_scan_cmd, "hardtech", S3, L, fk, now="2026-12-31T00:00:00Z")
    ok(ns[0] and L.manifest(S3)["kind"] == "no scan", "24.9 a manifest in the folder of the scan not made")
    p3 = attempt(E.returns_cmd, "hardtech", S3, fk, L, now="2026-12-31T13:00:00Z")
    ok(p3[0], "24.9 the month that ended at the scan not made is sealed as any month")
    w4 = attempt(E.scan_cmd, "hardtech", S4, fk, L, regf, now="2027-01-05T00:00:00Z")
    ok(w4[0] and L.manifest(S4)["prev_scan_made"] == S2, "24.9 the next scan starts from the lists of the last scan made")
    if w4[0]:
        p4 = attempt(E.returns_cmd, "hardtech", S4, fk, L, now="2027-01-06T00:00:00Z")
        ok(p4[0], "24.12 part 2 of the month that started at the scan not made")
        if p4[0]:
            m4 = L.read(S4, "part2", "month")
            R4 = {c: m4["companies"][c]["R"] for c in DESK}
            ok(m4["source_scan"] == S2 and close(m4["lists"]["book"]["ret"], sum(v * R4[c] for c, v in l2["book"].items()))
               and m4["lists"]["book"]["cost"] == 0.0, "24.9 same companies and weights, no trade counted")

    # restated returns (24.14): a filled period gets its own return later; another own return differs (counted only)
    fk3 = Fake(os.path.join(TMP, "tri_c"), changes={("2027-01-15", DESK[2]): None, ("2026-12-31", DESK[3]): [-0.3, "haircut"]})
    w5 = attempt(E.scan_cmd, "hardtech", S5, fk3, L, regf, now="2027-02-02T00:00:00Z")
    ok(w5[0], "24.7 scan of %s sealed" % S5)
    fk4 = Fake(os.path.join(TMP, "tri_d"), changes={("2026-12-31", DESK[3]): [0.04, "last close"]})
    if w5[0]:
        p5 = attempt(E.returns_cmd, "hardtech", S5, fk3, L, now="2027-02-03T00:00:00Z")
        ok(p5[0], "24.12 part 2 with a stand-in and a missing return")
        if p5[0]:
            m5 = L.read(S5, "part2", "month")
            ok(m5["companies"][DESK[3]]["p"][0][2] and m5["companies"][DESK[3]]["p"][0][1] == "haircut",
               "24.3 / 24.12 the ledger keeps what the file held beside the fill")
            mm5 = L.manifest(S5, "part2")
            ok(mm5["counts"]["stand-in"] == 1 and mm5["counts"]["none on file"] == 1, "24.13 counts of periods without a return")
    fk4b = Fake(os.path.join(TMP, "tri_e"), changes={("2026-12-31", DESK[3]): [0.04, "last close"],
                                                     ("2026-12-15", DESK[4]): [0.5, "ok"]})
    ok(attempt(E.scan_cmd, "hardtech", "2027-02-28", fk4b, L, regf, now="2027-03-03T00:00:00Z")[0], "scan 2027-02-28")
    p6 = attempt(E.returns_cmd, "hardtech", "2027-02-28", fk4b, L, now="2027-03-04T00:00:00Z")
    ok(p6[0], "24.14 a later run (%s)" % ("" if p6[0] else p6[1]))
    if p6[0]:
        rs = [x for x in os.listdir(L.dpath(S5)) if x.startswith("part2-restated-")]
        ok(len(rs) == 1, "24.14 a filled period that now has its own return: the month is restated")
        if rs:
            mr = L.manifest(S5, rs[0])
            ok(mr["stands_for"] == os.path.join(S5, "part2") and mr["restated"], "24.14 the restated part names the part it stands for")
            ok([p_[0] for p_ in mr.get("periods", [])] == ["2026-12-31", "2027-01-15"] and len(mr.get("return_files", {})) == 2,
               "S6 / 24.13 a restated part's manifest: the days of each period and the return files read")
            ok(L.part2_latest(S5) == rs[0], "24.14 the part 2 written last is the one used")
            new = L.read(S5, rs[0], "month")["companies"][DESK[3]]["p"][0]
            ok(not new[2] and close(new[3], 0.04), "24.14 the restated month holds the return of its own")
        ok(L.manifest("2027-02-28", "part2")["own_returns_now_different"] >= 1,
           "24.14 an own return that differs is counted, not restated by itself")
        ok(not any(x.startswith("part2-restated") for x in os.listdir(L.dpath(S4))), "24.14 nothing restated by itself")

    probs, n = LG.ledger_check(root, "hardtech")
    ok(not probs and n >= 9, "24.13 the whole chain checks without the password (%s)" % probs[:2])
    # the password change (24.10)
    snap = LG.snapshot(root)
    rk = attempt(L.rekey, "new-invented-password", "2027-03-05")
    ok(rk[0] and LG.verify_append(snap, root) == [], "24.10 a password change writes beside the old files, changes none")
    L2 = LG.Ledger(root, "hardtech", "new-invented-password", salt=SALT)
    r2 = attempt(L2.read, S1, "part1", "random_books")
    ok(r2[0] and r2[1] == rtext, "24.10 every content is the same under the new password")
    ok(rk[0] and len(rk[1]["pairs"]) >= 10, "24.10 the manifest pairs each old file with its new one")
    ok(not LG.ledger_check(root, "hardtech")[0], "24.13 the chain still checks after the password change")
    ok(rk[0] and rk[1]["scan"] == "2027-03-05" and all(k in rk[1] for k in ("code", "registry_sha256", "changes_sha256")),
       "S5 / 24.13 the password change's manifest has every line of a manifest")
    L2b = LG.Ledger(root, "hardtech", "new-invented-password", old=[PW], salt=SALT)
    rk2 = attempt(L2b.rekey, "third-invented-password", "2027-04-02")
    ok(rk2[0], "S5 a second password change works (%s)" % ("" if rk2[0] else rk2[1]))
    L3 = LG.Ledger(root, "hardtech", "third-invented-password", old=["new-invented-password", PW], salt=SALT)
    r3 = attempt(L3.read_with_path, S1, "part1", "random_books")
    ok(r3[0] and r3[1][0] == rtext and r3[1][1].startswith("rekey-2027-04-02"), "S5 the newest copy is read first")
    ok(rk2[0] and all(k.startswith("rekey-2027-03-05") for k in rk2[1]["pairs"]),
       "S5 the second change reads the copies under the first new password")
    ok(not LG.ledger_check(root, "hardtech")[0], "24.13 the chain checks after two password changes")
    # the gaps of 24.9 (S3) and the dry run's close flag
    fk.closes[:] = []
    ok(attempt(E.build_part1, "hardtech", S1, fk, regf, dry=True)[0] and fk.closes == [False],
       "22.11 a dry run never closes the round (close=False)")
    ok(E.feed_day("2027-01-29") == "2027-01-31", "S9 the feed is read for the calendar month-end of the scan's month")
    ok(E.fixed("ab" * 32, "sha") == "ab" * 32 and E.fixed("Acme Corp\n", "tool") == "not in a fixed form"
       and E.fixed("x", "decoy") == "not in a fixed form", "S12 the clear manifest takes only fixed forms")
    Lg = LG.Ledger(os.path.join(TMP, "gaps"), "hardtech", PW, salt=SALT)
    Lg.write_part(S1 + "/part1", {}, {}, {"kind": "scan"}, {}, "r", "c", S1)
    Lg.write_part(S3 + "/part1", {}, {}, {"kind": "scan"}, {}, "r", "c", S3)
    Lg.write_part(S3 + "/part2", {}, {}, {"kind": "month"}, {}, "r", "c", S3)
    no1, no2 = E.gaps(Lg, fk.grid(), S5)
    ok(no1 == [S2, S4] and no2 == [], "S3 month-end scan days with no folder are found")
    Lg.write_part(S2 + "/part1", {}, {}, {"kind": "scan"}, {}, "r", "c", S2)
    ok(E.gaps(Lg, fk.grid(), S4) == ([], [S2]), "S3 a month with no part 2 is found once a later one has one")
    # dry status: counts only
    st = "\n".join(E.status_lines(S1, got1[1][1])) if got1[0] else ""
    ok(st and not any(c in st for c in DESK) and "TK0" not in st, "brief: scan --dry prints counts only")
    # 24.6: a definition dated on or after the scan day cannot be computed
    reg6 = copy.deepcopy(regf)
    for e in reg6["entries"]:
        if e["id"] == "S2":
            e["defined"] = S1
    a6 = attempt(E.build_part1, "hardtech", S1, fk, reg6)
    ok(a6[0] and "S2" in a6[1][1]["cannot_be_computed"], "24.6 a definition not on main before the scan day: not computed")
    # 21.7 in the engine: 4 of 30 files unread -> S cannot -> to figures
    fk.no_facts = set(DESK[:4])
    a7 = attempt(E.build_part1, "hardtech", S1, fk, regf)
    ok(a7[0] and a7[1][1]["weights_in_force"]["S"] == 0 and a7[1][1]["weights_in_force"]["F"] == 50,
       "21.7 / 5 S cannot be computed: its weight passes to figures")
    fk.no_facts = set()
    # a feed that is missing stops a real scan
    class NoFeed(Fake):
        def feed(self, scan):
            return None, "the feed's output is missing"
    nf = NoFeed(os.path.join(TMP, "tri_f"))
    ok(not attempt(E.build_part1, "hardtech", S1, nf, regf)[0], "4a a real scan refuses without the feed's output")
    d8 = attempt(E.build_part1, "hardtech", S1, nf, regf, dry=True)
    ok(not d8[0] and "check (d)" in d8[1], "24.21 (d) without the feed's output no run seals, dry or not")
    t_checks(regf)
    t_reread(regf)
    t_round3(regf)


def failed_check(fn, *a, **k):
    try:
        fn(*a, **k)
    except E.CheckFailed as cf:
        return cf.check
    except Exception as ex:  # noqa: BLE001
        return "other: %s" % type(ex).__name__
    return None


def t_checks(regf):
    """24.21: the registered checks of what a run read, and what a failed try leaves"""
    root = os.path.join(TMP, "lg_checks")
    L = LG.Ledger(root, "hardtech", PW, salt=SALT)
    noacc = Fake(os.path.join(TMP, "chk_a"), accounts=False)
    spy = {"n": 0}
    real_c, real_k = FG.composites, C.combine

    def count(f):
        def g(*a, **k):
            spy["n"] += 1
            return f(*a, **k)
        return g
    FG.composites, C.combine = count(real_c), count(real_k)
    try:
        r = failed_check(E.scan_cmd, "hardtech", S1, noacc, L, regf, now="2026-10-02T10:00:00Z", first=True)
    finally:
        FG.composites, C.combine = real_c, real_k
    ok(r == "b", "24.21 (b) the run without accounts ends in a refusal by check (b) (%s)" % r)
    ok(spy["n"] == 0, "24.21 the checks are counted before any signal value, score, list or weight is computed")
    ok(not os.path.exists(L.dpath(S1)), "24.21 a failed try writes nothing into the scan's folder")
    tl = L.tries(S1)
    ok(len(tl) == 1 and tl[0]["check"] == "b" and tl[0]["time"] == "2026-10-02T10:00:00Z"
       and tl[0]["counts"]["b"]["accounts read with a form"] == 0, "24.21 one clear line: the check, its counts, the time")
    txt = json.dumps(tl)
    ok(not any(c in txt for c in DESK), "24.21 the clear line names no company")
    fk = Fake(os.path.join(TMP, "chk_b"))
    fk.no_accounts = set(DESK[:7])
    ok(failed_check(E.build_part1, "hardtech", S1, fk, regf) == "b", "24.21 (b) accounts for 23 of 30: under four fifths")
    fk.no_accounts = set(DESK[:6])
    ok(failed_check(E.build_part1, "hardtech", S1, fk, regf) is None, "24.21 (b) accounts for 24 of 30: four fifths pass")
    fk.no_accounts = set()
    fk.no_facts = set(DESK[:7])
    ok(failed_check(E.build_part1, "hardtech", S1, fk, regf) == "c", "24.21 (c) company-facts files for 23 of 30 fail")
    fk.no_facts = set()
    fk.judge_res = dict(judge_res(S1), round_companies=DESK + ["999999"])
    ok(failed_check(E.build_part1, "hardtech", S1, fk, regf) is None,
       "24.21 (f) a company the store holds that is not on the desk is not asked for")
    fk.judge_res["round_companies"] = DESK
    for _sv in fk.judge_res["seats"].values():
        _sv.pop(DESK[5], None)
    ok(failed_check(E.build_part1, "hardtech", S1, fk, regf) == "f", "24.21 (f) an output the store holds and the run did not read")
    fk.judge_res = judge_res(S1, nfull=24)
    ok(all(c not in fk.judge_res["seats"]["judge"] for c in DESK[24:]) and
       failed_check(E.build_part1, "hardtech", S1, fk, regf) is None,
       "24.21 (f) companies held only through the name-only shadow (no full pack) count as read")
    fk.judge_res = judge_res(S1)
    del fk.judge_res["round_companies"]
    ok(failed_check(E.build_part1, "hardtech", S1, fk, regf) == "f",
       "24.21 (f) outputs that count and no count of what the store holds: not shown read (merge)")
    ok(failed_check(E.build_part1, "hardtech", S1, fk, dict(regf, frozen_texts={})) is None,
       "24.21 (f) with the texts not frozen the outputs do not count: nothing to show")
    chg_keep = E.CHANGES
    E.CHANGES = os.path.join(TMP, "no_such_changes.md")
    ok(not E.texts_frozen(regf)[0], "22.21 the registry alone does not freeze (CHANGES.md must hold the sha256)")
    E.CHANGES = chg_keep
    ok(E.texts_frozen(regf)[0] and not E.texts_frozen(dict(regf, frozen_texts=dict(regf["frozen_texts"],
                                                                                  **{"judge_v1.md": "0" * 64})))[0],
       "22.21 the engine's test of frozen is the judge's: a changed text is not frozen")
    fk.judge_res = None
    fe = Fake(os.path.join(TMP, "chk_e"))
    os.remove(fe.ret_path("2026-03-15"))
    ok(failed_check(E.build_part1, "hardtech", S1, fe, regf) == "e", "24.21 (e) a return file of the twelve months not read")
    base = {"a": {"panel read": True, "companies": 30, "last scan made": 30, "at least": 15},
            "b": {"accounts read with a form": 30, "companies": 30}, "c": {"company-facts files read": 30, "companies": 30},
            "d": {"feed output": True}, "e": {"missing": 0, "own volatility": 30, "companies": 30},
            "f": {"judgment counts": False, "store holds": "not given", "read": 0},
            "g": {"scan day": "2029-03-29", "feed day": "2029-03-31", "entry day": "2029-04-02"}}
    ok(failed_check(E.part1_checks, base) is None, "24.21 all checks pass on good counts (D before t, entry day after t)")
    for k, path, v in (("a", ("a", "companies"), 14), ("g", ("g", "entry day"), "2029-03-30"),
                       ("g", ("g", "scan day"), "2029-02-28")):
        bad = copy.deepcopy(base)
        bad[path[0]][path[1]] = v
        ok(failed_check(E.part1_checks, bad) == k, "24.21 (%s) fails on %s = %s" % (k, path[1], v))
    ev = [["m1", "2028-12-31", DESK[0], 0.02, "new1", "2029-03-30"], ["m1", "2028-12-31", DESK[1], 0.02, "new1", "2029-03-30"],
          ["m2", "2028-12-31", DESK[0], 0.02, "new1", "2029-03-28"], ["m3", "2028-12-31", DESK[0], 0.02, "exit", "2029-03-30"],
          ["m4", "2028-12-31", "777", 0.02, "new1", "2029-03-30"]]
    ok(E.after_scan_day(ev, DESK, "2029-03-29", "2029-03-31") == 1, "24.20 filings dated after D behind running purchases")
    # the limit day of 24.19 and the 'no scan' record
    for sc, day in (("2026-12-31", "2027-01-29"), ("2027-04-30", "2027-05-28"), ("2029-02-28", "2029-03-29"),
                    ("2024-02-29", "2024-03-28")):
        ok(LG.next_month_end(sc) == day, "24.19 limit day of the scan %s is %s" % (sc, day))
    ok(LG.in_time("2026-12-31", "2027-01-28T23:59:59Z") and not LG.in_time("2026-12-31", "2027-01-29T00:00:00Z"),
       "24.19 in time before 00:00 UTC of the limit day")
    # a later try that passes: its manifest carries the earlier try's line and the counts of every check
    good = Fake(os.path.join(TMP, "chk_g"))
    w = attempt(E.scan_cmd, "hardtech", S1, good, L, regf, now="2026-10-03T10:00:00Z", first=True)
    ok(w[0] and [t["check"] for t in L.manifest(S1)["earlier_failed_checks"]] == ["b"]
       and set(L.manifest(S1)["checks"]) == set("abcdefg"), "24.21 the scan's manifest carries earlier tries and every check")
    ok(attempt(E.scan_cmd, "hardtech", S2, good, L, regf, now="2026-11-03T10:00:00Z")[0], "scan S2 for the part-2 check")
    short = Fake(os.path.join(TMP, "chk_h"), changes={("2026-10-15", c): None for c in DESK[:7]})
    r2 = failed_check(E.returns_cmd, "hardtech", S2, short, L, now="2026-11-04T00:00:00Z")
    ok(r2 == "part 2" and not L.has(S2, "part2") and L.tries(S2, "part2")[0]["check"] == "part 2",
       "24.21 part 2: under four fifths with an own return in each period: nothing written, one clear line")
    ok(attempt(E.returns_cmd, "hardtech", S2, good, L, now="2026-11-05T00:00:00Z")[0]
       and L.manifest(S2, "part2")["earlier_failed_checks"][0]["check"] == "part 2", "24.21 part 2 tries again at the next run")


def t_reread(regf):
    """round 2: the boundary cases of REREAD_ENGINE_1.0.2 (SHOULD 3-6; its uncaught faults F4, F5, F7, F8, F9, F12,
    F13, F14, F15, F22, S3-returns, S12-tool)"""
    good = Fake(os.path.join(TMP, "rr_g"))
    # F4: half of the last scan rounded up (odd count)
    ok(failed_check(E.build_part1, "hardtech", S1, good, regf, prev={"n_companies": 61}) == "a"
       and failed_check(E.build_part1, "hardtech", S1, good, regf, prev={"n_companies": 60}) is None,
       "24.21 (a) half of the last scan, rounded up: 30 of 61 fail, 30 of 60 pass")
    # F5: entry day equal to the feed day fails (g)
    base = {"a": {"panel read": True, "companies": 30, "last scan made": 30, "at least": 15},
            "b": {"accounts read with a form": 30, "companies": 30}, "c": {"company-facts files read": 30, "companies": 30},
            "d": {"feed output": True}, "e": {"missing": 0, "own volatility": 30, "companies": 30},
            "f": {"judgment counts": False, "store holds": "not given", "read": 0},
            "g": {"scan day": "2029-03-29", "feed day": "2029-03-31", "entry day": "2029-03-31"}}
    ok(failed_check(E.part1_checks, base) == "g", "24.20 / 24.21 (g) the entry day must be AFTER the feed's date")
    # F7, F8: t later than D: the manifest line counts filings dated after D (not on D)
    gk = Fake(os.path.join(TMP, "rr_t"))
    for g in gk._grid:
        if g["ym"] == "2026-10-31":
            g.update(ym="2026-10-30", d="2026-10-30", e="2026-11-02")
        elif g["ym"] == "2026-11-15":
            pass
    gk.write()
    gk.events = [["m1", "2026-06-30", DESK[0], 0.02, "new1", "2026-10-31"],
                 ["m2", "2026-06-30", DESK[1], 0.02, "new1", "2026-10-30"]]
    got = attempt(E.build_part1, "hardtech", "2026-10-30", gk, regf)
    ok(got[0] and got[1][1].get("filings_after_scan_day") == 1 and got[1][1].get("feed_day") == "2026-10-31",
       "24.20 t after D: the manifest counts the filing dated after D, not the one dated on D (%s)" % (
           got[1][1].get("filings_after_scan_day") if got[0] else got[1]))
    # F9: a try line is never overwritten
    L9 = LG.Ledger(os.path.join(TMP, "rr_l9"), "hardtech", PW, salt=SALT)
    L9.write_try(S1, "part1", "b", {"x": 1}, "2026-10-02T10:00:00Z", "77")
    ok(not attempt(L9.write_try, S1, "part1", "c", {"x": 2}, "2026-10-02T10:00:00Z", "77")[0]
       and L9.tries(S1)[0]["check"] == "b", "24.21 a try line of the same second and run is not overwritten")
    # F13: own volatility from six months
    m6 = [{"c": 0.01 * k} for k in range(6)]
    ok(B.volatility(["c", "d"], m6 + [{}] * 6)[0]["c"][2] == "own"
       and B.volatility(["c", "d"], m6[:5] + [{}] * 7)[0]["c"][2] != "own", "24.4 six months of its own make an own volatility")
    # S12: the tool version in its fixed form only
    ok(E.fixed("2.1.353 (Claude Code)", "tool") == "2.1.353 (Claude Code)" and E.fixed("a;b", "tool") == "not in a fixed form"
       and E.fixed("x" * 41, "tool") == "not in a fixed form", "S12 a tool version in its fixed form only")
    # F22, F12, S3-returns, SHOULD 5 on one fresh ledger
    L = LG.Ledger(os.path.join(TMP, "rr_led"), "hardtech", PW, salt=SALT)
    ok(attempt(E.scan_cmd, "hardtech", S1, good, L, regf, now="2026-10-02T10:00:00Z", first=True)[0], "rr: S1 sealed")
    ok(not attempt(E.scan_cmd, "hardtech", S2, good, L, regf, now="2026-11-02T10:00:00Z", first=True)[0]
       and not L.has(S2), "S3 --first on a ledger that holds folders is refused")
    ok(attempt(E.scan_cmd, "hardtech", S2, good, L, regf, now="2026-11-02T10:00:00Z")[0], "rr: S2 sealed")
    nofile = Fake(os.path.join(TMP, "rr_nf"))
    os.remove(nofile.ret_path("2026-10-15"))
    ok(failed_check(E.returns_cmd, "hardtech", S2, nofile, L, now="2026-11-04T00:00:00Z") == "part 2"
       and not L.has(S2, "part2"), "24.21 part 2: a period file of the month not there: the check fails")
    # SHOULD 5: a 'no scan' record for S3, then S4 is not refused by the gap check
    ok(not attempt(E.no_scan_cmd, "hardtech", S3, L, good, now="2026-12-30T23:59:00Z")[0], "24.9 no 'no scan' record in time")
    ok(attempt(E.no_scan_cmd, "hardtech", S3, L, good, now="2026-12-31T00:00:00Z")[0], "24.19 the 'no scan' record after the limit")
    ok(attempt(E.scan_cmd, "hardtech", S4, good, L, regf, now="2027-01-02T10:00:00Z")[0],
       "24.9 / 24.19 after a 'no scan' record the next scan is NOT refused by the gap check")
    # S3-returns: a month without part 2 although a later month has one
    Lr = LG.Ledger(os.path.join(TMP, "rr_ret"), "hardtech", PW, salt=SALT)
    for sc, nw, fi in ((S1, "2026-10-02T10:00:00Z", True), (S2, "2026-11-02T10:00:00Z", False),
                       (S3, "2026-12-02T10:00:00Z", False), (S4, "2027-01-02T10:00:00Z", False)):
        attempt(E.scan_cmd, "hardtech", sc, good, Lr, regf, now=nw, first=fi)
    ok(attempt(E.returns_cmd, "hardtech", S3, good, Lr, now="2027-01-03T00:00:00Z")[0], "rr: part 2 of S3")
    ok(not attempt(E.returns_cmd, "hardtech", S4, good, Lr, now="2027-01-04T00:00:00Z")[0] and not Lr.has(S4, "part2"),
       "S3 returns refused while an earlier month has no part 2 and a later one has")
    # S10 (F14, F15): the clock advances while the scan is computed
    keep = LG.now_utc
    try:
        for seq, want in ((["2026-10-29T23:59:00Z", "2026-10-30T00:00:01Z"], "refused"),
                          (["2026-10-09T23:00:00Z", "2026-10-11T01:00:00Z"], "late")):
            it = {"n": 0}

            def clock(seq=seq, it=it):
                it["n"] += 1
                return seq[0] if it["n"] == 1 else seq[1]
            LG.now_utc = clock
            Lc = LG.Ledger(os.path.join(TMP, "rr_clk_%s" % want), "hardtech", PW, salt=SALT)
            w = attempt(E.scan_cmd, "hardtech", S1, good, Lc, regf, first=True)
            if want == "refused":
                ok(not w[0] and not Lc.has(S1), "S10 the limit passed while the scan was computed: nothing written")
            else:
                ok(w[0] and Lc.manifest(S1)["sealed_late"] is True and Lc.manifest(S1)["sealed_at"] == seq[1],
                   "S10 'sealed late' and the stamp from the time of writing, not of the start")
    finally:
        LG.now_utc = keep


# ================================================================================================= 3. faults
MUTANTS = [
    ('desks/secfacts.py', 'G19 at() window 7 days (round 3)', '    ks = [k for k in I if abs((_d(k) - e).days) <= 6]', '    ks = [k for k in I if abs((_d(k) - e).days) <= 7]'),
    ('desks/secfacts.py', 'H1 qval() window 7 days (round 3)', '    near = [k for k in D if abs((_d(k[1]) - e).days) <= 6]', '    near = [k for k in D if abs((_d(k[1]) - e).days) <= 7]'),
    ('desks/secfacts.py', 'H2 year before within 12 days (round 3)', 'abs((e - _d(c[0])).days - 365) <= 10 else None', 'abs((e - _d(c[0])).days - 365) <= 12 else None'),
    ('desks/engine_cli.py', 'S2 a sealing run without the judge module goes on (round 3)', '            if close:                             # a sealing run', '            if False:                             # a sealing run'),
    ('desks/engine_cli.py', 'S6 code files not compared (round 3)', '    bad += ["file " + f for f, h in sorted((registry.get("code_files") or {}).items())', '    bad += ["file " + f for f, h in sorted(({}).items())'),
    ('desks/engine_cli.py', 'S7 sealing with the test hook (round 3)', '        if (cmd in ("seal", "returns", "restate")) and os.environ.get("SCREENER_FIXTURES"):', '        if False:'),
    ('desks/engine_cli.py', 'S8 dry run with the first-scan minimum (round 3)', '        prev = {"scan": s_last, "n_companies": ledger.manifest(s_last)["counts"]["companies"]} if s_last else None', '        prev = None'),
    ('desks/engine_cli.py', 'SHOULD 6 a missing desk folder passes (round 2)', '        if not os.path.isdir(os.path.join(root, desk_id)) and "--empty-ok" not in argv:', '        if False:'),
    ('desks/engine_cli.py', 'SHOULD 6 the grid error swallowed (round 2)', '                    if "--no-grid" not in argv:', '                    if False:'),
    ('desks/engine_cli.py', 'F7 the manifest never gives the filings after D (round 2)', '"filings_after_scan_day": after_d if fday > scan', '"filings_after_scan_day": None if fday > scan'),
    ('desks/engine_cli.py', 'F4 half of the last scan rounded down (round 2)', '(prev_n + 1) // 2 if prev_n', 'prev_n // 2 if prev_n'),
    ('desks/engine_cli.py', 'F5 entry day equal to the feed day passes (round 2)', 'g["entry day"] <= g["feed day"]', 'g["entry day"] < g["feed day"]'),
    ('desks/engine_cli.py', 'F8 a filing dated on D counted (round 2)', 'e[5] > scan\n', 'e[5] >= scan\n'),
    ('desks/ledger.py', 'F9 a try line overwritten (round 2)', '        if os.path.exists(p):\n            raise LedgerError("refused: the try line exists already")', '        if False:\n            raise LedgerError("refused: the try line exists already")'),
    ('desks/engine_cli.py', 'F12 part 2 files-there test flipped (round 2)', 'if ck2["files there"] < len(yms)', 'if ck2["files there"] > len(yms)'),
    ('desks/book.py', 'F13 own volatility needs 7 months (round 2)', 'VOL_MONTHS, VOL_MIN = 12, 6', 'VOL_MONTHS, VOL_MIN = 12, 7'),
    ('desks/engine_cli.py', 'F14 second time check dropped (round 2)', '    if not LG.in_time(scan, stamp):\n        raise Refused("the time limit passed while', '    if False:\n        raise Refused("the time limit passed while'),
    ('desks/engine_cli.py', 'F15 sealed late from the start time (round 2)', '    lines["sealed_late"] = LG.late(scan, stamp)', '    lines["sealed_late"] = LG.late(scan, t0)'),
    ('desks/engine_cli.py', 'F22 --first accepted on a ledger with folders (round 2)', '        if ledger.scans() and first:', '        if False:'),
    ('desks/engine_cli.py', 'S3 returns ignore the gaps (round 2)', '    if no1 or no2:\n        raise Refused("earlier month-end', '    if False:\n        raise Refused("earlier month-end'),
    ('desks/engine_cli.py', 'S12 tool version in any form (round 2)', '"tool": r"[A-Za-z0-9 ._()+-]{1,40}"', '"tool": r".*"'),
    ("desks/engine_cli.py", "a check moved after the scores are computed", ("    part1_checks(checks)\n", "    comb = C.combine(desk, mc, entries, values, cannot)\n"), ("", "    comb = C.combine(desk, mc, entries, values, cannot)\n    part1_checks(checks)\n")),
    ("desks/engine_cli.py", "four fifths turned into more than none", "FIFTHS = 0.8 ", "FIFTHS = 1e-9 "),
    ("desks/engine_cli.py", "a 'no scan' manifest accepted a day early", "    if LG.in_time(scan, now):", "    if LG.in_time(scan, (__import__(\"datetime\").date.fromisoformat(now[:10]) + __import__(\"datetime\").timedelta(days=1)).isoformat()):"),
    ("desks/engine_cli.py", "gaps not checked before a scan", "        if no1:\n            raise Refused(\"month-end scan days with no folder", "        if False:\n            raise Refused(\"month-end scan days with no folder"),
    ("desks/engine_cli.py", "an empty ledger read as a first scan", "        if not ledger.scans() and not first:", "        if False:"),
    ("desks/engine_cli.py", "a dry run closes the round", "    res = inputs.judge(desk_id, scan, close=not dry)", "    res = inputs.judge(desk_id, scan, close=True)"),
    ("desks/engine_cli.py", "the feed read for the scan day", "    return F.month_end(F.mi(scan))\n\n\nFIXED", "    return scan\n\n\nFIXED"),
    ("desks/engine_cli.py", "outside text passed into the clear manifest", "    return v if isinstance(v, str) and re.fullmatch(FIXED[kind], v) else \"not in a fixed form\"", "    return v"),
    ("desks/engine_cli.py", "restated manifest without the periods", "                 \"restated\": True, \"periods\": [[y, r2.start(y), r2.end(y)] for y in old[\"periods\"]],", "                 \"restated\": True,"),
    ("desks/engine_cli.py", "no-scan on any day", "    if scan not in month_end_scans(inputs.grid()):\n        raise Refused(\"not a month-end scan day of the panel\")\n    if ledger.last_made", "    if False:\n        raise Refused(\"x\")\n    if ledger.last_made"),
    ("desks/ledger.py", "the oldest copy read first", "                                                       reverse=True)] + [rel]", "                                                       reverse=False)] + [rel]"),
    ("desks/ledger.py", "rekey reads the original files", "                obj, src = self.read_with_path(scan_, part_, n[:-len(\".seal\")])   # the newest copy that opens", "                obj, src = self.open_bytes(open(os.path.join(dp, n), \"rb\").read()), os.path.join(rel, n)"),
    ("desks/engine_cli.py", "accounts cut at the panel's entry day", "    forms, n_acc = FG.measures(rows, scan, inputs.facts)", "    forms, n_acc = FG.measures(rows, panel.get(\"e\") or scan, inputs.facts)"),
    ("desks/book.py", "the odd company to the smaller half", "    h = (len(o) + 1) // 2", "    h = len(o) // 2"),
    ("desks/ledger.py", "a path that went away treated as unchanged", "    return sorted(p for p, h in before.items() if now.get(p) != h)", "    return sorted(p for p, h in before.items() if now.get(p, h) != h)"),
    ("desks/combine.py", "ties at the lowest rank", "        r = (i + 1 + j + 1) / 2.0", "        r = i + 1.0"),
    ("desks/combine.py", "sample standard deviation", "    var = sum((score[c] - mu) ** 2 for c in cs) / n", "    var = sum((score[c] - mu) ** 2 for c in cs) / (n - 1)"),
    ("desks/combine.py", "no cut at 3", "CUT = 3.0", "CUT = 30.0"),
    ("desks/combine.py", "counts ranked among buyers only", "    return _x_from([(values.get(c) or 0, c) for c in desk], desk)", "    return _x_from([(values[c], c) for c in desk if values.get(c)], desk)"),
    ("desks/combine.py", "an empty family passes its weight on", "        if f != \"F\" and not computable.get(f) and w.get(f):", "        if f != \"F\" and w.get(f) and f == \"P\":"),
    ("desks/combine.py", "tie rule: smaller company first", "    return sorted(desk, key=lambda c: (-score[c], -(mc.get(c) or 0), _key(c)))", "    return sorted(desk, key=lambda c: (-score[c], (mc.get(c) or 0), _key(c)))"),
    ("desks/combine.py", "direction ignored", "        if e.get(\"direction\", 1) < 0:", "        if False:"),
    ("desks/figures.py", "F1 needs every form", "AT_LEAST = {\"F1\": 2,", "AT_LEAST = {\"F1\": 4,"),
    ("desks/figures.py", "low-is-good sign not turned", "    return {c: (v * sign if v else 0.0) for c, v in x.items()}", "    return {c: (v if v else 0.0) for c, v in x.items()}"),
    ("desks/drivers.py", "filed on the scan day counts", "                        and (e.get(\"filed\") or \"9999\") < scan]", "                        and (e.get(\"filed\") or \"9999\") <= scan]"),
    ("desks/secfacts.py", "first filed counts", "        if cur is None or (e.get(\"filed\") or \"\") > (cur.get(\"filed\") or \"\"):\n            best[k] = e\n    out = Line()", "        if cur is None:\n            best[k] = e\n    out = Line()"),
    ("desks/drivers.py", "S2 non-current part required", "    return a + (b or 0.0)", "    return None if b is None else a + b"),
    ("desks/drivers.py", "90% read rule dropped", "        if n_desk == 0 or n_read < READ_SHARE * n_desk:", "        if n_desk == 0:"),
    ("desks/drivers.py", "sales line apart from the pack's (merge)", "        line, D, rows = SF.sales_table(sub, cd)",
     "        line, D, rows = SF.sales_table(sub, cd)\n        D = durations(flat(raw, scan), *line) if line else D"),
    ("desks/secfacts.py", "equally near: the earlier date (round 2)", "    return max(keys, key=lambda k: (-near_of(k), F.get(k, \"\"), k))",
     "    return max(keys, key=lambda k: (-near_of(k), [-ord(x) for x in str(k)]))"),
    ("desks/secfacts.py", "three-month: the first found, not the nearest (round 2)",
     "        return D[_best(three, D, lambda k: abs((_d(k[1]) - e).days))]", "        return D[three[0]]"),
    ("desks/secfacts.py", "another sales tag read (round 2)", "    D = durations(sub, fy.tax, fy.tag)\n",
     "    D = max((durations(sub, t, g) for t, g in cd._tags(\"revenue\")), key=lambda x: max([k[1] for k in x] or [\"\"]))\n"),
    ("desks/engine_cli.py", "feed status not read (merge)",
     "            if (st.get(\"info\") or {}).get(\"scan\") == fscan and not st.get(\"complete\"):", "            if False:"),
    ("desks/engine_cli.py", "feed day inside the files not compared (merge)",
     "        if man.get(\"scan\") != fscan or sig.get(\"scan\") != fscan", "        if False"),
    ("desks/engine_cli.py", "events of another run read (merge)",
     "        if man.get(\"files\", {}).get(\"events.json.gz\") != sha_file(p):", "        if False:"),
    ("desks/members.py", "desk order: equal values, higher number first (round 2)",
     "out.sort(key=lambda r: (-r[\"mc\"], int(r[\"cik\"])))", "out.sort(key=lambda r: (-r[\"mc\"], -int(r[\"cik\"])))"),
    ("desks/drivers.py", "200 days ignored", "    qs = [en for en in Q if 0 <= (sd - _d(en)).days <= IN_DAYS]", "    qs = [en for en in Q if 0 <= (sd - _d(en)).days]"),
    ("desks/book.py", "size thirds in place of groups of 8", "        g = i // GROUP + 1\n        if full and rest and rest <= 3 and g > full:\n            g = full\n        out[c] = g", "        out[c] = 3 * i // n + 1"),
    ("desks/book.py", "16 hex digits read in another order", "    return int(hashlib.sha256(t.encode(\"ascii\")).hexdigest()[:16], 16)", "    return int.from_bytes(hashlib.sha256(t.encode(\"ascii\")).digest()[:8], \"little\")"),
    ("desks/book.py", "k with leading zeros", "    t = \"desk-random-book|%s|%d|%d\" % (desk_id, k, c)", "    t = \"desk-random-book|%s|%04d|%d\" % (desk_id, k, c)"),
    ("desks/book.py", "SEC number with leading zeros", "    t = \"desk-random-book|%s|%d|%d\" % (desk_id, k, c)", "    t = \"desk-random-book|%s|%d|%010d\" % (desk_id, k, c)"),
    ("desks/book.py", "a second draw of the random books", "        s = deal(groups, score, desk_id, k)", "        s = deal(groups, score, desk_id, k + K * bool(prev))"),
    ("desks/book.py", "a fresh deal at every scan", "        who = sorted(cs, key=lambda c: (-rnum(desk_id, k, c), _k(c)))", "        who = sorted(cs, key=lambda c: (-rnum(desk_id, k * 7 + int(sum(score.values()) * 1000) % 7, c), _k(c)))"),
    ("desks/book.py", "zero in place of the fill", "            f = sum(oth) / len(oth) if oth else alld", "            f = 0.0"),
    ("desks/book.py", "-30% stand-in sealed as a return", "    return bool(entry) and entry[0] is not None and entry[1] != \"haircut\"", "    return bool(entry) and entry[0] is not None"),
    ("desks/book.py", "keep rule at N", "    keep = sorted((c for c in prev if c in rank and rank[c] <= 2 * N), key=lambda c: rank[c])[:N]", "    keep = sorted((c for c in prev if c in rank and rank[c] <= N), key=lambda c: rank[c])[:N]"),
    ("desks/book.py", "no cap", "        over = [c for c in w if c not in fixed and w[c] > cap + 1e-15]", "        over = []"),
    ("desks/book.py", "weights not written with 10 digits", "    return {c: float(\"%.*f\" % (DIGITS, v)) for c, v in w.items()}", "    return dict(w)"),
    ("desks/book.py", "volatility divisor n", "            own[c] = (sum((r - mu) ** 2 for r in rs) / (len(rs) - 1)) ** 0.5", "            own[c] = (sum((r - mu) ** 2 for r in rs) / len(rs)) ** 0.5"),
    ("desks/book.py", "no floor", "            out[c] = [own[c], n[c], \"own\"] if own[c] >= med / 2.0 else [med / 2.0, n[c], \"floor\"]", "            out[c] = [own[c], n[c], \"own\"]"),
    ("desks/book.py", "size-matched line over the list's own companies", "    gm = {g: sum(R[c] for c in cs) / len(cs) for g, cs in by.items()}", "    gm = {g: sum(R[c] for c in cs if c in w) / max(1, sum(1 for c in cs if c in w)) for g, cs in by.items()}"),
    ("desks/book.py", "a first set trades nothing", "        return sum(w.values())\n    return sum(abs(", "        return 0.0\n    return sum(abs("),
    ("desks/ledger.py", "a part written twice", ("        if os.path.exists(d):\n            raise LedgerError(\"refused: %s exists already in the ledger\" % os.path.relpath(d, self.root))", "        os.makedirs(d)\n"), ("        if False:\n            pass", "        os.makedirs(d, exist_ok=True)\n")),
    ("desks/ledger.py", "a changed file not found", "            elif sha_file(p) != h:", "            elif False:"),
    ("desks/ledger.py", "no hash chain", "        man = {\"seq\": seq + 1, \"prev\": prev, \"desk\": self.desk, \"part\": rel_dir,", "        man = {\"seq\": seq + 1, \"prev\": None, \"desk\": self.desk, \"part\": rel_dir,"),
    ("desks/ledger.py", "sealed late after 11 days", "LATE_DAYS = 10", "LATE_DAYS = 11"),
    ("desks/ledger.py", "rekey overwrites", "        rel_root = \"rekey-%s\" % day", "        rel_root = \".\""),
    ("desks/engine_cli.py", "the month that ends at the scan used for volatility", "    me = [s for s in month_end_scans(grid) if s < scan][-(B.VOL_MONTHS + 1):]", "    me = [s for s in month_end_scans(grid) if s <= scan][-(B.VOL_MONTHS + 1):]"),
    ("desks/engine_cli.py", "a return that ended after the scan day read by part 1", "    rr = Returns(inputs, limit=scan)\n    me = [s for s in month_end_scans(grid) if s < scan]", "    rr = Returns(inputs, limit=None)\n    me = [s for s in month_end_scans(grid) if s <= scan]"),
    ("desks/engine_cli.py", "part 2 written before part 1", "    if not ledger.has(s_end):\n        raise Refused(\"part 1 of %s is not in the ledger: part 1 comes first (24.7)\" % s_end)", "    pass"),
    ("desks/engine_cli.py", "random weights computed again, not read from the text", "    prev_r = B.parse_text(prev[\"random\"]) if prev and prev.get(\"random\") else None", "    prev_r = None"),
    ("desks/engine_cli.py", "random book returns from recomputed weights", "    rand = [B.plain_return(w, R) for w in B.parse_text(rtext)]", "    rand = [B.plain_return({c: round(v, 4) for c, v in w.items()}, R) for w in B.parse_text(rtext)]"),
    ("desks/engine_cli.py", "a scan not made counts a trade", "    sealed, counts = month_part(desk, groups, pers, lists, rtext, lists.get(\"traded\") if made else None,", "    sealed, counts = month_part(desk, groups, pers, lists, rtext, lists.get(\"traded\"),"),
    ("desks/engine_cli.py", "the next scan starts from the scan not made", "    s = ledger.last_made(scan)\n    if s is None:\n        return None\n    return {\"scan\": s,", "    s = ledger.scans()[-1] if ledger.scans() else None\n    if s is None or not ledger.made(s):\n        return None\n    return {\"scan\": s,"),
    ("desks/engine_cli.py", "frozen texts not required", "    elif not j_frozen:", "    elif False:"),
    ("desks/engine_cli.py", "(f) read over the judge's seat only (merge)", "    for _seat in SEATS.values():",
     "    for _seat in [SEATS[\"judge\"]]:"),
    ("desks/engine_cli.py", "(f) no count of the store passes (merge)",
     "(not isinstance(f[\"store holds\"], int) or f[\"read\"] < f[\"store holds\"])",
     "(isinstance(f[\"store holds\"], int) and f[\"read\"] < f[\"store holds\"])"),
    ("desks/engine_cli.py", "a sealing run reads without the store (merge)",
     "        if not root or not os.path.isdir(root):\n            raise Refused(\"the judge's store",
     "        if False:\n            raise Refused(\"the judge's store"),
    ("desks/engine_cli.py", "frozen by the registry alone (merge)", "    return J.frozen(registry, CHANGES)",
     "    return bool(registry.get(\"frozen_texts\")), \"\""),
    ("desks/engine_cli.py", "22.16 name-shadow scores without a full pack", "            if sid in J_FULL_ONLY and c not in full:", "            if False:"),
    ("desks/engine_cli.py", "22.15 halves not tested", "        if h and len(have & set(h)) < 0.5 * len(h):", "        if False:"),
    ("desks/engine_cli.py", "24.6 definition dates ignored", "        if e.get(\"defined\", \"9999\") >= scan:", "        if False:"),
    ("desks/engine_cli.py", "time limit not checked", ("        if not LG.in_time(scan, t0):", "    if not LG.in_time(scan, stamp):"), ("        if False:", "    if False:")),
    ("desks/engine_cli.py", "a filled period not restated", "                elif cur is not None and B.is_own(now_e):\n                    per[c] = [now_e[0], now_e[1]]\n                    changed = True", "                elif cur is not None and B.is_own(now_e):\n                    per[c] = [now_e[0], now_e[1]]"),
    ("desks/engine_cli.py", "a company number in the clear manifest", "\"empty\": empty, \"spread\"", "\"empty\": empty + desk[:1], \"spread\""),
]


def run_mutants():
    by_file = {}
    caught_all = 0
    only = os.environ.get("DESK_ENGINE_ONLY")              # a part of a fault's name: run only those (while building)
    for rel, what, a, b in MUTANTS:
        if only and only not in what:
            continue
        src = open(os.path.join(ROOT, rel)).read()
        aa, bb = (a, b) if isinstance(a, tuple) else ((a,), (b,))
        found = all(src.count(x) == 1 for x in aa)
        ok(found, "fault anchor found once: %s (%s)" % (what, rel))
        if not found:
            continue
        mut = src
        for x, y in zip(aa, bb):
            mut = mut.replace(x, y)
        pkg = tempfile.mkdtemp(prefix="desk_mut_")
        shutil.copytree(os.path.join(ROOT, "desks"), os.path.join(pkg, "desks"))
        for d in ("tools", "docs", "screens", "qs", "triage"):        # the rest of the tree, unchanged
            os.symlink(os.path.join(ROOT, d), os.path.join(pkg, d))
        with open(os.path.join(pkg, rel), "w") as f:
            f.write(mut)
        env = dict(os.environ, DESK_ENGINE_PKG=pkg, DESK_ENGINE_NO_MUTANTS="1")
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, capture_output=True, text=True)
        caught = r.returncode == 1 and "CRASH" not in r.stdout
        shutil.rmtree(pkg, ignore_errors=True)
        by_file.setdefault(rel, [0, 0])
        by_file[rel][0] += caught
        by_file[rel][1] += 1
        caught_all += caught
        if not caught:
            print("   NOT CAUGHT (%s): %s  [exit %s]" % (rel, what, r.returncode))
    for rel, (c, n) in sorted(by_file.items()):
        ok(c == n, "planted faults of %s caught: %d of %d" % (rel, c, n))
        print("  planted faults %s: %d of %d caught" % (rel, c, n))
    return caught_all


def main():
    if "--pin" in sys.argv:
        es = E.load_registry()["entries"]
        print(len(es), hashlib.sha256(jd(es).encode()).hexdigest())
        return 0
    try:
        for t in (t_combine, t_figures, t_drivers, t_feed_reader, t_book, t_ledger, t_registry, t_accounts, t_cli_and_workflow,
                  t_end_to_end):
            t()
    except Exception as ex:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        print("CRASH %s" % type(ex).__name__)
        return 3
    print("1-2. checks so far: %d, failed %d (%.0f s)" % (NCHECK[0], len(FAILED), time.time() - T0))
    if not os.environ.get("DESK_ENGINE_NO_MUTANTS") and not FAILED:
        n = run_mutants()
        print("3. planted faults caught: %d of %d" % (n, len(MUTANTS)))
    shutil.rmtree(TMP, ignore_errors=True)
    print("checks: %d (%.0f s)" % (NCHECK[0], time.time() - T0))
    if FAILED:
        print("FAILED %d" % len(FAILED))
        return 1
    print("DESK ENGINE SMOKE OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
