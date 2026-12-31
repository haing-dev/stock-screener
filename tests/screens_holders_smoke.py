"""Smoke test of screens/holders.py (holders-0.2.1) on invented books: the newest book is taken, the first filer of a
list wins a quarter, weights are those of screens/filings.holdings, only companies of the panel are listed, an
investor without a book stays in the list, the status names no company; the fifth figure of a holding, what the fund
added in the quarter (A23 item 4, item 10 iv): new, added, cut, unchanged, a split, two share classes, no earlier
book, an amended earlier quarter, a book one quarter behind, a position sold out."""
import gzip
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
from screens import filings as F  # noqa: E402
if os.environ.get("HOLDERS_UNDER_TEST"):
    import screens                                   # noqa: E402,F401
    _spec = importlib.util.spec_from_file_location("screens.holders", os.environ["HOLDERS_UNDER_TEST"])
    H = importlib.util.module_from_spec(_spec)
    sys.modules["screens.holders"] = H
    _spec.loader.exec_module(H)
    H.FILERS_FILE = os.path.join(ROOT, "screens", "data", "top_filers.json")
else:
    from screens import holders as H  # noqa: E402

N = [0]


def ok(c, what):
    N[0] += 1
    if not c:
        raise SystemExit("FAILED: " + str(what))


def book(filed, rows):
    return {"filed": filed, "rows": rows}


for t, w in (("2026-12-30", "2026-09-30"), ("2027-02-13", "2026-09-30"), ("2027-02-14", "2026-12-31"), ("2027-05-15", "2027-03-31"),
             ("2027-08-14", "2027-06-30"), ("2027-11-14", "2027-09-30"), ("2027-01-05", "2026-09-30")):
    ok(H.latest_quarter(t) == w, "quarter due on %s" % t)
cfg = [{"key": "a", "investor": "A", "fund": "Fund A", "filers": ["A One", "A Two"]},
       {"key": "b", "investor": "B", "fund": "Fund B", "firm_wide": True, "filers": ["B One"]},
       {"key": "c", "investor": "C", "fund": "Fund C", "filers": ["C One"]}]
cmap = {"CU1": "101", "CU1B": "101", "CU2": "102", "CU3": "103", "CU9": "999"}
info = {"101", "102", "103"}                         # 999 is matched to a company that is not in the panel
per = {"a": ({"2026-06-30": book("2026-08-14", [("CU2", "TWO INC", 1000.0, 10.0)]),
              "2026-09-30": book("2026-11-13", [("CU1", "ONE CORP", 600.0, 6.0), ("CU1B", "ONE CORP B", 200.0, 2.0), ("CU9", "NINE", 100.0, 1.0),
                                                ("CUX", "UNMATCHED", 100.0, 1.0)])}, [{"name": "A One", "status": "resolved"}]),
       "b": ({"2026-09-30": book("2026-11-16", [("CU1", "ONE CORP", 50.0, 5.0), ("CU3", "THREE", 950.0, 95.0)])}, [{"name": "B One", "status": "resolved"}]),
       "c": ({}, [{"name": "C One", "status": "unresolved", "why": "same name 2"}])}
b = H.assemble(cfg, per, cmap, info, "2026-12-30")
ia, ib, ic = b["investors"]
ok(ia["period"] == "2026-09-30" and ia["filed"] == "2026-11-13", "the newest book is taken")
ok(ia["positions"] == 3 and ia["value"] == 1000.0, "positions are added up by company; the book's value is the sum of all rows")
ok(ia["matched_share"] == 0.9 and ia["panel_share"] == 0.8 and ia["in_panel"] == 1, "matched and panel shares of the book")
ok(ic["period"] is None and ic["positions"] is None, "an investor without a book stays in the list, empty")
ok(set(b["companies"]) == {"101", "103"}, "only companies of the panel that someone holds (102 is in an older book only)")
h = F.holdings(per["a"][0]["2026-09-30"], cmap)
ok(b["companies"]["101"][0][:4] == [0, round(h["101"]["w"], 5), 800.0, 8.0], "weight, value and shares are those of filings.holdings")
ok(b["companies"]["101"] == [[0, 0.8, 800.0, 8.0, 0.8], [1, 0.05, 50.0, 5.0, None]], "holders of a company, heaviest first")
ok(b["companies"]["103"] == [[1, 0.95, 950.0, 95.0, None]], "one holder; no earlier book = no figure (null)")
ok(ia["prev"] == "2026-06-30" and ia["prev_filed"] == "2026-08-14" and ib["prev"] is None and ib["prev_filed"] is None, "prev")
ok(ib["firm_wide"] is True and ia["firm_wide"] is False, "the firm-wide flag is carried")
st = {"block": dict(b, investors=[dict(i, filers=[dict(f, sec_name="S", cik="1", listed=2, read=2) for f in i["filers"]]) for i in b["investors"]]),
      "cusips": 6, "matched": 5, "due": 0, "stop": None, "budget_ended": False}
text = "\n".join(H.status_lines(st))
ok("ONE CORP" not in text and "THREE" not in text and "0.8" not in text.replace("0.8,", "x"), "the status names no company and no single weight")
ok("added in the quarter: investors with an earlier book 1; holdings added 0, cut 0, unchanged 0, new 1, marked as split 0, "
   "without a figure 2" in text and "earlier book 2026-06-30 filed 2026-08-14" in text and "no earlier book" in text, text)
ok("investors with a book 2 of 3; companies of the panel held by at least one 2" in text, "the status counts")
st["budget_ended"] = True
ok("BUDGET ENDED" in "\n".join(H.status_lines(st)), "a budget stop is said")
# coverage and the page's warning
AC0 = {"investors_with_prev": 1, "added": 0, "cut": 0, "unchanged": 0, "new": 1, "split": 0, "no_figure": 2}
ok(b["coverage"] == {"partial": False, "added": AC0} and b["dropped"] == {} and H.LIMIT_PARTIAL not in b["limits"], b["coverage"])
for cov in ({"due": 3}, {"stop": "budget"}, {"budget_ended": True}, {"tickers": False}, {"unread": 1}):
    bb = H.assemble(cfg, per, cmap, info, "2026-12-30", dict(cov), {"a": {"odd_period": 1}})
    ok(bb["coverage"]["partial"] is True and bb["limits"][-1] == H.LIMIT_PARTIAL and bb["dropped"] == {"a": {"odd_period": 1}}
       and F.LIMIT_DROP in bb["limits"] and F.LIMIT_COMB not in bb["limits"], cov)
bc_ = H.assemble(cfg, per, cmap, info, "2026-12-30", {}, {"b": {"combination": 1}})
ok(F.LIMIT_COMB in bc_["limits"] and F.LIMIT_DROP not in bc_["limits"], "a combination report alone")
# weights to five places (not four)
per3 = {"a": ({"2026-09-30": book("2026-11-13", [("CU1", "ONE CORP", 1.0, 1.0), ("CU3", "THREE", 2.0, 2.0)])}, [])}
b3_ = H.assemble(cfg[:1], per3, cmap, info, "2026-12-30")
ok(b3_["companies"]["101"][0][1] == 0.33333 and b3_["companies"]["103"][0][1] == 0.66667, b3_["companies"])
st2 = dict(st, block=dict(st["block"], dropped={"a": {"odd_period": 1}}), tickers=False, budget_ended=False)
t2 = "\n".join(H.status_lines(st2))
ok("left out or handled by rule (a): odd_period 1" in t2 and "ticker map NOT reachable" in t2, t2[-300:])
ok(len(H.LIMITS) == 5 and "not price" in H.LIMITS[-1] and b["limits"] == H.LIMITS and b["quarter"] == "2026-09-30" and b["version"] == H.VERSION, "limits, quarter")
ok(per["a"][0]["2026-09-30"]["rows"][0][0] == "CU1", "assemble changes nothing it is given")

# what was added in the quarter, on invented books of several quarters (all at the newest quarter due 2026-09-30)
cfgA = [{"key": "x", "investor": "X", "filers": ["X One"]}, {"key": "y", "investor": "Y", "filers": ["Y One"]},
        {"key": "z", "investor": "Z", "filers": ["Z One"]}]
cmA = {"CU1": "101", "CU2": "102", "CU3": "103", "CU4": "104", "CU5": "105", "CU6A": "106", "CU6B": "106", "CU7": "107"}
infoA = {"101", "102", "103", "104", "105", "106", "107"}
perA = {"x": ({"2026-03-31": book("2026-05-15", [("CU1", "ONE", 10.0, 1.0), ("CU2", "TWO", 10.0, 1.0), ("CU3", "THREE", 10.0, 1.0),
                                                 ("CU4", "FOUR", 10.0, 1.0), ("CU6A", "SIX A", 10.0, 1.0)]),
               "2026-06-30": book("2026-08-14", [("CU1", "ONE", 100.0, 10.0), ("CU2", "TWO", 200.0, 20.0), ("CU3", "THREE", 70.0, 7.0),
                                                 ("CU4", "FOUR", 50.0, 5.0), ("CU6A", "SIX A", 100.0, 10.0), ("CU7", "SEVEN", 30.0, 3.0)]),
               "2026-09-30": book("2026-11-13", [("CU1", "ONE", 80.0, 8.0), ("CU1", "ONE", 70.0, 7.0), ("CU2", "TWO", 100.0, 12.0),
                                                 ("CU3", "THREE", 70.0, 7.0), ("CU4", "FOUR", 100.0, 10.0), ("CU5", "FIVE", 280.0, 4.0),
                                                 ("CU6A", "SIX A", 60.0, 6.0), ("CU6B", "SIX B", 240.0, 6.0)])}, []),
        "y": ({"2025-12-31": book("2026-02-14", [("CU1", "ONE", 1000.0, 100.0)]),
               "2026-03-31": book("2026-05-15", [("CU1", "ONE", 40.0, 4.0)]),
               "2026-06-30": book("2026-08-14", [("CU1", "ONE", 60.0, 6.0), ("CU3", "THREE", 40.0, 4.0)])}, []),
        "z": ({"2026-09-30": book("2026-11-14", [("CU1", "ONE", 50.0, 5.0)])}, [])}
bA = H.assemble(cfgA, perA, cmA, infoA, "2026-12-30")
ix, iy, iz = bA["investors"]
by = {c: {r[0]: r for r in v} for c, v in bA["companies"].items()}
wx = {c: by[c][0][1] for c in by if 0 in by[c]}
ok(ix["period"] == "2026-09-30" and ix["prev"] == "2026-06-30" and ix["prev_filed"] == "2026-08-14", "the earlier book is the quarter before")
ok(iy["period"] == "2026-06-30" and iy["prev"] == "2026-03-31", "a book one quarter behind gets the quarter before its own book")
ok(iz["prev"] is None and by["101"][2][4] is None, "an investor without an earlier filing: null, not 0")
ok(by["101"][0][4] == round(wx["101"] * 5 / 15, 5) and by["101"][0][4] > 0, "added: weight x (15 - 10) / 15, two rows of one CUSIP added up")
ok(by["102"][0][4] == round(-wx["102"] * 8 / 12, 5) and by["102"][0][4] < 0, "cut: weight x (12 - 20) / 12 is negative")
ok(by["103"][0][4] == 0.0 and by["103"][0][4] is not None, "unchanged: 0")
ok(by["104"][0][4] == 0.0, "a 2-for-1 split (5 -> 10 shares) shows as no change")
ok(by["105"][0][4] == wx["105"] and wx["105"] > 0, "a new position = its whole weight")
ok(by["106"][0][4] == round(wx["106"] * 2 / 12, 5) and by["106"][0][4] > 0, "two share classes compared by company (10 -> 6 + 6)")
ok("107" not in bA["companies"], "a position sold out is not in the block")
ok(by["101"][1][4] == round(by["101"][1][1] * 2 / 6, 5), "one quarter behind: 6 now against 4 in its own earlier quarter")
ok(bA["coverage"]["added"] == {"investors_with_prev": 2, "added": 3, "cut": 1, "unchanged": 1, "new": 2, "split": 1, "no_figure": 1},
   bA["coverage"]["added"])
ok(all(len(r) == 5 for v in bA["companies"].values() for r in v), "five figures in each holding")
ok(H.added({"w": 0.5, "shares": 0.0}, {"shares": 3.0}, True) == (None, "no_figure"), "no shares now: no figure")
ok(H.added({"w": 0.5, "shares": 2.0}, {"shares": 0.0}, True) == (0.5, "new"), "no shares before: new")
ok(H.added({"w": 0.5, "shares": 3.0}, {"shares": 1.0}, True) == (0.0, "split"), "3-for-1")
ok(H.added({"w": 0.5, "shares": 2.0}, {"shares": 1.0}, False) == (None, "no_figure"), "no earlier book read")
ok(str(H.added({"w": 1e-9, "shares": 1000.0}, {"shares": 1001.0}, True)[0]) == "0.0", "a tiny cut rounds to 0.0, never -0.0")
# the re-read of 2026-12-31: ratios near a split, small weights, five places, reverse splits, deep cuts, the kind
A_ = H.added
for now_, was_, kind_ in ((195.0, 100.0, "added"), (205.0, 100.0, "added"), (45.0, 100.0, "cut"), (6.0, 100.0, "cut"), (40.0, 100.0, "cut")):
    ok(A_({"w": 0.5, "shares": now_}, {"shares": was_}, True) == (round(0.5 * (now_ - was_) / now_, 5), kind_),
       "ratio %s is no split: %s" % (now_ / was_, A_({"w": 0.5, "shares": now_}, {"shares": was_}, True)))
ok(A_({"w": 0.3, "shares": 40.0}, {"shares": 100.0}, True)[0] == -0.45, "a cut to under half: weight x -60 / 40, not minus the weight")
for now_, was_ in ((100.0, 300.0), (50.0, 100.0), (10.0, 100.0), (200.0, 100.0)):
    ok(A_({"w": 0.5, "shares": now_}, {"shares": was_}, True) == (0.0, "split"), "a split or reverse split %s -> %s" % (was_, now_))
ok(A_({"w": 0.0003, "shares": 150.0}, {"shares": 100.0}, True) == (0.0001, "added"), "a small weight is not rounded first")
ok(A_({"w": 0.0014, "shares": 150.0}, {"shares": 100.0}, True) == (round(0.0014 * 50 / 150, 5), "added"), "0.0014 is not rounded first")
ok(A_({"w": 0.123456, "shares": 5.0}, None, True) == (0.12346, "new"), "a new position to five places")
ok(A_({"w": 0.2, "shares": 300.0}, {"shares": 1000.0}, True) == (round(0.2 * -700 / 300, 5), "cut"), "a cut to 300 of 1000: below minus the weight")
ok(A_({"w": 1e-9, "shares": 1001.0}, {"shares": 1000.0}, True) == (0.0, "added"), "a tiny add rounds to 0.0 and still counts as added")

# the whole run on a fake SEC (two filers of one name: the one that filed more recently; a budget stop is said)
from urllib.parse import quote                       # noqa: E402
from desks import ids as I                           # noqa: E402
from qs.backtest_support import write_json           # noqa: E402
from triage import panel as PN                       # noqa: E402


class Net:
    def __init__(self, pages):
        self.pages = pages

    def get(self, url):
        return self.pages.get(url)


def subm(name, forms):
    return json.dumps({"name": name, "filings": {"recent": {"accessionNumber": [f[0] for f in forms], "form": [f[1] for f in forms],
                                                            "filingDate": [f[2] for f in forms], "reportDate": [f[3] for f in forms]}}}).encode()


def page(rows):
    return "".join('<tr><td><a href="/x?CIK=%010d&amp;t">%010d</a></td><td scope="row">%s</td></tr>' % (c, c, n) for c, n in rows).encode()


def xml_table(rows):
    return ('<informationTable xmlns="x">' + "".join(
        "<infoTable><nameOfIssuer>%s</nameOfIssuer><cusip>%s</cusip><value>%s</value><shrsOrPrnAmt><sshPrnamt>%s</sshPrnamt>"
        "<sshPrnamtType>SH</sshPrnamtType></shrsOrPrnAmt></infoTable>" % r for r in rows) + "</informationTable>").encode()


def cover(p):
    return ('<edgarSubmission><coverPage><reportCalendarOrQuarter>%s-%s-%s</reportCalendarOrQuarter><reportType>13F HOLDINGS REPORT'
            '</reportType></coverPage></edgarSubmission>' % (p[5:7], p[8:10], p[:4])).encode()


W = tempfile.mkdtemp()
F.CACHE, F.OUT = os.path.join(W, "cache"), os.path.join(W, "out")
os.makedirs(F.OUT)
json.dump({"investors": [{"key": "a", "investor": "A", "filers": ["Alpha Partners", "Alpha Sub"]},
                         {"key": "t", "investor": "T", "filers": ["Twin Advisers"]}]}, open(os.path.join(W, "tf.json"), "w"))
H.FILERS_FILE = os.path.join(W, "tf.json")
pages = {F.SEARCH.format(q=quote("Alpha Partners")): page([(11, "ALPHA PARTNERS LP")]),
         F.SEARCH.format(q=quote("Alpha Sub")): page([(12, "ALPHA SUB LLC")]),
         F.SUBM.format(cik=12): subm("Alpha Sub LLC", [("0000000012-26-000001", "13F-HR", "2026-11-12", "2026-09-30")]),
         F.SEARCH.format(q=quote("Twin Advisers")): page([(21, "TWIN ADVISERS LLC"), (22, "TWIN ADVISERS, LLC")]),
         F.SUBM.format(cik=11): subm("Alpha Partners LP", [("0000000011-26-000001", "13F-HR", "2026-08-14", "2026-06-30"),
                                                         ("0000000011-26-000002", "13F-HR", "2026-11-13", "2026-09-30"),
                                                         ("0000000011-25-000003", "13F-HR", "2025-11-13", "2025-09-30")]),
         F.SUBM.format(cik=21): subm("Twin Advisers LLC", [("0000000021-26-000001", "13F-HR", "2026-11-10", "2026-09-30")]),
         F.SUBM.format(cik=22): subm("Twin Advisers LLC", [("0000000022-25-000001", "13F-HR", "2024-02-10", "2023-12-31")]),
         I.TICKERS_URL: json.dumps({"fields": ["cik", "name", "ticker", "exchange"],
                                    "data": [[101, "One Corp", "ONE", "N"], [103, "Three Inc", "THR", "N"],
                                             [105, "Five Fund Trust", "FIV", "N"]]}).encode()}
CUS = {"ONE": "00000AAA5", "THR": "00000DDD0", "FIV": "00000EEE5"}
for cik, accn, per_, rows in ((11, "0000000011-26-000001", "2026-06-30", [("One Corp", CUS["ONE"], 500, 5)]),
                              (11, "0000000011-26-000002", "2026-09-30", [("One Corp", CUS["ONE"], 600, 6), ("Three Inc", CUS["THR"], 400, 4),
                                                                          ("Five Fund", CUS["FIV"], 0.0, 1)]),
                              (12, "0000000012-26-000001", "2026-09-30", [("Three Inc", CUS["THR"], 50, 5)]),
                              (21, "0000000021-26-000001", "2026-09-30", [("Three Inc", CUS["THR"], 100, 1)])):
    base = F.FOLDER.format(cik=cik, nodash=accn.replace("-", ""))
    pages[base + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "t.xml"}]}}).encode()
    pages[base + "primary_doc.xml"] = cover(per_)
    pages[base + "t.xml"] = xml_table(rows)


def post(body):
    names = {CUS["ONE"]: ("ONE", "ONE CORP", "Common Stock"), CUS["THR"]: ("THR", "THREE INC", "Common Stock"),
             CUS["FIV"]: ("FIV", "FIVE FUND", "ETP")}
    return [{"data": [{"ticker": names[j["idValue"]][0], "securityType": names[j["idValue"]][2], "name": names[j["idValue"]][1],
                       "marketSector": "Equity"}]} for j in body]


_m, _l = PN.months, PN.load
PN.months = lambda: ["2026-11-30"]
PN.load = lambda s_: {"companies": {"101": {}, "103": {}, "105": {}}}
with redirect_stdout(io.StringIO()):
    blk, st3 = H.run(Net(pages), post, "2026-12-30", 60)
ok([i["period"] for i in blk["investors"]] == ["2026-09-30", "2026-09-30"], [i["period"] for i in blk["investors"]])
ok(blk["investors"][1]["filers"][0]["cik"] == "21" and "CIK 22" in blk["investors"][1]["filers"][0]["why"], blk["investors"][1]["filers"])
ok(blk["investors"][0]["filers"][0]["listed"] == 2, "only the newest quarter due and the one before are read")
ok(blk["companies"]["103"][1][1] == 0.4, "the first filer of the list wins a quarter: %s" % blk["companies"]["103"])
ok(sorted(blk["companies"]) == ["101", "103"] and [x[0] for x in blk["companies"]["103"]] == [1, 0], blk["companies"])
ok(blk["coverage"] == {"cusips": 3, "matched": 2, "due": 0, "stop": None, "budget_ended": False, "tickers": True, "unread": 0,
                       "partial": False, "added": {"investors_with_prev": 1, "added": 1, "cut": 0, "unchanged": 0, "new": 1,
                                                   "split": 0, "no_figure": 1}}, blk["coverage"])
ok(blk["companies"]["101"][0][4] == round(0.6 * 1 / 6, 5) and blk["companies"]["103"][0][4] is None, blk["companies"])
t3 = "\n".join(H.status_lines(st3))
ok("One Corp" not in t3 and "ONE" not in t3 and "THR" not in t3 and "0.6" not in t3 and "101" not in t3, t3)
with redirect_stdout(io.StringIO()):
    blkc, stc = H.run(Net(pages), post, "2026-12-30", -1)          # no time left, all in the cache: everything still read
ok([i["period"] for i in blkc["investors"]] == ["2026-09-30", "2026-09-30"] and blkc["coverage"]["unread"] == 0
   and not blkc["coverage"]["budget_ended"], blkc["coverage"])
F.CACHE = os.path.join(W, "cache_cold")
with redirect_stdout(io.StringIO()):
    blk0, st0 = H.run(Net(pages), post, "2026-12-30", -1)          # no time left, cold cache: the budget stop reaches the page
ok(blk0["coverage"]["budget_ended"] is True and blk0["coverage"]["partial"] is True and blk0["limits"][-1] == H.LIMIT_PARTIAL
   and blk0["coverage"]["unread"] == 4, blk0["coverage"])
# with time left, a filing the SEC does not give now: unread, partial, said in the status
F.CACHE = os.path.join(W, "cache_warm2")
_pg = dict(pages)
_pg.pop(F.FOLDER.format(cik=12, nodash="000000001226000001") + "index.json")
with redirect_stdout(io.StringIO()):
    blku, stu = H.run(Net(_pg), post, "2026-12-30", 60)
ok(blku["coverage"]["unread"] == 1 and not blku["coverage"]["budget_ended"] and blku["coverage"]["partial"], blku["coverage"])
ok("not readable now 1" in "\n".join(H.status_lines(stu)), "status says the unread filing")
# a second fake SEC: Twin's earlier quarter is amended (a restatement); a late filer whose newest book is one quarter
# behind, holding the company in another share class in its earlier quarter; a quarter older than both is never read
CUS["ONEB"] = "00000AAB3"
pg2 = dict(pages)
pg2[F.SUBM.format(cik=21)] = subm("Twin Advisers LLC", [("0000000021-26-000002", "13F-HR", "2026-08-10", "2026-06-30"),
                                                       ("0000000021-26-000003", "13F-HR/A", "2026-09-01", "2026-06-30"),
                                                       ("0000000021-26-000001", "13F-HR", "2026-11-10", "2026-09-30")])
pg2[F.SEARCH.format(q=quote("Late Fund"))] = page([(31, "LATE FUND LP")])
pg2[F.SUBM.format(cik=31)] = subm("Late Fund LP", [("0000000031-26-000001", "13F-HR", "2026-02-10", "2025-12-31"),
                                                  ("0000000031-26-000002", "13F-HR", "2026-05-10", "2026-03-31"),
                                                  ("0000000031-26-000003", "13F-HR", "2026-08-10", "2026-06-30")])


def cover_amend(p):
    return ('<edgarSubmission><coverPage><reportCalendarOrQuarter>%s-%s-%s</reportCalendarOrQuarter><isAmendment>true</isAmendment>'
            '<amendmentInfo><amendmentType>RESTATEMENT</amendmentType></amendmentInfo><reportType>13F HOLDINGS REPORT</reportType>'
            '</coverPage></edgarSubmission>' % (p[5:7], p[8:10], p[:4])).encode()


for cik, accn, per_, rows, cv in ((21, "0000000021-26-000002", "2026-06-30", [("Three Inc", CUS["THR"], 300, 3)], cover),
                                  (21, "0000000021-26-000003", "2026-06-30", [("Three Inc", CUS["THR"], 80, 0.8)], cover_amend),
                                  (31, "0000000031-26-000001", "2025-12-31", [("One Corp", CUS["ONE"], 9000, 900)], cover),
                                  (31, "0000000031-26-000002", "2026-03-31", [("One Corp B", CUS["ONEB"], 40, 4)], cover),
                                  (31, "0000000031-26-000003", "2026-06-30", [("One Corp", CUS["ONE"], 60, 6)], cover)):
    base = F.FOLDER.format(cik=cik, nodash=accn.replace("-", ""))
    pg2[base + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "t.xml"}]}}).encode()
    pg2[base + "primary_doc.xml"] = cv(per_)
    pg2[base + "t.xml"] = xml_table(rows)
_post0 = post


def post2(body):
    out = []
    for j in body:
        if j["idValue"] == CUS["ONEB"]:
            out.append({"data": [{"ticker": "ONE", "securityType": "Common Stock", "name": "ONE CORP B", "marketSector": "Equity"}]})
        else:
            out.extend(_post0([j]))
    return out


json.dump({"investors": [{"key": "a", "investor": "A", "filers": ["Alpha Partners", "Alpha Sub"]},
                         {"key": "t", "investor": "T", "filers": ["Twin Advisers"]},
                         {"key": "l", "investor": "L", "filers": ["Late Fund"]}]}, open(os.path.join(W, "tf2.json"), "w"))
H.FILERS_FILE = os.path.join(W, "tf2.json")
F.CACHE = os.path.join(W, "cache_two")
with redirect_stdout(io.StringIO()):
    blk2, st2b = H.run(Net(pg2), post2, "2026-12-30", 60)
i2 = blk2["investors"]
ok([i["period"] for i in i2] == ["2026-09-30", "2026-09-30", "2026-06-30"] and [i["prev"] for i in i2] == ["2026-06-30", "2026-06-30", "2026-03-31"],
   [(i["period"], i["prev"]) for i in i2])
ok(i2[2]["filers"][0]["listed"] == 2 and i2[2]["filers"][0]["read"] == 2, "the late filer: its two quarters read, 2025-12 not")
h2 = {r[0]: r for r in blk2["companies"]["103"]}
ok(h2[1][4] == 0.2, "the restated earlier quarter is the one compared (1 share now against 0.8): %s" % h2)
h1 = {r[0]: r for r in blk2["companies"]["101"]}
ok(h1[2][1] == 1.0 and h1[2][4] == round(2 / 6, 5), "one quarter behind, a share class held only before joins its company: %s" % h1)
ok(blk2["coverage"]["cusips"] == 4 and blk2["coverage"]["added"]["investors_with_prev"] == 3, blk2["coverage"])
t2b = "\n".join(H.status_lines(st2b))
ok("One Corp" not in t2b and "0.2" not in t2b.replace(H.VERSION, "") and "added in the quarter: investors with an earlier book 3" in t2b, t2b)
# a filer change between the two quarters: the first filer of the list filed only the newest quarter, the second the
# quarter before; the earlier book comes from the second
pg3 = dict(pg2)
pg3[F.SEARCH.format(q=quote("Shift New"))] = page([(41, "SHIFT NEW LLC")])
pg3[F.SEARCH.format(q=quote("Shift Old"))] = page([(42, "SHIFT OLD LLC")])
pg3[F.SUBM.format(cik=41)] = subm("Shift New LLC", [("0000000041-26-000001", "13F-HR", "2026-11-12", "2026-09-30")])
pg3[F.SUBM.format(cik=42)] = subm("Shift Old LLC", [("0000000042-26-000001", "13F-HR", "2026-08-11", "2026-06-30")])
for cik, accn, per_, rows in ((41, "0000000041-26-000001", "2026-09-30", [("Three Inc", CUS["THR"], 200, 200)]),
                              (42, "0000000042-26-000001", "2026-06-30", [("Three Inc", CUS["THR"], 150, 150)])):
    base = F.FOLDER.format(cik=cik, nodash=accn.replace("-", ""))
    pg3[base + "index.json"] = json.dumps({"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "t.xml"}]}}).encode()
    pg3[base + "primary_doc.xml"] = cover(per_)
    pg3[base + "t.xml"] = xml_table(rows)
json.dump({"investors": [{"key": "s", "investor": "S", "filers": ["Shift New", "Shift Old"]}]}, open(os.path.join(W, "tf3.json"), "w"))
H.FILERS_FILE = os.path.join(W, "tf3.json")
F.CACHE = os.path.join(W, "cache_three")
with redirect_stdout(io.StringIO()):
    blk3s, _st3s = H.run(Net(pg3), post2, "2026-12-30", 60)
i3 = blk3s["investors"][0]
ok(i3["period"] == "2026-09-30" and i3["filed"] == "2026-11-12" and i3["prev"] == "2026-06-30" and i3["prev_filed"] == "2026-08-11",
   "a filer change: the earlier quarter from the second filer: %s" % [(k, i3[k]) for k in ("period", "filed", "prev", "prev_filed")])
ok(blk3s["companies"]["103"] == [[0, 1.0, 200.0, 200.0, 0.25]] and blk3s["coverage"]["added"]["added"] == 1, blk3s["companies"])
H.FILERS_FILE = os.path.join(W, "tf.json")
# holders-0.2.1: the financial rows of v_pil kept for the panel's scan day join the companies known (read only)
from screens import fin as FN                        # noqa: E402
from screens import run as RN                        # noqa: E402
FN.DIR = os.path.join(W, "fin")
os.makedirs(FN.DIR)
_pil = [m for m in RN.SCREENS if m.KEY in FN.KEYS][0]
_frec = {"tk": "THR", "nm": "Three Inc", "sic": "6022", "sym": "THR", "px": 50.0, "mc": 2e10, "adv": 9e6, "dd": -0.1}
PN.load = lambda s_: {"d": "2026-11-28", "companies": {"101": {}, "105": {}}}      # 103 is not in the panel now
F.CACHE = os.path.join(W, "cache_fin")
with redirect_stdout(io.StringIO()):
    blkn, stn = H.run(Net(pages), post, "2026-12-30", 60)                # no file on disk
tn = "\n".join(H.status_lines(stn))
ok("103" not in blkn["companies"] and blkn["companies"]["101"] == blk["companies"]["101"], "without the file: the panel alone")
ok("financial rows of v_pil: none on file for scan 2026-11-28; the block holds the panel's companies only" in tn, tn[-300:])
write_json(os.path.join(FN.DIR, "2026-11-28.json.gz"), {"v": FN.VERSION, "d": "2026-11-28", "field": FN.field_of(_pil.ranges),
                                                         "companies": {"103": _frec, "101": dict(_frec, tk="DUP")}, "cand": {}})
with redirect_stdout(io.StringIO()):
    blkf, stf = H.run(Net(pages), post, "2026-12-30", 60)
tf = "\n".join(H.status_lines(stf))
ok(blkf["companies"]["103"] == blk["companies"]["103"] and blkf["companies"]["103"][1][4] == 0.4,
   "a financial-row company held by two funds: its weights and the added figure (%s)" % blkf["companies"]["103"])
ok(blkf["companies"]["101"] == blk["companies"]["101"], "a panel company's row is unchanged")
ok(stf["fin"]["rows"] == 2 and stf["fin"]["added"] == 1 and stf["fin"]["in_block"] == 1 and
   "financial rows of v_pil (%s, scan 2026-11-28): 2 on file, 1 not in the panel; companies of the block from them 1" % FN.VERSION in tf, tf[-300:])
ok("Three" not in tf and "THR" not in tf and "103" not in tf, "the status names no company")
for bad in ({"v": "fin-0.0.0"}, {"d": "2026-10-30"}, {"field": [[6000, 6799]]}):        # another version, day or field
    write_json(os.path.join(FN.DIR, "2026-11-28.json.gz"), dict({"v": FN.VERSION, "d": "2026-11-28", "field": FN.field_of(_pil.ranges),
                                                                 "companies": {"103": _frec}}, **bad))
    with redirect_stdout(io.StringIO()):
        blkx, _stx = H.run(Net(pages), post, "2026-12-30", 60)
    ok("103" not in blkx["companies"] and not _stx["fin"]["on_file"], "a file of another %s is not read" % list(bad))
write_json(os.path.join(FN.DIR, "2026-11-28.json.gz"), {"v": FN.VERSION, "d": "2026-11-28", "field": FN.field_of(_pil.ranges),
                                                         "companies": {}})
with redirect_stdout(io.StringIO()):
    _b0, _st0 = H.run(Net(pages), post, "2026-12-30", 60)                # a file on record with no row: said as such
ok(_st0["fin"]["on_file"] and "0 on file, 0 not in the panel; companies of the block from them 0" in "\n".join(H.status_lines(_st0)),
   "an empty file on record is not 'none on file'")
ok(sorted(os.listdir(FN.DIR)) == ["2026-11-28.json.gz"], "the holders step writes no file of the financial rows")
PN.load = lambda s_: {"companies": {"101": {}, "103": {}, "105": {}}}
del pages[I.TICKERS_URL]
F.CACHE = os.path.join(W, "cache2")
with redirect_stdout(io.StringIO()):
    blk1, _st1 = H.run(Net(pages), post, "2026-12-30", 60)
ok(blk1["coverage"]["tickers"] is False and blk1["coverage"]["partial"] is True, "ticker map unreachable: partial")
PN.months, PN.load = _m, _l
print("SCREENS HOLDERS SMOKE OK (%d checks)" % N[0])

MUTANTS = [
    ('                net_ok = time.time() <= deadline         # the budget stops network reads only: the cache is still read',
     '                net_ok = time.time() <= deadline         # the budget stops network reads only: the cache is still read\n                if not net_ok:\n                    break'),
    ('                x = F.read_filing(net, r["cik"], f["accn"], allow_net=net_ok)', '                x = F.read_filing(net, r["cik"], f["accn"])'),
    ('                    unread += 1', '                    pass'),
    ('                    stopped = stopped or not net_ok', '                    pass'),
    ('                          or cov.get("unread"))', '                          )'),
    ('            "limits": list(LIMITS) + ([F.LIMIT_DROP] if drop_any else []) + ([F.LIMIT_COMB] if comb_any else [])',
     '            "limits": list(LIMITS) + ([F.LIMIT_COMB] if comb_any else [])'),
    ('    drop_any = any(v for d in (dropped or {}).values() for k, v in d.items() if k != "combination")',
     '    drop_any = any(v for d in (dropped or {}).values() for k, v in d.items())'),
    ('            companies.setdefault(c, []).append([i, F._r(h["w"], 5), F._r(h["value"], 0), F._r(h["shares"], 0), a])',
     '            companies.setdefault(c, []).append([i, F._r(h["w"], 4), F._r(h["value"], 0), F._r(h["shares"], 0), a])'),
    ('    t = date(y, m, d) - timedelta(days=44)', '    t = date(y, m, d) - timedelta(days=45)'),
    ('    if q == 0:\n        return "%d-12-31" % (t.year - 1)', '    if q == 0:\n        return "%d-12-31" % t.year'),
    ('        p = max(merged)\n        pb', '        p = min(merged)\n        pb'),
    ('        inp = {k: h for k, h in hl.items() if h["c"] and h["c"] in info}', '        inp = {k: h for k, h in hl.items() if h["c"]}'),
    ('        v.sort(key=lambda x: -x[1])', '        v.sort(key=lambda x: x[1])'),
    ('                   matched_share=F._r(sum(h["value"] for h in hl.values() if h["c"]) / tot, 4) if tot else None,',
     '                   matched_share=F._r(sum(h["value"] for h in inp.values()) / tot, 4) if tot else None,'),
    ('    cov["partial"] = bool(cov.get("due") or cov.get("stop") or cov.get("budget_ended") or cov.get("tickers") is False\n',
     '    cov["partial"] = bool(cov.get("due") or cov.get("stop")\n'),
    ('            + ([LIMIT_PARTIAL] if cov["partial"] else [])}', '            }'),
    ('                merged.setdefault(p, b)', '                merged[p] = b'),
    ('    lo = F.prev_period(F.prev_period(latest_quarter(today)))', '    lo = "2000-01-01"'),
    ('        if I.matched(e) and e.get("ty") in STOCK_TYPES:', '        if e.get("cik"):'),
    ('        treach = tickers is not None', '        treach = True'),
    ('        L.append("left out or handled by rule (%s): %s" % (k, ", ".join("%s %d" % kv for kv in sorted(d.items()))))', '        pass'),
    ('            companies.setdefault(c, []).append([i, F._r(h["w"], 5), F._r(h["value"], 0), F._r(h["shares"], 0), a])',
     '            companies.setdefault(c, []).append([i, F._r(h["w"], 5), F._r(h["value"], 0), F._r(h["value"], 0), a])'),
    # holders-0.2.0: what was added in the quarter (behaviour only)
    ('    d = h["shares"] - p["shares"]\n', '    d = abs(h["shares"] - p["shares"])\n'),                         # the sign of a cut
    ('        return F._r(h["w"], 5), "new"', '        return 0.0, "new"'),                                          # new = whole weight
    ('    if p is None or not p["shares"] > 0:', '    if p is None:'),                                              # no shares before = new
    ('    if F.is_split(h["shares"] / p["shares"]):', '    if False:'),                                            # the split rule
    ('    if F.is_split(h["shares"] / p["shares"]):\n        return 0.0, "split"',
     '    if F.is_split(h["shares"] / p["shares"]):\n        return None, "split"'),                                  # split = 0, not null
    ('        pb = merged.get(F.prev_period(p))', '        pb = merged.get(F.prev_period(latest_quarter(today)))'),   # wrong earlier quarter
    ('        pb = merged.get(F.prev_period(p))', '        pb = merged.get(min(merged)) if len(merged) > 1 else None'),  # the oldest book
    ('            a, kind = added(h, ph.get(c) if ph is not None else None, ph is not None)',                      # row by row
     '            a, kind = added(dict(h, shares=sum(r[3] for r in merged[p]["rows"] if r[0] == h["cusips"][0])), next(({"shares": r[3]} '
     'for r in pb["rows"] if r[0] == h["cusips"][0]), None) if pb else None, ph is not None)'),
    ('    if not have_prev:\n        return None, "no_figure"', '    if not have_prev:\n        return 0.0, "no_figure"'),  # null against 0
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0', '    return F._r(d / h["shares"], 5) + 0.0'),            # times the weight
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0', '    return F._r(h["w"] * d / p["shares"], 5) + 0.0'),   # over shares now
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0', '    return F._r(h["w"] * d / h["shares"], 5)'),           # -0.0
    ('    if d == 0:\n        return 0.0, "unchanged"', '    if d == 0:\n        return 0.0, "added"'),               # the counts
    ('            acnt[kind] += 1', '            pass'),
    ('        acnt["investors_with_prev"] += bool(pb)', '        acnt["investors_with_prev"] += 1'),
    ('                   prev=F.prev_period(p) if pb else None, prev_filed=pb["filed"] if pb else None)',
     '                   prev=F.prev_period(p), prev_filed=pb["filed"] if pb else None)'),
    ('    lo = F.prev_period(F.prev_period(latest_quarter(today)))', '    lo = F.prev_period(latest_quarter(today))'),  # a late book's earlier quarter
    ('            for b in (merged[p], merged.get(F.prev_period(p))):', '            for b in (merged[p],):'),            # earlier classes looked up
    ('        ph = F.holdings(pb, cmap) if pb else None', '        ph = F.holdings(pb, {}) if pb else None'),          # not joined by company
    # the independent re-read of 2026-12-31: faults that had passed unseen
    ('    if F.is_split(h["shares"] / p["shares"]):', '    if F.is_split(round(h["shares"] / p["shares"], 1)):'),   # the ratio rounded
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0', '    return F._r(round(h["w"], 3) * d / h["shares"], 5) + 0.0'),   # weight rounded first
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0', '    return F._r(round(h["w"], 2) * d / h["shares"], 5) + 0.0'),
    ('        return F._r(h["w"], 5), "new"', '        return F._r(h["w"], 4), "new"'),                                # new to four places
    ('        return F._r(h["w"], 5), "new"', '        return F._r(h["w"], 3), "new"'),
    ('    if F.is_split(h["shares"] / p["shares"]):', '    if d > 0 and F.is_split(h["shares"] / p["shares"]):'),   # reverse split not seen
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0',                                                       # a cut floored
     '    return max(F._r(h["w"] * d / h["shares"], 5), -F._r(h["w"], 5)) + 0.0'),
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0, ("added" if d > 0 else "cut")',                         # kind from the figure
     '    a_ = F._r(h["w"] * d / h["shares"], 5) + 0.0\n    return a_, ("added" if a_ > 0 else "cut")'),
    ('    return F._r(h["w"] * d / h["shares"], 5) + 0.0',                                                       # under half = -weight
     '    return (F._r(h["w"] * d / h["shares"], 5) if h["shares"] * 2 >= p["shares"] else -F._r(h["w"], 5)) + 0.0'),
    ('                merged.setdefault(p, b)',                                                                   # a filer change lost
     '                if not merged or p >= max(merged):\n                    merged.setdefault(p, b)'),
    ('                merged.setdefault(p, b)',
     '                if not merged or p > max(merged):\n                    merged.setdefault(p, b)'),
    # holders-0.2.1: the financial rows of v_pil join the companies known
    ('    info |= fadd\n', ''),                                                                            # rows not used
    ('    frows = fin.on_file(fscan)', '    frows = fin.on_file(scans[0] if scans else None)'),                # another day's file
    ('    fadd = {str(c) for c in (frows or {})} - info', '    fadd = {str(c) for c in (frows or {})}'),          # panel counted as added
    ('"in_block": sum(1 for c in blk["companies"] if c in fadd)})', '"in_block": len(blk["companies"])})'),  # block count
    ('    if fr.get("on_file"):', '    if fr.get("rows"):'),                                                 # status: on file
]


def mutants():
    src0 = open(os.path.join(ROOT, "screens", "holders.py"), encoding="utf-8").read()
    md = tempfile.mkdtemp()
    p0 = os.path.join(md, "h0.py")
    open(p0, "w").write(src0)
    if subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, HOLDERS_UNDER_TEST=p0), capture_output=True).returncode:
        print("the UNCHANGED copy fails: the planted-fault run proves nothing")
        return False
    caught = tried = 0
    for i, (a, b_) in enumerate(MUTANTS):
        if src0.count(a) != 1:
            print("  mutant %d: pattern found %d times, not once: a TEST ERROR, not counted as caught" % (i, src0.count(a)))
            tried += 1                                   # tried but never caught: the run exits non-zero
            continue
        tried += 1
        pm = os.path.join(md, "h%d.py" % (i + 1))
        open(pm, "w").write(src0.replace(a, b_))
        hit = subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(os.environ, HOLDERS_UNDER_TEST=pm),
                             capture_output=True).returncode != 0
        caught += hit
        if not hit:
            print("  mutant %d NOT caught: %s" % (i, b_.strip()[:80]))
    print("planted faults caught: %d of %d" % (caught, tried))
    return caught == tried


if "--mutants" in sys.argv and not os.environ.get("HOLDERS_UNDER_TEST"):
    sys.exit(0 if mutants() else 1)
