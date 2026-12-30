"""Smoke test of screens/holders.py (holders-0.1.0) on invented books: the newest book is taken, the first filer of a
list wins a quarter, weights are those of screens/filings.holdings, only companies of the panel are listed, an
investor without a book stays in the list, the status names no company."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from screens import filings as F  # noqa: E402
from screens import holders as H  # noqa: E402

N = [0]


def ok(c, what):
    N[0] += 1
    if not c:
        raise SystemExit("FAILED: " + what)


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
ok(b["companies"]["101"][0] == [0, round(h["101"]["w"], 5), 800.0, 8.0], "weight, value and shares are those of filings.holdings")
ok(b["companies"]["101"] == [[0, 0.8, 800.0, 8.0], [1, 0.05, 50.0, 5.0]], "holders of a company, heaviest first")
ok(b["companies"]["103"] == [[1, 0.95, 950.0, 95.0]], "one holder")
ok(ib["firm_wide"] is True and ia["firm_wide"] is False, "the firm-wide flag is carried")
st = {"block": dict(b, investors=[dict(i, filers=[dict(f, sec_name="S", cik="1", listed=2, read=2) for f in i["filers"]]) for i in b["investors"]]),
      "cusips": 6, "matched": 5, "due": 0, "stop": None, "budget_ended": False}
text = "\n".join(H.status_lines(st))
ok("ONE CORP" not in text and "THREE" not in text and "0.8" not in text.replace("0.8,", "x"), "the status names no company and no single weight")
ok("investors with a book 2 of 3; companies of the panel held by at least one 2" in text, "the status counts")
st["budget_ended"] = True
ok("BUDGET ENDED" in "\n".join(H.status_lines(st)), "a budget stop is said")
print("SCREENS HOLDERS SMOKE OK (%d checks)" % N[0])
