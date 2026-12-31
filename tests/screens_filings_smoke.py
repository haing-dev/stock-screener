"""Smoke test of the 13F comparison (screens/filings.py; V04_REGISTRATION A22 item 7). Invented filings, companies and
returns only; a fake network. No real request.

  python3 tests/screens_filings_smoke.py              run the checks
  python3 tests/screens_filings_smoke.py --mutants    run them against planted one-line faults of screens/filings.py
"""
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["Y10"] = "0.02"
os.environ.pop("OPENFIGI_API_KEY", None)

import screens                                   # noqa: E402,F401
from screens import run as R                     # noqa: E402

if os.environ.get("FILINGS_UNDER_TEST"):
    _spec = importlib.util.spec_from_file_location("screens.filings", os.environ["FILINGS_UNDER_TEST"])
    FL = importlib.util.module_from_spec(_spec)
    sys.modules["screens.filings"] = FL
    _spec.loader.exec_module(FL)
else:
    from screens import filings as FL            # noqa: E402

N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        raise AssertionError(what)


# ---------------------------------------------------------------------------------- 1. parsing
NS = 'xmlns="http://www.sec.gov/edgar/document/thirteenf/informationtable"'


def table(rows):
    body = "".join(
        "<infoTable><nameOfIssuer>%s</nameOfIssuer><cusip>%s</cusip><value>%s</value><shrsOrPrnAmt><sshPrnamt>%s</sshPrnamt>"
        "<sshPrnamtType>%s</sshPrnamtType></shrsOrPrnAmt>%s</infoTable>" % (
            n, c, v, s, t, ("<putCall>%s</putCall>" % pc) if pc else "") for n, c, v, s, t, pc in rows)
    return ('<?xml version="1.0"?><informationTable %s>%s</informationTable>' % (NS, body)).encode()


def cover(period, amend=""):
    m, d, y = period[5:7], period[8:10], period[:4]
    am = ("<amendmentInfo><isAmendment>true</isAmendment><amendmentType>%s</amendmentType></amendmentInfo>" % amend) if amend else ""
    return ('<?xml version="1.0"?><edgarSubmission xmlns="http://www.sec.gov/edgar/thirteenffiler"><formData><coverPage>'
            "<reportCalendarOrQuarter>%s-%s-%s</reportCalendarOrQuarter>%s<reportType>13F HOLDINGS REPORT</reportType>"
            "</coverPage></formData></edgarSubmission>" % (m, d, y, am)).encode()


t = FL.parse_table(table([("Alpha Inc", "000000AA1", "1,000", "100", "SH", ""), ("Alpha Inc", "000000AA1", "50", "5", "SH", "Call")]))
ok(t == [["000000AA1", "Alpha Inc", 1000.0, 100.0, "SH", ""], ["000000AA1", "Alpha Inc", 50.0, 5.0, "SH", "Call"]], t)
ok(FL.parse_table(b"<other/>") is None, "no table")
cv = FL.parse_cover(cover("2025-06-30", "NEW HOLDINGS"))
ok(cv == {"period": "2025-06-30", "rtype": "13F HOLDINGS REPORT", "amend": "NEW HOLDINGS"}, cv)
ok(FL.parse_cover(cover("2025-06-30"))["amend"] == "", "original")
print("parsing: OK")

# ---------------------------------------------------------------------------------- 2. books and changes
rows_old = [["A1", "Alpha", 100.0, 10.0, "SH", ""], ["B1", "Beta", 50.0, 5.0, "SH", "Put"], ["C1", "Gamma", 30.0, 3.0, "PRN", ""]]
sr = FL.share_rows(rows_old, "2022-11-14")
ok(sr == [("A1", "Alpha", 100000.0, 10.0)], "options and principal rows out; thousands before 2023-01-03: %s" % sr)
ok(FL.share_rows(rows_old, "2023-01-03")[0][2] == 100.0, "dollars from 2023-01-03")
fil = [
    {"accn": "1", "form": "13F-HR", "filed": "2025-05-10", "period": "2025-03-31", "rtype": "13F HOLDINGS REPORT", "amend": "",
     "rows": [["A1", "Alpha", 900.0, 90.0, "SH", ""], ["X1", "Old", 100.0, 10.0, "SH", ""]]},
    {"accn": "2", "form": "13F-HR", "filed": "2025-05-20", "period": "2025-03-31", "rtype": "13F HOLDINGS REPORT", "amend": "",
     "rows": [["Z9", "Second original", 1.0, 1.0, "SH", ""]]},                           # a later original: not used
    {"accn": "3", "form": "13F-HR/A", "filed": "2025-06-01", "period": "2025-03-31", "rtype": "13F HOLDINGS REPORT",
     "amend": "NEW HOLDINGS", "rows": [["N1", "Added late", 50.0, 5.0, "SH", ""]]},
    {"accn": "4", "form": "13F-HR", "filed": "2025-08-10", "period": "2025-06-30", "rtype": "13F HOLDINGS REPORT", "amend": "",
     "rows": [["Q1", "Wrong", 1.0, 1.0, "SH", ""]]},
    {"accn": "5", "form": "13F-HR/A", "filed": "2025-08-20", "period": "2025-06-30", "rtype": "13F HOLDINGS REPORT",
     "amend": "RESTATEMENT", "rows": [["A1", "Alpha", 500.0, 50.0, "SH", ""]]},
    {"accn": "6", "form": "13F-HR", "filed": "2025-11-10", "period": "2025-09-30", "rtype": "13F NOTICE", "amend": "", "rows": []},
    {"accn": "7", "form": "13F-HR/A", "filed": "2025-11-12", "period": "2025-12-31", "rtype": "13F HOLDINGS REPORT",
     "amend": "RESTATEMENT", "rows": [["A1", "Alpha", 1.0, 1.0, "SH", ""]]},              # amendment without original
]
fil += [
    {"accn": "8", "form": "13F-HR", "filed": "2025-05-11", "period": "2025-03-15", "rtype": "13F HOLDINGS REPORT", "amend": "", "rows": []},
    {"accn": "9", "form": "13F-HR", "filed": "2025-05-12", "period": "", "rtype": "13F HOLDINGS REPORT", "amend": "", "rows": []},
    {"accn": "10", "form": "13F-HR/A", "filed": "2025-06-02", "period": "2025-03-31", "rtype": "13F HOLDINGS REPORT", "amend": "",
     "rows": [["U1", "Untyped", 1.0, 1.0, "SH", ""]]},                                       # amendment without a type: out
    {"accn": "11", "form": "13F-HR/A", "filed": "2025-11-20", "period": "2025-09-30", "rtype": "13F HOLDINGS REPORT",
     "amend": "RESTATEMENT", "rows": [["R1", "After notice", 70.0, 7.0, "SH", ""]]},          # restatement after a notice
    {"accn": "12", "form": "13F-HR/A", "filed": "2026-02-20", "period": "2026-03-31", "rtype": "13F HOLDINGS REPORT",
     "amend": "NEW HOLDINGS", "rows": [["W1", "Alone", 1.0, 1.0, "SH", ""]]},                 # new holdings without original
    {"accn": "13", "form": "13F-HR", "filed": "2026-08-14", "period": "2026-06-30", "rtype": "13F COMBINATION REPORT",
     "amend": "", "rows": [["K1", "Combo", 10.0, 1.0, "SH", ""]]}]
cnt = {}
bk = FL.books(fil, cnt)
ok(sorted(bk) == ["2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31", "2026-06-30"], sorted(bk))
ok(cnt == {"second_original": 1, "notice": 1, "odd_period": 2, "amend_untyped": 1, "restatement_as_book": 2,
           "new_holdings_alone": 1, "combination": 1}, cnt)
ok(bk["2025-09-30"]["kind"] == "restatement" and bk["2026-06-30"]["kind"] == "combination", "kinds")
ok(bk["2025-03-31"]["last_amended"] == "2025-06-01" and bk["2025-06-30"]["last_amended"] == "2025-08-20", "last amended")
# as known on a day: only the amendments filed by then
ok([r[0] for r in FL.book_asof(bk["2025-03-31"], "2025-05-31")["rows"]] == ["A1", "X1"], "no look-ahead through a later amendment")
ok([r[0] for r in FL.book_asof(bk["2025-03-31"], "2025-06-01")["rows"]] == ["A1", "X1", "N1"], "amendment of that day counts")
ok([r[0] for r in FL.book_asof(bk["2025-06-30"], "2025-08-19")["rows"]] == ["Q1"], "restatement not yet known")
ok(FL.is_qend("2025-12-31") and not FL.is_qend("2025-12-30") and not FL.is_qend(""), "quarter-ends")
ok(FL.is_split(2.0) and FL.is_split(0.5 * 1.019) and FL.is_split(10.15) and FL.is_split(1 / 20.0) and not FL.is_split(1.5)
   and not FL.is_split(2.05) and not FL.is_split(None) and FL.is_split(3 * 0.981), "splits within 2%")
ok([r[0] for r in bk["2025-03-31"]["rows"]] == ["A1", "X1", "N1"] and bk["2025-03-31"]["filed"] == "2025-05-10"
   and bk["2025-03-31"]["amended"] == 1, "first original + new holdings")
ok([r[0] for r in bk["2025-06-30"]["rows"]] == ["A1"] and bk["2025-06-30"]["filed"] == "2025-08-10", "restatement replaces")
cmap = {"A1": "11", "A2": "11", "B1": "22", "D1": "44", "E1": "55"}
prev = FL.holdings({"rows": [("A1", "Alpha", 600.0, 60.0), ("B1", "Beta", 200.0, 20.0), ("C1", "Gamma", 100.0, 10.0),
                             ("E1", "Eps", 100.0, 100.0)]}, cmap)
cur = FL.holdings({"rows": [("A2", "Alpha new code", 400.0, 40.0), ("A1", "Alpha", 300.0, 30.0), ("B1", "Beta", 238.0, 23.8),
                            ("D1", "Delta", 50.0, 5.0), ("F1", "Phi", 9.99, 1.0), ("E1", "Eps", 2.01, 100.0 * 1.2)]}, cmap)
tot = 400 + 300 + 238 + 50 + 9.99 + 2.01
ok(set(cur) == {"11", "22", "44", "cusip:F1", "55"} and cur["11"]["shares"] == 70.0 and cur["11"]["cusips"] == ["A2", "A1"],
   "positions added up by company")
ok(abs(cur["44"]["w"] - 50 / tot) < 1e-12 and cur["cusip:F1"]["c"] is None, "weights; outside")
ch = FL.changes(prev, cur)
ok(sorted(k for k, _h, _r in ch["new"]) == ["44", "cusip:F1"], "a changed CUSIP of the same company is not new: %s" % ch["new"])
ok([k for k, _h, _r in ch["added"]] == ["55"] and [k for k, _h, _r in ch["cut"]] == [] and
   [k for k, _h, _r in ch["sold"]] == ["cusip:C1"], (ch["added"], ch["cut"], ch["sold"]))   # B: +19%, A: +16.7% = neither
cur2 = dict(cur)
cur2["22"] = dict(cur["22"], shares=24.0)                         # +20%: added
cur2["11"] = dict(cur["11"], shares=59.0)                         # down: cut
ch2 = FL.changes(prev, cur2)
ok([k for k, _h in FL.purchases(prev, cur2)] == ["44"], "an addition is not a purchase")
ok(sorted(k for k, _h, _r in ch2["added"]) == ["22", "55"] and [k for k, _h, _r in ch2["cut"]] == ["11"], "added at 20%, cut")
pu = FL.purchases(prev, cur)
ok([k for k, _h in pu] == ["44"], "1%% rule: Phi at %.4f%% is not a purchase" % (100 * cur["cusip:F1"]["w"]))
ok([FL.prev_period(p_) for p_ in ("2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31")] ==
   ["2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30"], "periods, day by day")
_neg = FL.holdings({"rows": [("A1", "Alpha", 1500.0, 10.0), ("B1", "Beta", -500.0, 5.0)]}, cmap)
ok(abs(_neg["11"]["w"] - 1.5) < 1e-12, "weights against the book's value as filed (a negative row counts)")
ok(FL.qscan("2025-06-30", ["2025-03-31", "2025-06-27"]) == "2025-06-27" and FL.qscan("2024-12-31", ["2025-03-31"]) is None, "qscan")
print("books, amendments, unit, options, positions by company, changes, the 1% rule: OK")

# ---------------------------------------------------------------------------------- 3. one screen's block
SCANS = ["2025-03-31", "2025-04-15", "2025-04-30", "2025-05-15", "2025-05-30", "2025-06-30", "2025-07-15", "2025-08-15",
         "2025-08-29", "2025-09-30", "2025-10-15"]
RET = {s: {"11": [0.01], "44": [0.02], "66": [0.03]} for s in SCANS}
RET["2025-10-15"] = {}
period = lambda s: RET.get(s, {})                                        # noqa: E731
# marks: [house, failed rules, rank]; 44 fails at 2025-06-30 but passes at 2025-03-31 (the scan BEFORE its quarter)
MARKS = {"2025-03-31": {"11": [0, [], 1], "44": [0, [], 2], "66": [0, [], 3], "77": [1, ["r1"], None]},
         "2025-06-30": {"11": [0, [], 1], "44": [0, [], 2], "66": [0, ["r1"], None], "77": [1, ["r1"], None]}}
BK = {"2024-12-31": {"filed": "2025-02-14", "accn": "a", "amended": 0, "rows": [("A1", "Alpha", 1000.0, 10.0)]},
      "2025-03-31": {"filed": "2025-05-10", "accn": "b", "amended": 0,
                     "rows": [("A1", "Alpha", 900.0, 10.0), ("D1", "Delta", 100.0, 5.0), ("G1", "Gm", 50.0, 1.0)]},
      "2025-06-30": {"filed": "2025-08-14", "accn": "c", "amended": 1,
                     "rows": [("A1", "Alpha", 800.0, 10.0), ("D1", "Delta", 100.0, 5.0), ("H1", "Eta", 100.0, 2.0),
                              ("Z1", "Outside Co", 20.0, 2.0)]}}
CM = {"A1": "11", "D1": "44", "H1": "66", "G1": "77"}
INFO = {"11": {"t": "AAA", "n": "Alpha Inc", "sector": "Industrials"}, "44": {"t": "DDD", "n": "Delta Inc", "sector": "Energy"},
        "66": {"t": "HHH", "n": "Eta Inc", "sector": "Energy"}, "77": {"t": "GGG", "n": "Gm Bank", "sector": "Financials"}}
OUT = {"top_n": 5, "held": 1, "companies": [{"c": "11", "rank": 1}, {"c": "66", "rank": 2}, {"c": "99", "rank": None}],
       "replay": {"quarters": [{"from": "2025-03-31", "to": "2025-06-30", "through": "2025-06-30", "n": 1, "picks": 0.05, "live": False},
                               {"from": "2025-06-30", "to": None, "through": "2025-10-15", "n": 1, "picks": 0.04, "live": True}]}}
INV = {"investor": "Invented Investor", "firm_wide": True}
blk = FL.screen_block(INV, [{"name": "Invented Filer"}], BK, CM, MARKS, OUT, SCANS, period, INFO, lambda cu: "T" + cu)
ok(set(blk) == {"investor", "filers", "latest", "book", "holdings", "changes", "purchases", "catch", "held_today", "lists",
                "limits", "coverage", "dropped"}, set(blk))
ok(blk["latest"] == {"period": "2025-06-30", "filed": "2025-08-14", "amendments": 1, "last_amended": None, "kind": "holdings",
                     "scan": "2025-06-30"}, blk["latest"])
ok(blk["coverage"] == {"partial": False} and blk["dropped"] == {}, blk["coverage"])
HD = blk["holdings"]
ok(HD["period"] == "2025-06-30" and HD["scan"] == "2025-06-30" and HD["positions"] == 4 and [r["c"] for r in HD["rows"]] == ["11", "44", "66", None],
   [r["c"] for r in HD["rows"]])
ok(abs(HD["weight_sum"] - 1.0) < 1e-4 and HD["rows"][0]["shares"] == 10 and HD["rows"][0]["pass"] == 1 and HD["rows"][2]["fails"] == ["r1"]
   and "shares_change" not in HD["rows"][0], HD["rows"][:3])                      # marked at the scan of the filing's own period
ok(blk["book"]["positions"] == 4 and blk["book"]["value"] == 1020 and abs(blk["book"]["matched_share"] - 1000 / 1020) < 1e-4, blk["book"])
ok(FL.LIMIT_FIRM in blk["limits"] and FL.LIMIT_BIG not in blk["limits"] and FL.LIMIT_SPLIT in blk["limits"] and len(blk["limits"]) == 5, "limits")
ch = blk["changes"]
ok(ch["period"] == "2025-06-30" and ch["against"] == "2025-03-31" and ch["scan"] == "2025-03-31", ch)
ok([r["c"] for r in ch["new"]] == ["66", None] and [r["c"] for r in ch["sold"]] == ["77"] and ch["added"] == [] and ch["cut"] == [], ch)
n66 = ch["new"][0]
ok(set(n66) == {"c", "t", "n", "sector", "weight", "shares_change", "inside", "pass", "fails"}, set(n66))
ok(n66["t"] == "HHH" and n66["n"] == "Eta Inc" and n66["pass"] == 1 and n66["fails"] == [] and abs(n66["weight"] - 100 / 1020) < 1e-5,
   "marked at the scan of the period before: %s" % n66)
ok(ch["new"][1]["t"] == "TZ1" and ch["new"][1]["n"] == "Outside Co" and ch["new"][1]["pass"] is None, ch["new"][1])
ok(ch["sold"][0]["inside"] is False and ch["sold"][0]["pass"] is None, "a house company is outside the stock set")
P = blk["purchases"]
ok([(r["q"], r["c"]) for r in P] == [("2025-06-30", "66"), ("2025-06-30", None)], P)
ok(P[0]["scan"] == "2025-03-31" and P[0]["filed"] == "2025-08-14" and P[0]["pass"] == 1, P[0])
C = blk["catch"]
ok(C == {"quarters": ["2025-06-30"], "purchases": 2, "inside": 1, "passed": 1, "outside": 1, "no_scan": 2, "min": 20,
         "rate": None, "chance": None, "why_none": "fewer than 20 purchases inside the stock set"}, C)
ok(blk["held_today"] == {"11": round(800 / 1020, 5), "66": round(100 / 1020, 5)}, blk["held_today"])
L = blk["lists"]
ok(L["S"] == [{"from": "2025-03-31", "to": "2025-06-30", "through": "2025-06-30", "n": 1, "ret": 0.05, "live": False, "members": ["11"]},
              {"from": "2025-06-30", "to": None, "through": "2025-10-15", "n": 1, "ret": 0.04, "live": True, "members": ["11"]}], L["S"])
ok([o["live"] for o in L["O"]] == [False, True] and [b_["live"] for b_ in L["B"]] == [False, False], "replay and live apart")
ok([(o["from"], o["filing"], o["members"], o["through"]) for o in L["O"]] ==
   [("2025-03-31", "2024-12-31", ["11"], "2025-06-30"), ("2025-06-30", "2025-03-31", ["11"], "2025-10-15")], L["O"])
ok(abs(L["O"][0]["ret"] - (1.01 ** 5 - 1)) < 1e-4 and abs(L["O"][1]["ret"] - (1.01 ** 5 - 1)) < 1e-4, L["O"])
B = L["B"]
ok([(b["filing"], b["filed"], b["from"], b["to"], b["through"], b["members"]) for b in B] ==
   [("2025-03-31", "2025-05-10", "2025-05-15", "2025-08-15", "2025-08-15", ["44"]),
    ("2025-06-30", "2025-08-14", "2025-08-15", None, "2025-10-15", ["66"])], B)
ok(abs(B[0]["ret"] - (1.02 ** 4 - 1)) < 1e-4 and abs(B[1]["ret"] - (1.03 ** 3 - 1)) < 1e-4, B)
# twenty purchases or more: the rate and the chance line
MK2 = {"2025-03-31": {str(100 + i): [0, [] if i % 4 == 0 else ["r1"], None] for i in range(40)}}
MK2["2025-03-31"].update({str(900 + i): [1, [], None] for i in range(10)})          # outside the stock set: not in the chance
BK2 = {"2025-03-31": {"filed": "2025-05-10", "accn": "x", "amended": 0, "rows": [("P0", "Base", 100.0, 1.0)]},
       "2025-06-30": {"filed": "2025-08-14", "accn": "y", "amended": 0,
                      "rows": [("P0", "Base", 100.0, 1.0)] + [("Q%d" % i, "N%d" % i, 10.0, 1.0) for i in range(24)]}}
CM2 = {"Q%d" % i: str(100 + i) for i in range(24)}
b2 = FL.screen_block(INV, [], BK2, CM2, MK2, {}, SCANS, period, {}, lambda cu: "")
ok(b2["catch"]["inside"] == 24 and b2["catch"]["passed"] == 6 and b2["catch"]["rate"] == 0.25 and b2["catch"]["chance"] == 0.25,
   b2["catch"])
BK3 = dict(BK2)
BK3["2025-06-30"] = dict(BK2["2025-06-30"], rows=BK2["2025-06-30"]["rows"][:20])
b3 = FL.screen_block(INV, [], BK3, CM2, MK2, {}, SCANS, period, {}, lambda cu: "")
ok(b3["catch"]["inside"] == 19 and b3["catch"]["rate"] is None and b3["catch"]["chance"] is None, "no rate under 20")
_nf = FL.screen_block(dict(INV, big_book=True), [], {}, {}, {}, OUT, SCANS, period, {}, str)
ok([(x["from"], x["ret"], x["members"]) for x in _nf["lists"]["S"]] == [(x["from"], x["ret"], None) for x in L["S"]] and FL.LIMIT_BIG in _nf["limits"], "no filing")
# chance = the mean over the inside purchases of each one's scan pass share (not the largest share)
MK4 = {"2025-03-31": {str(100 + i): [0, [] if i % 2 == 0 else ["r1"], None] for i in range(40)},
       "2025-06-30": {str(100 + i): [0, [] if i % 10 == 0 else ["r1"], None] for i in range(40)}}
BK4 = {"2025-03-31": {"filed": "2025-05-10", "accn": "x", "amended": 0, "rows": [("P0", "Base", 1000.0, 1.0)]},
       "2025-06-30": {"filed": "2025-08-14", "accn": "y", "amended": 0,
                      "rows": [("P0", "Base", 1000.0, 1.0)] + [("Q%d" % i, "N%d" % i, 30.0, 1.0) for i in range(10)]},
       "2025-09-30": {"filed": "2025-11-14", "accn": "z", "amended": 0,
                      "rows": [("P0", "Base", 1000.0, 1.0)] + [("Q%d" % i, "N%d" % i, 30.0, 1.0) for i in range(30)]}}
CM4 = {"Q%d" % i: str(100 + i) for i in range(40)}
b4 = FL.screen_block(INV, [], BK4, CM4, MK4, {}, SCANS, period, {}, lambda cu: "")
ok(b4["catch"]["inside"] == 30 and abs(b4["catch"]["chance"] - (10 * 0.5 + 20 * 0.1) / 30) < 1e-4, b4["catch"])
# partial coverage: no rate, with the reason; the limits say it
b5 = FL.screen_block(INV, [], BK2, CM2, MK2, {}, SCANS, period, {}, lambda cu: "", {"due": 2})
ok(b5["catch"]["rate"] is None and b5["catch"]["why_none"].startswith("not every holding") and FL.LIMIT_PARTIAL in b5["limits"]
   and b5["coverage"]["partial"], b5["catch"])
for cv in ({"stop": "budget"}, {"budget_ended": True}, {"tickers": False}):
    ok(FL.screen_block(INV, [], BK2, CM2, MK2, {}, SCANS, period, {}, lambda cu: "", cv)["coverage"]["partial"], cv)
ok(FL.screen_block(INV, [], BK2, CM2, MK2, {}, SCANS, period, {}, lambda cu: "", {"tickers": True, "due": 0})["catch"]["rate"] == 0.25, "full")
b6 = FL.screen_block(INV, [], BK2, CM2, MK2, {}, SCANS, period, {}, lambda cu: "", None, {"odd_period": 1, "combination": 1})
ok(FL.LIMIT_DROP in b6["limits"] and FL.LIMIT_COMB in b6["limits"] and b6["dropped"] == {"odd_period": 1, "combination": 1}, b6["limits"])
b7 = FL.screen_block(INV, [], BK2, CM2, MK2, {}, SCANS, period, {}, lambda cu: "", None, {"combination": 1})
ok(FL.LIMIT_DROP not in b7["limits"] and FL.LIMIT_COMB in b7["limits"], "combination alone")
# a split shows on added and cut rows
BK8 = {"2025-03-31": {"filed": "2025-05-10", "accn": "x", "amended": 0, "rows": [("A1", "Alpha", 500.0, 10.0), ("D1", "D", 500.0, 10.0)]},
       "2025-06-30": {"filed": "2025-08-14", "accn": "y", "amended": 0, "rows": [("A1", "Alpha", 500.0, 20.0), ("D1", "D", 500.0, 9.0)]}}
ch8 = FL.screen_block(INV, [], BK8, CM, MARKS, {}, SCANS, period, INFO, str)["changes"]
ok(ch8["added"][0]["split"] is True and ch8["cut"][0]["split"] is False, ch8)
# B: live after the registered day; a filing day after the last scan has no start and no return
BK9 = {"2026-09-30": {"filed": "2026-11-13", "accn": "x", "amended": 0, "rows": [("A1", "Alpha", 900.0, 10.0)]},
       "2026-12-31": {"filed": "2027-02-12", "accn": "y", "amended": 0, "rows": [("A1", "Alpha", 900.0, 10.0), ("D1", "D", 100.0, 1.0)]}}
b9 = FL.screen_block(INV, [], BK9, CM, {}, {}, SCANS + ["2026-11-30"], period, INFO, str)["lists"]["B"]
ok(b9 == [{"filing": "2026-12-31", "filed": "2027-02-12", "from": None, "to": None, "through": None, "n": 1, "members": ["44"],
           "live": True, "ret": None}], b9)
# B and O use the book as known on their start day (an amendment filed later is not in it)
BKA = {"2025-03-31": {"filed": "2025-05-10", "accn": "x", "amended": 1, "orig": [("A1", "Alpha", 900.0, 10.0)],
                      "amends": [["2025-09-01", "NEW HOLDINGS", [("D1", "D", 100.0, 1.0)]]],
                      "rows": [("A1", "Alpha", 900.0, 10.0), ("D1", "D", 100.0, 1.0)]},
       "2025-06-30": {"filed": "2025-08-14", "accn": "y", "amended": 0, "orig": [("A1", "Alpha", 800.0, 10.0), ("D1", "D", 200.0, 1.0)],
                      "amends": [], "rows": [("A1", "Alpha", 800.0, 10.0), ("D1", "D", 200.0, 1.0)]}}
bA = FL.screen_block(INV, [], BKA, CM, MARKS, OUT, SCANS, period, INFO, str)
ok([x["members"] for x in bA["lists"]["B"]] == [["44"]], "a later amendment does not hide a purchase on the B list's day: %s" % bA["lists"]["B"])
ok(bA["purchases"] == [] and bA["catch"]["purchases"] == 0, "the descriptive tables use the book with every amendment")
ok([o["members"] for o in bA["lists"]["O"]] == [["11"]] and bA["lists"]["O"][0]["filing"] == "2025-03-31", bA["lists"]["O"])
bA2 = FL.screen_block(INV, [], BKA, CM, MARKS, dict(OUT, held=2), SCANS, period, INFO, str)
ok([(o["from"], o["members"]) for o in bA2["lists"]["O"]] == [("2025-06-30", ["11"])], "O uses the book known on S's day: %s" % bA2["lists"]["O"])
# the reader's faults of round 2: a return stops at a missing period (it does not skip it)
RS = {"s1": {"1": [0.10]}, "s2": {}, "s3": {"1": [0.10]}}
ok(abs(FL.held_return(["1"], ["s1", "s2", "s3"], lambda x: RS[x]) - 0.10) < 1e-12, "stop, do not skip")
# a restatement filed by the day replaces the book (book_asof does not only add)
_br = {"filed": "2025-05-10", "orig": [("A1", "Alpha", 1.0, 1.0)], "amends": [["2025-06-01", "RESTATEMENT", [("B1", "Beta", 2.0, 2.0)]],
                                                                            ["2025-06-02", "NEW HOLDINGS", [("C1", "Gamma", 3.0, 3.0)]]], "rows": []}
ok([r[0] for r in FL.book_asof(_br, "2025-06-01")["rows"]] == ["B1"] and [r[0] for r in FL.book_asof(_br, "2025-06-30")["rows"]] == ["B1", "C1"], "restatement as of")
# B is built on the book as known on its START scan, not on the filing day (an amendment of the start day counts)
BKS = {"2025-03-31": {"filed": "2025-05-10", "accn": "x", "amended": 0, "orig": [("A1", "Alpha", 900.0, 10.0)], "amends": [],
                      "rows": [("A1", "Alpha", 900.0, 10.0)]},
       "2025-06-30": {"filed": "2025-08-14", "accn": "y", "amended": 1, "orig": [("A1", "Alpha", 900.0, 10.0)],
                      "amends": [["2025-08-15", "NEW HOLDINGS", [("D1", "D", 100.0, 1.0)]]],
                      "rows": [("A1", "Alpha", 900.0, 10.0), ("D1", "D", 100.0, 1.0)]}}
ok([x["members"] for x in FL.screen_block(INV, [], BKS, CM, MARKS, {}, SCANS, period, INFO, str)["lists"]["B"]] == [["44"]], "B as of its start scan")
# "added" needs no weight; O members need no weight
BKW = {"2025-03-31": {"filed": "2025-05-10", "accn": "x", "amended": 0, "rows": [("A1", "Alpha", 999.0, 10.0), ("D1", "D", 0.5, 10.0)]},
       "2025-06-30": {"filed": "2025-08-14", "accn": "y", "amended": 0, "rows": [("A1", "Alpha", 999.0, 10.0), ("D1", "D", 0.6, 13.0)]}}
bw = FL.screen_block(INV, [], BKW, CM, MARKS, dict(OUT, held=2), SCANS, period, INFO, str)
ok([r["c"] for r in bw["changes"]["added"]] == ["44"], "a small addition is still 'added'")
ok([(o["from"], o["members"]) for o in bw["lists"]["O"]] == [("2025-06-30", ["11", "44"])], "a small holding is still an O member: %s" % bw["lists"]["O"])
# every period is kept (not the last few): eight periods, seven judged when every scan before is marked
_pp = ["2024-03-31", "2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31"]
BK8b = {p_: {"filed": p_[:5] + "12-01" if p_ < "2025" else "2026-01-02", "accn": p_, "amended": 0,
             "rows": [("A1", "Alpha", 900.0, 10.0), ("Q" + p_, "N", 100.0, 1.0)]} for p_ in _pp}
MK8 = {p_: {"11": [0, [], 1]} for p_ in _pp}
b8 = FL.screen_block(INV, [], BK8b, CM, MK8, {}, SCANS, period, INFO, str)
ok(b8["catch"]["quarters"] == _pp[1:] and b8["catch"]["purchases"] == 7, b8["catch"])
print("block shape: OK")


# ---------------------------------------------------------------------------------- 4. filers, filings, network (fake)
class Net:
    def __init__(self, pages):
        self.pages, self.calls = pages, []

    def get(self, url):
        self.calls.append(url)
        return self.pages.get(url)


def subm(name, forms):
    return json.dumps({"name": name, "filings": {"recent": {
        "accessionNumber": [f[0] for f in forms], "form": [f[1] for f in forms], "filingDate": [f[2] for f in forms],
        "reportDate": [f[3] for f in forms]}, "files": []}}).encode()


LIST = ('<tr><td><a href="/cgi-bin/browse-edgar?action=getcompany&amp;CIK=0000000101&amp;type=13F-HR">0000000101</a></td>'
        '<td scope="row">INVENTED CAPITAL MANAGEMENT, LLC</td></tr>'
        '<tr><td><a href="/cgi-bin/browse-edgar?action=getcompany&amp;CIK=0000000102&amp;type=13F-HR">0000000102</a></td>'
        '<td scope="row">INVENTED CAPITAL MANAGEMENT II LLC<br/>SIC</td></tr>').encode()
ONE = ('<span class="companyName">SOLO ADVISERS LP <acronym title="Central Index Key">CIK</acronym>#: '
       '<a href="/x">0000000201 (see all company filings)</a></span>').encode()
from urllib.parse import quote                     # noqa: E402
F13 = [("0000000101-25-000001", "13F-HR", "2025-05-10", "2025-03-31")]
net = Net({FL.SEARCH.format(q=quote("Invented Capital Management")): LIST,
           FL.SUBM.format(cik=101): subm("Invented Capital Management LLC", F13),
           FL.SUBM.format(cik=102): subm("Invented Capital Management II LLC", F13),
           FL.SEARCH.format(q=quote("Solo Advisers")): ONE, FL.SUBM.format(cik=201): subm("SOLO ADVISERS LP", F13),
           FL.SEARCH.format(q=quote("Twin Partners")): LIST.replace(b"INVENTED CAPITAL MANAGEMENT II LLC", b"TWIN PARTNERS")
           .replace(b"INVENTED CAPITAL MANAGEMENT, LLC", b"TWIN PARTNERS LP"),
           FL.SEARCH.format(q=quote("No Thirteen")): ONE.replace(b"SOLO ADVISERS LP", b"NO THIRTEEN INC").replace(b"201", b"301"),
           FL.SUBM.format(cik=301): subm("NO THIRTEEN INC", [("x", "10-K", "2025-02-01", "2024-12-31")])})
TW = ('<tr><td><a href="/x?CIK=0000000401&amp;t">0000000401</a></td><td scope="row">TWIN PARTNERS LP</td></tr>'
      '<tr><td><a href="/x?CIK=0000000402&amp;t">0000000402</a></td><td scope="row">TWIN PARTNERS, L.P.</td></tr>').encode()
SO2 = ('<tr><td><a href="/x?CIK=0000000201&amp;t">0000000201</a></td><td scope="row">SOLO ADVISERS LP</td></tr>'
       '<tr><td><a href="/x?CIK=0000000202&amp;t">0000000202</a></td><td scope="row">SOLO ADVISERS HOLDINGS</td></tr>').encode()
net.pages.update({FL.SEARCH.format(q=quote("Twin Partners")): TW, FL.SUBM.format(cik=401): subm("Twin Partners LP", F13),
                  FL.SUBM.format(cik=402): subm("TWIN PARTNERS L P", F13), FL.SEARCH.format(q=quote("Solo Two")): SO2.replace(
                      b"SOLO ADVISERS LP", b"SOLO TWO LP"), FL.SUBM.format(cik=202): subm("Solo Two", F13)})
r2 = FL.resolve_filer(net, "Solo Two")
ok(r2["status"] == "unresolved", "a search name that differs is never taken: %s" % r2)
ok(FL.search_candidates(LIST) == [("101", "INVENTED CAPITAL MANAGEMENT, LLC"), ("102", "INVENTED CAPITAL MANAGEMENT II LLC")], "list page")
ok(FL.search_candidates(ONE) == [("201", "SOLO ADVISERS LP")], "one-company page")
# HTML entities in the names of the search pages (filings-1.0.3): "&amp;" and "&#39;" are unescaped, both page forms
AMPL = ('<tr><td><a href="/x?CIK=0000000501&amp;t">0000000501</a></td><td scope="row">INVENTED SMITH &amp; CO., INC.</td></tr>'
        '<tr><td><a href="/x?CIK=0000000502&amp;t">0000000502</a></td><td scope="row">INVENTED SMITH HOLDINGS</td></tr>').encode()
AMP1 = ('<span class="companyName">INVENTED JONES &amp; CO., INC. <acronym title="Central Index Key">CIK</acronym>#: '
        '<a href="/x">0000000601 (see all company filings)</a></span>').encode()
APO1 = ('<span class="companyName">O&#39;INVENTED CAPITAL LLC <acronym title="Central Index Key">CIK</acronym>#: '
        '<a href="/x">0000000701 (see all company filings)</a></span>').encode()
ok(FL.search_candidates(AMPL) == [("501", "INVENTED SMITH & CO., INC."), ("502", "INVENTED SMITH HOLDINGS")], FL.search_candidates(AMPL))
ok(FL.search_candidates(AMP1) == [("601", "INVENTED JONES & CO., INC.")], FL.search_candidates(AMP1))
ok(FL.search_candidates(APO1) == [("701", "O'INVENTED CAPITAL LLC")], FL.search_candidates(APO1))
net.pages.update({FL.SEARCH.format(q=quote("Invented Smith & Co")): AMPL, FL.SUBM.format(cik=501): subm("Invented Smith & Co., Inc.", F13),
                  FL.SUBM.format(cik=502): subm("Invented Smith Holdings", F13),
                  FL.SEARCH.format(q=quote("Invented Jones & Co")): AMP1, FL.SUBM.format(cik=601): subm("INVENTED JONES & CO., INC.", F13),
                  FL.SEARCH.format(q=quote("O'Invented Capital")): APO1, FL.SUBM.format(cik=701): subm("O'Invented Capital LLC", F13),
                  FL.SEARCH.format(q=quote("Invented Smith Amp Co")): AMPL})
_a = FL.resolve_filer(net, "Invented Smith & Co")
ok(_a["status"] == "resolved" and _a["cik"] == "501", "'&amp;' on a list page resolves: %s" % _a)
_a = FL.resolve_filer(net, "Invented Jones & Co")
ok(_a["status"] == "resolved" and _a["cik"] == "601", "'&amp;' on the one-company page resolves: %s" % _a)
_a = FL.resolve_filer(net, "O'Invented Capital")
ok(_a["status"] == "resolved" and _a["cik"] == "701", "'&#39;' resolves: %s" % _a)
_a = FL.resolve_filer(net, "Invented Smith Amp Co")
ok(_a["status"] == "unresolved" and _a["cik"] is None and "same name 0" in _a["why"], "a name with the word 'amp' is not that filer: %s" % _a)
r1 = FL.resolve_filer(net, "Invented Capital Management")
ok(r1["status"] == "resolved" and r1["cik"] == "101" and r1["sec_name"] == "Invented Capital Management LLC", r1)
ok(FL.resolve_filer(net, "Solo Advisers")["cik"] == "201", "one company found")
_tw = FL.resolve_filer(net, "Twin Partners")
ok(_tw["status"] == "unresolved" and _tw["why"].startswith("two filers of this name: CIK 40") and "2025-05-10" in _tw["why"],
   "two filers of one name that both filed for the newest period: unresolved, both printed: %s" % _tw)
net.pages[FL.SUBM.format(cik=402)] = subm("TWIN PARTNERS L P", F13 + [("0000000402-25-000009", "13F-HR", "2025-08-12", "2025-06-30")])
_tw = FL.resolve_filer(net, "Twin Partners")
ok(_tw["status"] == "resolved" and _tw["cik"] == "402" and "CIK 402 last 13F-HR filed 2025-08-12" in _tw["why"], _tw)
net.pages[FL.SUBM.format(cik=402)] = subm("TWIN PARTNERS L P", F13[:0] + [("0000000402-25-000009", "13F-HR", "2025-06-01", "2025-03-31")])
ok(FL.resolve_filer(net, "Twin Partners")["status"] == "unresolved", "both filed for the newest period: unresolved, whoever filed last")
net.pages[FL.SUBM.format(cik=402)] = subm("TWIN PARTNERS L P", F13 + [("0000000402-25-000009", "13F-HR/A", "2025-08-12", "2025-06-30")])
ok(FL.resolve_filer(net, "Twin Partners")["status"] == "unresolved", "an amendment is not a later 13F-HR")
net.pages[FL.SUBM.format(cik=402)] = subm("TWIN PARTNERS L P", F13)
for nm in ("Twin Partners", "No Thirteen", "Nobody Here"):
    rr = FL.resolve_filer(net, nm)
    ok(rr["status"] == "unresolved" and rr["cik"] is None and rr["why"], "never a guess: %s %s" % (nm, rr))
ok(FL.name_words("Robotti & Company Advisors, LLC") == ("robotti", "company", "advisors"), FL.name_words("Robotti & Company Advisors, LLC"))
ok(FL.name_words("Alpha Partners, L.P.") == ("alpha", "partners") == FL.name_words("ALPHA PARTNERS LP")
   and FL.name_words("Semper Augustus Investments Group LLC")[-1] == "group" and FL.name_words("The Co Inc Ltd Corp") == (), "legal words")
for v_, want_ in (("true", "NEW HOLDINGS"), ("Y", "NEW HOLDINGS"), ("1", "NEW HOLDINGS"), ("false", "")):
    cb = cover("2025-06-30", "NEW HOLDINGS").replace(b"<isAmendment>true</isAmendment>", ("<isAmendment>%s</isAmendment>" % v_).encode())
    ok(FL.parse_cover(cb)["amend"] == want_, "isAmendment %s" % v_)
_sub = json.dumps({"name": "X", "filings": {"recent": {"accessionNumber": ["a"], "form": ["13F-HR"], "filingDate": ["2025-05-10"],
                   "reportDate": ["2025-03-31"]}, "files": [{"name": "old.json", "filingTo": "2022-12-31"},
                                                           {"name": "mid.json", "filingTo": "2024-05-01"}]}}).encode()
_snet = Net({FL.SUBM.format(cik=5): _sub, FL.SUBM_FILE.format(name="mid.json"): json.dumps(
    {"accessionNumber": ["b"], "form": ["13F-HR/A"], "filingDate": ["2024-02-01"], "reportDate": ["2023-12-31"]}).encode(),
    FL.SUBM_FILE.format(name="old.json"): b"{}"})
_ss = FL.submissions(_snet, 5)
ok([f["accn"] for f in _ss[1]] == ["b", "a"] and FL.SUBM_FILE.format(name="old.json") not in _snet.calls, "older pages not read")
tmp = tempfile.mkdtemp()
base = FL.FOLDER.format(cik=101, nodash="000000010125000001")
fnet = Net({base + "index.json": json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "infotable.xml"}]}}).encode(),
            base + "primary_doc.xml": cover("2025-03-31"),
            base + "infotable.xml": table([("Alpha Inc", "000000AA1", "1000", "100", "SH", "")])})
fnet.pages[base + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "infotable.xml"},
                                                                       {"name": "zz_other.xml"}]}}).encode()
fnet.pages[base + "zz_other.xml"] = table([("Second Table", "000000BB2", "5", "5", "SH", "")])
x = FL.read_filing(fnet, "101", "0000000101-25-000001", cache_dir=tmp)
ok(len(x["rows"]) == 1 and x["rows"][0][1] == "Alpha Inc", "the first information table of a filing is read")
fnet.calls = fnet.calls[:3]
ok(x["period"] == "2025-03-31" and x["rows"][0][:4] == ["000000AA1", "Alpha Inc", 1000.0, 100.0] and len(fnet.calls) == 3, x)
ok(FL._r(1234567890123.4, 0) == 1234567890123.0, "large values rounded to whole dollars")
fnet.calls = []
ok(FL.read_filing(fnet, "101", "0000000101-25-000001", cache_dir=tmp) == x and fnet.calls == [], "read once, then from the cache")
ok(FL.read_filing(Net({}), "101", "0000000101-25-000099", cache_dir=tmp) is None and not os.path.exists(
    os.path.join(tmp, "0000000101-25-000099.json.gz")), "an unreadable filing is not cached")
tnet = Net({k.replace("000000010125000001", "000000010125000098"): v for k, v in fnet.pages.items() if not k.endswith(("infotable.xml", "zz_other.xml"))})
ok(FL.read_filing(tnet, "101", "0000000101-25-000098", cache_dir=tmp) is None and not os.path.exists(
    os.path.join(tmp, "0000000101-25-000098.json.gz")), "a filing whose table cannot be read is not cached")
print("filers resolved from the SEC only when certain; one filing read and cached: OK")

# ---------------------------------------------------------------------------------- 5. the hold on Zlatev's lists
from screens import feed as FD                     # noqa: E402
late = json.loads(json.dumps(blk))
for lst in late["lists"].values():
    for e in lst:
        for k in ("from", "to", "through"):
            if e.get(k):
                e[k] = "2027" + e[k][4:]
late["lists"]["B"][0]["through"] = "2026-12-31"
late["lists"]["B"][0]["to"] = "2026-12-31"
pay = {"screens": {}, "filings": {"v_zla": late, "v_nyg": json.loads(json.dumps(late))}}
h = FD.apply_hold(pay, FD.load_holds(), {"11": 2080, "44": 2080, "66": 2080})   # members outside the held field
z = pay["filings"]["v_zla"]["lists"]
ok(z["B"][0]["ret"] is not None and z["B"][1]["ret"] is None and all(e["ret"] is None for e in z["S"] + z["O"]), "Zlatev's later lists held")
ok(pay["filings"]["v_nyg"]["lists"]["B"][1]["ret"] is not None, "other screens' lists (aggregates) stay")
ok(h["values"] == {"v_zla": 5}, h["values"])
print("hold of A22 item 9 on Zlatev's S, B and O lists: OK")

# ---------------------------------------------------------------------------------- 6. the whole run (fake SEC, fake OpenFIGI)
from desks import ids as I                          # noqa: E402
from triage import panel as PN                      # noqa: E402
from triage import paths as PP                      # noqa: E402
from qs.backtest_support import write_json          # noqa: E402
W = tempfile.mkdtemp()
FL.OUT, FL.CACHE = os.path.join(W, "out"), os.path.join(W, "cache")
os.makedirs(FL.OUT)
PP.RETURNS = os.path.join(W, "ret")
os.makedirs(PP.RETURNS)
for s_, v in RET.items():
    write_json(os.path.join(PP.RETURNS, "%s.json.gz" % s_), v)
PN.months = lambda: list(SCANS)
PN.load = lambda s_: {"companies": {"11": {"tk": "AAA", "nm": "Alpha Inc", "sic": "3674"},
                                    "44": {"tk": "DDD", "nm": "Delta Inc", "sic": "1311"}}}
write_json(os.path.join(FL.OUT, "marks.json.gz"), {"v_zla": MARKS})
write_json(os.path.join(FL.OUT, "v_zla.json.gz"), OUT)
cfgp = os.path.join(W, "filers.json")
json.dump({"investors": {"z": {"investor": "Invented", "screens": ["v_zla"], "filers": [{"name": "Invented Capital Management"}]},
                         "y": {"investor": "Other", "screens": [], "filers": [{"name": "Twin Partners"}]}}}, open(cfgp, "w"))
FL.FILERS_FILE = cfgp
ACC = [("0000000101-25-00000%d" % i, "13F-HR", d, p) for i, (d, p) in enumerate(
    [("2025-02-14", "2024-12-31"), ("2025-05-10", "2025-03-31"), ("2025-08-14", "2025-06-30")])]
pages = dict(net.pages)
pages[FL.SUBM.format(cik=101)] = subm("Invented Capital Management LLC", ACC)
HOLD_ROWS = {"2024-12-31": [("Alpha Inc", "00000AAA5", 1000, 10)],
             "2025-03-31": [("Alpha Inc", "00000AAA5", 900, 10), ("Delta Inc", "00000DDD0", 100, 5)],
             "2025-06-30": [("Alpha Inc", "00000AAA5", 800, 10), ("Delta Inc", "00000DDD0", 100, 5), ("Unknown Fund", "00000ZZZ8", 30, 3)]}
for a, _f, _d, p in ACC:
    b_ = FL.FOLDER.format(cik=101, nodash=a.replace("-", ""))
    pages[b_ + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "t.xml"}]}}).encode()
    pages[b_ + "primary_doc.xml"] = cover(p)
    pages[b_ + "t.xml"] = table([(n, c, v, s_, "SH", "") for n, c, v, s_ in HOLD_ROWS[p]])
_odd = "0000000101-25-000009"                                  # a filing without a period: read, left out, counted
pages[FL.SUBM.format(cik=101)] = subm("Invented Capital Management LLC", ACC + [(_odd, "13F-HR", "2025-09-01", "")])
_ob = FL.FOLDER.format(cik=101, nodash=_odd.replace("-", ""))
pages[_ob + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "t.xml"}]}}).encode()
pages[_ob + "primary_doc.xml"] = cover("2025-06-30").replace(b"<reportCalendarOrQuarter>06-30-2025</reportCalendarOrQuarter>", b"")
pages[_ob + "t.xml"] = table([("Alpha Inc", "00000AAA5", 1, 1, "SH", "")])
pages[I.TICKERS_URL] = json.dumps({"fields": ["cik", "name", "ticker", "exchange"],
                                   "data": [[11, "Alpha Inc", "AAA", "N"], [44, "Delta Inc", "DDD", "N"],
                                            [99, "Unknown Fund Trust", "ZZZ", "N"]]}).encode()
FIGI = {"00000AAA5": ("AAA", "Common Stock", "ALPHA INC"), "00000DDD0": ("DDD", "Common Stock", "DELTA INC"),
        "00000ZZZ8": ("ZZZ", "ETP", "UNKNOWN FUND")}                     # a fund: not a company of the screens


def post(body):
    return [{"data": [{"ticker": FIGI[j["idValue"]][0], "securityType": FIGI[j["idValue"]][1], "name": FIGI[j["idValue"]][2],
                       "marketSector": "Equity"}]} if j["idValue"] in FIGI else {"warning": "No identifier found."} for j in body]


with redirect_stdout(io.StringIO()):
    res, st = FL.run(Net(pages), post, "2025-10-20", 60, keys=["v_zla"])
ok(list(res) == ["v_zla"] and res["v_zla"]["latest"]["period"] == "2025-06-30", list(res))
ok(st["cusips"] == 3 and st["matched"] == 2 and st["screens"]["v_zla"]["positions"] == 3, st)
ok([f["status"] for f in st["filers"]] == ["resolved", "unresolved"] and st["read"][0]["read"] == 4, st["filers"])
ok(st["dropped"] == {"z": {"odd_period": 1}} and res["v_zla"]["dropped"] == {"odd_period": 1} and FL.LIMIT_DROP in res["v_zla"]["limits"], st["dropped"])
ok(res["v_zla"]["catch"]["purchases"] == 1 and res["v_zla"]["purchases"][0]["c"] is None and res["v_zla"]["catch"]["no_scan"] == 1,
   res["v_zla"]["catch"])
ok(res["v_zla"]["lists"]["B"][0]["members"] == ["44"] and res["v_zla"]["held_today"] == {"11": round(800 / 930, 5), "66": 0},
   (res["v_zla"]["lists"]["B"], res["v_zla"]["held_today"]))
ok(res["v_zla"]["coverage"] == {"cusips": 3, "matched": 2, "due": 0, "stop": None, "budget_ended": False, "tickers": True,
                                 "unread": 0, "partial": False}, res["v_zla"]["coverage"])
fr = res["v_zla"]["filers"][0]
ok(fr["books"]["2025-03-31"] == {"filed": "2025-05-10", "amendments": 0, "last_amended": None, "kind": "holdings"}
   and sorted(fr["books"]) == fr["periods"] and len(fr["books"]) == 3, fr["books"])
ok(st["not_running"] == [] and "do not run" not in "\n".join(FL.status_lines(st)), st["not_running"])
# a screen named in filers.json that does not run: skipped with a count, never an error
json.dump({"investors": {"z": {"investor": "Invented", "screens": ["v_zla", "v_new"], "filers": [{"name": "Invented Capital Management"}]},
                         "y": {"investor": "Other", "screens": ["v_old"], "filers": [{"name": "Twin Partners"}]}}}, open(cfgp, "w"))
with redirect_stdout(io.StringIO()):
    res2, st2 = FL.run(Net(pages), post, "2025-10-20", 60, keys=["v_zla"])
ok(list(res2) == ["v_zla"] and st2["not_running"] == ["v_new", "v_old"] and
   "screens named in filers.json that do not run: 2 (skipped)" in "\n".join(FL.status_lines(st2)), st2["not_running"])
# within one investor a quarter comes from the FIRST filer of the list that filed for it
_p4 = dict(pages)
_sa = "0000000201-25-000001"
_p4[FL.SUBM.format(cik=201)] = subm("SOLO ADVISERS LP", [(_sa, "13F-HR", "2025-08-13", "2025-06-30")])
_sb = FL.FOLDER.format(cik=201, nodash=_sa.replace("-", ""))
_p4[_sb + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "t.xml"}]}}).encode()
_p4[_sb + "primary_doc.xml"] = cover("2025-06-30")
_p4[_sb + "t.xml"] = table([("Delta Inc", "00000DDD0", 5, 5, "SH", "")])
json.dump({"investors": {"z": {"investor": "Invented", "screens": ["v_zla"], "filers": [{"name": "Invented Capital Management"},
                                                                                    {"name": "Solo Advisers"}]}}}, open(cfgp, "w"))
with redirect_stdout(io.StringIO()):
    res4, _st4 = FL.run(Net(_p4), post, "2025-10-20", 60, keys=["v_zla"])
ok(res4["v_zla"]["latest"]["filed"] == "2025-08-14" and res4["v_zla"]["book"]["positions"] == 3, res4["v_zla"]["latest"])
json.dump({"investors": {"z": {"investor": "Invented", "screens": ["v_zla"], "filers": [{"name": "Invented Capital Management"}]}}},
          open(cfgp, "w"))
# the budget stops network reads only: with no time left the cached filings are still read; an uncached one is unread
_p2 = dict(pages)
_extra = "0000000101-25-000077"
_p2[FL.SUBM.format(cik=101)] = subm("Invented Capital Management LLC", ACC + [(_extra, "13F-HR", "2025-09-02", "2025-06-30")])
with redirect_stdout(io.StringIO()):
    res3, st3 = FL.run(Net(_p2), post, "2025-10-20", -1, keys=["v_zla"])
c3 = res3["v_zla"]["coverage"]
ok(st3["read"][0]["read"] == 3 and st3["read"][0]["unread"] == 1 and c3["unread"] == 1 and c3["budget_ended"] and c3["partial"], (st3["read"], c3))
ok(res3["v_zla"]["latest"]["period"] == "2025-06-30" and FL.LIMIT_UNREAD in res3["v_zla"]["limits"] and
   res3["v_zla"]["catch"]["why_none"], res3["v_zla"]["catch"])
ok("not readable now 1" in "\n".join(FL.status_lines(st3)), "status counts unread filings")
# with time left: a filing the SEC does not give now is unread (partial, no budget stop); an amendment is counted per period
_p5 = dict(_p2)
_am = "0000000101-25-000088"
_p5[FL.SUBM.format(cik=101)] = subm("Invented Capital Management LLC", ACC + [(_extra, "13F-HR", "2025-09-02", "2025-06-30"),
                                                                           (_am, "13F-HR/A", "2025-09-03", "2025-03-31")])
_ab = FL.FOLDER.format(cik=101, nodash=_am.replace("-", ""))
_p5[_ab + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "t.xml"}]}}).encode()
_p5[_ab + "primary_doc.xml"] = cover("2025-03-31", "NEW HOLDINGS")
_p5[_ab + "t.xml"] = table([("Unknown Fund", "00000ZZZ8", 5, 5, "SH", "")])
with redirect_stdout(io.StringIO()):
    res5, st5 = FL.run(Net(_p5), post, "2025-10-20", 60, keys=["v_zla"])
c5 = res5["v_zla"]["coverage"]
ok(c5["unread"] == 1 and not c5["budget_ended"] and c5["partial"] and res5["v_zla"]["catch"]["why_none"], c5)
ok(res5["v_zla"]["filers"][0]["books"]["2025-03-31"]["amendments"] == 1 and
   res5["v_zla"]["filers"][0]["books"]["2025-03-31"]["last_amended"] == "2025-09-03", res5["v_zla"]["filers"][0]["books"])
# with no time left, a filing not yet in the cache is not fetched even when the SEC would give it
_p6 = dict(_p5)
_eb = FL.FOLDER.format(cik=101, nodash=_extra.replace("-", ""))
_p6[_eb + "index.json"] = _p5[_ab + "index.json"]
_p6[_eb + "primary_doc.xml"] = cover("2025-06-30")
_p6[_eb + "t.xml"] = table([("Alpha Inc", "00000AAA5", 1, 1, "SH", "")])
_p6[FL.SUBM.format(cik=101)] = subm("Invented Capital Management LLC", ACC + [(_extra, "13F-HR", "2025-09-02", "2025-06-30")])
with redirect_stdout(io.StringIO()):
    res6, st6 = FL.run(Net(_p6), post, "2025-10-20", -1, keys=["v_zla"])
ok(st6["read"][0]["unread"] == 1 and st6["read"][0]["read"] == 3, st6["read"])
txt = "\n".join(FL.status_lines(st))
for bad in ("Alpha", "Delta", "AAA", "DDD", "rate", "pass", "0.05"):
    ok(bad not in txt, "status holds no company, rate or pass: " + bad)
ok("Invented Capital Management LLC" in txt and "UNRESOLVED" in txt and "purchases counted 1" in txt, txt)
print("whole run on a fake SEC: filers, filings, CUSIP look-ups through desks/ids.py, block, counts-only status: OK")

# ---------------------------------------------------------------------------------- 7. filings-1.0.4: the financial rows
from screens import base as BS                      # noqa: E402
from screens import fin as FN                       # noqa: E402
FN.DIR = os.path.join(W, "fin")
os.makedirs(FN.DIR)
_pil = [m for m in R.SCREENS if m.KEY in FN.KEYS][0]
PN.load = lambda s_: {"d": "2025-10-15", "companies": {"11": {"tk": "AAA", "nm": "Alpha Inc", "sic": "3674"}}}   # 44 not in it
write_json(os.path.join(FL.OUT, "marks.json.gz"), {"v_zla": MARKS, "v_pil": MARKS})
write_json(os.path.join(FL.OUT, "v_pil.json.gz"), OUT)
json.dump({"investors": {"z": {"investor": "Invented", "screens": ["v_zla", "v_pil"], "filers": [{"name": "Invented Capital Management"}]}}},
          open(cfgp, "w"))
K2 = ["v_zla", "v_pil"]
with redirect_stdout(io.StringIO()):
    ra, sa = FL.run(Net(pages), post, "2025-10-20", 60, keys=K2)            # no file of the financial rows on disk
write_json(os.path.join(FN.DIR, "2025-10-15.json.gz"), {"v": FN.VERSION, "d": "2025-10-15", "field": FN.field_of(_pil.ranges),
           "companies": {"44": {"tk": "DDD", "nm": "Delta Bank", "sic": "6022", "sym": "DDD", "px": 50.0, "mc": 2e10, "adv": 9e6,
                                "dd": -0.1}, "11": {"tk": "DUP", "nm": "Dup", "sic": "6022"}}})
with redirect_stdout(io.StringIO()):
    rb, sb = FL.run(Net(pages), post, "2025-10-20", 60, keys=K2)
dz = lambda r: json.dumps(r["v_zla"], sort_keys=True)               # noqa: E731
ok(dz(ra) == dz(rb), "the block of another screen is byte-identical with and without the financial rows")
ok(ra["v_pil"]["book"]["panel_share"] == round(800 / 930, 4) and rb["v_pil"]["book"]["panel_share"] == round(900 / 930, 4),
   "v_pil counts the holding of a financial-row company (%s -> %s)" % (ra["v_pil"]["book"]["panel_share"], rb["v_pil"]["book"]["panel_share"]))
_h44 = [x for x in rb["v_pil"]["holdings"]["rows"] if x["c"] == "44"][0]
_h11 = [x for x in rb["v_pil"]["holdings"]["rows"] if x["c"] == "11"][0]
ok(_h44["n"] == "Delta Bank" and _h44["sector"] == BS.sector_of("6022") and _h44["sector"] is not None,
   "the financial-row company's identity in v_pil's block: %s" % _h44)
ok(_h11["n"] == "Alpha Inc" and _h11["t"] == "AAA" and _h11["sector"] == BS.sector_of("3674"), "the panel's record wins: %s" % _h11)
ok([x for x in ra["v_pil"]["holdings"]["rows"] if x["c"] == "44"][0]["sector"] is None, "without the file: no identity from the rows")
ok(rb["v_zla"]["book"]["panel_share"] == round(800 / 930, 4), "the other screen keeps the panel alone")
try:                                                # the code before this round (filings-1.0.3) on the same inputs
    _old = subprocess.run(["git", "-C", ROOT, "show", "0176abdd:screens/filings.py"], capture_output=True, text=True, check=True).stdout
except Exception:  # noqa: BLE001
    _old = None
if _old:
    _po = os.path.join(W, "filings_103.py")
    open(_po, "w").write(_old)
    _so = importlib.util.spec_from_file_location("screens.filings_103", _po)
    FO = importlib.util.module_from_spec(_so)
    _so.loader.exec_module(FO)
    FO.OUT, FO.CACHE, FO.FILERS_FILE = FL.OUT, os.path.join(W, "cache_103"), FL.FILERS_FILE
    with redirect_stdout(io.StringIO()):
        ro, _sto = FO.run(Net(pages), post, "2025-10-20", 60, keys=K2)       # the file of the rows is on disk: 1.0.3 ignores it
    ok(dz(ro) == dz(rb) and json.dumps(ro["v_pil"], sort_keys=True) == json.dumps(ra["v_pil"], sort_keys=True),
       "filings-1.0.3 on the same inputs: v_zla's block equal to this version's with the rows; v_pil's equal without them")
ta, tb = "\n".join(FL.status_lines(sa)), "\n".join(FL.status_lines(sb))
ok("financial rows for v_pil: none on file for scan 2025-10-15; the panel's companies only" in ta, ta[-400:])
ok("financial rows for v_pil (%s, scan 2025-10-15): 2 on file, 1 not in the panel" % FN.VERSION in tb and "Delta" not in tb, tb[-400:])
with redirect_stdout(io.StringIO()):
    rz, sz = FL.run(Net(pages), post, "2025-10-20", 60, keys=["v_zla"])      # v_pil not built: the file is not even read
ok(dz(rz) == dz(ra) and "financial rows" not in "\n".join(FL.status_lines(sz)) and sz["fin"]["keys"] == [], "v_zla alone: no line")
ok(sorted(os.listdir(FN.DIR)) == ["2025-10-15.json.gz"], "the 13F step writes no file of the financial rows")
print("financial rows reach v_pil's block only; the other blocks byte-identical: OK")
print("SCREENS FILINGS SMOKE OK (%d checks)" % N[0])

MUTANTS = [
    # correction round 2 (the reader's faults where they touch filings.py, and this round's rules)
    ('            if v is None:\n                break\n            w *= 1 + v[0]', '            if v is None:\n                continue\n            w *= 1 + v[0]'),
    ('                merged.setdefault(p, b)', '                merged[p] = b'),
    ('            rows = list(ar) if typ == "RESTATEMENT" else rows + list(ar)', '            rows = rows + list(ar)'),
    ('        day = start or bks[p]["filed"]', '        day = bks[p]["filed"]'),
    ('        if ratio is not None and ratio >= 1 + ADDED:', '        if ratio is not None and ratio >= 1 + ADDED and h["w"] >= BUY_MIN:'),
    ('        o = [c for c in s_members(d) if c in hk]', '        o = [c for c in s_members(d) if c in hk and hk[c]["w"] >= BUY_MIN]'),
    ('    pers = sorted(bks)', '    pers = sorted(bks)[-6:]'),
    ('    if not allow_net:\n        return None', '    if False:\n        return None'),
    ('                net_ok = time.time() <= deadline            # the budget stops network reads only: the cache is still read',
     '                net_ok = time.time() <= deadline            # the budget stops network reads only: the cache is still read\n                if not net_ok:\n                    break'),
    ('                    unread += 1', '                    pass'),
    ('                   or cov.get("unread"))', '                   )'),
    ('        blk["limits"].append(LIMIT_UNREAD if cov.get("unread") else LIMIT_PARTIAL)', '        blk["limits"].append(LIMIT_PARTIAL)'),
    ('                       books={p: {"filed": b["filed"], "amendments": b["amended"], "last_amended": b["last_amended"],',
     '                       books={p: {"filed": b["filed"], "amendments": 0, "last_amended": b["last_amended"],'),
    ('    not_running = sorted(k for inv in cfg.values() for k in inv["screens"] if k not in keys)   # named, not running: skipped',
     '    not_running = []'),
    ('            buys = [c for c in cands if period(start).get(c) is not None]     # the latest panel holds',
     '            buys = [c for c in cands if c in info]     # the latest panel holds'),
    ('        return sorted(c for c, v in mrk.items() if not v[0] and not v[1] and v[2] and (not held_n or v[2] <= held_n))',
     '        return sorted(c for c, v in mrk.items() if not v[0] and not v[1] and v[2] and (not out.get("top_n") or v[2] <= out["top_n"]))'),
    ('        hk = holdings(book_asof(bks[known[-1]], d), cmap)',
     '        hk = holdings(bks[known[-1]], cmap)'),
    ('        bp, bc = holdings(book_asof(bks[pp], day), cmap), holdings(book_asof(bks[p], day), cmap)',
     '        bp, bc = H[pp], H[p]'),
    ('        if filed <= day:',
     '        if filed < day:'),
    ('        if not is_qend(per):',
     '        if not per:'),
    ('            if typ == "RESTATEMENT":\n                bump("restatement_as_book")',
     '            if False:\n                bump("restatement_as_book")'),
    ('        if typ not in ("RESTATEMENT", "NEW HOLDINGS"):',
     '        if typ not in ("RESTATEMENT", "NEW HOLDINGS", ""):'),
    ('            if abs(ratio / t - 1) <= 0.02:',
     '            if abs(ratio / t - 1) <= 0.05:'),
    ('        for t in (k, 1.0 / k):',
     '        for t in (k,):'),
    ('    partial = bool(cov.get("due") or cov.get("stop") or cov.get("budget_ended") or cov.get("tickers") is False\n',
     '    partial = bool(cov.get("due")\n'),
    ('    elif partial:',
     '    elif False:'),
    ('                                  "n": len(buys), "members": buys, "live": bks[p]["filed"] > LIVE_AFTER,',
     '                                  "n": len(buys), "members": buys, "live": True,'),
    ('                                  "members": o, "live": bool(q.get("live")),',
     '                                  "members": o, "live": False,'),
    ('    lscan = qscan(last, qscans)',
     '    lscan = qscan(prev_period(last), qscans)'),
    ('    hrows = [x[0] for x in hrows]',
     '    hrows = [x[0] for x in hrows][:3]'),
    ('        if a[2] != b[2] and a[3] != b[3] and a[3] == max(a[3], b[3]):',
     '        if a[2] != b[2]:'),
    ('        orig = [f for f in (s[1] if s else []) if f["form"] == "13F-HR"]',
     '        orig = list(s[1] if s else [])'),
    ('    if any(v for k, v in (dropped or {}).items() if k != "combination"):',
     '    if dropped:'),
    ('            fl = [f for f in (sub[1] if sub else []) if (f["period"] or "9999") >= lo]   # an empty period is read and counted',
     '            fl = [f for f in (sub[1] if sub else []) if (f["period"] or "") >= lo]'),
    ('        if str(extra.get("filingTo") or "9999") < OLDEST_PAGE:',
     '        if False:'),
    ('    if _txt(x, "isAmendment").lower() in ("true", "y", "1"):',
     '    if _txt(x, "isAmendment").lower() in ("true",):'),
    ('    span = [s for s in scans if s >= start and (end is None or s < end) and period(s)]',
     '    span = [s for s in scans if s >= start and (end is None or s < end)]'),
    ('ADDED, BUY_MIN, MIN_RATE = 0.20, 0.01, 20',
     'ADDED, BUY_MIN, MIN_RATE = 0.19, 0.01, 20'),
    ('ADDED, BUY_MIN, MIN_RATE = 0.20, 0.01, 20',
     'ADDED, BUY_MIN, MIN_RATE = 0.20, 0.009, 20'),
    ('ADDED, BUY_MIN, MIN_RATE = 0.20, 0.01, 20',
     'ADDED, BUY_MIN, MIN_RATE = 0.20, 0.01, 19'),
    ('    if len(good) == 1:',
     '    if len(good) >= 1:'),
    ('        if s and orig and name_words(s[0]) == want:',
     '        if s and name_words(s[0]) == want:'),
    ('    cands = [(c, n) for c, n in allc if name_words(n) == want]',
     '    cands = allc'),
    ('    return [(r[0], r[1], r[2] * k, r[3]) for r in rows if (r[4] or "SH") == "SH" and not (r[5] or "").strip()]',
     '    return [(r[0], r[1], r[2] * k, r[3]) for r in rows if (r[4] or "SH") == "SH"]'),
    ('    return [(r[0], r[1], r[2] * k, r[3]) for r in rows if (r[4] or "SH") == "SH" and not (r[5] or "").strip()]',
     '    return [(r[0], r[1], r[2], r[3]) for r in rows if (r[4] or "SH") == "SH" and not (r[5] or "").strip()]'),
    ('            if per in out:\n                bump("second_original")\n                continue',
     '            if False:\n                bump("second_original")\n                continue'),
    ('        b["rows"] = list(rows) if typ == "RESTATEMENT" else b["rows"] + list(rows)',
     '        b["rows"] = b["rows"] + list(rows)'),
    ('        b["rows"] = list(rows) if typ == "RESTATEMENT" else b["rows"] + list(rows)',
     '        b["rows"] = list(rows)'),
    ('        if "NOTICE" in rt:',
     '        if False:'),
    ('        k = c if c else "cusip:" + cu',
     '        k = "cusip:" + cu'),
    ('        if ratio is not None and ratio >= 1 + ADDED:',
     '        if ratio is not None and ratio > 1 + ADDED:'),
    ('        elif ratio is not None and ratio < 1:',
     '        elif ratio is not None and ratio <= 1:'),
    ('    return [(k, h) for k, h, _r in changes(prev, cur)["new"] if h["w"] >= BUY_MIN]',
     '    return [(k, h) for k, h, _r in changes(prev, cur)["new"] + changes(prev, cur)["added"] if h["w"] >= BUY_MIN]'),
    ('        sc = qscan(pp, qscans)\n        buys = purchases(H[pp], H[p])',
     '        sc = qscan(p, qscans)\n        buys = purchases(H[pp], H[p])'),
    ('                    "rate": _r(n_pass / n_in, 4) if why is None else None,',
     '                    "rate": _r(n_pass / n_in, 4) if n_in else None,'),
    ('        share = (sum(1 for v in el if not v[1]) / len(el)) if el else None',
     '        share = (sum(1 for v in marks[sc].values() if not v[1]) / len(marks[sc])) if el else None'),
    ('            w *= 1 + v[0]',
     '            w *= 1 + v[0] / 2'),
    ('    span = [s for s in scans if s >= start and (end is None or s < end) and period(s)]',
     '    span = [s for s in scans if s >= start and (end is None or s <= end) and period(s)]'),
    ('        known = [p for p in pers if bks[p]["filed"] <= d]',
     '        known = list(pers)'),
    ('            buys = cands',
     '            buys = []'),
    ('        start = first_on_or_after(scans, bks[p]["filed"])',
     '        start = first_on_or_after(scans, p)'),
    ('        end = first_on_or_after(scans, bks[nxt]["filed"]) if nxt else None',
     '        end = first_on_or_after(scans, nxt) if nxt else None'),
    ('            blk["held_today"][str(co["c"])] = _r(h["w"], 5) if h else 0',
     '            blk["held_today"][str(co["c"])] = 1 if h else 0'),
    ('        inside = bool(m and not m[0])',
     '        inside = bool(m)'),
    ('        if I.matched(e) and e.get("ty") in STOCK_TYPES:',
     '        if e.get("cik"):'),
    ('    return u(filed)',
     '    return 1.0'),
    ('        out.append((str(int(m.group(1))), htmllib.unescape(m.group(2)).strip()))',          # no unescape, list page
     '        out.append((str(int(m.group(1))), m.group(2).strip()))'),
    ('        out.append((str(int(m.group(2))), htmllib.unescape(m.group(1)).strip()))',          # no unescape, one company
     '        out.append((str(int(m.group(2))), m.group(1).strip()))'),
    ('    m = re.search(r\'<span class="companyName">([^<]+)<acronym[^>]*>CIK</acronym>#:\\s*<a[^>]*>(\\d{10})\', t)',
     '    m = None'),
    ('    if table is None:\n        return None\n    cov["rows"] = table',
     '    if table is None:\n        table = []\n    cov["rows"] = table'),
    ('                            "purchases": (blk["catch"] or {}).get("purchases"), "inside": (blk["catch"] or {}).get("inside"),',
     '                            "purchases": (blk["catch"] or {}).get("passed"), "inside": (blk["catch"] or {}).get("inside"),'),
    # filings-1.0.4: the financial rows of v_pil, for its block only
    ('                                      info_fin if k in fin.KEYS else info, lambda cu: tick.get(cu, ""), cov, dropped)',
     '                                      info_fin, lambda cu: tick.get(cu, ""), cov, dropped)'),                 # rows reach every block
    ('                                      info_fin if k in fin.KEYS else info, lambda cu: tick.get(cu, ""), cov, dropped)',
     '                                      info, lambda cu: tick.get(cu, ""), cov, dropped)'),                     # rows never used
    ('    info_fin = dict({str(c): {"t": v.get("tk"), "n": v.get("nm"), "sector": base.sector_of(v.get("sic"))}\n'
     '                     for c, v in (finrows or {}).items()}, **info)',
     '    info_fin = dict(info, **{str(c): {"t": v.get("tk"), "n": v.get("nm"), "sector": base.sector_of(v.get("sic"))}\n'
     '                     for c, v in (finrows or {}).items()})'),                                             # the rows win
    ('    finrows = fin.on_file(fscan) if', '    finrows = fin.on_file(scans[0] if scans else None) if'),          # another day's file
    ('    if fr.get("keys"):', '    if fr.get("rows"):'),                                                       # status line kept
    ('            ", ".join(fr["keys"]), fr["version"], fr["scan"], fr["rows"], fr["added"])) if fr.get("on_file") else',
     '            ", ".join(fr["keys"]), fr["version"], fr["scan"], fr["rows"], fr["rows"])) if fr.get("on_file") else'),
]


def mutants():
    srcf = os.path.join(ROOT, "screens", "filings.py")
    src0 = open(srcf, encoding="utf-8").read()
    caught = tried = 0
    md = tempfile.mkdtemp()
    p0 = os.path.join(md, "filings_unchanged.py")
    open(p0, "w", encoding="utf-8").write(src0)
    if subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, FILINGS_UNDER_TEST=p0),
                      capture_output=True, text=True, cwd=ROOT).returncode != 0:
        print("the UNCHANGED copy fails: the planted-fault run proves nothing")
        return False
    for i, (a, b) in enumerate(MUTANTS):
        if src0.count(a) != 1:
            print("  mutant %d: pattern found %d times, not once: a TEST ERROR, not counted as caught" % (i, src0.count(a)))
            tried += 1
            continue
        tried += 1
        p = os.path.join(md, "filings_m%d.py" % i)
        open(p, "w", encoding="utf-8").write(src0.replace(a, b))
        r = subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, FILINGS_UNDER_TEST=p),
                           capture_output=True, text=True, cwd=ROOT)
        hit = r.returncode != 0
        caught += hit
        if not hit:
            print("  mutant %d NOT caught: %s" % (i, b.strip()[:80]))
    print("planted faults caught: %d of %d" % (caught, tried))
    return caught == tried


if "--mutants" in sys.argv and not os.environ.get("FILINGS_UNDER_TEST"):
    sys.exit(0 if mutants() else 1)
